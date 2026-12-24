"""Whether a precomputed feature's past changes when later data are added (#370).

The oracle (``oracle.py``, #87) checks that the feed never shows a bar after the current
time. But a strategy can also read a feature computed once on the whole history. That
feature is outside the feed, so the oracle can't see it look ahead. A full-sample EMD sift,
a Fourier fit or a centred moving average does that (``docs/literature/emd.md``).

This check computes a feature on the data up to a cut, and again on all the data. A
feature that doesn't look ahead gives the same values before the cut both times. The check
is a warning that doesn't change the verdict, until #187 adds derived series.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from open_familyoffice.evaluation import evaluation
from open_familyoffice.evaluation.evaluation import Check

if TYPE_CHECKING:
    from open_familyoffice.evaluation.harness import Market

# How close two values must be to match. A feature that doesn't look ahead can still differ
# in its last bits when it is recomputed. A feature that looks ahead differs by far more.
REL_TOL = 1e-9
CUTS = 4  # the cuts of a check, evenly spaced over the series
WARNING = f"{evaluation.WARNING} (#370)"


@dataclass(frozen=True)
class Feature:
    """A series that a strategy reads, computed from one ticker's closes.

    Attributes:
        name: The feature's name, for the check's reason.
        ticker: The ticker whose closes it is computed from.
        compute: The feature, from the closes in time order to one value per close.
    """

    name: str
    ticker: str
    compute: Callable[[list[float]], Sequence[float]]


def _same(a: float, b: float) -> bool:
    """Whether two values of a feature match: close, or both NaN.

    Args:
        a: One value.
        b: The other.

    Returns:
        True when they match.
    """
    return math.isclose(a, b, rel_tol=REL_TOL) or (math.isnan(a) and math.isnan(b))


def point_in_time(compute: Callable[[list[float]], Sequence[float]], values: Sequence[float],
                  cut: int) -> int | None:  # fmt: skip
    """The first index up to ``cut`` whose value changes when the later values are added.

    Args:
        compute: The feature, from values to one value per value.
        values: The series, in time order.
        cut: The last index of the shorter series.

    Returns:
        The first index whose value changed, or None when none did.

    Raises:
        ValueError: ``cut`` is not before the series' last index, or the feature doesn't
            give one value per value.
    """
    if not 0 <= cut < len(values) - 1:
        raise ValueError(f"cut {cut} must be before the last index of {len(values)} values")
    early = list(compute(list(values[: cut + 1])))
    full = list(compute(list(values)))
    if len(early) != cut + 1 or len(full) != len(values):
        raise ValueError("the feature must give one value per value")
    pairs = zip(early, full, strict=False)  # the full series is longer: compare up to the cut
    return next((i for i, (a, b) in enumerate(pairs) if not _same(a, b)), None)


def check(feature: Feature, market: Market, cuts: int = CUTS) -> Check:
    """Run :func:`point_in_time` at evenly spaced cuts of the run's closes.

    Args:
        feature: The feature.
        market: The run's market. The feature reads its ticker's closes at its times.
        cuts: How many cuts to try.

    Returns:
        The check, named "point in time: <name>". It fails with the first date that
        changed. A series too short to cut passes, and its reason says so.
    """
    values = [market.closes[feature.ticker][t] for t in market.times]
    n = len(values)
    at = sorted({n * k // (cuts + 1) for k in range(1, cuts + 1)} - {n - 1})
    name = f"point in time: {feature.name}"
    if n < 2:
        return Check(name, True, f"{WARNING}: {feature.name} has too few closes to cut")
    changed = [i for c in at if (i := point_in_time(feature.compute, values, c)) is not None]
    if changed:
        day = market.times[min(changed)].date().isoformat()
        return Check(name, False, f"{WARNING}: {feature.name} changes at {day} when later "
                     "data are added, so it looks ahead")  # fmt: skip
    return Check(name, True, f"{WARNING}: {feature.name} keeps its past at {len(at)} cut(s)")


def checks(features: Sequence[Feature], market: Market) -> tuple[Check, ...]:
    """One :func:`check` per feature, in order.

    Args:
        features: The features that the strategy reads.
        market: The run's market.

    Returns:
        The checks.
    """
    return tuple(check(f, market) for f in features)
