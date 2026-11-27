"""When a horizon is due: once in each of its calendar periods, in UTC."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from open_familyoffice.schedule import due, finest, period


def t(*args):
    return datetime(*args, tzinfo=UTC)


@pytest.mark.parametrize(
    ("horizon", "a", "b", "same"),
    [
        ("hourly", t(2026, 1, 1, 9, 0), t(2026, 1, 1, 9, 59), True),
        ("hourly", t(2026, 1, 1, 9, 59), t(2026, 1, 1, 10, 0), False),
        ("daily", t(2026, 1, 1, 0, 0), t(2026, 1, 1, 23, 59), True),
        ("daily", t(2026, 1, 1, 23, 59), t(2026, 1, 2, 0, 0), False),
        ("weekly", t(2026, 1, 5), t(2026, 1, 11, 23), True),  # Monday to Sunday
        ("weekly", t(2026, 1, 11, 23), t(2026, 1, 12), False),
        ("weekly", t(2025, 12, 29), t(2026, 1, 4), True),  # ISO week 1 of 2026 starts in 2025
        ("monthly", t(2026, 1, 1), t(2026, 1, 31, 23), True),
        ("monthly", t(2026, 1, 31, 23), t(2026, 2, 1), False),
        ("monthly", t(2025, 1, 15), t(2026, 1, 15), False),
        ("quarterly", t(2026, 1, 1), t(2026, 3, 31, 23), True),
        ("quarterly", t(2026, 3, 31, 23), t(2026, 4, 1), False),
        ("quarterly", t(2026, 10, 1), t(2026, 12, 31), True),
        ("quarterly", t(2025, 10, 1), t(2026, 10, 1), False),
    ],
)
def test_two_times_share_a_period_only_within_it(horizon, a, b, same):
    assert (period(a, horizon) == period(b, horizon)) is same


def test_a_period_is_taken_in_utc():
    tokyo = timezone(timedelta(hours=9))
    assert period(datetime(2026, 1, 2, 8, 0, tzinfo=tokyo), "daily") == (2026, 1, 1)


def test_an_unknown_horizon_is_an_error():
    with pytest.raises(ValueError, match="'yearly' is not one of quarterly, monthly"):
        period(t(2026, 1, 1), "yearly")


def test_due_when_never_done_or_done_in_an_earlier_period():
    now = t(2026, 1, 1, 10, 30)
    assert due(None, "daily", now)
    assert not due(t(2026, 1, 1, 0, 5), "daily", now)
    assert due(t(2025, 12, 31, 23, 55), "daily", now)


def test_the_finest_horizon_is_the_most_frequent():
    assert finest(["quarterly", "hourly", "daily"]) == "hourly"
    assert finest(["monthly", "weekly"]) == "weekly"
    assert finest(["quarterly"]) == "quarterly"
