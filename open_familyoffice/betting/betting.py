"""First-class evaluator for fixed-odds sports betting strategies (#742).

Replays a betting strategy match-by-match on pre-match odds into daily bankroll returns.
Judges that series with :func:`verdict.judge` using DSR, StepM against cash, and a planted
look-ahead oracle. Bookmaker margin (Shin's method, :mod:`odds`) is the cost model. Proper
scoring vs closing odds, CLV, and random/favourite benchmarks come from :mod:`betting_checks`.

A two-way market, such as AFL's, has no draw price (:mod:`sports.matches`, #3508). The replay
reads each match's prices with :meth:`Match.quote`. It settles a bet with :func:`payoff`, so a
dead heat pays half the stake at the price. It scores only the home and away outcomes.

A division such as ATP has closing prices only. A rule decides on it at the start of a match and
bets at the closing price (``sports.matches.AT_START``, #3982). Such a bet has no CLV.
"""

from __future__ import annotations

import importlib
import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.betting import odds
from open_familyoffice.betting.betting_checks import extra_reports
from open_familyoffice.costs import cash
from open_familyoffice.data import atp, kalshi_matches
from open_familyoffice.data.markets import afl, football
from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.harness import CAPITAL, Family, FamilyOf
from open_familyoffice.evaluation.stats import scoring
from open_familyoffice.evaluation.verdict import Case, judge
from open_familyoffice.sports import matches as sports
from open_familyoffice.units import Registry, Strategy

# The match types live in sports.matches (#3508). They stay importable from here as before.
OUTCOMES = sports.OUTCOMES
Bet = sports.Bet
Forecast = sports.Forecast
Match = sports.Match
from_row = sports.from_row
payoff = sports.payoff
settle = sports.settle
two_way_scores = sports.two_way_scores

DATASET = "football-data"  # match-table dataset id in registry/datasets/
# Every dataset whose series are match tables, not bars. They are football-data, AFL Tables
# (#3508), ESPN's ATP matches (#3930) and Kalshi's quotes on football matches (#3719).
MATCH_DATASETS = (DATASET, afl.DATASET, atp.DATASET, kalshi_matches.DATASET)
MARKET = "sports betting"  # ticker market for betting strategies
UNIT_STAKE = 0.01  # default bankroll share per unit stake (1%)
CLOSING_BOOKS = ("PS", "Avg", "B365")  # closing-line priority (Pinnacle sharpest, #726)
PRE_BOOKS = ("Avg", "PS", "B365", "Max", "WH", "BFE", "BW")  # fallback pre-match books


StepFn = Callable[
    [Sequence[Match], Sequence[Match], Mapping[str, Any], Any],
    tuple[Sequence[Forecast], Any],
]


@dataclass(frozen=True)
class Replay:
    """Outputs of a causal match-by-match betting replay."""

    times: tuple[str, ...]
    returns: tuple[float, ...]
    bills: tuple[float, ...]
    bill_gaps: tuple[int, int]
    exposures: tuple[float, ...]
    costs: float
    bets: int
    units_staked: float
    unit_pnls: tuple[float, ...]
    model_log: tuple[float, ...]
    closing_log: tuple[float, ...]
    model_brier: tuple[float, ...]
    closing_brier: tuple[float, ...]
    clvs: tuple[float, ...]
    random_rois: tuple[float, ...]
    margins: tuple[float, ...]
    favourite_rois: tuple[float, ...]
    oracle_caught: bool
    bet_odds: tuple[float, ...] = ()
    bet_stakes: tuple[float, ...] = ()
    pool_outcomes: tuple[tuple[float, float], ...] = ()


def is_betting(registry: Registry, strategy: Strategy) -> bool:
    """Whether ``strategy`` trades sports-betting match tables rather than price bars.

    Args:
        registry: The loaded registry.
        strategy: The strategy unit.

    Returns:
        True when every ticker of ``strategy`` is in :data:`MARKET`.
    """
    return bool(strategy.tickers) and all(
        registry.tickers[t].market == MARKET for t in strategy.tickers
    )


def step_for(strategy: Strategy) -> StepFn | None:
    """Load the ``step`` function of a coded betting strategy module.

    Args:
        strategy: The strategy unit.

    Returns:
        Its ``step`` callable, or None when no module exists.
    """
    root = Path(__file__).parents[1] / "strategies"
    if (found := next(root.rglob(f"{strategy.id.replace('-', '_')}.py"), None)) is None:
        return None
    rel = ".".join(found.relative_to(root).with_suffix("").parts)
    module: Any = importlib.import_module(f"open_familyoffice.strategies.{rel}")
    fn: StepFn | None = getattr(module, "step", None)
    return fn


def load_matches(root: Path, divisions: Sequence[str], when: datetime) -> list[Match]:
    """Read completed matches across ``divisions`` from ``root`` as known at ``when``.

    When the store has Kalshi's quotes of a division, its matches also have Kalshi's net odds
    (:func:`kalshi_matches.with_prices`, #3719).

    Args:
        root: Store root containing ``matches/<division>.jsonl``.
        divisions: Division codes, such as ``("E0", "E1", "E2", "E3")``.
        when: Point-in-time cutoff for :func:`football.read`.

    Returns:
        Completed matches sorted by ``(played, division, home, away)``.
    """
    football.require(root, divisions)  # a division with no file raises FileNotFoundError
    found = [
        m
        for div in divisions
        for row in kalshi_matches.with_prices(
            football.read(root, div, when), kalshi_matches.read(root, div)
        )
        if (m := from_row(row)).outcome is not None
    ]
    found.sort(key=lambda m: (m.played, m.division, m.home, m.away))
    return found


def _closing_probs(match: Match) -> tuple[float, float, float] | None:
    """De-margined closing probabilities from the sharpest available closing book.

    Args:
        match: Completed match with odds.

    Returns:
        Shin-de-margined ``(p_home, p_draw, p_away)``, or None if no closing book exists. In
        a two-way market (:attr:`Match.priced`) the draw's probability is 0.
    """
    for book in CLOSING_BOOKS:
        prices = match.quote(book, football.CLOSING)
        if prices is not None and sum(1.0 / p for p in prices) >= 1.0:
            probs, _ = odds.probabilities(prices)
            found = dict(zip(match.priced, probs, strict=True))
            return found[0], found.get(1, 0.0), found[2]
    return None


def _pre_prices(match: Match, preferred: str) -> tuple[str, tuple[float, ...]] | None:
    """Pre-match odds for ``preferred``, falling back across :data:`PRE_BOOKS`.

    Args:
        match: Match with pre-match odds.
        preferred: Preferred bookmaker code.

    Returns:
        The bookmaker's code, and its odds of each outcome in :attr:`Match.priced`, such as
        ``("Avg", (o_home, o_draw, o_away))``. None if unavailable.
    """
    for book in (preferred, *(b for b in PRE_BOOKS if b != preferred)):
        prices = match.quote(book, football.PRE)
        if prices is not None and sum(1.0 / p for p in prices) >= 1.0:
            return book, prices
    return None


def _oracle_probe(history: Sequence[Match], upcoming: Sequence[Match], day: date) -> bool:
    """Return True when the planted look-ahead oracle sees no result and no closing odds.

    How a tennis match ended is part of its result, so the oracle reads that too (#3982).

    Args:
        history: Past matches passed to the strategy.
        upcoming: Upcoming fixtures passed to the strategy.
        day: Current calendar date.

    Returns:
        True when neither ``history`` nor ``upcoming`` leaks future data.
    """
    if any(m.played >= day for m in history):
        return False
    return all(
        m.home_goals is None
        and m.away_goals is None
        and (m.ended, m.full_sets) == (atp.COMPLETED, 0)
        and not any(f".{football.CLOSING}." in k for k in m.odds)
        for m in upcoming
    )


def _settle_bet(
    bet: Bet, match: Match, wager: float, closing: tuple[float, float, float] | None
) -> tuple[float, float, float, float | None]:
    """Settle one bet against the match result and compute its Shin vig and CLV.

    Args:
        bet: The placed pre-match bet.
        match: Completed match record.
        wager: Stake in currency.
        closing: Shin de-margined closing probabilities, or None.

    Returns:
        ``(pnl_currency, vig_currency, unit_pnl, clv)``. The P&L is :func:`payoff`'s, so a
        dead heat in a two-way market pays half the stake at the price. The CLV is None with no
        closing line, and for a bet at the start of a match (:attr:`Match.at_start`).

    Raises:
        ValueError: Invalid outcome/stake or odds mismatching the pre-match price.
    """
    if bet.outcome not in (0, 1, 2) or bet.stake <= 0:
        raise ValueError(f"invalid bet {bet}")
    key = f"{bet.bookmaker}.{football.PRE}.{OUTCOMES[bet.outcome]}"
    pre_price = match.odds.get(key)
    if pre_price is None or not math.isclose(bet.odds, pre_price, rel_tol=1e-9):
        raise ValueError(f"bet odds {bet.odds} do not match pre-match price {key}={pre_price}")
    unit = payoff(match, bet.outcome, bet.odds, bet.bookmaker)
    pnl, unit_pnl = wager * unit, bet.stake * unit
    prices = match.quote(bet.bookmaker, football.PRE)
    void = match.void(bet.bookmaker)  # a void bet returns the stake, so it pays no margin
    # Prices that sum to exactly 1 have no margin, so a mutant of >= is equivalent.
    quoted = prices is not None and sum(1.0 / p for p in prices) >= 1.0  # pragma: no mutate
    if prices is not None and quoted and not void:
        fair, _ = odds.probabilities(prices)
        vig = wager * max(0.0, 1.0 - bet.odds * fair[match.priced.index(bet.outcome)])
    else:
        vig = 0.0
    if closing is None or match.at_start:
        return pnl, vig, unit_pnl, None
    clv = bet.odds * closing[bet.outcome] - 1.0
    return pnl, vig, unit_pnl, clv


def _group_dates(ordered: Sequence[Match]) -> list[tuple[date, int, int]]:
    """Index slices ``(day, start, end)`` grouping sorted matches by calendar date.

    Args:
        ordered: Matches sorted by ``played``.

    Returns:
        List of ``(date, start_index, end_index)`` slices.
    """
    dates: list[tuple[date, int, int]] = []
    i = 0
    while i < len(ordered):
        d, j = ordered[i].played, i + 1
        while j < len(ordered) and ordered[j].played == d:
            j += 1
        dates.append((d, i, j))
        i = j
    return dates


def replay(  # long-function: one causal match-date loop settling forecasts and bankroll
    matches: Sequence[Match],
    step: StepFn,
    params: Mapping[str, Any],
    bill_records: Sequence[dict[str, Any]] = (),
    capital: float = CAPITAL,
    unit_stake: float = UNIT_STAKE,
    *,
    feed_blind: Callable[[Match], Match] = Match.blind,
) -> Replay:
    """Replay a betting strategy causally over ``matches`` into daily bankroll returns.

    Args:
        matches: Completed matches sorted by date.
        step: Strategy callable ``(history, upcoming, params, state) -> (forecasts, state)``.
        params: Strategy parameters.
        bill_records: Optional FRED bill-rate records for idle cash return.
        capital: Starting bankroll in currency.
        unit_stake: Bankroll share risked per 1-unit bet.
        feed_blind: Transforms each upcoming match before passing to ``step``.

    Returns:
        The :class:`Replay` containing daily returns, scores, CLV, and benchmark figures.

    Raises:
        ValueError: Fewer than 2 active forecast dates.
    """
    ordered = sorted(
        (m for m in matches if m.outcome is not None),
        key=lambda m: (m.played, m.division, m.home, m.away),
    )
    # PRE_BOOKS[0] is "Avg", so mutating the fallback string produces the same lookup.
    preferred_book = str(params.get("bookmaker", "Avg"))  # pragma: no mutate, equivalent
    state, oracle_ok = None, True
    raw_days: list[tuple[datetime, list[Forecast], dict[tuple[str, str, str], Match]]] = []
    # Run the strategy causally day-by-day, starting the return series on the first forecast day.
    for d, start, end in _group_dates(ordered):
        history, day_matches = ordered[:start], ordered[start:end]
        upcoming = [feed_blind(m) for m in day_matches]
        oracle_ok = oracle_ok and _oracle_probe(history, upcoming, d)
        forecasts, state = step(history, upcoming, params, state)
        if forecasts or raw_days:
            raw_days.append((datetime(d.year, d.month, d.day, tzinfo=UTC), list(forecasts),
                             {m.key: m for m in day_matches}))  # fmt: skip
    if len(raw_days) < 2:
        raise ValueError(f"{len(raw_days)} active date(s): a betting run needs at least 2")
    day_times = [t for t, _, _ in raw_days]
    cash_map = cash.bill_returns(bill_records, day_times)
    times, returns, bills, exposures = [], [], [], []
    unit_pnls, clvs, random_rois, margins, fav_rois = [], [], [], [], []
    model_log, closing_log, model_brier, closing_brier = [], [], [], []
    bet_odds, bet_stakes = [], []
    pool_outcomes: list[tuple[float, float]] = []
    costs, bets_count, units_staked, equity = 0.0, 0, 0.0, capital
    for t, forecasts, by_key in raw_days:
        bill, day_pnl, day_staked = cash_map.get(t, 0.0), 0.0, 0.0
        for m in by_key.values():
            if m.outcome is not None and (mp := _pre_prices(m, preferred_book)) is not None:
                # mp has one price for each outcome, so a mutant of strict is equivalent.
                priced = zip(m.priced, mp[1], strict=True)  # pragma: no mutate
                pool_outcomes.extend((p, payoff(m, i, p, mp[0])) for i, p in priced)
        for fc in forecasts:
            match = by_key.get(fc.match_key)
            if match is None or match.outcome is None:
                continue
            actual, closing = match.outcome, _closing_probs(match)
            # A two-way market scores two outcomes, so a dead heat has none to score.
            probs = two_way_scores(fc.probs) if match.two_way else fc.probs
            # A walkover has no result to score a forecast on.
            played = match.ended != atp.WALKOVER
            if played and closing is not None and actual in match.priced:
                model_log.append(scoring.log_score(probs, actual))
                closing_log.append(scoring.log_score(closing, actual))
                model_brier.append(scoring.brier(probs, actual))
                closing_brier.append(scoring.brier(closing, actual))
            quote = _pre_prices(match, preferred_book)
            if quote is not None:
                book, pre = quote
                margins.append(1.0 - 1.0 / sum(1.0 / p for p in pre))
                quoted = dict(zip(match.priced, pre, strict=True))
                random_rois.append(statistics.fmean(payoff(match, i, p, book)
                                                    for i, p in quoted.items()))  # fmt: skip
                fav = min(quoted, key=quoted.__getitem__)
                fav_rois.append(payoff(match, fav, quoted[fav], book))
            for bet in fc.bets:
                if equity <= 0:
                    break
                wager = min(bet.stake * unit_stake * equity, max(equity - day_staked, 0.0))
                if wager <= 0:
                    continue
                pnl, vig, u_pnl, clv = _settle_bet(bet, match, wager, closing)
                day_pnl, day_staked, costs = day_pnl + pnl, day_staked + wager, costs + vig
                bets_count, units_staked = bets_count + 1, units_staked + bet.stake
                unit_pnls.append(u_pnl)
                bet_odds.append(bet.odds)
                bet_stakes.append(bet.stake)
                if clv is not None:
                    clvs.append(clv)
        # Idle cash earns the bill rate; staked capital earns the betting P&L.
        after = equity + max(equity - day_staked, 0.0) * bill + day_pnl
        times.append(t.isoformat())
        returns.append((max(after, 0.0) / equity - 1.0) if equity > 0 else 0.0)
        bills.append(bill)
        exposures.append((day_staked / equity) if equity > 0 else 0.0)
        equity = max(after, 0.0)
    return Replay(
        tuple(times), tuple(returns), tuple(bills) if cash_map else (),
        cash.gaps(cash_map, day_times), tuple(exposures), costs, bets_count, units_staked,
        tuple(unit_pnls), tuple(model_log), tuple(closing_log), tuple(model_brier),
        tuple(closing_brier), tuple(clvs), tuple(random_rois), tuple(margins),
        tuple(fav_rois), oracle_ok, tuple(bet_odds), tuple(bet_stakes), tuple(pool_outcomes),
    )  # fmt: skip


def evaluate(
    strategy: Strategy,
    matches: Sequence[Match],
    step: StepFn,
    at: datetime,
    *,
    bill_records: Sequence[dict[str, Any]] = (),
    capital: float = CAPITAL,
    seed: int = 0,
    family: Family | FamilyOf | None = None,
    feed_blind: Callable[[Match], Match] = Match.blind,
) -> Evaluation:
    """Evaluate a betting strategy and return a standard :class:`Evaluation` with verdict.

    Args:
        strategy: The strategy unit.
        matches: Completed match records from :func:`load_matches`.
        step: The strategy's ``step`` callable.
        at: Evaluation timestamp, UTC.
        bill_records: Optional FRED bill-rate lines for the cash benchmark.
        capital: Starting bankroll in currency.
        seed: Random seed for StepM.
        family: Other trials in the strategy's family, or callable producing them.
        feed_blind: Transform applied to upcoming matches (overridden in oracle tests).

    Returns:
        The :class:`Evaluation` record with verdict, checks, betting scores, and daily series.
    """
    unit_stake = float(strategy.parameters.get("unit_stake", UNIT_STAKE))
    rep = replay(matches, step, strategy.parameters, bill_records, capital, unit_stake,
                 feed_blind=feed_blind)  # fmt: skip
    bench = rep.bills if rep.bills else (0.0,) * len(rep.returns)
    # bench has one row per return, so a mutant of strict is equivalent.
    pairs = zip(rep.returns, bench, strict=True)  # pragma: no mutate
    excess = statistics.fmean(r - b for r, b in pairs)
    given = family(rep.times, rep.returns, rep.bills) if callable(family) else family
    others, variance = given if given else ([], 0.0)
    mean_exp = statistics.fmean(rep.exposures)
    case = Case(
        "strategies", strategy.id, at.isoformat(), rep.times[0], rep.times[-1],
        [*others, list(rep.returns)], len(others), variance, bench, excess, rep.oracle_caught,
        seed=seed, lags=min(5, len(rep.returns) - 1), block=min(5, len(rep.returns)),
        pbo_blocks=16 if len(rep.returns) >= 16 else None,
        exposure=mean_exp, cash_benchmark=True, bills=rep.bills, bets=rep.bets,
        times=rep.times,  # the monthly test of the excess check reads its months (#3583)
    )  # fmt: skip
    base = judge(case)
    series = tuple((rep.times[k], rep.returns[k], bench[k]) for k in range(len(rep.returns)))
    extra_m, extra_c = extra_reports(rep, capital, mean_exp, seed=seed)
    # The bills go in the record, as the harness's do, so its ratios are over them (#1534).
    return replace(base, metrics={**base.metrics, **extra_m}, checks=base.checks + extra_c,
                   series=series, bills=rep.bills, exposures=rep.exposures)  # fmt: skip
