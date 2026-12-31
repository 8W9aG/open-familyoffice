"""The basket of small banks (scripts/small_banks.py, #4954)."""

import importlib.util
import io
import json
import sys
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import pytest
import yaml

from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

ROOT = Path(__file__).parents[1]
_SPEC = importlib.util.spec_from_file_location("small_banks", ROOT / "scripts" / "small_banks.py")
script = importlib.util.module_from_spec(_SPEC)
sys.modules["small_banks"] = script
_SPEC.loader.exec_module(script)

SMALL = ("2013-01", 1e6)


def _row(symbol, name, gone="null"):
    return {"symbol": symbol, "name": name, "delistingDate": gone, "exchange": "NASDAQ"}


def _monthly(first, count, close=10.0, volume=2.1e6):
    """The CSV of ``count`` monthly bars from January of the year ``first``, the newest first."""
    months = [f"{first + k // 12}-{k % 12 + 1:02}-28,{close},{volume}" for k in range(count)]
    return "\n".join(["timestamp,close,volume", *reversed(months)])


def _entry(cik, name, state):
    code = f"<state>{state}</state>" if state else ""
    return (f"<entry><address><state>M0</state></address><cik>{cik:010}</cik>"
            f"<name>{name}</name>{code}\n</company-info></entry>")  # fmt: skip


def test_two_sources_names_compare():
    assert script.key("FNB CORP /VA/") == script.key("Fnb Corp.") == "fnb"
    assert script.key("A&amp;B Bank (Old)") == "a and b bank"


def test_the_list_is_read_page_by_page_without_foreign_companies(monkeypatch):
    monkeypatch.setattr(script, "PAGE", 2)
    pages = {0: _entry(1, "One Bank", "VA") + _entry(2, "Two Bank", "M0"),
             2: _entry(3, "Three Bank", "")}  # fmt: skip
    asked = []

    def get(url):
        asked.append(url)
        return pages[int(url.split("start=")[1].split("&")[0])].encode()

    assert script.companies(get, "6022") == {"1": "One Bank", "3": "Three Bank"}
    assert len(asked) == 2 and all("SIC=6022" in u and "count=2" in u for u in asked)


def test_the_early_value_reads_the_first_twelve_months_only():
    # 10 USD times 2.1 million shares a month is 1 million USD a session
    assert script.early_value(_monthly(2013, 12)) == ("2013-01", pytest.approx(1e6))
    later = _monthly(2013, 12) + "\n2020-01-28,1000,9e9"
    assert script.early_value(later) == ("2013-01", pytest.approx(1e6))
    before = _monthly(2013, 12) + "\n2012-12-28,1000,9e9"
    assert script.early_value(before) == ("2013-01", pytest.approx(1e6))
    assert script.early_value(_monthly(2013, 11)) is None


def test_only_small_banks_with_one_company_are_chosen():
    banks = {"1": "Good Bank Inc", "2": "Twin Bank", "3": "Twin Bank Corp", "4": "Large Bank",
             "5": "Other Bank", "6": "Gone Bank",
             "7": "MVB Financial", "8": "Edge Bank"}  # fmt: skip
    listing = [_row("GOOD", "Good Bank Corp"), _row("TWIN", "Twin Bank"),
               _row("LARG", "Large Bank"), _row("OTHR", "Other Bank"),
               _row("OTHRL", "Other Bank", "2020-01-01"), _row("GONE", "Gone Bank", "2019-01-01"),
               _row("MVBF", "MVB Financial"), _row("SHOE", "Shoe Corp"),
               _row("GOODP", "Good Bank Pfd"), _row("NEWB", "Good Bank"),
               _row("EDGE", "Edge Bank")]  # fmt: skip
    early = {r["symbol"]: SMALL for r in listing} | {"LARG": ("2013-01", 2e7)}
    early |= {"EDGE": ("2013-01", script.MOST)}
    listed = {"GOOD": "1", "OTHR": "99", "LARG": "4", "MVBF": "7", "EDGE": "8"}
    # NEWB has no CIK in the list, so it stays, and GOOD wins as the shorter or first symbol
    got = script.chosen(listing, banks, early, listed)
    assert got == {"GONE": ("6", "Gone Bank"), "GOOD": ("1", "Good Bank Corp")}
    del early["GOOD"]
    assert "NEWB" in script.chosen(listing, banks, early, listed)


def test_the_class_whose_prices_start_first_is_kept():
    listing = [_row("AB", "A Bank"), _row("ABLONG", "A Bank")]
    early = {"AB": ("2015-01", 1.0), "ABLONG": ("2013-01", 1.0)}
    assert list(script.chosen(listing, {"1": "A Bank"}, early, {})) == ["ABLONG"]


def test_the_files_are_written(tmp_path, monkeypatch, capsys):
    root, registry = tmp_path / "staged", tmp_path / "registry"
    (root / "monthly").mkdir(parents=True)
    for folder in ("tickers", "baskets"):
        (registry / folder).mkdir(parents=True)
    names = {"NEWB": "New Bank", "OLDB": "Old Bank", "LATE": "Late Bank", "OTHR": "Other Bank",
             "FULL": "Full Bank"}  # fmt: skip
    (root / "listing.json").write_text(json.dumps([_row(s, n) for s, n in names.items()]))
    for symbol in names:
        first = 2015 if symbol == "LATE" else 2013
        (root / "monthly" / f"{symbol}.txt").write_text(_monthly(first, 12))
    old = script.new_ticker("OLDB", "2", "Old Bank", "NYSE", 7.0)
    full = script.new_ticker("FULL", "5", "Full Bank", "NYSE", None)
    prices_only = "\n".join(old.splitlines()[:8] + old.splitlines()[12:])
    (registry / "tickers" / "OLDB.yaml").write_text(prices_only + "\n")
    (registry / "tickers" / "FULL.yaml").write_text(full)
    other = script.new_ticker("OTHR", "77", "Another company", "NYSE", None)
    (registry / "tickers" / "OTHR.yaml").write_text(other)
    archive = tmp_path / "spreads.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("day.csv", "Ticker,TWRQSpread\nNEWB,0.00123\nLATE,0.5\nOLDB,0.9\n")

    class Reg:
        """The parts of a registry that the script reads."""

        def __init__(self):
            self.tickers = {}
            for path in (registry / "tickers").glob("*.yaml"):
                rows = yaml.safe_load(path.read_text())["sources"]
                sources = [type("S", (), r) for r in rows]
                self.tickers[path.stem] = type("T", (), {"sources": sources})

    monkeypatch.setattr(script.units, "load", lambda _path: Reg())
    ciks = {name: k for k, name in enumerate(names.values(), 1)}

    def sec(url):
        if url == script.CIKS:
            return json.dumps({"0": {"ticker": "NEWB", "cik_str": 1}}).encode()
        listed = "".join(_entry(c, n, "VA") for n, c in ciks.items())
        return (listed if "SIC=6022" in url else "").encode()

    monkeypatch.setattr(script, "retried", lambda get: sec)
    monkeypatch.setattr(script, "limited", lambda get, gap: get)
    args = [str(archive), "--root", str(root), "--registry", str(registry)]
    assert script.main(args) == 0
    assert "4 small banks; left out for another ticker's id: ['OTHR']" in capsys.readouterr().out
    read = {p.stem: yaml.safe_load(p.read_text()) for p in (registry / "tickers").glob("*.yaml")}
    assert read["NEWB"]["spread"]["bps"] == 12.3 and read["NEWB"]["venue"] == "NASDAQ"
    assert [s["symbol"] for s in read["NEWB"]["sources"]] == ["NEWB", "1", "1"]
    assert "spread" not in read["LATE"]  # the file's LATE was another company in 2013
    assert read["OLDB"]["spread"]["bps"] == 7  # another strategy's cost never changes
    assert [s["dataset"] for s in read["OLDB"]["sources"]] == [
        "alpha-vantage-prices", "sec-edgar", "sec-xbrl"]  # fmt: skip
    assert (registry / "tickers" / "FULL.yaml").read_text() == full
    assert (registry / "tickers" / "OTHR.yaml").read_text() == other
    group = yaml.safe_load((registry / "baskets" / "small-banks.yaml").read_text())
    assert group["members"] == ["FULL", "LATE", "NEWB", "OLDB"] and group["kind"] == "set"
    monkeypatch.setattr(script, "retried", lambda get: pytest.fail("the lists are kept"))
    monkeypatch.setattr(
        script, "reports", lambda store, symbol, cik: (symbol, cik) != ("LATE", "3")
    )
    assert script.main([*args, "--store", str(tmp_path)]) == 0
    assert "1 have no earnings 8-K or no EPS: ['LATE']" in capsys.readouterr().out
    group = yaml.safe_load((registry / "baskets" / "small-banks.yaml").read_text())
    assert group["members"] == ["FULL", "NEWB", "OLDB"]


@pytest.mark.parametrize(("filed", "item", "eps", "expected"), [
    ("2014-02-01", "8-K 2.02", True, True),
    ("2014-01-01", "8-K 2.02", True, True),
    ("2014-03-01", "8-K 2.02", True, True),
    ("2013-12-31", "8-K 2.02", True, False),
    ("2014-03-02", "8-K 2.02", True, False),
    ("2014-02-01", "8-K 5.02", True, False),
    ("2014-02-01", "8-K 2.02", False, False),
])  # fmt: skip
def test_a_member_reports_earnings_while_it_trades(tmp_path, filed, item, eps, expected):
    store, now = Store(tmp_path), datetime(2026, 1, 1, tzinfo=UTC)
    assert not script.reports(store, "AB", "1")
    for day in ("2014-01-01", "2014-03-01"):
        store.record(Source("alpha-vantage-prices", "AB"),
                     [Bar(f"{day}T00:00:00+00:00", {"Close": 1.0})], now, "daily")  # fmt: skip
    release = Bar(f"{filed}T00:00:00+00:00", {item: 1.0})
    store.record(Source("sec-edgar", "1"), [release], now, "daily")
    if eps:
        quarter = Bar("2013-12-31T00:00:00+00:00", {"value": 1.0})
        store.record(Source("sec-xbrl", "1.eps_diluted_q"), [quarter], now, "daily")
    assert script.reports(store, "AB", "1") is expected


def test_a_long_basket_wraps_and_quotes_words_that_yaml_reads_as_true():
    members = [*(f"BANK{k}" for k in range(40)), "ON"]
    text = script.basket(members)
    assert yaml.safe_load(io.StringIO(text))["members"] == members
    assert max(map(len, text.splitlines()[4:])) <= 100


def test_repeated_full_pages_stop_at_the_limit(monkeypatch):
    monkeypatch.setattr(script, "PAGE", 1)
    monkeypatch.setattr(script, "MAX_PAGES", 2)
    pages = iter([_entry(i, "Bank", "VA").encode() for i in (1, 2)])
    assert script.companies(lambda _: next(pages), "6022") == {"1": "Bank", "2": "Bank"}


def test_venue_is_one_yaml_string():
    venue = 'Yes: "exchange" #1'
    assert yaml.safe_load(script.new_ticker("NEWB", "1", "Bank", venue, None))["venue"] == venue
