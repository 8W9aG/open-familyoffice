"""How a strategy's verdict shows the graph edges it rests on (#430).

The evaluation reads each edge that a strategy names (``reliance.py``) from the graph's version
as of its time. It reports the edge's kind and whether it is still usable, as a warning that
doesn't change the verdict. Gating the verdict on the edges would change the decision rule,
which needs the maintainer and a ``PROTOCOL_VERSION`` bump.

From protocol version 8 (#2744), the verdict on a strategy that names edges reads only the
periods after the graph's build (:func:`judged`). The build saw every day before its date, so
only the window after it is evidence (``docs/soundness.md``, O10).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import datetime

from open_familyoffice.evaluation.evaluation import WARNING, Check
from open_familyoffice.evaluation.out_of_sample import first_after
from open_familyoffice.evaluation.source_dates import Source
from open_familyoffice.graph.graph import Edge
from open_familyoffice.graph.reliance import Reliance

WINDOW = "edge window"  # the name of the check that says which periods the verdict read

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
    state = ("usable" if best.usable else "made by the hours of the closes (#3882)"
             if best.clock else "released after the target's period starts (#4111)"
             if best.late else "made by the target's stale price (#4112)"
             if best.stale_price else "no longer usable")  # fmt: skip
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
                  f"{WARNING} (#430): {reason}"),)  # fmt: skip


def judged(relied: tuple[Reliance, ...], source: Source | None,
           times: Sequence[str]) -> tuple[int, tuple[Check, ...]]:  # fmt: skip
    """The first period that the verdict reads, and the check that says why (#2744).

    A strategy that names edges is judged on the periods after its source's date, which is the
    graph build's date. Other strategies are judged on every period.

    Args:
        relied: The strategy's edges.
        source: The strategy's source. ``units`` requires one when it names edges.
        times: The run's period ends, in time order.

    Returns:
        The first period's index, and one check that passes, or 0 and no check when the
        strategy names no edges.

    Raises:
        ValueError: The strategy names edges and no source, or fewer than 2 periods end after
            the source's date.
    """
    if not relied:
        return 0, ()
    if source is None:
        raise ValueError("a strategy that names edges needs a source with the build's date")
    day = source.split[0]
    first = first_after(day, times)
    if len(times) - first < 2:
        raise ValueError(f"under 2 periods end after the build of {day}, so there is no "
                         "window to judge")  # fmt: skip
    reason = (f"the DSR, StepM and the excess check read only the {len(times) - first:,} "
              f"periods after the graph's build of {day}, of {len(times):,}: the build saw "
              "every day before it (#2744)")  # fmt: skip
    return first, (Check(WINDOW, True, reason),)
