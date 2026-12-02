"""The incremental extraction of an input's values, as the feed appends bars (#1036).

A rule is read again at each rebalance, on a feed that only grows. So each input keeps what
it extracted, and extracts only the new bars, unless the feed rebuilt its view.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any


@dataclass
class _Track:
    """Incrementally extracted values for one input series across forward reads (#1036)."""

    bars: Any
    seen: int
    first: Any
    last: Any
    values: list[float]


def _extend_track(
    history: dict[tuple[str, ...], _Track],
    key: tuple[str, ...],
    bars: Sequence[Any],
    extract: Callable[[Sequence[Any]], list[float]],
) -> list[float]:
    """Append newly arrived bars to a cached extraction, rebuilding if the view reset (#1036).

    Args:
        history: Persistent cache shared across forward rebalances of one rule.
        key: Unique key for the input series and extraction mode.
        bars: Current read-only bar sequence from the feed.
        extract: Function extracting floats from a slice of bars.

    Returns:
        Full list of extracted values, oldest first.
    """
    track = history.get(key)
    n = len(bars)
    # Reuse prefix when the feed appended in place to the same view list without rebuilding.
    if (
        track is not None
        and bars is track.bars
        and n >= track.seen
        and (track.seen == 0 or (bars[0] is track.first and bars[track.seen - 1] is track.last))
    ):
        if n > track.seen:
            track.values.extend(extract(bars[track.seen :]))
            track.seen = n
            track.first = bars[0]
            track.last = bars[-1]
        return track.values
    vals = extract(bars)
    history[key] = _Track(bars, n, bars[0] if n else None, bars[-1] if n else None, vals)
    return vals
