"""Measure the New York hour at which each Yahoo series' daily close is taken (#3882).

A series' daily bar says nothing about the hour of its close. Its hourly bars do. For each hour
of the day, this script takes the hourly closes at that hour, one a day. It takes their returns
from one day to the next. The hour whose returns agree best with the daily returns is the hour of
the daily close. Agreement is the rank correlation, so a contract roll that the two series take
on different days doesn't decide it. The median gap between the two closes is a second reading.

It writes one line for each series: hours, correlations and gaps, never a price. Run it as
``papers/graph-edges-clock/README.md`` (Appendix A) says.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping, Sequence
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import unquote
from zoneinfo import ZoneInfo

import numpy as np
from scipy.stats import spearmanr

NEW_YORK = ZoneInfo("America/New_York")
HOURLY = "@hourly.jsonl"  # the end of an hourly file's name in a store
MIN_DAYS = 250  # the fewest shared days on which an hour is read


def closes(path: Path) -> dict[datetime, float]:
    """Each bar's close, by the bar's start. A later line of a time replaces an earlier one.

    Args:
        path: A series' file in a store's folder.

    Returns:
        The closes above 0.
    """
    out = {}
    for text in path.read_text(encoding="utf-8").splitlines():
        line = json.loads(text)
        close = line["values"].get("Close")
        if close is not None and close > 0:
            out[datetime.fromisoformat(line["time"])] = float(close)
    return out


def by_hour(hourly: Mapping[datetime, float]) -> dict[int, dict[date, float]]:
    """The hourly closes by the New York hour at which each bar ends, then by New York date.

    Args:
        hourly: Each hourly bar's close, by its start.

    Returns:
        The closes, for the hours 1 to 24. Hour 24 is midnight at the end of the date.
    """
    out: dict[int, dict[date, float]] = {}
    for start, close in hourly.items():
        local = start.astimezone(NEW_YORK)
        out.setdefault(local.hour + 1, {})[local.date()] = close
    return out


def match(daily: Mapping[date, float], hourly: Mapping[date, float]) -> dict[str, float] | None:
    """How well one hour's closes agree with the daily closes.

    Args:
        daily: The daily closes.
        hourly: One hour's closes.

    Returns:
        The days both have, the rank correlation of their returns between those days, and the
        median gap of their levels in basis points. None below :data:`MIN_DAYS` days.
    """
    days = sorted(daily.keys() & hourly.keys())
    if len(days) < MIN_DAYS:
        return None
    a, b = (np.log([side[d] for d in days]) for side in (daily, hourly))
    rank = float(spearmanr(np.diff(a), np.diff(b)).statistic)
    return {"days": len(days), "rank": round(rank, 4),
            "gap_bp": round(float(np.median(np.abs(a - b))) * 1e4, 1)}  # fmt: skip


def measure(folder: Path, name: str) -> dict[str, Any]:
    """The hours of a series, best first.

    Args:
        folder: A folder with the series' daily and hourly files.
        name: The series' quoted name, such as "HG%3DF".

    Returns:
        The line to record: the symbol and its three best hours by rank correlation.
    """
    # The store dates each daily bar with the UTC date of its stamp, as the graph reads it.
    daily = {t.date(): c for t, c in closes(folder / f"{name}.jsonl").items()}
    hours = by_hour(closes(folder / f"{name}{HOURLY}"))
    found = [{"hour": h, **m} for h, s in hours.items() if (m := match(daily, s)) is not None]
    found.sort(key=lambda m: -m["rank"])
    return {"experiment": "close", "symbol": unquote(name), "hours": found[:3]}


def main(argv: Sequence[str] | None = None) -> None:
    """Measure each series with hourly bars in the folders, and write a line for each.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folders", nargs="+", type=Path, help="folders of yahoo-finance files")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    lines = {}
    for folder in args.folders:
        for path in sorted(folder.glob(f"*{HOURLY}")):
            name = path.name.removesuffix(HOURLY)
            if (folder / f"{name}.jsonl").exists():
                line = measure(folder, name)
                lines[line["symbol"]] = line
                print(line["symbol"], *(f"{m['hour']}h {m['rank']:.3f} {m['gap_bp']}bp;"
                                        for m in line["hours"]))  # fmt: skip
    args.out.write_text("".join(json.dumps(lines[s]) + "\n" for s in sorted(lines)))


if __name__ == "__main__":
    main()
