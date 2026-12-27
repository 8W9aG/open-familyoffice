"""What a buyer or a seller of a pump.fun token gets, from the reserves at the time (#1713).

A new token trades against a bonding curve. The curve holds quote (SOL) and tokens, and the
product of the two stays the same in a trade. When the curve has sold its tokens, the token
graduates: a pool that works in the same way takes over. So the reserves at a time give the
price and the slippage of any trade.

Two differences matter here. The curve's quote reserve is partly virtual: the seller can only get
the real part. And the pool's fees fall as the token's value rises, but the fee here is always
the highest one, :data:`FEE`.

Every function works on arrays, with one item for each token.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FEE = 0.0125  # of the quote, on each trade: https://pump.fun/docs/fees (7 December 2026)
SIZE = 1 / 60  # a purchase, as a part of the curve's first quote reserve: 0.5 SOL of 30
PRIORITY = 1 / 30_000  # what each transaction pays to be included, on the same scale: 0.001 SOL
WITHHELD = 279.9e6 / 1_073e6  # the part of the curve's first token reserve that it never sells

Floats = NDArray[np.float64]
Flags = NDArray[np.bool_]


@dataclass(frozen=True)
class Reserves:
    """The reserves that each token trades against at a time.

    Attributes:
        quote: The quote reserve that sets the price, as a part of the curve's first one.
        tokens: The token reserve, as a part of the curve's first one.
        real: The quote that a seller can take out, on the scale of ``quote``.
        pooled: Whether the token has graduated to a pool.
    """

    quote: Floats
    tokens: Floats
    real: Floats
    pooled: Flags

    @property
    def price(self) -> Floats:
        """The price of a token, as a multiple of the price at its launch."""
        return self.quote / self.tokens


def buy(at: Reserves, size: float = SIZE) -> tuple[Floats, float]:
    """Buy every token with the same amount of quote.

    Args:
        at: The reserves before the purchase.
        size: The quote that goes into the reserves.

    Returns:
        The tokens that each purchase gives, and its cost with the fee and the priority fee.
        The tokens are not a number when the curve has too few left to sell.
    """
    got = at.tokens * size / (at.quote + size)
    left = np.where(at.pooled, 0.0, WITHHELD)
    return np.where(at.tokens - got >= left, got, np.nan), size * (1 + FEE) + PRIORITY


def sell(at: Reserves, amount: Floats, size: float = SIZE) -> Floats:
    """Sell every holding.

    On a curve, the holder's own purchase is still in the reserves, because nobody else could
    take it out. So a token that no one else trades gives back ``size``, less the fee. In a pool,
    the sale pays its full price impact.

    Args:
        at: The reserves before the sale, as the chain has them, without the holder's purchase.
        amount: The tokens held.
        size: The quote that the purchase put into the reserves.

    Returns:
        The quote that each sale gives after its fees. It is never negative, because a holder can
        keep a token that isn't worth a transaction.
    """
    gross = at.quote * amount / (at.tokens + np.where(at.pooled, amount, -amount))
    held = np.where(at.pooled, np.inf, at.real + size)
    return np.maximum(np.minimum(gross, held) * (1 - FEE) - PRIORITY, 0.0)
