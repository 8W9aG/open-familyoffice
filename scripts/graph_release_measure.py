"""Measure how long after the graph reads it each slower FRED value is released (#4111).

The graph reads a weekly, monthly or quarterly FRED value on the last date of its period
(``graphs._end``), not at its release. For each such series, this script takes the value that the
graph reads on each of those dates. It counts the days from the end of the date to the value's
first release. A number above 0 means that the target's next period has started before the release.

ALFRED, FRED's archive, starts to follow a series some time after the series itself starts. Its
first copy then holds many old values, and their real releases are not known. So the script
leaves out each value of a series' first copy.

It writes one line for each series, with days and counts and never a value. The table
:data:`open_familyoffice.research.releases.DELAYS` holds the medians. Run it on a store with the
FRED series::

    uv run python scripts/graph_release_measure.py <store>
"""

from __future__ import annotations

import argparse
import json
import statistics
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import Any

from open_familyoffice.graph.graphs import _end, _moment, grid
from open_familyoffice.graph.panel import FRED
from open_familyoffice.store.store import KNOWN, Store, known_times
from open_familyoffice.units import Source

FIRST = date(2015, 1, 1)  # the first date read, as in papers/graph-edges-draw
DAY = 86400  # the seconds of a day


def releases(records: list[dict[str, Any]]) -> dict[str, float]:
    """When each observation of a FRED series was first released.

    Args:
        records: The series' stored lines, one for each vintage of a value.

    Returns:
        The POSIX time of the first release, by the observation's own time. The observations of
        ALFRED's first copy are left out.
    """
    first: dict[str, float] = {}
    for at, line in known_times(records):
        if KNOWN in line["values"] and line["values"].get("value") is not None:
            first[line["time"]] = min(at, first.get(line["time"], at))
    start = min(first.values(), default=0.0)
    return {time: at for time, at in first.items() if at > start}


def delays(first: dict[str, float], frequency: str, until: date) -> list[float]:
    """The days from each date of the graph's grid to the release of the value read there.

    Args:
        first: Each observation's first release (:func:`releases`).
        frequency: The series' frequency, which is also the grid's.
        until: The last date to read.

    Returns:
        One number for each date with a new value. It is below 0 for a release before the date.
    """
    found = sorted((_end(time, frequency), at) for time, at in first.items())
    out, seen = [], 0
    for day in grid(frequency, FIRST, until):
        moment, top = _moment(day), seen
        while top < len(found) and found[top][0] <= moment:
            top += 1
        if top > seen:
            out.append((found[top - 1][1] - moment) / DAY)
        seen = top
    return out


def main(argv: Sequence[str] | None = None) -> None:
    """Print one line for each slower FRED member of the graph.

    Args:
        argv: The command line, or None for the process's own.
    """
    parser = argparse.ArgumentParser(description="Measure FRED's release delays (#4111).")
    parser.add_argument("store", type=Path, help="a store with observations/fred")
    parser.add_argument("--until", type=date.fromisoformat, default=date(2026, 12, 10))
    args = parser.parse_args(argv)
    for symbol, (frequency, _) in FRED.items():
        if frequency == "daily":
            continue
        records = Store(args.store).records(Source("fred", symbol))
        days = delays(releases(records), frequency, args.until)
        line: dict[str, Any] = {"series": symbol, "frequency": frequency, "n": len(days)}
        if days:
            line |= {"median_days": round(statistics.median(days), 1),
                     "late": round(sum(d > 0 for d in days) / len(days), 3)}  # fmt: skip
        print(json.dumps(line))


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
