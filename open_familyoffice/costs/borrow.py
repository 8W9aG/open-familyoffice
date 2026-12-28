"""A ticker's own fee to borrow its shares, for a short position (#4585).

A short seller borrows the shares and pays the lender a yearly fee on their value. A venue has
one default fee for every stock (``CostModel.borrow_fee``). That fee is too low for a share that
is hard to borrow, such as most closed-end funds. So a ticker can state its own fee in the
registry. The fee is that of one day, and it stands in for every day of a run.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, positive, read_fields

SCHEMES = ("https://", "ftp://")  # a broker can list its fees only on an FTP server


@dataclass(frozen=True)
class Borrow:
    """A ticker's fee to borrow, and where it comes from.

    Attributes:
        rate: The fee, as a share of the position's value a year.
        source: The page or file that states it.
        checked: The day that it was read.
    """

    rate: float
    source: str
    checked: date


def borrow(path: Path, value: Any) -> Borrow:
    """Read a ticker's ``borrow`` block.

    Args:
        path: The ticker's file, for the error.
        value: The parsed block, with the fee in percent a year.

    Returns:
        The fee.

    Raises:
        RegistryError: A field is missing or unknown, ``checked`` is not a date, or ``source``
            starts with none of :data:`SCHEMES`.
    """
    f = read_fields(path, value, {"percent", "source", "checked"}, set())
    if not isinstance(f["checked"], date):
        raise RegistryError(f"{path}: borrow.checked {f['checked']!r} is not a date")
    source = str(f["source"])
    if not source.startswith(SCHEMES):
        raise RegistryError(f"{path}: borrow.source {source!r} must start with "
                            + " or ".join(SCHEMES))  # fmt: skip
    return Borrow(positive(path, "borrow.percent", f["percent"]) / 100, source, f["checked"])
