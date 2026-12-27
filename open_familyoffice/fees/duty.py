"""A stamp duty on a share trade: a share of its value, by the day and the side (#1547).

A venue's fee rule (``costs.CostModel.fee``) sees neither the day of a fill nor its side. China's
stamp duty depends on both, so a venue lists its periods in ``CostModel.duties``, and
:func:`charge` gives the duty of one fill.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Duty:
    """One period of a stamp duty.

    Attributes:
        start: The first day of the period, in the exchange's time zone.
        buy: The share of the value that a buyer pays.
        sell: The share of the value that a seller pays.
        source: The URL of the page that states the change.
    """

    start: date
    buy: float
    sell: float
    source: str


def charge(duties: Sequence[Duty], day: date, value: float) -> float:
    """The stamp duty of one fill.

    Args:
        duties: The venue's periods, oldest first. An empty list charges nothing.
        day: The trading date of the fill.
        value: The value of the fill, positive for a purchase and negative for a sale.

    Returns:
        The duty, at the rate of the last period that has started. A fill before the first
        period pays that period's rate, because an earlier rate isn't known here.

    Examples:
        >>> both = Duty(date(2005, 1, 24), 0.001, 0.001, "")
        >>> sale = Duty(date(2008, 9, 19), 0.0, 0.001, "")
        >>> charge((both, sale), date(2008, 9, 18), 1000.0)
        1.0
        >>> charge((both, sale), date(2008, 9, 19), 1000.0)
        0.0
        >>> charge((both, sale), date(2008, 9, 19), -1000.0)
        1.0
        >>> charge((), date(2008, 9, 19), -1000.0)
        0.0
    """
    if not duties:
        return 0.0
    period = duties[0]
    for later in duties[1:]:
        if day >= later.start:
            period = later
    return value * period.buy if value > 0 else -value * period.sell
