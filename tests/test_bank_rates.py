"""The policy rate that each decision of five central banks set (#1624)."""

import io
import urllib.error
import zipfile
from datetime import UTC, date, datetime, time

import pytest

from open_familyoffice.data.macro import boj_pages
from open_familyoffice.data.macro import central_bank_pages as pages
from open_familyoffice.data.macro import central_banks as cb
from open_familyoffice.data.macro.banks import boj_rates, rates
from open_familyoffice.data.macro.central_banks import BOC, BOE, BOJ, ECB, RBA, Decision
from open_familyoffice.store.store import KNOWN

RELEASE = (
    "Growth is 1.5% this year. Key ECB interest rates. Accordingly, the interest rates on the "
    "deposit facility, the main refinancing operations and the marginal lending facility will be "
    "increased to 2.75%, 2.90% and 3.15% respectively, with effect from 23 December 2026. More."
)


@pytest.fixture(autouse=True)
def _no_cache(monkeypatch):
    monkeypatch.setattr(cb, "_CACHE", {})


# --- the bars ------------------------------------------------------------------------------


def test_each_bar_has_its_rate_its_change_and_when_it_was_known():
    found = [Decision(date(2026, 3, 19), time(12), True),
             Decision(date(2026, 2, 5), time(12), True),
             Decision(date(2026, 3, 24), None, False)]  # fmt: skip
    got = rates.bars(BOE, found, {date(2026, 2, 5): {"rate": 3.8}, date(2026, 3, 19): {"rate": 3.7},
                                  date(2026, 3, 24): {"rate": 3.7}})  # fmt: skip
    first = datetime(2026, 2, 5, 12, tzinfo=UTC)
    second = datetime(2026, 3, 19, 12, tzinfo=UTC)
    assert [b.time for b in got] == [first.isoformat(), second.isoformat(),
                                     "2026-03-24T00:00:00+00:00"]  # fmt: skip
    assert got[0].values == {"rate": 3.8, KNOWN: first.timestamp()}
    assert got[1].values == {"rate": 3.7, "change": -0.1, KNOWN: second.timestamp()}
    # An unscheduled decision with no time is known only from the day after it.
    after = datetime(2026, 3, 25, tzinfo=UTC).timestamp()
    assert got[2].values == {"rate": 3.7, "change": 0.0, KNOWN: after}


def test_a_gap_has_no_bar_and_the_first_bar_after_it_no_change():
    found = [Decision(date(2013, 3, 7), time(12), True), Decision(date(2013, 4, 4), time(12), True),
             Decision(date(2016, 1, 29), time(12), True)]  # fmt: skip
    got = rates.bars(BOJ, found, {date(2013, 3, 7): {"rate": 0.05}, date(2016, 1, 29):
                                  {"rate": -0.1}})  # fmt: skip
    assert [set(b.values) for b in got] == [{"rate", KNOWN}] * 2


def test_each_rate_has_its_own_change():
    found = [Decision(date(2013, 4, 4), time(13, 45), True),
             Decision(date(2013, 5, 2), time(13, 45), True)]  # fmt: skip
    got = rates.bars(ECB, found, {date(2013, 4, 4): {"rate": 0.0, "main": 0.75},
                                  date(2013, 5, 2): {"rate": 0.0, "main": 0.5}})  # fmt: skip
    assert got[1].values["change"] == 0
    assert got[1].values["main_change"] == -0.25


# --- the ECB -------------------------------------------------------------------------------


def _changes(*rows: tuple[str, str, str]) -> str:
    return "\n".join(["PROVIDER_FM_ID,TIME_PERIOD,OBS_VALUE", *(",".join(r) for r in rows)])


def _ecb_item(day: str, title: str, href: str) -> str:
    return (f'<dt isoDate="{day}"><div>x</div></dt><dd><a href="/press/pr/date/{href}">{title}'
            "</a></dd>")  # fmt: skip


def test_the_ecb_s_changes_merge_its_two_kinds_of_tender():
    text = _changes(("DFR", "2008-10-09", "3.25"), ("MRR_MBR", "2008-07-09", "4.25"),
                    ("MRR_MBR", "2008-10-15", ""), ("MRR_FR", "2008-10-15", "3.75"))  # fmt: skip
    assert rates.ecb_changes(text) == {
        "rate": {date(2008, 10, 9): 3.25},
        "main": {date(2008, 7, 9): 4.25, date(2008, 10, 15): 3.75},
    }


@pytest.mark.parametrize(
    ("text", "want"),
    [
        (RELEASE, {"rate": 2.75, "main": 2.9}),
        ("The interest rate on the main refinancing operations and the interest rates on the "
         "marginal lending facility and the deposit facility will remain unchanged at 0.00%, "
         "0.25% and \u22120.50% respectively.", {"rate": -0.5, "main": 0.0}),
        ("Accordingly, the deposit facility rate will be decreased to 3.50%. The interest rates on "
         "the main refinancing operations and the marginal lending facility will be decreased to "
         "3.65% and 3.90% respectively. The deposit facility was at 9.00%.",
         {"rate": 3.5, "main": 3.65}),
        ("The deposit facility and the main refinancing operations will be at 2.00% and 2.15%.",
         {"rate": 2.0, "main": 2.15}),
        ("The deposit facility rate will be -0.40%.", {}),  # not both rates
        ("The deposit facility and the main refinancing operations are at 2.00%.", {}),
    ],
)  # fmt: skip
def test_an_ecb_release_gives_its_rates_in_the_order_it_names_them(text, want):
    assert rates.ecb_release(text) == want


def test_the_ecb_s_newest_rates_come_from_its_release_and_the_rest_from_what_took_effect():
    days = [date(2026, 9, 10), date(2026, 10, 29), date(2026, 12, 17)]
    site = {
        rates.ECB_CHANGES: _changes(
            ("DFR", "2026-06-17", "2.25"), ("DFR", "2026-09-16", "2.5"),
            ("MRR_FR", "2026-06-17", "2.4"), ("MRR_FR", "2026-09-16", "2.65")),
        pages.ECB_YEAR.format(year=2026):
            _ecb_item("2026-12-17", "Monetary policy decisions", "2026/html/new.en.html")
            + _ecb_item("2026-12-17", "Another title", "2026/html/other.en.html")
            + _ecb_item("2026-10-29", "Monetary policy decisions", "2026/html/old.en.html"),
        "https://www.ecb.europa.eu/press/pr/date/2026/html/new.en.html": f"<p>{RELEASE}</p>",
    }  # fmt: skip
    got = rates.ecb(days, lambda url: site[url].encode())
    assert got == {days[0]: {"rate": 2.5, "main": 2.65}, days[1]: {"rate": 2.5, "main": 2.65},
                   days[2]: {"rate": 2.75, "main": 2.9}}  # fmt: skip


def test_a_change_on_the_day_of_the_next_decision_is_the_next_one_s():
    # On 8 October 2008 the ECB cut between meetings, and a change took effect that day.
    days = [date(2008, 10, 2), date(2008, 10, 8), date(2008, 11, 6)]
    site = {
        rates.ECB_CHANGES: _changes(
            ("DFR", "2008-07-09", "3.25"), ("DFR", "2008-10-08", "2.75"),
            ("MRR_MBR", "2008-07-09", "4.25"), ("MRR_FR", "2008-10-15", "3.75")),
        pages.ECB_YEAR.format(year=2008): "",
    }  # fmt: skip
    assert rates.ecb(days, lambda url: site[url].encode()) == {
        days[0]: {"rate": 3.25, "main": 4.25}, days[1]: {"rate": 2.75, "main": 3.75},
    }  # fmt: skip


# --- the Bank of England -------------------------------------------------------------------


def _workbook(rows: list[tuple[str, str]]) -> bytes:
    main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    body = "".join(f'<row><c r="B{n}"><v>{b}</v></c><c r="C{n}"><v>{c}</v></c></row>'
                   for n, (b, c) in enumerate(rows, 1))  # fmt: skip
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook xmlns="{main}" xmlns:r="{rel}"><sheets><sheet '
                   f'name="{pages.BOE_SHEET}" r:id="rId1"/></sheets></workbook>')  # fmt: skip
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships><Relationship Id="rId1" '
                   'Target="worksheets/sheet1.xml"/></Relationships>')  # fmt: skip
        z.writestr(
            "xl/worksheets/sheet1.xml",
            f'<worksheet xmlns="{main}"><sheetData>{body}</sheetData></worksheet>',
        )
    return out.getvalue()


def test_the_boe_s_rates_are_its_workbook_s_and_then_its_news():
    news = (
        '<time datetime="2026-12-17">x</time><h3>Bank Rate maintained at 4% - December</h3>'
        '<time datetime="2026-12-01">y</time><h3>MPC dates for 2028</h3>'
        '<time datetime="2026-11-05">z</time><h3>Bank rate increased to 4.25%</h3>'
    )
    # 5 November 2026, and 9 October 2013, a vote announced the day after.
    site = {
        rates.BOE_NEWS: news.encode(),
        pages.BOE_VOTES: _workbook([("46331", "3.7499999999999999E-2"), ("41556", "5E-3")]),
    }
    assert rates.boe(site.__getitem__) == {
        date(2026, 12, 17): {"rate": 4.0}, date(2026, 11, 5): {"rate": 3.75},
        date(2013, 10, 10): {"rate": 0.5},
    }  # fmt: skip


# --- the Bank of Canada --------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text", "want"),
    [
        ("Bank of Canada raises the policy rate by 25 basis points to 2¾%", 2.75),
        ("Bank of Canada lowers overnight rate target by 1/4 percentage point to 2 1/4 per cent",
         2.25),
        ("Bank of Canada lowers overnight rate target to 1&amp;nbsp;½ percent", 1.5),
        ("Bank of Canada increases overnight rate target to 3/4 per cent", 0.75),
        ("reduced its target for the rate by 25 basis points to 2.25%, with", 2.25),
        ("held its target at the effective lower bound of ¼ percent, the Bank Rate at ½", 0.25),
        ("Bank of Canada holds at % and then keeps at 3 per cent", 3.0),
        ("Bank of Canada lowers key policy rate by 1/4 per cent", None),
        ("Bank of Canada moves its target to 1 percentage point below", None),
    ],
)  # fmt: skip
def test_a_boc_text_gives_its_target(text, want):
    assert rates.boc_rate(text) == want


def _boc_item(day: str, title: str, text: str = "", url: str = "x") -> str:
    return (
        f'<item rdf:about="{url}"><title>{title}</title>\n<link>{url}</link>'
        f"<description>{text}</description><dc:date>{day}T09:45:00+00:00</dc:date></item>"
    )


def _missing(url: str) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(url, 404, "x", {}, None)  # type: ignore[arg-type]


def test_the_boc_s_rates_come_from_titles_then_descriptions_then_the_list():
    fad = "fad-press-release"
    site = {
        1: _boc_item("2026-12-09", "Bank of Canada raises policy rate to 2¾%", "to 9%", fad)
        + _boc_item("2026-12-08", "The Governor's challenge moves to 5%")
        + _boc_item("2023-07-12", "Bank of Canada raises policy rate 25 basis points",
                    "Its target to 5</description><description>%, with the Bank Rate at 5¼%", fad)
        + _boc_item("2022-01-01", "Bank of Canada", "no number", fad),
        2: _boc_item("2020-03-13", "Bank of Canada lowers overnight rate target to ¾ percent")
        + _boc_item("2000-05-17", "x"),
        3: _boc_item("2019-01-01", "Bank of Canada lowers overnight rate target to 8 percent"),
    }  # fmt: skip
    by_url = {pages.BOC_RELEASES.format(page=n): text.encode() for n, text in site.items()}
    assert rates.boc(by_url.__getitem__) == {
        date(2026, 12, 9): {"rate": 2.75}, date(2023, 7, 12): {"rate": 5.0},
        date(2020, 3, 13): {"rate": 0.75},
        **{day: {"rate": rate} for day, rate in rates.BOC_LISTED.items()},
    }  # fmt: skip


def test_the_boc_s_feed_is_read_to_its_cap_and_ends_at_a_404():
    asked = []

    def get(url):
        asked.append(url)
        return _boc_item("2020-01-22", "x").encode()

    rates.boc(get)
    assert asked == [pages.BOC_RELEASES.format(page=n) for n in range(1, pages.BOC_PAGES + 1)]

    def gone(url):
        raise _missing(url)

    assert set(rates.boc(gone)) == set(rates.BOC_LISTED)


# --- the Reserve Bank of Australia ---------------------------------------------------------


def test_the_rba_s_rates_are_dated_the_day_before_they_took_effect():
    def row(*texts):
        return f"<tr><th>{texts[0]}</th>" + "".join(f"<td>{t}</td>" for t in texts[1:]) + "</tr>"

    page = (row("Effective Date", "Change", "Cash rate target") + row("9 Dec 2026", "0.00", "4.85")
            + row("1 Oct 2025", "0.00", "3.60", "x") + row("4 Jul 1990", "0.00", "15.00 to 15.50")
            + row("5 Jul 1990", "1.00") + row("Legend:"))  # fmt: skip
    assert rates.rba(lambda url: {rates.RBA_CASH: page.encode()}[url]) == {
        date(2026, 12, 8): {"rate": 4.85}, date(2025, 9, 30): {"rate": 3.6},
    }  # fmt: skip


# --- the Bank of Japan ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("day", "want"),
    [(date(1998, 9, 8), None), (date(1998, 9, 9), 0.25), (date(2001, 3, 18), 0.15),
     (date(2001, 3, 19), None), (date(2015, 12, 18), None), (date(2024, 3, 18), -0.1),
     (date(2024, 3, 19), 0.05), (date(2026, 12, 18), 1.5)],
)  # fmt: skip
def test_the_boj_s_listed_targets(day, want):
    assert boj_rates.listed(day) == want


def test_the_boj_s_list_is_in_order_and_ends_with_its_last_reading():
    days = [day for day, _ in boj_rates.GUIDELINES]
    assert days == sorted(set(days))
    assert days[-1] <= boj_rates.READ_TO


@pytest.mark.parametrize(
    ("text", "want"),
    [("the uncollateralized overnight call rate to remain at around 1.5 percent. A member proposed "
      "the overnight call rate to remain at around 1.75 percent", 1.5),
     ("overnight call rate to remain at around 0 to 0.1 percent", 0.05),
     ("overnight call rate to remain at around minus 0.1 percent", -0.1),
     ("the monetary base will increase by 60-70 trillion yen", None)],
)  # fmt: skip
def test_a_boj_statement_gives_its_target(text, want):
    assert boj_rates.target(text) == want


def _pdf(*lines: str) -> bytes:
    """A PDF with one page for each line."""
    import pypdf
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    writer = pypdf.PdfWriter()
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                             NameObject("/Subtype"): NameObject("/Type1"),
                             NameObject("/BaseFont"): NameObject("/Helvetica")})  # fmt: skip
    for line in lines:
        page = writer.add_blank_page(width=600, height=200)
        page[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})  # fmt: skip
        stream = DecodedStreamObject()
        stream.set_data(f"BT /F1 12 Tf 10 100 Td ({line}) Tj ET".encode())
        page[NameObject("/Contents")] = writer._add_object(stream)
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def test_a_boj_statement_is_read_from_a_page_or_a_pdf():
    assert boj_rates.statement_text(b"<p>call\n rate</p>\xff") == "call rate \ufffd"
    pdf = _pdf("overnight call rate to remain", "at around 1.5 percent")
    assert boj_rates.statement_text(pdf) == "overnight call rate to remain at around 1.5 percent"


def test_later_boj_meetings_are_read_from_their_statements():
    url = boj_pages.BOJ_STATEMENTS.format(year=2027)
    site = "https://www.boj.or.jp/en/mopo/mpmdeci/"

    def row(day, title, href):
        link = f'<a href="{href}">{title}</a>' if href else title
        return f"<tr><td>{day}</td><td>{link}</td></tr>"

    page = "<table>" + "".join([
        row("Date", "Title", "/en/no"),
        row("Mar. 19, 2027", "Statement on Monetary Policy", "/en/mopo/mpmdeci/c.htm"),
        row("Jan. 22, 2027", "(Reference) A chart", "/en/mopo/mpmdeci/ref.htm"),
        row("Jan. 22, 2027", "A title with no link", ""),
        row("Jan. 22, 2027", "Another host", "https://example.com/en/x.htm"),
        row("Jan. 22, 2027", "No https", "http://www.boj.or.jp/en/x.htm"),
        row("Jan. 22, 2027", "A file", "file:///etc/hosts"),
        row("Jan. 22, 2027", "Plan for the purchases", "/en/mopo/mpmdeci/b.htm"),
        row("Jan. 22, 2027", "Change in the Guideline", "a.htm"),
        row("Jan. 22, 2027", "Another", "never.htm"),
    ]) + "</table>"  # fmt: skip
    said = "overnight call rate to remain at around {} percent"
    get = {url: page, f"{site}b.htm": "no rate", f"{site}state_2027/a.htm": said.format("1.75"),
           f"{site}c.htm": "nothing"}  # fmt: skip
    days = [date(2001, 3, 19), date(2026, 12, 18), date(2027, 1, 22), date(2027, 3, 19)]
    got = boj_rates.rates([*days, date(2027, 4, 28)], lambda u: get[u].encode())
    assert got == {date(2026, 12, 18): 1.5, date(2027, 1, 22): 1.75}


# --- read and pull -------------------------------------------------------------------------


def test_read_asks_each_bank_s_own_reader(monkeypatch):
    asked = []
    for name in ("boe", "boc", "rba"):
        monkeypatch.setattr(rates, name, lambda get, name=name: asked.append((name, get)) or {})
    monkeypatch.setattr(rates, "ecb", lambda days, get: asked.append((days, get)) or {})
    for bank in (BOE, BOC, RBA):
        assert rates.read(bank, [], "get") == {}
    rates.read(ECB, ["d"], "get")
    assert asked == [("boe", "get"), ("boc", "get"), ("rba", "get"), (["d"], "get")]
    assert rates.read(BOJ, [date(2025, 1, 24)], "get") == {date(2025, 1, 24): {"rate": 0.5}}


def _rba(monkeypatch, *days: date) -> dict[str, bytes]:
    found = [Decision(day, time(14, 30), True) for day in days]
    seen = []
    monkeypatch.setattr(pages, "read", lambda bank, get: seen.append((bank, get("u"))) or found)
    row = "<tr><th>9 Dec 2026</th><td>0.00</td><td>4.85</td></tr>"
    return {"u": b"x", rates.RBA_CASH: row.encode(), "seen": seen}


def test_pull_keeps_the_decisions_so_far_and_reads_each_page_once(monkeypatch):
    site = _rba(monkeypatch, date(2027, 2, 2), date(2026, 12, 8))
    asked = []

    def get(url):
        asked.append(url)
        return site[url]

    at = datetime(2026, 12, 8, 3, 30, tzinfo=UTC)
    [bar] = rates.pull(RBA, get, at)  # at the decision's own time
    assert bar.time == at.isoformat()
    assert bar.values == {"rate": 4.85, KNOWN: at.timestamp()}
    assert site["seen"] == [(RBA, b"x")]
    assert asked == ["u", rates.RBA_CASH]


def test_pull_reads_a_shared_page_once(monkeypatch):
    monkeypatch.setattr(pages, "read", lambda bank, get: get("u") and get("u") and [])
    monkeypatch.setattr(rates, "read", lambda bank, days, get: get("u") and {})
    asked = []
    now = datetime(2026, 1, 1, tzinfo=UTC)
    assert rates.pull(RBA, lambda url: asked.append(url) or b"x", now) == []
    assert asked == ["u"]


def test_a_rate_that_stays_missing_is_an_error(monkeypatch):
    site = _rba(monkeypatch, date(2026, 12, 8), date(2026, 12, 15))
    at = datetime(2026, 12, 15, 3, 30, tzinfo=UTC)
    early = rates.pull(RBA, site.__getitem__, at + rates.LATE)  # not yet posted: no bar for it
    assert len(early) == 1
    with pytest.raises(ValueError, match="^no rate for the rba decision of 2026-12-15: did its"):
        rates.pull(RBA, site.__getitem__, at + rates.LATE * 1.01)


@pytest.mark.parametrize(("rate", "fine"), [(-2.0, True), (25.0, True), (-2.01, False),
                                            (25.01, False), (float("nan"), False)])  # fmt: skip
def test_a_rate_that_is_not_plausible_is_an_error(monkeypatch, rate, fine):
    now, day = datetime(2026, 12, 20, tzinfo=UTC), date(2026, 12, 17)
    monkeypatch.setattr(cb, "load", lambda bank, read, now: [Decision(day, time(14, 15), True)])
    monkeypatch.setattr(rates, "read", lambda bank, days, get: {day: {"rate": 2.0, "main": rate}})
    if fine:
        assert [bar.values["main"] for bar in rates.pull(ECB, now=now)] == [rate]
        return
    with pytest.raises(ValueError, match="^the ecb rates of 2026-12-17 are not plausible: "):
        rates.pull(ECB, now=now)


def test_pull_defaults_to_now(monkeypatch):
    site = _rba(monkeypatch, date(2026, 12, 8), date(2999, 1, 1))
    monkeypatch.setattr(rates, "LATE", rates.LATE * 1e5)
    assert len(rates.pull(RBA, site.__getitem__)) == 1


def test_the_macro_calendar_reads_a_bank_s_rate(monkeypatch):
    from open_familyoffice.data.markets import fetchers

    monkeypatch.setattr(rates, "pull", lambda bank: [bank])
    assert fetchers.macro_calendar("boj.rate", "daily", None) == [BOJ]
    with pytest.raises(ValueError, match="fomc"):
        fetchers.macro_calendar("fomc.rate", "daily", None)  # the Fed has no such series
