"""NYSE's calendar and the events that follow from its rules (#1394)."""

from datetime import UTC, date, datetime, time, timedelta

import pytest

from open_familyoffice.data.macro import fomc, nyse_calendar
from open_familyoffice.data.macro import market_calendar as mc
from open_familyoffice.data.macro.fomc import NONE_KNOWN
from open_familyoffice.data.macro.market_calendar import ET, Calendar
from open_familyoffice.data.markets import fetchers
from open_familyoffice.store.store import KNOWN

NOW = datetime(2026, 12, 3, 12, tzinfo=UTC)


def _et(day: date, at: time = time(0)) -> datetime:
    return datetime.combine(day, at, tzinfo=ET)


def _utc(day: date, at: time = time(0)) -> str:
    return _et(day, at).astimezone(UTC).isoformat()


# A small calendar for 2025 and 2026. Good Friday 2025 is the third Friday of April, so the
# expiry moves to Thursday. 9 January 2025 is an ad hoc closure. Juneteenth's rule starts in
# 2025 here, so its first day is known only from 1 January 2025. 31 October 2025 is an ad hoc
# closure on a month's last weekday, so October's end moves to Thursday 30 October.
CAL = Calendar(
    end=date(2026, 12, 31),
    closed={
        date(2025, 1, 1): "New Year's Day", date(2025, 1, 9): None,
        date(2025, 4, 18): "Good Friday", date(2025, 6, 19): "Juneteenth",
        date(2025, 10, 31): None, date(2025, 12, 25): "Christmas",
        date(2026, 1, 1): "New Year's Day", date(2026, 6, 19): "Juneteenth",
        date(2026, 12, 25): "Christmas",
    },
    early={
        date(2025, 7, 3): (time(13), "Before Independence Day"),
        date(2025, 12, 24): (time(13), "Christmas Eve"),
        date(2026, 1, 30): (time(13), None),
    },
)  # fmt: skip


# --- the rules of when a day is known -------------------------------------------------------


def test_first_years_skip_ad_hoc_days():
    assert mc.first_years(CAL.closed) == {"New Year's Day": 2025, "Good Friday": 2025,
                                          "Juneteenth": 2025, "Christmas": 2025}  # fmt: skip


def test_a_rule_s_day_is_known_from_1_january_of_the_year_before_or_of_its_first_year():
    assert mc.rule_known(date(2026, 6, 19)) == _et(date(2025, 1, 1))
    assert mc.rule_known(date(2026, 6, 19), 2026) == _et(date(2026, 1, 1))
    first = mc.first_years(CAL.closed)
    assert mc.known(date(2025, 6, 19), "Juneteenth", first) == _et(date(2025, 1, 1))
    assert mc.known(date(2026, 6, 19), "Juneteenth", first) == _et(date(2025, 1, 1))


def test_an_ad_hoc_day_is_known_only_from_the_day_after():
    assert mc.known(date(2025, 1, 9), None, {}) == _et(date(2025, 1, 10))


# --- the event series -----------------------------------------------------------------------


def test_a_holiday_is_at_00_00_et_with_adhoc():
    found = mc.closures(CAL)
    assert [e.day for e in found] == sorted(CAL.closed)
    funeral = found[1]
    assert funeral.bar().time == _utc(date(2025, 1, 9))
    assert funeral.bar().values == {"adhoc": 1.0, KNOWN: _et(date(2025, 1, 10)).timestamp()}
    assert found[0].values == {"adhoc": 0.0}


def test_an_early_close_is_at_its_close_with_its_hour():
    first, _, adhoc = mc.early_closes(CAL)
    assert first.at == _et(date(2025, 7, 3), time(13))
    assert first.values == {"close": 13.0, "adhoc": 0.0}
    assert first.known == _et(date(2025, 1, 1))
    assert adhoc.values == {"close": 13.0, "adhoc": 1.0}
    assert adhoc.known == _et(date(2026, 1, 31))
    half = Calendar(date(2025, 12, 31), {}, {date(2025, 1, 2): (time(13, 30), None)})
    assert mc.early_closes(half)[0].values["close"] == 13.5


@pytest.mark.parametrize(("year", "month", "friday"), [
    (2025, 4, date(2025, 4, 18)), (2025, 8, date(2025, 8, 15)), (2026, 5, date(2026, 5, 15)),
])  # fmt: skip
def test_the_third_friday(year, month, friday):
    assert mc.third_friday(year, month) == friday


@pytest.mark.parametrize(("year", "month", "day"), [
    (2025, 5, date(2025, 5, 30)), (2025, 12, date(2025, 12, 31)), (2026, 1, date(2026, 1, 30)),
    (2026, 2, date(2026, 2, 27)),
])  # fmt: skip
def test_the_last_weekday(year, month, day):
    assert mc.last_weekday(year, month) == day


def test_the_session_on_or_before_skips_closures_and_weekends():
    assert mc.session_on_or_before(CAL, date(2025, 4, 18)) == date(2025, 4, 17)
    assert mc.session_on_or_before(CAL, date(2025, 4, 17)) == date(2025, 4, 17)
    assert mc.session_on_or_before(CAL, date(2026, 1, 5)) == date(2026, 1, 5)
    # Monday 1 January 2018 is closed, so the session is the Friday before.
    new_year = Calendar(date(2018, 12, 31), {date(2018, 1, 1): "New Year's Day"}, {})
    assert mc.session_on_or_before(new_year, date(2018, 1, 1)) == date(2017, 12, 29)


def _by_month(events):
    return {(e.day.year, e.day.month): e for e in events}


def test_a_holiday_moves_the_expiry_to_the_session_before():
    expiry = _by_month(mc.expiries(CAL))
    april = expiry[2025, 4]
    assert april.at == _et(date(2025, 4, 17), mc.CLOSE)
    assert april.values == {"quarterly": 0.0, "moved": 1.0}
    assert april.known == _et(date(2025, 1, 1))  # Good Friday's rule starts in 2025 here
    assert expiry[2025, 6].values == {"quarterly": 1.0, "moved": 0.0}
    assert len(expiry) == (2026 - 1980 + 1) * 12  # from START to the end


def test_a_period_end_is_known_when_the_closures_that_move_it_are():
    ends = _by_month(mc.period_ends(CAL))
    october = ends[2025, 10]
    assert october.at == _et(date(2025, 10, 30), mc.CLOSE)
    assert october.known == _et(date(2025, 11, 1))  # from the closure on 31 October
    assert october.values == {"quarter": 0.0, "year": 0.0}
    assert ends[2025, 9].values == {"quarter": 1.0, "year": 0.0}
    assert ends[2025, 12].values == {"quarter": 1.0, "year": 1.0}
    assert ends[2025, 12].known == _et(date(2024, 1, 1))


def test_an_early_close_on_the_session_moves_its_close_and_its_known_time():
    january = _by_month(mc.period_ends(CAL))[2026, 1]
    assert january.at == _et(date(2026, 1, 30), time(13))
    assert january.known == _et(date(2026, 1, 31))
    ruled = _by_month(mc.period_ends(Calendar(
        date(2026, 12, 31), {}, {date(2026, 7, 31): (time(13), "A rule")})))[2026, 7]  # fmt: skip
    assert ruled.at == _et(date(2026, 7, 31), time(13))
    assert ruled.known == _et(date(2026, 1, 1))  # the rule's first year


def test_the_events_stop_at_the_calendar_s_end():
    short = Calendar(date(1980, 3, 20), {}, {})
    # The third Friday of March 1980 is 21 March, after the end.
    assert [e.day for e in mc.expiries(short)] == [date(1980, 1, 18), date(1980, 2, 15)]
    assert [e.day for e in mc.period_ends(short)] == [date(1980, 1, 31), date(1980, 2, 29)]


def test_the_uk_tax_year_ends_at_00_00_london_on_6_april():
    found = mc.uk_tax_years(CAL)
    assert len(found) == 2026 - 1980 + 1
    last = found[-1]
    assert last.bar().time == "2026-04-05T23:00:00+00:00"
    assert last.values == {"ends": 1.0}
    assert last.known == _et(date(2025, 1, 1))
    assert last.day == date(2026, 4, 5)


def test_the_kinds_split_the_expiries_and_period_ends():
    found = mc.kinds(CAL)
    assert set(found) == set(mc.AHEAD)
    assert all(e.values["quarterly"] for e in found["quarterly_expiry"])
    assert len(found["quarterly_expiry"]) == len(found["expiry"]) // 3
    assert [e.day for e in found["year_end"]][-2:] == [date(2025, 12, 31), date(2026, 12, 31)]
    assert len(found["quarter_end"]) == len(found["month_end"]) // 3


# --- the countdown --------------------------------------------------------------------------


def test_weekdays_agree_with_fomc():
    start = date(2025, 12, 20)
    for k in range(-3, 30):
        end = start + timedelta(days=k)
        assert mc.weekdays(start, end) == fomc.weekdays(start, end)


def test_the_countdown_reads_only_events_known_by_the_day():
    found = mc.closures(CAL)
    # On 8 January 2025 the ad hoc closure isn't known, so the next is Good Friday.
    assert mc.countdown(found, date(2025, 1, 8)) == mc.weekdays(date(2025, 1, 8),
                                                                date(2025, 4, 18))  # fmt: skip
    assert mc.countdown(found, date(2025, 4, 17)) == 1
    assert mc.countdown(found, date(2025, 4, 18)) == 0
    assert mc.countdown(found, date(2027, 1, 4)) == NONE_KNOWN
    # An event known after 00:00 ET of the day doesn't count on that day.
    day = date(2025, 5, 5)
    late = mc.Event(_et(day, time(9)), _et(day, time(0, 30)), {})
    assert mc.countdown([late], day) == NONE_KNOWN
    assert mc.countdown([late], day + timedelta(days=-1)) == NONE_KNOWN


def test_ahead_has_a_bar_for_each_weekday_with_every_field():
    bars = mc.ahead(CAL, date(2025, 4, 21))
    assert bars[0].time == _utc(mc.START)
    assert bars[-1].time == _utc(date(2025, 4, 21))
    assert len(bars) == mc.weekdays(mc.START - timedelta(days=1), date(2025, 4, 21))
    by_day = {b.time: b.values for b in bars}
    eve = by_day[_utc(date(2025, 4, 17))]
    assert set(eve) == set(mc.AHEAD)
    assert eve["holiday"] == 1.0
    assert eve["expiry"] == 0.0
    assert eve["quarterly_expiry"] == float(mc.weekdays(date(2025, 4, 17), date(2025, 6, 20)))
    assert eve["month_end"] == float(mc.weekdays(date(2025, 4, 17), date(2025, 4, 30)))
    assert by_day[_utc(date(2025, 4, 7))]["uk_tax_year"] == float(
        mc.weekdays(date(2025, 4, 7), date(2026, 4, 5)))  # fmt: skip
    # In 1980 the small calendar's holiday rules aren't known yet, but the expiries are.
    old = by_day[_utc(date(1980, 1, 2))]
    assert old["holiday"] == NONE_KNOWN
    assert old["expiry"] == float(mc.weekdays(date(1980, 1, 2), date(1980, 1, 18)))


def test_ahead_does_not_count_an_event_before_it_is_known():
    by_day = {b.time: b.values for b in mc.ahead(CAL, date(2025, 1, 10))}
    assert by_day[_utc(date(2025, 1, 8))]["holiday"] == float(
        mc.weekdays(date(2025, 1, 8), date(2025, 4, 18)))  # fmt: skip
    assert by_day[_utc(date(2025, 1, 10))]["holiday"] == float(
        mc.weekdays(date(2025, 1, 10), date(2025, 4, 18)))  # fmt: skip
    # Juneteenth's first year is 2025, so it isn't known in 2024.
    early = {b.time: b.values for b in mc.ahead(CAL, date(2024, 12, 31))}
    assert early[_utc(date(2024, 12, 31))]["holiday"] == NONE_KNOWN


# --- the series -----------------------------------------------------------------------------


def test_check_refuses_an_unknown_series():
    with pytest.raises(
        ValueError, match="market.closes is not one of market.holiday, market.early_close"
    ):
        mc.check("closes")
    mc.check("ahead")


def test_bars_keep_only_events_whose_time_has_passed():
    now = _et(date(2025, 4, 17), time(16)).astimezone(UTC)
    expiry = mc.bars("expiry", CAL, now)
    assert expiry[-1].time == _utc(date(2025, 4, 17), mc.CLOSE)
    assert expiry[-1].values[KNOWN] == _et(date(2025, 1, 1)).timestamp()
    early = mc.bars("expiry", CAL, now - timedelta(seconds=1))
    assert early[-1].time == _utc(date(2025, 3, 21), mc.CLOSE)
    assert [b.time for b in mc.bars("holiday", CAL, now)] == [
        _utc(date(2025, 1, 1)), _utc(date(2025, 1, 9))]  # fmt: skip
    assert len(mc.bars("early_close", CAL, NOW)) == 3
    assert len(mc.bars("period_end", CAL, NOW)) == (2026 - 1980) * 12 + 11  # to November
    assert len(mc.bars("uk_tax_year", CAL, NOW)) == 2026 - 1980 + 1
    ahead = mc.bars("ahead", CAL, NOW)
    assert ahead[-1].time == _utc(date(2026, 12, 3))


def test_load_reads_once_an_hour_to_two_years_ahead():
    asked = []

    def reader(end):
        asked.append(end)
        return CAL

    mc._CACHE.clear()
    assert mc.load(NOW, reader) is CAL
    assert mc.load(NOW + timedelta(minutes=30), reader) is CAL
    assert asked == [date(2028, 12, 31)]
    mc.load(NOW + timedelta(hours=1), reader)
    assert len(asked) == 2
    assert len(mc._CACHE) == 1
    mc._CACHE.clear()


def test_pull_reads_now_by_default():
    mc._CACHE.clear()
    before = datetime.now(UTC)
    found = mc.pull("holiday", reader=lambda end: CAL)
    after = datetime.now(UTC)
    first, last = (sum(_et(d) <= now for d in CAL.closed) for now in (before, after))
    assert first <= len(found) <= last
    mc._CACHE.clear()


def test_pull_checks_the_series_first_and_reads_the_calendar():
    def reader(end):
        raise AssertionError("not read")

    mc._CACHE.clear()
    with pytest.raises(ValueError, match="is not one of"):
        mc.pull("closes", NOW, reader)
    assert len(mc.pull("holiday", NOW, lambda end: CAL)) == len(CAL.closed) - 1
    mc._CACHE.clear()


# --- the library ----------------------------------------------------------------------------


@pytest.fixture
def nyse():
    return nyse_calendar.read(date(2027, 12, 31))


def test_the_library_gives_nyse_s_closures_rules_and_ad_hoc(nyse):
    assert nyse.end == date(2027, 12, 31)
    assert nyse.closed[date(2027, 12, 24)] == "Christmas"  # after the library's default end
    assert date(2027, 12, 20) not in nyse.closed  # a session after the default end
    assert all(nyse.closed[date(2001, 9, d)] is None for d in (11, 12, 13, 14))
    assert nyse.closed[date(2012, 10, 29)] is None
    assert nyse.closed[date(2025, 1, 9)] is None
    assert nyse.closed[date(2022, 6, 20)].startswith("Juneteenth")
    assert date(2021, 6, 18) not in nyse.closed
    assert nyse.closed[date(2025, 4, 18)] == "Good Friday"
    assert min(nyse.closed) == date(1980, 1, 1)
    assert all(d.weekday() < 5 for d in nyse.closed)


def test_the_library_gives_nyse_s_early_closes(nyse):
    assert nyse.early[date(2026, 11, 27)] == (time(13), "Black Friday")
    assert nyse.early[date(2003, 12, 26)] == (time(13), None)
    assert nyse.early[date(1980, 12, 24)][0] == time(14)


def test_juneteenth_is_known_from_its_first_year(nyse):
    (bar,) = [b for b in mc.closures(nyse) if b.day == date(2022, 6, 20)]
    assert bar.known == _et(date(2022, 1, 1))
    (later,) = [b for b in mc.closures(nyse) if b.day == date(2024, 6, 19)]
    assert later.known == _et(date(2023, 1, 1))


def test_the_macro_calendar_fetcher_reads_the_market_family(monkeypatch):
    real = mc.pull
    monkeypatch.setattr(mc, "pull", lambda series, *_: real(series, NOW, lambda end: CAL))
    mc._CACHE.clear()
    assert fetchers.macro_calendar("market.holiday", "daily", None) == mc.bars("holiday", CAL, NOW)
    with pytest.raises(ValueError, match="is not one of"):
        fetchers.macro_calendar("market.closes", "daily", None)
    mc._CACHE.clear()
