"""Find the graph's daily series whose price is stale (#4112).

A stale price takes in the stock market's move of one day over the next days. This script reads
each daily member in each of :data:`WINDOWS`. It regresses the member's change on SPY's change
of the same day, and on those of the :data:`DAYS` days before. A difference between the hours of two
closes delays a response by one day at most. So the rule reads the response **two** days late. A
member is stale when, in every window with enough dates:

- the response two days late has the sign of the same day's, with a t-statistic above
  :data:`CUT`;
- the member's changes have a positive autocorrelation from one day to the next, as a price that
  catches up slowly has.

It writes one line for each member, with statistics and never a value. Then it names each stale
member that :data:`open_familyoffice.research.stale_prices.STALE` lacks, and exits with 1 when
there is one. A member of the table that no longer passes is only named, because a new window
can hide a fault that the older data keep. Run it on a store with the graph's series::

    uv run python scripts/graph_stale_measure.py <store>
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
from labinacan.progress import Progress
from statsmodels.regression.linear_model import OLS

from open_familyoffice import units
from open_familyoffice.graph.graph import DAILY
from open_familyoffice.graph.graphs import changes, events, graph, grid
from open_familyoffice.graph.panel import Member
from open_familyoffice.research.stale_prices import STALE
from open_familyoffice.store.store import Store

MARKET = "yahoo-finance/SPY"  # the stock market, whose moves the stale prices take in late
# The windows' first and last years. SPY starts in 1993. The others are the windows that
# papers/graph-edges-draw refits, and the last one stays open.
WINDOWS = ((1993, 2012), (2013, 2019), (2020, 9999))
DAYS = 5  # the days before that the regression reads: one week
CUT = 2.0  # the t-statistic of a response two days late
LEAST = 500  # the fewest dates of a window, about two years
Changes = Sequence[float | None]


def response(own: Changes, market: Changes) -> dict[str, Any] | None:
    """How late a series answers the market in one window.

    Args:
        own: The series' daily changes.
        market: The market's, on the same dates.

    Returns:
        The dates used, the autocorrelation at one day, and the t-statistic of the response each
        number of days late. Each has the sign of the same day's response, so a number above 0 is
        a move that is still being taken in. None with fewer than :data:`LEAST` dates.
    """
    x, y = (np.array([np.nan if v is None else v for v in c]) for c in (market, own))
    n = len(y)
    rows = np.column_stack([y[DAYS:], y[DAYS - 1 : n - 1],
                            *(x[DAYS - k : n - k] for k in range(DAYS + 1))])  # fmt: skip
    rows = rows[~np.isnan(rows).any(axis=1)]
    if len(rows) < LEAST:
        return None
    # White's errors, because a day of large moves has large errors too.
    design = np.column_stack([np.ones(len(rows)), rows[:, 2:]])
    ts = OLS(rows[:, 0], design).fit(cov_type="HC0").tvalues[1:]
    late = np.sign(ts[0]) * ts[1:]
    memory = float(np.corrcoef(rows[:, 0], rows[:, 1])[0, 1])
    return {"n": len(rows), "autocorrelation": round(memory, 3),
            "t_late": [round(float(t), 2) for t in late]}  # fmt: skip


def is_stale(found: Sequence[dict[str, Any]]) -> bool:
    """Whether the rule holds in every window.

    Args:
        found: Each window's :func:`response`.

    Returns:
        True when it does, and False with no window.
    """
    return bool(found) and all(w["t_late"][1] > CUT and w["autocorrelation"] > 0 for w in found)


def measure(own: Changes, market: Changes, dates: Sequence[date]) -> dict[str, Any]:
    """One series' line: each window's response, and whether the price is stale.

    Args:
        own: The series' daily changes.
        market: The market's.
        dates: Their dates.

    Returns:
        The windows, by their first year, and "stale".
    """
    windows = {}
    for first, last in WINDOWS:
        at = [i for i, d in enumerate(dates) if first <= d.year <= last]
        got = response([own[i] for i in at], [market[i] for i in at]) if at else None
        if got is not None:
            windows[str(first)] = got
    return {"windows": windows, "stale": is_stale(list(windows.values()))}


def _read(job: tuple[Path, Member, datetime, list[date]]) -> list[float | None]:
    """One member's daily changes, in a worker process.

    Args:
        job: The store's folder, the member, the time of the reading and the dates.

    Returns:
        The changes.
    """
    folder, member, until, dates = job
    return changes(events(Store(folder), member, until), dates, member.transform)


def main(argv: Sequence[str] | None = None) -> int:
    """Print one line for each daily member, and name the differences from the table.

    Args:
        argv: The command line, or None for the process's own.

    Returns:
        1 when a stale member is not in the table, else 0.
    """
    parser = argparse.ArgumentParser(description="Find the graph's stale prices (#4112).")
    parser.add_argument("store", type=Path, help="a store with the graph's series")
    parser.add_argument("--until", type=datetime.fromisoformat, default=datetime.now(UTC),
                        help="the time of the reading, with its offset")  # fmt: skip
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args(argv)
    members = [m for m in graph(units.load()).members if m.frequency == DAILY]
    dates = grid(DAILY, date(WINDOWS[0][0], 1, 1), (args.until - timedelta(days=1)).date())
    moved, bar = {}, Progress("series read", len(members))  # (#1120)
    with ProcessPoolExecutor(args.jobs) as pool:
        jobs = [(args.store, m, args.until, dates) for m in members]
        for member, got in zip(members, pool.map(_read, jobs), strict=True):
            moved[member.key] = got
            bar.step()
    found = set()
    for key in sorted(set(moved) - {MARKET}):
        line = measure(moved[key], moved[MARKET], dates)
        print(json.dumps({"series": key, **line}))
        found |= {key} if line["stale"] else set()
    for key in sorted(found - STALE):
        print(f"add {key} to stale_prices.STALE: its price is stale", file=sys.stderr)
    for key in sorted(STALE - found):
        print(f"{key} is in stale_prices.STALE, and the rule no longer holds", file=sys.stderr)
    return 1 if found - STALE else 0


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    sys.exit(main())
