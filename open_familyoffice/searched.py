"""A strategy's own search of its parameters, run point by point on its market (#435).

A strategy that declares a ``search`` is deflated for every point of its grid. So
``harness.evaluate`` runs each point here, and counts each as a trial.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from open_familyoffice import search
from open_familyoffice.strategies import point_targets

if TYPE_CHECKING:
    from open_familyoffice.harness import Market, Records, Run, Settings
    from open_familyoffice.units import Registry, Strategy


def searched(registry: Registry, records: Records, strategy: Strategy, m: Market,
              settings: Settings) -> tuple[list[list[float]], float] | None:  # fmt: skip
    """The trials of a strategy's own search, or None when it declares none (#435).

    Args:
        registry: The registry.
        records: The series' stored lines.
        strategy: The strategy.
        m: Its market.
        settings: The settings.

    Returns:
        The family that ``evaluate`` deflates for (``search.family``), or None.
    """
    if not strategy.search:
        return None
    return search.family([point(registry, records, p, m, settings).returns
                          for p in search.points(strategy)])  # fmt: skip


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
    from open_familyoffice.harness import simulate, strategy_policy  # harness imports this module

    code = point_targets(point)
    if code is None:
        raise ValueError(f"{point.id} declares a search, but its code has no with_parameters")
    policy = strategy_policy(registry, point, records, code, settings.feed)
    return simulate(m, policy, settings.venue, settings.capital, point.horizon,
                    maker=settings.maker)  # fmt: skip
