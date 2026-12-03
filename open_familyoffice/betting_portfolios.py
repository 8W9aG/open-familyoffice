"""Evaluate a portfolio of sports-betting strategies (#1529).

A betting strategy has no price bars, so :func:`portfolios.evaluate_portfolio` can't run it.
Each betting strategy runs alone through :func:`betting.replay` instead, into its bankroll's
returns on its own match dates. This module holds those runs as sleeves of one bankroll.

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
that holds a betting strategy and a price strategy can't be evaluated yet.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice import betting, cash, portfolio_weights
from open_familyoffice.betting import Match, Replay, StepFn
from open_familyoffice.evaluation import Estimate, Evaluation
from open_familyoffice.portfolios import contributions, weight
from open_familyoffice.schedule import due
from open_familyoffice.units import Portfolio, Registry
from open_familyoffice.verdict import Case, judge

IDLE = 1e-12  # an excess return smaller than this is rounding, so the sleeve didn't bet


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
    """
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
    """Judge a portfolio of betting strategies against cash.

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
             "bets": Estimate(float(sum(rep.bets for rep in replays.values()))),
             **contributions({sid: m[0] for sid, m in members.items()}, path, returns)}  # fmt: skip
    rate = cash.check(bills if known else [], cash.gaps(known, ends))
    return replace(base, metrics={**base.metrics, **extra}, checks=(*base.checks, rate),
                   series=tuple(zip(times, returns, bills, strict=True)),  # pragma: no mutate
                   bills=tuple(bills) if known else (),
                   members={sid: tuple(m[0]) for sid, m in members.items()},
                   weights={sid: statistics.fmean(ws) for sid, ws in path.items()})  # fmt: skip


def holds_bets(registry: Registry, portfolio: Portfolio) -> bool:
    """Whether a portfolio holds betting strategies only, so that this module evaluates it.

    Args:
        registry: The registry.
        portfolio: The portfolio.

    Returns:
        True when every held strategy is a betting strategy, False when none is.

    Raises:
        ValueError: Some held strategies bet and some trade prices.
    """
    kinds = {betting.is_betting(registry, registry.strategies[h.strategy])
             for h in portfolio.holdings}  # fmt: skip
    if len(kinds) > 1:
        raise ValueError(f"{portfolio.id} holds betting and price strategies: the harness can't "
                         "evaluate both in one portfolio yet")  # fmt: skip
    return kinds == {True}


def replays(registry: Registry, portfolio: Portfolio, matches: Sequence[Match],
            steps: Mapping[str, StepFn], bill_records: Sequence[dict[str, Any]] = (),
            ) -> dict[str, Replay]:  # fmt: skip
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
