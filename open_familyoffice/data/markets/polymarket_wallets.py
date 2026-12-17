"""Polymarket's trades with the taker's wallet, for tests of copy trading (#3041).

This dataset is the ``polymarket`` dataset with one more field on each trade: ``wallet``, the
taker's proxy wallet. ``/v2/trades`` gives it as ``proxy_wallet``. It takes the same symbols:
a market's condition id, ``series:<slug>`` or ``tag:<slug>``
(:mod:`open_familyoffice.data.markets.polymarket`).

A bar holds floats only, so ``wallet`` is :func:`wallet_id`: the first 52 bits of the address,
as an integer. A float64 holds such an integer exactly. Two wallets share an id only when their
addresses share their first 13 hex digits. Among 10^5 wallets, the chance of any such pair is
about 10^-6.

It is a dataset of its own so that the ``polymarket`` dataset's stored trades stay as they
are. To add the field there, every stored trade would need to be read and written again.
"""

from __future__ import annotations

import functools
from typing import Any

from open_familyoffice.data.markets import polymarket

DATASET = "polymarket-wallets"  # the dataset's registry id
WALLET = "wallet"  # the field of the taker's wallet id
BITS = 52  # the bits of an address that the id keeps: a float64 holds them exactly
HEX = BITS // 4  # the hex digits of those bits


def wallet_id(address: str) -> float:
    """A wallet's id: the first :data:`BITS` bits of its address, as a float.

    Args:
        address: The address, such as ``0xfb30ac0f...``, in either case.

    Returns:
        The id.

    Raises:
        ValueError: The address is not ``0x`` and at least :data:`HEX` hex digits.
    """
    digits = address.lower().removeprefix("0x")
    if not address.lower().startswith("0x") or len(digits) < HEX:
        raise ValueError(f"{address!r} is not a wallet's address")
    return float(int(digits[:HEX], 16))


def trade_values(trade: dict[str, Any]) -> dict[str, float]:
    """A trade's values (:func:`polymarket.trade_values`) and its taker's wallet id.

    Args:
        trade: One trade from ``/v2/trades``.

    Returns:
        The values. A trade with no ``proxy_wallet`` has no ``wallet``.
    """
    found = polymarket.trade_values(trade)
    if trade.get("proxy_wallet"):
        found[WALLET] = wallet_id(trade["proxy_wallet"])
    return found


# Pull a market or a series as ``polymarket.fetch`` does, into this dataset's folder.
fetch = functools.partial(polymarket.fetch, dataset=DATASET, values=trade_values)
