"""National teams' matches in the World Cup and the continental cups, one series per team (#1912).

Edmans, García and Norli (2007) find that a country's index falls after its national team
loses (``docs/literature/sports-sentiment.md``). Their events are the matches of four finals
(:data:`CUPS`). These are the FIFA World Cup, the UEFA Euro, the Copa América and the AFC
Asian Cup. This module reads those matches from Mart Jürisoo's international results
(:data:`RESULTS`, CC0).

**The data.** ``results.csv`` gives each match's date, its teams and the score after extra
time. It also gives the tournament, the city and the country of the venue. ``shootouts.csv``
gives the winner of each shoot-out. The data gives no kick-off time and no stage.

**The stage.** An edition is the matches of one cup with no gap over :data:`GAP`. Let ``g``
be the fewest matches that a team plays in the edition. This is 3, or 4 in the Copa América
of 2021, which had groups of five. The group stage is each team's first ``g`` matches. A
match is an elimination game when each team has played ``g`` matches before it. The
third-place match is one too. A shoot-out decides a drawn elimination game. The paper says
that "no ties are allowed".

**When a result is public.** At 03:00 on the day after the match, in the host country's
westernmost mainland time zone (:data:`ZONES`). The latest kick-offs end at about midnight
local time, after extra time. So a Euro evening match is public before the next US daily bar
(05:00 UTC). A late match in the Americas is public only after that bar. So no rule reads a
result too early. A host with no zone here takes :data:`WESTMOST`, the latest of all.

**When a fixture is public.** These are the rules:

- A team's first match of an edition: :data:`DRAW` before the edition's first match. The draw
  is months before.
- A later group match: when the team's match before it is public.
- The team's first elimination game: when the edition's last group match is public. Then the
  bracket is set, with its best third places.
- A later elimination game: when the team's match before it is public. The bracket sets its
  date.

**The series.** A team's series has two lines for each match, at 12:00 UTC on the match's date
(:data:`NOON`). The first is the fixture. Its :data:`store.KNOWN` is when the fixture was
public. The second is the result. Its :data:`store.KNOWN` is when the result was public. A
store keeps both as vintages of one time. The feed shows the fixture before the match
(``feed.SCHEDULED``). A row with no score yet gives only its fixture. The data lists some
matches before they are played.
"""

from __future__ import annotations

import csv
import io
import time
import urllib.request
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock
from zoneinfo import ZoneInfo

from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

DATASET = "international-results"  # the dataset's id in the registry
BASE = "https://raw.githubusercontent.com/martj42/international_results/master/"
RESULTS, SHOOTOUTS = BASE + "results.csv", BASE + "shootouts.csv"
CAP = 32 * 1024 * 1024  # the most a file may hold: results.csv was 3.6 MB on 2026-12-04
CUPS = ("FIFA World Cup", "UEFA Euro", "Copa América", "AFC Asian Cup")  # the paper's events
START = date(1973, 1, 1)  # the paper's first year
GAP = timedelta(days=60)  # the most days between two matches of one edition
DRAW = timedelta(days=30)  # how long before an edition its first fixtures count as public
NOON = clock(12, tzinfo=UTC)  # the time of a match's bar on its date
PUBLIC = clock(3)  # the local time, on the day after the match, that its result is public
KEEP = timedelta(hours=1)  # how long one download serves the pulls of every team
# The time zone of each host country's westernmost mainland, where a match ends latest in UTC.
ZONES = {
    "Argentina": "America/Argentina/Mendoza", "Australia": "Australia/Perth",
    "Austria": "Europe/Vienna", "Azerbaijan": "Asia/Baku", "Belgium": "Europe/Brussels",
    "Bolivia": "America/La_Paz", "Brazil": "America/Rio_Branco", "Canada": "America/Vancouver",
    "Chile": "America/Santiago", "China": "Asia/Shanghai", "Colombia": "America/Bogota",
    "Denmark": "Europe/Copenhagen", "Ecuador": "America/Guayaquil", "England": "Europe/London",
    "France": "Europe/Paris", "Germany": "Europe/Berlin", "Hungary": "Europe/Budapest",
    "Indonesia": "Asia/Jakarta", "Iran": "Asia/Tehran", "Italy": "Europe/Rome",
    "Japan": "Asia/Tokyo", "Kuwait": "Asia/Kuwait", "Lebanon": "Asia/Beirut",
    "Malaysia": "Asia/Kuala_Lumpur", "Mexico": "America/Tijuana", "Morocco": "Africa/Casablanca",
    "Netherlands": "Europe/Amsterdam", "Northern Ireland": "Europe/London",
    "Paraguay": "America/Asuncion", "Peru": "America/Lima", "Poland": "Europe/Warsaw",
    "Portugal": "Europe/Lisbon", "Qatar": "Asia/Qatar", "Republic of Ireland": "Europe/Dublin",
    "Romania": "Europe/Bucharest", "Russia": "Europe/Kaliningrad", "Saudi Arabia": "Asia/Riyadh",
    "Scotland": "Europe/London", "Singapore": "Asia/Singapore",
    "South Africa": "Africa/Johannesburg", "South Korea": "Asia/Seoul", "Spain": "Europe/Madrid",
    "Sweden": "Europe/Stockholm", "Switzerland": "Europe/Zurich", "Thailand": "Asia/Bangkok",
    "Ukraine": "Europe/Kyiv", "United Arab Emirates": "Asia/Dubai",
    "United States": "America/Los_Angeles", "Uruguay": "America/Montevideo",
    "Venezuela": "America/Caracas", "Vietnam": "Asia/Ho_Chi_Minh", "Wales": "Europe/London",
    "Yugoslavia": "Europe/Belgrade",
}  # fmt: skip
WESTMOST = "Etc/GMT+12"  # the zone of a host not in ZONES: UTC−12, the latest end of a day
# A bar's fields. A fixture line has the first three, and a result line all six.
ANNOUNCED, ELIMINATION, RESULT, SCORED, CONCEDED = (
    "announced", "elimination", "result", "scored", "conceded")  # fmt: skip
WIN, DRAWN, LOSS = 1.0, 0.0, -1.0  # the values of RESULT
Get = Callable[[str], str]  # reads one URL as text
_cache: dict[str, tuple[float, list[Match]]] = {}  # the last download, by URL, with its time


@dataclass(frozen=True)
class Match:
    """One match of a cup's finals, as the data gives it."""

    day: date
    home: str
    away: str
    cup: str
    host: str  # the country of the venue
    home_goals: int | None = None  # None before the match is played
    away_goals: int | None = None
    shootout: str | None = None  # the shoot-out's winner, if there was one


@dataclass(frozen=True)
class Side:
    """One team's view of one match, with its stage and when it was public."""

    match: Match
    team: str
    elimination: bool
    announced: float  # when the fixture was public, in POSIX seconds
    public: float  # when the result was public, in POSIX seconds


def get(url: str) -> str:
    """The text of one of the data's files.

    Args:
        url: The file's URL, :data:`RESULTS` or :data:`SHOOTOUTS`.

    Returns:
        The text.
    """
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return web.read(response, url, CAP).decode("utf-8")


def parse(results: str, shootouts: str) -> list[Match]:
    """The matches of :data:`CUPS` from :data:`START`, with each shoot-out's winner.

    Args:
        results: The text of ``results.csv``.
        shootouts: The text of ``shootouts.csv``.

    Returns:
        The matches, by date. A score of ``NA``, a match not played yet, is None.
    """
    winners = {(r["date"], r["home_team"], r["away_team"]): r["winner"]
               for r in csv.DictReader(io.StringIO(shootouts))}  # fmt: skip
    found = []
    for r in csv.DictReader(io.StringIO(results)):
        day = date.fromisoformat(r["date"])
        if r["tournament"] not in CUPS or day < START:
            continue
        played = r["home_score"].isdigit() and r["away_score"].isdigit()
        found.append(Match(day, r["home_team"], r["away_team"], r["tournament"], r["country"],
                           int(r["home_score"]) if played else None,
                           int(r["away_score"]) if played else None,
                           winners.get((r["date"], r["home_team"], r["away_team"]))))  # fmt: skip
    return sorted(found, key=lambda m: m.day)


def editions(matches: Iterable[Match]) -> list[list[Match]]:
    """The editions of each cup: its matches with no gap over :data:`GAP` between two of them.

    Args:
        matches: The matches, by date.

    Returns:
        Each edition's matches, by date.

    Examples:
        >>> a = Match(date(2024, 6, 14), "Germany", "Scotland", "UEFA Euro", "Germany")
        >>> b = Match(date(2024, 7, 14), "Spain", "England", "UEFA Euro", "Germany")
        >>> c = Match(date(2028, 6, 9), "Wales", "Spain", "UEFA Euro", "Wales")
        >>> [len(e) for e in editions([a, b, c])]
        [2, 1]
    """
    out: dict[str, list[list[Match]]] = {}
    for m in matches:
        cup = out.setdefault(m.cup, [])
        if cup and m.day - cup[-1][-1].day <= GAP:
            cup[-1].append(m)
        else:
            cup.append([m])
    return [e for cup in out.values() for e in cup]


def public(m: Match) -> float:
    """When a match's result is public: :data:`PUBLIC` on the next day, in the host's zone.

    Args:
        m: The match.

    Returns:
        The time, in POSIX seconds.

    Examples:
        >>> euro = Match(date(2024, 6, 14), "Germany", "Scotland", "UEFA Euro", "Germany")
        >>> datetime.fromtimestamp(public(euro), UTC).isoformat()
        '2024-06-15T01:00:00+00:00'
        >>> copa = Match(date(2024, 6, 20), "Argentina", "Canada", "Copa América",
        ...              "United States")
        >>> datetime.fromtimestamp(public(copa), UTC).isoformat()
        '2024-06-21T10:00:00+00:00'
    """
    zone = ZoneInfo(ZONES.get(m.host, WESTMOST))
    return datetime.combine(m.day + timedelta(days=1), PUBLIC, zone).timestamp()


def sides(edition: list[Match]) -> list[Side]:
    """Each team's matches in one edition, with the stage and when each was public.

    Args:
        edition: The edition's matches, by date.

    Returns:
        Two sides for each match, the home team's first, in the edition's order.
    """
    counts = Counter(t for m in edition for t in (m.home, m.away))
    group = min(counts.values())  # each team's group matches: the fewest that a team plays
    played: Counter[str] = Counter()
    last: dict[str, Side] = {}  # each team's match before, as a side
    draw = datetime.combine(edition[0].day - DRAW, clock(), UTC).timestamp()
    staged = []
    for m in edition:
        staged.append((m, played[m.home] >= group and played[m.away] >= group))
        played.update((m.home, m.away))
    ends = [public(m) for m, knockout in staged if not knockout]
    bracket = max(ends)  # when the group stage's last result is public
    out = []
    for m, knockout in staged:
        for team in (m.home, m.away):
            before = last.get(team)
            if before is None:
                announced = draw
            elif knockout and not before.elimination:
                announced = max(before.public, bracket)
            else:
                announced = before.public
            last[team] = Side(m, team, knockout, announced, public(m))
            out.append(last[team])
    return out


def result(side: Side) -> tuple[float, int, int] | None:
    """A side's result and goals, or None before the match is played.

    Args:
        side: The side.

    Returns:
        :data:`WIN`, :data:`DRAWN` or :data:`LOSS`, then its goals and the other team's. A
        shoot-out decides a drawn match.
    """
    m = side.match
    if m.home_goals is None or m.away_goals is None:
        return None
    mine, theirs = ((m.home_goals, m.away_goals) if side.team == m.home
                    else (m.away_goals, m.home_goals))  # fmt: skip
    if mine != theirs:
        return (WIN if mine > theirs else LOSS), mine, theirs
    if m.shootout is None:
        return DRAWN, mine, theirs
    return (WIN if m.shootout == side.team else LOSS), mine, theirs


def bars(matches: list[Match], team: str) -> list[Bar]:
    """A team's series: for each of its matches, the fixture's line and then the result's.

    Args:
        matches: Every match of :data:`CUPS`, by date (:func:`parse`).
        team: The team's name in the data, such as ``South Korea``.

    Returns:
        The lines, by time, the fixture before the result at each time. None when the team
        played no match of the cups.
    """
    out = []
    for edition in editions(matches):
        for side in sides(edition):
            if side.team != team:
                continue
            at = datetime.combine(side.match.day, NOON).isoformat()
            fixture = {KNOWN: side.announced, ANNOUNCED: side.announced,
                       ELIMINATION: float(side.elimination)}  # fmt: skip
            out.append(Bar(at, fixture))
            got = result(side)
            if got is not None:
                outcome, mine, theirs = got
                out.append(Bar(at, {**fixture, KNOWN: side.public, RESULT: outcome,
                                    SCORED: float(mine), CONCEDED: float(theirs)}))  # fmt: skip
    return sorted(out, key=lambda b: b.time)


def matches(read: Get = get, now: float | None = None) -> list[Match]:
    """Every match of :data:`CUPS`, downloaded at most once each :data:`KEEP`.

    The tick pulls one team at a time. So one download serves the pulls of every team.

    Args:
        read: Reads one URL as text.
        now: The time, in POSIX seconds, or None for the clock's.

    Returns:
        The matches (:func:`parse`).
    """
    now = time.time() if now is None else now
    kept = _cache.get(RESULTS)
    if kept is not None and now - kept[0] < KEEP.total_seconds():
        return kept[1]
    found = parse(read(RESULTS), read(SHOOTOUTS))
    _cache[RESULTS] = (now, found)
    return found


def team(symbol: str) -> str:
    """The team that a series' symbol names: its name with each space as ``_``.

    Args:
        symbol: The symbol, such as ``South_Korea``.

    Returns:
        The team's name in the data, such as ``South Korea``.

    Examples:
        >>> team("South_Korea")
        'South Korea'
    """
    return symbol.replace("_", " ")


def slug(name: str) -> str:
    """The symbol of a team's series: its name with each space as ``_``.

    Args:
        name: The team's name in the data, such as ``South Korea``.

    Returns:
        The symbol, such as ``South_Korea``.

    Examples:
        >>> slug("South Korea")
        'South_Korea'
    """
    return name.replace(" ", "_")


def fetch(symbol: str, horizon: str, last: str | None, read: Get = get) -> list[Bar]:
    """Pull one team's series. The store keeps only the lines that are new.

    Args:
        symbol: The team, with each space as ``_`` (:func:`slug`).
        horizon: Unused: a match has no horizon.
        last: Unused: every pull reads the whole file.
        read: Reads one URL as text.

    Returns:
        The team's lines (:func:`bars`).
    """
    del horizon, last  # a match has no horizon, and every pull reads the whole file
    return bars(matches(read), team(symbol))
