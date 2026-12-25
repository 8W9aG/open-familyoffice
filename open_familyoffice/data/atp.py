"""ATP men's singles matches from ESPN, as rows of the football match table (#3930).

ESPN's scoreboard gives every tournament of a season in one reply. :func:`rows` turns it into
match rows in the shape of :func:`football.rows`. So :func:`football.save` keeps them in
``matches/ATP.jsonl``, and :func:`football.read` and ``betting.load_matches`` read them. ESPN has
no ATP match before :data:`FIRST`. Its API has no documentation and no terms of its own.

**The sides.** ``home`` is the player whose name comes first in the alphabet (:func:`sides`), so a
row's sides say nothing about its result. ESPN's own order can depend on the result, and
tennis-data lists the winner first, so neither order can be used. The rule needs no
ranking, so it gives an Odds API quote the same sides (:func:`quote`).

**The result.** ``home_goals`` and ``away_goals`` are 1 for the winner and 0 for the loser,
because ``betting.Match.outcome`` compares those two fields. The sets can't be there: a player who
is ahead on sets can retire and lose. ``home_games`` and ``away_games`` keep the games of each set.

**The end.** ``ended`` says how the match ended: :data:`COMPLETED`, :data:`RETIRED`,
:data:`DEFAULTED` or :data:`WALKOVER`. ``full_sets`` is the number of sets played to their end.
``sports.matches`` reads both to find the bets that are void.

**The time.** ``date`` is the UTC date of ESPN's start time. A start at exactly midnight in New York
is ESPN's placeholder for a time it doesn't know, so ``kickoff`` is then None. Before about 2019,
many times are the start of the day's session, not of the match.

**Finished matches only.** A row's key has its date, and the table can't delete a row. So a match
that was postponed would stay as a second one. A match with no winner is left out too. So is a
match dated more than :data:`SLACK` outside its tournament, such as the 2007 matches that ESPN
dates in 1900 and 2050.

**The prices.** ESPN gives none. ``open_familyoffice.data.tennis_data`` adds them, with the
ranks, the surface, the series and the best-of. A later :func:`pull` keeps what it added.
"""

from __future__ import annotations

import functools
import json
import logging
import re
import time
import unicodedata
import urllib.request
from collections.abc import Callable, Iterable, Mapping
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from labinacan.progress import Progress

from open_familyoffice.data.markets import football, web

DIVISION = "ATP"  # the division code of the match rows, and their file's name
DATASET = "espn-tennis"  # the dataset's id in registry/datasets/
FIRST = 2007  # the first season with matches
URL = ("https://site.api.espn.com/apis/site/v2/sports/tennis/atp/scoreboard"
       "?dates={season}0101-{season}1231&limit=500")  # fmt: skip
AGENT = "Mozilla/5.0 (compatible; research)"  # a generic agent, as the issue asks
PAUSE = 3.0  # the seconds between two seasons of a pull, to fetch slowly
MAX_BYTES = 64 * 1024 * 1024  # the most a season may hold: the largest are about 30 MB
SLACK = timedelta(days=7)  # how far outside its tournament a match's date may be
SINGLES = "mens-singles"  # ESPN's name of the draw to keep
log = logging.getLogger(__name__)
NEW_YORK = ZoneInfo("America/New_York")  # the zone of ESPN's placeholder time
COMPLETED, RETIRED = "completed", "retired"
DEFAULTED, WALKOVER = "defaulted", "walkover"
# Each ESPN status of a finished match, and how the match ended.
ENDED = {"STATUS_FINAL": COMPLETED, "STATUS_RETIRED": RETIRED,
         "STATUS_DEFAULTED": DEFAULTED, "STATUS_WALKOVER": WALKOVER}  # fmt: skip
# ESPN's wrong or second name of a player, and the name that the rows keep. The first two are
# women whose records replaced these men's. tennis-data's sheets show who played.
RENAMED = {
    "Lizette Cabrera": "Victor Hanescu", "Yuliya Hatouka": "Rogerio Dutra Silva",
    "Rogerio Dutra da Silva": "Rogerio Dutra Silva",
    "Marcelo Tomas Barrios-Vera": "Tomas Barrios Vera",
}  # fmt: skip


def fetch(season: int) -> dict[str, Any]:
    """Download one season's scoreboard from ESPN.

    Args:
        season: The season's year, such as 2024.

    Returns:
        The reply's JSON.

    Raises:
        ValueError: The season is before :data:`FIRST`.
    """
    if season < FIRST:
        raise ValueError(f"season {season}: ESPN's ATP matches start in {FIRST}")
    url = URL.format(season=season)
    headers = {"User-Agent": AGENT}  # pragma: no mutate (urllib ignores the case)
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (fixed https host)
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310 (fixed https host)
        found: dict[str, Any] = json.loads(web.read(response, url, MAX_BYTES))
    return found


@functools.cache  # a join asks for the same few thousand names many times
def words(name: str) -> tuple[str, ...]:
    """A name's words in lower-case ASCII letters, so that two spellings compare as equal.

    Args:
        name: The name, such as "João Sousa" or "O'Connell C.".

    Returns:
        The words, such as ``("joao", "sousa")`` or ``("o", "connell", "c")``.
    """
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return tuple(re.findall("[a-z]+", plain.lower()))


def sides(one: str, two: str) -> tuple[str, str]:
    """The home and the away player of a match, by their names alone.

    Args:
        one: A player's name.
        two: The other player's name.

    Returns:
        The two names in alphabetical order of their :func:`words`.
    """
    first, second = sorted((one, two), key=lambda name: (words(name), name))
    return first, second


def quote(row: Mapping[str, Any]) -> dict[str, Any]:
    """An Odds API quote with its two sides as a match row has them.

    Args:
        row: A row of :func:`odds_api.quotes <open_familyoffice.data.odds_api.quotes>`, whose
            ``books`` have ``[home, draw, away]`` prices.

    Returns:
        A copy of the row, with the players in the order of :func:`sides`. When that swaps them,
        each bookmaker's prices are swapped too.
    """
    home, away = (RENAMED.get(row[side], row[side]) for side in ("home", "away"))
    first, second = sides(home, away)
    turned = {book: prices[::-1] for book, prices in row["books"].items()}
    return {**row, "home": first, "away": second,
            "books": dict(row["books"]) if first == home else turned}  # fmt: skip


def _full(home: int, away: int) -> bool:
    """Whether a set's games are those of a set played to its end.

    Args:
        home: One player's games.
        away: The other player's games.

    Returns:
        True for 6 games or more with a lead of 2, and for a set won in a tie-break at 7-6.
    """
    high, low = max(home, away), min(home, away)
    return high >= 6 and (high - low >= 2 or (high, low) == (7, 6))


def _kickoff(start: datetime, known: bool) -> str | None:
    """A match's start time, or None for ESPN's placeholder.

    Args:
        start: ESPN's start time, in UTC.
        known: ESPN's ``timeValid``.

    Returns:
        The time in ISO 8601, or None when ESPN says that it isn't valid, or it is exactly
        midnight in New York.
    """
    local = start.astimezone(NEW_YORK)
    return start.isoformat() if known and (local.hour, local.minute) != (0, 0) else None


def _match(found: Mapping[str, Any], event: Mapping[str, Any]) -> dict[str, Any] | None:
    """One finished match as a row.

    Args:
        found: ESPN's competition.
        event: ESPN's tournament.

    Returns:
        The row, or None when the match isn't finished, doesn't have two named players, doesn't
        have one winner, or has a date outside its tournament (:data:`SLACK`).
    """
    ended = ENDED.get(found["status"]["type"]["name"])
    players = {}
    for side in found["competitors"]:
        name = side.get("athlete", {}).get("displayName", "")
        players[RENAMED.get(name, name)] = side
    won = [name for name, side in players.items() if side.get("winner")]
    if ended is None or len(players) != 2 or "" in players or len(won) != 1:
        return None
    home, away = sides(*players)
    games = [[int(s["value"]) for s in players[p].get("linescores", [])] for p in (home, away)]
    start = datetime.fromisoformat(found["date"]).astimezone(UTC)
    first, last = (date.fromisoformat(event[end][:10]) for end in ("date", "endDate"))
    if not first - SLACK <= start.date() <= last + SLACK:
        return None
    # ESPN can give one player a set more than the other, so the pairs stop at the shorter list.
    pairs = zip(*games, strict=False)  # pragma: no mutate
    return {
        "division": DIVISION, "season": str(event["season"]["year"]),
        "date": start.date().isoformat(),
        "kickoff": _kickoff(start, bool(found.get("timeValid"))), "home": home, "away": away,
        "home_goals": int(won == [home]), "away_goals": int(won == [away]),
        "home_games": games[0], "away_games": games[1], "ended": ended,
        "full_sets": sum(_full(h, a) for h, a in pairs),
        "tournament": event["name"], "round": found.get("round", {}).get("displayName"),
        "odds": {},
    }  # fmt: skip


def rows(reply: Mapping[str, Any]) -> list[dict[str, Any]]:
    """One season's finished men's singles matches, as match rows.

    Args:
        reply: The reply's JSON (:func:`fetch`).

    Returns:
        One row for each match, in ESPN's order. A row has the division, the season, the date, the
        start time in UTC (or None), the players as ``home`` and ``away``, the result, the games
        of each set, how the match ended, its full sets, the tournament, the round (None when ESPN
        gives none) and empty ``odds``. ESPN lists some matches twice: in the same round of a
        tournament, or on the same day in two tournaments. Only the first of them is kept.
    """
    out: dict[tuple[str, str, str], dict[str, Any]] = {}
    seen = set()
    skipped = 0
    for event in reply.get("events", []):
        for group in event.get("groupings", []):
            if group["grouping"].get("slug") != SINGLES:
                continue
            for found in group["competitions"]:
                try:
                    row = _match(found, event)
                except (KeyError, TypeError, ValueError, AttributeError):
                    # One malformed match must not reject the whole season (#4027).
                    skipped += 1
                    continue
                if row is None:
                    continue
                meeting = (event["id"], row["round"], row["home"], row["away"])
                if meeting not in seen:
                    out.setdefault(football.key(row), row)
                seen.add(meeting)
    if skipped:
        log.warning("%s: skipped %d malformed match(es)", DIVISION, skipped)
    return list(out.values())


def pull(root: Path, years: Iterable[int], *, get: Callable[[int], dict[str, Any]] = fetch,
         pause: float = PAUSE, sleep: Callable[[float], None] = time.sleep,
         clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> list[str]:  # fmt: skip
    """Pull each season from ESPN and keep its rows in a store's ATP file, slowly.

    Args:
        root: The store's root: the Volume's mount, or a local folder.
        years: The seasons.
        get: Reads one season (:func:`fetch`).
        pause: The seconds to wait before each season after the first.
        sleep: Waits (``time.sleep``).
        clock: The time now, which stamps each season's rows as pulled.

    Returns:
        One line for each season: its matches and how many rows were new or changed.
    """
    years = list(years)
    progress = Progress("ESPN ATP seasons", len(years))
    before = {football.key(r): r for r in football.read(root, DIVISION, clock())}
    lines = []
    for i, year in enumerate(years):
        if i:
            sleep(pause)
        found = [football.carry(r, before.get(football.key(r))) for r in rows(get(year))]
        kept = football.save(root, DIVISION, found, clock())
        lines.append(f"{DIVISION} {year}: {len(found)} matches, {kept} new or changed")
        progress.step()
    return lines
