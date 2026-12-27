"""EIA's weekly petroleum and gas storage reports as point-in-time events (#1397)."""

# Reads data: registry/tickers

import time as time_module
from datetime import UTC, date, datetime, time

import pytest

from open_familyoffice.data.macro import eia
from open_familyoffice.data.macro.energy import revisions
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN

NOW = datetime(2026, 12, 2, 20, tzinfo=UTC)


def _entry(folder: str, out: int, week: str) -> str:
    """One archive entry, as EIA's page writes it."""
    year = folder[:4]
    link = f"/petroleum/supply/weekly/archive/{year}/{folder}/wpsr_{folder}.php"
    return f'<td><a href="{link}">{out}</a></td>\n\t\t<td>{week}</td>\n'


def _table(rows: dict[str, list[tuple[str, str]]]) -> str:
    """A history table: each month's row, with its weeks' ends and values."""
    out = []
    for month, cells in rows.items():
        body = "".join(f"<td class='B5'>{d}&nbsp;</td>\n <td class='B3'>{v}&nbsp;&nbsp;</td>\n"
                       for d, v in cells)  # fmt: skip
        out.append(f"<tr>\n <td class='B6'>&nbsp;&nbsp;{month}</td>\n {body}</tr>\n")
    return "<table>" + "".join(out) + "</table>"


def _at(day: date, at: time) -> datetime:
    return datetime.combine(day, at, tzinfo=ET).astimezone(UTC)


def test_the_archive_gives_each_report_s_week_and_release_day():
    text = "".join([
        _entry("2026_11_25", 25, "20"),  # a usual Wednesday
        _entry("2026_11_12", 12, "6"),  # a holiday Thursday
        _entry("2023_11_03_data", 15, "3"),  # a folder named by its week, released later
        _entry("2023_11_15", 15, "10"),  # the second week released that day
        _entry("2026_10_07", 7, "9/2"),  # EIA's typo for the week that ended on 2 October
        _entry("2014_01_03", 3, "12/27"),  # a week that ended in the year before
        _entry("2026_11_25", 25, "20"),  # a repeat
    ])  # fmt: skip
    assert eia.wpsr_releases(text) == [
        (date(2013, 12, 27), date(2014, 1, 3)),
        (date(2023, 11, 3), date(2023, 11, 15)),
        (date(2023, 11, 10), date(2023, 11, 15)),
        (date(2026, 10, 2), date(2026, 10, 7)),
        (date(2026, 11, 6), date(2026, 11, 12)),
        (date(2026, 11, 20), date(2026, 11, 25)),
    ]
    assert eia.wpsr_releases("<html>no reports</html>") == []


def test_a_wpsr_s_time_is_never_early():
    assert eia.wpsr_time(date(2026, 11, 25)) == time(10, 30)  # Wednesday
    assert eia.wpsr_time(date(2026, 11, 12)) == time(12, 0)  # Thursday
    assert eia.wpsr_time(date(2013, 10, 21)) == time(17, 0)  # Monday: no record of a time
    assert eia.wpsr_time(date(2012, 12, 28)) == time(17, 0)  # Friday
    assert eia.wpsr_time(date(2008, 1, 9)) == time(10, 35)  # a Wednesday of 2008
    assert eia.wpsr_time(date(2008, 1, 3)) == time(12, 0)  # and a Thursday of it
    assert eia.wpsr_time(date(2009, 1, 7)) == time(10, 30)  # the day the time went back


def test_the_reports_before_the_archive_are_on_their_recorded_days():
    got = dict(eia.past_wpsr_releases())
    assert list(got) == sorted(got) and len(got) == 680
    assert min(got.items()) == (date(1998, 7, 10), date(1998, 7, 15))  # the first record
    assert max(got.items()) == (date(2011, 7, 22), date(2011, 7, 27))  # then the archive starts
    assert date(1998, 12, 25) not in got  # the one week with no record
    assert got[date(1999, 1, 1)] == date(1999, 1, 6)  # the weeks after it go on
    assert got[date(2002, 11, 22)] == date(2002, 11, 27)  # Wednesday, before Thanksgiving
    assert got[date(2008, 10, 10)] == date(2008, 10, 16)  # a holiday Thursday
    assert got[date(2010, 2, 5)] == date(2010, 2, 12)  # a Friday, after a snowstorm
    days = {date(year, *day) for year, moved in eia.PAST_MOVED.items() for day in moved}
    assert len(days) == 94 and days <= set(got.values())  # no exception is left unused


def test_the_schedule_page_gives_its_alternate_days_in_both_formats():
    old = ("<tr><td>11/25/2009</td><td>Wednesday</td><td>12:00 p.m.</td>"
           "<td>11/26/2009 (Thursday) is Thanksgiving Day</td></tr>")  # fmt: skip
    new = ("<td>December 29, 2025 - (Updated)</td><td>Monday</td><td>12:00&nbsp;p.m.</td>"
           "<td>November 13, 2026</td>\n<td>Friday</td>\n<td>10:30 a.m.</td>")  # fmt: skip
    assert eia.schedule_alternates(old + new) == {
        date(2009, 11, 25): time(12, 0),
        date(2025, 12, 29): time(12, 0),
        date(2026, 11, 13): time(10, 30),
    }
    assert eia.schedule_alternates("<p>The standard release time is 10:30 a.m.</p>") == {}


def test_an_alternate_takes_the_place_of_its_week_s_thursday():
    assert eia.usual_day(date(2026, 11, 25)) == date(2026, 11, 26)  # Wednesday: the day after
    assert eia.usual_day(date(2026, 11, 13)) == date(2026, 11, 12)  # Friday: the day before
    assert eia.usual_day(date(2025, 12, 29)) == date(2025, 12, 25)  # Monday: the Thursday before
    assert eia.usual_day(date(2026, 11, 12)) == date(2026, 11, 12)  # a Thursday is itself


def test_a_gas_report_is_on_the_thursday_after_its_week_unless_moved():
    weeks = [
        date(2026, 11, 6),
        date(2026, 11, 20),
        date(2025, 12, 19),
        date(2026, 11, 6),
        date(2026, 10, 1),
    ]  # a week that ends on a Thursday: its report is a week later
    alternates = {date(2026, 11, 25): time(12, 0),  # Thanksgiving
                  date(2025, 12, 24): time(12, 0), date(2025, 12, 29): time(12, 0)}  # fmt: skip
    got = eia.ngs_releases(weeks, alternates)
    assert [at.isoformat() for _, at in got][:2] == ["2025-12-29T17:00:00+00:00",
                                                    "2026-10-08T14:30:00+00:00"]  # fmt: skip
    assert got == [
        (date(2025, 12, 19), _at(date(2025, 12, 29), time(12, 0))),  # the later alternate
        (date(2026, 10, 1), _at(date(2026, 10, 8), time(10, 30))),
        (date(2026, 11, 6), _at(date(2026, 11, 12), time(10, 30))),
        (date(2026, 11, 20), _at(date(2026, 11, 25), time(12, 0))),
    ]
    # The later alternate counts whichever order the schedule lists them in.
    flipped = dict(reversed(list(alternates.items())))
    assert eia.ngs_releases(weeks, flipped) == eia.ngs_releases(weeks, alternates)


def test_a_gas_report_before_2010_is_at_the_end_of_its_ten_minutes():
    weeks = [date(2009, 12, 25), date(2010, 1, 1), date(2002, 6, 28), date(2003, 9, 5)]
    assert eia.ngs_releases(weeks, eia.PAST_ALTERNATES) == [
        (date(2002, 6, 28), _at(date(2002, 7, 3), time(16, 30))),  # before the 4th of July
        (date(2003, 9, 5), _at(date(2003, 9, 11), time(11, 25))),  # late on its usual day
        (date(2009, 12, 25), _at(date(2009, 12, 31), time(10, 40))),
        (date(2010, 1, 1), _at(date(2010, 1, 7), time(10, 30))),
    ]


def test_a_snowstorm_moved_the_gas_report_of_february_2010_to_friday():
    weeks = [date(2010, 1, 29), date(2010, 2, 5), date(2010, 2, 12)]
    assert [at.isoformat() for _, at in eia.ngs_releases(weeks, eia.PAST_ALTERNATES)] == [
        "2010-02-04T15:30:00+00:00", "2010-02-12T15:30:00+00:00", "2010-02-18T15:30:00+00:00",
    ]  # fmt: skip


def test_every_past_alternate_moves_a_thursday_by_at_most_four_days():
    on_the_day = date(2003, 9, 11)  # only its time moved
    for day in eia.PAST_ALTERNATES.keys() - {on_the_day}:
        assert 0 < abs((eia.usual_day(day) - day).days) <= 4


def test_the_history_table_gives_each_week_s_value():
    text = _table({
        "2025-Dec": [("12/19", "3,579"), ("01/02", "3,413")],  # a week of the next year
        "2026-Jan": [("01/09", "NA"), ("01/16", "W"), ("01/23", "-12.5")],
        "2026-Feb": [],
    })  # fmt: skip
    assert eia.history(text) == [
        (date(2025, 12, 19), 3579.0), (date(2026, 1, 2), 3413.0), (date(2026, 1, 23), -12.5),
    ]  # fmt: skip


def _pages() -> eia.Pages:
    weeks = [date(2023, 10, 27), date(2023, 11, 3), date(2023, 11, 10), date(2023, 11, 24)]
    released = [
        (date(2023, 10, 27), _at(date(2023, 11, 1), time(10, 30))),
        (date(2023, 11, 3), _at(date(2023, 11, 15), time(10, 30))),
        (date(2023, 11, 10), _at(date(2023, 11, 15), time(10, 30))),
        (date(2023, 11, 24), _at(date(2023, 11, 29), time(10, 30))),
        (date(2026, 12, 4), _at(date(2026, 12, 9), time(10, 30))),  # still to come
    ]
    crude = dict(zip(weeks, [100.0, 103.0, 101.0, 90.0], strict=True))
    storage = {date(2023, 10, 20): 5.0, date(2023, 10, 27): 7.0}
    values = {symbol: {week: [(week, value)] for week, value in series.items()}
              for symbol, series in (("wpsr.crude", crude), ("ngs.storage", storage))}  # fmt: skip
    gas = [(date(2023, 10, 27), _at(date(2023, 11, 2), time(10, 30)))]
    return eia.Pages({eia.WPSR: released, eia.NGS: gas}, values)


def test_a_release_series_is_known_from_the_day_before():
    out = eia.bars(_pages(), eia.WPSR, eia.RELEASE, NOW)
    assert [b.time for b in out] == ["2023-11-01T14:30:00+00:00", "2023-11-15T15:30:00+00:00",
                                     "2023-11-29T15:30:00+00:00"]  # fmt: skip
    first = out[0].values
    assert first["released"] == 1.0
    assert first[KNOWN] == datetime(2023, 10, 31, tzinfo=ET).timestamp()


def test_a_number_is_known_at_its_release_with_its_change():
    out = eia.bars(_pages(), eia.WPSR, "crude", NOW)
    assert [b.time for b in out] == ["2023-11-01T14:30:00+00:00", "2023-11-15T15:30:00+00:00",
                                     "2023-11-29T15:30:00+00:00"]  # fmt: skip
    first = _at(date(2023, 11, 1), time(10, 30)).timestamp()
    assert out[0].values == {"stocks": 100.0, KNOWN: first}
    assert out[1].values["stocks"] == 101.0 and out[1].values["change"] == -2.0  # the later week
    assert "change" not in out[2].values  # its week before is missing, so no change is given
    assert out[1].values[KNOWN] == _at(date(2023, 11, 15), time(10, 30)).timestamp()


def test_a_number_with_no_release_is_left_out():
    out = eia.bars(_pages(), eia.NGS, "storage", NOW)
    assert len(out) == 1 and out[0].values["stocks"] == 7.0 and out[0].values["change"] == 2.0


def test_a_release_still_to_come_is_not_kept():
    early = datetime(2023, 11, 15, 15, 29, tzinfo=UTC)
    assert len(eia.bars(_pages(), eia.WPSR, eia.RELEASE, early)) == 1
    assert len(eia.bars(_pages(), eia.WPSR, eia.RELEASE, early.replace(minute=30))) == 2


def test_an_unknown_series_is_refused():
    names = (
        "wpsr.release, ngs.release, wpsr.crude, wpsr.gasoline, wpsr.distillate, "
        "wpsr.cushing, ngs.storage"
    )
    with pytest.raises(ValueError, match=f"^'wpsr.propane' is not one of {names}$"):
        eia.bars(_pages(), eia.WPSR, "propane", NOW)
    with pytest.raises(ValueError, match="ngs.storage"):
        eia.bars(_pages(), eia.NGS, "crude", NOW)


@pytest.fixture
def utc_zone(monkeypatch):
    """Run in UTC, so that a time with no zone is not read as ET by chance."""
    monkeypatch.setenv("TZ", "UTC")
    time_module.tzset()
    yield
    monkeypatch.undo()
    time_module.tzset()


@pytest.mark.usefixtures("utc_zone")
def test_read_joins_the_pages(monkeypatch):
    pages = {
        eia.ARCHIVE: _entry("2026_11_25", 25, "20"),
        eia.SCHEDULE: "<td>November 25, 2026</td> <td>Wednesday</td> <td>12:00 p.m.</td>",
        eia.NGS_BEFORE: _table({
            "2002-Apr": [("04/26", "4")],
            "2002-May": [("05/03", "5")],
            "2009-Dec": [("01/01", "7")],
        }),
    }  # fmt: skip
    for symbol, s in eia.SERIES.items():
        pages[s.url] = _table({"2026-Nov": [("11/20", "1")]})
        if symbol == "wpsr.crude":
            pages[s.url] = _table({"2016-Sep": [("09/30", "2")]})
        if symbol == "ngs.storage":
            pages[s.url] = _table({"2009-Dec": [("01/01", "6")],
                                   "2026-Nov": [("11/13", "2"), ("11/20", "3")]})  # fmt: skip
    noted = {date(2026, 11, 13): (9.0, "The reported revision caused the stocks to change.")}
    monkeypatch.setattr(revisions, "first_values", lambda book: noted if book == b"book" else {})
    pages = {url: text.encode() for url, text in pages.items()} | {revisions.WORKBOOK: b"book"}
    got = eia.read(pages.__getitem__)
    assert got.released[eia.WPSR][-1][1].isoformat() == "2026-11-25T15:30:00+00:00"
    assert got.released[eia.WPSR][0] == (date(1998, 7, 10), _at(date(1998, 7, 15), time(10, 30)))
    assert [week for week, _ in got.released[eia.WPSR]] == [
        *(week for week, _ in eia.past_wpsr_releases()), date(2026, 11, 20)]  # fmt: skip
    assert got.editions["ngs.storage"] == {
        date(2002, 4, 26): [(date(2002, 4, 26), 4.0)],
        date(2002, 5, 3): [(date(2002, 5, 3), 5.0)],
        date(2010, 1, 1): [(date(2010, 1, 1), 7.0), (revisions.REGIONS, 6.0)],
        date(2026, 11, 13): [(date(2026, 11, 13), 9.0), (date(2026, 11, 20), 2.0)],
        date(2026, 11, 20): [(date(2026, 11, 20), 3.0)],
    }
    # The week before EIA's first report gives that report's change, but has no report itself.
    assert got.released[eia.NGS] == [
        (date(2002, 5, 3), _at(date(2002, 5, 9), time(10, 40))),
        (date(2010, 1, 1), _at(date(2010, 1, 7), time(10, 30))),
        (date(2026, 11, 13), _at(date(2026, 11, 19), time(10, 30))),
        (date(2026, 11, 20), _at(date(2026, 11, 25), time(12, 0))),
    ]
    assert got.editions["wpsr.cushing"] == {date(2026, 11, 20): [(date(2026, 11, 20), 1.0)]}
    assert got.editions["wpsr.crude"] == {
        date(2016, 9, 30): [(date(2016, 9, 30), 30634.0), (date(2016, 10, 7), 2.0)]
    }


def test_read_keeps_the_past_alternates_beside_the_live_page(monkeypatch):
    monkeypatch.setattr(
        eia, "PAST_ALTERNATES", {date(2002, 7, 3): time(16, 30), date(2026, 11, 13): time(10, 30)}
    )
    old = _table({"2002-Jun": [("06/28", "1")]})
    monkeypatch.setattr(revisions, "first_values", lambda book: {})
    # A byte that is not UTF-8 is replaced, and the page is still read.
    pages = {eia.ARCHIVE: b"", eia.SCHEDULE: b"\xff", eia.NGS_BEFORE: old.encode(),
             revisions.WORKBOOK: b""}  # fmt: skip
    for s in eia.SERIES.values():
        pages[s.url] = _table({"2026-Nov": [("11/06", "1")]}).encode()
    got = eia.read(pages.__getitem__)
    assert got.released[eia.NGS] == [
        (date(2002, 6, 28), _at(date(2002, 7, 3), time(16, 30))),
        (date(2026, 11, 6), _at(date(2026, 11, 13), time(10, 30))),
    ]


def test_load_reads_the_pages_once_an_hour(monkeypatch):
    calls = []
    monkeypatch.setattr(eia, "read", lambda get: calls.append(get) or eia.Pages({}, {}))
    monkeypatch.setattr(eia, "_CACHE", {})
    first = eia.load(str, NOW)
    assert eia.load(str, NOW.replace(minute=59)) is first and len(calls) == 1
    eia.load(str, NOW.replace(hour=21))
    assert calls == [str, str] and list(eia._CACHE) == ["2026-12-02T21"]


def test_fetch_asks_with_the_project_s_agent(monkeypatch):
    seen = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

    def urlopen(req, timeout):
        seen.append((req.full_url, req.get_header("User-agent"), timeout))
        return Response()

    monkeypatch.setattr(eia.urllib.request, "urlopen", urlopen)
    read = []
    monkeypatch.setattr(eia.web, "read", lambda r, what: read.append((r, what)) or b"\xc3\xa9\xff")
    assert eia.fetch("https://example.test/x") == b"\xc3\xa9\xff"
    assert isinstance(read[0][0], Response) and read[0][1] == "eia"
    assert seen == [("https://example.test/x", web.AGENT, 120)]


def test_the_macro_calendar_reads_an_eia_series(monkeypatch):
    from open_familyoffice.data.markets import fetchers

    asked = []
    monkeypatch.setattr(eia, "load", lambda get, now: asked.append((get, now)) or _pages())
    before = datetime.now(UTC)
    assert len(fetchers.macro_calendar("wpsr.crude", "daily", None)) == 3
    after = datetime.now(UTC)
    assert len(fetchers.macro_calendar("ngs.release", "daily", None)) == 1
    assert asked[0][0] is eia.fetch
    assert before <= asked[0][1] <= after
    with pytest.raises(ValueError, match="ngs.propane"):
        fetchers.macro_calendar("ngs.propane", "daily", None)


def test_every_series_has_a_ticker():
    from pathlib import Path

    import yaml

    symbols = {s["symbol"] for p in Path("registry/tickers").glob("*.yaml")
               for s in yaml.safe_load(p.read_text()).get("sources", [])
               if s["dataset"] == "macro-calendar"}  # fmt: skip
    assert {f"{eia.WPSR}.{eia.RELEASE}", f"{eia.NGS}.{eia.RELEASE}", *eia.SERIES} <= symbols
