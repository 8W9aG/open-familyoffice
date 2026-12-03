"""Evaluate a portfolio of sports-betting strategies (#1529) or of event-contract strategies.

A betting strategy or a contract strategy has no price bars, so
:func:`portfolios.evaluate_portfolio` can't run it. Each betting strategy runs alone through
:func:`betting.replay` instead, into its bankroll's returns on its own match dates. Each
contract strategy runs alone through :func:`event_replay.replay`, into its bankroll's daily
returns. This module holds those runs as sleeves of one bankroll.

- **The calendar** is every date on which a member has a return.
- **A member's return on a date** is its own return when it has one. Before its first date
  and after its last date, its sleeve is cash and earns the bill rate. Between two of its
  dates, its sleeve earns 0, because its next return holds the bill rate for the days between.
- **A rebalance** is at the first date of each period of the portfolio's horizon. It sets each
  sleeve to its weight of the bankroll. Between rebalances, the sleeves drift. A rebalance
  costs nothing, because the money that moves is cash.
- **The weights** are fixed or equal, or a windowed rule of :mod:`portfolio_weights`. A
  windowed rule reads each sleeve's returns less the bill rate on the ``window`` dates before
  the rebalance. A sleeve that bet on none of those dates has excess returns of 0, so it gets
  weight 0.
- **A contribution** uses each sleeve's weight in each period: its value at the start of the
  period over the bankroll's. The sleeves drift, so this weight is not the one set at the
  rebalance. With it, the return contributions sum to the portfolio's mean return (#1546).

The verdict uses the bill rate as the benchmark, as :func:`betting.evaluate` does. A portfolio
that holds two kinds of strategy, such as a betting strategy and a price strategy, can't be
evaluated yet.
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice import betting, cash, event_replay, portfolio_weights
from open_familyoffice.betting import Match, StepFn
from open_familyoffice.evaluation import Estimate, Evaluation
from open_familyoffice.event_contracts import Contract
from open_familyoffice.portfolios import contributions, weight
from open_familyoffice.schedule import due, finest
from open_familyoffice.store import Store
from open_familyoffice.units import SHARED_POOL, Portfolio, Registry, Source
from open_familyoffice.verdict import Case, judge

IDLE = 1e-12  # an excess return smaller than this is rounding, so the sleeve didn't bet
BETS, CONTRACTS, PRICES = "bets", "contracts", "prices"  # the kinds of strategy a portfolio holds
KIND_NAMES = {BETS: "betting", CONTRACTS: "contract", PRICES: "price"}  # as an error names them

# A sleeve's replay alone: of a betting strategy or of a contract strategy.
Replay = betting.Replay | event_replay.Replay


def placed(rep: Replay) -> int:
    """The orders that a sleeve placed: its bets, or its contract orders that filled.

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
        ValueError: The portfolio weighs by the shared pool, which needs each strategy's
            targets, and a sleeve has none (#1427).
    """
    if portfolio.weighting == SHARED_POOL:
        raise ValueError(
            f"{portfolio.id}: a betting or contract portfolio can't weigh its "
            f"sleeves by {SHARED_POOL}, which reads each strategy's targets"
        )
    fixed = {h.strategy: weight(portfolio, h) for h in portfolio.holdings}
    return portfolio_weights.from_returns(portfolio.weighting, fixed, excess, portfolio.window)


def combine(portfolio: Portfolio, times: Sequence[str], horizon: str,
            members: Mapping[str, tuple[list[float], list[float], list[float]]],
            ) -> tuple[list[float], list[float], dict[str, list[float]]]:  # fmt: skip
    """The portfolio's return, its exposure and each sleeve's weight at each time of its calendar.

    Args:
        portfolio: The portfolio.
        times: The calendar, as ISO 8601 times in order.
        horizon: How often the sleeves are rebalanced: one of HORIZONS.
        members: Each sleeve's :func:`aligned` series, by its strategy's id.

    Returns:
        The returns and the exposures, one per time, and each sleeve's weight in each period,
        by its id. A weight is the sleeve's value at the start of the period over the
        bankroll's, so it drifts between rebalances, and the portfolio's return is the sum of
        each weight times its sleeve's return (#1546). Once the bankroll is gone, each weight
        is 0.
    """
    values: dict[str, float] = {}  # pragma: no mutate, equivalent: None is falsy too
    last: datetime | None = None
    returns, exposures = [], []
    path: dict[str, list[float]] = {sid: [] for sid in members}
    for k, t in enumerate(times):
        now = datetime.fromisoformat(t)
        total = sum(values.values()) if values else 1.0
        if due(last, horizon, now):
            weights = rebalance(portfolio, {sid: m[1][:k] for sid, m in members.items()})
            values, last = {sid: total * w for sid, w in weights.items()}, now
        if total <= 0:  # the bankroll is gone
            returns.append(0.0)
            exposures.append(0.0)
            for ws in path.values():
                ws.append(0.0)
            continue
        for sid, ws in path.items():
            ws.append(values[sid] / total)  # the rebalance weighs every sleeve
        exposures.append(sum(v * members[sid][2][k] for sid, v in values.items()) / total)
        values = {sid: v * (1 + members[sid][0][k]) for sid, v in values.items()}
        returns.append(sum(values.values()) / total - 1)
    return returns, exposures, path


def evaluate(portfolio: Portfolio, replays: Mapping[str, Replay], horizon: str, at: datetime,
             *, bill_records: Sequence[dict[str, Any]] = (),
             seed: int = 0,  # pragma: no mutate, equivalent: StepM shows only a rejection
             ) -> Evaluation:  # fmt: skip
    """Judge a portfolio of betting or contract strategies against cash.

    Args:
        portfolio: The portfolio.
        replays: Each held strategy's replay alone, by its id.
        horizon: How often the sleeves are rebalanced: the finest of the members' horizons.
        at: When the evaluation is made.
        bill_records: DTB3's stored lines, for the bill rate.
        seed: StepM's random seed.

    Returns:
        The evaluation, of kind "portfolios". Its metrics add each sleeve's Sharpe ratio over
        cash on the portfolio's calendar and each sleeve's contributions to the return and to
        the risk, from its weight in each period (#1546). Its members are the sleeves' returns
        there, and its weights are each sleeve's mean weight.
    """
    times = sorted({t for rep in replays.values() for t in rep.times})
    ends = [datetime.fromisoformat(t) for t in times]
    known = cash.bill_returns(bill_records, ends)
    bills = [known.get(end, 0.0) for end in ends]
    members = {sid: aligned(rep, times, bills) for sid, rep in replays.items()}
    returns, exposures, path = combine(portfolio, times, horizon, members)
    pairs = zip(returns, bills, strict=True)  # pragma: no mutate, equivalent: one length
    excess = statistics.fmean(r - b for r, b in pairs)
    # One trial, whose DSR is its PSR, so the trials' variance isn't used. StepM's settings
    # are betting.evaluate's. StepM shows only whether it rejects, so no test sees a change.
    oracle = all(rep.oracle_caught for rep in replays.values())
    case = Case("portfolios", portfolio.id, at.isoformat(), times[0], times[-1], [returns], 0,
                0.0, bills, excess, oracle, seed=seed,  # pragma: no mutate
                lags=min(5, len(returns) - 1), block=min(5, len(returns)),  # pragma: no mutate
                pbo_blocks=None, exposure=statistics.fmean(exposures),
                cash_benchmark=True, bills=bills)  # pragma: no mutate  # fmt: skip
    base = judge(case)
    sharpes = {f"sharpe over cash {sid}": cash.excess_sharpe(m[0], bills)
               for sid, m in members.items()}  # fmt: skip
    extra = {"sharpe over cash": cash.excess_sharpe(returns, bills), **sharpes,
             "bets": Estimate(float(sum(placed(rep) for rep in replays.values()))),
             **contributions({sid: m[0] for sid, m in members.items()}, path, returns)}  # fmt: skip
    rate = cash.check(bills if known else [], cash.gaps(known, ends))
    return replace(base, metrics={**base.metrics, **extra}, checks=(*base.checks, rate),
                   series=tuple(zip(times, returns, bills, strict=True)),  # pragma: no mutate
                   bills=tuple(bills) if known else (),
                   members={sid: tuple(m[0]) for sid, m in members.items()},
                   weights={sid: statistics.fmean(ws) for sid, ws in path.items()})  # fmt: skip


def held_kind(registry: Registry, portfolio: Portfolio) -> str:
    """The kind of strategy that a portfolio holds, which tells how to evaluate it.

    Args:
        registry: The registry.
        portfolio: The portfolio.

    Returns:
        :data:`BETS` when every held strategy bets on matches, :data:`CONTRACTS` when every
        held strategy trades event contracts, and :data:`PRICES` when every one trades prices.

    Raises:
        ValueError: The portfolio holds strategies of two or more kinds.
    """
    kinds = set()
    for h in portfolio.holdings:
        s = registry.strategies[h.strategy]
        if betting.is_betting(registry, s):
            kinds.add(BETS)
        elif event_replay.is_contracts(registry, s):
            kinds.add(CONTRACTS)
        else:
            kinds.add(PRICES)
    if len(kinds) > 1:
        names = " and ".join(KIND_NAMES[k] for k in sorted(kinds))
        raise ValueError(f"{portfolio.id} holds {names} strategies: the harness can't "
                         "mix them in one portfolio yet")  # fmt: skip
    return kinds.pop()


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
                     ) -> dict[str, event_replay.Replay]:  # fmt: skip
    """Replay each held contract strategy alone, on its own series' contracts.

    Args:
        registry: The registry.
        portfolio: The portfolio, of contract strategies only.
        contracts_of: The contracts of one series, from :func:`event_replay.load`.
        steps: Each held strategy's ``step`` function, by its id.
        at: The end of the run.
        bill_records: DTB3's stored lines, for idle cash.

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
                                        every=event_replay.step_of(s.horizon))  # fmt: skip
    return out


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
    bills = store.records(cash.RISK_FREE)
    runs = replays(registry, portfolio, matches, steps, bills)  # type: ignore[arg-type]
    return evaluate(portfolio, runs, finest([s.horizon for s in held]), at, bill_records=bills)


def evaluate_contracts(registry: Registry, portfolio: Portfolio, store: Store,
                       at: datetime) -> Evaluation:  # fmt: skip
    """Replay each held contract strategy on the store's contracts, and judge the portfolio.

    Args:
        registry: The registry.
        portfolio: The portfolio, of contract strategies only.
        store: The store, with each series' membership, each market's bars and the bill rate.
        at: When the evaluation is made, and the end of the run.

    Returns:
        The evaluation, from :func:`evaluate`.

    Raises:
        ValueError: A held strategy has no ``step`` function, or the store holds no bars of a
            series.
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
    loaded = {src: event_replay.load(store, [src], at) for src in sources}  # once per series
    bills = store.records(cash.RISK_FREE)
    runs = contract_replays(registry, portfolio, loaded.__getitem__, steps, at, bills)  # type: ignore[arg-type]
    return evaluate(portfolio, runs, finest([s.horizon for s in held]), at, bill_records=bills)
