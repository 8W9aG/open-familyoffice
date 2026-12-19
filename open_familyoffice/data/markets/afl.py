"""AFL matches from AFL Tables, as rows of the football match table (#1504).

AFL Tables (``afltables.com``) gives each Australian Football League season on one page,
from 1897. :func:`rows` turns a season page into match rows, in the shape of
:func:`football.rows`. So :func:`football.save` keeps them in ``matches/AFL.jsonl``, and
:func:`football.read` and ``betting.load_matches`` read them with no change.

**The score.** An AFL team scores a goal (6 points) or a behind (1 point). A row keeps the
final **points** in ``home_goals`` and ``away_goals``, because ``betting.Match.outcome`` compares
those two fields to find the winner. ``home_quarters`` and ``away_quarters`` keep the goals and
the behinds at the end of each quarter, as ``[goals, behinds]``, cumulative. A match that went
to extra time has more than four.

**The time.** The page gives the start time at the venue. AEST is Australian Eastern Standard
Time, UTC+10 all year. Where the two times differ, the page also gives the AEST time in brackets
(``notes.html``). :data:`VENUES` maps each venue to its time zone. :func:`rows` converts the
local time to UTC with the zone's rules, which include daylight saving. For a venue that is not in
:data:`VENUES`, :func:`rows` uses the AEST time at UTC+10. A match with no time on the page keeps
its date, and its ``kickoff`` is None. AFL Tables' notes say that some times of West Coast, Port
Adelaide and Adelaide matches are wrong.

**The odds.** AFL Tables has none, so a row's ``odds`` are empty. :data:`ODDS_API_TEAMS` maps The
Odds API's team names to AFL Tables' names, so that its quotes join these rows.
``open_familyoffice.data.aussportsbetting`` puts prices in the rows (#3507). A new row from
:func:`pull` must not hide them. So it takes the prices and the other added fields of the
match's last kept row.
"""

from __future__ import annotations

import html
import re
import time
import urllib.request
from collections.abc import Callable, Iterable
from datetime import UTC, date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from labinacan.progress import Progress

from open_familyoffice.data.markets import football, web

DIVISION = "AFL"  # the division code of the match rows, and their file's name
DATASET = "afl-tables"  # the dataset's id in registry/datasets/
FIRST = 1897  # the first season on AFL Tables
URL = "https://afltables.com/afl/seas/{season}.html"
AGENT = "Mozilla/5.0 (compatible; research)"  # a generic agent, as the issue asks
PAUSE = 3.0  # the seconds between two pages of a pull, to fetch slowly
MAX_BYTES = 2 * 1024 * 1024  # the most a season page may hold: the largest are about 250 KB
AEST = timezone(timedelta(hours=10))  # the zone of the page's bracketed times
MELBOURNE, SYDNEY, BRISBANE = "Australia/Melbourne", "Australia/Sydney", "Australia/Brisbane"
ADELAIDE, PERTH, HOBART = "Australia/Adelaide", "Australia/Perth", "Australia/Hobart"
# Each AFL Tables venue and its time zone: every venue from 1897 to 2026. A venue that isn't
# here falls back to the page's AEST time.
VENUES = {
    # Victoria
    "M.C.G.": MELBOURNE, "Docklands": MELBOURNE, "Princes Park": MELBOURNE,
    "Kardinia Park": MELBOURNE, "Eureka Stadium": MELBOURNE, "Victoria Park": MELBOURNE,
    "Brunswick St": MELBOURNE, "Junction Oval": MELBOURNE, "Western Oval": MELBOURNE,
    "Lake Oval": MELBOURNE, "Windy Hill": MELBOURNE, "Glenferrie Oval": MELBOURNE,
    "Arden St": MELBOURNE, "Punt Rd": MELBOURNE, "Corio Oval": MELBOURNE,
    "East Melbourne": MELBOURNE, "Coburg Oval": MELBOURNE, "Moorabbin Oval": MELBOURNE,
    "Waverley Park": MELBOURNE, "Toorak Park": MELBOURNE, "Olympic Park": MELBOURNE,
    "Yarraville Oval": MELBOURNE, "Euroa": MELBOURNE, "Yallourn": MELBOURNE,
    # New South Wales and the ACT
    "S.C.G.": SYDNEY, "Sydney Showground": SYDNEY, "Stadium Australia": SYDNEY,
    "Blacktown": SYDNEY, "Manuka Oval": SYDNEY, "Bruce Stadium": SYDNEY, "Albury": SYDNEY,
    # Queensland
    "Gabba": BRISBANE, "Carrara": BRISBANE, "Cazaly's Stadium": BRISBANE,
    "Riverway Stadium": BRISBANE, "Brisbane Exhibition": BRISBANE,
    # South Australia
    "Adelaide Oval": ADELAIDE, "Football Park": ADELAIDE, "Norwood Oval": ADELAIDE,
    "Barossa Park": ADELAIDE, "Summit Sports Park": ADELAIDE,
    # Western Australia
    "Perth Stadium": PERTH, "Subiaco": PERTH, "W.A.C.A.": PERTH, "Hands Oval": PERTH,
    # Tasmania and the Northern Territory
    "Bellerive Oval": HOBART, "York Park": HOBART, "North Hobart": HOBART,
    "Marrara Oval": "Australia/Darwin", "Traeger Park": "Australia/Darwin",
    # Overseas
    "Wellington": "Pacific/Auckland", "Jiangwan Stadium": "Asia/Shanghai",
}  # fmt: skip
# The Odds API's name of each current club, by AFL Tables' name. panelbeater-sports checked
# them against the API's participants endpoint. AFLW's names differ ("GWS GIANTS").
ODDS_API_TEAMS = {
    "Adelaide": "Adelaide Crows", "Brisbane Lions": "Brisbane Lions",
    "Carlton": "Carlton Blues", "Collingwood": "Collingwood Magpies",
    "Essendon": "Essendon Bombers", "Fremantle": "Fremantle Dockers",
    "Geelong": "Geelong Cats", "Gold Coast": "Gold Coast Suns",
    "Greater Western Sydney": "Greater Western Sydney Giants", "Hawthorn": "Hawthorn Hawks",
    "Melbourne": "Melbourne Demons", "North Melbourne": "North Melbourne Kangaroos",
    "Port Adelaide": "Port Adelaide Power", "Richmond": "Richmond Tigers",
    "St Kilda": "St Kilda Saints", "Sydney": "Sydney Swans",
    "West Coast": "West Coast Eagles", "Western Bulldogs": "Western Bulldogs",
}  # fmt: skip
RENAMED = {"Kangaroos": "North Melbourne"}  # a club's other name on AFL Tables, and its name

FINALS = '<a name="fin">'  # the anchor before a season's finals
BLOCK = re.compile(r"<table[^>]*border=1>(.*?)</table>", re.S)  # one match, or one bye
ROW = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
CELL = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
TAG = re.compile(r"<[^>]+>")
QUARTER = re.compile(r"(\d+)\.(\d+)")
CLOCK = r"\d{1,2}:\d{2} [AP]M"
WHEN = re.compile(rf"(\d{{2}}-[A-Z][a-z]{{2}}-\d{{4}})(?: ({CLOCK}))?(?: \(({CLOCK})\))?")
ATTENDANCE = re.compile(r"Att:\s*([\d,]+)")
VENUE = re.compile(r"Venue:\s*(.+)$")
SEASONS = re.compile(r"(\d{4})(?:-(\d{4}))?")  # a pull's year, or its first and last years


def fetch(season: int) -> str:
    """Download one season's page from AFL Tables.

    Args:
        season: The season's year, such as 2024.

    Returns:
        The page's text.

    Raises:
        ValueError: The season is before :data:`FIRST`.
    """
    if season < FIRST:
        raise ValueError(f"season {season}: AFL Tables starts in {FIRST}")
    url = URL.format(season=season)
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})  # noqa: S310 (fixed https host)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (fixed https host)
        data = web.read(response, url, MAX_BYTES)
    return data.decode("latin-1")  # pragma: no mutate (the pages are Latin-1)


def _text(cell: str) -> str:
    """A cell's text, with its tags removed and its spaces made single.

    Args:
        cell: The cell's HTML.

    Returns:
        The text.
    """
    return " ".join(html.unescape(TAG.sub(" ", cell)).split())


def _kickoff(day: date, local: str | None, aest: str | None, venue: str) -> str | None:
    """A match's start time in UTC, from the page's local and AEST times.

    Args:
        day: The match's date at the venue.
        local: The start time at the venue, such as "7:30 PM", or None.
        aest: The start time in AEST, where the page gives it, or None.
        venue: The venue, as AFL Tables names it.

    Returns:
        The start time in UTC (ISO 8601), or None when the page gives no time.
    """
    if local is None:
        return None
    clock = datetime.strptime(local, "%I:%M %p").time()
    if venue in VENUES:
        start = datetime.combine(day, clock, tzinfo=ZoneInfo(VENUES[venue]))
    else:  # the page's AEST time, or its local time where the two are the same
        eastern = datetime.strptime(aest, "%I:%M %p").time() if aest else clock
        start = datetime.combine(day, eastern, tzinfo=AEST)
    return start.astimezone(UTC).isoformat()


def _side(row: str) -> tuple[str, list[list[int]], int, str] | None:
    """One team's line of a match: its name, its quarters, its points and its last cell.

    Args:
        row: The line's HTML.

    Returns:
        ``(team, quarters, points, details)``, or None for a bye or a line with no score.
    """
    cells = CELL.findall(row)
    if len(cells) < 4 or "<tt>" not in cells[1]:  # pragma: no mutate (a bye has two cells)
        return None
    name = _text(cells[0])
    quarters = [[int(g), int(b)] for g, b in QUARTER.findall(_text(cells[1]))]
    points = _text(cells[2])
    if not points.isdigit():
        return None
    return RENAMED.get(name, name), quarters, int(points), _text(cells[3])


def rows(text: str, season: int) -> list[dict[str, Any]]:
    """One season page's matches, as match rows.

    Args:
        text: The page's text.
        season: Its season's year.

    Returns:
        One row per match, in the page's order. A row has the division (:data:`DIVISION`), the
        season (such as "2024"), the date (ISO), the kickoff in UTC (ISO, or None), the home and
        away teams, their final points as ``home_goals`` and ``away_goals``, ``home_quarters``
        and ``away_quarters``, the venue, the attendance (or None), ``final`` (true in the
        finals), and empty ``odds``. AFL Tables lists the home team first. A bye gives no row.

    Raises:
        ValueError: A match has no date.
    """
    finals_at = text.find(FINALS)
    out: list[dict[str, Any]] = []
    for block in BLOCK.finditer(text):
        sides = [s for line in ROW.findall(block.group(1)) if (s := _side(line))]
        if len(sides) != 2:  # pragma: no mutate (a bye, or a block that isn't a match)
            continue
        (home, home_q, home_pts, details), (away, away_q, away_pts, _) = sides
        when = WHEN.search(details)
        if when is None:
            raise ValueError(f"{season}: {home} v {away} has no date in {details!r}")
        day = datetime.strptime(when.group(1), "%d-%b-%Y").date()
        venue_match = VENUE.search(details)
        venue = venue_match.group(1).strip() if venue_match else ""
        crowd = ATTENDANCE.search(details)
        out.append({
            "division": DIVISION, "season": str(season), "date": day.isoformat(),
            "kickoff": _kickoff(day, when.group(2), when.group(3), venue),
            "home": home, "away": away, "home_goals": home_pts, "away_goals": away_pts,
            "home_quarters": home_q, "away_quarters": away_q, "venue": venue,
            "attendance": int(crowd.group(1).replace(",", "")) if crowd else None,
            "final": 0 <= finals_at < block.start(), "odds": {},
        })  # fmt: skip
    return out


def team(odds_api_name: str) -> str | None:
    """AFL Tables' name of a club, from its name on The Odds API.

    Args:
        odds_api_name: The club's name on The Odds API, such as "Sydney Swans".

    Returns:
        The club's name on AFL Tables, such as "Sydney", or None for a name not in
        :data:`ODDS_API_TEAMS`.
    """
    return {v: k for k, v in ODDS_API_TEAMS.items()}.get(odds_api_name)


def seasons(spec: str) -> range:
    """The seasons of a pull, from a year or a range of years.

    Args:
        spec: A year, such as "2026", or a range, such as "1897-2026".

    Returns:
        The seasons, in order.

    Raises:
        ValueError: The spec is neither form, or its range is empty.
    """
    if not (m := SEASONS.fullmatch(spec)):
        raise ValueError(f"seasons {spec!r}: a year such as 2026, or a range such as 1897-2026")
    found = range(int(m[1]), int(m[2] or m[1]) + 1)
    if not found:
        raise ValueError(f"seasons {spec!r}: the last year is before the first")
    return found


def _key(row: dict[str, Any]) -> tuple[str, str, str]:
    """A match row's key: its date and its two teams, as :mod:`football` keys a row.

    Args:
        row: The row.

    Returns:
        The key.
    """
    return row["date"], row["home"], row["away"]


def _keep_odds(row: dict[str, Any], before: dict[str, Any] | None) -> dict[str, Any]:
    """A new row of a match, with the prices and other fields of its last kept row (#3507).

    Args:
        row: The new row from AFL Tables, whose ``odds`` are empty.
        before: The match's last kept row, or None.

    Returns:
        ``row``, with ``before``'s ``odds`` and each field of ``before`` that ``row`` doesn't
        have, such as ``odds_note``. With no ``before``, ``row`` as it is.
    """
    if before is None:
        return row
    extra = {k: v for k, v in before.items() if k not in row and k != "pulled"}
    return {**row, **extra, "odds": before["odds"]}


def pull(root: Path, years: Iterable[int], *, get: Callable[[int], str] = fetch,
         pause: float = PAUSE, sleep: Callable[[float], None] = time.sleep,
         clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> list[str]:  # fmt: skip
    """Pull each season's page and keep its rows in a store's AFL file, slowly.

    Args:
        root: The store's root: the Volume's mount, or a local folder.
        years: The seasons.
        get: Reads one season's page (:func:`fetch`).
        pause: The seconds to wait before each page after the first.
        sleep: Waits (``time.sleep``).
        clock: The time now, which stamps each season's rows as pulled.

    Returns:
        One line for each season: its matches and how many rows were new or changed.
    """
    years = list(years)
    progress = Progress("AFL Tables seasons", len(years))
    kept_before = {_key(r): r for r in football.read(root, DIVISION, clock())}
    lines = []
    for i, year in enumerate(years):
        if i:
            sleep(pause)
        found = [_keep_odds(r, kept_before.get(_key(r))) for r in rows(get(year), year)]
        kept = football.save(root, DIVISION, found, clock())
        lines.append(f"{DIVISION} {year}: {len(found)} matches, {kept} new or changed")
        progress.step()
    return lines
