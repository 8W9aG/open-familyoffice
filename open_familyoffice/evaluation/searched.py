"""A strategy's own search of its parameters, run point by point on its market (#435, #485).

A strategy that declares a ``search`` is deflated for every point of its grid. So
``harness.evaluate`` runs each point here and counts each as a trial. It also reports the
empirical placebo maximum Sharpe ratio beside DSR's expected maximum (:mod:`placebo`).
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from open_familyoffice.evaluation import search
from open_familyoffice.evaluation.evaluation import Check, Estimate
from open_familyoffice.evaluation.stats import placebo
from open_familyoffice.strategies import point_targets

if TYPE_CHECKING:
    from open_familyoffice.evaluation.harness import Market, Records, Run, Settings
    from open_familyoffice.units import Registry, Strategy


def searched(
    registry: Registry,
    records: Records,
    strategy: Strategy,
    m: Market,
    settings: Settings,
    bills: Sequence[float] | None = None,
) -> tuple[list[list[float]], float, dict[str, Estimate], tuple[Check, ...]] | None:
    """The trials and placebo baseline of a strategy's own search, or None when none (#435, #485).

    Args:
        registry: The registry.
        records: The series' stored lines.
        strategy: The strategy.
        m: Its market.
        settings: The settings.
        bills: Optional period bill returns for excess-return placebo sign flips.

    Returns:
        ``(others, variance, placebo_metrics, placebo_checks)``, or None when ``strategy``
        declares no search.
    """
    if not strategy.search:
        return None
    runs = [list(point(registry, records, p, m, settings).returns) for p in search.points(strategy)]
    others, variance = search.family(runs, bills or ())
    if len(runs[0]) < 2:
        return others, variance, {}, ()
    metrics, checks = placebo.report(
        runs,
        variance,
        bills=bills,
        block=min(placebo.BLOCK, len(runs[0])),
        seed=settings.seed,
    )
    return others, variance, metrics, checks


def point(registry: Registry, records: Records, point: Strategy, m: Market,
           settings: Settings) -> Run:  # fmt: skip
    """The run of one point of a strategy's search, on the strategy's own market (#435).

    Args:
        registry: The registry.
        records: The series' stored lines.
        point: The strategy at one point of its grid (``search.points``).
        m: The strategy's market.
        settings: The venue, the capital and the feed.

    Returns:
        The point's run.

    Raises:
        ValueError: The strategy's code can't set the parameters of a point.
    """
    from open_familyoffice.evaluation.harness import (  # harness imports this module
        simulate,
        strategy_policy,
    )

    code = point_targets(point)
    if code is None:
        raise ValueError(f"{point.id} declares a search, but its code has no with_parameters")
    policy = strategy_policy(registry, point, records, code, settings.feed)
    return simulate(m, policy, settings.venue, settings.capital, point.horizon,
                    maker=settings.maker, max_gross=point.leverage)  # fmt: skip
