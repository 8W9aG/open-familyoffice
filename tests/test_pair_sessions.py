"""A currency pair's daily bar dated Sunday counts as its Friday (#4811)."""

from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

import pytest

from open_familyoffice.grammar.periods import first_offset
from open_familyoffice.rules import spec
from open_familyoffice.rules.bartime import currency_pair, month_days, session
from open_familyoffice.rules.interpreter import Context, value
from open_familyoffice.store.store import Bar

P = {"month": 1, "one": 1}
REGISTRY = SimpleNamespace(
    tickers={"EURUSD": SimpleNamespace(market="fx"), "BTC": SimpleNamespace(market="crypto")}
)
SUNDAY, SATURDAY = 6, 5


class Bars:
    """One ticker's bars at given times, with a registry that knows EURUSD and BTC."""

    series: dict = {}  # noqa: RUF012 (a fake's empty feed)
    registry = REGISTRY

    def __init__(self, times):
        self.bars = [Bar(t.isoformat(), {"Close": float(k)}) for k, t in enumerate(times)]

    def ticker(self, ticker):
        return self.bars


def pair_days(first, last):
    """The dates of a pair's daily bars: Sunday to Thursday, as Yahoo has them since 2010."""
    days = [first + timedelta(days=k) for k in range((last - first).days + 1)]
    return [datetime(d.year, d.month, d.day, tzinfo=UTC) for d in days
            if d.weekday() not in (4, SATURDAY)]  # fmt: skip


def counts(op, times, ticker="EURUSD", days="weekdays"):
    node = {op: {"days": days}}
    spec.node(node, P, "test")
    ctx = Context(Bars(times), (ticker,), P, ticker)
    return {t: value(node, ctx, len(times) - 1 - k) for k, t in enumerate(times)}


@pytest.mark.parametrize("month", range(1, 13))
def test_each_weekday_of_a_month_has_one_bar_of_a_pair(month):
    # The months of 2026 end on every day of the week.
    first = date(2026, month, 1)
    following = (first + timedelta(days=32)).replace(day=1)
    times = pair_days(first - timedelta(days=7), following + timedelta(days=7))
    end, start = counts("month_end", times), counts("month_start", times)
    # Each bar's own session: Sunday's is the Friday before it.
    held = {t: (t - timedelta(days=2) if t.weekday() == SUNDAY else t).date() for t in times}
    inside = [t for t in times if held[t].month == month]
    assert [end[t] for t in inside] == list(range(len(inside), 0, -1))
    assert [start[t] for t in inside] == list(range(1, len(inside) + 1))


def test_a_month_that_ends_on_a_monday_or_a_tuesday_has_one_bar_with_a_count_of_two():
    # The two cases of #4811: no bar, and then two bars, had a count of 2.
    november = counts("month_end", pair_days(date(2026, 11, 23), date(2026, 11, 30)))
    assert [t.day for t, n in november.items() if n == 2] == [29]  # Friday 27's session
    march = counts("month_end", pair_days(date(2026, 3, 23), date(2026, 3, 31)))
    assert [t.day for t, n in march.items() if n == 2] == [30]


def test_all_days_keep_the_bar_s_own_date():
    sunday = datetime(2026, 11, 29, tzinfo=UTC)
    assert counts("month_end", [sunday], days="all") == {sunday: 2.0}
    assert counts("month_start", [sunday], days="all") == {sunday: 29.0}


def test_other_markets_and_hourly_bars_keep_their_date():
    sunday = datetime(2026, 11, 1, tzinfo=UTC)
    assert counts("month_start", [sunday], ticker="BTC") == {sunday: 0.0}
    evening = sunday.replace(hour=22)  # the pair's week opens, in the new month
    assert counts("month_start", [evening]) == {evening: 0.0}
    assert month_days(sunday.isoformat(), weekdays=True, end=False, pair=True) == 22.0  # Oct 30
    assert month_days(sunday.isoformat(), weekdays=True, end=False) == 0.0  # no pair by default


def test_a_session_moves_only_a_daily_bar_of_a_weekend():
    friday = datetime(2026, 10, 30, tzinfo=UTC)
    for ahead in range(3):  # Friday, Saturday and Sunday
        assert session(friday + timedelta(days=ahead)) == friday
    for other in (friday + timedelta(days=3), friday + timedelta(days=2, hours=1)):
        assert session(other) == other


def test_a_pair_is_a_ticker_of_the_fx_market():
    assert currency_pair(Bars([]), "EURUSD")
    assert not currency_pair(Bars([]), "BTC")
    assert not currency_pair(Bars([]), "unknown")
    assert not currency_pair(object(), "EURUSD")  # a reader without a registry


def back_to_first(times, now, back=0, ticker="EURUSD"):
    return first_offset(Context(Bars(times), (ticker,), P, ticker, now=now), back, 1)


def test_a_month_that_ends_on_a_friday_starts_its_block_on_the_sunday_bar():
    # July 2026 ends on Friday 31. Its session is in the bar dated Sunday 2 August.
    times = pair_days(date(2026, 7, 1), date(2026, 8, 4))
    now = datetime(2026, 8, 5, tzinfo=UTC)
    # The bars of 2, 3 and 4 August: the first acts on Monday 3, the month's first weekday.
    assert [back_to_first(times, now, back) for back in (0, 1, 2)] == [2, 1, 0]
    # Thursday 30 July acts on Friday's session, so it is still in July's block.
    assert back_to_first(times, now, 3) == len(times) - 4
    # Crypto trades on Sunday 2 August, so there the same dates start August's block earlier.
    assert back_to_first(times, now, 3, "BTC") == 0


@pytest.mark.parametrize("now", [
    datetime(2026, 7, 31, tzinfo=UTC),
    datetime(2026, 8, 1, 9, 7, tzinfo=UTC),  # a tick at the weekend, some minutes after the hour
    datetime(2026, 8, 2, tzinfo=UTC),
])  # fmt: skip
def test_the_newest_bar_acts_on_friday_s_session_all_weekend(now):
    times = pair_days(date(2026, 7, 1), date(2026, 7, 30))
    assert back_to_first(times, now) == len(times) - 1
    assert back_to_first(times, now + timedelta(days=3)) == 0


def test_an_hourly_pair_starts_its_block_on_sunday_evening():
    # Friday 31 July 20:00, then Sunday 2 August 22:00 to Monday 00:00.
    sunday = datetime(2026, 8, 2, 22, tzinfo=UTC)
    friday = datetime(2026, 7, 31, 20, tzinfo=UTC)
    times = [friday, *(sunday + timedelta(hours=k) for k in (0, 1, 2))]
    assert back_to_first(times, sunday + timedelta(hours=3)) == 3  # the Friday bar acts on Sunday


def test_a_pair_s_only_bar_starts_its_block():
    thursday = datetime(2026, 7, 30, tzinfo=UTC)
    assert back_to_first([thursday], thursday + timedelta(days=3, hours=9)) == 0


def test_an_hourly_pair_read_on_sunday_evening_acts_in_the_new_month():
    # The newest bar is Friday 31 July 20:00. It isn't a daily bar, so now keeps its hour, and
    # Sunday 2 August 22:00 isn't Friday's session.
    friday = datetime(2026, 7, 31, 20, tzinfo=UTC)
    times = [friday - timedelta(hours=1), friday]
    assert back_to_first(times, datetime(2026, 8, 2, 22, tzinfo=UTC)) == 0
    assert back_to_first(times, friday + timedelta(hours=1)) == 1
