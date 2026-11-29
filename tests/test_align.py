"""Daily bars from different markets, lined up by trading date (#846)."""

from datetime import UTC, date, datetime, timedelta

from open_familyoffice.align import DAILY, by_day, daily, trading_date
from open_familyoffice.harness import market


def at(text):
    return datetime.fromisoformat(text).replace(tzinfo=UTC)


def test_each_market_s_stamp_falls_on_its_trading_date():
    for stamp in ("2024-01-02T05:00", "2024-07-02T04:00", "2024-01-01T23:00", "2024-01-02T00:00"):
        assert trading_date(at(stamp)) in (date(2024, 1, 2), date(2024, 7, 2))
    assert trading_date(at("2024-01-01T23:00")) == date(2024, 1, 2)  # London's midnight
    assert trading_date(at("2024-01-02T11:59")) == date(2024, 1, 2)
    assert trading_date(at("2024-01-02T12:00")) == date(2024, 1, 3)


def test_bars_are_daily_from_a_median_gap_of_twenty_hours():
    day = [at("2024-01-02T05:00") + i * timedelta(days=1) for i in range(5)]
    hour = [at("2024-01-02T14:30") + i * timedelta(hours=1) for i in range(5)]
    assert daily(day) and not daily(hour)
    assert daily([day[0], day[0] + DAILY]) and not daily([day[0], day[0] + DAILY / 2])
    assert not daily(day[:1]) and not daily([])


def test_three_markets_share_each_date_at_the_latest_stamp():
    spy = {at("2024-01-02T05:00"): 1.0, at("2024-01-03T05:00"): 2.0, at("2024-01-04T05:00"): 3.0}
    fx = {at("2024-01-01T23:00"): 10.0, at("2024-01-02T23:00"): 20.0}  # no bar for the 4th
    coin = {at("2024-01-02T00:00"): 100.0, at("2024-01-03T00:00"): 200.0,
            at("2024-01-04T00:00"): 300.0}  # fmt: skip
    got = by_day({"SPY": spy, "EURUSD": fx, "BTC": coin})
    both = [at("2024-01-02T05:00"), at("2024-01-03T05:00")]  # SPY's stamps are the latest
    assert got == {"SPY": dict(zip(both, [1.0, 2.0], strict=True)),
                   "EURUSD": dict(zip(both, [10.0, 20.0], strict=True)),
                   "BTC": dict(zip(both, [100.0, 200.0], strict=True))}  # fmt: skip


def test_two_stamps_on_one_date_keep_the_later():
    days = [at("2024-01-02T05:00") + i * timedelta(days=1) for i in range(4)]
    a = {at("2024-01-02T00:00"): 1.0} | {t: 2.0 + i for i, t in enumerate(days)}
    b = {t: 9.0 for t in days}
    got = by_day({"A": a, "B": b})
    assert got["A"] == {t: 2.0 + i for i, t in enumerate(days)}  # 00:00's 1.0 is dropped


def test_hourly_bars_and_an_empty_market_are_left_as_they_are():
    hourly = {at("2024-01-02T14:30") + i * timedelta(hours=1): float(i) for i in range(3)}
    day = {at("2024-01-02T05:00") + i * timedelta(days=1): float(i) for i in range(3)}
    assert by_day({"A": hourly, "B": day}) == {"A": hourly, "B": day}
    assert by_day({}) == {}


def _lines(stamps, start):
    return [{"time": s, "seen_at": s, "values": {"Close": start + i}}
            for i, s in enumerate(stamps)]  # fmt: skip


def test_the_market_of_three_classes_has_shared_times():
    days = [date(2024, 1, d) for d in (2, 3, 4)]
    spy = _lines([f"{d}T05:00:00+00:00" for d in days], 100.0)
    fx = _lines([f"{d - timedelta(days=1)}T23:00:00+00:00" for d in days], 1.0)
    coin = _lines([f"{d}T00:00:00+00:00" for d in days], 40_000.0)
    m = market({"SPY": spy, "EURUSD": fx, "BTC": coin}, at("2024-02-01T00:00"))
    assert m.times == [at(f"{d}T05:00") for d in days]
    assert m.closes["EURUSD"][m.times[0]] == 1.0
