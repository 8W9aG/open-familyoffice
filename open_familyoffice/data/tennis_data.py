"""ATP closing prices, ranks and surfaces from tennis-data.co.uk, kept in the ATP rows (#3930).

tennis-data.co.uk has one workbook for each ATP season, which its page links to (:data:`PAGE`).
:func:`links` reads the links, because the folder in them is not a fixed name. :func:`matches`
reads a workbook, and :func:`join` puts its prices in ESPN's rows of the same matches (:mod:`atp
<open_familyoffice.data.atp>`).

**The terms.** The site says: "Its use is intended for private individuals only, not commerical or
data training products using automated bots/scrapers/AI." The maintainer accepted it on #3930, on
the same basis as football-data.co.uk. So the rows stay private on the Modal Volume, and the
site shows only results derived from them. Nothing is trained on them. A pull is rare and slow.

**The time of the prices.** The site's notes say that they "generally represent the most recent
before play starts". So each price is a **closing** price, keyed ``<book>.closing.<H|A>``, and
the files have no earlier one. A rule on ATP decides at the start of a match, at this price
(``sports.matches.AT_START``, #3982).

**The other fields.** ``home_rank``, ``away_rank``, ``home_points`` and ``away_points`` are the ATP
ranking at the start of the tournament, so they are known before the match. ``series``,
``surface``, ``court`` and ``best_of`` describe the tournament. ESPN's rows don't have them, and
its best-of is wrong. So a row that doesn't join has none of these fields.

**The join.** A sheet row names a player by the surname and the initials, such as "Popyrin A.". It
joins the ESPN row whose two players fit the two names (:func:`fits`), at most :data:`DAYS` days
away. The sheet's date is often a day after ESPN's UTC date. :data:`NAMES` has the players
whose two spellings differ by more. A sheet row with no ESPN row is left out and counted. So is
a row whose winner, or whose end (:data:`ENDS`), isn't ESPN's. One of the two sources is then
wrong, and the end decides whether a bet is void.
"""

from __future__ import annotations

import math
import re
import time
import urllib.request
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import xlrd
from labinacan.progress import Progress

from open_familyoffice.data import atp
from open_familyoffice.data.markets import aqr, football, web

DATASET = "tennis-data"  # the dataset's id in registry/datasets/
SITE = "https://tennis-data.co.uk/"
PAGE = f"{SITE}data.php"  # the page that links to each season's file
# A link to a season's ATP file. The WTA's folders end in "w", so they don't match.
LINK = re.compile(r'href="([\w-]+/(\d{4})/\2\.xlsx?)"', re.I)
PAUSE = 3.0  # the seconds between two requests of a pull, to fetch slowly
MAX_BYTES = 8 * 1024 * 1024  # the most a file may hold: the largest are about 1.1 MB
WORKBOOK = b"PK"  # the first bytes of an .xlsx file, which is a zip. The files to 2012 are .xls
EPOCH = date(1899, 12, 30)  # day 0 of a workbook's dates
DAYS = 2  # the most days between a sheet row's date and its ESPN row's
WINNER, LOSER, DATE = "Winner", "Loser", "Date"  # the columns a sheet row can't do without
# Each bookmaker's code in the sheet, and the code in the rows. A code that football-data has too
# is football-data's. Max and Avg are Odds Portal's highest and mean price.
BOOKS = {"B365": "B365", "PS": "PS", "LB": "LB", "SJ": "SJ", "CB": "CB", "EX": "EX", "UB": "UB",
         "BFE": "BFE", "Max": "Max", "Avg": "Avg"}  # fmt: skip
# Each text of the sheet's Comment column, and how the match ended. "Rrtired" is the site's typing
# error. Any other text, such as "Sched", agrees with no end.
ENDS = {"Completed": atp.COMPLETED, "Retired": atp.RETIRED, "Rrtired": atp.RETIRED,
        "Disqualified": atp.DEFAULTED, "Awarded": atp.DEFAULTED,
        "Walkover": atp.WALKOVER}  # fmt: skip
# Each text field of a row, and its column.
TEXTS = {"series": "Series", "surface": "Surface", "court": "Court"}
# A player's name in the sheet that doesn't fit ESPN's name, and ESPN's name.
NAMES = {
    "Dolgopolov O.": "Alexandr Dolgopolov", "Navarro-Pastor I.": "Ivan Navarro",
    "Junqueira D.": "Diego Junquiera", "Merida Aguilar D.": "Daniel Merida",
    "Barrios M.": "Tomas Barrios Vera", "Del Bonis F.": "Federico Delbonis",
    "Dev Varman S.": "Somdev Devvarman",
    "Lindahl N.": "Nick Lindhal", "Ouahab L.": "Lamine Quahab", "Statham J.": "Rubin Statham",
}  # fmt: skip


@dataclass(frozen=True)
class Joined:
    """What :func:`join` found.

    Attributes:
        rows: The ESPN rows with the sheet's fields, with no ``pulled``.
        missing: One line for each sheet row with no ESPN row.
        disputed: One line for each sheet row whose winner or whose end isn't ESPN's.
    """

    rows: list[dict[str, Any]]
    missing: list[str]
    disputed: list[str]


def fetch(url: str) -> bytes:
    """Download the page or a file from the site.

    Args:
        url: The address, under :data:`SITE`.

    Returns:
        The reply's body.
    """
    headers = {"User-Agent": atp.AGENT}  # pragma: no mutate (urllib ignores the case)
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (fixed https host)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (fixed https host)
        return web.read(response, url, MAX_BYTES)


def links(page: str) -> dict[int, str]:
    """The address of each season's ATP file.

    Args:
        page: The page's text.

    Returns:
        The address of each season that the page links to, by its year.
    """
    return {int(year): SITE + path for path, year in LINK.findall(page)}


def _cells(data: bytes, season: int) -> list[dict[str, str]]:
    """The rows of a season's sheet, each cell's text by its column's name.

    Args:
        data: The workbook's bytes, ``.xlsx`` or ``.xls``.
        season: The season, which is the sheet's name.

    Returns:
        One dict for each row below the header. An empty cell is left out.
    """
    if data.startswith(WORKBOOK):
        lines = aqr.cells(data, str(season))
    else:
        sheet = xlrd.open_workbook(file_contents=data).sheet_by_name(str(season))
        lines = [{str(i): str(v) for i, v in enumerate(sheet.row_values(n))}
                 for n in range(sheet.nrows)]  # fmt: skip
    header = lines[0]
    return [{header[c]: text.strip() for c, text in line.items() if c in header and text.strip()}
            for line in lines[1:]]  # fmt: skip


def _number(text: str | None) -> float | None:
    """A cell's number, or None when it is empty or is not a finite number.

    Args:
        text: The cell's text, or None.

    Returns:
        The number, or None. A player with no ranking has the text "N/A".
    """
    try:
        value = float(str(text))
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def _whole(text: str | None) -> int | None:
    """A cell's whole number, or None.

    Args:
        text: The cell's text, or None.

    Returns:
        The number, or None (:func:`_number`).
    """
    value = _number(text)
    return None if value is None else int(value)


def matches(data: bytes, season: int) -> list[dict[str, Any]]:
    """The matches of a season's workbook.

    Args:
        data: The workbook's bytes.
        season: The season.

    Returns:
        One dict for each match, in the sheet's order, with ``date``, ``winner``, ``loser``,
        ``prices`` (each bookmaker's winner's and loser's price, when it has both), ``ranks`` and
        ``points`` (the winner's and the loser's, each or None), ``best_of`` (or None), ``ended``
        (:data:`ENDS`, or None), and the text of each of :data:`TEXTS` (or None).
    """
    out = []
    for row in _cells(data, season):
        if not {WINNER, LOSER, DATE} <= set(row):
            continue  # a blank row
        prices = {}
        for code, book in BOOKS.items():
            won, lost = _number(row.get(f"{code}W")), _number(row.get(f"{code}L"))
            if won is not None and lost is not None and min(won, lost) > 1:
                prices[book] = (won, lost)  # a decimal price is above 1, else a gap
        out.append({
            "date": EPOCH + timedelta(days=int(float(row[DATE]))),
            "winner": row[WINNER], "loser": row[LOSER], "prices": prices,
            "ranks": (_whole(row.get("WRank")), _whole(row.get("LRank"))),
            "points": (_whole(row.get("WPts")), _whole(row.get("LPts"))),
            "best_of": _whole(row.get("Best of")), "ended": ENDS.get(str(row.get("Comment"))),
            **{field: row.get(column) for field, column in TEXTS.items()},
        })  # fmt: skip
    return out


def fits(name: str, player: str) -> bool:
    """Whether a name in the sheet can be a player's name on ESPN.

    Args:
        name: The sheet's name: the surname, then the initials, such as "Kuznetsov An.".
        player: ESPN's name, such as "Andrey Kuznetsov".

    Returns:
        True when :data:`NAMES` maps the one to the other. Else True when each word of the surname
        is a word of ESPN's name, and another word of ESPN's name starts with the first initial.
        A name with no initial, such as "Zhang Ze", needs only its words.
    """
    if name in NAMES:
        return NAMES[name] == player
    surname, dot, _ = name.partition(".")
    parts = list(atp.words(surname))
    initial = parts.pop() if dot and len(parts) > 1 else ""
    left = list(atp.words(player))
    for part in parts:
        if part not in left:
            return False
        left.remove(part)
    return not initial or any(word.startswith(initial) for word in left)


def _fields(match: Mapping[str, Any], home_won: bool) -> dict[str, Any]:
    """The fields that a sheet row adds to its ESPN row, by side.

    Args:
        match: The sheet's match (:func:`matches`).
        home_won: Whether the winner is the row's home player.

    Returns:
        The ranks, the points, the tournament's fields and ``odds``.
    """
    home, away = (0, 1) if home_won else (1, 0)
    odds = {}
    for book, prices in match["prices"].items():
        odds[f"{book}.{football.CLOSING}.H"] = prices[home]
        odds[f"{book}.{football.CLOSING}.A"] = prices[away]
    return {"home_rank": match["ranks"][home], "away_rank": match["ranks"][away],
            "home_points": match["points"][home], "away_points": match["points"][away],
            "best_of": match["best_of"], **{field: match[field] for field in TEXTS},
            "odds": odds}  # fmt: skip


def join(found: Iterable[Mapping[str, Any]], kept: Iterable[Mapping[str, Any]]) -> Joined:
    """Put the sheet's prices and other fields in the ESPN rows of the same matches.

    Args:
        found: The sheet's matches (:func:`matches`).
        kept: The ATP match rows (:func:`football.read`).

    Returns:
        The joined rows, and the sheet rows that didn't join (:class:`Joined`).
    """
    by_day: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for row in kept:
        by_day[row["date"]].append(row)
    joined, missing, disputed = [], [], []
    for match in found:
        winner, loser = match["winner"], match["loser"]
        line = f"{match['date']} {winner} beat {loser}"
        near = []
        for gap in sorted(range(-DAYS, DAYS + 1), key=abs):  # the nearest day first
            for row in by_day.get((match["date"] + timedelta(days=gap)).isoformat(), []):
                home, away = row["home"], row["away"]
                straight = fits(winner, home) and fits(loser, away)
                if straight or (fits(winner, away) and fits(loser, home)):
                    near.append((row, straight))
        if not near:
            missing.append(line)
            continue
        row, home_won = near[0]
        if (home_won, match["ended"]) != (row["home_goals"] == 1, row["ended"]):
            disputed.append(line)
            continue
        joined.append({**{k: v for k, v in row.items() if k != "pulled"},
                       **_fields(match, home_won)})  # fmt: skip
    return Joined(joined, missing, disputed)


def pull(root: Path, years: Iterable[int], *, get: Callable[[str], bytes] = fetch,
         pause: float = PAUSE, sleep: Callable[[float], None] = time.sleep,
         clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> list[str]:  # fmt: skip
    """Pull each season's file, and keep its prices in the store's ATP match rows, slowly.

    A store with no ATP match rows gives ``FileNotFoundError`` (:func:`football.require`).

    Args:
        root: The store's root: the Volume's mount, or a local folder.
        years: The seasons.
        get: Reads one address (:func:`fetch`).
        pause: The seconds to wait before each file.
        sleep: Waits (``time.sleep``).
        clock: The time now, which stamps each season's rows as pulled.

    Returns:
        One line for each season with its share of joined matches, then one line for each sheet
        row that didn't join.

    Raises:
        ValueError: The page has no link to one of the seasons.
    """
    football.require(root, [atp.DIVISION])
    years = list(years)
    files = links(get(PAGE).decode("latin-1"))  # pragma: no mutate (a codec's case)
    if gone := [str(y) for y in years if y not in files]:
        raise ValueError(f"{PAGE} has no ATP file for {', '.join(gone)}")
    progress = Progress("tennis-data ATP seasons", len(years))
    lines, left = [], []
    matched = football.read(root, atp.DIVISION, clock())
    for year in years:
        sleep(pause)
        found = matches(get(files[year]), year)
        result = join(found, matched)
        kept = football.save(root, atp.DIVISION, result.rows, clock())
        share = len(result.rows) / max(len(found), 1)
        lines.append(f"{atp.DIVISION} {year}: {len(result.rows)} of {len(found)} matches joined "
                     f"({share:.1%}), {kept} new or changed")  # fmt: skip
        left += [f"no ESPN row: {line}" for line in result.missing]
        left += [f"another result on ESPN: {line}" for line in result.disputed]
        progress.step()
    return lines + left
