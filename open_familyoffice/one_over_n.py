"""The 1/N benchmark beside buy and hold, and which tickers buy and hold starts with (#1184).

Buy and hold shares the start among the tickers listed then, and never adds one that lists
later. So for a universe whose tickers list at different times, its numbers are those of the
first few tickers only. The harness also runs 1/N for the excess check, and this reports it.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import TYPE_CHECKING

from open_familyoffice.benchmarks import listed
from open_familyoffice.evaluation import WARNING, Check, Estimate
from open_familyoffice.labels import summary

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.harness import Market, Run

YEAR = 365.25  # days a year, for the 1/N run's yearly numbers


def report(runs: Sequence[Run], tickers: Sequence[str],
                      m: Market) -> tuple[dict[str, Estimate], tuple[Check, ...]]:  # fmt: skip
    """The 1/N run's numbers, and which tickers buy and hold starts with (#1184).

    Buy and hold shares the start among the tickers listed then, and never adds one that lists
    later. 1/N holds each one from its listing. The verdict's excess check takes the worse of
    the two, so a reader needs both.

    Args:
        runs: The benchmark runs (``benchmarks.named_runs``): buy and hold, then 1/N if any.
        tickers: The strategy's tickers.
        m: The market.

    Returns:
        "1/N: a year", "1/N: Sharpe" (a year) and "1/N: drawdown", and the "benchmark tickers"
        warning. Both are empty with no 1/N run: one ticker, or a named benchmark. The Sharpe
        ratio is over the 1/N run's bills, as the strategy's is (#1348, #2015). A market with
        no bill rate gives a ratio over 0.
    """
    if len(runs) < 2:
        return {}, ()
    years = (m.times[-1] - m.times[0]).days / YEAR
    found = summary(runs[1].returns, years, runs[1].bills)  # over the bills, as ours (#2015)
    metrics = {f"1/N: {name}": Estimate(found[key]) for name, key in
               (("a year", "a year"), ("Sharpe", "sharpe"), ("drawdown", "max drawdown"))
               if not math.isnan(found[key])}  # fmt: skip
    held = listed(tickers, m, m.times[0])
    later = [t for t in tickers if t not in held]
    reason = (f"buy and hold holds {', '.join(held)} only, from {m.times[0].date()}: "
              f"{', '.join(later)} list later, and 1/N holds each from its listing" if later
              else "buy and hold holds every ticker from the start")  # fmt: skip
    return metrics, (Check("benchmark tickers", not later, f"{WARNING} (#1184): {reason}"),)
