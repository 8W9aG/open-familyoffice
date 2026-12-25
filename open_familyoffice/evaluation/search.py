"""A strategy's own parameter search, counted as trials (#435).

A strategy that picks a penalty, a lag or a window by searching inside its own code runs many
trials inside one. The trial count then understates the search, and the deflated Sharpe
ratio deflates too little. Nagel warns that a penalty picked this way gives "an
optimistically biased estimate" (``docs/literature/machine-learning-in-asset-pricing.md``).

So a strategy that searches declares its grid in the registry, as ``search``: each searched
parameter with its values. The harness runs every point of the grid as its own trial, and
deflates for all of them.
"""

from __future__ import annotations

import itertools
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError

Value = str | int | float | bool
Grid = dict[str, tuple[Value, ...]]


def parse(path: Path, data: Any, parameters: Mapping[str, Value]) -> Grid:
    """A strategy's ``search``: each searched parameter with at least two values.

    Args:
        path: The strategy's file, for the error.
        data: The parsed ``search`` value.
        parameters: The strategy's parameters. Each searched name must be one of them.

    Returns:
        The grid, in the file's order.

    Raises:
        RegistryError: The value isn't a mapping of parameters to lists, a name isn't a
            parameter, a list has fewer than two values, or a value isn't of the parameter's
            type.
    """
    if not isinstance(data, dict):
        raise RegistryError(f"{path}: search is not a mapping of parameters to values")
    grid: Grid = {}
    for name, values in data.items():
        if name not in parameters:
            raise RegistryError(f"{path}: search names {name!r}, which is not a parameter")
        if not isinstance(values, list) or len(values) < 2:
            raise RegistryError(f"{path}: search for {name!r} needs a list of 2 or more values")
        kind = type(parameters[name])
        if not all(type(v) is kind for v in values):
            raise RegistryError(f"{path}: each value searched for {name!r} is a {kind.__name__}")
        grid[name] = tuple(values)
    return grid


def points(strategy: Any) -> list[Any]:
    """Each point of a strategy's grid: the strategy with one value of each searched parameter.

    Args:
        strategy: The strategy (``units.Strategy``), with its ``search``.

    Returns:
        One strategy for each combination of values, in the grid's order.
    """
    names = list(strategy.search)
    combos = itertools.product(*(strategy.search[n] for n in names))
    return [replace(strategy, search={},
                    parameters=dict(strategy.parameters) | dict(zip(names, c, strict=True)))
            for c in combos]  # fmt: skip


def _sharpe(returns: Sequence[float]) -> float:
    """A run's per-period Sharpe ratio, as ``metrics.sharpe_ratio`` gives it, or 0 when none.

    ``metrics`` imports the registry, which imports this module, so the ratio is here too.

    Args:
        returns: The run's returns.

    Returns:
        The mean over the sample standard deviation, or 0 with fewer than 2 returns or none
        that differ.
    """
    if len(returns) < 2 or len(set(returns)) == 1:
        return 0.0
    return statistics.fmean(returns) / statistics.stdev(returns)


def family(
    runs: Sequence[Sequence[float]], bills: Sequence[float] = ()
) -> tuple[list[list[float]], float]:
    """The trials that a searched run is judged against, and their Sharpe ratios' variance.

    The best point by Sharpe ratio stands in for the searched run itself, which joins the
    others as the last trial. So a grid of N points counts as N trials. The ratios are over
    the excess over the bills, as the verdict's are (#1562).

    Args:
        runs: Each point's returns, on the run's times.
        bills: Each period's bill return, on the same times, or empty for none.

    Returns:
        The other points' returns, and the sample variance of every point's Sharpe ratio.
    """
    # ``verdict.over_bills``: the verdict imports the registry, which imports this module.
    # A missing bill is 0, as the verdict's empty bills are.
    excess = [[r - b for r, b in zip(run, bills or [0.0] * len(run), strict=True)] for run in runs]
    ratios = [_sharpe(e) for e in excess]
    best = max(range(len(runs)), key=lambda i: ratios[i])
    others = [list(r) for i, r in enumerate(runs) if i != best]
    return others, statistics.variance(ratios)
