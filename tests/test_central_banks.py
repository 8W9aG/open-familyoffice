"""Five central banks' policy decisions as point-in-time events (#1399)."""

# Reads data: registry/tickers

import email.message
import io
import urllib.error
import zipfile
from datetime import UTC, date, datetime, time

import pytest

from open_familyoffice.data.macro import bank_pages, boj_pages
from open_familyoffice.data.macro import central_bank_pages as pages
from open_familyoffice.data.macro import central_banks as cb
from open_familyoffice.data.macro.central_banks import BOC, BOE, BOJ, ECB, RBA, Decision
from open_familyoffice.data.macro.fomc import NONE_KNOWN
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN

NOW = datetime(2026, 12, 3, 12, tzinfo=UTC)


def _at(bank: str, day: date) -> float:
    return cb.moment(bank, day, time(0)).timestamp()


def _utc(bank: str, day: date, at: time) -> str:
    return cb.moment(bank, day, at).astimezone(UTC).isoformat()


# --- central_banks: the bars ---------------------------------------------------------------


def test_a_scheduled_decision_is_known_from_its_year_or_its_last_change():
    plain = Decision(date(2026, 3, 19), time(12), True)
    assert cb.known(BOE, plain) == cb.moment(BOE, date(2026, 1, 1), time(0))
    moved = Decision(date(2026, 3, 19), time(12), True, date(2026, 2, 10))
    assert cb.known(BOE, moved) == cb.moment(BOE, date(2026, 2, 11), time(0))
    old = Decision(date(2026, 3, 19), time(12), True, date(2025, 12, 20))  # before its year
    assert cb.known(BOE, old) == cb.moment(BOE, date(2026, 1, 1), time(0))
    called = Decision(date(2026, 3, 19), time(12), False, date(2026, 2, 10))
    assert cb.known(BOE, called) == cb.moment(BOE, date(2026, 3, 20), time(0))


def test_a_decision_bar_is_at_its_time_in_the_bank_s_zone():
    bars = cb.decisions(ECB, [Decision(date(2026, 7, 23), time(14, 15), True),
                              Decision(date(2026, 1, 22), time(14, 15), True)])  # fmt: skip
    assert [b.time for b in bars] == ["2026-01-22T13:15:00+00:00", "2026-07-23T12:15:00+00:00"]
    assert bars[0].values == {"scheduled": 1.0,
                              KNOWN: _at(ECB, date(2026, 1, 1))}  # fmt: skip


def test_an_unscheduled_decision_is_known_only_the_day_after():
    (bar,) = cb.decisions(BOC, [Decision(date(2020, 3, 13), None, False)])
    assert bar.time == _utc(BOC, date(2020, 3, 13), time(0))
    assert bar.values == {"scheduled": 0.0,
                          KNOWN: _at(BOC, date(2020, 3, 14))}  # fmt: skip
    (timed,) = cb.decisions(BOJ, [Decision(date(2008, 10, 14), time(21, 38), False)])
    assert timed.time == _utc(BOJ, date(2008, 10, 14), time(21, 38))


def test_a_decision_known_only_after_its_time_is_unscheduled():
    # The schedule changed on the day before, so the decision is known from 00:00 of its day.
    # That is not before a decision at 00:00, but it is before one at noon.
    early = Decision(date(2020, 3, 16), None, True, date(2020, 3, 15))
    late = Decision(date(2020, 3, 16), time(12), True, date(2020, 3, 15))
    assert not cb.ahead_of_time(BOJ, early) and cb.ahead_of_time(BOJ, late)
    (bar,) = cb.decisions(BOJ, [early])
    assert bar.values == {"scheduled": 0.0,
                          KNOWN: _at(BOJ, date(2020, 3, 17))}  # fmt: skip


def test_two_decisions_on_one_day_are_one_bar_the_later():
    bars = cb.decisions(RBA, [Decision(date(2026, 2, 3), time(14, 30), True),
                              Decision(date(2026, 2, 3), None, False)])  # fmt: skip
    assert len(bars) == 1 and bars[0].time == _utc(RBA, date(2026, 2, 3), time(14, 30))
    assert bars[0].values["scheduled"] == 1.0


def test_ahead_counts_the_weekdays_to_the_next_known_decision():
    found = [Decision(date(2026, 1, 8), time(12), True),  # a Thursday
             Decision(date(2026, 1, 13), None, False),  # unscheduled: never counted
             Decision(date(2026, 1, 15), time(12), True, date(2026, 1, 13))]  # fmt: skip
    bars = cb.ahead(BOE, found, date(2026, 1, 16))
    days = {b.time[:10]: b.values["days"] for b in bars}
    assert days == {
        "2026-01-08": 0.0, "2026-01-09": NONE_KNOWN, "2026-01-12": NONE_KNOWN,
        "2026-01-13": NONE_KNOWN, "2026-01-14": 1.0, "2026-01-15": 0.0,
        "2026-01-16": NONE_KNOWN,
    }  # fmt: skip
    assert bars[0].time == _utc(BOE, date(2026, 1, 8), time(0))
    assert all(KNOWN not in b.values for b in bars)
    assert cb.ahead(BOE, [], date(2026, 1, 16)) == []


def test_ahead_skips_a_decision_not_yet_known_for_a_later_one_that_is():
    found = [Decision(date(2026, 1, 5), time(12), True),
             Decision(date(2026, 1, 7), time(12), True, date(2026, 1, 6)),  # known 7 Jan
             Decision(date(2026, 1, 9), time(12), True)]  # fmt: skip
    days = [b.values["days"] for b in cb.ahead(BOE, found, date(2026, 1, 6))]
    assert days == [0.0, 3.0]  # on 6 January the 9th is known and the 7th isn't


def test_bars_keep_only_decisions_that_have_passed():
    found = [
        Decision(date(2026, 12, 3), time(12), True),
        Decision(date(2026, 12, 4), time(12), True),
    ]
    at_noon = datetime(2026, 12, 3, 12, tzinfo=UTC)  # 12:00 London is 12:00 UTC in December
    assert len(cb.bars(BOE, "decision", found, at_noon)) == 1
    assert cb.bars(BOE, "decision", found, at_noon.replace(minute=0, hour=11)) == []
    ahead = cb.bars(BOE, "ahead", found, at_noon)
    assert ahead[-1].time == _utc(BOE, date(2026, 12, 3), time(0))
    # The last day of ahead is the day in the bank's zone: already 4 December in Sydney.
    late = datetime(2026, 12, 3, 14, tzinfo=UTC)
    assert cb.bars(RBA, "ahead", found, late)[-1].time == _utc(RBA, date(2026, 12, 4), time(0))


def test_an_unknown_bank_or_series_is_refused():
    with pytest.raises(ValueError, match="fed.decision is not one of ecb.decision, ecb.ahead"):
        cb.bars("fed", "decision", [], NOW)
    with pytest.raises(ValueError, match="ecb.minutes"):
        cb.pull(ECB, "minutes", lambda bank: [])


def test_pull_reads_each_bank_once_an_hour(monkeypatch):
    monkeypatch.setattr(cb, "_CACHE", {})
    calls = []

    def read(bank):
        calls.append(bank)
        return [Decision(date(2026, 11, 5), time(12), True)]

    assert len(cb.pull(BOE, "decision", read, NOW)) == 1
    assert len(cb.pull(BOE, "ahead", read, NOW.replace(minute=59))) > 1
    cb.pull(ECB, "decision", read, NOW)
    assert calls == [BOE, ECB]
    cb.pull(BOE, "decision", read, NOW.replace(hour=13))
    assert calls == [BOE, ECB, BOE] and list(cb._CACHE) == ["2026-12-03T13"]


def test_pull_defaults_to_now(monkeypatch):
    monkeypatch.setattr(cb, "_CACHE", {})
    before = datetime.now(UTC)
    bars = cb.pull(RBA, "decision", lambda bank: [Decision(date(2020, 2, 4), time(14, 30), True)])
    after = datetime.now(UTC)
    assert len(bars) == 1
    [hour] = cb._CACHE
    assert hour in {t.strftime("%Y-%m-%dT%H") for t in (before, after)}


def test_the_macro_calendar_reads_a_bank_series(monkeypatch):
    from open_familyoffice.data.markets import fetchers

    asked = []
    monkeypatch.setattr(
        cb, "pull", lambda bank, series, read: asked.append((bank, series, read)) or []
    )
    assert fetchers.macro_calendar("boj.ahead", "daily", None) == []
    assert asked == [(BOJ, "ahead", pages.read)]


def test_every_series_has_a_ticker():
    from pathlib import Path

    import yaml

    symbols = {s["symbol"] for p in Path("registry/tickers").glob("*.yaml")
               for s in yaml.safe_load(p.read_text()).get("sources", [])
               if s["dataset"] == "macro-calendar"}  # fmt: skip
    assert {f"{b}.{s}" for b in cb.BANKS for s in (*cb.SERIES, cb.RATE)} <= symbols


# --- central_bank_pages: the parsers -------------------------------------------------------


def _ecb_item(day: str, title: str, href: str = "/press/pr/date/2026/html/ecb.mp.en.html") -> str:
    return (f'<dt isoDate="{day}"><div class="date">{day}</div></dt><dd><div class="title">'
            f'<a href="{href}">{title}</a></div></dd>\n')  # fmt: skip


def test_the_ecb_s_list_gives_the_days_of_its_decisions():
    page = "".join([
        _ecb_item("2026-10-29", "Monetary policy decisions"),
        _ecb_item("2016-12-08", "Monetary Policy Decisions"),  # 2016's case
        _ecb_item("2026-11-27", "Meeting of 28-29 October 2026", "/press/accounts/2026/x.html"),
        _ecb_item("2026-10-29", "ECB adjusts remuneration of minimum reserves"),
        _ecb_item("2026-09-10", "Monetary policy decisions", "/press/pressconf/x.pdf"),
    ])  # fmt: skip
    assert pages.ecb_decisions(page) == [date(2016, 12, 8), date(2026, 10, 29)]


def test_an_ecb_item_gives_the_link_beside_the_decision_s_name():
    other = '<a href="/press/pr/date/a.html">ECB adjusts</a>'
    link = '<a class="x" href="/press/pr/date/b.html" lang="en">\n Monetary policy decisions </a>'
    assert pages.ecb_link(other + link) == "/press/pr/date/b.html"
    assert pages.ecb_link(other) is None
    assert pages.ecb_link('<a href="/press/pr/date/b.html"') is None  # a tag with no end


def test_an_ecb_item_with_many_links_and_no_end_is_read_in_linear_time():
    item = 'href="/press/pr/date/a"' * 200_000  # hours, if each link reads to the item's end
    assert pages.ecb_link(item) is None


def test_an_ecb_item_can_hold_a_list_of_its_own():
    # As on the page of 2026: the statement's list is inside the decision's item.
    link = '<a href="/press/pr/date/2026/html/a.html"  >Monetary policy decisions</a>'
    page = (f'<dl><dt isoDate="2026-09-10"><div>x</div></dt> <dd><div>{link}</div><dl>'
            '<dt isodate="2026-09-11">y</dt><dd>PDF</dd></dl></dd>'
            '<dt>no day</dt><dd>z</dd><dt isoDate="2026-01-01">no text</dt></dl>')  # fmt: skip
    assert pages.ecb_items(page) == [
        (date(2026, 9, 10), f"<div>{link}</div><dl>"),
        (date(2026, 9, 11), "PDF"),
    ]
    assert pages.ecb_decisions(page) == [date(2026, 9, 10)]


def test_the_ecb_s_calendar_gives_the_meetings_to_come():
    page = ("<p>16/12/2026 Governing Council of the ECB: monetary policy meeting in Frankfurt "
            "(Day 1)</p><p>17/12/2026 Governing Council of the ECB: monetary policy meeting in "
            "Frankfurt (Day 2), followed by press conference</p><p>24/02/2027 Governing "
            "Council of the ECB: non-monetary policy meeting (virtual)</p><p>04/02/2027 "
            "Governing Council of the ECB: monetary policy meeting, followed by press "
            "conference</p>")  # fmt: skip
    assert pages.ecb_meetings(page) == [date(2026, 12, 17), date(2027, 2, 4)]


def test_the_ecb_s_time_moved_on_21_july_2022():
    assert pages.ecb_time(date(2022, 6, 9)) == time(13, 45)
    assert pages.ecb_time(date(2022, 7, 21)) == time(14, 15)


def _workbook(rows: list[list[str]]) -> bytes:
    """A workbook with one sheet, BOE_SHEET, of values in columns B and C (no shared strings)."""
    main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    cells = ""
    for i, row in enumerate(rows, 1):
        values = "".join(f'<c r="{"BC"[n]}{i}"><v>{v}</v></c>' for n, v in enumerate(row))
        cells += f'<row r="{i}">{values}</row>'
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(
            "xl/workbook.xml",
            f'<workbook xmlns="{main}" xmlns:r="{rel}"><sheets>'
            f'<sheet name="{pages.BOE_SHEET}" sheetId="1" r:id="rId1"/></sheets></workbook>',
        )
        z.writestr(
            "xl/_rels/workbook.xml.rels",
            '<Relationships><Relationship Id="rId1" '
            'Target="worksheets/sheet1.xml"/></Relationships>',
        )
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="{main}"><sheetData>{cells}'
                   "</sheetData></worksheet>")  # fmt: skip
    return out.getvalue()


def test_the_boe_s_votes_give_the_days_of_its_announcements():
    data = _workbook([
        ["Voted to increase", "15"],  # a summary row
        ["35587", "6.5000000000000002E-2"],  # 6 June 1997
        ["41556", "5.0000000000000001E-3"],  # 9 October 2013: announced on the 10th
        ["46331", "0.04"],  # 5 November 2026
        ["46330", "1.23456E-2"],  # rounded to four places
        ["46332", "Increase"],  # not a rate
    ])  # fmt: skip
    assert pages.boe_rates(data) == {
        date(1997, 6, 6): 6.5, date(2013, 10, 10): 0.5, date(2026, 11, 5): 4.0,
        date(2026, 11, 4): 1.2346,
    }  # fmt: skip


def test_the_boe_s_page_gives_the_dates_to_come():
    page = (
        "<h2>2026 confirmed dates</h2><p>Thursday 17 December</p><p>December MPC Summary</p>"
        "<p>Current Bank Rate 4% Next due: 17 December 2026</p>"
        "<h2>2027 provisional dates</h2><p>Thursday 4 February</p><p>Wednesday 17 March</p>"
    )
    assert pages.boe_dates(page) == [date(2026, 12, 17), date(2027, 2, 4), date(2027, 3, 17)]
    assert pages.boe_dates("<p>Thursday 4 February</p>") == []  # no year's heading


@pytest.mark.parametrize(
    ("text", "year", "day"),
    [
        ("Meeting on December 17 and 18, 2009", 2010, date(2009, 12, 18)),
        ("Meeting on December 15", 1998, date(1998, 12, 15)),
        ("Meetingon October 13", 1999, date(1999, 10, 13)),
        ("Apr. 30 (Wed.), May 1 (Thurs.)", 2025, date(2025, 5, 1)),
        ("Sept. 17 (Thurs.), 18 (Fri.)", 2026, date(2026, 9, 18)),
        ("2–3 February", 2026, date(2026, 2, 3)),
        ("31 July–1 August", 2028, date(2028, 8, 1)),
    ],
)
def test_a_meeting_s_last_day(text, year, day):
    assert bank_pages.last_day(text, year) == day


def test_a_meeting_with_no_day_is_refused():
    with pytest.raises(ValueError, match="can't read the meeting 'Meeting on'"):
        bank_pages.last_day("Meeting on", 2026)
    with pytest.raises(ValueError, match="can't read the meeting '17 and 18'"):
        bank_pages.last_day("17 and 18", 2026)
    with pytest.raises(ValueError, match="no month is called 'Ju'"):
        bank_pages.month("Ju")


def _table(rows: list[list[str]], caption: str = "") -> str:
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f"<table><caption>{caption}</caption><tr><th>Date</th><th>Title</th></tr>{body}</table>"


def test_the_boj_s_minutes_give_each_meeting_held():
    page = "<main>" + _table([
        ["Jan. 29, 2010", "Meeting on December 17 and 18, 2009 [PDF 74KB]"],
        ["Jan. 29, 2010", "Meeting on December 1, 2009 [PDF 32KB]"],
        ["Feb. 24, 2009", "Minutes of something else"],
        ["Feb. 24, 2009"],
    ]) + "</main>"  # fmt: skip
    assert boj_pages.boj_minutes(page, 2009) == [date(2009, 12, 1), date(2009, 12, 18)]
    # Only the first table is the list: a later one, such as a page's footer, is left out.
    later = _table([["Mar. 1, 2010", "Meeting on February 17 and 18, 2010"]])
    assert boj_pages.boj_minutes(page + later, 2009) == [date(2009, 12, 1), date(2009, 12, 18)]


def test_the_boj_s_schedule_gives_each_year_s_meetings():
    page = (_table([["Date of MPM", "Release"], ["Jan. 22 (Thurs.), 23 (Fri.) [PDF 17 KB]", "x"],
                    ["Dec. 17 (Thurs.), 18 (Fri.)", "Jan. 27 (Wed.), 2027"]], "Table : 2026")
            + _table([["Jan. 21 (Thurs.), 22 (Fri.)", "x"]], "Table : 2027"))  # fmt: skip
    assert boj_pages.boj_schedule(page) == [
        date(2026, 1, 23),
        date(2026, 12, 18),
        date(2027, 1, 22),
    ]


def test_the_boj_s_statements_give_a_time_where_they_have_one():
    page = _table([
        ["Dec. 19, 2008", "On Monetary Policy Decisions (Announced at 2:05 p.m.)"],
        ["Oct. 14, 2008", "Announcement (unchanged, Announced at 9:38 pm) [PDF 54KB]"],
        ["Oct. 14, 2008", "Statement (Announced at 12:34 pm)"],  # the later time is kept
        ["Sept. 17, 2008", "Statement on Monetary Policy (Announced at 12:47 pm)"],
        ["Nov. 21, 2008", "Statement on Monetary Policy (Announced at 11:34 am)"],
        ["Jan. 22, 2016", "Statement on Monetary Policy [PDF 20KB]"],  # no time
        ["Dec. 1, 2009", "Statement (Announced at", "3:38 p.m.)"],  # split between cells
        ["No date", "Announced at 1:00 p.m."],
    ])  # fmt: skip
    assert boj_pages.boj_times(page) == {
        date(2008, 12, 19): time(14, 5), date(2008, 10, 14): time(21, 38),
        date(2008, 9, 17): time(12, 47), date(2008, 11, 21): time(11, 34),
        date(2009, 12, 1): time(15, 38),
    }  # fmt: skip
    noon = _table([["Jan. 4, 2010", "Statement (Announced at 12:05 p.m.)"]])
    assert boj_pages.boj_times(noon) == {date(2010, 1, 4): time(12, 5)}


def test_the_boj_s_notices_give_its_calls_and_changes():
    page = _table([
        ["May 19, 2020", "Calling of an Unscheduled Monetary Policy Meeting [PDF 111KB]"],
        ["Mar. 16, 2020", "Change in the Scheduled Dates of Monetary Policy Meetings"],
        ["Dec. 8, 2020", "Change in the Scheduled Release Dates of Monetary Policy Meetings"],
        ["Oct. 14, 2008", "Calling of an Unscheduled Monetary Policy Meeting"],
        ["Not a day", "Calling of an Unscheduled Monetary Policy Meeting"],
        ["Jan. 20, 2004"],
    ])  # fmt: skip
    called, changed = boj_pages.boj_notices(page)
    assert called == [date(2008, 10, 14), date(2020, 5, 19)]
    assert changed == [date(2020, 3, 16)]


def test_the_boj_s_decisions_take_their_calls_changes_and_times():
    meetings = [date(2020, 5, 22), date(2020, 5, 12), date(2020, 5, 27), date(2020, 6, 16),
                date(2020, 3, 16)]  # fmt: skip
    times = {date(2020, 5, 22): time(15, 0)}
    got = boj_pages.boj_decisions(meetings, times, [date(2020, 5, 20)], [date(2020, 3, 16)])
    assert got == [
        Decision(date(2020, 3, 16), time(16), True, None),  # the change on its day isn't before it
        Decision(date(2020, 5, 12), time(16), True, date(2020, 3, 16)),
        Decision(date(2020, 5, 22), time(15), False, date(2020, 3, 16)),
        Decision(date(2020, 5, 27), None, False, date(2020, 3, 16)),  # 7 days after the call
        Decision(date(2020, 6, 16), time(16), True, date(2020, 3, 16)),
    ]
    on_the_day = boj_pages.boj_decisions([date(2020, 5, 20)], {}, [date(2020, 5, 20)], [])
    assert on_the_day == [Decision(date(2020, 5, 20), None, False, None)]


def _boc_item(day: str, url: str, title: str) -> str:
    """One item of a Bank of Canada RSS feed, dated at 09:47 ET, which dc:date marks +00:00."""
    return (
        f'<item rdf:about="https://www.bankofcanada.ca/{url}">\n    <title>{title}</title>\n'
        f"    <link>https://www.bankofcanada.ca/{url}</link>\n    <description>x</description>"
        f"\n    <dc:date>{day}T09:47:11+00:00</dc:date>\n</item>\n"
    )


def test_the_boc_s_releases_give_its_announcements():
    page = "".join([
        _boc_item("2026-10-28", "2026/10/fad-press-release-2026-10-28/",
                  "Bank of Canada raises the policy rate"),
        _boc_item("2026-07-01", "2026/07/schedule/", "Bank of Canada publishes its schedule"),
        _boc_item("2008-10-08", "2008/10/central/",
                  "Central Banks Announce Coordinated Interest Rate Reductions"),
        _boc_item("2009-06-04", "2009/06/x/",
                  "Bank of Canada maintains overnight rate target at 1/4 per cent"),
        _boc_item("2001-03-06", "2001/03/x/", "Bank of Canada lowers Bank Rate by &frac14; point"),
        _boc_item("2000-12-05", "2000/12/x/", "Bank of Canada keeps Bank Rate at 6 per cent"),
    ])  # fmt: skip
    assert pages.boc_releases(page) == (
        [date(2000, 12, 5), date(2001, 3, 6), date(2008, 10, 8), date(2009, 6, 4),
         date(2026, 10, 28)],
        False,
    )  # fmt: skip
    old = _boc_item("2000-11-30", "2000/11/x/", "Bank of Canada raises Bank Rate")
    assert pages.boc_releases(old) == ([], True)
    assert pages.boc_releases("") == ([], True)  # a page past the feed's last


def test_the_boc_s_items_are_unescaped():
    item = _boc_item("2026-12-09", "2026/12/x/", " Bank of Canada&#8217;s &amp; rate ")
    assert pages.boc_items(item) == [
        ("Bank of Canada\u2019s & rate", "https://www.bankofcanada.ca/2026/12/x/",
         date(2026, 12, 9))
    ]  # fmt: skip


def test_a_boc_item_without_a_part_is_left_out_and_takes_none_of_the_next_one_s():
    good = _boc_item("2026-12-09", "2026/12/x/", "Rate")
    no_day = "<item><title>A</title><link>b</link></item><dc:date>2026-01-01</dc:date>"
    early = "<item><dc:date>2026-01-01</dc:date><title>A</title><link>b</link></item>"
    page = f"<item><title>A</title></item>{no_day}{early}{good}</rdf></item>"
    ((title, url, day, item),) = pages.boc_entries(page)
    assert (title, url, day) == (
        "Rate", "https://www.bankofcanada.ca/2026/12/x/", date(2026, 12, 9))  # fmt: skip
    assert "<description>x</description>" in item and "</item>" not in item


def test_a_table_s_year_comes_from_its_own_caption():
    page = ("<caption>Notes</caption><tr><td>2025</td></tr></table>"
            "<caption class=x>Table : <b>2026</b></caption><tr><td>a</td></tr></table>"
            "<caption>2028</caption>b</caption></table>"
            "<caption>2027</caption><tr><td>open</td></tr>")  # fmt: skip
    assert list(bank_pages.captioned(page)) == [
        (2026, "<tr><td>a</td></tr>"),
        (2028, "b</caption>"),
    ]


def test_plain_text_has_one_space_between_its_words():
    assert bank_pages.plain("<b>1&nbsp;\xa0</b>\n 2&amp;<i>3</i> ") == "1 2& 3"


def test_the_boc_s_schedule_and_times():
    page = "".join([
        _boc_item("2027-01-27", "2027/01/a/",
                  "Interest Rate Announcement and Monetary Policy Report"),
        _boc_item("2026-12-09", "2026/12/b/", "Interest Rate Announcement"),
        _boc_item("2026-12-23", "2026/12/c/", "Publication: Summary of Deliberations"),
        _boc_item("2027-03-01", "2027/03/d/", "Speech: Interest Rate Announcement"),
    ])  # fmt: skip
    assert pages.boc_schedule(page) == [date(2026, 12, 9), date(2027, 1, 27)]
    assert pages.boc_time(date(2013, 1, 22)) == time(9, 0)
    assert pages.boc_time(date(2013, 1, 23)) == time(10, 0)
    assert pages.boc_time(date(2024, 1, 23)) == time(10, 0)
    assert pages.boc_time(date(2024, 1, 24)) == time(9, 45)


def _http_error(url: str, code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(url, code, "x", email.message.Message(), None)


def test_a_feed_page_past_the_last_is_empty_and_other_errors_raise():
    def get(url):
        raise _http_error(url, 404 if url.endswith("past") else 403)

    assert pages.feed_page(get, "https://x/past") == ""
    with pytest.raises(urllib.error.HTTPError, match="403"):
        pages.feed_page(get, "https://x/refused")
    assert pages.feed_page(lambda _: b"<rss/>", "https://x/ok") == "<rss/>"


def test_the_rba_s_list_and_schedule():
    page = ('<li><a href="/media-releases/2026/mr-26-08.html">17 March 2026</a></li>'
            '<li><a href="/media-releases/2026/mr-26-03.html"> 3 February 2026 </a></li>'
            '<li><a href="/media-releases/2025/mr-25-30.html">9 December 2025</a></li>'
            '<li><a href="/speeches/2026/x.html">4 March 2026</a></li>')  # fmt: skip
    assert pages.rba_decisions(page, 2026) == [date(2026, 2, 3), date(2026, 3, 17)]
    schedule = ("<table><caption> Board meeting schedule 2028 </caption><tr><th>Month</th><th>"
                "Monetary Policy Board</th></tr><tr><th colspan='3'>January</th></tr><tr><th>"
                "February</th><td>7&ndash;8 February</td><td></td></tr><tr><th>August</th><td>"
                "31 July&ndash;1 August</td><td>3 June</td></tr></table>")  # fmt: skip
    assert pages.rba_schedule(schedule) == [date(2028, 2, 8), date(2028, 8, 1)]


def test_fixed_marks_the_listed_unscheduled_days():
    got = pages._fixed(BOE, [date(2020, 3, 11), date(2020, 3, 26)], lambda _: time(12))
    assert got == [Decision(date(2020, 3, 11), None, False),
                   Decision(date(2020, 3, 26), time(12), True)]  # fmt: skip


def _site(year: int = 2026) -> dict[str, bytes]:
    """Each URL that read asks for, with a page that has one decision or none."""
    site: dict[str, str] = {}
    for y in range(pages.ECB_FIRST, year + 1):
        site[pages.ECB_YEAR.format(year=y)] = ""
    site[pages.ECB_YEAR.format(year=2026)] = _ecb_item("2026-10-29", "Monetary policy decisions")
    site[pages.ECB_CALENDAR] = ("17/12/2026 Governing Council of the ECB: monetary policy meeting"
                                ", followed by press conference")  # fmt: skip
    site[pages.BOE_DATES] = "2027 confirmed dates Thursday 4 February"
    for y in range(boj_pages.BOJ_FIRST, year + 1):
        site[boj_pages.BOJ_MINUTES.format(year=y)] = ""
        site[boj_pages.BOJ_STATEMENTS.format(year=y)] = ""
    site[boj_pages.BOJ_MINUTES.format(year=2008)] = _table([["x", "Meeting on October 14, 2008"]])
    site[boj_pages.BOJ_STATEMENTS.format(year=2008)] = _table(
        [["Oct. 14, 2008", "(Announced at 9:38 pm)"]]
    )
    site[boj_pages.BOJ_PAST] = _table([["Mar. 16 (Mon.)", "x"]], "Table : 2020")
    site[boj_pages.BOJ_SCHEDULE] = _table([["Dec. 17 (Thurs.), 18 (Fri.)", "x"]], "Table : 2026")
    site[boj_pages.BOJ_NOTICES] = _table(
        [["Oct. 14, 2008", "Calling of an Unscheduled Monetary Policy Meeting"]]
    )
    site[pages.BOC_RELEASES.format(page=1)] = _boc_item(
        "2026-10-28", "2026/10/fad-press-release-2026-10-28/", "x"
    )
    site[pages.BOC_RELEASES.format(page=2)] = _boc_item("2020-03-13", "2020/03/x/",
        "Bank of Canada lowers overnight rate target to ¾ percent") + _boc_item(
        "1999-05-01", "1999/05/x/", "Bank Rate Lowered")  # fmt: skip
    site[pages.BOC_SCHEDULE.format(page=1)] = _boc_item(
        "2026-12-09", "2026/12/x/", "Interest Rate Announcement"
    )
    site[pages.BOC_SCHEDULE.format(page=2)] = _boc_item(
        "2027-01-27", "2027/01/x/", "Interest Rate Announcement and Monetary Policy Report"
    )
    for y in range(pages.RBA_FIRST, year + 1):
        site[pages.RBA_YEAR.format(year=y)] = ""
    site[pages.RBA_YEAR.format(year=2020)] = (
        '<a href="/media-releases/2020/mr-20-08.html">19 March 2020</a>'
    )
    site[pages.RBA_SCHEDULE] = (
        "<table><caption>2026</caption><tr><th>D</th><td>7–8 December</td></tr></table>"
    )
    return {url: text.encode() for url, text in site.items()}


def test_read_gives_each_bank_s_decisions_from_its_pages():
    site = _site()
    workbook = _workbook([["46331", "0.04"]])
    empty = {pages.BOC_SCHEDULE.format(page=3): b""}  # a page past the feed's last
    get = {**site, **empty, pages.BOE_VOTES: workbook}.__getitem__
    today = date(2026, 12, 3)
    assert pages.read(ECB, get, today) == [
        Decision(date(2026, 10, 29), time(14, 15), True),
        Decision(date(2026, 12, 17), time(14, 15), True),
    ]
    assert pages.read(BOE, get, today) == [
        Decision(date(2026, 11, 5), time(12), True),
        Decision(date(2027, 2, 4), time(12), True),
    ]
    assert pages.read(BOJ, get, today) == [
        Decision(date(2008, 10, 14), time(21, 38), False, None),
        Decision(date(2020, 3, 16), None, False, None),  # listed in UNSCHEDULED
        Decision(date(2026, 12, 18), time(16), True, None),
    ]
    assert pages.read(BOC, get, today) == [
        Decision(date(2020, 3, 13), None, False),
        Decision(date(2026, 10, 28), time(9, 45), True),
        Decision(date(2026, 12, 9), time(9, 45), True),
        Decision(date(2027, 1, 27), time(9, 45), True),
    ]
    assert pages.read(RBA, get, today) == [
        Decision(date(2020, 3, 19), None, False),
        Decision(date(2026, 12, 8), time(14, 30), True),
    ]
    with pytest.raises(ValueError, match="no pages for the bank 'fed'"):
        pages.read("fed", get, today)


def test_read_reads_each_boc_feed_up_to_its_cap():
    item = _boc_item("2020-01-22", "2020/01/x/", "x").encode()
    asked = []

    def get(url):
        asked.append(url)
        return item

    pages.read(BOC, get, date(2026, 12, 3))
    for feed in (pages.BOC_RELEASES, pages.BOC_SCHEDULE):
        assert asked.count(feed.format(page=200)) == 1
        assert feed.format(page=201) not in asked


def test_read_stops_each_boc_feed_at_its_404():
    site = _site()
    asked = []

    def get(url):
        asked.append(url)
        if url not in site:
            raise _http_error(url, 404)
        return site[url]

    site[pages.BOC_RELEASES.format(page=2)] = _boc_item("2020-03-13", "2020/03/x/", "x").encode()
    got = pages.read(BOC, get, date(2026, 12, 3))
    assert [d.day for d in got] == [date(2026, 10, 28), date(2026, 12, 9), date(2027, 1, 27)]
    assert pages.BOC_RELEASES.format(page=3) in asked
    assert pages.BOC_RELEASES.format(page=4) not in asked
    assert pages.BOC_SCHEDULE.format(page=3) in asked
    assert pages.BOC_SCHEDULE.format(page=4) not in asked


def _new_year_site(status: int, missing: int):
    """A reader of the RBA's pages in 2027, with one year's list that answers an error."""
    site = _site(2027)
    gone = pages.RBA_YEAR.format(year=missing)
    site[pages.RBA_SCHEDULE] = (
        "<table><caption>2026</caption><tr><th>D</th><td>7–8 December</td></tr></table>"
        "<table><caption>2027</caption><tr><th>D</th><td>8–9 February</td></tr></table>"
    ).encode()

    def get(url):
        if url == gone:
            raise _http_error(url, status)
        return site[url]

    return get


@pytest.mark.parametrize("today", [date(2027, 1, 2), date(2027, 2, 9)])
def test_the_rba_has_no_list_of_a_year_before_its_first_decision(today):
    assert [d.day for d in pages.read(RBA, _new_year_site(404, 2027), today)] == [
        date(2020, 3, 19),
        date(2026, 12, 8),
        date(2027, 2, 9),
    ]


@pytest.mark.parametrize(
    ("status", "missing", "today"),
    [
        (404, 2027, date(2027, 2, 10)),  # a decision of the year is past, so its list is due
        (404, 2026, date(2027, 1, 2)),  # an older list is always due
        (403, 2027, date(2027, 1, 2)),  # a refusal is not an absent page
    ],
)
def test_an_rba_list_that_is_due_and_absent_raises(status, missing, today):
    with pytest.raises(urllib.error.HTTPError) as caught:
        pages.read(RBA, _new_year_site(status, missing), today)
    assert caught.value.code == status


def _ecb_new_year(status: int, missing: int, *ahead: str):
    """A reader of the ECB's pages in 2027, with one year's list that answers an error."""
    site = _site(2027)
    gone = pages.ECB_YEAR.format(year=missing)
    site[pages.ECB_CALENDAR] = " ".join(
        f"{day} Governing Council of the ECB: monetary policy meeting, followed by press conference"
        for day in ahead
    ).encode()

    def get(url):
        if url == gone:
            raise _http_error(url, status)
        return site[url]

    return get


@pytest.mark.parametrize(
    ("first", "today"),
    [
        ("04/02/2027", date(2027, 1, 2)),
        ("04/02/2027", date(2027, 2, 4)),  # the day of the first decision
        ("28/02/2027", date(2027, 1, 2)),  # the latest first meeting
    ],
)
def test_the_ecb_has_no_list_of_a_year_before_its_first_decision(first, today):
    got = [d.day for d in pages.read(ECB, _ecb_new_year(404, 2027, first, "18/03/2027"), today)]
    day, month, _ = map(int, first.split("/"))
    assert got == [date(2026, 10, 29), date(2027, month, day), date(2027, 3, 18)]


@pytest.mark.parametrize(
    ("status", "missing", "ahead", "today"),
    [
        (404, 2027, ("04/02/2027", "18/03/2027"), date(2027, 2, 5)),  # the first is past
        (404, 2027, ("18/03/2027",), date(2027, 2, 5)),  # and the calendar has dropped it
        (404, 2027, ("01/03/2027",), date(2027, 1, 2)),  # no first meeting is known
        (404, 2026, ("04/02/2027",), date(2027, 1, 2)),  # an older list is always due
        (403, 2027, ("04/02/2027",), date(2027, 1, 2)),  # a refusal is not an absent page
    ],
)
def test_an_ecb_list_that_is_due_and_absent_raises(status, missing, ahead, today):
    with pytest.raises(urllib.error.HTTPError) as caught:
        pages.read(ECB, _ecb_new_year(status, missing, *ahead), today)
    assert caught.value.code == status


def test_read_defaults_to_this_year():
    asked = []

    def get(url):
        asked.append(url)
        return b""

    before = datetime.now(UTC).year
    pages.read(RBA, get)
    after = datetime.now(UTC).year  # another year only when the year ends during the read
    assert pages.RBA_YEAR.format(year=before) in asked
    assert pages.RBA_YEAR.format(year=after + 1) not in asked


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

    monkeypatch.setattr(bank_pages.urllib.request, "urlopen", urlopen)
    read = []
    monkeypatch.setattr(
        bank_pages.web, "read", lambda r, what, cap: read.append((r, what, cap)) or b"x"
    )
    assert bank_pages.fetch("https://example.test/x") == b"x"
    assert isinstance(read[0][0], Response) and read[0][1:] == (
        "https://example.test/x",
        bank_pages.PAGE_MAX,
    )
    assert seen == [("https://example.test/x", web.AGENT, 120)]


def test_a_page_s_bad_bytes_are_replaced():
    assert bank_pages.page_text(lambda url: b"\xc3\xa9\xff", "x") == "é�"
