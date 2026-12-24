"""Daily bars from different markets, lined up by trading date (#846)."""

from datetime import UTC, date, datetime, timedelta

from open_familyoffice.data.markets.align import DAILY, by_day, carry, daily, trading_date
from open_familyoffice.evaluation.harness import market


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
    days = [at("2024-01-02T05:00"), at("2024-01-03T05:00"), at("2024-01-04T05:00")]
    assert got == {"SPY": dict(zip(days, [1.0, 2.0, 3.0], strict=True)),
                   "EURUSD": dict(zip(days[:2], [10.0, 20.0], strict=True)),
                   "BTC": dict(zip(days, [100.0, 200.0, 300.0], strict=True))}  # fmt: skip
    # Each ticker keeps its own dates (#854): EURUSD has no bar for the 4th, and the others do.


def test_carry_fills_the_gaps_in_a_span_and_nothing_outside_it():
    t = [at("2024-01-01T00:00") + i * timedelta(days=1) for i in range(6)]
    coin = {s: float(i) for i, s in enumerate(t)}  # every day
    stock = {t[1]: 10.0, t[2]: 11.0, t[4]: 12.0}  # a gap on day 3, listed on day 1, gone day 5
    times, closes = carry({"COIN": coin, "STOCK": stock})
    assert times == t
    assert closes["COIN"] == coin
    assert closes["STOCK"] == {t[1]: 10.0, t[2]: 11.0, t[3]: 11.0, t[4]: 12.0}
    assert carry({"A": {}, "B": {t[0]: 1.0}}) == ([t[0]], {"A": {}, "B": {t[0]: 1.0}})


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


def test_an_empty_ticker_does_not_turn_off_alignment_by_day():
    # #1096: one failed pull (empty bars) must not disable trading-date alignment for the rest.
    spy = {at("2024-01-02T05:00"): 1.0, at("2024-01-03T05:00"): 2.0}
    fx = {at("2024-01-02T00:00"): 10.0, at("2024-01-03T00:00"): 20.0}
    got = by_day({"SPY": spy, "EURUSD": fx, "TLT": {}})
    days = [at("2024-01-02T05:00"), at("2024-01-03T05:00")]
    assert got == {
        "SPY": {days[0]: 1.0, days[1]: 2.0},
        "EURUSD": {days[0]: 10.0, days[1]: 20.0},
        "TLT": {},
    }
    assert by_day({"A": {}, "B": {}}) == {"A": {}, "B": {}}
    hourly = {at("2024-01-02T14:30") + i * timedelta(hours=1): float(i) for i in range(3)}
    assert by_day({"H": hourly, "EMPTY": {}}) == {"H": hourly, "EMPTY": {}}
