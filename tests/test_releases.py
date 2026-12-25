"""FRED's release calendar: the days each economic release came out, point-in-time (#577)."""

import io
import json
import time
import urllib.parse
from datetime import UTC, datetime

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
