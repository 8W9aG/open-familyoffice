"""A ticker's quoted spread, from a published source, in place of the estimate (#841).

The harness estimates each month's spread from daily ranges (``spreads.py``). A range-based
estimate is mostly volatility when the true spread is tiny. It puts SPY at 25 to 45 basis
points, where its quoted spread is under one. On hourly bars, it puts GLD at about 10 basis
points and EURUSD at about 3, where the quoted spread is 1 (#1175). So the ticker of a
liquid fund, a large stock (#2302) or a currency pair can give its quoted spread in the
registry. It names the page that states the spread and the day it was read. The spread holds
from ``since``. Before decimalisation, a spread was a sixteenth or an eighth of a dollar, so
the estimate stays for the months before ``since``.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, https, positive, read_fields


@dataclass(frozen=True)
class Spread:
    """A quoted spread, and where it comes from.

    Attributes:
        bps: The spread, in basis points of the price.
        since: The first day it holds.
        source: The page that states it.
        checked: The day the page was read.
    """

    bps: float
    since: date
    source: str
    checked: date


def _day(path: Path, name: str, value: Any) -> date:
    """A field's date, from YAML's date or an ISO 8601 text.

    Args:
        path: The ticker's file, for the error.
        name: The field's name, for the error.
        value: The value.

    Returns:
        The date.

    Raises:
        RegistryError: The value isn't a date.
    """
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        raise RegistryError(f"{path}: spread.{name} {value!r} is not a date") from None


def spread(path: Path, value: Any) -> Spread:
    """Read a ticker's ``spread`` block.

    Args:
        path: The ticker's file, for the error.
        value: The parsed block.

    Returns:
        The spread.
    """
    f = read_fields(path, value, {"bps", "since", "source", "checked"}, set())
    return Spread(positive(path, "spread.bps", f["bps"]), _day(path, "since", f["since"]),
                  https(path, f["source"]), _day(path, "checked", f["checked"]))  # fmt: skip


def quoted(estimated: Mapping[str, float], quote: Spread | None,
           months: Iterable[str]) -> dict[str, float]:  # fmt: skip
    """Each month's spread: the quoted one from its ``since``, else the estimate.

    Args:
        estimated: The estimated spread of each month ("YYYY-MM"), as a share of the price.
        quote: The ticker's quoted spread, or None.
        months: Every month the run trades in.

    Returns:
        The spread of each month, as a share of the price.
    """
    if quote is None:
        return dict(estimated)
    start = quote.since.strftime("%Y-%m")
    out = {m: s for m, s in estimated.items() if m < start}
    out |= {m: quote.bps / 10_000 for m in months if m >= start}
    return out
