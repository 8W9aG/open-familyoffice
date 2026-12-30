"""The new listings' fitted spreads (scripts/listing_spreads.py, #4865)."""

import importlib.util
import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

ROOT = Path(__file__).parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "listing_spreads", ROOT / "scripts" / "listing_spreads.py"
)
script = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(script)
START = datetime(2020, 1, 1, 5, tzinfo=UTC)
FEE = Bar((START + timedelta(days=60)).isoformat(),
          {"fee": 0.01, "listed": START.timestamp()})  # fmt: skip


def _bars(count=80, volume=1e6, step=0.02):
    """Bars whose adjusted price goes up and down by ``step``, with a raw price of 20."""
    return [Bar((START + timedelta(days=k)).isoformat(),
                {"Close": 20.0, "Adj Close": 10 * math.exp(step * (k % 2)), "Volume": volume})
            for k in range(count)]  # fmt: skip


def test_the_fit_gives_a_known_spread():
    logs = 2.31898747 - 0.52543411 * math.log(2e7) + 0.62674637 * math.log(0.5)
    logs += 0.13561665 * math.log(20)
    assert script.fitted(2e7, 0.5, 20) == round(math.exp(logs) * 1.10529 * 1e4, 2)
    assert script.fitted(1e12, 0.5, 20) == 2.0


def test_a_spread_reads_only_the_bars_up_to_the_fee():
    found = script.measured(_bars(), FEE)
    volatility = 0.02 * math.sqrt(60 / 59) * math.sqrt(252)
    assert found == (script.fitted(2e7, volatility, 20), date(2020, 1, 1))
    later = [*_bars(61), *_bars(volume=9e9)[61:]]
    assert script.measured(later, FEE) == found


@pytest.mark.parametrize("bars", [_bars(60), _bars(volume=0), _bars(step=0)])
def test_a_stock_with_too_little_to_measure_has_none(bars):
    assert script.measured(bars, FEE) is None


def test_the_script_writes_only_the_missing_spreads(tmp_path, monkeypatch, capsys):
    (tmp_path / "tickers").mkdir()
    store, now = Store(tmp_path / "store"), START + timedelta(days=100)
    tickers = {"IWM": SimpleNamespace(sources=[], spread=None)}
    for name, bars, spread in (("A", _bars(), None), ("B", _bars(), 1), ("C", _bars(9), None),
                               ("D", None, None), ("E", _bars(), None)):  # fmt: skip
        prices = Source("alpha-vantage-prices", name)
        fees = Source(script.listing_fees.DATASET, name)
        tickers[name] = SimpleNamespace(sources=[prices, fees], spread=spread)
        (tmp_path / "tickers" / f"{name}.yaml").write_text(f"name: {name}\n")
        if bars:
            store.record(prices, bars, now)
            store.record(fees, [FEE], now)
    basket = SimpleNamespace(members=tuple(tickers))
    strategies = {"new": SimpleNamespace(baskets=("new-listings",), tickers=tuple(tickers)),
                  "old": SimpleNamespace(baskets=(), tickers=("E",))}  # fmt: skip
    registry = SimpleNamespace(tickers=tickers, baskets={"new-listings": basket},
                               strategies=strategies)  # fmt: skip
    monkeypatch.setattr(script.units, "load", lambda _: registry)
    monkeypatch.setattr(sys, "argv", ["x", str(store.root), "--registry", str(tmp_path)])
    assert script.main() == 0
    assert capsys.readouterr().out == "1 stocks have a fitted spread; none for C, D\n"
    wrote = yaml.safe_load((tmp_path / "tickers" / "A.yaml").read_text())
    assert wrote == {"name": "A", "spread": {
        "bps": script.measured(_bars(), FEE)[0], "since": date(2020, 1, 1),
        "source": script.SEC_PAGE, "checked": date(2026, 12, 30)}}  # fmt: skip
    for name in "BCDE":
        assert (tmp_path / "tickers" / f"{name}.yaml").read_text() == f"name: {name}\n"
