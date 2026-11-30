"""How a strategy's verdict shows the graph edges it rests on (#430).

The evaluation reads each edge that a strategy names (``reliance.py``) from the graph's version
as of its time. It reports the edge's kind and whether it is still usable, as a warning that
doesn't change the verdict. Gating the verdict on the edges would change the decision rule,
which needs the maintainer and a ``PROTOCOL_VERSION`` bump.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from open_familyoffice.evaluation import Check
from open_familyoffice.graph import Edge
from open_familyoffice.reliance import Reliance

Reader = Callable[[str, datetime], tuple[datetime | None, list[Edge]]]  # such as Store.graph


def _state(relied: Reliance, read: Reader, at: datetime) -> tuple[bool, str]:
    """Whether one named edge is found and usable as of ``at``, and the words that say so.

    Args:
        relied: The edge.
        read: Reads a graph's version as of a time.
        at: The evaluation's time.

    Returns:
        True when the edge is usable, and its description.
    """
    name = f"{relied.source} -> {relied.target} in {relied.graph}"
    version, edges = read(relied.graph, at)
    if version is None:
        return False, f"{name}: no version of the graph as of then"
    found = [e for e in edges if e.source == relied.source and e.target == relied.target
             and relied.method in (None, e.method)]  # fmt: skip
    if not found:
        return False, f"{name}: not an edge of the version of {version.date()}"
    best = max(found, key=lambda e: (e.usable, -e.q))  # a usable one first, then the strongest
    state = "usable" if best.usable else "no longer usable"
    return best.usable, f"{name}: {best.kind} ({best.method}), {state}"


def check(relied: tuple[Reliance, ...], read: Reader | None, at: datetime) -> tuple[Check, ...]:
    """The verdict's report on the edges a strategy rests on: none when it names none.

    Args:
        relied: The strategy's edges.
        read: Reads a graph's version as of a time, or None when no store is at hand.
        at: The evaluation's time.

    Returns:
        One check that passes when every edge is found and usable, or no check.
    """
    if not relied or read is None:
        return ()
    states = [_state(r, read, at) for r in relied]
    reason = "; ".join(words for _, words in states)
    return (Check("edges", all(ok for ok, _ in states),
                  f"a warning that doesn't change the verdict (#430): {reason}"),)  # fmt: skip
