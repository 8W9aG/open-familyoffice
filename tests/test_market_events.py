"""Index reviews, VIX and weekly option expiries and crypto events (#1685)."""

from datetime import UTC, date, datetime, time

import pytest

from open_familyoffice.data.macro import market_calendar as mc
from open_familyoffice.data.macro import market_events as me
from open_familyoffice.data.macro import market_rules as mr
from open_familyoffice.data.macro import nyse_calendar
from open_familyoffice.data.macro import russell_calendar as rc
from open_familyoffice.data.macro.fomc import NONE_KNOWN
from open_familyoffice.data.macro.market_calendar import ET, Calendar
from open_familyoffice.data.markets import fetchers
from open_familyoffice.store.store import KNOWN

NOW = datetime(2026, 12, 3, 12, tzinfo=UTC)


def _et(day: date, at: time = time(0)) -> datetime:
    return datetime.combine(day, at, tzinfo=ET)


def _days(events):
    return [e.day for e in events]


def _on(events, day):
    (found,) = [e for e in events if e.day == day]
    return found


# A small calendar. Juneteenth, Friday 19 June 2026, is the third Friday of June, so S&P's
# rebalance moves to Thursday. Monday 19 January 2026 moves its weekly expiry to Tuesday.
# Wednesday 18 February 2026 is an ad hoc closure: the VIX expiry moves to Tuesday. 30
# November 2026 is an ad hoc early close on November's last weekday: MSCI's review is left out.
CAL = Calendar(
    end=date(2026, 12, 31),
    closed={
        date(2026, 1, 19): "Martin Luther King Jr. Day", date(2026, 2, 18): None,
        date(2026, 4, 3): "Good Friday", date(2026, 6, 19): "Juneteenth",
        date(2026, 12, 25): "Christmas",
    },
    early={date(2026, 11, 27): (time(13), "Black Friday"), date(2026, 11, 30): (time(13), None)},
)  # fmt: skip


@pytest.fixture(scope="module")
def nyse():
    return nyse_calendar.read(date(2027, 12, 31))


# --- the helpers ----------------------------------------------------------------------------


def test_announced_is_00_00_et_of_the_day():
    assert mr.announced("sp_rebalance") == _et(date(2016, 8, 1))


def test_the_session_on_or_after_skips_closures_and_weekends():
    assert mr.session_on_or_after(CAL, date(2026, 1, 19)) == date(2026, 1, 20)
    assert mr.session_on_or_after(CAL, date(2026, 1, 20)) == date(2026, 1, 20)
    assert mr.session_on_or_after(CAL, date(2026, 1, 17)) == date(2026, 1, 20)


def test_months_run_from_the_first_to_the_calendar_s_end():
    short = Calendar(date(2026, 5, 1), {}, {})
    assert mr.months(short, date(2025, 11, 20), (2, 5, 8, 11)) == [
        (2025, 11), (2026, 2), (2026, 5)]  # fmt: skip


@pytest.mark.parametrize(("year", "month", "friday"), [
    (2026, 6, date(2026, 6, 26)), (2026, 7, date(2026, 7, 31)), (2026, 12, date(2026, 12, 25)),
    (2027, 4, date(2027, 4, 30)),
])  # fmt: skip
def test_the_last_friday(year, month, friday):
    assert mr.last_friday(year, month) == friday


# --- S&P and MSCI ---------------------------------------------------------------------------


def test_s_p_s_rebalance_starts_in_september_2016_and_moves_off_a_holiday():
    found = me.sp_rebalances(CAL)
    assert _days(found)[:2] == [date(2016, 9, 16), date(2016, 12, 16)]
    assert found[0].known == _et(date(2016, 8, 1))  # the press release, not 1 January 2015
    june = _on(found, date(2026, 6, 18))
    assert june.at == _et(date(2026, 6, 18), mc.CLOSE)
    assert june.values == {"moved": 1.0}
    assert june.known == _et(date(2026, 1, 1))  # Juneteenth's rule starts in 2026 here
    assert _on(found, date(2026, 3, 20)).values == {"moved": 0.0}
    assert len(found) == 42  # from September 2016 to December 2026
    short = Calendar(date(2026, 6, 10), {}, {})  # June's third Friday is after the end
    assert _days(me.sp_rebalances(short))[-1] == date(2026, 3, 20)


def test_msci_s_reviews_close_their_months_and_skip_an_early_close():
    found = me.msci_reviews(CAL)
    assert found[0].at == _et(date(2007, 11, 30), mc.CLOSE)
    assert found[0].known == _et(date(2007, 1, 1))  # the methodology's first year
    assert found[0].values == {"semiannual": 1.0}
    assert _on(found, date(2008, 2, 29)).values == {"semiannual": 0.0}
    assert _on(found, date(2026, 8, 31)).known == _et(date(2025, 1, 1))
    assert _days(found)[-2:] == [date(2026, 5, 29), date(2026, 8, 31)]  # no November 2026
    short = Calendar(date(2026, 8, 25), {}, {})  # August's last weekday is after the end
    assert _days(me.msci_reviews(short))[-1] == date(2026, 5, 29)
    on_end = Calendar(date(2026, 5, 29), {}, {})  # a review on the calendar's last day counts
    assert _days(me.msci_reviews(on_end))[-1] == date(2026, 5, 29)


def test_msci_s_review_of_may_2027_is_on_friday_28_may(nyse):
    assert _days(me.msci_reviews(nyse))[-3:] == [
        date(2027, 5, 28), date(2027, 8, 31), date(2027, 11, 30)]  # fmt: skip
    skipped = {date(2008, 11, 28), date(2013, 11, 29), date(2019, 11, 29), date(2025, 11, 28)}
    assert not skipped & set(_days(me.msci_reviews(nyse)))


# --- VIX ------------------------------------------------------------------------------------


def test_vix_settles_30_days_before_the_next_month_s_third_friday():
    found = me.vix_expiries(CAL)
    first = found[0]
    assert first.at == _et(date(2004, 4, 21), me.VIX_AT)  # 30 days before 21 May 2004
    assert first.known == _et(date(2004, 3, 26))
    assert first.values == {"moved": 0.0}
    assert _on(found, date(2026, 1, 21)).known == _et(date(2025, 1, 1))


def test_a_holiday_on_the_wednesday_moves_vix_to_the_session_before():
    moved = _on(me.vix_expiries(CAL), date(2026, 2, 17))
    assert moved.values == {"moved": 1.0}
    assert moved.known == _et(date(2026, 2, 19))  # the ad hoc closure is known the day after


def test_a_holiday_on_the_friday_moves_vix_to_the_tuesday():
    # Friday 19 June 2026 is a holiday, so May's expiry moves from Wednesday 20 May.
    moved = _on(me.vix_expiries(CAL), date(2026, 5, 19))
    assert moved.values == {"moved": 1.0}
    assert moved.known == _et(date(2026, 1, 1))  # Juneteenth's rule starts in 2026 here


def test_vix_matches_its_known_settlements(nyse):
    days = set(_days(me.vix_expiries(nyse)))
    assert {date(2024, 6, 18), date(2024, 5, 22), date(2014, 3, 18), date(2008, 2, 19)} <= days
    # December 2027's would be 30 days before January 2028's third Friday, after the end.
    assert max(days) == date(2027, 11, 17)


# --- SPX weeklys ----------------------------------------------------------------------------


def test_each_weekday_s_weekly_counts_from_its_first_expiry():
    found = me.spx_weeklies(CAL)
    first = found[0]
    assert first.at == _et(date(2005, 11, 4), mc.CLOSE)
    assert first.known == _et(date(2005, 10, 28))  # listed, later than 1 January 2004
    assert first.values == dict.fromkeys(me.WEEKDAYS, 0.0) | {"friday": 1.0, "moved": 0.0}
    days = set(_days(found))
    assert date(2016, 2, 24) not in days and date(2016, 3, 2) in days  # Wednesday
    assert date(2016, 8, 15) not in days and date(2016, 8, 22) in days  # Monday
    assert date(2022, 4, 19) not in days and date(2022, 4, 26) in days  # Tuesday
    assert date(2022, 5, 12) not in days and date(2022, 5, 19) in days  # Thursday
    assert date(2026, 1, 16) not in days  # the third Friday is the monthly expiry
    assert date(2026, 1, 23) in days


def test_a_monday_holiday_moves_its_weekly_to_tuesday_and_merges():
    tuesday = _on(me.spx_weeklies(CAL), date(2026, 1, 20))
    assert tuesday.values == dict.fromkeys(me.WEEKDAYS, 0.0) | {
        "monday": 1.0, "tuesday": 1.0, "moved": 1.0}  # fmt: skip
    assert tuesday.known == _et(date(2026, 1, 1))  # the holiday's rule starts in 2026 here


def test_another_holiday_moves_its_weekly_to_the_session_before():
    thursday = _on(me.spx_weeklies(CAL), date(2026, 4, 2))
    assert thursday.values["friday"] == thursday.values["thursday"] == 1.0
    assert thursday.values["moved"] == 1.0
    # A Wednesday that an ad hoc closure takes moves to Tuesday, known the day after.
    tuesday = _on(me.spx_weeklies(CAL), date(2026, 2, 17))
    assert tuesday.values["wednesday"] == tuesday.values["tuesday"] == 1.0
    assert tuesday.known == _et(date(2026, 2, 19))


def test_weeklies_stop_at_the_calendar_s_end():
    # Monday 4 January 2027 is closed, so its weekly would be after the end.
    cal = Calendar(date(2027, 1, 4), {date(2027, 1, 4): None}, {})
    assert _days(me.spx_weeklies(cal))[-1] == date(2027, 1, 1)


# --- Russell --------------------------------------------------------------------------------


@pytest.mark.parametrize(("year", "day"), [
    (2004, date(2004, 6, 25)), (2006, date(2006, 6, 30)), (2007, date(2007, 6, 22)),
    (2010, date(2010, 6, 25)), (2012, date(2012, 6, 22)), (2013, date(2013, 6, 28)),
    (2014, date(2014, 6, 27)), (2017, date(2017, 6, 23)), (2018, date(2018, 6, 22)),
    (2019, date(2019, 6, 28)), (2020, date(2020, 6, 26)), (2021, date(2021, 6, 25)),
    (2022, date(2022, 6, 24)), (2023, date(2023, 6, 23)), (2024, date(2024, 6, 28)),
    (2025, date(2025, 6, 27)), (2026, date(2026, 6, 26)),
])  # fmt: skip
def test_june_s_reconstitution(year, day):
    assert rc.russell_june(year) == day


def _russell(cal, **flags):
    return [e for e in rc.russell(cal) if all(e.values[k] == v for k, v in flags.items())]


def test_russell_s_events_match_ftse_russell_s_schedules(nyse):
    recon = _russell(nyse, recon=1.0)
    assert date(2026, 12, 11) in _days(recon)
    rank = set(_days(_russell(nyse, rank=1.0)))
    assert {
        date(2010, 5, 28),
        date(2014, 5, 30),
        date(2017, 5, 12),
        date(2023, 4, 28),
        date(2024, 4, 30),
        date(2025, 4, 30),
        date(2026, 4, 30),
        date(2026, 10, 30),
    } <= rank
    assert _days(_russell(nyse, preliminary=1.0))[:5] == [
        date(2023, 5, 19), date(2024, 5, 24), date(2025, 5, 23), date(2026, 5, 22),
        date(2026, 11, 13)]  # fmt: skip
    assert _days(_russell(nyse, lockdown=1.0))[:4] == [
        date(2024, 6, 10), date(2025, 6, 9), date(2026, 6, 8), date(2026, 11, 30)]  # fmt: skip


def test_russell_s_fields_and_known_times():
    found = rc.russell(CAL)
    assert all(set(e.values) == set(rc.RUSSELL) for e in found)
    assert found == sorted(found, key=lambda e: e.at)
    first = found[0]  # 2004's rank day: no IPO additions yet in March
    assert first.at == _et(date(2004, 5, 31), mc.CLOSE)  # no Memorial Day in this calendar
    assert first.values == dict.fromkeys(rc.RUSSELL, 0.0) | {"rank": 1.0}
    assert first.known == _et(date(2003, 1, 1))
    june_2004 = _on(found, date(2004, 6, 25))
    assert june_2004.values["ipo"] == 0.0 and june_2004.values["recon"] == 1.0
    assert june_2004.known == _et(date(2004, 1, 1))  # the rule's first year
    assert _on(found, date(2005, 6, 24)).values["ipo"] == 1.0
    assert _on(found, date(2008, 6, 27)).known == _et(date(2007, 1, 1))
    assert _on(found, date(2013, 6, 28)).known == _et(date(2013, 1, 1))  # the 2013 rule's year
    assert _on(found, date(2014, 6, 27)).known == _et(date(2013, 1, 1))
    assert _on(found, date(2016, 6, 24)).known == _et(date(2015, 1, 1))
    assert date(2004, 3, 19) not in _days(found)
    assert _on(found, date(2004, 9, 17)).values["ipo"] == 1.0
    assert _on(found, date(2025, 12, 19)).values["ipo"] == 1.0
    assert date(2026, 12, 18) not in _days(found)  # December's IPOs join the reconstitution
    listed = _on(found, date(2019, 5, 10))  # no rule: known the day after
    assert listed.at == _et(date(2019, 5, 10), mc.CLOSE)
    assert listed.known == _et(date(2019, 5, 11))
    assert date(2019, 5, 31) not in _days(found)
    april = _on(found, date(2023, 4, 28))
    assert april.known == _et(date(2023, 2, 1))
    assert _on(found, date(2025, 4, 30)).known == _et(date(2024, 1, 1))
    lists = _on(found, date(2023, 5, 19))
    assert lists.at == _et(date(2023, 5, 19), rc.RUSSELL_LISTS_AT)
    assert lists.known == _et(date(2023, 2, 1))
    assert _on(found, date(2025, 5, 23)).known == _et(date(2024, 1, 1))
    assert date(2023, 6, 5) not in _days(found)  # no lock-down rule in 2023
    lock = _on(found, date(2024, 6, 10))
    assert lock.at == _et(date(2024, 6, 10))
    assert lock.known == _et(date(2024, 6, 1))
    assert _on(found, date(2026, 6, 8)).known == _et(date(2025, 1, 1))
    december = _on(found, date(2026, 12, 11))
    assert december.values == dict.fromkeys(rc.RUSSELL, 0.0) | {
        "recon": 1.0, "ipo": 1.0, "december": 1.0}  # fmt: skip
    assert december.known == _et(date(2025, 11, 5))
    assert _on(found, date(2026, 10, 30)).values["december"] == 1.0
    november = _on(found, date(2026, 11, 13))
    assert november.at == _et(date(2026, 11, 13), rc.RUSSELL_LISTS_AT)
    assert november.known == _et(date(2025, 11, 5))
    assert november.values["december"] == november.values["preliminary"] == 1.0
    assert _on(found, date(2026, 11, 30)).values["lockdown"] == 1.0
    assert _on(found, date(2026, 11, 30)).known == _et(date(2025, 11, 5))


def test_russell_moves_an_ipo_addition_off_a_holiday_and_stops_at_the_end():
    # Good Friday, 21 March 2008, was the third Friday of March.
    cal = Calendar(date(2008, 4, 30), {date(2008, 3, 21): "Good Friday"}, {})
    found = rc.russell(cal)
    assert _days(found)[-1] == date(2008, 3, 20)
    assert _on(found, date(2008, 3, 20)).values["ipo"] == 1.0


# --- Deribit and the halvings ---------------------------------------------------------------


def test_deribit_expires_each_day_at_08_00_utc():
    found = me.deribit_expiries(Calendar(date(2020, 3, 31), {}, {}))
    assert found[0].at == datetime(2020, 2, 3, 8, tzinfo=UTC)
    assert found[0].known == _et(date(2020, 1, 29))
    assert found[0].values == {"weekly": 0.0, "monthly": 0.0, "quarterly": 0.0}
    assert len(found) == 29 + 31 - 2  # every day, from 3 February to 31 March
    assert _on(found, date(2020, 2, 21)).values == {"weekly": 1.0, "monthly": 0.0,
                                                    "quarterly": 0.0}  # fmt: skip
    assert _on(found, date(2020, 2, 28)).values == {"weekly": 1.0, "monthly": 1.0,
                                                    "quarterly": 0.0}  # fmt: skip
    assert _on(found, date(2020, 3, 27)).values == {"weekly": 1.0, "monthly": 1.0,
                                                    "quarterly": 1.0}  # fmt: skip
    later = me.deribit_expiries(CAL)
    assert _on(later, date(2026, 12, 25)).values["quarterly"] == 1.0  # no holidays
    assert _on(later, date(2026, 6, 1)).known == _et(date(2025, 1, 1))


def test_a_halving_is_known_only_when_its_block_is_mined():
    found = me.btc_halvings(CAL)
    assert [e.values["height"] for e in found] == [210_000.0, 420_000.0, 630_000.0, 840_000.0]
    assert found[-1].at == datetime(2024, 4, 20, 0, 9, 27, tzinfo=UTC)
    assert all(e.known == e.at for e in found)
    assert found[0].values["reward"] == 25.0
    assert found[0].bar().values[KNOWN] == found[0].at.timestamp()


# --- the countdown and the series -----------------------------------------------------------


def test_the_kinds_split_russell_and_deribit():
    found = me.kinds(CAL)
    assert set(found) == set(me.AHEAD)
    assert all(e.values["rank"] for e in found["russell_rank"])
    assert all(e.values["preliminary"] for e in found["russell_preliminary"])
    assert all(e.values["recon"] for e in found["russell_recon"])
    assert all(e.values["ipo"] for e in found["russell_ipo"])
    assert all(e.values["monthly"] for e in found["deribit_monthly"])
    assert {e.day.month for e in found["deribit_quarterly"]} == set(mc.QUARTER_ENDS)
    assert found["sp_rebalance"] == me.sp_rebalances(CAL)


def test_ahead2_counts_the_weekdays_to_each_kind():
    bars = me.bars("ahead2", CAL, NOW)
    assert bars[0].time == _et(mr.VIX_FIRST).astimezone(UTC).isoformat()
    assert bars[-1].time == _et(date(2026, 12, 3)).astimezone(UTC).isoformat()
    values = bars[-1].values
    assert set(values) == set(me.AHEAD)
    assert values["russell_recon"] == mc.weekdays(date(2026, 12, 3), date(2026, 12, 11))
    assert values["sp_rebalance"] == mc.weekdays(date(2026, 12, 3), date(2026, 12, 18))
    assert values["msci_review"] == NONE_KNOWN  # November's is left out, and 2027 is beyond
    assert values["spx_weekly"] == 0.0  # a Thursday
    assert values["deribit_monthly"] == mc.weekdays(date(2026, 12, 3), date(2026, 12, 25))
    assert bars[0].values["sp_rebalance"] == NONE_KNOWN  # not known in 2004


def test_bars_keep_only_events_whose_time_has_passed():
    found = me.bars("russell", CAL, _et(date(2026, 6, 26), mc.CLOSE))
    assert found[-1].time == _et(date(2026, 6, 26), mc.CLOSE).astimezone(UTC).isoformat()
    assert len(me.bars("btc_halving", CAL, datetime(2020, 5, 11, 19, 23, 42, tzinfo=UTC))) == 2
    with pytest.raises(ValueError, match="market.closes is not one of market.sp_rebalance"):
        me.bars("closes", CAL, NOW)


def test_pull_reads_the_calendar_now_by_default():
    mc._CACHE.clear()
    assert len(me.pull("btc_halving", reader=lambda end: CAL)) == len(me.HALVINGS)
    assert me.pull("sp_rebalance", NOW, lambda end: CAL) == me.bars("sp_rebalance", CAL, NOW)
    mc._CACHE.clear()


def test_the_macro_calendar_fetcher_reads_part_2_s_series(monkeypatch):
    real = me.pull
    monkeypatch.setattr(me, "pull", lambda series: real(series, NOW, lambda end: CAL))
    mc._CACHE.clear()
    assert fetchers.macro_calendar("market.btc_halving", "daily", None) == me.bars(
        "btc_halving", CAL, NOW)  # fmt: skip
    mc._CACHE.clear()


def test_pull_hands_1394_s_series_to_market_calendar():
    mc._CACHE.clear()
    assert me.pull("holiday", NOW, lambda end: CAL) == mc.bars("holiday", CAL, NOW)
    with pytest.raises(ValueError, match="market.closes is not one of"):
        me.pull("closes", NOW, lambda end: CAL)
    mc._CACHE.clear()
