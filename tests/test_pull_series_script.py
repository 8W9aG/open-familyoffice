"""The staging pull of the prediction-market series, and its report (#1495)."""

# Reads data: units

import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice.schedule import DAILY
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source, load

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "pull_series.py"
spec = importlib.util.spec_from_file_location("pull_series", SCRIPT)
pull_series = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pull_series)

NOW = datetime(2026, 12, 3, tzinfo=UTC)


def test_every_prediction_ticker_or_the_ones_named():
    registry = load()
    every = pull_series.series(registry, [])
    assert (Source("kalshi", "KXFED"), DAILY) in every and len(every) >= 4
    assert set(every.values()) == {DAILY}
    assert list(pull_series.series(registry, ["KALSHI-CPI"])) == [(Source("kalshi", "KXCPI"),
                                                                  DAILY)]  # fmt: skip


def test_the_report_counts_markets_trades_and_the_longest_gap(tmp_path):
    store = Store(tmp_path)
    series = Source("kalshi", "S")
    store.record(series, [Bar("2026-01-01T00:00:00+00:00", {"A": 1.0, "B": 1.0}),
                          Bar("2026-01-02T00:00:00+00:00", {"C": 1.0})], NOW)  # fmt: skip
    store.record(
        Source("kalshi", "A"),
        [
            Bar("2026-01-01T00:00:00+00:00", {"rules": 1.0}),
            Bar("2026-01-03T00:00:00+00:00", {"price": 0.5}),
            Bar("2026-01-04T00:00:00+00:00", {"price": 0.5}),
        ],
        NOW,
    )
    store.record(Source("kalshi", "B"), [Bar("2026-01-10T00:00:00+00:00", {"price": 0.5})], NOW)
    assert pull_series.report(store, series) == {
        "markets": 3, "traded": 2, "trades": 3, "first": "2026-01-03T00:00:00+00:00",
        "last": "2026-01-10T00:00:00+00:00", "longest gap days": 6.0,
        "gap from": "2026-01-04T00:00:00+00:00"}  # fmt: skip
    one = Source("kalshi", "ONE")
    store.record(one, [Bar("2026-01-01T00:00:00+00:00", {"B": 1.0})], NOW)
    assert pull_series.report(store, one)["longest gap days"] is None
    none = pull_series.report(store, Source("kalshi", "NONE"))
    assert none == {"markets": 0, "traded": 0, "trades": 0, "first": None, "last": None,
                    "longest gap days": None, "gap from": None}  # fmt: skip


def test_main_pulls_into_the_root_and_prints_a_line_a_series(tmp_path, capsys):
    def fetch(symbol, horizon, last, root=None):
        store = Store(root)
        store.record(Source("kalshi", "M"), [Bar("2026-01-02T00:00:00+00:00", {"price": 0.4})],
                     NOW)  # fmt: skip
        return [Bar("2026-01-01T00:00:00+00:00", {"M": 1.0})]

    code = pull_series.main(["--root", str(tmp_path), "KALSHI-FED"], load(), {"kalshi": fetch})
    line = json.loads(capsys.readouterr().out)
    assert code == 0 and line["series"] == "kalshi/KXFED" and line["status"] == "ok"
    assert line["markets"] == 1 and line["trades"] == 1
    again = pull_series.main(["--root", str(tmp_path), "KALSHI-FED"], load(), {"kalshi": fetch})
    assert again == 0 and json.loads(capsys.readouterr().out)["status"] == "not due"

    def broken(symbol, horizon, last, root=None):
        raise RuntimeError("down")

    other = tmp_path / "other"
    assert pull_series.main(["--root", str(other), "KALSHI-CPI"], load(), {"kalshi": broken}) == 1
    assert "down" in json.loads(capsys.readouterr().out)["status"]
