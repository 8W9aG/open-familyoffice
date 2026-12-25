"""The CFTC's Commitments of Traders as point-in-time positions (#1398)."""

import json
import urllib.parse
from datetime import UTC, date, datetime, time, timedelta

import pytest

from open_familyoffice.data.macro import cot, releases
from open_familyoffice.data.macro import cot_calendar as cal
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN

NOW = datetime(2026, 12, 3, 12, tzinfo=UTC)


def _et(day: date, at: time = cal.USUAL) -> datetime:
    return datetime.combine(day, at, tzinfo=ET)


def _row(day: str, **columns: str) -> dict[str, str]:
    return {cot.DATE: f"{day}T00:00:00.000", **columns}


def test_positions_keep_the_numbers_and_their_nets():
    row = {"open_interest_all": "100", "noncomm_positions_long_all": "40",
           "noncomm_positions_short_all": " 15 ", "comm_positions_long_all": "",
           "comm_positions_short_all": "30", "nonrept_positions_long_all": "-2.5",
           "noncomm_postions_spread_all": "n/a"}  # fmt: skip
    assert cot.positions(row, cot.REPORTS[cot.LEGACY]) == {
        "open_interest": 100.0, "noncomm_long": 40.0, "noncomm_short": 15.0,
        "comm_short": 30.0, "nonrept_long": -2.5, "noncomm_net": 25.0,
    }  # fmt: skip
    assert cot.positions({}, cot.REPORTS[cot.TFF]) == {}


def test_bars_are_at_each_release_and_known_from_it():
    rows = [_row("2026-11-17", open_interest_all="1"), _row("2026-11-10", open_interest_all="2"),
            _row("2026-11-17", open_interest_all="3"),  # a repeated date keeps its last row
            _row("2026-11-24", open_interest_all="4"),
            _row("1990-12-31", open_interest_all="5")]  # before the first report kept  # fmt: skip
    days = [date(2026, 11, 16), date(2026, 11, 20), date(2026, 11, 30)]
    out = cot.bars(rows, cot.REPORTS[cot.LEGACY], days, NOW)
    expected = [_et(date(2026, 11, 16)), _et(date(2026, 11, 20)), _et(date(2026, 11, 30))]
    assert [b.time for b in out] == [at.astimezone(UTC).isoformat() for at in expected]
    values = zip((2.0, 3.0, 4.0), expected, strict=True)
    assert [b.values for b in out] == [{"open_interest": v, KNOWN: at.timestamp()}
                                       for v, at in values]  # fmt: skip
    # Only the bars after the last one, and none still to come.
    later = cot.bars(rows, cot.REPORTS[cot.LEGACY], days, NOW, last=out[1].time)
    assert [b.time for b in later] == [out[2].time]
    early = datetime(2026, 11, 30, 20, 29, tzinfo=UTC)  # a minute before 15:30 ET
    assert len(cot.bars(rows, cot.REPORTS[cot.LEGACY], days, early)) == 2
    assert len(cot.bars(rows, cot.REPORTS[cot.LEGACY], days, early.replace(minute=30))) == 3


def test_reports_released_together_make_one_bar_of_the_latest():
    rows = [_row("2013-10-08", open_interest_all="1"), _row("2013-10-15", open_interest_all="2")]
    (bar,) = cot.bars(rows, cot.REPORTS[cot.LEGACY], [], NOW)  # both on 1 November 2013
    assert bar.time == _et(date(2013, 11, 1), cal.UNKNOWN).astimezone(UTC).isoformat()
    assert bar.values["open_interest"] == 2.0


def test_a_backfilled_report_is_known_only_from_its_history_s_release():
    rows = [_row("2008-06-03", m_money_positions_long_all="5"),
            _row("2010-11-30", dealer_positions_long_all="6")]  # fmt: skip
    (old,) = cot.bars(rows[:1], cot.REPORTS[cot.DISAGG], [], NOW)
    assert old.time == _et(date(2008, 6, 6)).astimezone(UTC).isoformat()
    assert old.values[KNOWN] == _et(date(2010, 5, 7), cal.UNKNOWN).timestamp()
    tff = cot.bars(rows, cot.REPORTS[cot.TFF], [date(2010, 12, 3)], NOW)
    assert [b.values[KNOWN] for b in tff] == [_et(date(2010, 12, 3), cal.UNKNOWN).timestamp()] * 2
    legacy = cot.bars(rows[:1], cot.REPORTS[cot.LEGACY], [], NOW)
    assert legacy[0].values[KNOWN] == _et(date(2008, 6, 6)).timestamp()


def test_a_new_report_that_comes_late_is_known_when_the_tick_saw_it():
    rows = [_row("2026-12-16", open_interest_all="1"), _row("2026-12-21", open_interest_all="2")]
    days = [date(2026, 12, 18), date(2026, 12, 23)]
    on_time = datetime(2026, 12, 23, 21, tzinfo=UTC)
    out = cot.bars(rows, cot.REPORTS[cot.LEGACY], days, on_time)
    assert [KNOWN in b.values for b in out] == [True, True]
    late = datetime(2026, 12, 25, tzinfo=UTC)  # over a day after 23 December's release
    out = cot.bars(rows, cot.REPORTS[cot.LEGACY], days, late)
    assert [KNOWN in b.values for b in out] == [True, False]  # 16 December was checked
    assert out[1].values == {"open_interest": 2.0}
    edge = _et(date(2026, 12, 23)).astimezone(UTC) + cot.LATE
    assert KNOWN in cot.bars(rows, cot.REPORTS[cot.LEGACY], days, edge)[1].values
    assert cot.release_bars([date(2026, 12, 21)], days, late) == []
    assert len(cot.release_bars([date(2026, 12, 21)], days, edge)) == 1


def test_release_bars_are_known_from_the_day_before():
    reports = [date(2026, 11, 17), date(2026, 11, 24), date(2026, 11, 24), date(2026, 12, 1)]
    days = [date(2026, 11, 20), date(2026, 11, 30), date(2026, 12, 4)]
    out = cot.release_bars(reports, days, NOW)  # 4 December is still to come
    assert [b.time for b in out] == [_et(d).astimezone(UTC).isoformat()
                                     for d in (date(2026, 11, 20), date(2026, 11, 30))]  # fmt: skip
    assert out[1].values == {"released": 1.0, KNOWN: releases.known(date(2026, 11, 30))}
    assert cot.release_bars([date(1990, 1, 15)], days, NOW) == []
    at = _et(date(2026, 11, 30)).astimezone(UTC)  # a release at the pull's own time
    assert len(cot.release_bars(reports, days, at)) == 2
    assert len(cot.release_bars(reports, days, at - timedelta(seconds=1))) == 1


def test_a_release_with_no_notice_is_known_only_at_its_time():
    reports = [date(2000, 12, 26), date(2001, 1, 2), date(2023, 1, 31)]
    out = cot.release_bars(reports, [], NOW)
    assert [b.values[KNOWN] for b in out] == [
        releases.known(date(2001, 1, 5)),  # the weekly rule: known the day before
        _et(date(2001, 1, 9), cal.UNKNOWN).timestamp(),  # the bound for 2000: at its time
        _et(date(2023, 2, 24), cal.UNKNOWN).timestamp(),  # the ION incident: on the day
    ]


# The live schedule page, with this year's last releases.
LIVE = "<h2>2026 Release Schedule</h2><p>Month Dates</p><p>November 16* 20 30*</p>"


class Pages:
    """A fake CFTC: the schedule page, and the API's replies, with every URL it was asked."""

    def __init__(self, rows: dict[str, list[dict[str, str]]]):
        self.rows, self.asked = rows, []

    def __call__(self, url: str) -> str:
        self.asked.append(url)
        if url == cot.SCHEDULE:
            return LIVE
        resource = url.split("/resource/")[1].split(".json")[0]
        return json.dumps(self.rows[resource])


def _params(url: str) -> dict[str, str]:
    return dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))


@pytest.fixture(autouse=True)
def _empty_cache():
    cot._CACHE.clear()


def test_the_schedule_is_read_once_an_hour(monkeypatch):
    monkeypatch.setattr(cot, "past_days", lambda: [date(2025, 12, 29)])
    get = Pages({})
    first = cot.schedule(get, NOW)
    assert first[0] == date(2025, 12, 29) and date(2026, 11, 30) in first
    assert cot.schedule(get, NOW.replace(minute=59)) == first
    assert get.asked == [cot.SCHEDULE]
    cot.schedule(get, NOW.replace(hour=13))
    assert get.asked == [cot.SCHEDULE] * 2


def test_a_market_s_series_asks_for_its_code_from_where_it_starts():
    get = Pages({"6dca-aqww": [_row("2026-11-24", open_interest_all="9")],
                 "gpe5-46if": [_row("2026-11-24", lev_money_positions_long="3",
                                    lev_money_positions_short="1")]})  # fmt: skip
    (bar,) = cot.pull_symbol("legacy.GC", None, get, NOW)
    assert bar.values["open_interest"] == 9.0
    params = _params(get.asked[-1])
    assert (
        params["$where"] == "cftc_contract_market_code = '088691' AND "
        "report_date_as_yyyy_mm_dd >= '1991-01-01'"
    )
    assert params["$limit"] == "50000"
    assert params["$order"] == cot.DATE and "$select" not in params and "$group" not in params
    cot.pull_symbol("legacy.6E", None, get, NOW)  # the ECU before the euro
    assert _params(get.asked[-1])["$where"].endswith(">= '1999-01-01'")
    (tff,) = cot.pull_symbol("tff.6E", None, get, NOW)
    assert tff.values["lev_net"] == 2.0
    last = _et(date(2026, 11, 20)).astimezone(UTC).isoformat()
    cot.pull_symbol("legacy.GC", last, get, NOW)  # two weeks before the last release
    assert _params(get.asked[-1])["$where"].endswith(">= '2026-11-06'")
    newest = _et(date(2026, 11, 30)).astimezone(UTC).isoformat()
    assert cot.pull_symbol("legacy.GC", newest, get, NOW) == []  # nothing after the last bar


def test_the_release_series_reads_the_legacy_report_s_dates():
    get = Pages({"6dca-aqww": [_row("2026-11-17"), _row("2026-11-24")]})
    out = cot.pull_symbol("release", None, get, NOW)
    assert [b.time for b in out] == [_et(d).astimezone(UTC).isoformat()
                                     for d in (date(2026, 11, 20), date(2026, 11, 30))]  # fmt: skip
    params = _params(get.asked[-1])
    assert (params["$select"], params["$group"]) == (cot.DATE, cot.DATE)
    assert params["$where"] == "report_date_as_yyyy_mm_dd >= '1991-01-01'"
    assert cot.pull_symbol("release", out[0].time, get, NOW) == out[1:]
    assert cot.pull_symbol("release", out[1].time, get, NOW) == []


@pytest.mark.parametrize("symbol", ["legacy.XX", "tff.GC", "disagg.ES", "other.GC", "GC", ""])
def test_an_unknown_series_is_refused(symbol):
    with pytest.raises(ValueError, match="is not one of release, legacy.GC, disagg.GC"):
        cot.pull_symbol(symbol, None, Pages({}), NOW)


def test_pull_reads_the_cftc_now(monkeypatch):
    seen = {}

    def fake(symbol, last, get, now):
        seen.update(symbol=symbol, last=last, get=get, zone=now.tzinfo)
        return []

    monkeypatch.setattr(cot, "pull_symbol", fake)
    assert cot.pull("legacy.GC", "daily", "2026-11-20T20:30:00+00:00") == []
    assert seen == {"symbol": "legacy.GC", "last": "2026-11-20T20:30:00+00:00",
                    "get": cot.fetch, "zone": UTC}  # fmt: skip


def test_fetch_names_the_project_and_reads_the_reply(monkeypatch):
    class Reply:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def read(self, n):
            return b"caf\xff"[:n]  # not UTF-8

    asked = {}

    def urlopen(request, timeout):
        asked.update(url=request.full_url, agent=request.get_header("User-agent"),
                     timeout=timeout)  # fmt: skip
        return Reply()

    monkeypatch.setattr(cot.urllib.request, "urlopen", urlopen)
    assert cot.fetch(cot.SCHEDULE) == "caf\ufffd"  # replaced, not refused
    assert asked == {"url": cot.SCHEDULE, "agent": web.AGENT, "timeout": 120}
    monkeypatch.setattr(web, "MAX_BYTES", 3)
    with pytest.raises(ValueError, match=r"^cftc: the reply is over 3 bytes$"):
        cot.fetch(cot.SCHEDULE)
