"""A provider's continuous futures series, back-adjusted at each roll of a stated rule (#2836)."""

# Reads data: units

import math
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.costs import futures
from open_familyoffice.costs.contracts import Contract, LastDay
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Market
from open_familyoffice.fees import rolls
from open_familyoffice.storage import futures_rolls
from open_familyoffice.storage.futures_rolls import (
    HOURLY_FLAT_TOL,
    HOURLY_RANGE_TOL,
    adjusted,
    hourly_on_contract,
    last_trading_day,
    roll_bars,
    session_date,
)
from open_familyoffice.units import Source

IBKR = VENUES["ibkr-us-futures"]
HOGS = Contract(400, ("G", "J"), "Yahoo's front month", "provider", "ratio",
                LastDay(0, "start", 3))  # fmt: skip


def _cost(*args):
    """The cost of the rolls in a period, over every fill."""
    return rolls.total(rolls.roll_fills(*args))


def _weekdays(first: date, last: date, hour: int = 5) -> list[datetime]:
    """Each weekday's daily stamp from ``first`` to ``last``."""
    days = (first + timedelta(days=i) for i in range((last - first).days + 1))
    return [datetime(d.year, d.month, d.day, hour, tzinfo=UTC) for d in days if d.weekday() < 5]


def _line(t: datetime, close: float, opened: float | None = None, seen: str | None = None) -> dict:
    values = {"Open": close if opened is None else opened, "High": close, "Low": close,
              "Close": close, "Adj Close": close, "Volume": 10.0}  # fmt: skip
    return {"time": t.isoformat(), "values": values, "seen_at": seen or t.isoformat()}


def test_the_session_date_of_a_daily_and_an_hourly_bar():
    # A CME session opens on the evening before its date, 22:00 or 23:00 UTC.
    assert session_date(datetime(2024, 3, 3, 22, tzinfo=UTC)) == date(2024, 3, 4)
    assert session_date(datetime(2024, 3, 3, 21, tzinfo=UTC)) == date(2024, 3, 3)
    assert session_date(datetime(2024, 3, 4, 5, tzinfo=UTC)) == date(2024, 3, 4)


@pytest.mark.parametrize(
    ("rule", "newest", "day"),
    [
        (LastDay(0, "start", 3), date(2024, 3, 5), date(2024, 3, 5)),  # the 3rd bar
        (LastDay(0, "start", 30), date(2024, 4, 5), None),  # not so many bars
        (LastDay(0, "end", 0), date(2024, 4, 1), date(2024, 3, 29)),  # the last bar
        (LastDay(0, "end", 2), date(2024, 4, 1), date(2024, 3, 27)),
        (LastDay(0, "end", 0), date(2024, 3, 31), None),  # the month isn't over
        (LastDay(0, 15, 0), date(2024, 3, 15), date(2024, 3, 15)),  # on the day itself
        (LastDay(0, 17, 0), date(2024, 3, 18), date(2024, 3, 15)),  # the 17th is a Sunday
        (LastDay(0, 25, 3), date(2024, 3, 26), date(2024, 3, 20)),  # CL: 3 bars before
        (LastDay(0, 24, 3), date(2024, 3, 26), date(2024, 3, 19)),  # 4 when the day is shut
        (LastDay(0, 15, 0), date(2024, 3, 14), None),  # bars to come could move it
        (LastDay(0, 31, 0), date(2024, 4, 1), date(2024, 3, 29)),  # a day past the month's end
        (LastDay(0, 1, 1), date(2024, 3, 5), None),  # no bar before the anchor's
        (LastDay(0, "third friday", 0), date(2024, 3, 15), date(2024, 3, 15)),
        (LastDay(0, "third wednesday", 2), date(2024, 3, 20), date(2024, 3, 18)),
        (LastDay(0, "first monday", 0), date(2024, 3, 4), date(2024, 3, 4)),
        (LastDay(0, "first monday", 0), date(2024, 3, 1), None),
    ],
)
def test_the_last_trading_day_of_each_kind_of_rule(rule, newest, day):
    days = [session_date(t) for t in _weekdays(date(2024, 3, 1), date(2024, 3, 31))]
    assert last_trading_day(rule, days, 2024, 3, newest) == day


def test_the_roll_bars_follow_the_contract_months_and_skip_the_first_month():
    times = _weekdays(date(2024, 1, 15), date(2024, 5, 10))
    # Feb (G) and Apr (J) are contract months. January is the series' first month.
    found = [times[i].date() for i in roll_bars(times, HOGS)]
    assert found == [date(2024, 2, 6), date(2024, 4, 4)]
    # February's day before falls in January, the series' first month, so only April's counts.
    before = replace(HOGS, last_trading_day=LastDay(-1, "end", 0))  # the month before
    assert [times[i].date() for i in roll_bars(times, before)] == [date(2024, 4, 1)]
    # A December contract's month before is November; January's is December, a year back.
    year = replace(HOGS, months=("F",), last_trading_day=LastDay(-1, "end", 0))
    span = _weekdays(date(2023, 11, 1), date(2024, 1, 10))
    assert [span[i].date() for i in roll_bars(span, year)] == [date(2024, 1, 1)]


def test_no_rule_no_bars_and_no_roll_past_the_newest_bar():
    times = _weekdays(date(2024, 1, 15), date(2024, 5, 10))
    assert roll_bars(times, replace(HOGS, last_trading_day=None)) == []
    assert roll_bars([], HOGS) == []
    # The last trading day is the newest bar, so the roll bar isn't there yet.
    cut = [t for t in times if t.date() <= date(2024, 2, 5)]
    assert roll_bars(cut, HOGS) == []


def test_an_hourly_roll_bar_is_the_first_bar_of_the_next_session():
    start = datetime(2024, 1, 30, 23, tzinfo=UTC)  # the session of 31 January opens
    times = [start + timedelta(hours=h) for h in range(24 * 9)]
    rule = replace(HOGS, last_trading_day=LastDay(0, "start", 2))
    # Sessions 1 and 2 February are the first two, so the 3 February session rolls.
    assert [times[i] for i in roll_bars(times, rule)] == [datetime(2024, 2, 2, 22, tzinfo=UTC)]


def test_the_adjustment_scales_each_bar_before_a_roll_by_its_gap():
    times = _weekdays(date(2024, 1, 29), date(2024, 2, 9))
    closes = [100.0, 101.0, 102.0, 103.0, 104.0, 105.0, 120.0, 121.0, 122.0, 123.0]
    lines = [_line(t, c) for t, c in zip(times, closes, strict=True)]
    k = [t.date() for t in times].index(date(2024, 2, 6))  # the roll bar
    lines[k] = _line(times[k], 120.0, opened=117.0)  # the gap: 117 over 105
    lines.append(_line(times[1], 999.0, seen="2024-02-20T00:00:00+00:00"))  # a revision
    out = adjusted(lines, HOGS)
    gap = 117.0 / 105.0
    assert [o["values"]["Close"] for o in out[:k]] == pytest.approx([c * gap for c in closes[:k]])
    assert out[0]["values"]["Open"] == pytest.approx(100.0 * gap)
    assert out[0]["values"]["Volume"] == 10.0  # only prices scale
    assert out[k]["values"] == lines[k]["values"]  # the roll bar keeps its open to close
    assert out[-1]["values"]["Close"] == pytest.approx(999.0 * gap)
    assert out[-1]["seen_at"] == lines[-1]["seen_at"] and out[-1]["time"] == lines[-1]["time"]
    assert [o["contract"] for o in out] == [0] * k + [1] * (len(times) - k) + [0]
    # Adjusting twice changes nothing: the lines say that they are adjusted.
    again = adjusted(out, HOGS)
    assert [a["values"]["Close"] for a in again] == pytest.approx(
        [o["values"]["Close"] for o in out]
    )


def test_two_rolls_compound_and_a_bad_gap_scales_nothing():
    times = _weekdays(date(2024, 1, 29), date(2024, 4, 10))
    lines = [_line(t, 100.0) for t in times]
    feb = [t.date() for t in times].index(date(2024, 2, 6))
    apr = [t.date() for t in times].index(date(2024, 4, 4))
    lines[feb] = _line(times[feb], 100.0, opened=110.0)
    lines[apr] = _line(times[apr], 100.0, opened=80.0)
    out = adjusted(lines, HOGS)
    assert out[0]["values"]["Close"] == pytest.approx(100.0 * 1.1 * 0.8)
    assert out[feb]["values"]["Close"] == pytest.approx(100.0 * 0.8)
    assert out[apr]["values"]["Close"] == 100.0
    for bad in (0.0, -5.0, None):
        lines[apr] = _line(times[apr], 100.0, opened=80.0)
        lines[apr]["values"]["Open"] = bad
        lines[feb] = _line(times[feb], 100.0)  # no gap in February either
        assert [o["values"] for o in adjusted(lines, HOGS)] == [x["values"] for x in lines]
    lines[apr - 1] = _line(times[apr - 1], 0.0)  # the last close isn't above 0
    lines[apr] = _line(times[apr], 100.0, opened=80.0)
    assert [o["values"] for o in adjusted(lines, HOGS)] == [x["values"] for x in lines]
    lines[feb] = _line(times[feb], 100.0, opened=0.0)  # no roll has a gap: the lines themselves
    assert adjusted(lines, HOGS) == lines


def test_adjusted_records_touches_only_a_ratio_future_with_a_rule():
    times = _weekdays(date(2024, 1, 29), date(2024, 2, 9))
    lines = [_line(t, 100.0) for t in times]
    k = [t.date() for t in times].index(date(2024, 2, 6))
    lines[k] = _line(times[k], 100.0, opened=110.0)

    class Ticker:
        def __init__(self, contract, sources, hourly=None):
            self.contract, self.sources, self.hourly = contract, sources, hourly

    daily, hourly = Source("prices", "HE=F"), Source("bars", "HE=F")
    other, flat = Source("prices", "ZZ=F"), Source("prices", "SPY")
    reg = type("R", (), {})()
    reg.tickers = {
        "HE": Ticker(HOGS, (daily,), hourly),
        "ZZ": Ticker(replace(HOGS, adjustment="none", last_trading_day=None), (other,)),
        "SPY": Ticker(None, (flat,)),
        "LE": Ticker(HOGS, (Source("prices", "LE=F"),)),  # no lines: nothing to adjust
    }
    records = {daily: lines, hourly: lines, other: lines, flat: lines}
    out = futures_rolls.adjusted_records(reg, records)
    assert out[daily][0]["values"]["Close"] == pytest.approx(110.0)
    assert out[hourly][0]["values"]["Close"] == pytest.approx(110.0)
    assert out[other] is lines and out[flat] is lines
    assert set(out) == set(records)
    assert records[daily][0]["values"]["Close"] == 100.0  # the stored lines stay as they were


def test_a_stated_rule_charges_each_roll_on_its_own_bar():
    times = _weekdays(date(2024, 1, 29), date(2024, 4, 10))
    closes = {t: 100.0 for t in times}
    m = Market(times, {"HE": closes}, {}, {"HE": {}})
    feb = datetime(2024, 2, 6, 5, tzinfo=UTC)
    own = [times[i] for i in roll_bars(times, HOGS)]
    assert own == [feb, datetime(2024, 4, 4, 5, tzinfo=UTC)]
    priced = futures.priced(m, {"HE": HOGS}, {"HE": own})
    assert priced.roll_bars == {"HE": own}
    assert "HE" not in priced.rolls  # not the estimate as well
    # Without its own bars, a future falls back on the estimated days.
    assert (
        futures.priced(m, {"HE": HOGS}).rolls["HE"]
        and not futures.priced(m, {"HE": HOGS}).roll_bars
    )
    k = times.index(feb)
    two = 2 * futures.fill(IBKR, 100.0, 800.0, 0.0, 400.0)
    assert _cost(IBKR, {"HE": 800.0}, priced, times[k - 1], feb) == two
    assert _cost(IBKR, {"HE": -800.0}, priced, times[k - 1], feb) == two
    assert _cost(IBKR, {"HE": 800.0}, priced, times[k - 2], times[k - 1]) == 0.0
    assert _cost(IBKR, {"HE": 800.0}, priced, feb, times[k + 1]) == 0.0
    assert _cost(IBKR, {"HE": 0.0}, priced, times[k - 1], feb) == 0.0
    # A period that spans the roll bar, over another market's carried days, still pays it.
    assert _cost(IBKR, {"HE": 800.0}, priced, times[k - 1], times[k + 1]) == two
    # Two futures that roll on the same bar each pay their own roll.
    pair = Market(times, {"HE": closes, "H2": closes}, {}, {"HE": {}, "H2": {}})
    both = futures.priced(pair, {"HE": HOGS, "H2": HOGS}, {"HE": own, "H2": own})
    held = {"HE": 800.0, "H2": 800.0}
    assert _cost(IBKR, held, both, times[k - 1], feb) == pytest.approx(2 * two)
    # After the last roll there is none to pay.
    assert _cost(IBKR, {"HE": 800.0}, priced, times[-2], times[-1]) == 0.0
    # No close at the period's start: nothing is priced, so nothing is charged.
    gone = replace(priced, closes={"HE": {t: c for t, c in closes.items() if t != times[k - 1]}})
    assert _cost(IBKR, {"HE": 800.0}, gone, times[k - 1], feb) == 0.0


def test_a_backtest_and_the_tick_read_a_future_adjusted_and_find_its_own_rolls(tmp_path):
    from open_familyoffice import strategies, tick_reads, units
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.store import Bar, Store

    reg = units.load()
    unit = reg.strategies["hog-corn-ratio-low"]
    hogs = reg.tickers["HE"].sources[0]
    times = _weekdays(date(2024, 1, 29), date(2024, 2, 16))
    k = [t.date() for t in times].index(date(2024, 2, 15))  # the bar after the 10th
    bars = [Bar(t.isoformat(), {"Open": 100.0, "Close": 100.0}) for t in times]
    bars[k] = Bar(times[k].isoformat(), {"Open": 90.0, "Close": 91.0})
    store = Store(tmp_path)
    store.record(hogs, bars, datetime(2024, 3, 1, tzinfo=UTC))
    found = strategies.records(reg, store, [unit])[hogs]
    assert [line["values"]["Close"] for line in found][k - 1 : k + 1] == pytest.approx([90.0, 91.0])
    at = datetime(2024, 3, 1, tzinfo=UTC)
    read = tick_reads.data_at(reg, store, unit, at).ticker("HE")
    assert read[0].values["Close"] == pytest.approx(90.0) and read[k].values["Close"] == 91.0
    closes = tick_reads.portfolio_closes(reg, store, ["HE"], at, DAILY)["HE"]
    assert closes[0] == pytest.approx(90.0) and closes[k] == 91.0
    # SPY is no future, and ZC has no lines here.
    own = futures_rolls.own_rolls(reg, {hogs: found}, ["HE", "SPY", "ZC"])
    assert own == {"HE": [times[k]]}
    raw = futures_rolls.own_rolls(reg, {hogs: store.records(hogs)}, ["HE"])
    assert raw == own  # from the stored lines too
    no_rule = replace(reg.tickers["HE"], contract=replace(reg.tickers["HE"].contract,
                                                          last_trading_day=None))  # fmt: skip
    bare = replace(reg, tickers={**reg.tickers, "HE": no_rule})
    assert futures_rolls.own_rolls(bare, {hogs: found}, ["HE"]) == {}


def test_a_sunday_bar_in_the_store_does_not_move_a_roll(tmp_path):
    # The check of #3275: NYMEX's last trading day of CL's February contract is 2027-01-20.
    from open_familyoffice import units
    from open_familyoffice.store.store import Bar, Store

    reg = units.load()
    crude, source = reg.tickers["CL"], reg.tickers["CL"].sources[0]

    def rolls(times):
        return [times[i].date() for i in roll_bars(times, crude.contract)]

    weekdays = _weekdays(date(2026, 12, 1), date(2027, 2, 2))
    sunday = datetime(2027, 1, 24, 5, tzinfo=UTC)  # in the three sessions before the 25th
    stamped = sorted([*weekdays, sunday])
    assert rolls(weekdays) == [date(2027, 1, 21)]
    assert rolls(stamped) == [date(2027, 1, 22)]  # a Sunday bar counted as a session
    store = Store(tmp_path)
    store.record(source, [Bar(t.isoformat(), {"Close": 70.0}) for t in stamped],
                 datetime(2027, 2, 3, tzinfo=UTC))  # fmt: skip
    own = futures_rolls.own_rolls(reg, {source: store.records(source)}, ["CL"])
    assert [t.date() for t in own["CL"]] == [date(2027, 1, 21)]


def _bar_line(
    t: datetime, opened: float, high: float, low: float, close: float, seen: str | None = None
) -> dict:
    values = {"Open": opened, "High": high, "Low": low, "Close": close, "Adj Close": close}
    return {"time": t.isoformat(), "values": values, "seen_at": seen or t.isoformat()}


def test_hourly_on_contract_drops_off_contract_bars_and_keeps_clean_ones():
    d1 = datetime(2026, 7, 13, 4, tzinfo=UTC)
    d2 = datetime(2026, 7, 14, 4, tzinfo=UTC)  # flat daily bar (Low == High)
    d3 = datetime(2026, 7, 15, 4, tzinfo=UTC)  # non-positive Low
    d4 = datetime(2026, 7, 17, 4, tzinfo=UTC)  # sub-dollar daily bar
    d5 = datetime(2026, 7, 18, 4, tzinfo=UTC)  # zero High
    d6 = datetime(2026, 7, 19, 4, tzinfo=UTC)  # missing High
    daily = [
        _bar_line(d1, 100.0, 102.0, 98.0, 100.0),
        # Older revision on d1 replaced by newer revision below (Low=99, High=101).
        _bar_line(d1, 100.0, 101.0, 99.0, 100.0, seen="2026-07-13T12:00:00+00:00"),
        _bar_line(d2, 100.0, 100.0, 100.0, 100.0),
        _bar_line(d3, 0.0, 100.0, 0.0, 100.0),
        _bar_line(d4, 0.5, 0.5, 0.5, 0.5),
        _bar_line(d5, 100.0, 0.0, 100.0, 100.0),
        {"time": d6.isoformat(), "values": {"Low": 100.0, "High": None}},
    ]
    h_in = _bar_line(datetime(2026, 7, 13, 14, tzinfo=UTC), 99.5, 100.5, 99.0, 100.0)
    h_near_low = _bar_line(datetime(2026, 7, 13, 15, tzinfo=UTC), 97.0, 99.0, 97.0, 98.0)  # <3%
    h_far_low = _bar_line(datetime(2026, 7, 13, 16, tzinfo=UTC), 99.5, 99.5, 85.0, 85.0)  # intrabar
    h_far_high = _bar_line(datetime(2026, 7, 13, 17, tzinfo=UTC), 105.0, 106.0, 105.0, 105.5)  # >3%
    h_flat_ok = _bar_line(datetime(2026, 7, 14, 14, tzinfo=UTC), 104.0, 104.0, 104.0, 104.0)  # 3.9%
    h_flat_bad = _bar_line(datetime(2026, 7, 14, 15, tzinfo=UTC), 106.0, 106.0, 106.0, 106.0)  # >5%
    h_bad_daily = _bar_line(datetime(2026, 7, 15, 14, tzinfo=UTC), 150.0, 150.0, 150.0, 150.0)
    h_no_daily = _bar_line(datetime(2026, 7, 16, 14, tzinfo=UTC), 50.0, 50.0, 50.0, 50.0)
    h_sub_bad = _bar_line(datetime(2026, 7, 17, 14, tzinfo=UTC), 0.8, 0.8, 0.8, 0.8)  # >5% from 0.5
    h_zero_hi = _bar_line(datetime(2026, 7, 18, 14, tzinfo=UTC), 50.0, 50.0, 50.0, 50.0)
    h_none_hi = _bar_line(datetime(2026, 7, 19, 14, tzinfo=UTC), 50.0, 50.0, 50.0, 50.0)
    h_empty = {"time": datetime(2026, 7, 13, 18, tzinfo=UTC).isoformat(),
               "values": {"Open": None, "High": 0.0, "Low": None, "Close": None}}  # fmt: skip

    assert HOURLY_RANGE_TOL == 0.03 and HOURLY_FLAT_TOL == 0.05
    kept = hourly_on_contract(
        [
            h_in,
            h_near_low,
            h_far_low,
            h_far_high,
            h_flat_ok,
            h_flat_bad,
            h_bad_daily,
            h_no_daily,
            h_sub_bad,
            h_zero_hi,
            h_none_hi,
            h_empty,
        ],
        daily,
    )
    assert kept == [
        h_in,
        h_near_low,
        h_flat_ok,
        h_bad_daily,
        h_no_daily,
        h_zero_hi,
        h_none_hi,
        h_empty,
    ]


def test_adjusted_hourly_aligns_rolls_to_daily_even_when_pre_roll_sessions_drop():
    # Daily bars span Jan 29 to Apr 10; HOGS rolls on Feb 6 and Apr 4 (3rd session of Feb/Apr).
    dtimes = _weekdays(date(2024, 1, 29), date(2024, 4, 10))
    daily = [_bar_line(t, 100.0, 101.0, 99.0, 100.0) for t in dtimes]
    # Hourly bars span Jan 31 (clean), Feb 1-5 (off-contract), and the Feb 6 and Apr 4 rolls.
    feb6_idx = [t.date() for t in dtimes].index(date(2024, 2, 6))
    apr4_idx = [t.date() for t in dtimes].index(date(2024, 4, 4))
    for i in range(feb6_idx, apr4_idx):
        daily[i] = _bar_line(dtimes[i], 110.0, 111.0, 109.0, 110.0)
    for i in range(apr4_idx, len(dtimes)):
        daily[i] = _bar_line(dtimes[i], 80.0, 81.0, 79.0, 80.0)

    hourly = [
        _bar_line(datetime(2024, 1, 31, 14, tzinfo=UTC), 100.0, 100.5, 99.5, 100.0),
        # All Feb 1-5 hourly bars sit on the wrong contract (120 vs daily 100), so all drop.
        _bar_line(datetime(2024, 2, 1, 14, tzinfo=UTC), 120.0, 120.5, 119.5, 120.0),
        _bar_line(datetime(2024, 2, 2, 14, tzinfo=UTC), 120.0, 120.5, 119.5, 120.0),
        _bar_line(datetime(2024, 2, 5, 14, tzinfo=UTC), 120.0, 120.5, 119.5, 120.0),
        _bar_line(datetime(2024, 2, 6, 14, tzinfo=UTC), 110.0, 110.5, 109.5, 110.0),
        _bar_line(datetime(2024, 4, 4, 14, tzinfo=UTC), 80.0, 80.5, 79.5, 80.0),
    ]
    out = adjusted(hourly, HOGS, daily=daily)
    assert len(out) == 3  # the three off-contract bars dropped
    # Both rolls (110/100 and 80/110) fire through daily roll sessions -> Jan 31 scales to 80.
    assert [line["values"]["Close"] for line in out] == pytest.approx([80.0, 80.0, 80.0])

    # When two daily rolls land before the same hourly bar, deduplication scales once.
    sparse = [
        _bar_line(datetime(2024, 1, 31, 14, tzinfo=UTC), 100.0, 100.5, 99.5, 100.0),
        _bar_line(datetime(2024, 4, 4, 14, tzinfo=UTC), 80.0, 80.5, 79.5, 80.0),
    ]
    dedup = adjusted(sparse, HOGS, daily=daily)
    assert [line["values"]["Close"] for line in dedup] == pytest.approx([80.0, 80.0])

    # A roll session on or before the first hourly bar (index 0) or past the last is skipped.
    late_only = [
        _bar_line(datetime(2024, 4, 4, 14, tzinfo=UTC), 79.5, 81.0, 79.5, 81.0),
        _bar_line(datetime(2024, 4, 5, 14, tzinfo=UTC), 80.0, 81.0, 79.5, 80.5),
    ]
    assert (
        futures_rolls._roll_indices(
            [datetime.fromisoformat(line["time"]) for line in late_only], HOGS, daily
        )
        == []
    )
    assert adjusted(late_only, HOGS, daily=daily) == late_only
    early_only = [_bar_line(datetime(2024, 1, 31, 14, tzinfo=UTC), 100.0, 100.5, 99.5, 100.0)]
    assert adjusted(early_only, HOGS, daily=daily) == early_only


def test_hourly_future_backtest_and_tick_reads_use_daily_series_to_filter_and_roll(tmp_path):
    from open_familyoffice import strategies, tick_reads, units
    from open_familyoffice.schedule import DAILY, HOURLY
    from open_familyoffice.store.store import Bar, Store

    reg = units.load()
    unit = reg.strategies["softs-hogs-intraday-momentum"]
    hogs = reg.tickers["HE"].sources[0]
    # harness_series includes HE's daily source for an hourly futures strategy, not a daily one.
    assert hogs in strategies.harness_series(reg, unit)
    assert hogs not in strategies.harness_series(reg, reg.strategies["hog-corn-ratio-low"])

    dtimes = _weekdays(date(2024, 1, 29), date(2024, 2, 16))
    k = [t.date() for t in dtimes].index(date(2024, 2, 15))  # the bar after the 10th session
    dbars = [Bar(t.isoformat(), {"Open": 100.0, "High": 101.0, "Low": 99.0, "Close": 100.0})
             for t in dtimes]  # fmt: skip
    for i in range(k, len(dtimes)):
        dbars[i] = Bar(dtimes[i].isoformat(),
                       {"Open": 90.0, "High": 91.0, "Low": 89.0, "Close": 90.0})  # fmt: skip
    hbars = [
        Bar(
            datetime(2024, 2, 14, 14, tzinfo=UTC).isoformat(),
            {"Open": 100.0, "High": 100.5, "Low": 99.5, "Close": 100.0},
        ),
        Bar(
            datetime(2024, 2, 14, 15, tzinfo=UTC).isoformat(),
            {"Open": 120.0, "High": 120.5, "Low": 119.5, "Close": 120.0},
        ),  # off-contract
        Bar(
            datetime(2024, 2, 15, 14, tzinfo=UTC).isoformat(),
            {"Open": 90.0, "High": 90.5, "Low": 89.5, "Close": 90.0},
        ),
        Bar(
            datetime(2024, 2, 16, 14, tzinfo=UTC).isoformat(),
            {"Open": 90.0, "High": 90.5, "Low": 89.5, "Close": 90.0},
        ),
    ]
    store = Store(tmp_path)
    seen = datetime(2024, 3, 1, tzinfo=UTC)
    store.record(hogs, dbars, seen, DAILY)
    store.record(hogs, hbars, seen, HOURLY)

    found = strategies.records(reg, store, [unit])[hogs]
    assert len(found) == 3  # off-contract 15:00 bar dropped
    assert [line["values"]["Close"] for line in found] == pytest.approx([90.0, 90.0, 90.0])

    read = tick_reads.data_at(reg, store, unit, seen).ticker("HE")
    assert len(read) == 3 and [b.values["Close"] for b in read] == pytest.approx([90.0, 90.0, 90.0])

    closes = tick_reads.portfolio_closes(reg, store, ["HE"], seen, HOURLY)["HE"]
    assert closes == pytest.approx([90.0, 90.0, 90.0])


FEB = [t.date() for t in _weekdays(date(2024, 1, 29), date(2024, 2, 16))].index(date(2024, 2, 6))


def _jumps(moves: dict[int, tuple[float, float]], hour: int = 5) -> list[dict]:
    """Three weeks of bars at 100, whose stated roll is bar FEB.

    ``moves`` gives a bar's open and close over the last close. Each later close stays there.
    """
    lines, last = [], 100.0
    for i, t in enumerate(_weekdays(date(2024, 1, 29), date(2024, 2, 16), hour)):
        opened, closed = moves.get(i, (1.0, 1.0))
        lines.append(_line(t, last * closed, opened=last * opened))
        last *= closed
    return lines


def _rolls(lines: list[dict], contract: Contract = HOGS) -> list[int]:
    newest = {datetime.fromisoformat(x["time"]): x["values"] for x in lines}
    return futures_rolls.rolls(newest, contract)


@pytest.mark.parametrize(
    ("moves", "bar"),
    [
        ({}, 0),  # no jump: the stated bar
        ({-1: (1.12, 1.12)}, -1),
        ({1: (1.12, 1.11)}, 1),
        ({-2: (0.85, 0.86)}, -2),  # a fall counts as a rise does
        ({2: (1.12, 1.12)}, 2),
        ({3: (1.12, 1.12)}, 0),  # too far away
        ({-3: (1.12, 1.12)}, 0),
        ({1: (1.049, 1.2)}, 0),  # the open is not above the least jump
        ({1: (1.2, 1.049)}, 0),  # a false open: the close comes back
        ({1: (1.2, 0.9)}, 0),  # the close goes the other way
        ({1: (1.051, 1.051)}, 1),
        ({0: (1.02, 1.0), 1: (1.10, 1.10)}, 0),  # under five times the stated gap
        ({0: (1.02, 1.0), 1: (1.11, 1.11)}, 1),  # over five times
        ({0: (0.98, 1.0), 1: (1.10, 1.10)}, 0),  # the stated gap's size counts, not its sign
        ({-1: (1.12, 1.12), 1: (1.15, 1.15)}, 1),  # the larger of two
        ({-1: (1.15, 1.15), 1: (1.12, 1.12)}, -1),
    ],
)
def test_a_roll_moves_only_to_a_near_far_larger_jump_that_lasts(moves, bar):
    lines = _jumps({FEB + k: v for k, v in moves.items()})
    assert _rolls(lines) == [FEB + bar]


def test_a_roll_moves_on_sub_dollar_prices_and_ignores_non_positive_prices():
    # Sub-dollar prices (such as sugar or heating oil) still move when the jump exceeds 5%.
    lines, last = [], 0.5
    for i, t in enumerate(_weekdays(date(2024, 1, 29), date(2024, 2, 16), 5)):
        factor = 1.2 if i == FEB + 1 else 1.0
        lines.append(_line(t, last * factor, opened=last * factor))
        last *= factor
    assert _rolls(lines) == [FEB + 1]
    assert futures_rolls._log_move(0.6, 0.5) == pytest.approx(math.log(1.2))
    assert futures_rolls._log_move(0.0, 0.5) == 0.0
    assert futures_rolls._log_move(0.5, 0.0) == 0.0
    assert futures_rolls._log_move(-0.5, 0.5) == 0.0
    assert futures_rolls._log_move(None, 0.5) == 0.0


def test_a_roll_does_not_move_past_the_series_ends():
    first = replace(HOGS, last_trading_day=LastDay(0, "start", 1))
    times = _weekdays(date(2024, 1, 31), date(2024, 2, 2))  # the roll is on the last of 3 bars
    lines = [_line(t, 100.0) for t in times]
    assert _rolls(lines, first) == [2]
    lines[0] = _line(times[0], 100.0, opened=150.0)  # the first bar has no close before it
    assert _rolls(lines, first) == [2]
    lines[1:] = [_line(t, 120.0) for t in times[1:]]
    assert _rolls(lines, first) == [1]


def test_a_rule_that_does_not_move_and_an_hourly_series_keep_the_stated_rolls():
    lines = _jumps({FEB + 1: (1.12, 1.12)})
    assert _rolls(lines) == [FEB + 1]
    still = replace(HOGS, last_trading_day=replace(HOGS.last_trading_day, moves=False))
    assert _rolls(lines, still) == [FEB]
    # One session with two bars makes the series hourly.
    second = _line(datetime.fromisoformat(lines[0]["time"]) + timedelta(hours=1), 100.0)
    assert _rolls([*lines, second]) == [FEB + 1]
    assert _rolls([*lines, second], still) == [FEB + 1]


def test_a_moved_roll_leaves_no_jump_and_is_charged_on_its_new_bar():
    lines = _jumps({FEB: (1.004, 1.0), FEB + 1: (1.12, 1.12)})
    out = adjusted(lines, HOGS)
    closes = [o["values"]["Close"] for o in out]
    assert closes == pytest.approx([112.0] * len(lines))  # the jump is gone
    assert out[FEB]["values"]["Open"] == pytest.approx(112.0 * 1.004)  # the night's move stays
    assert [o["contract"] for o in out] == [0] * (FEB + 1) + [1] * (len(lines) - FEB - 1)
    assert adjusted(out, HOGS) == out
    source = Source("prices", "HE=F")

    class Ticker:
        contract = HOGS

        def price_in(self, series):
            return source

    reg = type("R", (), {"tickers": {"HE": Ticker()}})()
    moved = datetime.fromisoformat(lines[FEB + 1]["time"])
    for found in (lines, out):
        assert futures_rolls.own_rolls(reg, {source: found}, ["HE"]) == {"HE": [moved]}
    # The roll bar was dropped after the adjustment, as a bad print is: the next bar rolls.
    after = datetime.fromisoformat(lines[FEB + 2]["time"])
    assert futures_rolls.own_rolls(reg, {source: out[: FEB + 1] + out[FEB + 2 :]}, ["HE"]) == {
        "HE": [after]
    }


def test_the_futures_whose_rolls_can_move_in_a_strategy_s_bars():
    from open_familyoffice import units
    from open_familyoffice.costs.contracts import moving_rolls, reads_future

    reg = units.load()
    hogs = reg.strategies["hog-corn-ratio-low"]
    assert moving_rolls(reg, hogs) == ("HE", "ZC")
    assert moving_rolls(reg, replace(hogs, horizon="hourly")) == ()
    crude = replace(hogs, tickers=("CL",), reads=(), datasets=())
    assert moving_rolls(reg, crude) == () and reads_future(reg, crude)
    assert moving_rolls(reg, replace(crude, tickers=("SPY",))) == ()
