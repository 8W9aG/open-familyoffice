"""The ``regime`` and ``calm`` inputs on a ticker's bars, fitted on the past only (#1532).

Both read the market's condition from :data:`conditions.FACTORS`, under one of
:data:`conditions.MODELS`:

- ``regime(<model>)`` is the most likely condition, from 0 (the calmest) to
  ``conditions.STATES`` − 1.
- ``calm(<model>)`` is the filtered probability of condition 0, never the smoothed one.

A factor row is made only on a date where every factor has a value, so a row never changes
once it is read. A row is visible when the last of its values is visible
(``Context._released``), the same visibility that a ``series`` gate gets. The rows go into a
:class:`conditions.Expanding` per model in the order they come. So the models are refitted on
earlier rows only, and one run fits each model once, not once per bar or per ticker.

At each of the ticker's bars, the value comes from the last row visible at that bar. The bars
before the first row with probabilities (``conditions.FIRST`` rows) are left out. So a rule
has no value there, a ``when`` gate is false, and the run starts when it can act
(``ready.first_ready``).
"""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import numpy as np

from open_familyoffice.evaluation import conditions
from open_familyoffice.rules.interpreter_context import Short
from open_familyoffice.rules.tracks import _extend_track
from open_familyoffice.units import Source

VALUE = "value"  # the field that a factor is read from, as ``series`` reads by default


def _args(source: Source) -> dict[str, str]:
    """The ``series`` fields that read a factor.

    Args:
        source: The factor.

    Returns:
        The fields.
    """
    return {"dataset": source.dataset, "symbol": source.symbol}


def _pair(a: Any, b: Any) -> Any:
    """The items of two lists, one per factor, side by side.

    Args:
        a: One list.
        b: The other, as long.

    Returns:
        The pairs.
    """
    return zip(a, b, strict=True)  # pragma: no mutate, equivalent: the lengths always match


@dataclass
class Factors:
    """The factor rows that a run has read so far, and each model's probabilities on them."""

    lists: list[Any]  # Each factor's list of times. A new list starts the work again.
    heads: list[int]  # Each factor's next value that no row has used.
    known: list[float] = field(default_factory=list)  # When each row became visible.
    runs: dict[str, conditions.Expanding] = field(default_factory=dict)  # By model name.
    # Precomputed regime and calm values from each model's first fitted row on.
    series: dict[tuple[str, str], list[float]] = field(default_factory=dict)


def _times(ctx: Any, source: Source) -> list[float]:
    """The times of a factor's values, in seconds since 1970, as ``values`` lists them.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        source: The factor.

    Returns:
        One time per value, oldest first.
    """
    bars = ctx._series_bars(source.dataset, source.symbol)
    key = (source.dataset, source.symbol, VALUE, "times")  # pragma: no mutate, equivalent: unique

    def extract(bs: Any) -> list[float]:
        """The times of the bars that have a value.

        Args:
            bs: The bars.

        Returns:
            The times, in seconds since 1970.
        """
        return [datetime.fromisoformat(b.time).timestamp() for b in bs if VALUE in b.values]

    return _extend_track(ctx.history, key, bars, extract)


def factors(ctx: Any) -> Factors:
    """The factor rows visible to the reading, with each model's probabilities on them.

    Rows are added in time order while each is visible at the reading's time. A row's
    probabilities come from :meth:`conditions.Expanding.add`.

    Args:
        ctx: The reading (``interpreter_context.Context``).

    Returns:
        The rows' state, kept in the reading's history.
    """
    sources = conditions.FACTORS
    times = [_times(ctx, s) for s in sources]
    key = ("regime",)  # pragma: no mutate, equivalent: any other key works too
    state: Factors | None = ctx.history.get(key)
    if state is None or any(a is not b for a, b in _pair(state.lists, times)):
        state = Factors(times, [0] * len(sources))
        state.runs = {name: conditions.Expanding(memory, conditions.STATES, conditions.FIRST,
                                                 conditions.REFIT)
                      for name, memory in conditions.MODELS.items()}  # fmt: skip
        state.series = {(op, name): [] for op in ("regime", "calm") for name in conditions.MODELS}
        ctx.history[key] = state
    values = [ctx.values("series", _args(s)) for s in sources]
    released = [ctx._released(_args(s)) for s in sources]
    now = ctx.cutoff(0)
    heads = state.heads
    # Match the factors' values by date. A factor whose head is the earliest has no partner
    # there, as each list holds its times in order, so that value is passed over.
    while all(h < len(t) for h, t in _pair(heads, times)):
        stamps = [t[h] for h, t in _pair(heads, times)]
        first = min(stamps)
        if max(stamps) > first:
            heads[:] = [h + (s == first) for h, s in _pair(heads, stamps)]
            continue
        known = max(float(r[h]) for h, r in _pair(heads, released))
        if known > now:
            break  # not visible yet, so the next reading adds it
        row = [float(v[h]) for h, v in _pair(heads, values)]
        for name, run in state.runs.items():
            p = run.add(row)
            if p is not None:
                state.series[("regime", name)].append(float(np.argmax(p)))
                state.series[("calm", name)].append(float(p[0]))
        state.known.append(known)  # never falls: each factor's release times never fall
        heads[:] = [h + 1 for h in heads]
    return state


def on_bars(ctx: Any, op: str, model: str) -> list[float]:
    """The ``regime`` or ``calm`` input on the ticker's bars with a close (#1532).

    The newest bar reads at the time of the reading, and each earlier bar at its own time, as
    ``Context.aligned`` reads a ``series``.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        op: ``regime`` or ``calm``.
        model: One of :data:`conditions.MODELS`.

    Returns:
        One value per bar from the first bar that sees a row with probabilities, oldest
        first. Empty when no bar does.
    """
    key = (op, model, ctx.ticker)  # pragma: no mutate, equivalent: any unique key works
    got: list[float] | None = ctx.cache.get(key)  # pragma: no mutate, equivalent: a miss rebuilds
    if got is not None:
        return got
    state = factors(ctx)
    run = state.runs[model]
    stamps = np.array(ctx.priced_stamps())
    if not stamps.size or not state.known:
        return []
    stamps[-1] = max(stamps[-1], ctx.cutoff(0))
    idx = np.searchsorted(np.asarray(state.known), stamps, side="right") - 1
    # Rows from run.first on have probabilities, and idx never falls, so the bars that see
    # none are a prefix.
    start = int(np.searchsorted(idx, run.first, side="left"))
    # Each row from run.first on has probabilities, so none of these is None.
    vals = state.series[(op, model)]
    out = [vals[i - run.first] for i in idx[start:]]
    ctx.cache[key] = out
    return out


def at(ctx: Any, op: str, model: str, back: int = 0) -> float:
    """One ``regime`` or ``calm`` value, ``back`` priced bars before the ticker's newest.

    Matches ``on_bars(ctx, op, model)[-1 - back]`` without rebuilding the ticker's full
    history on every bar.

    Args:
        ctx: The reading (``interpreter_context.Context``).
        op: ``regime`` or ``calm``.
        model: One of :data:`conditions.MODELS`.
        back: The offset, in bars of the ticker's closes.

    Returns:
        The value at that bar.

    Raises:
        Short: The bar does not exist or sees no row with probabilities yet.
    """
    stamps = ctx.priced_stamps()
    if back >= len(stamps):
        raise Short
    state = factors(ctx)
    t = max(stamps[-1], ctx.cutoff(0)) if back == 0 else stamps[-1 - back]
    i = bisect_right(state.known, t) - 1
    first = state.runs[model].first
    if i < first:
        raise Short
    return state.series[(op, model)][i - first]
