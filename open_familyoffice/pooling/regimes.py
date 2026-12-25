"""Market regimes, and strategies gated by them, for the climb over every kind (#3484).

``registry/regimes.yaml`` fixes the regimes before any climb reads them. Each regime is a
rule on one series that we store. In the climb, each strategy is a candidate as itself and
as one gated variant for each regime. The gated variant ``<id>@<regime>`` asks for no capital
and earns nothing in a period outside its regime. So the shared pool gives that capital to
the other sleeves (:mod:`pooling.sleeve_pool`).

**No look-ahead.** A period's label reads only the values known by 00:00 UTC on the day
that the period starts. A period starts when the sleeve's
period before it ends. So a label lags the series by at least one day. The values are the
latest that the store holds: FRED seldom revises these two series.
"""

from __future__ import annotations

import bisect
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.pooling.sleeves import Sleeve
from open_familyoffice.storage import yaml_text
from open_familyoffice.units import REGISTRY, Source

REGIMES = REGISTRY / "regimes.yaml"  # the regime set, fixed before any climb (#3484)
GATE = "@"  # between a strategy's id and its regime's id, in a gated variant's id
DAY = 86400.0  # the seconds in a day
TESTS = ("zscore-above", "zscore-at-most", "change-above", "change-at-most")


@dataclass(frozen=True)
class Regime:
    """One market regime: a rule on one series.

    Attributes:
        id: The regime's id.
        source: The series.
        test: The rule, one of :data:`TESTS`. A z-score test compares the last value's
            z-score over the last ``window`` values with ``level``. A change test compares
            the last value less the value ``window`` values before it with ``level``.
        window: The number of values that the rule reads.
        level: The threshold.
        reason: Why the regime is in the set.
    """

    id: str
    source: Source
    test: str
    window: int
    level: float
    reason: str


def parse(rid: str, item: Mapping[str, Any]) -> Regime:
    """One regime from its fields.

    Args:
        rid: The regime's id.
        item: Its fields, as the YAML file has them. The reason is optional here.

    Returns:
        The regime.

    Raises:
        ValueError: Its test isn't one of :data:`TESTS`, or its window is below 2.
    """
    if item["test"] not in TESTS or int(item["window"]) < 2:
        raise ValueError(f"regime {rid!r}: test is one of {', '.join(TESTS)}, "
                         f"and the window is 2 or more")  # fmt: skip
    return Regime(rid, Source(**item["series"]), str(item["test"]), int(item["window"]),
                  float(item["level"]), str(item.get("reason", "")))  # fmt: skip


def read(path: Path = REGIMES) -> list[Regime]:
    """The regime set.

    Args:
        path: The YAML file.

    Returns:
        Each regime, in the file's order.
    """
    return [parse(str(item["id"]), item) for item in yaml_text.parse(path.read_text())["regimes"]]


def _epoch(text: str) -> float:
    """The seconds since 1970 of a date or a time, read in UTC when it has no zone.

    Args:
        text: ``YYYY-MM-DD`` or an ISO 8601 time.

    Returns:
        The seconds.
    """
    t = datetime.fromisoformat(text)
    return (t if t.tzinfo else t.replace(tzinfo=UTC)).timestamp()


@dataclass(frozen=True)
class Points:
    """A series' values in time order, each with the time it was known.

    Attributes:
        times: Each value's own time, in seconds since 1970.
        known: The time each value was known. It is one day after its own time when the
            store keeps no ``known`` field.
        values: The values.
    """

    times: tuple[float, ...]
    known: tuple[float, ...]
    values: tuple[float, ...]


def points(bars: Sequence[Any]) -> Points:
    """A series' points from its store bars.

    Args:
        bars: The bars, in time order, each with ``time`` and ``values``.

    Returns:
        The points. A bar with no ``value`` is left out.
    """
    kept = [(_epoch(b.time), b.values) for b in bars if "value" in b.values]
    return Points(tuple(t for t, _ in kept),
                  tuple(float(v.get("known", t + DAY)) for t, v in kept),
                  tuple(float(v["value"]) for _, v in kept))  # fmt: skip


def known_by(series: Points, cutoff: float, count: int) -> list[float]:
    """The last ``count`` values known at ``cutoff``, oldest first.

    Args:
        series: The series.
        cutoff: The time, in seconds since 1970.
        count: The number of values.

    Returns:
        The values, or fewer when fewer were known.
    """
    found: list[float] = []
    k = bisect.bisect_right(series.times, cutoff)
    while k > 0 and len(found) < count:
        k -= 1
        if series.known[k] <= cutoff:
            found.append(series.values[k])
    return found[::-1]


def holds(regime: Regime, series: Points, cutoff: float) -> bool:
    """Whether the regime holds on the values known at ``cutoff``.

    Args:
        regime: The regime.
        series: Its series.
        cutoff: The time, in seconds since 1970.

    Returns:
        True when it holds. False when too few values were known.
    """
    if regime.test.startswith("zscore"):
        last = known_by(series, cutoff, regime.window)
        spread = statistics.pstdev(last) if len(last) == regime.window else 0.0
        if spread <= 0:
            return False
        stat = (last[-1] - statistics.fmean(last)) / spread
    else:
        last = known_by(series, cutoff, regime.window + 1)
        if len(last) <= regime.window:
            return False
        stat = last[-1] - last[0]
    return stat > regime.level if regime.test.endswith("above") else stat <= regime.level


def starts(sleeve: Sleeve) -> list[float]:
    """Each period's cutoff: 00:00 UTC on the day that the period starts.

    A period starts when the one before it ends. The first starts the day before it ends.

    Args:
        sleeve: The sleeve, with one period or more.

    Returns:
        One time a period, in seconds since 1970.
    """
    first = (date.fromisoformat(sleeve.days[0]) - timedelta(days=1)).isoformat()
    return [_epoch(d) for d in (first, *sleeve.days[:-1])]


def gated(sleeve: Sleeve, inside: Sequence[bool]) -> Sleeve:
    """The sleeve with no exposure and no return in each period outside its regime.

    Args:
        sleeve: The sleeve.
        inside: Whether each period is in the regime.

    Returns:
        The gated sleeve. It keeps every period, so the pool's timing doesn't change.
    """
    keep = list(inside)

    def cut(xs: Sequence[float]) -> tuple[float, ...]:
        """The values, with 0 outside the regime.

        Args:
            xs: One value a period.

        Returns:
            The values.
        """
        return tuple(x if k else 0.0 for x, k in zip(xs, keep, strict=True))

    return Sleeve(sleeve.days, cut(sleeve.excess), cut(sleeve.exposures), sleeve.label)


def variants(sleeves: Mapping[str, Sleeve], regimes: Sequence[Regime],
             series: Mapping[Source, Points]) -> dict[str, Sleeve]:  # fmt: skip
    """Each sleeve gated by each regime, by the id ``<id>@<regime>``.

    Args:
        sleeves: Each sleeve, by its id.
        regimes: The regimes.
        series: Each regime's series.

    Returns:
        The gated variants. A variant in its regime in no period is left out.
    """
    found: dict[str, Sleeve] = {}
    seen: dict[tuple[str, float], bool] = {}
    for sid, sleeve in sleeves.items():
        cutoffs = starts(sleeve)
        for regime in regimes:
            for c in cutoffs:  # each day's label once: the sleeves share most of their days
                if (regime.id, c) not in seen:
                    seen[regime.id, c] = holds(regime, series[regime.source], c)
            inside = [seen[regime.id, c] for c in cutoffs]
            if any(inside):
                found[f"{sid}{GATE}{regime.id}"] = gated(sleeve, inside)
    return found


def parent(sid: str) -> str:
    """The strategy of a candidate: itself, or the strategy that a gated variant gates.

    Args:
        sid: The candidate's id.

    Returns:
        The strategy's id.
    """
    return sid.partition(GATE)[0]
