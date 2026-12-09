"""The bad-print rule: one close far from two neighbours that agree (#1698, #2414).

A data source can serve a close that never traded. One is Coinbase's ETH-USD hourly candle
at 2017-03-01 00:00 UTC, which closes at 50.18 between two closes of 15.86. The Coinbase
fetcher drops such a bar when it pulls (#1698). A store that an earlier pull filled still
holds it, and a pull never rewrites a bar that old. So the harness also skips each such bar
when it reads a series (#2414). Then every store gives the same run.

The rule reads the next bar, so it looks one bar ahead. A fetcher does the same when it
drops a bar. A live run sees a bad print for one bar at most, until the next bar arrives.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime

from open_familyoffice import evaluation
from open_familyoffice.evaluation import Check

SPIKE = 2.0  # A close over SPIKE times or under 1/SPIKE of both neighbours is bad.
AGREE = 1.1  # Maximum ratio of the larger neighbour close to the smaller.
WARNING = f"{evaluation.WARNING} (#2414)"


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


def skipped(closes: Mapping[datetime, float]) -> list[datetime]:
    """The times of the bad prints in one ticker's closes.

    Args:
        closes: The ticker's positive closes, by time.

    Returns:
        The times of the bad prints, in order.
    """
    times = sorted(closes)
    return [times[i] for i in flagged([closes[t] for t in times])]


def checks(dropped: Mapping[str, Sequence[datetime]]) -> tuple[Check, ...]:
    """A warning for each bad print that the harness skipped, which doesn't change the verdict.

    Args:
        dropped: Each ticker's skipped bar times.

    Returns:
        One failed check for each skipped bar, or none when no bar was skipped.
    """
    return tuple(
        Check("bad print", False, f"{WARNING}: {ticker} bar {t.isoformat()} skipped as a bad "
              f"print, over {SPIKE:g}x or under 1/{SPIKE:g} of both neighbours")  # fmt: skip
        for ticker, times in sorted(dropped.items())
        for t in times
    )
