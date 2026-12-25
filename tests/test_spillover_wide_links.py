"""The customers that 1,000 stocks' 10-Ks name: the right company, name and report (#3884)."""

# Reads data: papers/supplier-spillovers-wide

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import spillover_company_names as company_names  # noqa: E402
import spillover_wide_links as links  # noqa: E402

YES = "Sales to Zenith Foods, Inc. were 15% of net sales."


@pytest.mark.parametrize(("name", "words"), [
    ("Best Buy Co., Inc.", ["Best", "Buy"]),
    ("LIONS GATE ENTERTAINMENT CORP /CN/", ["LIONS", "GATE", "ENTERTAINMENT"]),
    ("Teck Resources Ltd - Class B - Class B (Sub Voting)", ["Teck", "Resources"]),
    ("McKesson Corp", ["McKesson"]),
    ("Lowe's Companies Inc", ["Lowes"]),
])  # fmt: skip
def test_the_core_of_a_name_leaves_out_its_legal_form(name, words):
    assert company_names.core(name) == words


def test_two_lists_names_of_one_company_have_one_bare_form():
    assert company_names.bare("SigmaAldrich Corp") == company_names.bare("SIGMA ALDRICH CORP")
    assert company_names.bare("Smith & Wesson") == company_names.bare("SMITH AND WESSON INC")
    assert company_names.bare("Smith") != company_names.bare("Smithson")


def test_edgar_s_list_gives_every_company_of_a_name():
    lines = ["CAVIUM, INC.:0001175609:\n", "CAVIUM NETWORKS:0001175609:\n",
             "CAVIUM LTD:0000000008:", ":0001036125:\n", "A: B CORP:0000000009:\n",
             "no number\n"]  # fmt: skip
    got = company_names.named(lines)
    assert got["CAVIUM"] == {1175609, 8}
    assert got["CAVIUMNETWORKS"] == {1175609}
    assert got["AB"] == {9}
    assert "" not in got


def test_a_report_is_needed_for_550_days_before_a_year_and_in_it():
    assert links.needed([2016], "2014-06-29T00:00:00+00:00")
    assert not links.needed([2016], "2014-06-28T23:00:00+00:00")
    assert links.needed([2016], "2016-12-31T23:00:00+00:00")
    assert not links.needed([2016], "2017-01-01T00:00:00+00:00")
    assert links.needed([2010, 2018], "2017-01-01T00:00:00+00:00")
    assert not links.needed([], "2017-01-01T00:00:00+00:00")


def edgar(filed):
    """EDGAR's submissions pages, for companies with a list of (form, day) each."""

    def get(url):
        cik = int(url.rsplit("CIK", 1)[1].split(".")[0])
        rows = filed[cik]
        recent = {"form": [f for f, _ in rows],
                  "acceptanceDateTime": [f"{d}T21:30:00.000Z" for _, d in rows],
                  "accessionNumber": [f"{cik}-{n}" for n in range(len(rows))]}  # fmt: skip
        return json.dumps({"name": f"Name {cik}", "formerNames": [{"name": f"Old {cik}"}],
                           "filings": {"recent": recent, "files": []}}).encode()  # fmt: skip

    return get


def test_a_company_has_its_names_and_the_reports_of_its_years():
    get = edgar({7: [("10-K", "2016-02-01"), ("10-K", "2015-02-01"), ("10-Q", "2015-05-01"),
                     ("10-K", "2011-02-01")]})  # fmt: skip
    assert links.company(7, [2016], get) == {
        "cik": 7, "names": ["Name 7", "Old 7"],
        "reports": [("2015-02-01T21:30:00+00:00", "7-1"),
                    ("2016-02-01T21:30:00+00:00", "7-0")]}  # fmt: skip


def test_a_delisted_stock_s_company_is_the_only_one_of_its_name_with_a_report(monkeypatch):
    get = edgar(
        {7: [("10-K", "2016-02-01")], 8: [("D", "2016-02-01")], 9: [("10-K", "2015-06-01")]}
    )
    assert links.identified([2016], {7, 8}, get)["cik"] == 7
    assert links.identified([2016], {8}, get) is None
    assert links.identified([2016], {7, 9}, get) is None  # two could be it
    assert links.identified([2016], set(), get) is None
    monkeypatch.setattr(links, "NAMESAKES", 1)
    assert links.identified([2016], {7, 8}, get) is None
    assert links.identified([2016], {7}, get)["cik"] == 7


def test_a_symbol_with_prices_after_its_last_day_is_another_company_s():
    assert links.reused(["2016-01-05", "2015-01-05"], "2016-01-04")
    assert not links.reused(["2016-01-04"], "2016-01-04")
    assert not links.reused([], "2016-01-04")
    assert not links.reused(["2026-01-04"], "null")


@pytest.fixture
def staged(tmp_path):
    """Four stocks: one listed, one delisted, one whose symbol was reused, and one never pulled."""
    folder = tmp_path / "staged"
    for name in ("daily", "earnings"):
        (folder / name).mkdir(parents=True)
    listing = [("UP", "Up Corp", "null"), ("GONE", "Gone Corp", "2016-06-01"),
               ("USED", "Used Corp", "2016-06-01"), ("SPX", "Big Corp", "null")]  # fmt: skip
    (folder / "listing.json").write_text(json.dumps(
        [{"symbol": s, "name": n, "delistingDate": d} for s, n, d in listing]))  # fmt: skip
    (folder / "ciks.json").write_text(json.dumps({"UP": 7}))
    (folder / "universe.json").write_text(json.dumps(
        {"2016": ["UP", "GONE", "USED", "SPX"], "2024": ["UP"]}))  # fmt: skip
    for symbol, last in (("UP", "2026-01-02"), ("GONE", "2016-06-01"), ("USED", "2020-01-02")):
        (folder / "daily" / f"{symbol}.txt").write_text(json.dumps({last: {}}))
        (folder / "earnings" / f"{symbol}.txt").write_text("[1, 2]" if symbol != "USED" else "[]")
    return folder


FILED = {7: [("10-K", "2016-02-01"), ("10-K", "2024-02-01")], 8: [("10-K", "2015-02-01")],
         9: [("10-K", "2015-02-01")]}  # fmt: skip


def test_every_stock_of_the_universe_has_an_entry(staged):
    lookup = {"GONE": {8}, "USED": {9}}
    got = links.companies(staged, lookup, 2023, edgar(FILED))
    assert list(got) == ["GONE", "UP", "USED"]
    assert (got["GONE"]["cik"], len(got["GONE"]["reports"])) == (8, 1)
    assert got["UP"]["names"] == ["Up Corp", "Name 7", "Old 7"]
    assert [r[0][:4] for r in got["UP"]["reports"]] == ["2016"]
    assert got["USED"] == {"cik": None, "names": ["Used Corp"], "reports": [], "gone": "2016-06-01"}
    later = links.companies(staged, lookup, 2024, edgar(FILED))
    assert [r[0][:4] for r in later["UP"]["reports"]] == ["2016", "2024"]
    assert list(links.followed(staged, got)) == ["UP"]  # GONE is delisted, USED has no consensus


ONE, TWO = "0000000007-16-000001", "0000000007-17-000002"  # accession numbers


def filing(words):
    return f"<DOCUMENT>\n<TYPE>10-K\n<p>{words}</p><p>{words}</p>\n".encode()


def test_a_filing_gives_each_passage_once():
    assert links.read(filing(YES)) == ["Sales to Zenith Foods, Inc were 15% of net sales."]


def test_each_report_is_read_once_and_written_whole(tmp_path, monkeypatch):
    class Now:
        """Runs a task at once, in this process."""

        def __init__(self, *_):
            self.got = None

        __enter__ = lambda self: self  # noqa: E731
        __exit__ = lambda *_: None  # noqa: E731

        def submit(self, task, *args):
            self.got = task(*args)
            return self

        def result(self):
            return self.got

    monkeypatch.setattr(links, "ProcessPoolExecutor", Now)
    monkeypatch.setattr(links, "READERS", 1)
    asked = []

    def get(url):
        asked.append(url)
        return filing(YES)

    found = {"A": {"cik": 7, "reports": [("2016", ONE)]}, "B": {"cik": 7, "reports": [
        ("2016", ONE), ("2017", TWO)]}}  # fmt: skip
    assert links.passages(tmp_path, found, get) == 2
    assert (
        asked[0]
        == "https://www.sec.gov/Archives/edgar/data/7/000000000716000001/0000000007-16-000001.txt"
    )
    assert json.loads((tmp_path / "passages" / f"7-{TWO}.json").read_text()) == links.read(
        filing(YES)
    )
    assert links.passages(tmp_path, found, get) == 0
    assert len(asked) == 2


@pytest.mark.parametrize("bad", ["../../x", "0-1", ONE + "/x", ""])
def test_a_malformed_accession_number_is_no_file_name(tmp_path, bad):
    asked = []
    found = {"A": {"cik": 7, "reports": [("2016", ONE), ("2017", bad)]}}
    with pytest.raises(ValueError, match="^not an accession number: "):
        links.passages(tmp_path, found, asked.append)
    assert asked == []


NAMED = company_names.Names({"ZEN": ["Zenith Foods Inc", "ZENITH FOODS INC /DE/", "Old Zen Corp"],
                     "GAP": ["Gap Inc"], "SW": ["Smith & Wesson"], "XY": ["XY Corp"]},
                    {"WMT": r"Wal-?[Mm]art\b"})  # fmt: skip


@pytest.mark.parametrize(("passage", "symbols"), [
    (YES, {"ZEN"}),
    ("ZENITH FOODS and Walmart", {"ZEN", "WMT"}),
    ("sales to Old Zen", {"ZEN"}),
    ("Zenith, Foods", {"ZEN"}),
    ("the gap in our sales, and Gap Stores", {"GAP"}),
    ("the gap in our sales", set()),
    ("Smith & Wesson", {"SW"}),
    ("Smith and Wesson", {"SW"}),
    ("Zenith Foodservice", set()),
    ("XY", set()),  # too short to look for
])  # fmt: skip
def test_a_passage_names_a_company_by_any_of_its_names(passage, symbols):
    assert set(NAMED.find(passage)) == symbols


def test_a_name_that_is_a_common_word_is_not_looked_for(monkeypatch):
    monkeypatch.setattr(company_names, "COMMON", frozenset({"gap"}))
    assert company_names.Names({"GAP": ["Gap Inc", "Gap Stores"]}, {}).find("Gap") == {}


def test_two_names_of_one_company_give_its_place_in_one_order():
    both = company_names.Names({"SNX": ["TD SYNNEX CORP", "SYNNEX CORP"]}, {})
    assert both.find("With TD Synnex") == {"SNX": 8}  # "synnex" sorts before "td"


def test_a_reader_sees_the_words_around_a_name():
    text = "a" * 500 + "NAME" + "b" * 500
    assert links.shown(text, 500) == "a" * links.SHOWN + "NAME" + "b" * (links.SHOWN - 4)
    assert links.shown("NAME", 0) == "NAME"


@pytest.fixture
def root(tmp_path):
    """One company with two share classes and one report."""
    (tmp_path / "passages").mkdir()
    (tmp_path / "passages" / "7-0-1.json").write_text(json.dumps(
        ["A long passage on Walmart and Zenith Foods", "A short one on Walmart"]))  # fmt: skip
    return tmp_path


REPORTS = [("2016-02-01T21:30:00+00:00", "0-1")]


def test_a_row_holds_the_shortest_passage_and_not_the_company_itself(root):
    found = {"ZEN": {"cik": 7, "reports": REPORTS}, "ZENB": {"cik": 7, "reports": REPORTS},
             "NONE": {"cik": None, "reports": []}}  # fmt: skip
    first, second = links.linked(root, found, NAMED)
    assert first == {"supplier": "ZEN", "cik": 7, "accepted": REPORTS[0][0], "accession": "0-1",
                     "customers": {"WMT": "A short one on Walmart"}}  # fmt: skip
    assert second["supplier"] == "ZENB"


def test_only_judged_customers_count_and_an_unread_pair_stops(tmp_path):
    path = tmp_path / "pairs.jsonl"
    assert links.verdicts(path) == {}
    path.write_text("".join(json.dumps({"supplier": "ZEN", "customer": c, "buys": b}) + "\n"
                            for c, b in (("WMT", True), ("GAP", False))))  # fmt: skip
    known = links.verdicts(path)
    rows = [{"supplier": "ZEN", "customers": {"WMT": "a", "GAP": "b"}}]
    assert links.judged(rows, known) == [{"supplier": "ZEN", "customers": ["WMT"]}]
    rows.append({"supplier": "ZEN", "customers": {"TGT": "c"}})
    with pytest.raises(ValueError, match=r"1 pairs have no verdict, such as \('ZEN', 'TGT'\)"):
        links.judged(rows, known)


def test_the_command_writes_the_links_and_prints_the_unread_pairs(
        root, staged, tmp_path, monkeypatch, capsys):  # fmt: skip
    monkeypatch.setattr(links, "limited", lambda get: get)
    monkeypatch.setattr(links, "retried", lambda get: get)
    monkeypatch.setattr(links.fetchers, "_sec", lambda _: b"GONE CORP:0000000008:\n")
    calls = []

    def companies(folder, lookup, last, _):
        calls.append((folder, lookup, last))
        return {"UP": {"cik": 7, "names": ["Up Corp"], "reports": REPORTS, "gone": "null"}}

    monkeypatch.setattr(links, "companies", companies)
    monkeypatch.setattr(links, "passages", lambda *_: 0)
    pairs = tmp_path / "pairs.jsonl"
    common = ["--root", str(root), "--staged", str(staged), "--pairs", str(pairs)]
    links.main(common)
    assert calls == [(staged, {"GONE": {8}}, links.LAST)]
    assert "1 reports of 1 stocks name 1 pairs" in capsys.readouterr().out
    links.main(common)
    assert len(calls) == 1  # the companies are kept
    capsys.readouterr()
    links.main([*common, "--unread"])
    assert capsys.readouterr().out == "UP -> WMT: A short one on Walmart\n"
    pairs.write_text(json.dumps({"supplier": "UP", "customer": "WMT", "buys": False}) + "\n")
    links.main([*common, "--unread"])
    assert capsys.readouterr().out == ""


def test_the_filings_step_stages_the_suppliers_that_have_a_customer(tmp_path, monkeypatch):
    rows = [{"supplier": s, "cik": k, "customers": {"WMT": "x"}} for s, k in
            (("B", 9), ("A", 7), ("AB", 7), ("NO", 8))]  # fmt: skip
    (tmp_path / links.LINKS).write_text("".join(json.dumps(r) + "\n" for r in rows))
    pairs = tmp_path / "pairs.jsonl"
    verdicts = [{"supplier": r["supplier"], "customer": "WMT", "buys": r["supplier"] != "NO"}
                for r in rows]  # fmt: skip
    pairs.write_text("".join(json.dumps(v) + "\n" for v in verdicts))
    seen = []
    monkeypatch.setattr(
        links.filings, "pull", lambda *given, **more: seen.append((*given[:2], more))
    )
    links.main(["--root", str(tmp_path), "--pairs", str(pairs), "--filings"])
    assert seen == [(tmp_path, [7, 9], {"start": links.OWN, "workers": links.READERS})]


def test_every_judged_pair_is_there_once():
    lines = links.PAIRS.read_text().splitlines()
    known = links.verdicts(links.PAIRS)
    assert len(known) == len(lines)
    assert not [pair for pair in known if pair[0] == pair[1]]
    assert sum(known.values()) > 500
