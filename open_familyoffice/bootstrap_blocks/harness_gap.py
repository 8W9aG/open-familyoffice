"""Harness-facing wrappers around :mod:`open_familyoffice.bootstrap_blocks.gap_test` (#3583)."""

from __future__ import annotations

import operator
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any

from open_familyoffice.bootstrap_blocks.gap_test import GapTest, against, hardest
from open_familyoffice.costs.matching import Payoff
from open_familyoffice.costs.tax import yearly_tax
from open_familyoffice.evaluation.harness_checks import (
    _after_tax,
    contract_payoffs,
    contract_portfolio_tax,
    tax_shares,
)

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Run, Settings


def cash_gap_test(
    times: Sequence[str],
    returns: Sequence[float],
    bills: Sequence[float],
    payoffs: Sequence[Payoff],
    regime: str,
    capital: float,
    seed: int,
) -> GapTest:
    """The monthly Sharpe gap over cash after tax on ``payoffs``, and its test (#3583).

    The cash benchmark pays no tax, so its returns are ``bills`` (or 0), as in
    ``harness_checks.after_tax_cash``.

    Args:
        times: The end of each period, ISO 8601.
        returns: Each period's return before tax.
        bills: Each period's bill return, or empty when no rate is known.
        payoffs: The realised prediction-market payoffs, in currency.
        regime: The tax regime's code.
        capital: The starting capital in currency.
        seed: The bootstrap's random seed.

    Returns:
        The test (:func:`against`).
    """
    bench = bills if bills else (0.0,) * len(returns)
    taxes = yearly_tax(regime, (), payoffs=payoffs)
    after = list(map(operator.sub, returns, tax_shares(times, returns, taxes, regime, capital)))
    return against(times, after, bench, bills, seed)


def contract_portfolio_excess(
    replays: Mapping[str, Any],
    times: Sequence[str],
    returns: Sequence[float],
    bills: Sequence[float],
    path: Mapping[str, Sequence[float]],
    regime: str,
    capital: float,
    seed: int,
) -> tuple[float, float, GapTest]:
    """After-tax excess, per-period Sharpe gap and monthly gap test for contract portfolios.

    Args:
        replays: Each contract sleeve's standalone replay, by strategy id.
        times: The portfolio calendar, ISO 8601.
        returns: Each period's portfolio return before tax.
        bills: Each period's bill return on ``times``.
        path: Each sleeve's portfolio weight at the start of each period.
        regime: The tax regime's code.
        capital: The starting capital in currency.
        seed: The bootstrap's random seed.

    Returns:
        ``(excess_after_tax, sharpe_gap, gap_test)``.
    """
    excess, gap = contract_portfolio_tax(replays, times, returns, bills, path, regime, capital)
    scaled = contract_payoffs(replays, times, returns, path, capital)
    return excess, gap, cash_gap_test(times, returns, bills, scaled, regime, capital, seed)


def price_gap_test(
    run: Run, benchmarks: Sequence[Run], settings: Settings, first: int = 0
) -> GapTest:
    """The run's monthly Sharpe gap over its hardest benchmark after costs and tax (#3583).

    The verdict's check "excess after costs and tax" reads this from protocol 14. Each
    benchmark is tested on the returns after tax from ``first``, compounded by month
    (:func:`against`). The check reads the test with the largest p-value, because the run
    must beat every benchmark (:func:`hardest`).

    Args:
        run: The strategy's run.
        benchmarks: The benchmarks' runs, on the same times, at least one.
        settings: The tax regime, the capital and the seed.
        first: The first period that the test is over.

    Returns:
        The test against the hardest benchmark.

    Raises:
        ValueError: A benchmark's times differ from the run's.
    """
    if any(b.times != run.times for b in benchmarks):
        raise ValueError("the benchmark's times differ from the strategy's")
    times, bills = list(run.times[first:]), list(run.bills[first:])
    ours = _after_tax(run, settings, run.short)[first:]
    return hardest(
        [
            against(times, ours, _after_tax(b, settings, run.short)[first:], bills, settings.seed)
            for b in benchmarks
        ]
    )
