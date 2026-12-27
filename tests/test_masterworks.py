"""Masterworks' paintings from their filings, with a fake SEC (#1710)."""

import json

import pytest

from open_familyoffice.art import masterworks as mw
from open_familyoffice.data import caches
from open_familyoffice.data.filings.filing_times import utc_text
from open_familyoffice.data.markets import fetchers
from open_familyoffice.store.store import Bar

CIRCULAR = b"<p>$20.00 per Class A ordinary share $1,000,000 Maximum Offering Amount</p>"
VALUE = b"<p>Item 9.1. Estimated NAV Per Share was $23.00</p>"
VAULT = (b"<p>$20.00 per Class A share Series 300 Uses Amount Acquisition of Artwork $900,000 "
         b"Expense $100,000 Total Proceeds $1,000,000</p>")  # fmt: skip
LISTED = b"<p>Item 9.1. Series Estimated NAV Per Share Series 300 $21.00 Series 301 $19.00</p>"


def _acc(n):
    return f"0001493152-24-{n:06d}"


class Sec:
    """A fake SEC with one issuer: its filings, newest first as EDGAR lists them."""

    def __init__(self, rows, older=()):
        self.asked = []
        self.pages = {"main": rows, "older": older}
        self.bodies = {_acc(n).replace("-", ""): body for n, _, _, body in (*rows, *older)}

    @staticmethod
    def _page(rows):
        return {"acceptanceDateTime": [w for _, w, _, _ in rows],
                "form": [f for _, _, f, _ in rows],
                "accessionNumber": [_acc(n) for n, _, _, _ in rows],
                "primaryDocument": [f"d{n}.htm" for n, _, _, _ in rows]}  # fmt: skip

    def __call__(self, url):
        self.asked.append(url)
        if "submissions-001" in url:
            return json.dumps(self._page(self.pages["older"])).encode()
        if "submissions" in url:
            files = [{"name": "CIK0000000077-submissions-001.json"}] if self.pages["older"] else []
            return json.dumps({"filings": {"recent": self._page(self.pages["main"]),
                                           "files": files}}).encode()  # fmt: skip
        return self.bodies[url.split("/")[-2]]


def test_a_symbol_is_an_issuer_or_one_of_its_series():
    assert mw.split("1811847") == (1811847, None)
    assert mw.split("1956601.300") == (1956601, 300)
    for bad in ("", "MW-013", "1956601.", "1956601.x", ".300"):
        with pytest.raises(ValueError, match="is not a CIK"):
            mw.split(bad)


def test_a_company_gives_a_bar_for_each_filing_that_says_something():
    sec = Sec([(3, "2024-03-01T10:00:00.000Z", "1-U", VALUE),
               (2, "2024-02-01T10:00:00.000Z", "1-K", b"never read")],
              older=[(1, "2024-01-01T10:00:00.000Z", "253G2", CIRCULAR),
                     (4, "2024-01-02T10:00:00.000Z", "253G2", b"Supplement")])  # fmt: skip
    bars = mw.Reader().fetch("77", "daily", None, sec)
    assert bars == [
        Bar("2024-01-01T10:00:00+00:00", {"offer_price": 20.0, "raised": 1_000_000.0}),
        Bar("2024-03-01T10:00:00+00:00", {"nav": 23.0}),
    ]
    folder = "https://www.sec.gov/Archives/edgar/data/77/"
    assert [u.removeprefix(folder) for u in sec.asked if folder in u] == [
        "000149315224000001/d1.htm",
        "000149315224000004/d4.htm",
        "000149315224000003/d3.htm",
    ]
    assert "CIK0000000077.json" in sec.asked[0]


def test_only_filings_after_the_last_bar_are_read():
    sec = Sec([(1, "2024-01-01T10:00:00.000Z", "253G2", CIRCULAR),
               (3, "2024-03-01T10:00:00.000Z", "1-U", VALUE)])  # fmt: skip
    got = mw.Reader().fetch("77", "daily", "2024-01-01T10:00:00+00:00", sec)
    assert [b.time for b in got] == ["2024-03-01T10:00:00+00:00"]
    assert len(sec.asked) == 2  # the list and one document


def test_a_vault_reads_each_document_once_for_all_its_series():
    sec = Sec([(1, "2024-01-01T10:00:00.000Z", "1-A POS", VAULT),
               (2, "2024-01-05T10:00:00.000Z", "253G2", CIRCULAR),
               (3, "2024-03-01T10:00:00.000Z", "1-U", LISTED)])  # fmt: skip
    reader = mw.Reader()
    first = reader.fetch("77.300", "daily", None, sec)
    assert [b.values for b in first] == [
        {"offer_price": 20.0, "raised": 1_000_000.0, "artwork_cost": 900_000.0},
        {"nav": 21.0},
    ]
    assert any(u.endswith("/partiiandiii.htm") for u in sec.asked)
    before = len(sec.asked)
    assert before == 3  # a Vault's final circular says nothing about one series
    assert [b.values for b in reader.fetch("77.301", "daily", None, sec)] == [{"nav": 19.0}]
    assert len(sec.asked) == before
    reader.clear()
    reader.fetch("77.301", "daily", None, sec)
    assert len(sec.asked) == 2 * before


def test_a_strange_file_name_is_refused():
    sec = Sec([(1, "2024-01-01T10:00:00.000Z", "1-U", VALUE)])
    reader = mw.Reader()
    with pytest.raises(ValueError, match="unexpected SEC document: "):
        reader.words(77, _acc(1), "../../x", sec)
    with pytest.raises(ValueError, match="unexpected SEC accession: "):
        reader.words(77, "../1", "d1.htm", sec)


def test_a_strange_list_of_filings_is_refused():
    page = Sec([(1, "2024-01-01T10:00:00.000Z", "1-U", VALUE)])._page([])
    odd = {"filings": {"recent": page, "files": [{"name": "../../x.json"}]}}
    with pytest.raises(ValueError, match="unexpected SEC submissions: "):
        mw.filings(77, lambda _url: json.dumps(odd).encode())
    short = {"filings": {"recent": {**page, "form": ["1-U"]}, "files": []}}
    with pytest.raises(ValueError, match="argument"):  # a list with a missing cell isn't cut
        mw.filings(77, lambda _url: json.dumps(short).encode())


def test_a_circular_without_the_series_gives_nothing():
    assert mw.read("1-A", VAULT.decode(), 999) == {}


def test_the_progress_names_the_symbol_and_counts_its_filings(monkeypatch):
    seen = []

    class Progress:
        def __init__(self, label, total):
            seen.append((label, total))

        def step(self):
            seen.append("step")

    monkeypatch.setattr(mw, "Progress", Progress)
    rows = [(n, f"2024-0{n}-01T10:00:00.000Z", "1-U", VALUE) for n in (1, 2)]
    mw.Reader().fetch("77", "daily", None, Sec(rows))
    assert seen == [("masterworks-edgar 77", 2), "step", "step"]


def test_the_fetcher_is_registered_and_the_tick_clears_it(monkeypatch):
    sec = Sec([(1, "2024-01-01T10:00:00.000Z", "253G2", CIRCULAR)])
    monkeypatch.setattr(mw.READER, "lists", {})
    monkeypatch.setattr(mw.READER, "texts", {})
    monkeypatch.setattr(fetchers, "_sec_paced", sec)
    assert mw.DATASET in fetchers.FETCHERS
    assert fetchers.BACKFILL[mw.DATASET].total_seconds() == 0
    mw.READER.fetch("77", "daily", None, sec)
    assert mw.READER.lists and mw.READER.texts
    caches.clear()
    assert not mw.READER.lists and not mw.READER.texts


def test_a_filing_time_is_utc():
    assert utc_text("2024-01-01T10:00:00.000Z") == "2024-01-01T10:00:00+00:00"


def test_an_amount_too_large_for_a_float_gives_no_bar():
    huge = b"<p>Item 9.1. Estimated NAV Per Share was $" + b"9" * 400 + b"</p>"
    sec = Sec([(2, "2024-03-01T10:00:00.000Z", "1-U", VALUE),
               (1, "2024-02-01T10:00:00.000Z", "1-U", huge)])  # fmt: skip
    bars = mw.Reader().fetch("77", "daily", None, sec)
    assert [b.time for b in bars] == ["2024-03-01T10:00:00+00:00"]


@pytest.mark.parametrize(("nav", "kept"), [
    ("0.20", True), ("2,000", True), ("0.19", False), ("2,000.01", False)])  # fmt: skip
def test_a_share_s_amount_that_is_not_plausible_gives_no_bar(nav, kept):  # #4522
    said = f"<p>Item 9.1. Estimated NAV Per Share was ${nav}</p>".encode()
    sec = Sec([(1, "2024-02-01T10:00:00.000Z", "1-U", said)])
    assert bool(mw.Reader().fetch("77", "daily", None, sec)) is kept


def test_only_the_amounts_for_one_share_have_a_range():
    assert mw.plausible({"offer_price": 20.0, "raised": 36_689_000.0, "artwork_cost": 5e6})
    assert not mw.plausible({"offer_price": 20_000.0, "raised": 5e6})
    assert not mw.plausible({"distribution": 0.0, "sale_price": 5e6})
    assert not mw.plausible({"raised": float("inf")})
