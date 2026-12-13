"""Platinum's 2008 hole, and harness runs with the hole bridged (#2909).

Yahoo's ``PL=F`` has no bars from 2008-07-29 to 2008-09-29, whereas ``GC=F`` has a bar on each
trading day between them. So the rule ``platinum-cheap-against-gold`` chose its September
2008 position from August's gold against July's platinum. :func:`bridged` fills the hole with
a geometric path from the last close before it to the first close after it, on gold's days.
:func:`harness_runs` runs the harness, unchanged, on the stored lines and on the bridged
copy. ``scripts/platinum_gold_study.py`` reads the runs. The bridge is a scenario, not
data: platinum's real path through the hole is not in the store.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from datetime import date, datetime
from pathlib import Path
from typing import Any

UNIT = "platinum-cheap-against-gold"
PLATINUM, GOLD = "PL=F", "GC=F"  # the store's symbols of the held and the read future
HOLE = (date(2008, 7, 29), date(2008, 9, 29))  # platinum's last bar before the hole, and its first after
PRICES = ("Open", "High", "Low", "Close", "Adj Close")  # the fields that a bridged bar sets
STALE = 5  # a decision is stale when platinum's newest bar is this many days older than gold's
VENUE, REGIME = "ibkr-us-stocks", "uk"  # backtest.py's defaults, as the record ran


def day_of(line: dict[str, Any]) -> date:
    """A stored line's day.

    Args:
        line: The line, with its ``time`` as an ISO string.
    """
    return date.fromisoformat(line["time"][:10])


def bridged(platinum: Sequence[dict[str, Any]], gold: Sequence[dict[str, Any]],
            hole: tuple[date, date] = HOLE, front: bool = False) -> list[dict[str, Any]]:  # fmt: skip
    """Platinum's lines, with the hole filled on gold's days.

    On the geometric path, each new bar takes the close ``a * (b / a) ** (k / n)``, where
    ``a`` and ``b`` are the closes on the hole's two ends, ``k`` is the new bar's place
    among gold's days in the hole, and ``n`` is one more than the count of those days. On
    the front path, each new bar takes the close ``b``: the whole fall comes on the hole's
    first day. Of the paths that stay between the two closes, the front path keeps the
    gold-to-platinum ratio highest, so it is the most likely to open the rule's gate. The
    bar's open, high and low
    take the same price. It has no volume, and it takes the ``seen_at`` of the bar before
    the hole, so the harness knows it when it knows that bar.

    Args:
        platinum: Platinum's stored lines, in time order.
        gold: Gold's stored lines, in time order.
        hole: The days of platinum's bars on the hole's two ends.
        front: Take the front path, not the geometric path.

    Returns:
        New lines, in time order.

    Raises:
        ValueError: Platinum has a bar inside the hole, or none on one of its ends.
    """
    first, last = hole
    by_day = {day_of(x): x for x in platinum}
    inside = [d for d in by_day if first < d < last]
    if inside or first not in by_day or last not in by_day:
        raise ValueError(f"platinum's lines do not have the hole {first} to {last}")
    start, end = by_day[first], by_day[last]
    a, b = start["values"]["Close"], end["values"]["Close"]
    days = [day_of(x) for x in gold if first < day_of(x) < last]
    n = len(days) + 1
    new = []
    for k, day in enumerate(days, start=1):
        price = b if front else a * (b / a) ** (k / n)
        values = dict.fromkeys(PRICES, price) | {"Volume": 0.0}
        stamp = start["time"][10:]  # the bar's hour and zone, as the stored bars give them
        new.append({"seen_at": start["seen_at"], "time": day.isoformat() + stamp,
                    "values": values})  # fmt: skip
    return sorted([*platinum, *new], key=lambda x: x["time"])


def stale_months(platinum: Sequence[date], gold: Sequence[date],
                 decisions: Sequence[date]) -> list[dict[str, Any]]:  # fmt: skip
    """The decisions at which platinum's newest bar is ``STALE`` or more days older than gold's.

    The rule decides on the first bar of each month, from the bars before it.

    Args:
        platinum: Platinum's days, in order.
        gold: Gold's days, in order.
        decisions: The first day of each month in the record.

    Returns:
        One dict a stale decision: its day, and the newest bar of each future before it.
    """
    out = []
    for day in decisions:
        p = max((d for d in platinum if d < day), default=None)
        g = max((d for d in gold if d < day), default=None)
        if p is not None and g is not None and (g - p).days >= STALE:
            out.append({"decision": day.isoformat(), "platinum": p.isoformat(),
                        "gold": g.isoformat()})  # fmt: skip
    return out


def harness_runs(record: dict) -> tuple[dict[str, dict], dict[str, list[dict]]]:  # pragma: no cover
    """Run the harness on the store's lines, as stored and with platinum's hole bridged both ways.

    Args:
        record: The rule's recorded backtest.

    Returns:
        Each run's record, by name, and each future's stored lines, by symbol.

    Raises:
        SystemExit: The run on the stored lines differs from the record, so the store has
            changed.
    """
    from backtest import record as as_record

    from open_familyoffice import units
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings, evaluate
    from open_familyoffice.pullcache import CACHE
    from open_familyoffice.store import Store
    from open_familyoffice.strategies import records, targets_for

    registry = units.load()
    unit = registry.strategies[UNIT]
    data = records(registry, Store(Path(CACHE) / UNIT), [unit])
    by_symbol = {source.symbol: source for source in data}
    platinum, gold = by_symbol[PLATINUM], by_symbol[GOLD]
    copies = {"stored": data,
              "bridged": data | {platinum: bridged(data[platinum], data[gold])},
              "front": data | {platinum: bridged(data[platinum], data[gold], front=True)}}  # fmt: skip
    at = datetime.fromisoformat(record["run"])
    settings = Settings(VENUES[VENUE], REGIME)
    out = {}
    for name, lines in copies.items():
        print(f"running the harness on {UNIT}, {name}", file=sys.stderr, flush=True)
        result = evaluate(registry, lines, unit, targets_for(unit), at, settings)
        out[name] = as_record(unit, result.to_dict(), at, registry)
    if out["stored"]["series"] != record["series"]:
        raise SystemExit("the run on the stored lines differs from the record: rerun backtest.py")
    return out, {PLATINUM: data[platinum], GOLD: data[gold]}
