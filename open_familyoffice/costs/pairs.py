"""A currency pair's ``rates`` block in the registry: the short rates of its two currencies (#1081).

:mod:`fxcarry` reads the block to credit a held pair with its base rate less its quote rate.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, read_fields

FX = "fx"  # the market of a currency pair: a holding of it earns its two short rates' gap


@dataclass(frozen=True)
class Rates:
    """The short-rate series of a currency pair's two currencies, as ticker ids.

    A long position in the pair earns the base currency's rate and pays the quote currency's.
    """

    base: str
    quote: str


def rates(path: Path, value: Any, pair: bool) -> Rates | None:
    """A ticker's ``rates`` block: the ticker ids of its base and quote short rates.

    A held pair earns its rates' gap, so a tradable pair must name its rates. No other ticker
    has the block.

    Args:
        path: The ticker's file, for the error.
        value: The block's value, or None when the ticker has no block.
        pair: Whether the ticker is a tradable ticker in :data:`FX`.

    Returns:
        The rates, or None for a ticker that isn't a tradable pair. ``units.load`` checks that
        each id is a ticker.

    Raises:
        RegistryError: A tradable pair has no block, or another ticker has one.
    """
    if pair != (value is not None):
        raise RegistryError(f"{path}: a tradable ticker in {FX} needs a rates block, "
                            "and no other ticker has one")  # fmt: skip
    if value is None:
        return None
    f = read_fields(path, value, {"base", "quote"}, set())
    return Rates(str(f["base"]), str(f["quote"]))


def real_exchange_rate(path: Path, fields: Mapping[str, Any], pair: bool) -> str | None:
    """A currency pair's optional ``real_exchange_rate``: its base currency's real rate (#5079).

    Args:
        path: The ticker's file, for the error.
        fields: The ticker's fields.
        pair: Whether the ticker is a tradable ticker in :data:`FX`.

    Returns:
        The id of the ticker whose series is the base currency's real effective exchange rate,
        or None when the pair names none. ``units.load`` checks that the id is a ticker.

    Raises:
        RegistryError: A ticker that isn't a tradable pair has the field, or it isn't text.
    """
    if "real_exchange_rate" not in fields:
        return None
    named = fields["real_exchange_rate"]
    if not pair or not isinstance(named, str):
        raise RegistryError(f"{path}: real_exchange_rate names one ticker, "
                            f"and only a tradable ticker in {FX} has it")  # fmt: skip
    return named
