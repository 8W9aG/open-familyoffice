"""The Granger build's pairs, tested in a process pool (#1509).

The graph over every ticker has over 25,000 pairs, and one pair takes 110–320 ms. The pairs
don't depend on each other, so :func:`pooled` tests them in chunks across a ``spawn`` pool
(:func:`pcmci_parallel.make_pool`, #971). Each worker gets the grids and the changes once, when
it starts (:func:`_share`). After that, a chunk carries only the members' keys.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from concurrent.futures import as_completed
from datetime import date
from typing import Any

from open_familyoffice.graph import pcmci_parallel
from open_familyoffice.graph.graph import Edge, granger_edges

CHUNK = 50  # the pairs that a worker tests in one task

Moved = dict[tuple[str, str], list[float | None]]  # each member's changes, by (key, frequency)
Pair = tuple[str, str, str]  # two members' keys, and the frequency the pair is read at
Tested = tuple[list[Edge], str | None]  # a pair's edges, or why the pair was skipped
_shared: dict[str, Any] = {}  # a worker's grids and changes, from _share


def granger_pair(pair: Pair, dates: dict[str, list[date]], moved: Moved) -> Tested:
    """One pair's Granger edges, in both directions, on the dates where both have a change.

    Args:
        pair: The two members' keys, and the frequency to read them at.
        dates: Each frequency's grid.
        moved: Each member's changes at each frequency it can be read at.

    Returns:
        The edges, and None. Or no edges, and "source -> target: why" when the pair has too
        few dates, or a series with no spread, so that it gives no p-value.
    """
    a, b, f = pair
    # changes() gives one value for each date of the grid, so the zip's lengths agree.
    both = [(d, x, y) for d, x, y in zip(dates[f], moved[a, f], moved[b, f],
                                         strict=True)  # pragma: no mutate, equivalent
            if x is not None and y is not None]  # fmt: skip
    try:
        return granger_edges({a: [x for _, x, _ in both], b: [y for _, _, y in both]},
                             [d.isoformat() for d, _, _ in both], f), None  # fmt: skip
    except ValueError as e:
        return [], f"{a} -> {b}: {e}"


def pooled(pairs: Sequence[Pair], dates: dict[str, list[date]], moved: Moved, count: int,
           report: Callable[[int, int], None]) -> list[Tested]:  # fmt: skip
    """Test the pairs in chunks of :data:`CHUNK` across ``count`` worker processes.

    Args:
        pairs: The pairs.
        dates: Each frequency's grid.
        moved: Each member's changes at each frequency it can be read at.
        count: The worker processes.
        report: Called in this process as each chunk finishes, with the pairs done before
            the chunk and after it, so the log says how far the build is.

    Returns:
        Each pair's result, in the order of the pairs, whatever order the chunks finish in.
    """
    chunks = [list(pairs[i : i + CHUNK]) for i in range(0, len(pairs), CHUNK)]
    results: dict[int, list[Tested]] = {}
    done = 0
    with pcmci_parallel.make_pool(count, _share, (dates, moved)) as pool:
        futures = {pool.submit(_chunk, chunk): i for i, chunk in enumerate(chunks)}
        for future in as_completed(futures):
            results[futures[future]] = future.result()
            before, done = done, done + len(results[futures[future]])
            report(before, done)
    return [t for i in range(len(chunks)) for t in results[i]]


def _share(dates: dict[str, list[date]], moved: Moved) -> None:
    """Keep the grids and the changes in this worker, for each chunk it tests.

    Args:
        dates: Each frequency's grid.
        moved: Each member's changes at each frequency it can be read at.
    """
    _shared["dates"], _shared["moved"] = dates, moved


def _chunk(pairs: list[Pair]) -> list[Tested]:
    """Test a chunk of pairs in a worker, on the data that :func:`_share` kept.

    Args:
        pairs: The pairs.

    Returns:
        Each pair's result, in the order of the pairs.
    """
    return [granger_pair(pair, _shared["dates"], _shared["moved"]) for pair in pairs]
