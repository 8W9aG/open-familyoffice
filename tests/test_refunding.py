"""The Treasury's quarterly refunding as point-in-time events (#1396)."""

# Reads data: registry/tickers

import time as time_module
from datetime import UTC, date, datetime, time
from pathlib import Path

import pytest
import yaml

from open_familyoffice.data.macro import refunding as r
from open_familyoffice.data.macro import refunding_pages as p
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import fetchers, web
from open_familyoffice.store.store import KNOWN

NOW = datetime(2026, 12, 2, 20, tzinfo=UTC)


def _page(day: str, text: str) -> str:
    """A press release, as the Treasury's site writes it."""
    return (f"<nav>offering $1 billion</nav><article data-news-date={day} data-x=1>"
            f'<div class="x field--name-field-news-body y"><p>{text}</p></div></article>'
            "<article class=field--name-field-news-body>offering $2 billion</article>")  # fmt: skip


def _statement(day: str, three: float, ten: float, following: str = "") -> str:
    """A statement with a 3-year and a 10-year note."""
    return _page(day, f"The Treasury is offering ${three + ten} billion of securities to refund "
                 f"notes. The securities are:</p><p>A 3-year note in the amount of ${three} "
                 f"billion, maturing November 15, 2029;</p><p>A 10-year note in the amount of "
                 f"${ten} billion. "
                 f"{following}")  # fmt: skip


def _estimates(day: str, borrow: str, later: str, at: str = "") -> str:
    """The estimates for two quarters."""
    return _page(day, f"Treasury expects to {borrow} billion in debt, assuming an end-of-June cash "
                 f"balance of $850 billion. Treasury expects to {later} billion in debt, assuming "
                 f"a cash balance of $1.05 trillion. {at}")  # fmt: skip


def _links(kind: str, quarters: dict[tuple[int, int], str]) -> str:
    """An index page: each year's heading, then its quarters' links."""
    out = []
    for (year, quarter), name in quarters.items():
        out.append(f"<th colspan=4 scope=colgroup><p>{year}</p></th>" if kind == "statement"
                   else f'<th class="a" colspan=4 id={year}>{year}</th>')  # fmt: skip
        out.append(f'<a aria-label="x" href=/news/{name}>{quarter}th Quarter</a>')
    return "".join(out)


PAGES = {
    r.INDEXES["statement"]: _links("statement", {
        (2026, 3): "s3", (2026, 2): "s2", (2026, 1): "s1", (1996, 4): "old"}),
    r.INDEXES["estimates"]: _links("estimates", {
        (2026, 4): "e4", (2026, 3): "e3", (2026, 2): "e2", (2026, 1): "e1"}),
    r.HOST + "/news/e1": _estimates("2026-02-02", "borrow $574", "pay down $109", "Details will be "
                                    "released at 8:30 a.m. on Wednesday, February 4, 2026."),
    r.HOST + "/news/s1": _statement("2026-02-04", 50, 40, "The next quarterly refunding "
                                    "announcement will take place on Wednesday, May 6, 2026."),
    r.HOST + "/news/e2": _estimates("2026-05-04", "borrow $189", "borrow $671", "Details will be "
                                    "released at 8:30 a.m. on Wednesday, May 6, 2026."),
    r.HOST + "/news/s2": _statement("2026-05-06", 58, 42.5),
    r.HOST + "/news/e3": _estimates("2026-08-03", "borrow $1,007", "borrow $628", "Details will be "
                                    "released at 1 p.m. on Wednesday, August 5, 2026."),
    r.HOST + "/news/s3": _statement("2026-08-05", 58, 40, "The next quarterly refunding "
                                    "announcement will take place on Thursday, November 5, 2026."),
    r.HOST + "/news/e4": _estimates("2026-11-02", "borrow $618", "borrow $800", "Details will be "
                                    "released at 8:30 a.m. on Wednesday, November 4, 2026."),
}  # fmt: skip


def _found(first=(2026, 1)) -> list[r.Refunding]:
    return r.read(PAGES.__getitem__, first)


def _et(*when: int) -> datetime:
    return datetime(*when, tzinfo=ET)


def test_the_indexes_give_each_quarter_s_link_from_1997():
    assert p.index(PAGES[r.INDEXES["statement"]]) == {
        (2026, 3): "/news/s3", (2026, 2): "/news/s2", (2026, 1): "/news/s1"}  # fmt: skip
    assert p.index(_links("estimates", {(1997, 3): "a&amp;b", (1997, 2): "scan"})) == {
        (1997, 3): "/news/a&b"}  # fmt: skip
    with pytest.raises(ValueError, match="^a Treasury refunding index has no document$"):
        p.index("<p>Quarterly refunding</p>")


def test_an_index_takes_only_a_link_of_a_quarter_after_its_year():
    link = '<a href="/news/{}">{}</a>'
    page = ("<th colspan=4>Year</th><th colspan=4><p> 2026</p></th>"
            + link.format("a", " 2nd Quarter") + link.format("b", "Home")
            + "<abbr href=/news/c>3rd Quarter</abbr><a name=x>4th Quarter</a>"
            + "<a href=https://example.com/d>1st Quarter</a>"
            + "<th colspan=2>2025</th>" + link.format("e", "3rd Quarter"))  # fmt: skip
    assert p.index(page) == {(2026, 2): "/news/a", (2026, 3): "/news/e"}


def test_a_document_gives_its_day_and_its_own_text_only():
    assert p.document(_page("2026-02-04", "One &amp;<br>\n two")) == (date(2026, 2, 4), "One & two")
    quoted = _page("2026-02-04", "x").replace("=2026-02-04", '="2026-02-04"')
    assert p.document(quoted)[0] == date(2026, 2, 4)
    for broken in (_page("", "x"), "<article data-news-date=2026-02-04>"):
        with pytest.raises(
            ValueError, match="^a Treasury refunding release has no day or no text$"
        ):
            p.document(broken)


@pytest.mark.parametrize(("text", "sizes"), [
    # 1997: a term with a fraction and no hyphen, and a maturity date in the next sentence
    ("offering $35.0 billion of notes and bonds. – First, a 3-year note in the amount of $14.0 "
     "billion, maturing on November 15, 2000. – Second, a 9-3/4 year note, which is a reopening of "
     "the 6-1/8% note of August 15, 2007, in the amount of $11.0 billion. – Third, a 30-year bond "
     "in the amount of $10.0 billion, maturing on November 15, 2027.",
     {"note_3y": 14, "note_10y": 11, "bond_30y": 10}),
    # 1998: a note named by its maturity only, one amount with no "billion", and a bill after
    ("offering $38 billion of notes. The securities are: A 5-year note in the amount of $16.0 "
     "billion. A reopening of the 5-5/8% note of November 15, 2007, in the amount of $12.0, "
     "maturing. A 30-year bond in the amount of $10.0 billion. A bill in the amount of $25 billion",
     {"note_5y": 16, "note_10y": 12, "bond_30y": 10}),
    # 1999: the maturity after the size
    ("offering $25 billion of notes. A 5-year note in the amount of $15.0 billion, maturing on "
     "February 15, 2002. A reopening, in the amount of $10.0 billion, of the 4-3/4% Treasury note "
     "maturing on August 15, 2007.", {"note_5y": 15, "note_10y": 10}),
    ("offering $5 billion of bonds. A reopening, in an amount of $5 billion, of the 6% bond "
     "maturing on August 15, 2007.", {"bond_30y": 5}),
    # 2000: reopenings that give the maturity before the size
    ("offering $15 billion of notes. A reopening of the 6-3/4% notes of May 2000, maturing May 15, "
     "2002, in an amount of $10 billion. A reopening of the 6-1/4% bonds of May 2000, maturing May "
     "15, 2030 in an amount of $5 billion.", {"note_5y": 10, "bond_30y": 5}),
    # 2001: the sizes before the total
    ("The terms include a 5-year note in the amount of $16 billion and a reopening of the 5 "
     "percent 10-year note issued in August in the amount of $7 billion. We are offering $23 "
     "billion of notes.", {"note_5y": 16, "note_10y": 7}),
    # 2004: no full stop between two, and "in this refunding"
    ("offering, in this refunding, $40.0 billion of notes. A new 3-year note in the amount of $24 "
     "billion, maturing February 15, 2009 A new 10-year note in the amount of $16 billion",
     {"note_3y": 24, "note_10y": 16}),
])  # fmt: skip
def test_a_statement_s_sizes_in_each_wording(text, sizes):
    total = float(sum(sizes.values()))
    assert p.statement(_page("1997-10-29", text)).sizes == {"offering": total} | sizes


@pytest.mark.parametrize(("text", "error"), [
    ("no numbers", "^the refunding statement of 1997-10-29 has no total$"),
    ("offering $9 billion. A 3-year note in the amount of $8 billion",
     r"^the refunding of 1997-10-29 offers 9.0, but its sizes are \{'note_3y': 8.0\}$"),
    ("offering $9 billion. A 3-year note in the amount of $4 billion. A 3-year note in the amount "
     "of $5 billion", "^the refunding of 1997-10-29 gives note_3y twice$"),
    ("offering $9 billion. A note in the amount of $9 billion",
     "^a refunding of 1997-10-29 has a note with no term: 'A note '$"),
    ("offering $9 billion. A 20-year note in the amount of $9 billion",
     "^a refunding of 1997-10-29 has a note of 20 years$"),
])  # fmt: skip
def test_a_statement_that_does_not_read_in_full_is_refused(text, error):
    with pytest.raises(ValueError, match=error):
        p.statement(_page("1997-10-29", text))


def test_an_amount_and_a_day_without_a_year():
    assert p._billions("1.1234567", "trillion") == 1123.457
    assert p._billions("1,007.5", "billion") == 1007.5
    assert p._day("May 2", "", date(2001, 5, 2)) == date(2002, 5, 2)  # not the release's own day
    assert p._day("May 2", "", date(2001, 5, 1)) == date(2001, 5, 2)


def test_a_year_that_a_release_gives_is_kept():
    text = "will be released at 9:00 a.m. on Wednesday, May 4, 2005."
    assert p.estimates(_page("2000-01-31", text)).statement == _et(2005, 5, 4, 9)
    text = "The next quarterly refunding will take place on May 4, 2005."
    assert p.statement(_statement("2000-02-02", 1, 2, text)).following == date(2005, 5, 4)


def test_the_match_nearest_to_a_size():
    word = p._KIND
    assert p._nearest(word, "bonds, then a note", "bond") == "note"
    assert p._nearest(word, "", "of a bond, then a note") == "bond"
    assert p._nearest(word, "x", "y") is None


def test_the_sizes_may_miss_the_total_by_rounding_only():
    one = "offering $9.0 billion. A 3-year note in the amount of ${} billion"
    assert p.statement(_page("1997-10-29", one.format("8.96"))).sizes["note_3y"] == 8.96
    with pytest.raises(ValueError, match="offers 9.0"):
        p.statement(_page("1997-10-29", one.format("8.9")))


@pytest.mark.parametrize(("text", "following"), [
    ("The next quarterly refunding press conference will be held on May 2.", date(2001, 5, 2)),
    ("The next quarterly refunding press conference will be held on January 30.",
     date(2002, 1, 30)),
    ("The next quarterly refunding will be announced on May 5, 2001.", date(2001, 5, 5)),
    ("The next Quarterly Refunding will take place on Wednesday, August 1, 2001.",
     date(2001, 8, 1)),
    ("The May quarterly refunding pressconference is scheduled to be held on Wednesday, May 9.",
     date(2001, 5, 9)),
    ("We expect changes at the next quarterly refunding in May.", None),
])  # fmt: skip
def test_a_statement_s_next_day_in_each_wording(text, following):
    assert p.statement(_statement("2001-01-31", 1, 2, text)).following == following


@pytest.mark.parametrize(("text", "at"), [
    ("will be held at 1:00 PM on Wednesday, October 29, 1997.", _et(1997, 10, 29, 13)),
    ("will be held at 1p.m.on Wednesday, October 29, 1997", _et(1997, 10, 29, 13)),
    ("will be held at 1:00 p.m., on Wednesday, October 29, 1997", _et(1997, 10, 29, 13)),
    ("will be held 9 am Wednesday, October 29, 1997.", _et(1997, 10, 29, 9)),
    ("will be released at 9:00 A.M. on Wednesday, October 29.", _et(1997, 10, 29, 9)),
    ("will be released at 12:15 p.m. on Wednesday, October 29.", _et(1997, 10, 29, 12, 15)),
    ("nothing", _et(1997, 10, 29, 9)),
])  # fmt: skip
def test_the_estimates_give_the_statement_s_time(text, at):
    got = p.estimates(_page("1997-10-27", text))
    assert got == p.Estimates(date(1997, 10, 27), at, {})


def test_the_usual_statement_time_moved_on_31_july_2013():
    for day, at in (("2013-07-28", time(9)), ("2013-07-29", time(8, 30))):
        got = p.estimates(_estimates(day, "borrow $1", "borrow $2")).statement
        assert got.timetz() == at.replace(tzinfo=ET)
        assert (got.date() - date.fromisoformat(day)).days == 2


@pytest.mark.parametrize(("text", "numbers"), [
    ("Treasury expects to pay down $45 billion in debt and to target a cash balance of $50 "
     "billion. Treasury expects to borrow a net of $1.6 trillion in debt.", (-45, 50, 1600, None)),
    ("it expects net borrowing of marketable debt to total $188 billion. The estimated cash "
     "balance on March 31 is $15 billion. It expects a net pay down in marketable debt of $30 "
     "billion. The estimated cash balance on June 30 is $25 billion.", (188, 15, -30, 25)),
    ("Treasury expects to issue $1,015.5 billion in debt. Treasury expects to issue $5 billion, "
     "assuming a cash balance of approximately $7 billion. Earlier, Treasury expects to borrow $9 "
     "billion.", (1015.5, None, 5, 7)),
])  # fmt: skip
def test_the_estimates_numbers_in_each_wording(text, numbers):
    names = ("borrowing", "cash", "next_borrowing", "next_cash")
    want = {n: v for n, v in zip(names, numbers, strict=True) if v is not None}
    assert p.estimates(_page("2000-07-31", text)).numbers == want


def test_estimates_without_two_quarters_are_refused_from_july_2000():
    one = "Treasury expects to borrow $9 billion."
    assert p.estimates(_page("2000-07-30", one)).numbers == {}
    with pytest.raises(ValueError, match="^the borrowing estimates of 2000-07-31 don't give two q"):
        p.estimates(_page("2000-07-31", one))


def test_since_is_the_quarter_before_the_newest_bar():
    assert r.since(None) == r.since("1997-08-01T00:00:00+00:00") == (1997, 3)
    assert r.since("2026-11-04T13:30:00+00:00") == (2026, 3)
    assert r.since("2026-04-01T04:00:00+00:00") == (2026, 1)
    assert r.since("2026-04-01T03:00:00+00:00") == (2025, 4)  # still 31 March in New York


def test_read_takes_the_quarters_it_needs_and_the_pdf_s_numbers():
    asked = []
    got = r.read(lambda url: asked.append(url) or PAGES[url], (2026, 3))
    assert [f.quarter for f in got] == [(2026, 3), (2026, 4)]
    assert [u.rpartition("/")[2] for u in asked[2:]] == ["e3", "s3", "e4"]
    assert got[1].statement is None and got[1].at == _et(2026, 11, 4, 8, 30)
    pages = {r.INDEXES["estimates"]: _links("estimates", {(2015, 3): "x.pdf"}),
             r.INDEXES["statement"]: _links("statement", {(2015, 3): "s"}),
             r.HOST + "/news/s": _statement("2015-08-05", 24, 40)}  # fmt: skip
    (august,) = r.read(pages.__getitem__, r.START)
    assert august.estimates is p.PAST[2015, 3] and august.at == _et(2015, 8, 5, 8, 30)
    assert august.estimated == _et(2015, 8, 3, 15)


def _known(bars) -> list[tuple[str, datetime]]:
    return [(b.time, datetime.fromtimestamp(b.values[KNOWN], ET)) for b in bars]


def test_a_statement_is_known_from_the_first_release_that_named_its_day():
    got = r.bars(_found(), "statement", NOW)
    assert _known(got) == [
        ("2026-05-06T12:30:00+00:00", _et(2026, 2, 4, 8, 30)),  # named by the statement before
        ("2026-08-05T17:00:00+00:00", _et(2026, 8, 3, 15)),  # named by the estimates only
    ]
    assert {b.values["released"] for b in got} == {1.0}


def test_the_estimates_are_known_from_the_day_before():
    got = r.bars(_found(), "estimates", NOW)
    assert _known(got) == [
        ("2026-05-04T19:00:00+00:00", _et(2026, 5, 3)),
        ("2026-08-03T19:00:00+00:00", _et(2026, 8, 2)),
        ("2026-11-02T20:00:00+00:00", _et(2026, 11, 1)),
    ]
    assert [b.values["released"] for b in got] == [1.0] * 3


def test_the_sizes_and_their_changes_are_known_at_the_statement():
    got = r.bars(_found(), "sizes", NOW)
    assert [{k: v for k, v in b.values.items() if k != KNOWN} for b in got] == [
        {"offering": 100.5, "note_3y": 58, "note_10y": 42.5, "offering_change": 10.5,
         "note_3y_change": 8, "note_10y_change": 2.5},
        {"offering": 98, "note_3y": 58, "note_10y": 40, "offering_change": -2.5,
         "note_3y_change": 0, "note_10y_change": -2.5},
    ]  # fmt: skip
    assert all(datetime.fromisoformat(t) == k for t, k in _known(got))


def test_the_borrowing_and_its_revision_are_known_at_the_estimates():
    got = r.bars(_found(), "borrowing", NOW)
    assert [{k: v for k, v in b.values.items() if k != KNOWN} for b in got] == [
        {"borrowing": 189, "cash": 850, "next_borrowing": 671, "next_cash": 1050, "revision": 298},
        {"borrowing": 1007, "cash": 850, "next_borrowing": 628, "next_cash": 1050,
         "revision": 336},
        {"borrowing": 618, "cash": 850, "next_borrowing": 800, "next_cash": 1050, "revision": -10},
    ]  # fmt: skip
    assert all(datetime.fromisoformat(t) == k for t, k in _known(got))


def _first() -> list[r.Refunding]:
    """The first two quarters: the old wording gives no numbers, and only one has a bond."""
    old = p.Estimates(date(1997, 7, 28), _et(1997, 7, 30, 13), {})
    new = p.Estimates(date(1997, 10, 27), _et(1997, 10, 29, 13), {})
    sizes = {"offering": 9.0, "note_3y": 9.0}
    return [r.Refunding((1997, 3), old, p.Statement(date(1997, 7, 30), None, sizes)),
            r.Refunding((1997, 4), new, p.Statement(date(1997, 10, 29), None, {
                "offering": 9.1, "bond_30y": 9.1}))]  # fmt: skip


def test_the_first_quarter_gives_bars_with_no_change():
    one, two = r.bars(_first(), "sizes", NOW)
    assert one.values == {"offering": 9.0, "note_3y": 9.0, KNOWN: _et(1997, 7, 30, 13).timestamp()}
    assert two.values == {"offering": 9.1, "bond_30y": 9.1, "offering_change": 0.1,
                          KNOWN: _et(1997, 10, 29, 13).timestamp()}  # fmt: skip
    assert r.bars(_first(), "borrowing", NOW) == []


def test_a_change_is_to_the_nearest_million():
    one, two = _first()
    sizes = {"offering": 9.1234567}
    two = r.Refunding(two.quarter, p.Estimates(two.estimates.day, two.at, {"borrowing": 5.1234567}),
                      p.Statement(date(1997, 10, 29), None, sizes))  # fmt: skip
    assert r._numbers("sizes", two, one)["offering_change"] == 0.123
    assert "revision" not in r._numbers("borrowing", two, one)  # no estimate to compare with
    told = p.Estimates(one.estimates.day, one.at, {"borrowing": 1.0, "next_borrowing": 5.0})
    before = r.Refunding(one.quarter, told, one.statement)
    assert r._numbers("borrowing", two, before)["revision"] == 0.123
    assert r._numbers("borrowing", one, before) == {}  # the old wording after the new
    assert r._numbers("sizes", r.Refunding((1997, 4), two.estimates, None), one) == {}


def test_a_release_still_to_come_gives_no_bar():
    at = _et(2026, 8, 5, 13)
    assert len(r.bars(_found(), "statement", at)) == 2
    assert len(r.bars(_found(), "statement", at.replace(hour=12))) == 1


def test_ahead_counts_to_the_newest_day_that_was_named():
    days = {b.time[:10]: b.values for b in r.bars(_found(), "ahead", NOW)}
    assert min(days) == "2026-02-03" and max(days) == "2026-12-02"
    assert days["2026-02-03"] == {"days": 1.0} and days["2026-02-04"] == {"days": 0.0}
    assert days["2026-02-05"] == {"days": 64.0}  # named at 08:30 the day before
    assert days["2026-05-07"] == {"days": 999.0}  # that statement named no day
    assert days["2026-08-03"] == {"days": 999.0}  # the estimates came later that day
    assert days["2026-08-04"] == {"days": 1.0}
    assert days["2026-11-02"] == {"days": 3.0} and days["2026-11-03"] == {"days": 1.0}  # it moved
    assert days["2026-11-05"] == {"days": 999.0}
    assert "2026-02-07" not in days and "2026-02-08" not in days and "2026-02-06" in days
    assert r.ahead(_found(), date(2026, 2, 3))[0].time == "2026-02-03T05:00:00+00:00"


@pytest.fixture
def _in_tokyo(monkeypatch):
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time_module.tzset()
    yield
    monkeypatch.undo()
    time_module.tzset()


@pytest.mark.usefixtures("_in_tokyo")
def test_the_days_are_new_york_s_wherever_the_pull_runs():
    assert r.since("2026-04-01T03:00:00+00:00") == (2025, 4)
    late = datetime(2026, 12, 3, 4, tzinfo=UTC)  # 23:00 on 2 December in New York
    assert r.bars(_found(), "ahead", late)[-1].time == "2026-12-02T05:00:00+00:00"


def test_a_read_says_how_far_it_is(monkeypatch):
    said = []

    class Bar:
        def __init__(self, what, total):
            said.append((what, total))

        def step(self):
            said.append("step")

    monkeypatch.setattr(r, "Progress", Bar)
    _found((2026, 3))
    assert said == [("Treasury refundings read", 2), "step", "step"]


def test_an_unknown_series_is_refused():
    with pytest.raises(ValueError, match="^'tips' is not one of refunding's series: statement, "
                       "sizes, estimates, borrowing, ahead$"):  # fmt: skip
        r.bars(_found(), "tips", NOW)


def test_each_page_is_read_once_an_hour(monkeypatch):
    monkeypatch.setattr(r, "_CACHE", {})
    asked = []
    get = lambda url: asked.append(url) or url.upper()  # noqa: E731
    assert r.cached(get, NOW)("a") == r.cached(get, NOW.replace(minute=59))("a") == "A"
    assert r.cached(get, NOW)("b") == "B" and asked == ["a", "b"]
    assert r.cached(get, NOW.replace(hour=21))("a") == "A" and asked == ["a", "b", "a"]
    assert r._CACHE == {"2026-12-02T21": {"a": "A"}}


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

    monkeypatch.setattr(r.urllib.request, "urlopen", urlopen)
    read = []
    monkeypatch.setattr(r.web, "read", lambda got, what: read.append((got, what)) or b"\xc3\xa9")
    assert r.fetch("https://example.test/x") == "é"
    assert isinstance(read[0][0], Response) and read[0][1] == "treasury refunding"
    assert seen == [("https://example.test/x", web.AGENT, 60)]


def test_the_macro_calendar_reads_a_refunding_series(monkeypatch):
    asked = []
    monkeypatch.setattr(r, "_CACHE", {})
    monkeypatch.setattr(r, "fetch", lambda url: asked.append(url) or PAGES[url])
    got = fetchers.macro_calendar("refunding.sizes", "daily", "2026-08-05T17:00:00+00:00")
    assert [b.time for b in got] == ["2026-08-05T17:00:00+00:00"]
    assert r.HOST + "/news/e2" in asked and r.HOST + "/news/e1" not in asked
    count = len(asked)
    ahead = fetchers.macro_calendar("refunding.ahead", "daily", "2026-08-05T17:00:00+00:00")
    assert len(asked) == count  # the second series reads the same pages
    assert ahead[-1].time[:10] <= datetime.now(UTC).date().isoformat()
    with pytest.raises(ValueError, match="'tips' is not one of"):
        fetchers.macro_calendar("refunding.tips", "daily", "2026-08-05T17:00:00+00:00")


def test_every_series_has_a_ticker():
    symbols = {s["symbol"] for path in Path("registry/tickers").glob("REFUNDING-*.yaml")
               for s in yaml.safe_load(path.read_text())["sources"]}  # fmt: skip
    assert symbols == {f"{r.FAMILY}.{s}" for s in r.SERIES}
