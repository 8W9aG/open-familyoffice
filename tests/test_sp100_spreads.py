"""The S&P 100 tickers' quoted spreads (scripts/sp100_spreads.py, #2302)."""

# Reads data: units

import importlib.util
import sys
import zipfile
from pathlib import Path

import pytest
import yaml

from open_familyoffice import units

ROOT = Path(__file__).parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "sp100_spreads", ROOT / "scripts" / "sp100_spreads.py"
)
script = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(script)


@pytest.fixture
def archive(tmp_path):
    path = tmp_path / "spreads.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("README.txt", "not a day")
        for day, share in (("02", "0.0001"), ("03", "0.0002"), ("04", "0.0009")):
            rows = f"Ticker,TradeObs,TWRQSpread\nAAPL,1,    {share}\nFB,1,0.0003\n"
            z.writestr(f"201301{day}_qes.csv", rows)
    return path


def test_a_symbol_takes_the_median_of_its_days(archive):
    assert script.medians(archive) == pytest.approx({"AAPL": 2.0, "FB": 3.0})


def test_a_renamed_company_reads_its_2013_symbol():
    assert script.quotes(["META"], {"FB": 3.333}) == {"META": (3.33, script.SEC_PAGE)}


def test_a_symbol_that_passed_to_another_company_takes_the_stand_in():
    assert script.quotes(["DELL"], {"DELL": 7.29}) == {"DELL": (9.13, script.STUDY)}


def test_a_ticker_that_ended_before_2013_has_no_quote():
    assert script.quotes(["MER"], {}) == {}


def test_a_ticker_with_no_row_and_no_stand_in_fails():
    with pytest.raises(KeyError, match="NEW"):
        script.quotes(["NEW"], {})


def test_an_old_block_is_replaced_and_the_rest_is_kept():
    text = "name: A\nspread:\n  bps: 1\n  since: 2001-04-09\nwikipedia: B\n"
    new = script.with_spread(text, 2.5, script.SEC_PAGE)
    assert new.startswith("name: A\nwikipedia: B\nspread:\n  bps: 2.5\n")
    assert new.count("spread:") == 1
    assert script.with_spread(new, 2.5, script.SEC_PAGE) == new


def test_main_writes_each_ticker(archive, tmp_path, monkeypatch, capsys):
    (tmp_path / "tickers").mkdir()
    (tmp_path / "tickers" / "AAPL.yaml").write_text("name: Apple\n")
    monkeypatch.setattr(script.units, "load", lambda path: path)
    monkeypatch.setattr(script, "universe", lambda registry: {"AAPL"})
    monkeypatch.setattr(sys, "argv", ["x", str(archive), "--registry", str(tmp_path)])
    assert script.main() == 0
    written = yaml.safe_load((tmp_path / "tickers" / "AAPL.yaml").read_text())
    assert written["spread"]["bps"] == 2.0
    assert "1 tickers" in capsys.readouterr().out


def test_every_sp100_ticker_in_the_registry_has_a_sourced_spread():
    registry = units.load(ROOT / "registry")
    tickers = script.universe(registry)
    assert "AAPL" in tickers
    without = {t for t in tickers if registry.tickers[t].spread is None}
    assert without == script.ENDED & tickers
