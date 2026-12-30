"""The distributions of a fund that Yahoo doesn't list, from the fund's own filings (#4813).

SHRIX (Stone Ridge High Yield Reinsurance Risk Premium Fund) started in February 2013. Yahoo's
first distribution is of March 2019. So each earlier payment shows as a loss: Yahoo's bars give
-0.5% for 2016, and the fund's prospectus gives +6.7%.

The amounts come from two filed sources:

- **The total of each fiscal year, to October.** The annual reports give 0.14 dollars a share for
  2013 and 0.61 for 2014. They give 0.88 for 2015 and 0.55 for 2016. For 2017
  and 2018, the total follows from the filed net asset values and the filed income.
- **The days.** The reports don't give them. A payment's day is a day in the fund's usual payment
  weeks on which the price dropped. Each year's filed total is shared between its days in
  proportion to the drops. A drop in a week with a hurricane stays a loss: October 2016, and
  September and October of 2017 and 2018. The payment of December 2018 is its day's drop.

With these payments, the fund's return is within 0.5 points of the prospectus in 2016, 2017 and
2018. It is within 0.1 points a year over the five years to 2018, and since the start.

SCD (now LMP Capital and Income Fund) paid each month, and Yahoo has no payment for February 2005
or December 2006 (#5012). The annual reports give 1.20 dollars a share for the fiscal year to
October 2005, which is twelve payments of 0.10. They give 1.55 for the year to October 2007, and
the other eleven payments leave 0.25. The days are Alpha Vantage's. Its amount for 2005 is 0.20,
but it doubles every payment of that year. Yahoo divides each payment of the fund before June 2025
by 1.019 (:mod:`store.rights_values`), so the two amounts below are divided too.

The store's files keep the bars as Yahoo sent them. ``Store.records`` adds the payments.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "yahoo-finance"  # the dataset of every series below
# The dollars a share that each symbol paid, by the date of the bar whose price dropped.
PAYOUTS: Mapping[str, Mapping[str, float]] = {
    "SHRIX": {
        "2013-06-27": 0.0509,
        "2013-09-27": 0.0891,
        "2013-12-18": 0.3205,
        "2014-04-04": 0.0827,
        "2014-07-07": 0.093,
        "2014-10-06": 0.1137,
        "2014-11-12": 0.7283,
        "2015-04-06": 0.0607,
        "2015-10-05": 0.091,
        "2015-11-13": 0.4442,
        "2016-04-08": 0.1058,
        "2016-12-01": 0.569,
        "2017-03-24": 0.0724,
        "2017-06-23": 0.2586,
        "2017-12-07": 0.0289,
        "2018-03-23": 0.0386,
        "2018-06-22": 0.2025,
        "2018-12-07": 0.26,
    },
    "SCD": {
        "2005-02-11": 0.10 / 1.019,
        "2006-12-20": 0.25 / 1.019,
    },
}


def added(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a daily series, with the payments that Yahoo doesn't list.

    Args:
        source: The series.
        lines: Its lines, in the order the tick wrote them. A US bar's time is New York's
            midnight, on the same date in UTC.

    Returns:
        The lines in the same order. A line on a day of :data:`PAYOUTS` with no payment of its own
        is a copy with the payment. A series with no payment to add gives ``lines`` itself.
    """
    # The import is late, because actions.py imports the store, and the store imports this module.
    from open_familyoffice.data.markets.actions import DIVIDEND

    paid = PAYOUTS.get(source.symbol) if source.dataset == DATASET else None
    if paid is None:
        return lines
    return [
        {**line, "values": {**line["values"], DIVIDEND: paid[day]}}
        if (day := line["time"][:10]) in paid and not line["values"].get(DIVIDEND)
        else line
        for line in lines
    ]
