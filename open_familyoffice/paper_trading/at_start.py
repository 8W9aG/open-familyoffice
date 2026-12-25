"""The paper trade of a division whose rules decide at the start of a match (#3982).

The history of some divisions, such as ATP, has closing prices only (``sports.matches.AT_START``).
Their backtest bets at the closing price, so the paper trade must bet in the last minutes before
the start too. This module gives :mod:`paper_trading.betting` what such a division does its own way:

- **The decision.** A match is decided at the tick in the :data:`START_WITHIN` before its start.
  The tick runs hourly, so each match has one such tick.
- **The odds pull.** That tick pulls the odds, and only of the tournaments with such a match
  (:func:`starting`). A read of the events says which, and it costs no credit. Each hour with a
  start costs 1 credit for each of its tournaments. ``docs/analyses/odds-api-credits.md`` gives the
  credits a month. There is no closing pull, because the price taken is the closing price.
- **The results.** They come from ESPN's match rows, not from The Odds API. Its scores don't say how
  a match ended, and a bookmaker voids some bets on a match that ended early. The tick pulls ESPN's
  season (:func:`pull_results`), which costs no credit. The rows are also the rule's history, so
  the pull comes before a decision too.
- **The settlement.** :func:`settle` finds the bet's match in those rows and says at which
  bookmakers the bet is void (``Match.void``).

A bet stays open while ESPN has no row of its match. ESPN gives a walkover a row. A match that is
never played has none.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.data import atp, odds_api
from open_familyoffice.data.markets import football
from open_familyoffice.data.markets.web import redact
from open_familyoffice.paper_trading import odds_schedule
from open_familyoffice.sports.matches import from_row
from open_familyoffice.store.store import Store, series_key
from open_familyoffice.units import Source

START_WITHIN = timedelta(hours=1)  # a match is decided in this time before its start
RESULTS_EVERY = timedelta(hours=6)  # the least time between two pulls of a results source
# How far ESPN's start of a match can be from the bet's. Rain can move a match by two days,
# and two players can meet again after that. ESPN's time can also be the start of the day's session.
EARLIER, LATER = timedelta(hours=12), timedelta(hours=48)

Seasons = Callable[[int], dict[str, Any]]  # reads one ESPN season (atp.fetch)
RESULTS = Source(atp.DATASET, atp.DIVISION)  # the series under which the tick logs its pulls


def starting(events: Iterable[Mapping[str, Any]], done: Collection[str],
             now: datetime) -> set[str]:  # fmt: skip
    """The sport keys whose odds must be pulled now, to decide a match before its start.

    Args:
        events: The division's upcoming matches (:func:`odds_api.events`).
        done: The events that were quoted in their last hour already (:func:`odds_schedule.quoted`).
        now: The tick's time.

    Returns:
        The Odds API's key of each tournament with a match that starts in the next
        :data:`START_WITHIN` and has no such quote.
    """
    return {e["sport"] for e in events if e["id"] not in done
            and now < datetime.fromisoformat(e["kickoff"]) <= now + START_WITHIN}  # fmt: skip


def logged(store: Store, series: Source, now: datetime, work: Callable[[], object]) -> str:
    """Pull a results source and log the pull. A failed pull waits for the interval too.

    Args:
        store: The store.
        series: The series under which the pull is logged.
        now: The tick's time.
        work: Pulls the source and keeps its rows.

    Returns:
        "ok", or why the pull failed.
    """
    try:
        work()
        status = "ok"
    except Exception as error:  # noqa: BLE001 (one failed pull mustn't stop the tick)
        status = redact(f"error: {type(error).__name__}: {error}")[:300]
    store.log_pull(series, now, status)
    store.pulled(series, now)
    return status


def pull_results(store: Store, bets: Sequence[Mapping[str, Any]], soon: bool, now: datetime,
                 get: Seasons) -> str:  # fmt: skip
    """Pull ESPN's season when a decision or a settlement needs its rows, and log the pull.

    Args:
        store: The store.
        bets: The division's open bets.
        soon: Whether a match is decided in this tick, so that the rule reads the history.
        now: The tick's time.
        get: Reads one season (:func:`atp.fetch`).

    Returns:
        "ok", "not due", or why the pull failed. A pull is due when ``soon``, or when a bet's match
        has started, and the last one was at least :data:`RESULTS_EVERY` ago. A failed pull waits
        for that time too.
    """
    started = {k.year for b in bets if (k := datetime.fromisoformat(b["kickoff"])) <= now}
    last = store.last_pull(RESULTS)
    if not (soon or started) or (last is not None and now - last < RESULTS_EVERY):
        return "not due"
    # A bet of late December can need last year's season in January.
    years = sorted(started | {now.year})
    return logged(store, RESULTS, now,
                  lambda: atp.pull(store.root, years, get=get, clock=lambda: now))  # fmt: skip


def pull(store: Store, division: str, events: Sequence[Mapping[str, Any]],
         bets: Sequence[Mapping[str, Any]], held: bool, due: bool, now: datetime,
         read: Callable[[set[str] | None], str], get: Seasons) -> dict[str, str]:  # fmt: skip
    """Pull the odds and the results that a division needs in this tick.

    Args:
        store: The store.
        division: The division's code.
        events: Its upcoming matches, or none when no live strategy holds it.
        bets: Its open bets.
        held: Whether a live strategy holds it.
        due: Whether its standing pull is due, which reads every tournament.
        now: The tick's time.
        read: Pulls the odds of some sport keys, or of each one for None, and gives the status.
        get: Reads one ESPN season.

    Returns:
        The status of each table by its key, "ok", "not due", or why the pull failed. The results
        have a status only when a live strategy holds the division, or a bet is open.
    """
    quotes = odds_api.read(store.root, odds_api.ODDS, division)
    starts = starting(events, odds_schedule.quoted(quotes, START_WITHIN), now)
    odds = Source(odds_api.DATASET, f"{division}/{odds_api.ODDS}")
    statuses = {series_key(odds): read(None if due else starts) if due or starts else "not due"}
    if held or bets:
        statuses[series_key(RESULTS)] = pull_results(store, bets, bool(starts), now, get)
    return statuses


def _same(one: str, two: str) -> bool:
    """Whether two spellings are one player's name, in any order of its words.

    Args:
        one: A name, such as "Zhang Zhizhen".
        two: Another name, such as "Zhizhen Zhang".

    Returns:
        True when both have the same words (:func:`atp.words`).
    """
    return sorted(atp.words(one)) == sorted(atp.words(two))


def _gap(bet: Mapping[str, Any], row: Mapping[str, Any]) -> timedelta | None:
    """How far a match row's start is from a bet's, when it can be the bet's match.

    Args:
        bet: The bet, with its ``kickoff``.
        row: The match row. With no start time, its date stands for the bet's time on that day.

    Returns:
        The time between the two starts, or None when the row is more than :data:`EARLIER` before
        the bet's start or more than :data:`LATER` after it.
    """
    due = datetime.fromisoformat(bet["kickoff"])
    if row["kickoff"] is None:
        gap = timedelta(days=(datetime.fromisoformat(row["date"]).date() - due.date()).days)
    else:
        gap = datetime.fromisoformat(row["kickoff"]) - due
    return abs(gap) if -EARLIER <= gap <= LATER else None


def settle(store: Store, bets: Sequence[Mapping[str, Any]],
           now: datetime) -> dict[str, dict[str, Any]]:  # fmt: skip
    """The result of each open bet's match that ESPN's rows now have.

    Args:
        store: The store, with the ATP match rows.
        bets: The open bets of one division.
        now: The tick's time.

    Returns:
        ``{"event", "result", "void"}`` by event. The result is "H" or "A", for the sides that the
        bet names. ``void`` lists the bookmakers of the event's bets that return the stake.
    """
    first = min((datetime.fromisoformat(b["kickoff"]) for b in bets), default=now) - EARLIER
    rows = [r for r in football.read(store.root, atp.DIVISION, now)
            if r["date"] >= first.date().isoformat()]  # fmt: skip
    found: dict[str, dict[str, Any]] = {}
    for bet in bets:
        near = []
        for row in rows:
            if (gap := _gap(bet, row)) is None:
                continue
            straight = _same(bet["home"], row["home"]) and _same(bet["away"], row["away"])
            if straight or (_same(bet["home"], row["away"]) and _same(bet["away"], row["home"])):
                near.append((gap, straight, row))
        if not near:
            continue
        _, straight, row = min(near, key=lambda x: x[0])
        won = (row["home_goals"] > row["away_goals"]) == straight  # the bet's home player won
        ended = {"event": bet["event"], "result": "H" if won else "A", "void": []}
        end = found.setdefault(bet["event"], ended)
        if from_row(row).void(bet["bookmaker"]) and bet["bookmaker"] not in end["void"]:
            end["void"].append(bet["bookmaker"])
    return found
