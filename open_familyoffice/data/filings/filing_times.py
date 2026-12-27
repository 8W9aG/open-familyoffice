"""The times that EDGAR gives, in the store's form."""

from __future__ import annotations

from datetime import UTC, datetime


def utc_text(stamp: str) -> str:
    """An EDGAR time, such as "2022-11-08T16:31:03.000Z", in this store's UTC form.

    Args:
        stamp: The time as EDGAR gives it.

    Returns:
        The time, ISO 8601 with "+00:00".

    Examples:
        >>> utc_text("2022-11-08T16:31:03.000Z")
        '2022-11-08T16:31:03+00:00'
    """
    return datetime.fromisoformat(stamp).astimezone(UTC).isoformat()
