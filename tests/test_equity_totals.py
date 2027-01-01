"""A total with noncontrolling interests never restates a company's own equity (#5138)."""

# Reads data: registry/corrections/equity-totals.json

import json
from datetime import UTC, datetime
from types import SimpleNamespace

import equity_totals as script
import pytest

from open_familyoffice.data.filings import equity_totals, xbrl
from open_familyoffice.data.markets.fetchers import fred_known
from open_familyoffice.store.records import KNOWN
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

NOW = datetime(2027, 1, 1, tzinfo=UTC)
OWN, TOTAL = xbrl.FIELDS["equity"][0]
# APA's equity in millions. The 10-Q of August 2022 gives the total for March and December too.
# The last own value is a true restatement. The total for 2020 is an opening balance.
APA = {
    OWN: [("2021-12-31", "2022-02-22", -1595), ("2022-03-31", "2022-05-05", -18),
          ("2022-06-30", "2022-08-04", 558), ("2022-03-31", "2023-05-04", -20)],
    TOTAL: [("2020-12-31", "2022-08-04", -645), ("2021-12-31", "2022-08-04", -717),
            ("2022-03-31", "2022-08-04", 852), ("2022-06-30", "2022-08-04", 1480)],
}  # fmt: skip
TRUE = [("2021-12-31", "2022-02-22", -1595.0), ("2022-03-31", "2022-05-05", -18.0),
        ("2022-03-31", "2023-05-04", -20.0), ("2022-06-30", "2022-08-04", 558.0)]  # fmt: skip
FALSE = {("2022-08-04", "2020-12-31"), ("2022-08-04", "2021-12-31"), ("2022-08-04", "2022-03-31")}


def _document(rows):
    facts = {
        name: {
            "units": {
                "USD": [{"end": e, "filed": f, "val": v, "form": "10-Q"} for e, f, v in values]
            }
        }
        for name, values in rows.items()
    }
    return {"facts": {"us-gaap": facts}}  # fmt: skip


def _bars(rows):
    return [Bar(f"{e}T00:00:00+00:00", {"value": v, KNOWN: fred_known(f)}) for e, f, v in rows]


@pytest.fixture
def one_company(tmp_path, monkeypatch):
    """A list that names APA's three false lines only."""
    file = tmp_path / "equity-totals.json"
    file.write_text(script.text({"1841666": FALSE, "6769": set()}))
    monkeypatch.setattr(equity_totals, "FILE", file)
    equity_totals.listed.cache_clear()
    yield file
    equity_totals.listed.cache_clear()


def test_the_total_does_not_restate_a_company_s_own_equity():
    assert xbrl.facts(_document(APA), "equity") == TRUE


def test_a_company_that_tags_only_the_total_keeps_every_period():
    assert [row[:2] for row in xbrl.facts(_document({TOTAL: APA[TOTAL]}), "equity")] == [
        row[:2] for row in APA[TOTAL]]  # fmt: skip


def test_the_script_finds_the_lines_that_only_the_old_rule_gives():
    assert script.false_lines(_document(APA)) == FALSE
    assert set(script.old_rule(_document(APA))) - set(TRUE) == {
        ("2020-12-31", "2022-08-04", -645.0), ("2021-12-31", "2022-08-04", -717.0),
        ("2022-03-31", "2022-08-04", 852.0)}  # fmt: skip
    assert script.false_lines(_document(APA), "2022-08-05") == set()


def test_a_right_value_that_the_total_gave_first_is_not_false():
    rows = {OWN: [("2010-12-31", "2011-02-20", 9), ("2009-12-31", "2012-02-20", 7)],
            TOTAL: [("2009-12-31", "2011-02-20", 7), ("2008-12-31", "2011-02-20", 7)]}  # fmt: skip
    assert script.false_lines(_document(rows)) == {("2011-02-20", "2008-12-31")}


def test_the_list_has_a_line_for_each_company_with_a_false_line(one_company):
    assert one_company.read_text() == (
        '{\n"1841666": {"2022-08-04":["2020-12-31","2021-12-31","2022-03-31"]}\n}\n')  # fmt: skip
    two = script.text({"20": {("2020-01-01", "2019-01-01")}, "3": {("2020-01-01", "2019-01-01")}})
    assert list(json.loads(two)) == ["3", "20"] and len(two.splitlines()) == 4


def test_the_script_reads_a_saved_file(tmp_path):
    (tmp_path / "CIK0001841666.json").write_text(json.dumps(_document(APA)))
    assert script.company(("1841666", {"", "2023-01-01"}, tmp_path)) == ("1841666", FALSE)


def test_the_script_downloads_the_file_and_the_filings_that_it_lacks(monkeypatch):
    def supplement(cik, document, get):
        document["facts"]["us-gaap"] = _document(APA)["facts"]["us-gaap"]

    asked = []
    monkeypatch.setattr(script.spinoffs.time, "sleep", asked.append)
    monkeypatch.setattr(script.xbrl_recent, "supplement", supplement)
    monkeypatch.setattr(script.fetchers, "_sec", lambda url: (
        asked.append(url), json.dumps(_document({})).encode())[1])  # fmt: skip
    assert script.company(("1841666", {""}, None)) == ("1841666", FALSE)
    assert asked[-1] == "https://data.sec.gov/api/xbrl/companyfacts/CIK0001841666.json"


def test_the_script_writes_the_list_of_every_registered_company(tmp_path, monkeypatch, capsys):
    for cik, rows in (("1841666", APA), ("6769", {TOTAL: APA[TOTAL]})):
        (tmp_path / f"CIK{int(cik):010d}.json").write_text(json.dumps(_document(rows)))
    sources = [Source("sec-xbrl", "1841666@2021-03-01.."), Source("sec-xbrl", "6769"),
               Source("yahoo-finance", "APA")]  # fmt: skip
    registry = SimpleNamespace(tickers={"APA": SimpleNamespace(sources=sources)})
    monkeypatch.setattr(script.units, "load", lambda: registry)
    monkeypatch.setattr(script.equity_totals, "FILE", tmp_path / "new" / "list.json")
    monkeypatch.setattr("sys.argv", ["equity_totals.py", "--facts", str(tmp_path)])
    script.main()
    assert (tmp_path / "new" / "list.json").read_text() == script.text({"1841666": FALSE})
    assert "3 lines of 1 companies" in capsys.readouterr().out
    # A second run keeps what the list has, also of a company that the registry no longer has.
    (tmp_path / "new" / "list.json").write_text(script.text({"5": {("2020-01-01", "2019-01-01")}}))
    equity_totals.listed.cache_clear()
    script.main()
    equity_totals.listed.cache_clear()
    assert "4 lines of 2 companies" in capsys.readouterr().out


@pytest.mark.parametrize("symbol", ["1841666.equity", "1841666@2021-03-01...equity"])
def test_a_store_that_holds_the_old_lines_reads_as_a_new_pull(tmp_path, one_company, symbol):
    store, source = Store(tmp_path), Source("sec-xbrl", symbol)
    old = _bars(script.old_rule(_document(APA)))
    store.record(source, old, NOW)
    assert [line["values"] for line in store.records(source)] == [b.values for b in _bars(TRUE)]
    assert len(store.raw_records(source)) == len(old) == 7  # the file keeps them
    assert store.record(source, _bars(TRUE), NOW) == (0, 0)  # and a new pull adds nothing


@pytest.mark.parametrize("source", [Source("sec-xbrl", "1841666.assets"),
                                    Source("sec-xbrl", "6769.equity"),
                                    Source("fred", "1841666.equity")])  # fmt: skip
def test_another_series_keeps_every_line(tmp_path, one_company, source):
    store = Store(tmp_path)
    store.record(source, _bars(script.old_rule(_document(APA))), NOW)
    assert len(store.records(source)) == 7


def test_a_line_with_no_filing_date_stays(tmp_path, one_company):
    store, source = Store(tmp_path), Source("sec-xbrl", "1841666.equity")
    bar = Bar("2022-03-31T00:00:00+00:00", {"value": 852.0})
    store.record(source, [bar], NOW)
    assert store.bars(source) == [bar]


def test_the_committed_list_names_periods_that_ended_before_their_filing():
    equity_totals.listed.cache_clear()
    lines = equity_totals.listed()
    assert ("2022-08-04", "2022-03-31") in lines["1841666"]
    assert all(pairs and all(end < filed for filed, end in pairs) for pairs in lines.values())
