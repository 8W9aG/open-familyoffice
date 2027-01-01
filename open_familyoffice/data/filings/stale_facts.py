"""Which of a company's filed values are too old to stand beside its newest ones (#5132, #5136)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from open_familyoffice.store.store import Bar

# A value this many days older than its company's newest value is stale (:func:`stale`). It is
# about 15 months. So a yearly value stays until the next 10-K, even a late one.
STALE_DAYS = 456
# What a company owes before its common stock. A stale one stays (:func:`fresh`). Some S&P 100
# companies have a debt field that stops above zero. Nearly all of them still owe the debt.
# Deere and Ford, for example, now tag it only by segment.
CLAIMS = ("long_term_debt", "short_term_debt", "preferred_stock", "minority_interest")

# The field that dates a company's newest balance sheet (:func:`current`). Every 10-K and 10-Q
# gives total assets.
CLOCK = "assets"


def _newest(bars: Sequence[Bar]) -> date | None:
    """The period end of the newest bar that has a value.

    Args:
        bars: One field's bars, in time order.

    Returns:
        The date, or None when no bar has a value.
    """
    times = (bar.time for bar in reversed(bars) if "value" in bar.values)
    return next((date.fromisoformat(time[:10]) for time in times), None)


def stale(newest: date | None, limit: date | None) -> bool:
    """Whether a field's newest value is stale.

    Args:
        newest: The period end of the field's newest value, or None when it has none.
        limit: The period end of the company's newest value, or None when it has none.

    Returns:
        True when ``newest`` is more than :data:`STALE_DAYS` before ``limit``. False when
        either is None, because nothing then shows that the value is old.
    """
    return newest is not None and limit is not None and (limit - newest).days > STALE_DAYS


def current(bars: Sequence[Bar], clock: Sequence[Bar]) -> Sequence[Bar]:
    """One field's bars, or none once the company has stopped giving the field (#5136).

    The ``filed`` rule input reads this. A stale debt has no value here, unlike in
    :func:`fresh`. That function's callers count a missing debt as zero. A rule never does: with
    no value, its condition is false and its score is missing.

    Args:
        bars: The field's bars known at one time, in time order.
        clock: The company's bars of :data:`CLOCK` known at that time, in time order.

    Returns:
        ``bars`` itself, or an empty sequence when its newest value is stale (:func:`stale`).
    """
    return () if stale(_newest(bars), _newest(clock)) else bars


def fresh(by_field: Mapping[str, Sequence[Bar]]) -> dict[str, Sequence[Bar]]:
    """The fields of one company, without those whose newest value is stale (#5132).

    A filer that sold its short-term investments, or that gives no operating income any more,
    tags no value. Its last value then stays the newest one for good. A rule that reads the
    newest value of each field must not mix a value of years ago with today's.

    A filing doesn't say why a value is missing. So the rule takes the careful side: an old asset
    or income counts for nothing, and an old debt still counts (:data:`CLAIMS`).

    Args:
        by_field: The company's bars known at one time, by field, in time order.

    Returns:
        The same bars, with none for a field whose newest value is more than :data:`STALE_DAYS`
        older than the newest value of any field. A field of :data:`CLAIMS` keeps its bars.
    """
    newest = {field: _newest(bars) for field, bars in by_field.items()}
    limit = max((day for day in newest.values() if day is not None), default=None)
    return {
        field: () if field not in CLAIMS and stale(newest[field], limit) else bars
        for field, bars in by_field.items()
    }
