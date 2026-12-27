"""Each ticker's emotions in the news, by day, from the ``gdelt`` counts (#965).

``docs/emotions.md`` defines each emotion and the GCAM dimensions that count for it. It was
written before any return was read, and :data:`EMOTIONS` is the same map as code. A test
checks that the two agree.

An emotion's score on a day is its words per 1,000 words of the articles that mention the
ticker. The words are summed over the day's 15-minute batches first. A day with no mention has
no bar, not a zero. A day's bar is known at the start of the next UTC day.
"""

from __future__ import annotations

import statistics
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from labinacan.figures.svg import Figure, Panel
from markupsafe import Markup

from open_familyoffice.schedule import HOURLY
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import LISTED, Source

# Each emotion and the gdelt dimensions that count for it (docs/emotions.md). Trust has none.
EMOTIONS = {
    "anger": ("wna anger", "liwc anger"),
    "anticipation": ("wna anticipation",),
    "disgust": ("wna disgust",),
    "fear": ("wna negative-fear", "wna panic", "liwc anxiety"),
    "joy": ("wna joy",),
    "sadness": ("wna sadness", "liwc sadness"),
    "surprise": ("wna surprise",),
}
PER = 1000.0  # a score is words per this many words
WINDOW = 60  # the days with a mention that a jump is measured against (docs/emotions.md)
CLASSES = ("c1", "c2", "c3", "c4", "c5", "c6", "c7")  # each emotion's colour, in EMOTIONS' order


def add(days: dict[datetime, dict[str, float]], bar: Bar) -> None:
    """Add one 15-minute ``gdelt`` bar's counts to its UTC day's sums.

    Args:
        days: Each day's sums, by the day's start, which this adds to.
        bar: The bar.
    """
    when = datetime.fromisoformat(bar.time).astimezone(UTC)
    cell = days.setdefault(datetime(when.year, when.month, when.day, tzinfo=UTC), {})
    for name, value in bar.values.items():
        if name != KNOWN:
            cell[name] = cell.get(name, 0.0) + value


def scored(day: datetime, cell: dict[str, float]) -> Bar | None:
    """One day's bar of scores, from its sums (:func:`add`).

    Args:
        day: The day's start, in UTC.
        cell: The day's sums.

    Returns:
        The bar at the day's start, with ``mentions``, ``words`` and each emotion's words per
        :data:`PER` words, known at the next day's start. An emotion's score is left out on a
        day with no words. None for a day with no mention.
    """
    if not cell.get("mentions"):
        return None  # no mention: no score
    values = {"mentions": cell["mentions"], "words": cell.get("words", 0.0),
              KNOWN: (day + timedelta(days=1)).timestamp()}  # fmt: skip
    if values["words"] > 0:
        for emotion, dimensions in EMOTIONS.items():
            total = sum(cell.get(d, 0.0) for d in dimensions)
            values[emotion] = PER * total / values["words"]
    return Bar(day.isoformat(), values)


def daily(bars: Iterable[Bar]) -> list[Bar]:
    """A ticker's emotion scores by UTC day, from its 15-minute ``gdelt`` bars.

    Args:
        bars: The ticker's ``gdelt`` bars, each with ``mentions``, ``words`` and the counts of
            each dimension.

    Returns:
        One bar per day with a mention (:func:`scored`), at 00:00 UTC, in time order.
    """
    days: dict[datetime, dict[str, float]] = {}
    for bar in bars:
        add(days, bar)
    return [b for day, cell in sorted(days.items()) if (b := scored(day, cell)) is not None]


def jump(past: Sequence[float], score: float) -> float | None:
    """How many standard deviations ``score`` sits above the mean of ``past`` (#1986).

    Args:
        past: The scores of the days before it.
        score: The day's score.

    Returns:
        The value, or None when the past scores are all equal.
    """
    spread = statistics.stdev(past)
    return None if spread == 0.0 else (score - statistics.fmean(past)) / spread


def jumps(days: Sequence[Bar], emotion: str, window: int = WINDOW) -> list[Bar]:
    """How far each day's score of one emotion sits above the ticker's recent days (#1986).

    ``docs/emotions.md`` (*The signal*) defines it. It is the day's score less the mean of
    the ``window`` days with a mention before it, over their standard deviation. A day with no
    mention is not a day of the window, so a gap in the news stretches the window. A ticker
    needs ``window`` such days before its first value.

    Args:
        days: The ticker's days, from :func:`daily`.
        emotion: One of :data:`EMOTIONS`.
        window: The days with a score that each day is measured against.

    Returns:
        One bar per scored day after the first ``window``, in time order, with ``value`` (the
        standard deviations above the mean) and the day's :data:`store.KNOWN`. A day is left
        out when its window's scores are all equal.
    """
    kept = [d for d in days if emotion in d.values]
    out = []
    for at in range(window, len(kept)):
        day = kept[at]
        value = jump([d.values[emotion] for d in kept[at - window : at]], day.values[emotion])
        if value is not None:
            out.append(Bar(day.time, {"value": value, KNOWN: day.values[KNOWN]}))
    return out


def chart(days: Sequence[Bar], name: str) -> Markup | None:
    """Each emotion's score over time, as SVG.

    Args:
        days: The ticker's days (:func:`daily`).
        name: The ticker's name, for the title.

    Returns:
        The SVG, or None with fewer than two days that have scores.
    """
    scored = [d for d in days if "anger" in d.values]
    if len(scored) < 2:
        return None
    highest = max(d.values[e] for d in scored for e in EMOTIONS) or 1.0
    first, last = scored[0].time[:10], scored[-1].time[:10]
    title = f"Emotions in the news about {name}, {first} to {last}"
    alt = f"{title}. Words per 1,000 for each emotion, on the {len(scored)} days with a mention."
    fig = Figure([title], ["Words per 1,000, on each day with a mention"], alt)
    panel = Panel(fig, (60, fig.body_top + 24, 660, 220), (0, len(scored) - 1),
                  (0.0, highest * 1.05))  # fmt: skip
    panel.grid_y([0.0, highest], places=1)
    xs = list(range(len(scored)))
    for emotion, cls in zip(EMOTIONS, CLASSES, strict=True):  # pragma: no mutate, same length
        panel.curve(xs, [d.values[emotion] for d in scored], f"line s{cls}")
    keys = [(f"f{c}", e) for e, c in zip(EMOTIONS, CLASSES, strict=True)]  # pragma: no mutate
    fig.legend(fig.body_top + 12, keys)
    return Markup(fig.render())  # noqa: S704 (Figure escapes every text it draws)


def news(kind: str, unit: Any, store: Path | None) -> dict[str, Any] | None:
    """An equity's emotions in the news, by day, for its site page.

    Args:
        kind: The unit's kind.
        unit: The unit.
        store: The store folder, or None.

    Returns:
        The chart, the last seven days and the emotions' names, with no days when there is
        no store or no ``gdelt`` bars. None for anything but a tradable equity or property fund.
    """
    if kind != "tickers" or unit.market not in LISTED or not unit.tradable:
        return None
    found = (daily(Store(store).bars(Source("gdelt", unit.id), HOURLY))
             if store is not None else [])  # fmt: skip
    return {"chart": chart(found, unit.name), "days": found[-7:], "emotions": list(EMOTIONS)}
