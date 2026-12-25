"""The AFL match history that a live rule reads, kept up to date by the hourly tick (#3977).

An AFL rule reads the last matches of each team. AFL Tables has them, and ``pull-afl`` pulls them
by hand. A paper trade on an old history gives a wrong bet or no bet. ``afl-short-break-fade``, for
example, counts the days since each team's last match. This module does two things about that:

- **The pull.** The tick pulls the odds of every AFL match before it is played
  (``paper_trading.betting.STANDING``). So the odds table says which matches the history must have.
  When one has finished and has no row, and a live strategy holds the AFL, :func:`pull` pulls that
  season from AFL Tables. AFL Tables has no page of a season before its first match, and this rule
  never asks for one.
- **The report.** AFL Tables can be late, or a pull can fail. The strategy still decides, and
  :func:`behind` counts the matches that it decided on a history with a gap.

A match that was called off after its last quote has no row either. It counts as a gap for
:data:`LOOKBACK`, which costs one request in each :data:`RESULTS_EVERY`.

The football divisions have no such pull yet, and The Odds API's names of their teams don't join
the history (#4334).
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable
from datetime import date, datetime, timedelta

from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import afl, football
from open_familyoffice.paper_trading.at_start import RESULTS_EVERY, logged
from open_familyoffice.paper_trading.fixtures import fixture
from open_familyoffice.sports.matches import Match
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source

RESULTS = Source(afl.DATASET, afl.DIVISION)  # the series under which the tick logs its pulls
FINISHED_AFTER = timedelta(hours=4)  # after its start, a match has ended: most take under 3 hours
LOOKBACK = timedelta(days=28)  # how old a match can be and still count as a gap
NEAR = timedelta(days=1)  # how far a row's date at the venue can be from the quote's UTC date

Pages = Callable[[int], str]  # reads one season's page (afl.fetch)
Quoted = tuple[datetime, Match]  # a quoted match's kick-off, and the match


def _quotes(store: Store) -> dict[str, Quoted]:
    """Each AFL match that a pull quoted, at its newest kick-off.

    Args:
        store: The store, with the odds table.

    Returns:
        The kick-off and the match, with AFL Tables' team names, by the event's id.
    """
    return {row["id"]: (datetime.fromisoformat(row["kickoff"]), fixture(row, afl.DIVISION))
            for row in odds_api.read(store.root, odds_api.ODDS, afl.DIVISION)}  # fmt: skip


def _teams(match: Match) -> frozenset[str]:
    """A match's two teams, in no order, because a final can have no home side.

    Args:
        match: The match.

    Returns:
        The teams' names.
    """
    return frozenset((match.home, match.away))


def _gaps(store: Store, found: Iterable[Quoted], now: datetime) -> list[Quoted]:
    """The quoted matches that have no row in the history.

    Args:
        store: The store, with the match rows.
        found: The quoted matches to look for.
        now: The tick's time.

    Returns:
        Those that started at most :data:`LOOKBACK` ago and have no row, in their order.
    """
    recent = [(kickoff, match) for kickoff, match in found if now - kickoff <= LOOKBACK]
    if not recent:
        return []  # pragma: no mutate, equivalent: it only saves reading the history
    played: dict[frozenset[str], list[date]] = {}
    for row in football.read(store.root, afl.DIVISION, now):
        teams = frozenset((row["home"], row["away"]))
        played.setdefault(teams, []).append(date.fromisoformat(row["date"]))
    return [(kickoff, match) for kickoff, match in recent
            if not any(abs(day - match.played) <= NEAR
                       for day in played.get(_teams(match), []))]  # fmt: skip


def pull(store: Store, now: datetime, get: Pages) -> str:
    """Pull AFL Tables' season when a finished match has no row, and log the pull.

    Args:
        store: The store.
        now: The tick's time.
        get: Reads one season's page (:func:`afl.fetch`).

    Returns:
        "ok", "not due", or why the pull failed. A failed pull waits for
        :data:`RESULTS_EVERY` too.
    """
    last = store.last_pull(RESULTS)
    if last is not None and now - last < RESULTS_EVERY:
        return "not due"
    ended = [q for q in _quotes(store).values() if q[0] + FINISHED_AFTER <= now]
    seasons = sorted({int(match.season) for _, match in _gaps(store, ended, now)})
    if not seasons:
        return "not due"
    return logged(store, RESULTS, now,
                  lambda: afl.pull(store.root, seasons, get=get, clock=lambda: now))  # fmt: skip


def behind(store: Store, events: Collection[str], now: datetime) -> int:
    """How many decided AFL matches have a team whose earlier match has no row in the history.

    Args:
        store: The store, after this tick's pulls.
        events: The events decided now.
        now: The tick's time.

    Returns:
        The number of matches. An event that isn't in the AFL's odds table doesn't count.
    """
    quotes = _quotes(store)
    decided = [quotes[e] for e in events if e in quotes]
    if not decided:
        return 0  # pragma: no mutate, equivalent: it only saves reading the history
    gaps = _gaps(store, quotes.values(), now)
    return sum(any(earlier < kickoff and _teams(gap) & _teams(match) for earlier, gap in gaps)
               for kickoff, match in decided)  # fmt: skip
