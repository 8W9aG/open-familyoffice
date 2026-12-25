"""Yahoo's roll days of hog and corn futures, and harness runs on adjusted prices (#2820).

Yahoo's continuous futures put one contract after another with no adjustment. So the first
bar after each contract's last trading day carries the gap between two contract months.
:func:`adjusted` takes those gaps out of the stored lines, and :func:`harness_runs` runs the
harness, unchanged, on the raw and the adjusted lines. ``scripts/hog_corn_study.py`` reads
the runs.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from datetime import date, datetime
from pathlib import Path
from typing import Any

import numpy as np

UNIT = "hog-corn-ratio-low"
HOGS, CORN = "HE=F", "ZC=F"  # the store's symbols of the held and the read future
# The contract months of CME lean hogs (G J K M N Q V Z). The last trading day is the tenth
# business day of the contract month, so Yahoo's series rolls on the next trading day.
HOG_MONTHS = (2, 4, 5, 6, 7, 8, 10, 12)
HOG_LAST_DAY = 10  # the business day of the contract month on which a hog contract ends
# The contract months of CBOT corn (H K N U Z). The last trading day is the business day
# before the 15th of the contract month, so Yahoo's series rolls on the next trading day.
CORN_MONTHS = (3, 5, 7, 9, 12)
CORN_DAY = 15  # the day of the month before which a corn contract ends
PRICES = ("Open", "High", "Low", "Close", "Adj Close")  # the fields that a roll scales
VENUE, REGIME = "ibkr-us-stocks", "uk"  # backtest.py's defaults, as the record ran


def business_days(days: Sequence[date], year: int, month: int) -> list[date]:
    """The days of one month on which the series has a bar.

    A bar is missing on a holiday of the exchange, so the bars count its business days.

    Args:
        days: The series' days, in order.
        year: The year.
        month: The month.

    Returns:
        The month's days with a bar, in order.
    """
    return [d for d in days if d.year == year and d.month == month]


def hog_rolls(days: Sequence[date]) -> list[date]:
    """The days on which Yahoo's lean hog series moves to the next contract.

    Args:
        days: The series' days, in order.

    Returns:
        The first trading day after each contract's last trading day, in order.
    """
    out = []
    for year in sorted({d.year for d in days}):
        for month in HOG_MONTHS:
            bars = business_days(days, year, month)
            if len(bars) > HOG_LAST_DAY:
                out.append(bars[HOG_LAST_DAY])  # the bar after the tenth one
    return out


def corn_rolls(days: Sequence[date]) -> list[date]:
    """The days on which Yahoo's corn series moves to the next contract.

    Args:
        days: The series' days, in order.

    Returns:
        The first trading day on or after the 15th of each contract month, in order.
    """
    out = []
    for year in sorted({d.year for d in days}):
        for month in CORN_MONTHS:
            late = [d for d in business_days(days, year, month) if d.day >= CORN_DAY]
            if late:
                out.append(late[0])
    return out


def adjusted(lines: Sequence[dict[str, Any]], rolls: Sequence[date]) -> list[dict[str, Any]]:
    """A series' stored lines, back-adjusted at each roll.

    On a roll day, the open is the new contract's first price. So the gap from the last
    close to that open holds the difference between the two contracts. Each bar before the
    roll is scaled by the ratio of the open to the last close, so that the gap goes away.
    The roll day's move from its open to its close stays. The adjustment also drops the
    old contract's move from its last close to the new open. A trader could have earned
    that move, but it is small next to the gap.

    Args:
        lines: The stored lines, in time order, each with a ``time`` and ``values``.
        rolls: The roll days.

    Returns:
        New lines, with each price field scaled.
    """
    days = [date.fromisoformat(line["time"][:10]) for line in lines]
    factor = np.ones(len(lines))
    for i in [k for k, d in enumerate(days) if d in set(rolls) and k > 0]:
        gap = lines[i]["values"]["Open"] / lines[i - 1]["values"]["Close"]
        factor[:i] *= gap  # a later roll scales every bar before it too
    out = []
    for line, f in zip(lines, factor, strict=True):
        values = dict(line["values"])
        for key in PRICES:
            if values.get(key) is not None:
                values[key] = values[key] * f
        out.append(dict(line) | {"values": values})
    return out


def harness_runs(record: dict) -> tuple[dict[str, dict], dict[str, list[date]]]:  # pragma: no cover
    """Run the harness on the store's lines, raw and adjusted, at the record's time.

    Args:
        record: The rule's recorded backtest.

    Returns:
        Each run's record, by name, and each future's roll days.

    Raises:
        SystemExit: The raw run differs from the record, so the store has changed.
    """
    from backtest import record as as_record

    from open_familyoffice import units
    from open_familyoffice.costs.costs import VENUES
    from open_familyoffice.evaluation.harness import Settings, evaluate
    from open_familyoffice.store.pullcache import CACHE
    from open_familyoffice.store.store import Store
    from open_familyoffice.strategies import records, targets_for

    registry = units.load()
    unit = registry.strategies[UNIT]
    data = records(registry, Store(Path(CACHE) / UNIT), [unit])
    by_symbol = {source.symbol: source for source in data}
    hogs, corn = by_symbol[HOGS], by_symbol[CORN]
    days = {s: [date.fromisoformat(x["time"][:10]) for x in data[by_symbol[s]]]
            for s in (HOGS, CORN)}  # fmt: skip
    rolls = {HOGS: hog_rolls(days[HOGS]), CORN: corn_rolls(days[CORN])}
    copies = {
        "raw": data,
        "hogs adjusted": data | {hogs: adjusted(data[hogs], rolls[HOGS])},
        "both adjusted": data | {hogs: adjusted(data[hogs], rolls[HOGS]),
                                 corn: adjusted(data[corn], rolls[CORN])},
    }  # fmt: skip
    at = datetime.fromisoformat(record["run"])
    settings = Settings(VENUES[VENUE], REGIME)
    out = {}
    for name, lines in copies.items():
        print(f"running the harness on {UNIT}, {name}", file=sys.stderr, flush=True)
        result = evaluate(registry, lines, unit, targets_for(unit), at, settings)
        out[name] = as_record(unit, result.to_dict(), at, registry)
    if out["raw"]["series"] != record["series"]:
        raise SystemExit("the raw run differs from the record: rerun backtest.py first")
    return out, rolls
