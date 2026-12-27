"""The script that registers each Masterworks painting on EDGAR (#1710)."""

# Reads data: units

import importlib.util
from pathlib import Path

import pytest
import yaml

from open_familyoffice import units
from open_familyoffice.art import masterworks

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "masterworks_tickers.py"
spec = importlib.util.spec_from_file_location("masterworks_tickers", SCRIPT)
mt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mt)

OWN = "a company formed to hold a single work of art, the painting by {}, entitled Hope"


def _uses(series, raised, who=None):
    cost = raised * 9 // 10
    named = f"The Artwork held by Series {series} is a single work of art by {who}. " if who else ""
    return (f"$20.00 per Class A share {named}Series {series} Uses Amount Acquisition of Artwork "
            f"${cost:,} Expense ${raised - cost:,} Total Proceeds ${raised:,} ")  # fmt: skip


class Reader:
    """A reader of made-up filings: by CIK, each filing's form and text."""

    def __init__(self, filed):
        self.filed = filed

    def listed(self, cik, get):
        return [(f"20{cik:02d}-01-{n:02d}", form, str(n), "d.htm")
                for n, (form, _) in enumerate(self.filed[cik])]  # fmt: skip

    def words(self, cik, accession, document, get):
        form, text = self.filed[cik][int(accession)]
        assert document == ("partiiandiii.htm" if form in masterworks.AMENDED else "d.htm")
        return text


def _search(names):
    def get(url):
        start = int(url.split("start=")[1].split("&")[0])
        page = list(names.items())[start : start + mt.PAGE]
        return "".join(f"<cik>{c:010d}</cik><x/>\n<name>{n}</name>" for c, n in page).encode()

    return get


@pytest.mark.parametrize(("raw", "name"), [
    ("x A x n x d x y x x W x o x l x", "Andy Wol"), ("Pablo  Picasso ", "Pablo Picasso"),
    ("KAWS", "KAWS"), ("x KAWS", "x KAWS")])  # fmt: skip
def test_a_name_loses_the_letters_between_its_own(raw, name):
    assert mt.plain(raw) == name


def test_every_page_of_the_search_is_read():
    names = {n: f"Masterworks {n:03d}, LLC" for n in range(1, 251)} | {900: "Masterworks A &amp; B"}
    asked = []

    def get(url):
        asked.append(url)
        return _search(names)(url)

    found = mt.companies(get)
    assert len(found) == 251 and found[7] == "Masterworks 007, LLC" and found[900].endswith("A & B")
    assert [u.split("start=")[1].split("&")[0] for u in asked] == ["0", "100", "200"]


def test_a_search_with_no_short_page_is_refused(monkeypatch):
    monkeypatch.setattr(mt.web, "MAX_PAGES", 2)
    names = {n: f"Masterworks {n:03d}, LLC" for n in range(1, 251)}
    with pytest.raises(ValueError, match="^the companies called Masterworks: no short page in 2 p"):
        mt.companies(_search(names))
    assert len(mt.companies(_search(dict(list(names.items())[:150])))) == 150


def test_two_companies_with_one_number_are_refused():
    names = {10: "Masterworks 075, LLC", 11: "Masterworks 75, LLC"}
    reader = Reader({10: [("253G2", "x")], 11: [("253G2", "x")]})
    with pytest.raises(ValueError, match="^Masterworks 75, LLC is both CIK 10 and CIK 11$"):
        mt.paintings(_search(names), reader)


def test_the_artist_comes_from_the_first_circular_that_names_one():
    reader = Reader({1: [("1-U", OWN.format("Nobody")), ("253G2", "Supplement"),
                         ("253G2", OWN.format("the artist Joan Mitchell")),
                         ("253G2", OWN.format("Later"))]})  # fmt: skip
    assert mt.artist(1, reader, None) == "Joan Mitchell"
    assert mt.artist(1, Reader({1: [("253G2", "Supplement")]}), None) == ""


def test_a_vault_has_the_series_of_its_circulars_and_its_reports():
    reader = Reader({2: [
        ("1-A", _uses(300, 1_000_000, "Yayoi Kusama") + _uses(301, 2_000_000)),
        ("1-A POS", _uses(300, 1_100_000)),
        ("253G2", _uses(309, 50)),
        ("1-U", "Series Estimated NAV Per Share Series 300 $21.00 Series 302 $20.00"),
        ("1-U", "Item 9.1. Series 303 is sold. a distribution in the amount of $30.00"),
        ("1-U", "Item 9.1. Series 304 is open."), ("1-U", "Item 9.1. The officers changed."),
    ]})  # fmt: skip
    assert mt.vault(2, reader, None) == {
        300: ("Yayoi Kusama", 1_100_000.0),
        301: ("", 2_000_000.0),
        302: ("", 0.0),
        303: ("", 0.0),
    }


def test_each_painting_gets_one_file():
    names = {
        10: "Masterworks 075, LLC",
        11: "Masterworks 076, LLC",
        20: "Masterworks Vault 1, LLC",
        30: "Masterworks Vault 2, LLC",
        40: "Masterworks Administrative Services, LLC",
    }
    reader = Reader({
        10: [("253G2", OWN.format("Gerhard Richter"))], 11: [("253G2", "Supplement")],
        20: [("1-A", _uses(306, 1_000_000, "Alma Thomas") + _uses(326, 1_000_000, "A One"))],
        30: [("1-A", _uses(306, 1_000_000, "Alma Thomas") + _uses(326, 3_000_000, "B Two")
              + _uses(75, 1_000_000))],
    })  # fmt: skip
    files = mt.paintings(_search(names), reader)
    assert list(files) == ["MW-075", "MW-076", "MW-306", "MW-326-V1", "MW-326-V2"]
    assert files["MW-075"] == (
        'name: "Masterworks 075 (Gerhard Richter)"\nmarket: art\nvenue: Masterworks\n'
        "regulated: false\ncurrency: USD\ntradable: false\nsources:\n"
        '  - dataset: masterworks-edgar\n    symbol: "10"\n'
        '  - dataset: masterworks-edgar\n    symbol: "30.75"\n')  # fmt: skip
    assert files["MW-076"].startswith('name: "Masterworks 076"\n')
    assert 'symbol: "20.306"\n' in files["MW-306"] and 'symbol: "30.306"' in files["MW-306"]
    assert "(A One)" in files["MW-326-V1"] and "30.326" not in files["MW-326-V1"]
    assert "(B Two)" in files["MW-326-V2"] and "20.326" not in files["MW-326-V2"]


def test_only_missing_or_changed_files_are_written(tmp_path):
    (tmp_path / "MW-001.yaml").write_text("same")
    (tmp_path / "MW-002.yaml").write_text("old")
    files = {"MW-001": "same", "MW-002": "new", "MW-003": "added"}
    assert mt.write(files, tmp_path, save=False) == ["MW-002", "MW-003"]
    assert not (tmp_path / "MW-003.yaml").exists()
    assert mt.write(files, tmp_path, save=True) == ["MW-002", "MW-003"]
    assert (tmp_path / "MW-002.yaml").read_text() == "new"
    assert mt.write(files, tmp_path, save=True) == []


def test_the_command_lists_and_writes(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(mt, "TICKERS", tmp_path)
    monkeypatch.setattr(mt, "paintings", lambda get, reader: {"MW-001": "a", "MW-002": "b"})
    mt.main([])
    assert capsys.readouterr().out == "2 ticker(s) to write: MW-001, MW-002\n"
    mt.main(["--write"])
    assert capsys.readouterr().out == "2 ticker(s) written: MW-001, MW-002\n"
    assert (tmp_path / "MW-001.yaml").read_text() == "a"


def test_the_registry_has_every_painting_as_an_untradable_ticker():
    held = {k: t for k, t in units.load().tickers.items() if t.market == units.ART}
    assert len(held) > 500 and all(k.startswith("MW-") for k in held)
    assert not any(t.tradable for t in held.values())
    symbols = [s.symbol for t in held.values() for s in t.sources]
    assert len(set(symbols)) == len(symbols)
    assert all(masterworks.split(s) for s in symbols)
    assert [s.symbol for s in held["MW-075"].sources][0].isdecimal()


def test_a_name_with_a_quote_or_a_backslash_is_still_yaml():
    text = mt.ticker('Foo "Bar" \\q Édouard', ["77"])
    assert yaml.safe_load(text)["name"] == 'Foo "Bar" \\q Édouard'
    assert "Édouard" in text
