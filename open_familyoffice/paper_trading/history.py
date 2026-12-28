"""The match history that a live rule reads, kept up to date by the hourly tick (#3977, #4334).

Some rules read the last matches of each team. AFL Tables has the AFL's, and football-data.co.uk
has the football divisions'. ``pull-afl`` and ``pull-matches`` pull them by hand. A paper trade on
an old history gives a wrong bet or no bet. ``afl-short-break-fade``, for example, counts the days
since each team's last match. This module does two things about that:

- **The pull.** The odds table has the matches that the tick quoted. So it says which matches the
  history must have. :func:`pull` pulls a season when one of its matches has finished and has no
  result. It does so only for a division that a live strategy holds.
  :mod:`sports.season_files` reads the other registered football divisions once a day (#2612).
- **The report.** A source can be late, or a pull can fail. football-data posts a result some days
  after the match. The strategy still decides, and :func:`note` counts the matches that it decided
  on a history with a gap. It also counts those with a team that has no result in the history.
  Such a team can be a new club whose two names :mod:`football_teams` doesn't join.

**When a strategy goes live.** The tick quotes every AFL match before it is played
(``paper_trading.betting.STANDING``). It quotes a football division only while a live strategy
holds it. The odds table can't show the matches before that. So the tick pulls a football
division in two more cases: it never pulled it, or its newest result is older than :data:`STALE`.
In August this can ask for a season that football-data has no file of yet, which is no failure. A
season with a finished match must have its file.

A match that was called off after its last quote has no result either. It counts as a gap for
:data:`LOOKBACK`, which costs one request in each :data:`RESULTS_EVERY`.
"""

from __future__ import annotations

import urllib.error
from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from datetime import date, datetime, timedelta
from functools import partial
from typing import Any

from open_familyoffice.betting.betting import DATASET
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import afl, football
from open_familyoffice.paper_trading.at_start import RESULTS_EVERY, logged
from open_familyoffice.paper_trading.fixtures import fixture
from open_familyoffice.sports.matches import AT_START, Match
from open_familyoffice.store.store import Store, series_key
from open_familyoffice.units import Source

FINISHED_AFTER = timedelta(hours=4)  # after its start, a match has ended: most take under 3 hours
LOOKBACK = timedelta(days=28)  # how old a match can be and still count as a gap
STALE = timedelta(days=7)  # a football history with no newer result is pulled before a decision
NO_FILE = 404  # the HTTP status of a season that football-data has no file of
NEAR = timedelta(days=1)  # how far a row's date at the venue can be from the quote's UTC date

Pages = Callable[[int], list[dict[str, Any]]]  # one season's matches (afl.season_rows)
Files = Callable[[str, str], str]  # reads one division's season file (football.fetch)
Quoted = tuple[datetime, Match]  # a quoted match's kick-off, and the match
Row = Mapping[str, Any]  # a match row (football.read)


def source(division: str) -> Source:
    """The series under which the tick logs its pulls of a division's history.

    Args:
        division: The division's code.

    Returns:
        The source, such as ``football-data`` and ``P1``.
    """
    return Source(afl.DATASET if division == afl.DIVISION else DATASET, division)


def key(division: str) -> str:
    """The key of :func:`source` in the tick's statuses.

    Args:
        division: The division's code.

    Returns:
        The key, such as "football-data/P1".
    """
    return series_key(source(division))


def _quotes(store: Store, division: str) -> dict[str, Quoted]:
    """Each match of a division that a pull quoted, at its newest kick-off.

    Args:
        store: The store, with the odds table.
        division: The division's code.

    Returns:
        The kick-off and the match, with the history's team names, by the event's id.
    """
    return {row["id"]: (datetime.fromisoformat(row["kickoff"]), fixture(row, division))
            for row in odds_api.read(store.root, odds_api.ODDS, division)}  # fmt: skip


def _results(store: Store, division: str, now: datetime) -> list[Row]:
    """The rows of a division's history that have a result.

    Args:
        store: The store, with the match rows.
        division: The division's code.
        now: The tick's time.

    Returns:
        The rows.
    """
    return [r for r in football.read(store.root, division, now) if r["home_goals"] is not None]


def _teams(match: Match) -> frozenset[str]:
    """A match's two teams, in no order, because a final can have no home side.

    Args:
        match: The match.

    Returns:
        The teams' names.
    """
    return frozenset((match.home, match.away))


def _gaps(results: Iterable[Row], found: Iterable[Quoted], now: datetime) -> list[Quoted]:
    """The quoted matches that have no result in the history.

    Args:
        results: The history's rows (:func:`_results`).
        found: The quoted matches to look for.
        now: The tick's time.

    Returns:
        Those that started at most :data:`LOOKBACK` ago and have no result, in their order.
    """
    played: dict[frozenset[str], list[date]] = {}
    for row in results:
        teams = frozenset((row["home"], row["away"]))
        played.setdefault(teams, []).append(date.fromisoformat(row["date"]))
    return [(kickoff, match) for kickoff, match in found
            if now - kickoff <= LOOKBACK
            and not any(abs(day - match.played) <= NEAR
                        for day in played.get(_teams(match), []))]  # fmt: skip


def _save(store: Store, division: str, played: Collection[str], coming: Collection[str],
          now: datetime, files: Files) -> None:  # fmt: skip
    """Pull a football division's seasons and keep their rows.

    Args:
        store: The store.
        division: The division's code.
        played: The seasons with a finished match that has no result, such as "2627".
        coming: The seasons of the coming matches. One may have no file yet.
        now: The tick's time.
        files: Reads one division's season file (:func:`football.fetch`).

    Raises:
        urllib.error.HTTPError: The site refused a file, or has no file of a ``played`` season.
    """
    for season in sorted({*played, *coming}):
        try:
            text = files(division, season)
        except urllib.error.HTTPError as error:
            if error.code != NO_FILE or season in played:
                raise
            continue
        football.save(store.root, division, football.rows(text, division, season), now)


def pull(store: Store, division: str, now: datetime, pages: Pages, files: Files) -> str:
    """Pull a division's season when its history lacks a finished match, and log the pull.

    Args:
        store: The store.
        division: The division's code.
        now: The tick's time.
        pages: Reads one season's matches from AFL Tables (:func:`afl.season_rows`).
        files: Reads one division's season file of football-data (:func:`football.fetch`).

    Returns:
        "ok", "not due", or why the pull failed. A failed pull waits for
        :data:`RESULTS_EVERY` too.
    """
    last = store.last_pull(source(division))
    if last is not None and now - last < RESULTS_EVERY:
        return "not due"
    quotes = _quotes(store, division).values()
    if not quotes:
        return "not due"  # pragma: no mutate, equivalent: it only saves reading the history
    results = _results(store, division, now)
    ended = [q for q in quotes if q[0] + FINISHED_AFTER <= now]
    played = {match.season for _, match in _gaps(results, ended, now)}
    coming: set[str] = set()
    if division != afl.DIVISION:
        newest = max((date.fromisoformat(r["date"]) for r in results), default=date.min)
        if last is None or now.date() - newest > STALE:
            coming = {match.season for kickoff, match in quotes if kickoff > now}
    if not played and not coming:
        return "not due"
    if division == afl.DIVISION:
        years = sorted(int(s) for s in played)
        work = partial(afl.pull, store.root, years, get=pages, clock=lambda: now)
        return logged(store, source(division), now, work)
    save = partial(_save, store, division, played, coming, now, files)
    return logged(store, source(division), now, save)


def behind(store: Store, division: str, events: Collection[str], now: datetime) -> tuple[int, int]:
    """How many decided matches of a division have a history with a gap.

    Args:
        store: The store, after this tick's pulls.
        division: The division's code.
        events: The events decided now.
        now: The tick's time.

    Returns:
        ``(late, unknown)``: the matches with a team whose earlier match has no result, and the
        matches with a team that has no result at all. A match can count in both. An event that
        isn't in the division's odds table doesn't count.
    """
    quotes = _quotes(store, division)
    decided = [quotes[e] for e in events if e in quotes]
    if not decided:
        return 0, 0  # pragma: no mutate, equivalent: it only saves reading the history
    results = _results(store, division, now)
    known = {r[side] for r in results for side in ("home", "away")}
    gaps = _gaps(results, quotes.values(), now)
    late = sum(any(earlier < kickoff and _teams(gap) & _teams(match) for earlier, gap in gaps)
               for kickoff, match in decided)  # fmt: skip
    return late, sum(not _teams(match) <= known for _, match in decided)


def note(store: Store, divisions: Sequence[str], events: Collection[str], now: datetime) -> str:
    """What a strategy's status says about the gaps in the history that it decided on.

    Args:
        store: The store, after this tick's pulls.
        divisions: The strategy's divisions. One that decides at the start of a match
            (``matches.AT_START``) has its own results (:mod:`at_start`), and is left out.
        events: The events decided now.
        now: The tick's time.

    Returns:
        The text, which starts with "; ", or "" when there is no gap.
    """
    if not events:
        return ""  # pragma: no mutate, equivalent: it only saves reading the odds tables
    found = [behind(store, d, events, now) for d in divisions if d not in AT_START]
    late, unknown = sum(n for n, _ in found), sum(n for _, n in found)
    text = f" of {len(events)} quoted matches have a team with no result "
    return ((f"; {late}{text}of an earlier match" if late else "")
            + (f"; {unknown}{text}in the history" if unknown else ""))  # fmt: skip
