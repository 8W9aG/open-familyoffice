"""A strategy's family: the units whose trials its deflated Sharpe ratio counts with (#1217).

A revision is a new unit, so the old unit's result stays published (the
``choose-next-experiment`` skill). Its spec names the family's root as ``family``: the first
unit of the family, which has no ``family`` itself. A revision of a revision names the same
root, so a family is one level deep.

``spec.family`` hashes a rule's shape, but it can't find a revision. Of the first 15
revisions, 8 changed the rule's shape, and some units with one shape aren't revisions of each
other. So the field names the family, and the hash stays the trial's identity.
"""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, check_ids


def parse(path: Path, data: Any) -> str | None:
    """A strategy's ``family``, as its file gives it.

    Args:
        path: The strategy's file, for the error.
        data: The parsed ``family`` value, or None when the file has none.

    Returns:
        The root's id, or None.

    Raises:
        RegistryError: The value is not a non-empty string.
    """
    if data is not None and (not isinstance(data, str) or not data):
        raise RegistryError(f"{path}: family must be a strategy id")
    return data


def check(strategies: Mapping[str, Any], strategy: Any) -> None:
    """Check that a strategy's ``family`` names the root of a family.

    Args:
        strategies: Every strategy, by id.
        strategy: The strategy (``units.Strategy``).

    Raises:
        RegistryError: The family names no strategy, the strategy itself, or a strategy that
            is itself in a family.
    """
    if strategy.family is None:
        return
    check_ids("strategies", strategy.id, "family", [strategy.family], strategies)
    where = f"strategies/{strategy.id}: family"
    if strategy.family == strategy.id:
        raise RegistryError(f"{where} names the strategy itself")
    root = strategies[strategy.family].family
    if root is not None:
        raise RegistryError(f"{where} {strategy.family!r} is in family {root!r}: name {root!r}")


def root(strategy: Any) -> str:
    """The id of a strategy's family: its ``family``, or its own id when it is the root.

    Args:
        strategy: The strategy (``units.Strategy``).

    Returns:
        The root's id.
    """
    return str(strategy.family or strategy.id)


def members(strategies: Mapping[str, Any], strategy: Any) -> list[Any]:
    """The other strategies of a strategy's family, in the order of ``strategies``.

    A family is its root and each strategy whose ``family`` names the root. A strategy with no
    ``family`` is the root of its own.

    Args:
        strategies: Every strategy, by id.
        strategy: The strategy (``units.Strategy``).

    Returns:
        The family's strategies other than ``strategy``. None are left for a family of one.
    """
    family = root(strategy)
    return [s for s in strategies.values()
            if s.id != strategy.id and family in (s.id, s.family)]  # fmt: skip


def aligned(times: Sequence[str], series: Sequence[tuple[str, float]]) -> list[float]:
    """A recorded return series compounded onto a run's period ends (#1217).

    A return at a time in ``(times[i - 1], times[i]]`` goes into period ``i``. Two members of
    a family can close their bars at another hour, or act on another horizon, so the times
    seldom match one to one. A return before ``times[0]`` or after ``times[-1]`` is left out.
    A period with no return is flat.

    Args:
        times: The run's period ends, ISO 8601, oldest first.
        series: The other trial's (time, return) pairs, oldest first.

    Returns:
        One return for each of ``times``.
    """
    ends = [datetime.fromisoformat(t) for t in times]
    growth = [1.0] * len(ends)
    for time, value in series:
        when = datetime.fromisoformat(time)
        i = bisect_left(ends, when)
        if i < len(ends) and (i > 0 or when == ends[0]):
            growth[i] *= 1.0 + value
    return [g - 1.0 for g in growth]


def spanned(times: Sequence[str], series: Sequence[tuple[str, float]]) -> slice:
    """The run's periods that a recorded series spans, from its first return to its last (#1891).

    :func:`aligned` gives a flat period where the series has no return. Before the series
    starts or after it ends, that flat period is not a return of the trial: the trial did not
    run then. Its excess over the bills there is only minus the bill rate, with almost no
    variance. So a ratio over all the run's periods is far from the trial's true ratio.

    Args:
        times: The run's period ends, ISO 8601, oldest first.
        series: The other trial's (time, return) pairs, oldest first.

    Returns:
        The slice of ``times`` from the period of the series' first return to the period of
        its last return. It is empty when the series has no return in the run's periods.
    """
    if not series or not times:
        return slice(0, 0)
    ends = [datetime.fromisoformat(t) for t in times]
    newest = datetime.fromisoformat(series[-1][0])
    if newest < ends[0]:  # every return is before the run, so aligned() leaves each out
        return slice(0, 0)
    first = bisect_left(ends, datetime.fromisoformat(series[0][0]))
    return slice(first, min(bisect_left(ends, newest) + 1, len(ends)))
