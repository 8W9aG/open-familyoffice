"""What a live portfolio holds after the tick: its strategies' targets, combined (#1262, #4522).

The tick calls :func:`combined` and writes the result to the portfolio's ledger. This module
only reads, so an error here leaves the ledger as it was.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from open_familyoffice.betting import event_replay
from open_familyoffice.portfolios import weights as holding_weights
from open_familyoffice.schedule import bar_horizon, finest
from open_familyoffice.sizing.weights import net_buffer
from open_familyoffice.store.store import Store
from open_familyoffice.switching import paper as regime_paper
from open_familyoffice.tick_reads import (
    drifted_at,
    fills,
    portfolio_closes,
    portfolio_decision_time,
    targets_at,
)
from open_familyoffice.units import WINDOWED_WEIGHTINGS, Portfolio, Registry


def combined(
    registry: Registry, store: Store, p: Portfolio, now: datetime
) -> tuple[datetime, dict[str, float], dict[str, float], dict[str, Any] | None] | str:
    """A live portfolio's combined targets for the newest closed bar.

    Args:
        registry: The registry.
        store: The store.
        p: The portfolio, not a pool.
        now: The tick's time.

    Returns:
        The decision's time, the targets, the fill prices and a regime's line or None. Or why
        the portfolio can't act now.
    """
    for h in p.holdings:  # its ledger has orders, not targets (#1755)
        if event_replay.is_contracts(registry, registry.strategies[h.strategy]):
            return f"{h.strategy} trades contracts, which a paper portfolio can't hold yet"
    at = portfolio_decision_time(registry, store, p, now)
    if isinstance(at, str):
        return at
    bars = bar_horizon(finest([registry.strategies[h.strategy].horizon for h in p.holdings]))
    prices = fills(registry, store, p.tickers, at, bars, now=now, fallback=True)
    # Each strategy's latest targets at or before ``at``, drifted to ``at`` by the fill prices.
    # The backtest drifts a member's book between its decisions by the same rule (#2068).
    # Every holding must have acted by then.
    shares = {}
    for h in p.holdings:
        ledger = store.ledger("strategies", h.strategy)
        if targets_at(ledger, at) is None:
            return f"{h.strategy} has not acted yet"
        shares[h.strategy] = drifted_at(ledger, at, prices)
    # Only windowed weightings read closes, strictly as visible at ``at`` (before its close).
    closes = {}  # pragma: no mutate, equivalent: no other weighting reads it
    if p.weighting in WINDOWED_WEIGHTINGS:
        closes = portfolio_closes(registry, store, p.tickers, at, bars)
    regime = regime_paper.decide(registry, store, p, at)  # None for another weighting (#3272)
    if isinstance(regime, str):
        return regime
    total: dict[str, float] = {}
    by_strategy = regime.weights if regime else holding_weights(p, shares, closes)
    for sid, weight in by_strategy.items():
        for ticker, share in shares[sid].items():
            total[ticker] = total.get(ticker, 0.0) + weight * share
    if p.buffer is not None:  # as the backtest does, on the weights drifted to now (#1640)
        drifted = drifted_at(store.ledger("portfolios", p.id), at, prices)
        total = net_buffer(total, drifted, p.buffer)
    return at, total, prices, regime.line if regime else None
