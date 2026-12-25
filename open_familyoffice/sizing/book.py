"""A strategy's targets after the book that it holds now, for a tick and for a portfolio member.

A trading buffer (#1429) and a passive strategy (#3933) read the weights that they hold, drifted
to now. Any other strategy's targets come from its data alone.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING

from open_familyoffice.sizing.passive import NONE
from open_familyoffice.sizing.weights import apply_buffer, buffer_of

if TYPE_CHECKING:
    from open_familyoffice.units import Strategy


def reads_book(strategy: Strategy) -> bool:
    """Whether a strategy's targets depend on the weights that it holds now.

    Args:
        strategy: The strategy.

    Returns:
        True with a trading buffer (#1429), and for a passive strategy (#3933).
    """
    return strategy.passive is not None or buffer_of(strategy) is not None


def booked(strategy: Strategy, target: dict[str, float],
           held: Mapping[str, float]) -> dict[str, float]:  # fmt: skip
    """A strategy's targets after its own book: buffered, or left to drift.

    Args:
        strategy: The strategy.
        target: Its targets now.
        held: Its own weights, drifted to now.

    Returns:
        The targets to trade to. A passive strategy that never rebalances keeps ``held``
        while it holds every ticker of ``target``.
    """
    if strategy.passive is not None:
        keeps = strategy.passive.rebalance == NONE and target.keys() <= held.keys()
        return dict(held) if keeps else target
    buffer = buffer_of(strategy)
    return target if buffer is None else apply_buffer(target, held, buffer, strategy.leverage)
