"""Buy and hold's twin: its starting weights, set again at each period of the horizon (#1903).

Buy and hold leaves each dividend in cash, which earns the bill rate. So a fully invested
strategy on a dividend payer beat it with no signal. The twin puts that cash back in its
tickers at each reset. From decision rule version 7, the verdict reads the one of the two
with the higher compounded return (:func:`primary`). StepM, the stored series and the betas
read it.
The excess check reads every benchmark run.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice import fxcarry
from open_familyoffice.benchmarks import (
    CASH,
    Policy,
    aligned_market,
    buy_and_hold,
    hold_cash,
    listed,
    one_over_n,
)
from open_familyoffice.evaluation import WARNING, Check
from open_familyoffice.schedule import DAILY, bar_horizon

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.costs import CostModel
    from open_familyoffice.harness import Market, Records, Run, Settings
    from open_familyoffice.units import Registry


def reset(tickers: Sequence[str], m: Market | None = None) -> Policy:
    """Buy and hold's starting weights, set again each time the policy acts (#1903).

    ``harness.simulate`` calls a policy at the first time of each period of its horizon only.
    So with the strategy's horizon, the weights drift inside a period and go back to the
    start's equal shares at the next one. Buy and hold leaves each dividend in cash, which
    earns the bill rate. At each reset, this benchmark puts that cash back in its tickers.

    Args:
        tickers: The universe.
        m: The market, to share the start among the tickers listed then, or None.

    Returns:
        The policy.
    """
    start: dict[str, float] = {}

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The equal shares of the tickers listed at the first call.

        Args:
            now: The time.
            _drifted: Unused: the weights go back to the start's.

        Returns:
            The targets.
        """
        if not start:
            held = listed(tickers, m, now)
            start.update(dict.fromkeys(held, 1 / len(held)))
        return dict(start)

    return policy


def primary(runs: Sequence[Run]) -> Run:
    """The benchmark that the verdict's StepM, series and betas read (#1903).

    ``runs`` comes from ``benchmarks.named_runs`` or :func:`benchmark_runs`. With one run, such
    as ``cash``, it is that run. Otherwise the first two are buy and hold and buy and hold
    reset at the horizon. The primary is the one of the two with the higher compounded return
    over the run. So a fully invested strategy can't beat the benchmark only because buy and
    hold leaves its dividends in cash.

    Args:
        runs: The benchmark runs, at least one.

    Returns:
        The primary benchmark's run.
    """
    if len(runs) < 2:
        return runs[0]
    hold, again = runs[0], runs[1]
    return again if math.prod(1 + r for r in again.returns) > math.prod(
        1 + r for r in hold.returns) else hold  # fmt: skip


def reset_check(runs: Sequence[Run]) -> tuple[Check, ...]:
    """Which of buy and hold and its reset at the horizon the verdict reads (#1903).

    Args:
        runs: The benchmark runs (``benchmarks.named_runs``).

    Returns:
        One non-gating check that always passes, or none when there is one run (``cash``).
    """
    if len(runs) < 2:
        return ()
    hold, again = (math.prod(1 + r for r in run.returns) - 1 for run in runs[:2])
    read = "buy and hold reset at the horizon" if primary(runs) is runs[1] else "buy and hold"
    # It only says which benchmark the verdict read, so it always passes.
    return (
        Check(
            "benchmark",
            True,
            f"{WARNING} (#1903): the verdict reads {read}, the harder benchmark. Buy and "
            f"hold returns {hold:.2%} in total, and reset at the horizon {again:.2%}",
        ),
    )


def benchmark_runs(m: Market, tickers: Sequence[str], model: CostModel, capital: float,
                   horizon: str | None = None) -> list[Run]:  # fmt: skip
    """The benchmarks' runs on the market's times: buy and hold, its reset, then 1/N.

    Args:
        m: The market.
        tickers: The strategy's universe.
        model: The venue's cost model.
        capital: The starting capital, in currency.
        horizon: How often buy and hold sets a currency pair back to its starting share
            (:func:`fxcarry.resized`, #1459), at most once a day. Also how often the reset
            benchmark sets every ticker back to its starting share (:func:`reset`,
            #1903). None is once a day for a pair, and each time for the reset. 1/N sets its
            weights at each time.

    Returns:
        Buy and hold, buy and hold reset at the horizon, and 1/N for 2+ tickers.
        :func:`primary` gives the one that StepM reads.
    """
    from open_familyoffice.harness import simulate  # it imports this module

    held = fxcarry.resized(buy_and_hold(tickers, m), m.carry, horizon)
    runs = [simulate(m, held, model, capital), simulate(m, reset(tickers, m), model, capital,
                                                         horizon)]  # fmt: skip
    if len(tickers) > 1:
        runs.append(simulate(m, one_over_n(tickers, m), model, capital))
    return runs


def ticker_runs(registry: Registry, records: Records, name: str, m: Market, at: datetime,
                settings: Settings, horizon: str = DAILY) -> list[Run]:  # fmt: skip
    """Simulate cash, or one ticker's buy and hold and its reset, on ``m.times``.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        name: :data:`CASH` or a registered ticker id.
        m: The strategy's market.
        at: When the evaluation is made.
        settings: The venue, capital and tax regime.
        horizon: The strategy's horizon: when a pair is resized, when the reset benchmark
            acts, and the bars to read.

    Returns:
        The cash run alone. Or buy and hold, then buy and hold reset at the horizon (#1903).
        Or empty when the ticker has fewer than 2 overlapping closes.
    """
    from open_familyoffice.harness import simulate  # a cycle

    if name == CASH:
        return [simulate(m, hold_cash(), settings.venue, settings.capital)]
    bars = bar_horizon(horizon)  # the bars of the ticker's series (#1229)
    bm = m if name in m.closes else aligned_market(registry, records, name, m, at, settings, bars)
    if bm is None:
        return []
    held = fxcarry.resized(buy_and_hold([name]), bm.carry, horizon)  # a pair keeps its share
    return [simulate(bm, held, settings.venue, settings.capital),
            simulate(bm, reset([name]), settings.venue, settings.capital, horizon)]  # fmt: skip
