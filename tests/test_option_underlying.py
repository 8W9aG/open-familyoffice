"""Tests of ``open_familyoffice.data.markets.options.underlying`` (#4127)."""

from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from open_familyoffice.data.markets.options.underlying import Underlying, parse


def stock(paid=(), splits=(), yields=()):
    return Underlying({}, list(paid), list(splits), list(yields))


def row(close, dividend="0.0000", split="1.0"):
    return {"4. close": close, "7. dividend amount": dividend, "8. split coefficient": split}


def test_parse_reads_closes_dividends_splits_and_yields_in_time_order():
    got = parse(
        {
            "2026-03-31": row("50.5", split="2.0"),
            "2026-03-30": row("101", dividend="0.15"),
        },
        [
            {"date": "2026-03-31", "value": "4.40"},
            {"date": "2026-03-30", "value": "."},
            {"date": "2026-03-27", "value": "4.30"},
        ],
    )
    first, second = date(2026, 3, 30), date(2026, 3, 31)
    assert got.closes == {first: 101.0, second: 50.5}
    assert got.paid == [(first, 0.15)]
    assert got.splits == [(second, 2.0)]
    assert got.yields == [(date(2026, 3, 27), 4.3), (second, 4.4)]


def test_the_rate_is_the_last_yield_before_the_day():
    held = stock(yields=[(date(2026, 1, 5), 4.0), (date(2026, 1, 6), 5.0)])
    # The day's own yield comes out after its close.
    assert held.rate(date(2026, 1, 6)) == pytest.approx(2 * math.log(1.02))
    assert held.rate(date(2026, 1, 7)) == pytest.approx(2 * math.log(1.025))
    assert held.rate(date(2026, 1, 5)) is None


LAST = date(2026, 3, 30)
PAID = [(LAST - timedelta(days=91), 0.3), (LAST - timedelta(days=5), 0.9), (LAST, 0.1)]


def test_the_next_dividends_come_a_quarter_apart_at_last_years_median():
    day = LAST + timedelta(days=61)
    got = stock(PAID).expected(day, day + timedelta(days=121))
    assert got == ((30 / 365, 0.3), (121 / 365, 0.3))
    assert stock(PAID).expected(day, day + timedelta(days=120)) == ((30 / 365, 0.3),)
    assert stock(PAID).expected(day, day + timedelta(days=29)) == ()


def test_only_dividends_of_the_last_year_and_before_the_day_count():
    paid = [(LAST - timedelta(days=365), 9.0), (LAST, 0.1), (LAST + timedelta(days=1), 7.0)]
    assert stock(paid).expected(LAST, LAST + timedelta(days=91)) == ((91 / 365, 0.1),)
    assert stock(paid[:1]).expected(LAST, LAST + timedelta(days=91)) == ()
    kept = [(LAST - timedelta(days=364), 0.3), (LAST, 0.1)]
    assert stock(kept).expected(LAST, LAST + timedelta(days=91)) == ((91 / 365, 0.2),)


def test_a_late_dividend_is_expected_the_next_day_until_it_counts_as_skipped():
    late = LAST + timedelta(days=121)
    assert stock([(LAST, 0.1)]).expected(late, late + timedelta(days=50)) == ((1 / 365, 0.1),)
    skipped = late + timedelta(days=1)
    assert stock([(LAST, 0.1)]).expected(skipped, skipped + timedelta(days=50)) == ()
    due = LAST + timedelta(days=91)
    assert stock([(LAST, 0.1)]).expected(due, due + timedelta(days=1)) == ((1 / 365, 0.1),)


def test_a_split_after_a_dividend_divides_it():
    day = LAST + timedelta(days=10)
    splits = [(LAST, 5.0), (day, 4.0), (day + timedelta(days=1), 3.0)]
    # The split on the ex-date itself is already in the payment, and the later one is unknown.
    got = stock([(LAST, 0.8)], splits).expected(day, day + timedelta(days=90))
    assert got == ((81 / 365, 0.2),)
