"""What the registry holds in each market, which the draw's stages read (``draw.py``, #610)."""

from __future__ import annotations

from open_familyoffice.sizing.passive import researched
from open_familyoffice.units import ECONOMIC, HORIZONS, Registry, Strategy


def priced(registry: Registry) -> dict[str, set[str]]:
    """The horizons at which each market can be priced by a registered dataset.

    A dataset prices a horizon when it has that frequency or a finer one: daily bars make
    weekly, monthly and quarterly ones.

    Args:
        registry: The registry.

    Returns:
        Each market's horizons, for the tickers that trade.
    """
    out: dict[str, set[str]] = {}
    for ticker in registry.tickers.values():
        if not ticker.tradable or ticker.market == ECONOMIC:
            continue
        for source in ticker.sources:
            finest = max(HORIZONS.index(f) for f in registry.datasets[source.dataset].frequencies)
            out.setdefault(ticker.market, set()).update(HORIZONS[: finest + 1])
    return out


def markets_of(registry: Registry, strategy: Strategy) -> set[str]:
    """The markets a strategy trades.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        Its tickers' markets.
    """
    return {registry.tickers[t].market for t in strategy.tickers}


def strategy_horizons(registry: Registry, market: str) -> set[str]:
    """The horizons of the strategies in a market, which a portfolio there can have (#1725).

    Args:
        registry: The registry.
        market: The market.

    Returns:
        The horizon of each strategy that trades the market, none when no strategy does.
    """
    return {s.horizon for s in researched(registry) if market in markets_of(registry, s)}
