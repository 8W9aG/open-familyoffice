"""Which of a company's filed values are too old to stand beside its newest ones (#5132)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from open_familyoffice.store.store import Bar

# A value this many days older than its company's newest value is stale (:func:`fresh`). It is
# about 15 months. So a yearly value stays until the next 10-K, even a late one.
STALE_DAYS = 456
# What a company owes before its common stock. A stale one stays (:func:`fresh`). Some S&P 100
# companies have a debt field that stops above zero. Nearly all of them still owe the debt.
# Deere and Ford, for example, now tag it only by segment.
CLAIMS = ("long_term_debt", "short_term_debt", "preferred_stock", "minority_interest")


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
    newest = {
        field: max(date.fromisoformat(bar.time[:10]) for bar in bars if "value" in bar.values)
        for field, bars in by_field.items()
        if any("value" in bar.values for bar in bars)
    }
    limit = max(newest.values(), default=date.min)
    return {
        field: bars
        if field in CLAIMS or (limit - newest.get(field, limit)).days <= STALE_DAYS
        else ()
        for field, bars in by_field.items()
    }
