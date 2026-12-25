"""Paper trading of a regime portfolio in the hourly tick (#3272).

A portfolio with the ``regime`` weighting switches between two sets of weights
(:mod:`open_familyoffice.switching.regime`). The backtest keeps the switch in its policy. Each
tick is a new process, so it keeps the switch in the portfolio's ledger:

- **Read.** :func:`decide` reads the condition at the decision's time through
  ``harness.strategy_policy``, the backtest's own reader. The tick pulls the series that the
  condition reads, as it pulls a strategy's (:func:`conditions`).
- **Keep.** Each ledger line has a ``regime`` field. It holds the condition's ``reading`` and the
  state in force (``on``). ``kept`` is the number of decisions since the state was last set. A
  blend has no switch, so its field has only its weight, as ``on``.
- **Rebuild.** Each decision rebuilds the switch from the last line before it. So a later
  revision of the data can't change a past state.
- **Start.** With a ``hold`` above 1, the state depends on the past decisions. So the first
  decision runs the switch over the portfolio's past decision times in the store
  (:func:`history`). The paper trade then starts in the backtest's state.

A period in which the tick never ran has no decision, so it doesn't count toward ``hold``.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any, cast

from open_familyoffice import strategies as code
from open_familyoffice.data.markets.actions import CLOSE, basis
from open_familyoffice.data.markets.align import by_day, carry
from open_familyoffice.evaluation.harness import strategy_policy
from open_familyoffice.schedule import due, finest, period
from open_familyoffice.store.store import Store
from open_familyoffice.switching.regime import Regime, Switch, blended, holds, weights
from open_familyoffice.units import Portfolio, Registry, Strategy

KIND = "portfolios"  # the ledger kind of a regime portfolio
FIELD = "regime"  # the ledger line's field that holds the state


@dataclass(frozen=True)
class Decision:
    """A regime portfolio's state at one decision.

    Attributes:
        weights: Each strategy's weight in that state, by its id.
        line: The ``regime`` field of the decision's ledger line.
    """

    weights: dict[str, float]
    line: dict[str, Any]


def conditions(registry: Registry) -> list[Strategy]:
    """Each regime portfolio's condition, as a strategy with the portfolio's status.

    The tick plans a condition's series from this, as it plans a strategy's. So a live
    portfolio's condition is pulled before the live units act, and a retired one's isn't pulled.

    Args:
        registry: The registry.

    Returns:
        The conditions, in the portfolios' order.
    """
    return [replace(p.regime.signal, status=p.status)
            for p in registry.portfolios.values() if p.regime is not None]  # fmt: skip


def history(registry: Registry, store: Store, p: Portfolio, at: datetime) -> list[datetime]:
    """The portfolio's decision times in the periods before the one of ``at``.

    Its backtest acts at the same times (``harness.simulate``). Each one is the first bar of
    its tickers in a period of its finest strategy's horizon.

    Args:
        registry: The registry.
        store: The store.
        p: The portfolio.
        at: The time of the decision.

    Returns:
        The times, oldest first. It is empty when the store has no earlier bar.
    """
    held = [registry.strategies[h.strategy] for h in p.holdings]
    horizon = finest([s.horizon for s in held])
    records = code.at_bars(registry, code.records(registry, store, held), held)
    closes = {}
    for ticker, delay in code._ticker_delays(registry, held).items():
        bars = basis(records[registry.tickers[ticker].price_in(records)], at, delay)
        closes[ticker] = {datetime.fromisoformat(b.time): b.values[CLOSE] for b in bars
                          if b.values.get(CLOSE, 0) > 0}  # fmt: skip
    times: list[datetime] = []
    for t in carry(by_day(closes))[0]:
        if period(t, horizon) == period(at, horizon):
            break
        if due(times[-1] if times else None, horizon, t):
            times.append(t)
    return times


def rebuilt(ledger: Sequence[dict[str, Any]], hold: int, at: datetime) -> Switch | None:
    """The switch as the last decision before ``at`` left it.

    Args:
        ledger: The portfolio's ledger lines, oldest first.
        hold: The fewest decisions that a state is kept.
        at: The time of the decision.

    Returns:
        The switch, or None when no line before ``at`` has a switch's state.
    """
    for line in reversed(ledger):
        kept = line.get(FIELD, {}).get("kept")
        if kept is not None and datetime.fromisoformat(line["at"]) < at:
            switch = Switch(hold)
            switch.state, switch.kept = line[FIELD]["on"], kept
            return switch
    return None


def _reader(registry: Registry, store: Store,
            signal: Strategy) -> Callable[[datetime], dict[str, float]]:  # fmt: skip
    """The condition's targets at a time, as the backtest reads them (``portfolios.regime_reader``).

    Args:
        registry: The registry.
        store: The store.
        signal: The condition.

    Returns:
        The targets as a function of the time. The rule ignores the drifted weights, because a
        condition has no buffer.
    """
    rule = cast(code.Targets, code.targets_for(signal))  # pragma: no mutate, equivalent: a cast
    policy = strategy_policy(registry, signal, code.records(registry, store, [signal]), rule)
    return lambda t: policy(t, {})  # pragma: no mutate, equivalent: the rule ignores the weights


def _started(registry: Registry, store: Store, p: Portfolio, regime: Regime,
             read: Callable[[datetime], dict[str, float]], at: datetime) -> Switch:  # fmt: skip
    """The switch of a portfolio's first decision, run over its past decision times.

    Args:
        registry: The registry.
        store: The store.
        p: The portfolio.
        regime: Its regime.
        read: The condition's targets at a time.
        at: The time of the decision.

    Returns:
        The switch. With a hold of 1 the past doesn't change the state, so it has no state yet.
    """
    switch = Switch(regime.hold)
    if regime.hold > 1:
        for t in history(registry, store, p, at):
            switch.step(holds(read(t)))
    return switch


def decide(registry: Registry, store: Store, p: Portfolio, at: datetime) -> Decision | str | None:
    """A portfolio's regime state at one decision, with the weights of that state.

    Args:
        registry: The registry.
        store: The store, with the portfolio's ledger.
        p: The portfolio.
        at: The time of the decision.

    Returns:
        The decision, None for a portfolio with no regime, or the error when the condition
        can't be read.
    """
    regime = p.regime
    if regime is None:
        return None
    try:
        read = _reader(registry, store, regime.signal)
        if regime.blend:
            share = blended(read(at))
            return Decision(weights(regime, share), {"on": share})
        switch = (rebuilt(store.ledger(KIND, p.id), regime.hold, at)
                  or _started(registry, store, p, regime, read, at))  # fmt: skip
        reading = holds(read(at))
        on = switch.step(reading)
    except Exception as error:  # noqa: BLE001 (one portfolio mustn't stop the tick)
        return f"error: {type(error).__name__}: {error}"[:300]
    return Decision(weights(regime, on), {"reading": reading, "on": on, "kept": switch.kept})
