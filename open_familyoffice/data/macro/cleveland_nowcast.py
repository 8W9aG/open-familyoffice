"""The Cleveland Fed's daily inflation nowcasts, as published each business day.

The Cleveland Fed forecasts each month's change of the CPI and the PCE price index, and of
their core indexes. It does so until each number comes out. One file (:data:`URL`) has every
daily nowcast of each month since July 2013. Knotek and Zaman (2023, footnote 3) say that these
were published in real time. So they were not computed again later.

The file is a list of charts, one for each month that is forecast. A chart has the days on its
axis, as ``MM/DD`` with no year, and one list of values for each measure. A day's values are
out at about 10:00 New York time.

A series is one measure (:data:`MEASURES`). It has one bar for each day. On a day early in a
month, two months are forecast at once, so a bar has two fields. ``value`` is the nowcast of the
day's own calendar month. ``prior`` is the nowcast of the month before, and a bar has it only
until that month's number is out. Both are month-on-month changes, in percent.
"""

from __future__ import annotations

import json
import math
import urllib.request
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime, timedelta
from typing import Any

from open_familyoffice.data.markets import web
from open_familyoffice.store import Bar

DATASET = "cleveland-fed-nowcast"
URL = "https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_month.json"
AGENT = "open-familyoffice"  # a generic client name, with no personal details
DELAY = timedelta(days=1)  # from a bar's time, 00:00 UTC, to when it counts as known
VALUE, PRIOR = "value", "prior"  # the nowcasts of the day's own month and of the month before
FIELDS = (VALUE, PRIOR)  # a bar's fields, by how many months the forecast month is behind
# Each series' symbol, and its name in the file.
MEASURES = {"CPI": "CPI Inflation", "CORE-CPI": "Core CPI Inflation",
            "PCE": "PCE Inflation", "CORE-PCE": "Core PCE Inflation"}  # fmt: skip


def bars(charts: Iterable[Mapping[str, Any]], measure: str) -> list[Bar]:
    """One measure's nowcasts, as daily bars.

    Args:
        charts: The file's charts, one for each month that is forecast.
        measure: The measure's name in the file, such as "CPI Inflation".

    Returns:
        The bars in time order, each at 00:00 UTC of its day. A day with no nowcast of its own
        month has no bar.

    Raises:
        ValueError: A chart's days and values differ in number, or a value is not finite.
    """
    days: dict[datetime, dict[str, float]] = {}
    for chart in charts:
        year, month = map(int, chart["chart"]["subcaption"].split("-"))
        # An entry with "vline" marks a release. It is not a day, and it has no value.
        axis = [c["label"] for c in chart["categories"][0]["category"] if "vline" not in c]
        data = next(s["data"] for s in chart["dataset"] if s["seriesname"] == measure)
        for label, point in zip(axis, data, strict=True):
            if not point["value"]:
                continue
            value = float(point["value"])
            if not math.isfinite(value):
                raise ValueError(f"{measure}: {value} on {label} for {year}-{month}")
            m, d = map(int, label.split("/"))
            # The axis starts in the forecast month or later, so an earlier month is next year's.
            day = datetime(year + (m < month), m, d, tzinfo=UTC)
            behind = (m - month) % 12
            if behind < len(FIELDS):
                days.setdefault(day, {})[FIELDS[behind]] = value
    return [Bar(day.isoformat(), v) for day, v in sorted(days.items()) if VALUE in v]


def fetch(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull one measure's nowcasts.

    Args:
        symbol: The measure, one of :data:`MEASURES`.
        horizon: Unused: the nowcasts are daily.
        last: Unused: every pull reads the whole file, and the store keeps only what is new.

    Returns:
        The bars, one for each day (:func:`bars`).

    Raises:
        ValueError: The symbol is not one of :data:`MEASURES`, or the file is not as expected.
    """
    del horizon, last  # the nowcasts are daily, and every pull reads the whole file
    if symbol not in MEASURES:
        raise ValueError(f"{symbol}: the measure must be one of {', '.join(MEASURES)}")
    headers = {"User-Agent": AGENT}  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(URL, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310 (as above)
        charts = json.loads(web.read(response, DATASET))
    return bars(charts, MEASURES[symbol])
