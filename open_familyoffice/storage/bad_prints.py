"""The bad-print rule: one close far from two neighbours that agree (#1698, #2414).

A data source can serve a close that never traded. One is Coinbase's ETH-USD hourly candle
at 2017-03-01 00:00 UTC. It closes at 50.18 between two closes of 15.86. The Coinbase
fetcher drops such a bar when it pulls (#1698). A store that an earlier pull filled still
holds it, and a pull never rewrites a bar that old. So the harness also skips each such bar
from the series that a run reads (#2414): its market and its strategy's feed. Then every
store gives the same run.

The rule reads the next bar, so it looks one bar ahead. A fetcher does the same when it
drops a bar. A live run sees a bad print for one bar at most, until the next bar arrives.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any, TypeVar

from open_familyoffice.evaluation import evaluation
from open_familyoffice.evaluation.evaluation import Check

SPIKE = 2.0  # A close over SPIKE times or under 1/SPIKE of both neighbours is bad.
AGREE = 1.1  # Maximum ratio of the larger neighbour close to the smaller.
WARNING = f"{evaluation.WARNING} (#2414)"
S = TypeVar("S")  # a series' key in a records mapping, such as ``units.Source``


def flagged(closes: Sequence[float]) -> list[int]:
    """The positions of the bad prints in a series of closes.

    A close is a bad print when its neighbours' closes agree within :data:`AGREE`, and the
    close passes :data:`SPIKE`. That means more than :data:`SPIKE` times both neighbours, or
    under ``1 / SPIKE`` of both. A real move that big seldom goes back in the next period.
    The first and the last close have one neighbour only, so the rule never flags them. The
    rule reads the original neighbours, so it flags neither of two bad prints in a row.

    Args:
        closes: The closes, all positive, oldest first.

    Returns:
        The positions of the bad prints, in order.
    """
    found = []
    for i in range(1, len(closes) - 1):
        low, high = sorted((closes[i - 1], closes[i + 1]))
        if high <= low * AGREE and not low / SPIKE <= closes[i] <= high * SPIKE:
            found.append(i)
    return found


def without(lines: Sequence[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[datetime]]:
    """A series' stored lines without its bad prints.

    The rule reads each time's newest line with a positive close. Every line of a time that
    it flags is dropped, so no read of the series sees the bad print.

    Args:
        lines: A series' lines, in the order written (``Store.records``).

    Returns:
        The lines that are kept, in their order, and the times of the bad prints, in order.
    """
    newest: dict[str, float] = {}
    for line in lines:
        close = (line.get("values") or {}).get("Close")
        if isinstance(close, int | float) and close > 0:
            newest[line["time"]] = close
        else:
            newest.pop(line["time"], None)
    stamps = sorted(newest, key=datetime.fromisoformat)
    bad = {stamps[i] for i in flagged([newest[t] for t in stamps])}
    kept = [line for line in lines if line["time"] not in bad]
    return kept, sorted(map(datetime.fromisoformat, bad))


def cleaned(records: Mapping[S, Sequence[dict[str, Any]]], prices: Mapping[str, S]
            ) -> tuple[dict[S, Sequence[dict[str, Any]]], dict[str, list[datetime]]]:  # fmt: skip
    """The records with the bad prints dropped from each ticker's price series.

    The harness reads these records for its market and for the strategy's feed. So a store
    that still holds a bad print gives the same run as a clean store (#2414).

    Args:
        records: Each series' stored lines.
        prices: Each ticker's price series, a key of ``records``.

    Returns:
        The records, with each price series cleaned, and each ticker's dropped bar times.
        A ticker with no bad print isn't in the second mapping.
    """
    out = dict(records)
    dropped: dict[str, list[datetime]] = {}
    for ticker, source in prices.items():
        kept, times = without(records[source])
        if times:
            out[source], dropped[ticker] = kept, times
    return out, dropped


def checks(dropped: Mapping[str, Sequence[datetime]]) -> tuple[Check, ...]:
    """A warning for each bad print that the harness skipped, which doesn't change the verdict.

    Args:
        dropped: Each ticker's skipped bar times.

    Returns:
        One failed check for each skipped bar, or none when no bar was skipped.
    """
    return tuple(
        Check(
            "bad print",
            False,
            f"{WARNING}: {ticker} bar {t.isoformat()} skipped as a bad "
            f"print, over {SPIKE:g}x or under 1/{SPIKE:g} of both neighbours",
        )  # fmt: skip
        for ticker, times in sorted(dropped.items())
        for t in times
    )
