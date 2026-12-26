"""Football results and odds from football-data.co.uk, as rows of a match table (#726).

RQ6 (#33) asks whether closing line value predicts betting profit. So it needs each match's
earlier odds and its closing odds. football-data.co.uk publishes one CSV for each division
and season. :func:`rows` turns one into match rows. :func:`save` keeps them in the store's
folder, and :func:`read` reads the rows pulled by a time. The maintainer chose this shape
on #726. A match has team names, and several matches share a kickoff, so bars don't fit.

**The odds.** A column such as ``B365H`` is one bookmaker's decimal odds on one outcome.
B365 is Bet365, and the outcome is the home team (H), the draw (D) or the away team (A). A
``C`` before the outcome, as in ``PSCH``, marks the closing odds. A row keeps each price as
``<bookmaker>.<stage>.<outcome>``, with the stage :data:`PRE` or :data:`CLOSING`. The site's
notes say the earlier odds are taken "after market opening". That is Friday afternoon for a
weekend match and Tuesday afternoon for a midweek one, without the minute. Closing odds
exist for every bookmaker from 2019/20. Pinnacle's home, draw and away closing odds go back
to 2012/13 (``docs/literature/football-data.md``). Seasons from 2005/06 to 2018/19 give
Betbrain's market average and maximum as ``BbAv`` and ``BbMx``. Those are pre-closing only,
with no closing form in the site's notes. :func:`rows` stores them as ``Avg`` and ``Max``
(#1443).

**The time.** Each file gives the date as dd/mm/yy or dd/mm/yyyy. From 2019/20 it also gives
the kickoff as HH:MM in UK time, which :func:`rows` turns into UTC. Before 2019/20 a row has
the date and no kickoff.
"""

from __future__ import annotations

import csv
import io
import json
import math
import re
import urllib.request
from collections.abc import Iterable
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote
from zoneinfo import ZoneInfo

from open_familyoffice.data.markets import web
from open_familyoffice.storage.files import hold_file, write_atomic

# The site redirects www. to this host, and web.SameHostRedirects refuses to follow that (#4334).
URL = "https://football-data.co.uk/mmz4281/{season}/{division}.csv"
MAX_BYTES = 5 * 1024 * 1024  # the most a season's file may hold: the largest are about 400 KB
MAX_PRICE = 1000.0  # the highest plausible decimal price on a match outcome
UK = ZoneInfo("Europe/London")  # the zone of the files' kickoff times
PRE, CLOSING = "pre", "closing"  # an odds column's stage
# A bookmaker's odds column: its code, an optional C for the closing odds, and the outcome.
# The codes are those of the site's notes, longest first, so that BFE is not read as BF.
ODDS = re.compile(r"^(BFE|B365|1XB|Avg|Max|BF|BS|BW|GB|IW|LB|PS|SB|SJ|SO|SY|VC|WH)(C?)([HDA])$")
# Earlier seasons (2005/06 to 2018/19) give Betbrain's average and maximum as BbAv and BbMx.
# They have no closing form in the site's notes (#1443).
BETBRAIN = re.compile(r"^(BbAv|BbMx)([HDA])$")
BETBRAIN_AS = {"BbAv": "Avg", "BbMx": "Max"}
SEASON = re.compile(r"^\d{4}$")  # such as 2324 for 2023/24, the site's form
NEEDED = ("Date", "HomeTeam", "AwayTeam")  # the columns a match row can't do without
MATCHES = "matches"  # the store's folder of each division's match rows


def fetch(division: str, season: str) -> str:
    """Download one division's season file.

    Args:
        division: The site's division code, such as "E0" for the English Premier League.
        season: The season as four digits, such as "2324".

    Returns:
        The file's text.

    Raises:
        ValueError: The division or the season is malformed, or the file is cut short or over
            :data:`MAX_BYTES`.
    """
    if not SEASON.match(season):
        raise ValueError(f"season {season!r}: four digits, such as 2324 for 2023/24")
    if not re.fullmatch(r"[A-Z]{1,3}\d?", division):
        raise ValueError(f"division {division!r}: a code such as E0, SP1 or B1")
    url = URL.format(season=season, division=division)
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https host)
        data = web.read(response, f"{division} {season}", MAX_BYTES)
    return data.decode("utf-8-sig", errors="replace")  # pragma: no mutate (a codec's case)


def _day(text: str) -> date:
    """A file's date, dd/mm/yy or dd/mm/yyyy.

    Args:
        text: The date as the file gives it.

    Returns:
        The date.

    Raises:
        ValueError: The date has neither form.
    """
    for form in ("%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(text.strip(), form).date()
        except ValueError:
            continue
    raise ValueError(f"date {text!r}: dd/mm/yy or dd/mm/yyyy")


def _number(text: str | None) -> float | None:
    """A number from a cell, or None for one that is empty, malformed or not finite.

    Args:
        text: The cell.

    Returns:
        The number, or None.
    """
    if text is None:
        return None
    try:
        value = float(text)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def _odds_key(column: str) -> str | None:
    """One column's ``<bookmaker>.<stage>.<outcome>`` key, or None if not 1X2 odds (#1443).

    Args:
        column: A CSV header column name.

    Returns:
        The normalised odds key, or None.
    """
    if m := ODDS.match(column):
        book, closing, outcome = m.groups()
        return f"{book}.{CLOSING if closing else PRE}.{outcome}"
    if m := BETBRAIN.match(column):
        book, outcome = m.groups()
        return f"{BETBRAIN_AS[book]}.{PRE}.{outcome}"
    return None


def rows(text: str, division: str, season: str) -> list[dict[str, Any]]:
    """One season file's matches, as match rows.

    Args:
        text: The file's text.
        division: Its division code.
        season: Its season, such as "2324".

    Returns:
        One row per match with a date and both teams, in the file's order. A row has the
        division, the season, the date (ISO), the kickoff in UTC (ISO, or None before
        2019/20), the home and away teams, their goals (None before the result), and the odds
        by ``<bookmaker>.<stage>.<outcome>``.

    Raises:
        ValueError: The file lacks one of :data:`NEEDED`, or a date is malformed.
    """
    reader = csv.DictReader(io.StringIO(text))
    columns = reader.fieldnames or []
    missing = [c for c in NEEDED if c not in columns]
    if missing:
        raise ValueError(f"{division} {season}: no column {', '.join(missing)}")
    odds = {c: key for c in columns if (key := _odds_key(c))}
    out = []
    for line in reader:
        home, away = (line.get("HomeTeam") or "").strip(), (line.get("AwayTeam") or "").strip()
        if not (line.get("Date") or "").strip() or not home or not away:
            continue  # the files end with blank lines
        day = _day(line["Date"])
        kickoff = None
        clock = (line.get("Time") or "").strip()
        if clock:
            local = datetime.strptime(f"{day.isoformat()} {clock}", "%Y-%m-%d %H:%M")
            kickoff = local.replace(tzinfo=UK).astimezone(UTC).isoformat()
        prices = {}
        for column, key in odds.items():
            price = _number(line.get(column))
            if price is not None and 1 < price <= MAX_PRICE:  # any other number is a gap
                prices[key] = price
        goals = [_number(line.get(c)) for c in ("FTHG", "FTAG")]
        out.append({
            "division": division, "season": season, "date": day.isoformat(),
            "kickoff": kickoff, "home": home, "away": away,
            "home_goals": None if goals[0] is None else int(goals[0]),
            "away_goals": None if goals[1] is None else int(goals[1]),
            "odds": prices,
        })  # fmt: skip
    return out


def _file(root: Path, division: str) -> Path:
    """The file of a division's match rows, under a store's root.

    Args:
        root: The store's root.
        division: The division's code.

    Returns:
        The path. Every reserved character is escaped, so a code is one file.
    """
    return root / MATCHES / f"{quote(division, safe='')}.jsonl"  # pragma: no mutate


def has(root: Path, division: str) -> bool:
    """Whether a store has a file of match rows for a division (#1558).

    Args:
        root: The store's root.
        division: The division's code.

    Returns:
        True when the division's file exists. It can still hold no completed match.
    """
    return _file(root, division).is_file()


def require(root: Path, divisions: Iterable[str]) -> None:
    """Stop when a division has no file of match rows, so its matches are not lost (#1558).

    Args:
        root: The store's root.
        divisions: The divisions' codes.

    Raises:
        FileNotFoundError: A division has no file. The message names each such division.
    """
    if gone := [d for d in divisions if not has(root, d)]:
        raise FileNotFoundError(f"no match file in {root / MATCHES} for {', '.join(gone)}")


def _lines(path: Path) -> list[dict[str, Any]]:
    """Every row of a division's file, in order, or none if it doesn't exist.

    Args:
        path: The file.

    Returns:
        The rows.
    """
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")  # pragma: no mutate (a codec's case)
    return [json.loads(line) for line in text.splitlines()]


def key(row: dict[str, Any]) -> tuple[str, str, str]:
    """A match row's key: its date and its two teams.

    Args:
        row: The row.

    Returns:
        The key.
    """
    return row["date"], row["home"], row["away"]


def carry(row: dict[str, Any], before: dict[str, Any] | None) -> dict[str, Any]:
    """A new row of a match, with the prices and other fields of its last kept row (#3507).

    A results source has no prices, so its new row must not hide those that another source added.

    Args:
        row: The new row, whose ``odds`` are empty.
        before: The match's last kept row, or None.

    Returns:
        ``row``, with ``before``'s ``odds`` and each field of ``before`` that ``row`` doesn't
        have, such as ``odds_note``. With no ``before``, ``row`` as it is.
    """
    if before is None:
        return row
    extra = {k: v for k, v in before.items() if k not in row and k != "pulled"}
    return {**row, **extra, "odds": before["odds"]}


def save(root: Path, division: str, found: list[dict[str, Any]], pulled: datetime) -> int:
    """Keep one pull of a division's match rows in the store, after the earlier pulls.

    A row that is the same as the match's last kept row is not kept again. So a pull adds
    only new matches and changed ones, such as a result or a closing price.

    Args:
        root: The store's root: the Volume's mount, or a local folder.
        division: The division's code, such as "E0".
        found: The rows, as :func:`rows` gives them.
        pulled: When they were pulled, with a time zone.

    Returns:
        How many rows were kept.

    Raises:
        ValueError: ``pulled`` has no time zone.
    """
    if pulled.tzinfo is None:
        raise ValueError("pulled needs a time zone")
    path = _file(root, division)
    with hold_file(path):  # a second writer would lose this one's rows
        latest = {key(r): r for r in _lines(path)}
        new = []
        for row in found:
            before = latest.get(key(row))
            if before is None or {k: v for k, v in before.items() if k != "pulled"} != row:
                new.append({**row, "pulled": pulled.isoformat()})
        if new:
            # pragma: no mutate, equivalent: ASCII JSON, any UTF-8 codec
            existing = path.read_text("utf-8") if path.is_file() else ""  # pragma: no mutate
            added = "".join(json.dumps(r, sort_keys=True) + "\n" for r in new)
            write_atomic(path, existing + added)
    return len(new)


def read(root: Path, division: str, when: datetime) -> list[dict[str, Any]]:
    """Each match's latest row pulled by ``when``.

    Args:
        root: The store's root.
        division: The division's code.
        when: The moment of the reading, with a time zone.

    Returns:
        One row per match, in the order the matches were first kept.
    """
    latest: dict[tuple[str, str, str], dict[str, Any]] = {}
    for line in _lines(_file(root, division)):
        if datetime.fromisoformat(line["pulled"]) <= when:
            latest[key(line)] = line
    return list(latest.values())
