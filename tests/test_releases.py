"""FRED's release calendar: the days each economic release came out, point-in-time (#577)."""

import io
import json
import time
import urllib.parse
from datetime import UTC, date, datetime

import pytest

from open_familyoffice.data.macro import releases
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.fetchers import FetchSkipped
from open_familyoffice.data.markets.fetchers import macro_calendar as pull
from open_familyoffice.store.store import KNOWN, Store
from open_familyoffice.units import Source

ET = releases.ET
# The Employment Situation around the shutdown of October 2013. FRED lists the report of
# September on 22 October, the day it came out, and never the 4 October scheduled before.
DAYS = ["2013-08-02", "2013-09-06", "2013-10-22", "2013-11-08", "2013-12-06"]


@pytest.fixture(autouse=True)
def tokyo(monkeypatch):
    """Run in Tokyo, so that the local zone can pass for neither New York nor UTC."""
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def at(year, month, day, hour=0, minute=0):
    return datetime(year, month, day, hour, minute, tzinfo=ET)


@pytest.fixture
def api(monkeypatch):
    """A fake FRED that serves DAYS in pages of two, and records each query."""
    queries = []

    def urlopen(url, timeout):
        assert url.startswith(releases.URL + "?") and timeout == 60
        query = dict(urllib.parse.parse_qsl(url.split("?", 1)[1]))
        queries.append(query)
        assert len(queries) <= 10, "the pages never end"
        start = int(query["offset"])
        page = DAYS[start : start + int(query["limit"])]
        reply = {"release_dates": [{"release_id": 50, "date": d} for d in page]}
        return io.BytesIO(json.dumps(reply).encode("utf-8"))

    monkeypatch.setattr(releases, "PAGE", 2)
    monkeypatch.setattr(releases.fred.urllib.request, "urlopen", urlopen)
    return queries


# The days


def test_the_days_are_read_in_pages_until_a_page_is_short(api):
    assert releases.dates(50, "k") == DAYS
    assert [q["offset"] for q in api] == ["0", "2", "4"]
    assert api[0] == {"release_id": "50", "api_key": "k", "file_type": "json",
                      "sort_order": "asc", "limit": "2", "offset": "0"}  # fmt: skip


def test_a_full_last_page_is_followed_by_an_empty_one(api):
    DAYS.append("2014-01-10")
    try:
        assert len(releases.dates(50, "k")) == 6
        assert [q["offset"] for q in api] == ["0", "2", "4", "6"]
    finally:
        DAYS.pop()


# The bars


def test_a_release_is_at_its_usual_time_in_new_york_in_summer_and_in_winter():
    bars = releases.bars(DAYS, 50)
    assert bars[2].time == "2013-10-22T12:30:00+00:00"  # 08:30 EDT
    assert bars[4].time == "2013-12-06T13:30:00+00:00"  # 08:30 EST
    assert releases.bars(["2013-12-10"], 192)[0].time == "2013-12-10T15:00:00+00:00"  # JOLTS
    assert releases.bars(["2013-12-16"], 13)[0].time == "2013-12-16T14:15:00+00:00"  # G.17


def test_a_day_is_known_from_midnight_in_new_york_on_the_day_before():
    bar = releases.bars(["2013-10-22"], 50)[0]
    assert bar.values == {"released": 1.0, KNOWN: at(2013, 10, 21).timestamp()}
    assert releases.known(datetime(2013, 12, 6).date()) == at(2013, 12, 5).timestamp()


def test_the_bars_are_one_per_day_in_order():
    bars = releases.bars(["2013-11-08", "2013-08-02", "2013-11-08"], 50)
    assert [b.time[:10] for b in bars] == ["2013-08-02", "2013-11-08"]


def test_a_rescheduled_release_is_not_seen_before_its_new_day_was_announced(tmp_path):
    store, source = Store(tmp_path), Source("macro-calendar", "release.50")
    store.record(source, releases.bars(DAYS, 50), datetime(2026, 11, 28, tzinfo=UTC))
    seen = [b.time[:10] for b in store.as_of(source, at(2013, 9, 30))]
    assert seen == ["2013-08-02", "2013-09-06"]  # no 4 October, and no 22 October yet
    assert store.as_of(source, at(2013, 10, 20, 23))[-1].time[:10] == "2013-09-06"
    assert store.as_of(source, at(2013, 10, 21))[-1].time[:10] == "2013-10-22"


def test_the_releases_include_those_the_issue_names_with_their_publisher():
    assert releases.RELEASES[10].name == "Consumer Price Index"
    assert releases.RELEASES[50].publisher == releases.BLS
    assert releases.RELEASES[53].publisher == releases.BEA
    assert all(r.at.tzinfo is None for r in releases.RELEASES.values())  # ET, by :func:`bars`


# The fetcher


def test_the_fetcher_pulls_a_release_with_fred_s_key(api, monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", "secret")
    bars = pull("release.50", "daily", None)
    assert len(bars) == 5 and {q["api_key"] for q in api} == {"secret"}
    assert {q["release_id"] for q in api} == {"50"}
    assert fetchers.FETCHERS["macro-calendar"] is pull


def test_a_release_without_a_key_is_skipped_before_any_request(api, monkeypatch):
    monkeypatch.delenv("FRED_API_KEY", raising=False)
    with pytest.raises(FetchSkipped, match="^no key: set FRED_API_KEY$"):
        pull("release.50", "daily", None)
    monkeypatch.setenv("FRED_API_KEY", "")
    with pytest.raises(FetchSkipped):
        pull("release.50", "daily", None)
    assert api == []


@pytest.mark.parametrize("symbol", ["release.999", "release.x", "release", "release.", "10"])
def test_a_release_outside_the_calendar_is_refused_before_any_request(api, monkeypatch, symbol):
    monkeypatch.setenv("FRED_API_KEY", "secret")
    with pytest.raises(ValueError, match=r"or release.<id> of releases.RELEASES$"):
        pull(symbol, "daily", None)
    assert api == []


# The releases read from their headline series (#1401)

# Each series' observations by month, with the day on which each first came out.
FIRST = {
    "HOUST": [("2013-08-01", "2013-09-18"), ("2013-09-01", "2013-12-18"),
              ("2013-10-01", "2013-12-18")],
    "AMTMNO": [("2024-11-01", "2025-01-06"), ("2024-09-01", "2024-11-04")],
    "NPPTTL": [("2022-05-01", "2022-06-02")],
    "ADPMNUSNERSA": [("2022-09-01", "2022-10-05")],
    "GACDFSA066MSFRBPHI": [("2015-10-01", "2015-10-15"), ("2015-11-01", "2015-11-19"),
                           ("2022-11-01", "2022-11-27")],
}  # fmt: skip


@pytest.fixture
def series(monkeypatch):
    """A fake FRED that serves FIRST, and records each query."""
    queries = []

    def urlopen(url, timeout):
        address, _, query = url.partition("?")
        assert address == releases.fred.URL and timeout == 60
        queries.append(dict(urllib.parse.parse_qsl(query)))
        rows = [{"date": m, "realtime_start": d} for m, d in FIRST[queries[-1]["series_id"]]]
        return io.BytesIO(json.dumps({"observations": rows}).encode("utf-8"))

    monkeypatch.setattr(releases.fred.urllib.request, "urlopen", urlopen)
    monkeypatch.setenv("FRED_API_KEY", "secret")
    return queries


def headline(**given):
    release = releases.Release("A survey", "A bank", datetime(2020, 1, 1, 8, 30).time())
    return releases.Headline(release, ("HOUST",), **given)


def test_the_first_days_ask_fred_for_first_releases_over_every_vintage(series):
    assert releases.first_days("HOUST", "k") == ["2013-09-18", "2013-12-18", "2013-12-18"]
    assert series == [{"series_id": "HOUST", "api_key": "k", "file_type": "json",
                       "output_type": "4", "realtime_start": "1776-07-04",
                       "realtime_end": "9999-12-31"}]  # fmt: skip


def test_a_day_that_gave_two_months_is_one_event(series):
    assert releases.headline_days(headline(), "k") == ["2013-09-18", "2013-12-18"]


def test_a_wrong_day_is_corrected_and_a_missed_day_is_added_in_order(series):
    fixed = headline(wrong={"2013-09-18": "2013-09-17"}, missed=("2013-11-26",))
    assert releases.headline_days(fixed, "k") == ["2013-09-17", "2013-11-26", "2013-12-18"]


def test_a_weekend_day_is_left_out(monkeypatch):
    days = ["1977-04-15", "1977-04-16", "1996-03-17", "1996-03-18"]  # Friday to Monday
    monkeypatch.setattr(releases, "first_days", lambda series, key: days)
    assert releases.headline_days(headline(), "k") == ["1977-04-15", "1996-03-18"]


def test_a_release_is_at_the_time_that_held_on_its_day():
    moved = headline(before=(date(2015, 11, 2), releases.TEN))
    days = ["2015-10-30", "2015-11-02", "2015-11-03"]
    hours = [datetime.fromisoformat(b.time).astimezone(ET).strftime("%H:%M")
             for b in releases.headline_bars(days, moved)]  # fmt: skip
    assert hours == ["10:00", "08:30", "08:30"]
    bar = releases.headline_bars(["2015-10-30"], headline())[0]
    assert bar.time == "2015-10-30T12:30:00+00:00"
    assert bar.values == {"released": 1.0, KNOWN: at(2015, 10, 29).timestamp()}


def test_the_fetcher_pulls_the_philadelphia_survey_with_its_corrections(series):
    times = [b.time for b in pull("release.philadelphia_fed", "daily", None)]
    assert times == ["2015-10-15T14:00:00+00:00", "2015-11-19T13:30:00+00:00",
                     "2022-11-17T13:30:00+00:00"]  # fmt: skip
    assert [q["api_key"] for q in series] == ["secret"]


def test_the_fetcher_adds_the_factory_orders_day_that_fred_missed(series):
    days = [b.time[:10] for b in pull("release.factory_orders", "daily", None)]
    assert days == ["2024-11-04", "2024-12-04", "2025-01-06"]


def test_adp_s_two_series_follow_each_other(series):
    times = [b.time for b in pull("release.adp_employment", "daily", None)]
    assert times == ["2022-06-02T12:15:00+00:00", "2022-10-05T12:15:00+00:00"]


def test_a_headline_release_without_a_key_is_skipped(series, monkeypatch):
    monkeypatch.delenv("FRED_API_KEY")
    with pytest.raises(FetchSkipped, match="^no key: set FRED_API_KEY$"):
        pull("release.housing_starts", "daily", None)
    assert series == []


def test_the_calendar_covers_names_and_ids_only():
    assert releases.covers("housing_starts") and releases.covers("50")
    assert not releases.covers("999") and not releases.covers("HOUST")
    assert not releases.covers("")
