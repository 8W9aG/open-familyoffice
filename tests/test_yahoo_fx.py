"""Yahoo's daily bars of a currency pair, stamped on the day of their close (#933, #2314)."""

# Reads data: units

import json
import sys
import types
from datetime import date

import pandas as pd
import pytest

from open_familyoffice import units
from open_familyoffice.data.markets import fetchers, yahoo_fx
from open_familyoffice.store import migrations
from open_familyoffice.store.store import Bar, Store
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
    assert yahoo_fx.is_old({"time": old.time, "values": old.values})
    assert not yahoo_fx.is_old({"time": new.time, "values": new.values})
    assert yahoo_fx.is_old({"time": old.time, "values": {"Close": 1.0, "Low": 0.9}})  # either


def test_a_bar_before_the_cutover_stays_on_its_own_day_with_its_high_and_low(monkeypatch):
    # A summer day before the cutover, the cutover itself, and the day after it (#2314).
    _fake(monkeypatch, ["2008-12-01", "2010-08-03", "2010-08-04", "2010-08-05"], "Europe/London")
    bars = fetchers.yahoo("EURUSD=X", "daily", None)
    assert [b.time for b in bars] == ["2008-12-01T00:00:00+00:00", "2010-08-03T00:00:00+00:00",
                                      "2010-08-04T00:00:00+00:00"]  # fmt: skip
    assert bars[1].values == {"Open": 1.10, "High": 1.12, "Low": 1.09, "Close": 1.10}
    assert bars[2].values == {"Open": 1.10, "Close": 1.10}  # 5 August's close, at 00:00 UTC


@pytest.mark.parametrize(("time", "values", "after"), [
    # the yfinance stamp: winter and summer before the cutover, the cutover, and after it
    ("2008-12-01T00:00:00+00:00", {"Close": 1.0, "High": 1.1}, "2008-12-01"),
    ("2010-08-02T23:00:00+00:00", {"Close": 1.0, "Low": 0.9}, "2010-08-03"),
    ("2010-08-03T23:00:00+00:00", {"Close": 1.0, "High": 1.1}, None),
    ("2010-08-04T23:00:00+00:00", {"Close": 1.0, "High": 1.1}, "2010-08-04"),
])  # fmt: skip
def test_each_form_of_a_stored_line_migrates_to_the_fetcher_s_form(time, values, after):
    line = {"time": time, "seen_at": "2026-12-09T10:07:00+00:00", "values": values}
    moved = yahoo_fx.migrate(line)
    same = time == "2008-12-01T00:00:00+00:00"  # a winter day before the cutover: both forms
    assert yahoo_fx.is_old(line) is not same
    if after is None:  # the cutover's bar is dropped
        assert moved is None
        return
    assert moved is not None and moved["time"] == f"{after}T00:00:00+00:00"
    assert moved["seen_at"] == line["seen_at"]
    kept = date.fromisoformat(after) < yahoo_fx.CUTOVER
    assert moved["values"] == (values if kept else {"Close": 1.0})
    assert yahoo_fx.migrate(moved) == moved and not yahoo_fx.is_old(moved)  # a second does nothing
    assert yahoo_fx.yahoo_date(moved) == yahoo_fx.yahoo_date(line)


def test_a_line_without_high_or_low_is_already_restamped():
    line = {"time": "2008-11-30T00:00:00+00:00", "values": {"Close": 1.0}}
    assert yahoo_fx.migrate(line) == line and not yahoo_fx.is_old(line)
    assert yahoo_fx.yahoo_date(line) == date(2008, 12, 1)  # #933's stamp: a day before Yahoo's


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
    assert done["yahoo-finance/EURUSD=X"] == "2 old and 1 new lines: restamped 2, dropped 0"
    lines = [json.loads(row) for row in path.read_text().splitlines()]
    assert [(r["time"], r["seen_at"]) for r in lines] == [
        ("2026-11-29T00:00:00+00:00", "2026-11-30T10:07:00+00:00"),
        ("2026-07-01T00:00:00+00:00", "2026-07-02T10:07:00+00:00"),  # summer: 2 July London
        ("2026-11-30T00:00:00+00:00", "2026-12-01T10:07:00+00:00")]  # already new  # fmt: skip
    assert all("High" not in r["values"] and "Low" not in r["values"] for r in lines)
    again = migrations.restamp_fx(store, registry, apply=True)
    assert again["yahoo-finance/EURUSD=X"] == "0 old and 3 new lines: none restamped"
    assert "yahoo-finance/SPY" not in again and "yahoo-finance/USDJPY=X" in again
