"""USDA's main crop reports as point-in-time events (#1402)."""

# Reads data: registry/tickers

import io
import json
import time as time_module
from datetime import UTC, date, datetime
from pathlib import Path

import pytest
import yaml

from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.macro.usda import reports as usda
from open_familyoffice.data.markets import fetchers, web
from open_familyoffice.store.store import KNOWN

NOW = datetime(2026, 12, 27, tzinfo=UTC)


@pytest.fixture(autouse=True)
def tokyo(monkeypatch):
    """Run in Tokyo, so that the local zone can pass for neither New York nor UTC."""
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time_module.tzset()
    yield
    monkeypatch.undo()
    time_module.tzset()


def _api(pages: list[list[str]], source: str = "wasde"):
    """A fake ESMIS that serves ``pages`` of days for one report, and records each URL."""
    asked = []

    def get(url: str):
        asked.append(url)
        page = int(url.rsplit("=", 1)[1])
        assert url == usda.API.format(source, page)
        results = [{"release_datetime": f"{d}T12:00:00+0000"} for d in pages[page]]
        return {"pager": {"total_pages": len(pages)}, "results": results}

    return get, asked


def _known(bar) -> datetime:
    return datetime.fromtimestamp(bar.values[KNOWN], ET)


# The list


def test_a_first_pull_reads_every_page():
    get, asked = _api([["2026-12-10", "2026-11-10"], ["1995-01-31", "2026-10-09"], ["2026-09-11"]])
    found = usda.listed("wasde", None, get)
    assert [str(d) for d in found] == ["2026-12-10", "2026-11-10", "1995-01-31", "2026-10-09",
                                       "2026-09-11"]  # fmt: skip
    assert len(asked) == 3


def test_a_later_pull_stops_after_the_page_with_the_newest_day_and_not_at_an_old_one():
    pages = [["2026-12-10", "1995-01-31"], ["2026-11-10", "2026-10-09"], ["2026-09-11"]]
    get, asked = _api(pages)
    assert len(usda.listed("wasde", date(2026, 11, 10), get)) == 4
    assert len(asked) == 2


def test_a_list_that_never_ends_is_refused(monkeypatch):
    monkeypatch.setattr(web, "MAX_PAGES", 2)
    get, asked = _api([["2026-12-10"], ["2026-11-10"], ["2026-10-09"]])
    with pytest.raises(ValueError, match="USDA wasde"):
        usda.listed("wasde", None, get)
    assert len(asked) == 2


# The days


def test_only_the_first_release_of_a_month_counts_and_none_before_the_start():
    found = [date(2008, 10, 28), date(2008, 10, 10), date(1996, 1, 16), date(1995, 12, 12),
             date(2008, 10, 10), date(1996, 1, 1)]  # fmt: skip
    assert usda.days("wasde", found) == [date(1996, 1, 1), date(2008, 10, 10)]


def test_crop_progress_counts_once_a_week_across_a_new_year():
    found = [date(2024, 12, 30), date(2025, 1, 2), date(2025, 1, 6), date(2025, 1, 7)]
    assert usda.days("crop_progress", found) == [date(2024, 12, 30), date(2025, 1, 6)]


def test_a_notice_of_a_delay_does_not_stand_for_the_report():
    found = [date(2012, 10, 28), date(2012, 10, 29), date(2012, 10, 31)]
    assert usda.days("crop_progress", found) == [date(2012, 10, 31)]
    assert usda.days("wasde", [date(2001, 9, 11), date(2001, 9, 14)]) == [date(2001, 9, 14)]
    assert usda.days("grain_stocks", [date(2019, 1, 11), date(2019, 2, 8)]) == [date(2019, 2, 8)]


def test_a_wrong_day_is_the_day_that_the_document_states():
    assert usda.days("wasde", [date(2000, 4, 1)]) == [date(2000, 4, 11)]
    assert usda.days("crop_progress", [date(2001, 4, 23), date(2001, 4, 24)]) == [
        date(2001, 4, 23), date(2001, 4, 30)]  # fmt: skip
    assert usda.days("prospective_plantings", [date(2000, 4, 1)]) == [date(2000, 4, 1)]


# The bars


@pytest.mark.parametrize(("series", "day", "time"), [
    ("wasde", date(2012, 12, 11), "2012-12-11T13:30:00+00:00"),  # 08:30 EST
    ("wasde", date(2013, 1, 11), "2013-01-11T17:00:00+00:00"),  # 12:00 EST
    ("grain_stocks", date(2026, 6, 30), "2026-06-30T16:00:00+00:00"),  # 12:00 EDT
    ("prospective_plantings", date(2012, 3, 30), "2012-03-30T12:30:00+00:00"),
    ("crop_progress", date(2004, 6, 28), "2004-06-28T20:00:00+00:00"),  # 16:00 EDT
])  # fmt: skip
def test_a_release_is_at_its_usual_time_in_new_york(series, day, time):
    (bar,) = usda.bars(series, [day], NOW)
    assert bar.time == time and bar.values["released"] == 1.0


def test_a_release_is_known_from_the_start_of_the_day_before():
    (bar,) = usda.bars("wasde", [date(2026, 12, 10)], NOW)
    assert set(bar.values) == {"released", KNOWN}
    assert _known(bar) == datetime(2026, 12, 9, tzinfo=ET)


def test_a_release_with_no_notice_is_known_only_at_its_time():
    (bar,) = usda.bars("crop_progress", [date(2018, 9, 11)], NOW)
    assert _known(bar) == datetime(2018, 9, 11, 16, tzinfo=ET)
    (other,) = usda.bars("wasde", [date(2018, 9, 11)], NOW)  # the list is Crop Progress's own
    assert _known(other) == datetime(2018, 9, 10, tzinfo=ET)


def test_a_release_counts_from_its_time_on():
    at = datetime(2026, 12, 10, 12, tzinfo=ET)
    assert len(usda.bars("wasde", [date(2026, 12, 10)], at)) == 1
    assert usda.bars("wasde", [date(2026, 12, 10)], at.replace(hour=11)) == []
    assert usda.bars("wasde", [], NOW) == []


# The pull


def test_fetch_waits_and_asks_with_the_project_s_agent(monkeypatch):
    seen = []

    def urlopen(request, timeout):
        seen.append((request.full_url, request.get_header("User-agent"), timeout))
        return io.BytesIO(b'{"a": 1}')

    monkeypatch.setattr(usda.clock, "sleep", seen.append)
    monkeypatch.setattr(usda.urllib.request, "urlopen", urlopen)
    assert usda.fetch("https://example.test/x") == {"a": 1}
    assert seen == [10.0, ("https://example.test/x", web.AGENT, 60)]


def test_fetch_names_the_source_of_a_reply_that_is_too_large(monkeypatch):
    monkeypatch.setattr(usda.clock, "sleep", lambda _: None)
    monkeypatch.setattr(usda.urllib.request, "urlopen", lambda *_, **__: io.BytesIO(b"{}    "))
    monkeypatch.setattr(web, "MAX_BYTES", 3)
    with pytest.raises(ValueError, match="usda"):
        usda.fetch("https://example.test/x")


def test_a_pull_reads_on_from_the_newest_bar_s_day_in_new_york():
    get, asked = _api([["2026-11-30"], ["2026-11-23"], ["2026-11-16"]], "CropProg")
    # 01:00 UTC on the 24th is still the 23rd in New York.
    got = usda.pull("crop_progress", "2026-11-24T01:00:00+00:00", get)
    assert [b.time[:10] for b in got] == ["2026-11-23", "2026-11-30"]
    assert len(asked) == 2
    assert len(usda.pull("crop_progress", None, get)) == 3


def test_a_pull_leaves_out_a_release_still_to_come():
    get, _ = _api([["2999-01-10", "2026-12-10"]])
    assert [b.time[:10] for b in usda.pull("wasde", None, get)] == ["2026-12-10"]


def test_an_unknown_series_is_refused_with_the_names():
    with pytest.raises(ValueError, match=r"^'usda\.acreage' is not one of usda\.wasde, usda\.crop"):
        usda.pull("acreage", None)


def test_the_macro_calendar_reads_a_usda_series(monkeypatch):
    reply = {"pager": {"total_pages": 1}, "results": [
        {"release_datetime": "2026-12-10T12:00:00+0000"}]}  # fmt: skip
    monkeypatch.setattr(usda.clock, "sleep", lambda _: None)
    monkeypatch.setattr(usda.urllib.request, "urlopen",
                        lambda *_, **__: io.BytesIO(json.dumps(reply).encode()))  # fmt: skip
    (bar,) = fetchers.macro_calendar("usda.wasde", "daily", None)
    assert bar.time == "2026-12-10T17:00:00+00:00"


def test_every_series_has_a_ticker():
    symbols = {s["symbol"] for p in Path("registry/tickers").glob("*.yaml")
               for s in yaml.safe_load(p.read_text()).get("sources", [])
               if s["dataset"] == "macro-calendar"}  # fmt: skip
    assert {f"{usda.FAMILY}.{name}" for name in usda.REPORTS} <= symbols
