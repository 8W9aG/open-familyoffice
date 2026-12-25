"""What an option's price needs besides its quote: the stock, its dividends and the rate (#4127).

Each value is one that was public on the quote day. The close is the price that traded, with no
adjustment for a later split. The rate is the last yield before the day. The dividends to come
are projected from the ones paid.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta
from statistics import median
from typing import Any

from open_familyoffice.data.markets.alpha_vantage_prices import AV_DIVIDEND, AV_FIELDS, AV_SPLIT

QUARTER = timedelta(days=91)  # a US company pays its dividend once a quarter
YEAR = timedelta(days=365)
# A payment this late is still expected, on the next day. After that, the company has skipped it.
GRACE = timedelta(days=30)


@dataclass(frozen=True)
class Underlying:
    """A stock's closes, dividends and splits, and the three-month Treasury yield."""

    closes: dict[date, float]
    paid: list[tuple[date, float]]  # each ex-date and its cash a share, in time order
    splits: list[tuple[date, float]]  # each day and the new shares for one old share
    yields: list[tuple[date, float]]  # each day's yield in percent, in time order

    def rate(self, day: date) -> float | None:
        """The riskless rate known on a day.

        Args:
            day: The quote day.

        Returns:
            The last yield before ``day``, compounded continuously, or None when there is none.
        """
        known = [value for when, value in self.yields if when < day]
        # The Treasury quotes a yield that compounds twice a year.
        return 2 * math.log1p(known[-1] / 200) if known else None

    def expected(self, day: date, expiry: date) -> tuple[tuple[float, float], ...]:
        """The dividends that a buyer on ``day`` could expect before an option's expiry.

        The next payments come a quarter apart after the last one. Each is the median of the
        payments of the last year, because a fund's payments can differ much.

        Args:
            day: The quote day.
            expiry: The option's last day.

        Returns:
            Each payment's years from ``day`` to its ex-date, and its cash a share. It is empty
            when the stock paid nothing in the last year or has skipped a payment.
        """
        recent = [
            (when, cash / math.prod(ratio for at, ratio in self.splits if when < at <= day))
            for when, cash in self.paid
            if day - YEAR < when <= day
        ]
        if not recent or recent[-1][0] + QUARTER + GRACE < day:
            return ()
        cash = median(amount for _, amount in recent)
        due = max(recent[-1][0] + QUARTER, day + timedelta(days=1))
        found = []
        while due <= expiry:
            found.append(((due - day) / YEAR, cash))
            due += QUARTER
        return tuple(found)


def parse(days: dict[str, dict[str, str]], yields: list[dict[str, Any]]) -> Underlying:
    """Read Alpha Vantage's daily rows and Treasury yields.

    Args:
        days: The rows of ``TIME_SERIES_DAILY_ADJUSTED``, by date (YYYY-MM-DD).
        yields: The ``data`` list of ``TREASURY_YIELD``. A holiday's value is ``"."``.

    Returns:
        The stock's data, in time order.
    """
    rows = [(date.fromisoformat(day), days[day]) for day in sorted(days)]
    return Underlying(
        closes={day: float(row[AV_FIELDS["Close"]]) for day, row in rows},
        paid=[(day, float(row[AV_DIVIDEND])) for day, row in rows if float(row[AV_DIVIDEND])],
        splits=[(day, float(row[AV_SPLIT])) for day, row in rows if float(row[AV_SPLIT]) != 1],
        yields=sorted(
            (date.fromisoformat(row["date"]), float(row["value"]))
            for row in yields
            if row["value"] != "."
        ),
    )
