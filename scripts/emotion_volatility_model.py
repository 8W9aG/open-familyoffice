"""Does the emotion in a company's news predict its next-day volatility? (#2266).

#2076 found that the overnight GDELT news count improves a HAR forecast of a stock's next-day
range variance. #2266 asks whether the emotions of that news
(``open_familyoffice.data.macro.emotions``) improve it further. This module holds the pure steps,
fixed on #2266's plan before any emotion was read against a price.
``scripts/emotion_volatility_study.py`` reads the data and runs them.

- :func:`read_batches`: a ticker's 15-minute GDELT batches, with the fields that the emotions read.
- :func:`window_sums`: each field's sum over the batches in each news window.
- :func:`window_scores`: one emotion's words per 1,000 words in each window.
- :func:`emotion_jumps`: how far each window's score sits above the ticker's 60 scored windows
  before it, in standard deviations. A window with no score has a jump of 0.
- :func:`combine`: the sums of many tickers, added window by window, for the market's series.
- :func:`count_in_base`: move the abnormal count from a panel's added features to its baseline.
"""

from __future__ import annotations

import bisect
import json
from collections.abc import Sequence
from datetime import datetime
from itertools import accumulate
from pathlib import Path

import numpy as np

from open_familyoffice.data.macro.emotions import EMOTIONS, PER, WINDOW, jump

DIMENSIONS = sorted({d for dims in EMOTIONS.values() for d in dims})  # the GCAM counts read
FIELDS = ("mentions", "words", *DIMENSIONS)  # every field that a window sums

Columns = dict[str, list[float]]  # each field's value in each batch, in time order


def read_batches(path: Path) -> tuple[list[float], Columns]:
    """A ticker's GDELT batches, from the Volume's JSON lines, in time order.

    Args:
        path: The ticker's ``<ticker>@hourly.jsonl`` file.

    Returns:
        The POSIX time of each batch, and each field of :data:`FIELDS` in each batch. A field
        that a batch lacks is 0. When two records have one time, the last one is kept.
    """
    kept: dict[float, dict[str, float]] = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            kept[datetime.fromisoformat(row["time"]).timestamp()] = row["values"]
    times = sorted(kept)
    return times, {k: [float(kept[t].get(k, 0.0)) for t in times] for k in FIELDS}


def window_sums(windows: Sequence[tuple[datetime, datetime]], times: Sequence[float],
                columns: Columns) -> list[dict[str, float]]:  # fmt: skip
    """Each field's sum over the batches in each window.

    Args:
        windows: The news windows, each a start and an end. A batch at the start is out, and
            a batch at the end is in.
        times: The POSIX time of each batch, sorted.
        columns: Each field's value in each batch.

    Returns:
        One dict of sums for each window, with every field of ``columns``.
    """
    totals = {k: [0.0, *accumulate(v)] for k, v in columns.items()}
    out = []
    for start, end in windows:
        lo = bisect.bisect_right(times, start.timestamp())
        hi = bisect.bisect_right(times, end.timestamp())
        out.append({k: c[hi] - c[lo] for k, c in totals.items()})
    return out


def window_scores(sums: Sequence[dict[str, float]], emotion: str,
                  counts: Sequence[float | None]) -> list[float | None]:  # fmt: skip
    """One emotion's words per :data:`PER` words in each window (``docs/emotions.md``).

    Args:
        sums: Each window's sums (:func:`window_sums`).
        emotion: One of :data:`EMOTIONS`.
        counts: Each window's count. None means that GDELT served too few of the window's
            batches, so the window has no score.

    Returns:
        Each window's score, or None when the window has no count or no words.
    """
    out: list[float | None] = []
    for cell, count in zip(sums, counts, strict=True):
        words = cell["words"]
        if count is None or words <= 0:
            out.append(None)
            continue
        out.append(PER * sum(cell[d] for d in EMOTIONS[emotion]) / words)
    return out


def emotion_jumps(scores: Sequence[float | None], window: int = WINDOW) -> list[float]:
    """How far each window's score sits above the ``window`` scored windows before it.

    It is :func:`open_familyoffice.data.macro.emotions.jump`: the score less the mean of the earlier
    scores, over their standard deviation. A window with no score has no news to be
    emotional, so its jump is 0. So is a window with fewer than ``window`` scored windows
    before it, and one whose earlier scores are all equal.

    Args:
        scores: Each window's score, or None (:func:`window_scores`).
        window: The scored windows that each window is measured against.

    Returns:
        Each window's jump.
    """
    past: list[float] = []
    out = []
    for score in scores:
        value = None
        if score is not None:
            if len(past) >= window:
                value = jump(past[-window:], score)
            past.append(score)
        out.append(0.0 if value is None else value)
    return out


def combine(many: Sequence[Sequence[dict[str, float]]]) -> list[dict[str, float]]:
    """The sums of many tickers, added window by window.

    Args:
        many: Each ticker's window sums, all over the same windows.

    Returns:
        Each window's total of each field.
    """
    out: list[dict[str, float]] = []
    for cells in zip(*many, strict=True):
        out.append({k: sum(c[k] for c in cells) for k in cells[0]})
    return out


def count_in_base(base: np.ndarray, extra: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Move the first added feature, the abnormal count, into the baseline.

    #2266's baseline is #2076's augmented model: the HAR features and the abnormal count.
    The augmented model adds one emotion's jump to it.

    Args:
        base: The HAR features of each row.
        extra: The abnormal count, then the emotion's jump, of each row.

    Returns:
        The baseline's features (the HAR features and the count) and the added feature.
    """
    return np.column_stack([base, extra[:, :1]]), extra[:, 1:]
