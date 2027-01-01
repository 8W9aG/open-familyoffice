"""The value of a right to buy new shares, in the prices of a fund that sold rights (#5012, #5028).

On its ex-rights day, a fund's shares begin to trade without the right. The price falls by about
the right's value. A holder keeps the right, or sells it, so that part of the fall is no loss.
Alpha Vantage gives the value as a small split: 1.019 for SCD on 2025-06-12.

For most funds, Yahoo divides both the closes and the payouts before the day by that number. So
the returns count the right. For the funds of :data:`RIGHTS`, Yahoo divided only the payouts. It
left the closes as they traded, so the return of the day counts the whole fall. For BIT, BKT and
UTF, Yahoo also lists the split. That changes nothing here: a bar that was pulled after a split
is taken to carry it already (:mod:`open_familyoffice.data.markets.actions`).

The numbers are Alpha Vantage's split coefficients, read on 2026-12-31 and 2027-01-01 across all
220 funds of ``closed-end-funds``. Yahoo's payouts before each day are smaller than Alpha
Vantage's by the same number, and its closes are the same.

``Store.records`` divides the earlier prices of :data:`RIGHTS` (:func:`scaled`). The store's files
keep the bars as Yahoo sent them. Each day here is before the store's first pull of its fund.

A net asset value doesn't fall on the ex-rights day, and Yahoo doesn't divide it for recent
offers. So :func:`as_traded` restores the traded price by undoing both :data:`RIGHTS` and
:data:`YAHOO_RIGHTS` (#5028). :data:`YAHOO_RIGHTS` lists funds whose closes Yahoo divided without
dividing the net asset value. Older offers where Yahoo divided both (such as ``GDV`` and ``RVT``)
are left out.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "yahoo-finance"  # the dataset of every series below
# Each symbol's ex-rights day, and the number that divides the prices before it.
RIGHTS: Mapping[str, tuple[str, float]] = {
    "BHK": ("2025-05-27", 1.022),
    "BIT": ("2025-08-19", 1.029),
    "BKT": ("2025-09-29", 1.008),
    "BUI": ("2026-03-09", 1.025),
    "HYT": ("2026-01-02", 1.004),
    "NHS": ("2026-03-23", 1.005),
    "SCD": ("2025-06-12", 1.019),
    "TYG": ("2026-05-20", 1.025),
    "UTF": ("2025-09-22", 1.017),
}
# Funds whose earlier closes Yahoo already divided, while leaving the net asset value unscaled
# (#5028). Multiple offers multiply before earlier days. ACP's 2021-05-19 factor is Yahoo's 1.021,
# matching Yahoo's actual close division rather than Alpha Vantage's 1.007.
YAHOO_RIGHTS: Mapping[str, tuple[tuple[str, float], ...]] = {
    "ACP": (("2019-10-15", 1.026), ("2021-05-19", 1.021)),
    "AVK": (("2024-09-20", 1.027),),
    "BST": (("2021-06-17", 1.012),),
    "CLM": (("2025-04-21", 1.016),),
    "CRF": (("2025-04-21", 1.02),),
    "GAB": (("2017-11-03", 1.008), ("2021-06-01", 1.023), ("2026-03-02", 1.01)),
    "GGT": (("2024-06-28", 1.015),),
    "GGZ": (("2017-10-20", 1.035),),
    "GLV": (("2019-07-17", 1.001),),
    "GUT": (("2012-11-07", 1.026), ("2024-09-09", 1.026)),
    "JRI": (("2026-02-06", 1.007),),
    "NRO": (("2025-01-23", 1.048),),
    "UTG": (("2012-07-05", 1.034), ("2015-11-17", 1.022)),
}
# The fields that Yahoo left as they traded. It has divided the payouts already.
PRICES = ("Open", "High", "Low", "Close", "Adj Close")
VOLUME = "Volume"  # multiplied, so that a day's traded value stays the same


def scaled(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a daily series, with the prices before its ex-rights day divided.

    Args:
        source: The series.
        lines: Its lines, in the order the tick wrote them. A US bar's time is New York's
            midnight, on the same date in UTC.

    Returns:
        The lines in the same order. An earlier line is a copy with its prices divided and its
        volume multiplied. A series that is not in :data:`RIGHTS` gives ``lines`` itself.
    """
    right = RIGHTS.get(source.symbol) if source.dataset == DATASET else None
    if right is None:
        return lines
    ex, by = right
    return [
        {**line, "values": {name: _on_basis(name, value, by)
                            for name, value in line["values"].items()}}
        if line["time"][:10] < ex  # pragma: no mutate, equivalent: a longer slice sorts the same
        else line
        for line in lines
    ]  # fmt: skip


def _on_basis(name: str, value: float, by: float) -> float:
    """One field of an earlier bar, on the basis of the shares without the right.

    Args:
        name: The field's name.
        value: Its value.
        by: The number of :data:`RIGHTS`.

    Returns:
        A price over ``by``, the volume times ``by``, or any other field as it is.
    """
    if name in PRICES:
        return value / by
    return value * by if name == VOLUME else value


def as_traded(ticker: str, stamps: Sequence[float], closes: Sequence[float]) -> Sequence[float]:
    """A fund's closes as they traded, with rights divisions undone (#5012, #5028).

    Args:
        ticker: The fund's ticker, which is also its symbol.
        stamps: The time of each bar, in seconds since 1970.
        closes: The close of each bar, from ``Store.records``.

    Returns:
        The closes. A fund in neither :data:`RIGHTS` nor :data:`YAHOO_RIGHTS` gives ``closes``
        itself.
    """
    offers = YAHOO_RIGHTS.get(ticker)
    if offers is None:
        right = RIGHTS.get(ticker)
        if right is None:
            return closes
        offers = (right,)
    cuts = [(datetime.fromisoformat(ex).replace(tzinfo=UTC).timestamp(), by) for ex, by in offers]
    out: list[float] = []
    for at, close in zip(stamps, closes, strict=True):
        for start, by in cuts:
            if at < start:
                close *= by
        out.append(close)
    return out
