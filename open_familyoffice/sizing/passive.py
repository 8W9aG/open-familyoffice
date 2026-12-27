"""Passive strategies: tickers bought at fixed weights and held, with no signal (#3933).

A strategy with a ``passive`` block claims no edge. It is a reference to compare with, and a
passive core that a portfolio can hold. So it has no rule and no parameter. Its benchmark is
something other than what it holds, and its verdict is ``evaluation.REFERENCE``.

It runs the same policy as the harness's own benchmark (``one_over_n.buy_and_hold``), with its
own weights in place of equal ones. A policy reads the weights drifted to now, which a rule
can't, so ``harness.strategy_policy`` calls :func:`policy` for a :class:`Hold`.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.fields import RegistryError, choice, read_fields

if TYPE_CHECKING:  # the registry imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.one_over_n import Policy
    from open_familyoffice.units import Registry, Strategy

BENCHMARK = "SPY"  # the benchmark of a passive strategy that names none
HORIZON, NONE = "horizon", "none"  # rebalance on the strategy's horizon, or never
REBALANCE = (HORIZON, NONE)
# The markets whose tickers a passive strategy can hold. Each one is bought with cash and has no
# expiry. A pair and a future post no capital, and a contract or a bet ends.
MARKETS = ("equities", "bonds", "commodities", "real estate", "crypto")
# The fields of a strategy that acts on a signal, which a passive one can't have.
ACTIVE_ONLY = ("rule", "parameters", "reads", "datasets", "edges", "search", "leverage",
               "family", "source", "model", "fill")  # fmt: skip


@dataclass(frozen=True)
class Passive:
    """What a passive strategy holds.

    Attributes:
        weights: Each ticker's share of the capital, above 0. They sum to 1.
        rebalance: :data:`HORIZON` to trade back to the weights each time the strategy's
            horizon is due, or :data:`NONE` to let them drift.
    """

    weights: Mapping[str, float]
    rebalance: str


def parse(path: Path, data: Mapping[str, Any], tickers: Sequence[str]) -> Passive | None:
    """A strategy's ``passive`` block, after a check that it holds each ticker and has no signal.

    Args:
        path: The strategy's file, for the error.
        data: The strategy's fields.
        tickers: The strategy's tickers.

    Returns:
        The block, or None when the strategy has none.

    Raises:
        RegistryError: The block is malformed, or the strategy has a field of
            :data:`ACTIVE_ONLY` or acts hourly.
    """
    if "passive" not in data:
        return None
    if extra := [name for name in ACTIVE_ONLY if name in data]:
        raise RegistryError(f"{path}: a passive strategy has no signal: remove {', '.join(extra)}")
    if data["horizon"] == "hourly":
        raise RegistryError(f"{path}: a passive strategy can't be hourly")
    f = read_fields(path, data["passive"], {"weights", "rebalance"}, set())
    weights = f["weights"]
    if not isinstance(weights, dict) or set(weights) != set(tickers):
        raise RegistryError(f"{path}: passive weights must give each of its tickers a weight")
    for ticker, w in weights.items():
        if isinstance(w, bool) or not isinstance(w, int | float) or w <= 0:
            raise RegistryError(f"{path}: the passive weight of {ticker} is not positive")
    if not math.isclose(sum(weights.values()), 1):
        raise RegistryError(f"{path}: the passive weights don't sum to 1")
    return Passive({t: float(weights[t]) for t in tickers},
                   choice(path, "rebalance", f["rebalance"], REBALANCE))  # fmt: skip


def benchmark(path: Path, data: Mapping[str, Any], held: Passive | None) -> str | None:
    """A strategy's ``benchmark``, or the default of its kind.

    Args:
        path: The strategy's file, for the error.
        data: The strategy's fields.
        held: Its ``passive`` block, or None.

    Returns:
        The ticker id or "cash". With no field, :data:`BENCHMARK` for a passive strategy, and
        None for another, which is judged against buy and hold of its own tickers.

    Raises:
        RegistryError: The value is not a non-empty string.
    """
    named = data.get("benchmark")
    if named is None:
        return None if held is None else BENCHMARK
    if not isinstance(named, str) or not named:
        raise RegistryError(f"{path}: benchmark must be a ticker id or 'cash'")
    return named


def schema() -> dict[str, Any]:
    """The JSON Schema of the ``passive`` block, for ``expr.schema``.

    Returns:
        The schema.
    """
    weight = {"type": "number", "exclusiveMinimum": 0, "maximum": 1}
    return {"type": "object", "additionalProperties": False, "required": ["weights", "rebalance"],
            "properties": {"weights": {"type": "object", "minProperties": 1,
                                       "additionalProperties": weight},
                           "rebalance": {"enum": list(REBALANCE)}}}  # fmt: skip


def check(reg: Registry, s: Strategy) -> None:
    """Check a passive strategy's tickers and benchmark, and that no family rests on one.

    Args:
        reg: The registry.
        s: The strategy, passive or not.

    Raises:
        RegistryError: A passive strategy holds a ticker outside :data:`MARKETS`, or only its
            own benchmark. Or ``s`` names a passive strategy as its family.
    """
    where = f"strategies/{s.id}"
    if s.family is not None and reg.strategies[s.family].passive is not None:
        raise RegistryError(f"{where}: family {s.family!r} is passive, so it is no trial")
    if s.passive is None:
        return
    if bad := [t for t in s.tickers if reg.tickers[t].market not in MARKETS]:
        raise RegistryError(f"{where}: a passive strategy can't hold {', '.join(bad)}: "
                            f"its tickers are in {', '.join(MARKETS)}")  # fmt: skip
    if s.tickers == (s.benchmark,):
        raise RegistryError(f"{where}: its benchmark {s.benchmark} is all that it holds: name "
                            "another ticker, or 'cash'")  # fmt: skip


def researched(reg: Registry) -> list[Strategy]:
    """The strategies that test an idea: every one that isn't passive.

    Args:
        reg: The registry.

    Returns:
        The strategies, in the registry's order.
    """
    return [s for s in reg.strategies.values() if s.passive is None]


@dataclass(frozen=True)
class Hold:
    """A passive strategy's ``targets`` function, which reads only which tickers have a price.

    Attributes:
        passive: What the strategy holds.
    """

    passive: Passive

    def __call__(self, data: Any, _now: datetime) -> dict[str, float]:
        """The weights of a rebalance now, as the tick asks for them.

        Args:
            data: The strategy's data (``strategies.Data``).
            _now: The time. Not read.

        Returns:
            Each priced ticker's share. The shares sum to 1, or there are none with no price.
        """
        from open_familyoffice.evaluation.one_over_n import shares  # a cycle through the spec

        held = [t for t in self.passive.weights if data.ticker(t)]
        return shares(held, self.passive.weights) if held else {}


class _Span:
    """The days on which a ticker has a price: from its first close to its last."""

    def __init__(self, lines: Sequence[Mapping[str, Any]]) -> None:
        """Find the first and the last day with a close.

        Args:
            lines: The ticker's stored lines.
        """
        days = [trading_date(datetime.fromisoformat(line["time"])) for line in lines
                if (line["values"].get("Close") or 0) > 0]  # fmt: skip
        self.first = min(days, default=date.max)
        # A ticker with no close starts after every day, so its last day is never read.
        self.last = max(days, default=date.min)  # pragma: no mutate, equivalent: never read

    def __contains__(self, now: datetime) -> bool:
        """Whether the ticker trades on the day of ``now``.

        Args:
            now: The time.

        Returns:
            True from the first day to the last.
        """
        return self.first <= trading_date(now) <= self.last


@dataclass(frozen=True)
class _Listing:
    """What the policies of ``one_over_n`` read of a market: when each ticker has a close."""

    closes: Mapping[str, Any]


def policy(registry: Registry, records: Mapping[Any, Any], hold: Hold) -> Policy:
    """A passive strategy as a policy, as the harness's own buy and hold is one.

    It buys at the first time, with no wait for a visible bar, because it reads no signal. When
    a ticker lists later, the book is shared again by the weights of the tickers listed then.

    Args:
        registry: The registry.
        records: Each series' stored lines, which say when each ticker trades.
        hold: The strategy's ``targets`` function.

    Returns:
        The policy.
    """
    from open_familyoffice.evaluation.one_over_n import buy_and_hold, listed, shares  # a cycle

    weights = hold.passive.weights
    tickers = list(weights)
    m: Any = _Listing({t: _Span(records[registry.tickers[t].price_in(records)]) for t in tickers})
    if hold.passive.rebalance == NONE:
        return buy_and_hold(tickers, m, weights)
    return lambda now, _drifted: shares(listed(tickers, m, now), weights)
