"""What each strategy does, and the check of what it returns.

A strategy says what it does in its YAML's ``rule``, which :mod:`open_familyoffice.spec`
checks and :mod:`open_familyoffice.interpreter` runs (#612). :func:`targets_for` gives the
function. No strategy needs code of its own: when the grammar can't say a rule, add an
operator to the interpreter, with tests.

**The one exception** is a rule that no operator can say, such as a call to a language
model. It needs the maintainer's agreement. Such a strategy ``<id>`` has no ``rule``, and its
code is in ``open_familyoffice/strategies/<id>.py``, with each ``-`` of the id as ``_``.
The module has one function:

    def targets(data: Data, now: datetime) -> dict[str, float]

It returns the share of the strategy's capital to hold in each of its tickers. A share is
negative for a short position. The shares' absolute values sum to at most 1, and the rest is
cash. ``data`` holds the recorded bars of the strategy's tickers and its other series, up to
``now``, and nothing later. The hourly tick calls it when the strategy is due.
"""

from __future__ import annotations

import importlib
import math
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import cast

from open_familyoffice.interpreter import interpret
from open_familyoffice.store import Bar
from open_familyoffice.units import Registry, Source, Strategy

Targets = Callable[["Data", datetime], dict[str, float]]


class StrategyError(ValueError):
    """A strategy returned targets that break the rules: an unknown ticker, or too much."""


@dataclass(frozen=True)
class Data:
    """The bars that a strategy may read: its tickers' series and its other series."""

    registry: Registry
    series: dict[Source, list[Bar]]

    def ticker(self, ticker: str) -> list[Bar]:
        """The bars of a ticker's first source.

        Args:
            ticker: The ticker's id.

        Returns:
            The bars, in time order.
        """
        return self.series[self.registry.tickers[ticker].sources[0]]


def implementation(strategy: str) -> Targets | None:
    """The ``targets`` function of a strategy, or None when it has no code yet.

    Args:
        strategy: The strategy's id.

    Returns:
        The function, or None.
    """
    name = f"{__name__}.{strategy.replace('-', '_')}"
    try:
        module = importlib.import_module(name)
    except ModuleNotFoundError as error:
        if error.name == name:  # its own module is missing, not one that it imports
            return None
        raise
    return cast(Targets, module.targets)  # pragma: no mutate, equivalent: cast only types


def targets_for(
    strategy: Strategy, find: Callable[[str], Targets | None] | None = None
) -> Targets | None:
    """A strategy's ``targets`` function: its rule's, or else its module's.

    Args:
        strategy: The strategy.
        find: Finds a strategy's module by its id. The default is :func:`implementation`.

    Returns:
        The function, or None when the strategy has neither a rule nor code.
    """
    if strategy.rule is not None:
        return cast(Targets, interpret(strategy.rule, strategy.tickers, strategy.parameters))
    return (find or implementation)(strategy.id)


def checked(strategy: Strategy, targets: dict[str, float]) -> dict[str, float]:
    """``targets``, after a check that they keep the rules.

    Args:
        strategy: The strategy that returned them.
        targets: The share of its capital in each ticker.

    Returns:
        The targets.

    Raises:
        StrategyError: A ticker isn't the strategy's, a share isn't finite, or the shares'
            absolute values sum to more than 1.
    """
    for ticker, share in targets.items():
        if ticker not in strategy.tickers:
            raise StrategyError(f"{strategy.id}: {ticker!r} is not one of its tickers")
        if not math.isfinite(share):
            raise StrategyError(f"{strategy.id}: the share of {ticker} is not finite")
    if sum(abs(s) for s in targets.values()) > 1 + 1e-9:
        raise StrategyError(f"{strategy.id}: the shares sum to more than 1")
    return targets
