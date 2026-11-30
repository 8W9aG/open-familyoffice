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
from typing import Any, cast

from open_familyoffice.cash import RISK_FREE
from open_familyoffice.interpreter import interpret
from open_familyoffice.schedule import DAILY, bar_horizon
from open_familyoffice.spec import filed_fields
from open_familyoffice.store import Bar, Store
from open_familyoffice.units import Registry, Source, Strategy

Targets = Callable[["Data", datetime], dict[str, float]]
XBRL = "sec-xbrl"  # a ticker's source here has its CIK, and a rule reads it by field (#828)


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

    def filed(self, ticker: str, field: str) -> list[Bar]:
        """The bars of one field of a ticker's filings in ``sec-xbrl`` (#828).

        Args:
            ticker: The ticker's id.
            field: The field, one of ``xbrl.FIELDS``.

        Returns:
            The bars, in time order, or none when the ticker has no such source.
        """
        cik = _cik(self.registry, ticker)
        return self.series.get(Source(XBRL, f"{cik}.{field}"), []) if cik else []


def _cik(registry: Registry, ticker: str) -> str | None:
    """A ticker's CIK in ``sec-xbrl``, or None when it has no such source.

    Args:
        registry: The registry.
        ticker: The ticker's id.

    Returns:
        The CIK.
    """
    return next((s.symbol for s in registry.tickers[ticker].sources if s.dataset == XBRL), None)


def filed(registry: Registry, strategy: Strategy) -> list[Source]:
    """The ``sec-xbrl`` series that a strategy's rule reads: each field of each ticker (#828).

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The series, by ticker and then field.
    """
    fields = sorted(filed_fields(strategy.rule)) if strategy.rule else []
    ciks = [c for t in strategy.tickers if (c := _cik(registry, t))]
    return [Source(XBRL, f"{cik}.{field}") for cik in ciks for field in fields]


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


def reads(registry: Registry, strategy: Strategy) -> list[Source]:
    """Every series a strategy reads: its tickers' first sources, its datasets and its filings.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The series, in that order.
    """
    firsts = [registry.tickers[t].sources[0] for t in strategy.tickers]
    return [*firsts, *strategy.datasets, *filed(registry, strategy)]


def records(registry: Registry, store: Store,
            held: list[Strategy]) -> dict[Source, list[dict[str, Any]]]:  # fmt: skip
    """The stored lines of every series that the strategies read, each at their bars (#840).

    An hourly strategy reads hourly bars, and any other daily bars
    (:func:`schedule.bar_horizon`). The bill rate is daily for every strategy.

    Args:
        registry: The registry.
        store: The store.
        held: The strategies, such as a portfolio's holdings.

    Returns:
        Each series' lines, the bill rate's included.

    Raises:
        ValueError: Two of the strategies read one series at different bars. The harness
            keeps one series of lines for each source, so it can't run them together yet.
    """
    bars: dict[Source, str] = {RISK_FREE: DAILY}
    for s in held:
        for source in reads(registry, s):
            if bars.setdefault(source, bar_horizon(s.horizon)) != bar_horizon(s.horizon):
                raise ValueError(f"{source.dataset}/{source.symbol} is read as hourly and as"
                                 " daily bars, which one run can't mix yet (#840)")  # fmt: skip
    return {source: store.records(source, b) for source, b in bars.items()}
