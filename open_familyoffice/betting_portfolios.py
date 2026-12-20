"""Evaluate a portfolio of betting (#1529) or contract strategies, or of mixed kinds (#1709).

A betting strategy or a contract strategy has no price bars, so
:func:`portfolios.evaluate_portfolio` can't run it. Each betting strategy runs alone through
:func:`betting.replay` instead, into its bankroll's returns on its own match dates. Each
contract strategy runs alone through :func:`event_replay.replay`, into its bankroll's daily
returns. In a portfolio that mixes kinds, each price strategy runs alone too, on its own
backtest's market (:mod:`price_sleeves`). This module holds those runs as sleeves of one
bankroll.

- **The calendar** is every date on which a member has a return.
- **A member's return on a date** is its own return when it has one. Before its first date
  and after its last date, its sleeve is cash and earns the bill rate. Between two of its
  dates, its sleeve earns 0, because its next return holds the bill rate for the days between.
- **A rebalance** is at the first date of each period of the portfolio's horizon. It sets each
  sleeve to its weight of the bankroll. Between rebalances, the sleeves drift. Money moved in
  or out of a betting or contract sleeve is cash, so it costs nothing. Money moved in or out
  of a price sleeve pays the venue's costs (:func:`price_sleeves.moving_cost`). The first
  rebalance is free, because each sleeve's own run paid to open its positions. The bankroll
  pays the costs, and the weights then split what is left.
- **The shared pool** doesn't rebalance: each sleeve holds capital only while it is in the
  market (:mod:`pooling.sleeve_pool`, #3482).
- **The weights** are fixed or equal, or a windowed rule of :mod:`portfolio_weights`. A
  windowed rule reads each sleeve's returns less the bill rate on the ``window`` dates before
  the rebalance. A sleeve that bet on none of those dates has excess returns of 0, so it gets
  weight 0.
- **A contribution** uses each sleeve's weight in each period: its value at the start of the
  period over the bankroll's. The sleeves drift, so this weight is not the one set at the
  rebalance. With it, the return contributions sum to the portfolio's mean return (#1546).

The verdict uses the bill rate as the benchmark, as :func:`betting.evaluate` does. A portfolio
of price strategies only is one run of :func:`harness.simulate`, so that its trades net out.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice import betting, betting_checks, cash, event_replay, portfolio_weights
from open_familyoffice.betting import Match, StepFn
from open_familyoffice.evaluation import Check, Estimate, Evaluation
from open_familyoffice.event_contracts import Contract, Signals
from open_familyoffice.harness import CAPITAL
from open_familyoffice.harness_checks import (
    cash_gap_test,
    contract_payoffs,
    contract_portfolio_tax,
    tax_check,
)
from open_familyoffice.pooling.search import deflated
from open_familyoffice.pooling.sleeve_pool import charges, weighed
from open_familyoffice.portfolios import contributions, weight
from open_familyoffice.price_sleeves import PriceSleeve, trades
from open_familyoffice.schedule import due, finest
from open_familyoffice.store import Store
from open_familyoffice.units import SHARED_POOL, Portfolio, Registry, Source, Strategy
from open_familyoffice.verdict import Case, judge

IDLE = 1e-12  # an excess return smaller than this is rounding, so the sleeve didn't bet
BETS, CONTRACTS, PRICES = "bets", "contracts", "prices"  # the kinds of strategy a portfolio holds
MIXED = "mixed"  # a portfolio that holds two or more kinds, as sleeves (#1709)

# A sleeve's run alone: of a betting, a contract or a price strategy.
Replay = betting.Replay | event_replay.Replay | PriceSleeve
# The venue's cost of moving money in or out of a sleeve. Its arguments are the sleeve's id, the
# calendar's index and the money moved. Money is a share of the starting bankroll.
Charge = Callable[[str, int, float], float]
# A portfolio's returns, exposures, each sleeve's weight in each period, and its pool's report.
Member = tuple[list[float], list[float], list[float]]  # a sleeve's aligned series
Weighed = tuple[list[float], list[float], dict[str, list[float]], dict[str, Estimate]]


def placed(rep: betting.Replay | event_replay.Replay) -> int:
    """The orders that a betting or contract sleeve placed: its bets, or its orders that filled.

    Args:
        rep: The sleeve's replay alone.

    Returns:
        The count.
    """
    return rep.bets if isinstance(rep, betting.Replay) else rep.filled


def aligned(rep: Replay, times: Sequence[str],
            bills: Sequence[float]) -> tuple[list[float], list[float], list[float]]:  # fmt: skip
    """A member's returns, excess returns and exposures on the portfolio's calendar.

    Args:
        rep: The member's replay alone.
        times: The portfolio's calendar, which holds every time of ``rep``.
        bills: The bill return of each period of the calendar.

    Returns:
        The returns, the returns less the bill rate, and the exposures, one per time.
    """
    own = {t: k for k, t in enumerate(rep.times)}
    first, last = rep.times[0], rep.times[-1]
    returns, excess, exposures = [], [], []
    for t, bill in zip(times, bills, strict=True):
        k = own.get(t)
        if k is None:  # cash outside its dates, and 0 between them
            returns.append(bill if t < first or t > last else 0.0)
            excess.append(0.0)
            exposures.append(0.0)
            continue
        gap = rep.returns[k] - (rep.bills[k] if rep.bills else 0.0)
        returns.append(rep.returns[k])
        excess.append(gap if abs(gap) >= IDLE else 0.0)
        exposures.append(rep.exposures[k])
    return returns, excess, exposures


def rebalance(portfolio: Portfolio, excess: Mapping[str, Sequence[float]]) -> dict[str, float]:
    """Each sleeve's weight at a rebalance.

    Args:
        portfolio: The portfolio.
        excess: Each sleeve's excess returns before the rebalance, oldest first.

    Returns:
        Each sleeve's weight, by its strategy's id. They sum to 1.

    Raises:
        ValueError: The portfolio weighs by the shared pool, which never rebalances. It runs
            through :func:`pooling.sleeve_pool.pooled` instead (:func:`weigh`, #3482).
    """
    if portfolio.weighting == SHARED_POOL:
        msg = f"a portfolio that weighs its sleeves by {SHARED_POOL} doesn't rebalance"
        raise ValueError(f"{portfolio.id}: {msg}: its sleeves share capital in sleeve_pool")
    fixed = {h.strategy: weight(portfolio, h) for h in portfolio.holdings}
    return portfolio_weights.from_returns(portfolio.weighting, fixed, excess, portfolio.window)


def combine(portfolio: Portfolio, times: Sequence[str], horizon: str,
            members: Mapping[str, tuple[list[float], list[float], list[float]]],
            charge: Charge | None = None,
            ) -> tuple[list[float], list[float], dict[str, list[float]]]:  # fmt: skip
    """The portfolio's return, its exposure and each sleeve's weight at each time of its calendar.

    Args:
        portfolio: The portfolio.
        times: The calendar, as ISO 8601 times in order.
        horizon: How often the sleeves are rebalanced: one of HORIZONS.
        members: Each sleeve's :func:`aligned` series, by its strategy's id.
        charge: The venue's cost of moving money in or out of a sleeve, or None when every
            move is free. The first rebalance pays nothing.

    Returns:
        The returns and the exposures, one per time, and each sleeve's weight in each period,
        by its id. A weight is the sleeve's value at the start of the period over the
        bankroll's after the rebalance's costs, so it drifts between rebalances. Without
        costs, the portfolio's return is the sum of each weight times its sleeve's return
        (#1546). Once the bankroll is gone, each weight is 0.
    """
    values: dict[str, float] = {}  # pragma: no mutate, equivalent: None is falsy too
    last: datetime | None = None
    returns, exposures = [], []
    path: dict[str, list[float]] = {sid: [] for sid in members}
    for k, t in enumerate(times):
        now = datetime.fromisoformat(t)
        total = sum(values.values()) if values else 1.0
        kept = total  # the bankroll after the rebalance's costs
        if due(last, horizon, now):
            weights = rebalance(portfolio, {sid: m[1][:k] for sid, m in members.items()})
            if values and charge is not None and total > 0:  # the first rebalance is free
                paid = sum(charge(sid, k, abs(total * w - values[sid]))
                           for sid, w in weights.items())  # fmt: skip
                kept = max(total - paid, 0.0)
            values, last = {sid: kept * w for sid, w in weights.items()}, now
        if kept <= 0:  # the bankroll is gone, or the rebalance's costs took the rest of it
            returns.append(kept / total - 1 if total > 0 else 0.0)
            exposures.append(0.0)
            for ws in path.values():
                ws.append(0.0)
            continue
        for sid, ws in path.items():
            ws.append(values[sid] / kept)  # the rebalance weighs every sleeve
        exposures.append(sum(v * members[sid][2][k] for sid, v in values.items()) / kept)
        values = {sid: v * (1 + members[sid][0][k]) for sid, v in values.items()}
        returns.append(sum(values.values()) / total - 1)
    return returns, exposures, path


def reports(replays: Mapping[str, Replay]) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """Each sleeve's own reports, which the verdict doesn't read.

    Args:
        replays: Each sleeve's run alone, by its strategy's id.

    Returns:
        The metrics and the checks, each named with its sleeve's id at the end. A betting
        sleeve gives :func:`betting_checks.score_reports`: the proper scores, closing line
        value, and its return per unit staked against a random bet's and the margin. A price
        sleeve gives its buy and hold's Sharpe ratio over cash and its total return, on the
        sleeve's own times, as a reference. With a price sleeve, "trades" counts the fills
        of the price sleeves' own runs.
    """
    metrics: dict[str, Estimate] = {}
    checks: list[Check] = []
    priced = [rep for rep in replays.values() if isinstance(rep, PriceSleeve)]
    for sid, rep in replays.items():
        if isinstance(rep, betting.Replay):
            found, said = betting_checks.score_reports(rep)
            metrics |= {f"{name} {sid}": value for name, value in found.items()}
            checks += [replace(check, name=f"{check.name} {sid}") for check in said]
        elif isinstance(rep, PriceSleeve):
            hold = rep.hold
            grown = math.prod(1 + r for r in hold.returns)
            metrics[f"buy and hold sharpe over cash {sid}"] = cash.excess_sharpe(
                hold.returns, hold.bills
            )
            metrics[f"buy and hold return {sid}"] = Estimate(grown - 1)
    if priced:
        metrics["trades"] = Estimate(float(trades(priced)))
    return metrics, tuple(checks)


def weigh(portfolio: Portfolio, replays: Mapping[str, Replay], times: Sequence[str],
          bills: Sequence[float], horizon: str,
          members: Mapping[str, Member]) -> Weighed:  # fmt: skip
    """The :data:`Weighed` series: the pool's by :func:`weighed`, the others' by :func:`combine`.

    Args:
        portfolio: The portfolio.
        replays: Each sleeve's run alone, by its strategy's id.
        times: The portfolio's calendar.
        bills: The bill return of each period of the calendar.
        horizon: How often the sleeves are rebalanced: the finest of the members' horizons.
        members: Each sleeve's :func:`aligned` series, by its strategy's id.

    Returns:
        The four. Only the shared pool (#3482) reports its capital.
    """
    charge = charges(replays, times)
    if portfolio.weighting == SHARED_POOL:
        excess = {sid: m[1] for sid, m in members.items()}
        return weighed(replays, excess, times, bills, portfolio.cap, charge, portfolio.pool)
    return (*combine(portfolio, times, horizon, members, charge), {})


def evaluate(portfolio: Portfolio, replays: Mapping[str, Replay], horizon: str, at: datetime,
             *, bill_records: Sequence[dict[str, Any]] = (),
             seed: int = 0,  # pragma: no mutate, equivalent: StepM shows only a rejection
             regime: str = "uk", capital: float = CAPITAL) -> Evaluation:  # fmt: skip
    """Judge a portfolio of betting, contract or price sleeves against cash.

    Args:
        portfolio: The portfolio.
        replays: Each held strategy's run alone, by its id.
        horizon: How often the sleeves are rebalanced: the finest of the members' horizons.
        at: When the evaluation is made.
        bill_records: DTB3's stored lines, for the bill rate.
        seed: StepM's random seed.
        regime: The tax regime's code, for contract portfolios (#2916).
        capital: Starting bankroll in currency, for contract portfolios.

    Returns:
        The evaluation, of kind "portfolios". Its metrics add each sleeve's Sharpe ratio over
        cash on the portfolio's calendar, each sleeve's contributions (#1546), and each
        sleeve's own :func:`reports`. Its members are the sleeves' returns, and its weights
        are each sleeve's mean weight.
    """
    times = sorted({t for rep in replays.values() for t in rep.times})
    ends = [datetime.fromisoformat(t) for t in times]
    known = cash.bill_returns(bill_records, ends)
    bills = [known.get(end, 0.0) for end in ends]
    members = {sid: aligned(rep, times, bills) for sid, rep in replays.items()}
    returns, exposures, path, pool = weigh(portfolio, replays, times, bills, horizon, members)
    contracts_only = all(isinstance(r, event_replay.Replay) for r in replays.values())
    if contracts_only:
        excess, gap = contract_portfolio_tax(replays, times, returns, bills, path, regime, capital)
        scaled = contract_payoffs(replays, times, returns, path, capital)
        tested = cash_gap_test(times, returns, bills, scaled, regime, capital, seed)  # #3583
    else:
        pairs = zip(returns, bills, strict=True)  # pragma: no mutate, equivalent: one length
        # The verdict tests the returns before tax on these times (verdict.gap).
        excess, gap, tested = statistics.fmean(r - b for r, b in pairs), None, None
    oracle = all(rep.oracle_caught for rep in replays.values())
    orders = sum(placed(rep) for rep in replays.values() if not isinstance(rep, PriceSleeve))
    priced = any(isinstance(rep, PriceSleeve) for rep in replays.values())  # it holds (#3123)
    case = Case("portfolios", portfolio.id, at.isoformat(), times[0], times[-1], [returns], 0,
                0.0, bills, excess, oracle, seed=seed,  # pragma: no mutate
                lags=min(5, len(returns) - 1), block=min(5, len(returns)),  # pragma: no mutate
                pbo_blocks=None, cash_benchmark=True, bills=bills,  # pragma: no mutate, one row
                exposure=statistics.fmean(exposures), sharpe_gap=gap,
                bets=None if priced else orders, times=times, gap_test=tested)  # fmt: skip
    base = judge(deflated(case, portfolio.pool, times))
    sharpes = {f"sharpe over cash {sid}": cash.excess_sharpe(m[0], bills)
               for sid, m in members.items()}  # fmt: skip
    own, said = reports(replays)
    extra = {"sharpe over cash": cash.excess_sharpe(returns, bills), **sharpes,
             "bets": Estimate(float(orders)), **own,
             **contributions({sid: m[0] for sid, m in members.items()}, path, returns),
             **pool}  # fmt: skip
    rate = cash.check(bills if known else [], cash.gaps(known, ends))
    taxed = (tax_check(regime),) if contracts_only else ()
    return replace(
        base, metrics={**base.metrics, **extra}, checks=(*base.checks, *said, rate, *taxed),
        series=tuple(zip(times, returns, bills, strict=True)),  # pragma: no mutate
        bills=tuple(bills) if known else (),
        members={sid: tuple(m[0]) for sid, m in members.items()},
        weights={sid: statistics.fmean(ws) for sid, ws in path.items()},
    )  # fmt: skip


def kind_of(registry: Registry, strategy: Strategy) -> str:
    """The kind of a strategy, which tells how to run it.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        :data:`BETS` when it bets on matches, :data:`CONTRACTS` when it trades event
        contracts, and :data:`PRICES` when it trades prices.
    """
    if betting.is_betting(registry, strategy):
        return BETS
    return CONTRACTS if event_replay.is_contracts(registry, strategy) else PRICES


def held_kind(registry: Registry, portfolio: Portfolio) -> str:
    """The kind of strategy that a portfolio holds, which tells how to evaluate it.

    Args:
        registry: The registry.
        portfolio: The portfolio.

    Returns:
        The one kind (:func:`kind_of`) of every held strategy, or :data:`MIXED` when it holds
        two or more kinds or has a ``pool`` block (#3485). Both are evaluated as sleeves (#1709).
    """
    kinds = {kind_of(registry, registry.strategies[h.strategy]) for h in portfolio.holdings}
    return kinds.pop() if len(kinds) == 1 and portfolio.pool is None else MIXED


def replays(registry: Registry, portfolio: Portfolio, matches: Sequence[Match],
            steps: Mapping[str, StepFn], bill_records: Sequence[dict[str, Any]] = (),
            ) -> dict[str, betting.Replay]:  # fmt: skip
    """Replay each held betting strategy alone, on its own divisions' matches.

    Args:
        registry: The registry.
        portfolio: The portfolio, of betting strategies only.
        matches: The matches of every held strategy's divisions.
        steps: Each held strategy's ``step`` function, by its id.
        bill_records: DTB3's stored lines, for idle cash.

    Returns:
        Each held strategy's replay, by its id.
    """
    out = {}
    for h in portfolio.holdings:
        s = registry.strategies[h.strategy]
        divisions = {registry.tickers[t].sources[0].symbol for t in s.tickers}
        mine = [m for m in matches if m.division in divisions]
        stake = float(s.parameters.get("unit_stake", betting.UNIT_STAKE))
        out[s.id] = betting.replay(mine, steps[s.id], s.parameters, bill_records, unit_stake=stake)
    return out


def contract_replays(registry: Registry, portfolio: Portfolio,
                     contracts_of: Callable[[Source], Sequence[Contract]],
                     steps: Mapping[str, event_replay.StepFn], at: datetime,
                     bill_records: Sequence[dict[str, Any]] = (),
                     signals: Mapping[str, Signals] | None = None,
                     ) -> dict[str, event_replay.Replay]:  # fmt: skip
    """Replay each held contract strategy alone, on its own series' contracts.

    Args:
        registry: The registry.
        portfolio: The portfolio, of contract strategies only.
        contracts_of: The contracts of one series, from :func:`event_replay.load`.
        steps: Each held strategy's ``step`` function, by its id.
        at: The end of the run.
        bill_records: DTB3's stored lines, for idle cash.
        signals: Each held strategy's signals, by its id, from
            :func:`event_replay.signal_records`. A strategy with none reads none.

    Returns:
        Each held strategy's replay, by its id.
    """
    out = {}
    for h in portfolio.holdings:
        s = registry.strategies[h.strategy]
        # load() reads its series in order, so one series at a time gives the same list.
        contracts = [c for source in event_replay.series_of(registry, s)
                     for c in contracts_of(source)]  # fmt: skip
        out[s.id] = event_replay.replay(contracts, steps[s.id], s.parameters, at, bill_records,
                                        every=event_replay.step_of(s.horizon),
                                        signals=(signals or {}).get(s.id))  # fmt: skip
    return out


def bet_runs(registry: Registry, portfolio: Portfolio, store: Store, at: datetime,
             bills: Sequence[dict[str, Any]]) -> dict[str, betting.Replay]:  # fmt: skip
    """Replay each held betting strategy on the store's match tables.

    Args:
        registry: The registry.
        portfolio: The portfolio, or its betting part.
        store: The store, with ``matches/<division>.jsonl``.
        at: When the evaluation is made.
        bills: DTB3's stored lines, for idle cash.

    Returns:
        Each held strategy's replay, by its id.

    Raises:
        ValueError: A held strategy has no ``step`` function, a division has no match file, or
            the store has no matches.
    """
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    steps = {s.id: betting.step_for(s) for s in held}
    missing = sorted(sid for sid, step in steps.items() if step is None)
    if missing:
        raise ValueError(f"no betting step() in strategies/ for {', '.join(missing)}")
    divisions = sorted({registry.tickers[t].sources[0].symbol for s in held for t in s.tickers})
    try:
        matches = betting.load_matches(store.root, divisions, at)
    except FileNotFoundError as error:
        raise ValueError(str(error)) from error
    if not matches:
        raise ValueError(f"no match rows in {store.root}/matches for {', '.join(divisions)}")
    return replays(registry, portfolio, matches, steps, bills)  # type: ignore[arg-type]


def contract_runs(registry: Registry, portfolio: Portfolio, store: Store, at: datetime,
                  bills: Sequence[dict[str, Any]]) -> dict[str, event_replay.Replay]:  # fmt: skip
    """Replay each held contract strategy on the store's contracts.

    Args:
        registry: The registry.
        portfolio: The portfolio, or its contract part.
        store: The store, with each series' membership and each market's bars.
        at: When the evaluation is made, and the end of the run.
        bills: DTB3's stored lines, for idle cash.

    Returns:
        Each held strategy's replay, by its id.

    Raises:
        ValueError: A held strategy has no ``step`` function, or the store holds no bars of a
            series or of a signal.
    """
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    steps = {s.id: event_replay.step_for(s) for s in held}
    missing = sorted(sid for sid, step in steps.items() if step is None)
    if missing:
        raise ValueError(f"no contract step() in strategies/ for {', '.join(missing)}")
    sources = {src for s in held for src in event_replay.series_of(registry, s)}
    empty = sorted(src.symbol for src in sources if not store.bars(src))
    if empty:
        raise ValueError(f"no bars in {store.root} for {', '.join(empty)}")
    venues = event_replay.venues_of(registry, held)
    events = event_replay.event_times(store, registry, held)
    # Each series is loaded once, for all the strategies that trade it.
    loaded = {src: event_replay.load(store, [src], at, venues, events) for src in sources}
    signals = event_replay.held_signals(store, held)
    return contract_replays(registry, portfolio, loaded.__getitem__, steps, at, bills,  # type: ignore[arg-type]
                            signals)  # fmt: skip


def evaluate_bets(registry: Registry, portfolio: Portfolio, store: Store,
                  at: datetime) -> Evaluation:  # fmt: skip
    """Replay each held betting strategy on the store's match tables, and judge the portfolio.

    Args:
        registry: The registry.
        portfolio: The portfolio, of betting strategies only.
        store: The store, with ``matches/<division>.jsonl`` and the bill rate.
        at: When the evaluation is made.

    Returns:
        The evaluation, from :func:`evaluate`.
    """
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    bills = store.records(cash.RISK_FREE)
    runs = bet_runs(registry, portfolio, store, at, bills)
    return evaluate(portfolio, runs, finest([s.horizon for s in held]), at, bill_records=bills)


def evaluate_contracts(registry: Registry, portfolio: Portfolio, store: Store,
                       at: datetime, *, regime: str = "uk") -> Evaluation:  # fmt: skip
    """Replay each held contract strategy on the store's contracts, and judge the portfolio.

    Args:
        registry: The registry.
        portfolio: The portfolio, of contract strategies only.
        store: The store, with each series' membership, each market's bars and the bill rate.
        at: When the evaluation is made, and the end of the run.
        regime: The tax regime's code (#2916).

    Returns:
        The evaluation, from :func:`evaluate`.
    """
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    bills = store.records(cash.RISK_FREE)
    runs = contract_runs(registry, portfolio, store, at, bills)
    horizon = finest([s.horizon for s in held])
    return evaluate(portfolio, runs, horizon, at, bill_records=bills, regime=regime)
