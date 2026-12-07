"""The matched null for the Congress purchases test (#1764, #1807).

The test's null (``congress_buys.null``) draws each purchase's stand-in from every ticker
priced on its entry day. This one draws it from the purchase's own cell on that day. A cell
holds the tickers in the same size, book-to-market and momentum quintiles. The sorts run in
sequence, as Daniel, Grinblatt, Titman and Wermers (1997) do, and as Belmont et al. (2022)
use. Stand-ins can be drawn with equal chance or in proportion to market value (#1807). It was
added after the test's results were known, so it is a robustness check, not one of the
pre-registered trials.
"""

from __future__ import annotations

import bisect
import math
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence

import congress_buys as cb
import numpy as np

SORTS = 5  # the groups of each of the three sequential sorts: quintiles, so 125 cells a day
MOMENTUM = (252, 21)  # momentum's window: from 252 to 21 trading days before entry (12-1 months)
Vintage = tuple[str, str, float]  # (the day it became public, the period end, the value)


def traded(closes: dict[str, float], splits: dict[str, float]) -> dict[str, float]:
    """Each day's close on that day's own share basis, the price that traded.

    Yahoo divides every close by each split up to its pull. So a close is multiplied back by
    each split that went ex after its day.

    Args:
        closes: Closes by day, all on one share basis: the basis after the last split.
        splits: Each split's ratio by its ex-date, such as 4.0 for a 4-for-1 split.

    Returns:
        The closes by day, each times the splits after it.
    """
    out, factor = {}, 1.0
    for day in sorted(closes, reverse=True):
        out[day] = closes[day] * factor
        factor *= splits.get(day, 1.0)
    return out


def steps(vintages: Iterable[Vintage]) -> list[tuple[str, float]]:
    """The value known on each day: of the values public by then, the latest period's.

    A restatement of the latest period replaces it. A late value for an earlier period
    doesn't.

    Args:
        vintages: Each value with the day it became public and its period's end.

    Returns:
        (day, value) from each day the known value changes, oldest first.
    """
    out: list[tuple[str, float]] = []
    period = ""
    for public, end, value in sorted(vintages):
        if end >= period:
            period = end
            if out and out[-1][0] == public:
                out[-1] = (public, value)
            else:
                out.append((public, value))
    return out


def fill(days: Sequence[str], changes: Sequence[tuple[str, float]]) -> np.ndarray:
    """A step function on ``days``: on each day, the last change on or before it.

    Args:
        days: The calendar, ascending.
        changes: (day, value), ascending (:func:`steps`).

    Returns:
        One value per day, NaN before the first change.
    """
    values = np.array([np.nan] + [v for _, v in changes])
    return values[[bisect.bisect_right(changes, (d, math.inf)) for d in days]]


def momentum(prices: np.ndarray, start: int, window: tuple[int, int] = MOMENTUM) -> np.ndarray:
    """Every ticker's return over ``window``, counted back from the day ``start``.

    Args:
        prices: Adjusted closes, days by tickers.
        start: The entry day's index.
        window: The first and last day back.

    Returns:
        One return per ticker, NaN where a close is missing or the window starts before day 0.
    """
    first, last = window
    if start < first:
        return np.full(prices.shape[1], np.nan)
    return prices[start - last] / prices[start - first] - 1


def groups(x: np.ndarray, n: int = SORTS) -> np.ndarray:
    """Each value's group of ``n`` equal-sized groups by rank, from 0 (smallest).

    Args:
        x: The values, with no NaN.
        n: The groups.

    Returns:
        One group per value. Ties go by their order in ``x``.
    """
    rank = np.argsort(np.argsort(x, kind="stable"), kind="stable")
    return rank * n // len(x)


def cells(size: np.ndarray, value: np.ndarray, past: np.ndarray, n: int = SORTS) -> np.ndarray:
    """Each ticker's cell in three sorts: size, then book-to-market, then momentum.

    Each sort runs within the groups of the sorts before it (Daniel, Grinblatt, Titman &
    Wermers, 1997). Sorting in sequence keeps every cell near the same size, so none is empty.

    Args:
        size: Each ticker's market value.
        value: Its book-to-market.
        past: Its momentum.
        n: The groups of each sort.

    Returns:
        One cell per ticker, from 0 to n**3 - 1, or -1 where any of the three is NaN.
    """
    out = np.full(len(size), -1)
    ok = np.flatnonzero(np.isfinite(size) & np.isfinite(value) & np.isfinite(past))
    if not len(ok):
        return out
    out[ok] = groups(size[ok], n) * n * n
    for key, scale in ((value, n), (past, 1)):
        for c in np.unique(out[ok]):
            members = ok[out[ok] == c]
            out[members] += groups(key[members], n) * scale
    return out


def matched(returns: cb.Returns, kept: Sequence[cb.Event], cell: Callable[[int], np.ndarray],
            rng: np.random.Generator, draws: int = cb.DRAWS,
            weights: Callable[[int], np.ndarray] | None = None) -> np.ndarray:  # fmt: skip
    """As ``congress_buys.null``, but drawn from the event's own cell on its entry day.

    When ``weights`` is given, each cell ticker is drawn in proportion to its weight (#1807).
    Otherwise every ticker in the cell has the same chance.

    Args:
        returns: The returns at the trial's hold.
        kept: The events with a return whose ticker has a cell on its entry day
            (:func:`matchable`).
        cell: Each ticker's cell on a day's index (:func:`cells`).
        rng: The generator, seeded with :data:`congress_buys.SEED`.
        draws: How many draws.
        weights: Optional per-ticker positive weights on a day's index.

    Returns:
        The drawn returns, draws by events, in the order of ``kept``.

    Raises:
        ValueError: A cell ticker has a missing or non-positive weight.
    """
    out = np.empty((draws, len(kept)))
    by_cell: dict[tuple[int, int], list[int]] = defaultdict(list)
    for i, e in enumerate(kept):
        start = returns.p.entry(e.filed)
        by_cell[start, int(cell(start)[returns.column[e.ticker]])].append(i)
    for (start, c), index in sorted(by_cell.items()):
        row = returns.row(start)
        mask = np.isfinite(row) & (cell(start) == c)
        pool = row[mask]
        if weights is None:
            out[:, index] = pool[rng.integers(0, len(pool), (draws, len(index)))]
        else:
            w = np.asarray(weights(start)[mask], dtype=float)
            if not np.all(np.isfinite(w)) or np.any(w <= 0):
                raise ValueError(f"cell {c} on day {start} has non-positive or missing weight")
            out[:, index] = rng.choice(pool, size=(draws, len(index)), p=w / w.sum())
    return out


def matchable(returns: cb.Returns, chosen: Sequence[cb.Event],
              cell: Callable[[int], np.ndarray]) -> list[cb.Event]:  # fmt: skip
    """The events that have a return and whose ticker has a cell on the entry day.

    Args:
        returns: The returns at the trial's hold.
        chosen: The events.
        cell: Each ticker's cell on a day's index (:func:`cells`).

    Returns:
        Those events, in order.
    """
    kept, _ = returns.of(chosen)
    return [e for e in kept if cell(returns.p.entry(e.filed))[returns.column[e.ticker]] >= 0]
