"""CME futures' expiries, notice days and rolls, and SPY's weekly expiries (#1723)."""

from datetime import UTC, date, datetime, time
from zoneinfo import ZoneInfo

import pytest

from open_familyoffice.data.macro import market_calendar as mc
from open_familyoffice.data.macro import market_events as me
from open_familyoffice.data.macro import market_rules as mr
from open_familyoffice.data.macro import nyse_calendar
from open_familyoffice.data.macro.fomc import NONE_KNOWN
from open_familyoffice.data.macro.futures import cme_calendar as cme
from open_familyoffice.data.macro.market_calendar import ET, Calendar
from open_familyoffice.data.markets import fetchers

NOW = datetime(2026, 12, 3, 12, tzinfo=UTC)


def _et(day: date, at: time = time(0)) -> datetime:
    return datetime.combine(day, at, tzinfo=ET)


def _days(events):
    return [e.day for e in events]


def _of(events, name):
    return [e.day for e in events if e.values[name]]


def _on(events, day):
    (found,) = [e for e in events if e.day == day]
    return found


# A small calendar. Friday 19 June 2026 is a holiday whose rule starts in 2026, and the third
# Friday of June. Friday 18 September 2026, the third Friday, is an ad hoc closure. So is
# Monday 28 September. Friday 25 December is the last Friday of its month.
CAL = Calendar(
    end=date(2026, 12, 31),
    closed={
        date(2026, 5, 25): "Memorial Day", date(2026, 6, 19): "Juneteenth",
        date(2026, 9, 18): None, date(2026, 9, 28): None, date(2026, 12, 25): "Christmas",
    },
    early={},
)  # fmt: skip


@pytest.fixture(scope="module")
def nyse():
    return nyse_calendar.read(date(2028, 12, 31))


# --- business days --------------------------------------------------------------------------


def test_a_business_day_is_a_weekday_that_no_rule_closes():
    assert cme.business(CAL, date(2026, 6, 18))
    assert not cme.business(CAL, date(2026, 6, 19))  # a holiday
    assert not cme.business(CAL, date(2026, 6, 20))  # a Saturday
    assert cme.business(CAL, date(2026, 9, 18))  # NYSE's ad hoc closure doesn't close CME


@pytest.mark.parametrize(("day", "count", "found"), [
    (date(2026, 6, 18), 0, date(2026, 6, 18)), (date(2026, 6, 21), 0, date(2026, 6, 18)),
    (date(2026, 6, 22), 1, date(2026, 6, 18)), (date(2026, 6, 21), 2, date(2026, 6, 16)),
])  # fmt: skip
def test_back_counts_business_days(day, count, found):
    assert cme.back(CAL, day, count) == found


def test_the_anchors():
    assert cme.before(2026, 1) == date(2025, 12, 31)
    assert cme.crude_anchor(2026, 1) == date(2025, 12, 25)
    assert cme.third_wednesday(2026, 7) == date(2026, 7, 15)
    assert cme.third_wednesday(2026, 9) == date(2026, 9, 16)
    assert cme.third_wednesday(2023, 6) == date(2023, 6, 21)


# --- the expiries ---------------------------------------------------------------------------


@pytest.mark.parametrize(("name", "day"), [
    # COMEX's filing of 11 March 2010 gives these two last trade dates
    ("si", date(2010, 5, 26)), ("hg", date(2010, 7, 28)),
    # published examples for the contracts of December 2026 and January 2027
    ("es", date(2026, 12, 18)), ("nq", date(2026, 12, 18)), ("cl", date(2026, 11, 20)),
    ("gc", date(2026, 12, 29)), ("zc", date(2026, 12, 14)), ("zw", date(2026, 12, 14)),
    ("le", date(2026, 12, 31)),
    # holidays: Christmas on the 25th, and Juneteenth
    ("cl", date(2026, 12, 21)), ("es", date(2026, 6, 18)), ("zn", date(2026, 6, 18)),
    ("euro", date(2023, 6, 16)), ("es", date(2024, 3, 15)),
])  # fmt: skip
def test_expiries_match_the_published_days(nyse, name, day):
    assert day in _of(cme.expiries(nyse), name)


def test_each_future_expires_once_in_each_contract_month(nyse):
    found = cme.expiries(nyse)
    assert found == sorted(found, key=lambda e: e.at)
    in_2026 = {n: sum(d.year == 2026 for d in _of(found, n)) for n in cme.FUTURES}
    assert in_2026 == {"es": 4, "nq": 4, "zn": 4, "cl": 12, "gc": 6, "si": 5, "hg": 5,
                       "zc": 5, "zw": 5, "le": 6, "euro": 4}  # fmt: skip
    assert found[0].day == date(2010, 1, 20)  # January's CL expired in December 2009
    assert all(set(e.values) == set(cme.FUTURES) for e in found)


def test_an_index_future_expires_at_the_open_and_the_others_at_16_00():
    found = cme.expiries(CAL)
    es = _on(found, date(2026, 12, 18))
    assert es.at == _et(date(2026, 12, 18), time(9, 30))
    assert es.values == dict.fromkeys(cme.FUTURES, 0.0) | {"es": 1.0, "nq": 1.0}
    assert es.known == _et(date(2025, 1, 1))
    assert _on(found, date(2026, 12, 31)).at == _et(date(2026, 12, 31), time(16))


def test_an_ad_hoc_closure_moves_only_an_index_future():
    found = cme.expiries(CAL)
    es = _on(found, date(2026, 9, 17))  # the third Friday is closed
    assert es.values["es"] == 1.0
    assert es.known == _et(date(2026, 9, 19))  # known the day after the closure
    # Metals: 30, 29, 28 September. The ad hoc closure of the 28th is a business day.
    metals = _on(found, date(2026, 9, 28))
    assert metals.values["si"] == 1.0
    assert metals.known == _et(date(2025, 1, 1))


def test_an_expiry_is_known_when_the_holiday_that_moves_it_is():
    found = cme.expiries(CAL)
    on = [e for e in found if e.day == date(2026, 6, 18)]
    assert [_name for e in on for _name, v in e.values.items() if v] == ["es", "nq", "zn"]
    assert {e.known for e in on} == {_et(date(2026, 1, 1))}  # Juneteenth's first year here
    assert _on(found, date(2026, 6, 26)).known == _et(date(2025, 1, 1))  # GC: after it


def test_events_at_one_time_are_one_bar_known_when_all_are():
    early, late = _et(date(2025, 1, 1)), _et(date(2025, 6, 1))
    at = _et(date(2026, 3, 2))
    found = [("a", (at, late)), ("b", (at, early))]
    (event,) = cme.merged(CAL, ("a", "b", "c"), found)
    assert event == mc.Event(at, late, {"a": 1.0, "b": 1.0, "c": 0.0})
    outside = [("a", (_et(d), early)) for d in (date(2009, 12, 31), date(2027, 1, 1))]
    assert cme.merged(CAL, ("a",), outside) == []
    edges = [("a", (_et(d), early)) for d in (CAL.end, cme.FIRST)]
    assert _days(cme.merged(CAL, ("a",), edges)) == [cme.FIRST, CAL.end]


# --- the notice days ------------------------------------------------------------------------


def test_the_first_notice_day_ends_the_month_before(nyse):
    found = cme.notices(nyse)
    corn = _on(found, date(2026, 11, 30))  # published for the corn of December 2026
    assert corn.at == _et(date(2026, 11, 30))
    assert corn.values == dict.fromkeys(cme.NOTICE, 1.0)
    assert _on(found, date(2026, 1, 30)).values == dict.fromkeys(cme.NOTICE, 0.0) | {"gc": 1.0}
    assert found[0].day == date(2010, 1, 29)


def test_the_first_position_day_is_the_business_day_before(nyse):
    found, notice = cme.positions(nyse), cme.notices(nyse)
    assert len(found) == len(notice)
    for position, first in zip(found, notice, strict=True):
        assert position.day == cme.back(nyse, first.day, 1)
        assert position.values == first.values
    assert date(2026, 11, 27) in _days(found)  # the day after Thanksgiving


# --- the rolls and bitcoin ------------------------------------------------------------------


def test_the_index_futures_roll_on_the_monday_before_the_third_friday(nyse):
    found = cme.rolls(nyse)
    assert found[0].at == _et(date(2022, 9, 12))
    assert found[0].known == _et(date(2022, 6, 6))
    assert found[0].values == {"rolls": 1.0}
    assert {date(2026, 12, 14), date(2027, 3, 15), date(2027, 6, 14)} <= set(_days(found))
    assert _on(found, date(2026, 12, 14)).known == _et(date(2025, 1, 1))
    assert all(cme.business(nyse, d) for d in _days(found))


def test_the_rolls_stop_at_the_calendar_s_end():
    assert _days(cme.rolls(Calendar(date(2026, 12, 14), {}, {})))[-1] == date(2026, 12, 14)
    assert _days(cme.rolls(Calendar(date(2026, 12, 13), {}, {})))[-1] == date(2026, 9, 14)


def test_bitcoin_futures_expire_on_a_day_open_in_london_and_new_york(nyse):
    found = cme.btc_expiries(nyse)
    first = found[0]
    assert first.at == datetime(2018, 1, 26, 16, tzinfo=ZoneInfo("Europe/London"))
    assert first.known == _et(date(2017, 12, 1))  # the filing
    assert first.values == {"quarterly": 0.0}
    moved = {d for d in _days(found) if d.weekday() != 4}
    assert moved == {
        date(2018, 3, 29), date(2024, 3, 28), date(2027, 3, 25),  # Good Friday
        date(2020, 12, 24), date(2026, 12, 24),  # Christmas Day on a Friday
        date(2025, 12, 24),  # Boxing Day on a Friday: a holiday in the UK only
    }  # fmt: skip
    assert _on(found, date(2026, 12, 24)).values == {"quarterly": 1.0}
    assert _on(found, date(2025, 12, 24)).known == _et(date(2024, 1, 1))


def test_each_bitcoin_expiry_is_a_session_in_london(nyse):
    import exchange_calendars

    london = exchange_calendars.get_calendar("XLON", start="2018-01-01", end="2028-12-31")
    sessions = {ts.date() for ts in london.sessions}
    assert set(_days(cme.btc_expiries(nyse))) <= sessions


def test_bitcoin_expiries_stop_at_the_calendar_s_end():
    assert _days(cme.btc_expiries(Calendar(date(2026, 11, 27), {}, {})))[-1] == date(2026, 11, 27)
    assert _days(cme.btc_expiries(Calendar(date(2026, 11, 26), {}, {})))[-1] == date(2026, 10, 30)


# --- SPY's weeklies -------------------------------------------------------------------------


def test_each_weekday_of_spy_counts_from_its_listing(nyse):
    found = cme.spy_weeklies(nyse)
    first = found[0]
    assert first.at == _et(date(2010, 7, 2), mc.CLOSE)
    assert first.known == _et(date(2010, 7, 1))
    assert set(first.values) == {*mr.WEEKDAYS, "moved"}
    starts = {day: min(e.day for e in found if e.values[day]) for day in mr.WEEKDAYS}
    assert starts == {
        "monday": date(2018, 2, 26), "tuesday": date(2022, 11, 15),
        "wednesday": date(2016, 9, 7), "thursday": date(2022, 11, 17),
        "friday": date(2010, 7, 2)}  # fmt: skip
    assert _on(found, date(2022, 11, 15)).known == _et(date(2022, 11, 14))


# --- the countdown and the series -----------------------------------------------------------


def test_the_kinds_split_the_futures():
    found = cme.kinds(CAL)
    assert tuple(found) == cme.AHEAD
    assert date(2026, 11, 20) in _days(found["cl_expiry"])
    assert date(2026, 11, 20) not in _days(found["gc_expiry"])
    assert date(2026, 1, 30) in _days(found["gc_notice"])
    assert date(2026, 1, 30) not in _days(found["zc_notice"])
    assert found["futures_roll"] == cme.rolls(CAL)
    assert found["btc_futures_expiry"] == cme.btc_expiries(CAL)
    assert found["spy_weekly"] == cme.spy_weeklies(CAL)


def test_ahead3_counts_the_weekdays_to_each_kind():
    bars = me.bars("ahead3", CAL, NOW)
    assert bars[0].time == _et(cme.FIRST).astimezone(UTC).isoformat()
    assert bars[0].values["btc_futures_expiry"] == NONE_KNOWN  # not known in 2010
    assert bars[-1].time == _et(date(2026, 12, 3)).astimezone(UTC).isoformat()
    values = bars[-1].values
    assert set(values) == set(cme.AHEAD)
    assert values["es_expiry"] == mc.weekdays(date(2026, 12, 3), date(2026, 12, 18))
    assert values["btc_futures_expiry"] == mc.weekdays(date(2026, 12, 3), date(2026, 12, 24))
    assert values["futures_roll"] == mc.weekdays(date(2026, 12, 3), date(2026, 12, 14))


def test_bars_keep_only_events_whose_time_has_passed():
    at = _et(date(2026, 12, 18), time(9, 30))
    found = me.bars("futures_expiry", CAL, at)
    assert found == [e.bar() for e in cme.expiries(CAL) if e.at <= at]
    assert found[-1].time == at.astimezone(UTC).isoformat()


@pytest.mark.parametrize("series", cme.SERIES)
def test_the_macro_calendar_fetcher_reads_each_series(monkeypatch, series):
    real = me.pull
    monkeypatch.setattr(me, "pull", lambda name: real(name, NOW, lambda end: CAL))
    mc._CACHE.clear()
    found = fetchers.macro_calendar(f"market.{series}", "daily", None)
    assert found and found == cme.bars(series, CAL, NOW)
    mc._CACHE.clear()
