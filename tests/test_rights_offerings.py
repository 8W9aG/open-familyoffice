"""Rights offerings from SEC EDGAR as dated events (#4813), offline, on short made-up texts."""

import json
import time
import urllib.error
import urllib.parse
from datetime import UTC, date, datetime

import pytest

from open_familyoffice.data.filings import rights_offerings as rights
from open_familyoffice.data.filings import spinoffs
from open_familyoffice.data.markets import fetchers, web

FILED = date(2024, 6, 4)
GAP = " The issuer describes itself here." * 6  # so that each date has its own words around it
FUND_TEXT = (
    "The Fund is a diversified, closed-end management investment company. Holders of record on"
    " June 6, 2024 (the record date) receive one right for each share. Rights holders may buy one"
    " share for every three rights held. The offer will expire on July 2, 2024."
)
COMPANY_TEXT = (
    "Rights Offering. " * rights.MENTIONS
    + "Each right lets you purchase one share at a subscription price of $10.50 per share."
    + GAP
    + "The record date is May 31, 2024."
    + GAP
    + "The rights expire on June 26, 2024."
)


def _at(text):
    return datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=UTC).timestamp()


def test_a_fund_states_its_dates_and_its_ratio():
    assert rights.terms(FUND_TEXT, FILED, "424B5") == {
        "fund": 1.0, "record": _at("2024-06-06"), "expiry": _at("2024-07-02"),
    }  # fmt: skip


def test_a_company_states_its_price():
    assert rights.terms(COMPANY_TEXT, FILED, "424B3") == {
        "fund": 0.0, "record": _at("2024-05-31"), "expiry": _at("2024-06-26"), "price": 10.5,
    }  # fmt: skip


def test_a_497_form_is_a_funds():
    text = FUND_TEXT.replace("closed-end management investment company", "fund")
    assert rights.terms(text, FILED, "497")["fund"] == 1.0
    assert rights.terms(text, FILED, "424B5") == {}  # a company must name the offering often


def test_a_company_names_its_offering_at_least_fifteen_times():
    once_less = COMPANY_TEXT.replace("Rights Offering. ", "", 1)
    assert rights.terms(once_less, FILED, "424B3") == {}


@pytest.mark.parametrize(
    "price",
    [
        "a subscription price equal to US$10.50",
        "you may purchase one share at a price of $ 10.50",
        "to subscribe for one share for a purchase price of $10.50",
    ],
)
def test_the_price_is_read_in_each_wording(price):
    text = COMPANY_TEXT.replace("a subscription price of $10.50", price)
    assert rights.terms(text, FILED, "424B3")["price"] == 10.5


def test_an_offer_with_no_stated_terms_is_left_out():
    text = COMPANY_TEXT.replace("a subscription price of $10.50", "a price to be set")
    assert rights.terms(text, FILED, "424B3") == {}


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("expire on", "are issued on"),  # nothing says that the date is the expiry
        ("The rights expire", "It will expire"),  # nothing says what expires
        ("record date is", "meeting is"),  # no record date
        ("June 26, 2024", "June 3, 2024"),  # expired before the filing
        ("June 26, 2024", "September 3, 2024"),  # 91 days after the filing
        ("June 26, 2024", "June 31, 2024"),  # no such day
        ("May 31, 2024", "May 4, 2024"),  # 31 days before the filing
        ("May 31, 2024", "July 5, 2024"),  # 31 days after the filing
    ],
)
def test_a_text_without_both_dates_is_left_out(old, new):
    assert old in COMPANY_TEXT
    assert rights.terms(COMPANY_TEXT.replace(old, new), FILED, "424B3") == {}


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ("June 26, 2024", "June 4, 2024", "expiry"),  # the filing's own day
        ("June 26, 2024", "September 2, 2024", "expiry"),  # 90 days after it
        ("May 31, 2024", "May 5, 2024", "record"),  # 30 days before it
        ("May 31, 2024", "June 20, 2024", "record"),
    ],
)
def test_the_limits_of_the_dates_are_included(old, new, field):
    day = datetime.strptime(new, "%B %d, %Y").replace(tzinfo=UTC)
    assert rights.terms(COMPANY_TEXT.replace(old, new), FILED, "424B3")[field] == day.timestamp()


def test_the_record_date_comes_before_the_expiry():
    text = COMPANY_TEXT.replace("May 31, 2024", "June 26, 2024")
    assert rights.terms(text, FILED, "424B3") == {}


def test_the_date_named_most_often_counts():
    text = COMPANY_TEXT + (GAP + "The rights expire on June 28, 2024.") * 2
    text += (GAP + "The record date is June 5, 2024.") * 2
    found = rights.terms(text, FILED, "424B3")
    assert (found["expiry"], found["record"]) == (_at("2024-06-28"), _at("2024-06-05"))


def test_a_record_date_thirty_days_after_the_filing_counts():
    text = COMPANY_TEXT.replace("May 31, 2024", "July 4, 2024").replace("June 26", "July 20")
    assert rights.terms(text, FILED, "424B3")["record"] == _at("2024-07-04")


def test_only_the_start_of_the_text_is_read(monkeypatch):
    monkeypatch.setattr(rights, "MAX_WORDS", len(COMPANY_TEXT) - 5)
    assert rights.terms(COMPANY_TEXT, FILED, "424B3") == {}


ACCESSION = "0001193125-24-000001"
OTHER = "0001193125-23-000002"


class Sec:
    """The SEC's search, submissions and files, from a dictionary."""

    def __init__(self, texts, hits, pages=None):
        self.texts, self.hits, self.pages, self.asked = texts, hits, pages or {}, []

    def __call__(self, url):
        self.asked.append(url)
        if url.startswith(spinoffs.EFTS_URL):
            query = dict(urllib.parse.parse_qsl(url.partition("?")[2]))
            hits = self.hits(query)
            size, offset = 2, int(query["from"])
            return json.dumps(
                {"hits": {"total": {"value": len(hits)}, "hits": hits[offset : offset + size]}}
            ).encode()
        name = url.rpartition("/")[2]
        if name in self.pages:
            return json.dumps(self.pages[name]).encode()
        if name not in self.texts:
            raise urllib.error.HTTPError(url, 404, "missing", None, None)
        return self.texts[name].encode()


def _hit(accession, name, cik="0000000007"):
    return {"_id": f"{accession}:{name}", "_source": {"ciks": [cik, "0000000008"]}}


def _columns(*rows):
    names = ("accessionNumber", "acceptanceDateTime", "form")
    return {name: [row[n] for row in rows] for n, name in enumerate(names)}


def test_a_window_reads_every_page_of_the_search():
    hits = [_hit(f"0001193125-24-00000{n}", f"d{n}.htm") for n in range(5)]
    sec = Sec({}, lambda query: hits)
    found = rights._window(sec, "words", "497", date(2024, 1, 1), date(2024, 12, 31))
    assert found == {(7, f"0001193125-24-00000{n}", f"d{n}.htm") for n in range(5)}
    asked = [dict(urllib.parse.parse_qsl(url.partition("?")[2])) for url in sec.asked]
    assert [a["from"] for a in asked] == ["0", "2", "4"]
    assert asked[0] == {"q": "words", "forms": "497", "dateRange": "custom",
                        "startdt": "2024-01-01", "enddt": "2024-12-31", "from": "0"}  # fmt: skip


def test_a_window_at_the_searchs_limit_is_split(monkeypatch):
    monkeypatch.setattr(spinoffs, "EFTS_CAP", 2)
    days = {"a:1": "2024-01-01", "b": "2024-01-02", "c": "2024-01-04"}

    def hits(query):
        assert (query["q"], query["forms"]) == ("words", "497")
        return [_hit(ACCESSION, name) for name, day in days.items()
                if query["startdt"] <= day <= query["enddt"]]  # fmt: skip

    found = rights._window(Sec({}, hits), "words", "497", date(2024, 1, 1), date(2024, 1, 4))
    assert {name for _, _, name in found} == {"a:1", "b", "c"}


def test_a_single_day_at_the_limit_is_read_as_it_is(monkeypatch):
    monkeypatch.setattr(spinoffs, "EFTS_CAP", 2)
    day = date(2024, 1, 1)
    sec = Sec({}, lambda query: [_hit(ACCESSION, "a"), _hit(ACCESSION, "b"), _hit(ACCESSION, "c")])
    assert len(rights._window(sec, "words", "497", day, day)) == 3


def test_an_empty_page_ends_the_search():
    def get(url):
        return json.dumps({"hits": {"total": {"value": 9}, "hits": []}}).encode()

    assert rights._window(get, "words", "497", FILED, FILED) == set()


def test_a_search_with_no_end_is_refused(monkeypatch):
    monkeypatch.setattr(web, "MAX_PAGES", 1)
    hits = [_hit(ACCESSION, str(n)) for n in range(5)]
    with pytest.raises(ValueError, match="sec-efts"):
        rights._window(Sec({}, lambda query: hits), "words", "497", FILED, FILED)


def test_the_search_asks_each_query_for_each_form_in_each_year():
    asked = []

    def hits(query):
        asked.append((query["startdt"], query["enddt"], query["q"], query["forms"]))
        return [_hit(ACCESSION, "a.htm")] if query["forms"] == "497" else [
            _hit(OTHER, "b.htm"), _hit(OTHER, "c.htm", "9")]  # fmt: skip

    found = rights.discover(Sec({}, hits), date(2023, 7, 1), date(2024, 6, 4))
    assert found == {7: {ACCESSION: "a.htm", OTHER: "b.htm"}, 9: {OTHER: "c.htm"}}
    spans = (("2023-07-01", "2023-12-31"), ("2024-01-01", "2024-06-04"))
    assert asked == [(*s, q, f) for s in spans for q in rights.QUERIES for f in rights.FORMS]


def _filer(rows, older=None):
    main = {"filings": {"recent": _columns(*rows)}}
    pages = {"CIK0000000007.json": main}
    if older:
        main["filings"]["files"] = [{"name": "older.json"}]
        pages["older.json"] = _columns(*older)
    return pages


def test_a_filers_offers_come_in_time_order_from_every_page():
    pages = _filer([(ACCESSION, "2024-06-04T20:05:00.000Z", "424B3"), ("x", "", "8-K")],
                   [(OTHER, "2024-06-03T12:00:00.000Z", "497")])  # fmt: skip
    sec = Sec({"a.htm": COMPANY_TEXT, "b.htm": FUND_TEXT}, None, pages)
    found = rights.offers(7, {ACCESSION: "a.htm", OTHER: "b.htm"}, sec)
    assert [(when, f["fund"], f["filer"]) for when, f in found] == [
        ("2024-06-03T12:00:00+00:00", 1.0, 7.0), ("2024-06-04T20:05:00+00:00", 0.0, 7.0),
    ]  # fmt: skip
    assert sec.asked[1].endswith("/data/7/000119312524000001/a.htm")


def test_older_pages_are_read_only_when_needed():
    pages = _filer([(ACCESSION, "2024-06-04T20:05:00.000Z", "424B3")], [(OTHER, "", "497")])
    sec = Sec({"a.htm": "nothing"}, None, pages)
    assert rights.offers(7, {ACCESSION: "a.htm"}, sec) == []
    assert len(sec.asked) == 2


@pytest.mark.parametrize(
    ("accession", "name", "kind"),
    [("../x", "a.htm", "accession"), (ACCESSION, "../a.htm", "document")],
)
def test_a_name_that_could_leave_the_folder_is_refused(accession, name, kind):
    sec = Sec({}, None, _filer([(accession, "2024-06-04T20:05:00.000Z", "424B3")]))
    with pytest.raises(ValueError, match=f"unexpected SEC {kind}"):
        rights.offers(7, {accession: name}, sec)


def test_an_older_page_that_could_leave_the_folder_is_refused():
    pages = _filer([("x", "", "8-K")], [("y", "", "8-K")])
    pages["CIK0000000007.json"]["filings"]["files"][0]["name"] = "../older.json"
    with pytest.raises(ValueError, match="unexpected SEC submissions"):
        rights.offers(7, {ACCESSION: "a.htm"}, Sec({}, None, pages))


def test_only_the_documents_start_is_downloaded_into_the_text(monkeypatch):
    monkeypatch.setattr(rights, "MAX_DOC_BYTES", 10)
    sec = Sec({"a.htm": COMPANY_TEXT}, None,
              _filer([(ACCESSION, "2024-06-04T20:05:00.000Z", "424B3")]))  # fmt: skip
    assert rights.offers(7, {ACCESSION: "a.htm"}, sec) == []


def test_bars_keep_the_offers_from_the_start_and_skip_a_bad_filer(capsys):
    def hits(query):
        return [_hit(ACCESSION, "a.htm"), _hit(OTHER, "c.htm"), _hit(ACCESSION, "b.htm", "5")]

    rows = [(ACCESSION, "2024-06-04T20:05:00.000Z", "424B3"),
            (OTHER, "2024-06-03T20:05:00.000Z", "424B3")]  # fmt: skip
    sec = Sec({"a.htm": COMPANY_TEXT, "c.htm": COMPANY_TEXT}, hits, _filer(rows))
    found = rights.bars(sec, FILED, FILED)
    assert [(bar.time, bar.values["price"]) for bar in found] == [
        ("2024-06-04T20:05:00+00:00", 10.5)
    ]
    assert "rights-offerings: skipped the filer 5" in capsys.readouterr().err


def test_a_filer_whose_price_isnt_finite_is_skipped(capsys):
    def hits(query):
        return [_hit(ACCESSION, "a.htm"), _hit(ACCESSION, "b.htm", "5")]

    pages = _filer([(ACCESSION, "2024-06-04T20:05:00.000Z", "424B3")])
    pages["CIK0000000005.json"] = pages["CIK0000000007.json"]
    huge = COMPANY_TEXT.replace("$10.50", "$" + "9" * 400)
    found = rights.bars(Sec({"a.htm": COMPANY_TEXT, "b.htm": huge}, hits, pages), FILED, FILED)
    assert [bar.values["filer"] for bar in found] == [7.0]
    assert "skipped the filer 5 (a value is not finite)" in capsys.readouterr().err


def test_a_long_run_of_digits_is_read_once():
    words = "1" * rights.MAX_WORDS  # with a pattern that reads each run again, this takes minutes
    start = time.process_time()
    assert rights.RATIO.search(words) is None
    assert time.process_time() - start < 5
    assert rights.RATIO.search("12 shares for every 100 rights")


@pytest.mark.parametrize(
    ("last", "first"), [(None, rights.FIRST), ("2024-06-11T00:00:00+00:00", FILED)]
)
def test_the_edgar_fetcher_reads_the_rights_offerings(monkeypatch, last, first):
    class Clock(datetime):
        """A clock that knows the time only in UTC."""

        @classmethod
        def now(cls, tz=None):
            assert tz is UTC
            return cls(2024, 6, 20, tzinfo=tz)

    asked = []
    monkeypatch.setattr(fetchers, "datetime", Clock)
    monkeypatch.setattr(rights, "bars", lambda get, start, end: asked.append((start, end)) or [])
    assert fetchers.sec_edgar("rights-offerings", "daily", last) == []
    assert asked == [(first, date(2024, 6, 20))]


def test_a_filing_that_no_page_lists_is_left_out():
    pages = _filer([("x", "", "8-K")], [("y", "", "8-K")])
    sec = Sec({"a.htm": COMPANY_TEXT}, None, pages)
    assert rights.offers(7, {ACCESSION: "a.htm"}, sec) == []
    assert len(sec.asked) == 2


def test_a_failed_search_is_asked_again_soon_and_a_failed_file_later(monkeypatch):
    pauses = []
    monkeypatch.setattr(spinoffs.time, "sleep", pauses.append)
    retried = spinoffs.retried
    monkeypatch.setattr(spinoffs, "retried", lambda *a: retried(*a, sleep=pauses.append))
    sec = Sec({"a.htm": COMPANY_TEXT}, lambda query: [_hit(ACCESSION, "a.htm")],
              _filer([(ACCESSION, "2024-06-04T20:05:00.000Z", "424B3")]))  # fmt: skip
    failed = set()

    def get(url):
        """Fails once for the search and once for the file."""
        kind = url.startswith(spinoffs.EFTS_URL)
        if kind not in failed:
            failed.add(kind)
            raise urllib.error.HTTPError(url, 500, "error", None, None)
        return sec(url)

    assert len(rights.bars(get, FILED, FILED)) == 1
    assert pauses == [rights.SEARCH_WAIT, spinoffs.WAIT]


def test_a_search_that_keeps_failing_stops_the_pull(monkeypatch):
    asked = []
    retried = spinoffs.retried
    monkeypatch.setattr(spinoffs, "retried", lambda *a: retried(*a, sleep=lambda _: None))

    def get(url):
        asked.append(url)
        raise urllib.error.HTTPError(url, 500, "error", None, None)

    with pytest.raises(urllib.error.HTTPError):
        rights.bars(get, FILED, FILED)
    assert len(asked) == rights.SEARCH_TRIES
