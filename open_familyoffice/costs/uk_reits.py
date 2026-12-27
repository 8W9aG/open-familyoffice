"""The rules of a UK real estate investment trust (REIT) that is listed in London (#4569).

A ticker's ``uk_reit`` field marks one. Two rules follow from it:

- **Stamp duty.** A buyer pays 0.5% of the value, and a seller pays nothing. So its fills pay
  the fees of :data:`VENUE`. An Irish fund of UK property companies, such as IUKP.L, isn't a
  UK company and has no UK register, so it pays no duty. It names ``ibkr-lse-funds``.
- **Property income.** Its payouts are the profits of a rental business, and not dividends. Their
  source is ``withholding.UK_PROPERTY``, which ``costs.dividend_tax`` taxes as income.

Its prices are in pence (:data:`CURRENCY`), and ``costs.currency`` converts them.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, flag

CURRENCY, VENUE = "GBX", "ibkr-lse"  # pence, and the key of costs.VENUES


def parse(path: Path, fields: Mapping[str, Any]) -> bool:
    """A ticker's ``uk_reit`` field, after a check of the fields that must go with it.

    Args:
        path: The ticker's file, for the error.
        fields: The ticker's fields.

    Returns:
        Whether the ticker is a UK REIT. False when it has no such field.

    Raises:
        RegistryError: The ticker isn't in real estate in pence, or names its own fees or the
            source of its dividends.
    """
    if "uk_reit" not in fields or not flag(path, "uk_reit", fields["uk_reit"]):
        return False
    if (fields["market"], fields["currency"]) != ("real estate", CURRENCY):
        raise RegistryError(f"{path}: a uk_reit is in real estate, in {CURRENCY}")
    if named := sorted({"fees", "dividend_source"} & set(fields)):
        raise RegistryError(f"{path}: uk_reit sets {' and '.join(named)}: remove it")
    return True


def fees(fields: Mapping[str, Any]) -> str | None:
    """The venue whose fees a UK REIT's fills pay (``Ticker.fees``).

    Args:
        fields: The ticker's fields.

    Returns:
        :data:`VENUE` for a UK REIT, else None.
    """
    return VENUE if fields.get("uk_reit") else None
