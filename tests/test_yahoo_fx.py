"""Yahoo's daily bars of a currency pair, stamped on the day of their close (#933)."""

import json
import sys
import types

import pandas as pd

from open_familyoffice import fetchers, migrations, units, yahoo_fx
from open_familyoffice.store import Bar, Store
from open_familyoffice.units import Source

EURUSD = Source("yahoo-finance", "EURUSD=X")


def _fake(monkeypatch, index, zone):
    """A fake yfinance whose bars are at ``index`` in ``zone``, as yfinance gives an FX day."""

    class Ticker:
        def __init__(self, symbol):
            pass

        def history(self, **kwargs):
            stamps = pd.DatetimeIndex(index, tz=zone)
            return pd.DataFrame({"Open": [1.10] * len(index), "High": [1.12] * len(index),
                                 "Low": [1.09] * len(index), "Close": [1.10] * len(index)},
                                index=stamps)  # fmt: skip

    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(Ticker=Ticker))


def test_a_pair_s_daily_bar_moves_to_the_day_of_its_close_in_winter_and_summer(monkeypatch):
    _fake(monkeypatch, ["2026-12-01", "2026-07-01"], "Europe/London")
    bars = fetchers.yahoo("EURUSD=X", "daily", None)
    # 1 December 00:00 London is 00:00 UTC; 1 July 00:00 London is 30 June 23:00 UTC.
    assert [b.time for b in bars] == ["2026-11-30T00:00:00+00:00", "2026-06-30T00:00:00+00:00"]
    assert bars[0].values == {"Open": 1.10, "Close": 1.10}  # High and Low are later: dropped


def test_only_a_pair_s_daily_bars_change(monkeypatch):
    _fake(monkeypatch, ["2026-12-01"], "America/New_York")
    spy = fetchers.yahoo("SPY", "daily", None)
    assert spy[0].time == "2026-12-01T05:00:00+00:00" and "High" in spy[0].values
    _fake(monkeypatch, ["2026-12-01 14:00"], "Europe/London")
    hourly = fetchers.yahoo("EURUSD=X", "hourly", None, now=pd.Timestamp("2026-12-02", tz="UTC"))
    assert hourly[0].time == "2026-12-01T14:00:00+00:00" and "High" in hourly[0].values


def test_restamp_and_the_old_form():
    old = Bar("2026-12-01T00:00:00+00:00", {"Close": 1.1, "High": 1.2, "Low": 1.0})
    (new,) = yahoo_fx.restamp([old])
    assert new == Bar("2026-11-30T00:00:00+00:00", {"Close": 1.1})
    assert yahoo_fx.is_old({"values": old.values}) and not yahoo_fx.is_old({"values": new.values})
    assert yahoo_fx.is_old({"values": {"Close": 1.0, "Low": 0.9}})  # either field marks it


def _lines(tmp_path):
    """A stored daily EURUSD series: two old lines, then one the new fetcher wrote."""
    store = Store(tmp_path)
    path = store.root / store._series(EURUSD)
    path.parent.mkdir(parents=True)
    rows = [{"time": "2026-11-30T00:00:00+00:00", "seen_at": "2026-11-30T10:07:00+00:00",
             "values": {"Close": 1.10, "High": 1.12, "Low": 1.09}},
            {"time": "2026-07-01T23:00:00+00:00", "seen_at": "2026-07-02T10:07:00+00:00",
             "values": {"Close": 1.20, "High": 1.21, "Low": 1.19}},
            {"time": "2026-11-30T00:00:00+00:00", "seen_at": "2026-12-01T10:07:00+00:00",
             "values": {"Close": 1.11}}]  # fmt: skip
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return store, path


def test_the_migration_dry_runs_then_restamps_only_the_old_lines(tmp_path):
    store, path = _lines(tmp_path)
    before = path.read_text()
    registry = units.load()
    found = migrations.restamp_fx(store, registry)
    assert found["yahoo-finance/EURUSD=X"] == "2 old and 1 new lines: dry run, none restamped"
    assert path.read_text() == before
    done = migrations.restamp_fx(store, registry, apply=True)
    assert done["yahoo-finance/EURUSD=X"] == "2 old and 1 new lines: restamped 2"
    lines = [json.loads(row) for row in path.read_text().splitlines()]
    assert [(r["time"], r["seen_at"]) for r in lines] == [
        ("2026-11-29T00:00:00+00:00", "2026-11-30T10:07:00+00:00"),
        ("2026-07-01T00:00:00+00:00", "2026-07-02T10:07:00+00:00"),  # summer: 2 July London
        ("2026-11-30T00:00:00+00:00", "2026-12-01T10:07:00+00:00")]  # already new  # fmt: skip
    assert all("High" not in r["values"] and "Low" not in r["values"] for r in lines)
    again = migrations.restamp_fx(store, registry, apply=True)
    assert again["yahoo-finance/EURUSD=X"] == "0 old and 3 new lines: none restamped"
    assert "yahoo-finance/SPY" not in again and "yahoo-finance/USDJPY=X" in again
