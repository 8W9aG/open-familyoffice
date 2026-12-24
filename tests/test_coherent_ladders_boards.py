"""Tests of the boards of the paper on coherent prediction-market boards (#3785)."""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import coherent_ladders_boards as cb  # noqa: E402
import coherent_ladders_measures as cm  # noqa: E402

from open_familyoffice.store.store import Bar  # noqa: E402


def _candle(end, bid, ask, suffix=""):
    return {"end_period_ts": end, "yes_bid": {f"close{suffix}": bid},
            "yes_ask": {f"close{suffix}": ask}}  # fmt: skip


def test_a_quote_stands_until_the_next_candle_and_is_never_from_later():
    found = cb.quotes([_candle(200, "0.30", "0.40", "_dollars"), _candle(100, "0.10", "0.20")])
    assert cb.quote_at(found, 99) == (None, None)
    assert cb.quote_at(found, 100) == (0.10, 0.20)
    assert cb.quote_at(found, 199) == (0.10, 0.20)
    assert cb.quote_at(found, 200) == (0.30, 0.40)
    assert cb.prices({}, "yes_bid") is None


@pytest.mark.parametrize(("said", "value"), [
    (["3.4%", "3.4%"], 3.4), (["3.4", "3.5"], None), (["Yes"], None), ([None], None),
])  # fmt: skip
def test_actual(said, value):
    assert cb.actual([{"expiration_value": s} for s in said]) == value


def _event(quotes, end=10_000_000.0):
    n = len(quotes)
    return {"family": "gdp", "event": "E", "end": end, "strikes": [1.0, 2.0, 3.0, 4.0][:n],
            "paid": [1, 1, 0, 0][:n], "quotes": quotes, "tickers": ["KXCPI-25JAN-T1.0"],
            "closes": datetime(2025, 7, 30, 12, tzinfo=UTC), "actual": 2.0}  # fmt: skip


def test_board_keeps_the_usable_contracts():
    each = [cb.quotes([_candle(0, b, a), _candle(3600, b, 0.99)])
            for b, a in ((0.8, 0.9), (0.0, 1.0), (0.4, 0.6), (0.1, 0.2))]  # fmt: skip
    got = cb.board(_event(each), 100)
    assert got["keep"] == [0, 2, 3]
    assert got["strikes"] == [1.0, 3.0, 4.0]
    assert got["paid"] == [1, 0, 0]
    assert got["mids"] == pytest.approx([0.85, 0.5, 0.15])
    assert got["ages"] == [100, 100, 100]
    assert got["next"][0] == (0.8, 0.99)
    assert cb.board(_event(each[:3]), 100) is None


def test_gdpnow_reads_the_newest_value_known_by_then():
    rows = [{"time": f"{q}T00:00:00+00:00", "values": {"known": k, "value": v}}
            for q, k, v in (("2025-04-01", 10, 1.0), ("2025-04-01", 20, 2.0),
                            ("2025-04-01", 30, 3.0), ("2025-07-01", 15, 9.0))]  # fmt: skip
    assert cb.gdpnow(rows, "2025-04-01", 25) == 2.0
    assert cb.gdpnow(rows, "2025-04-01", 9) is None


def test_gdp_anchor_takes_its_error_from_settled_quarters_only():
    at = datetime(2025, 7, 29, tzinfo=UTC).timestamp()
    rows = [{"time": "2025-04-01T00:00:00+00:00", "values": {"known": 0, "value": 2.0}}]
    now = _event([None] * 2, at + cb.DAY)
    # Each past event reads the same nowcast of 2, and settled at 2 plus its miss.
    past = [_event([], at - 10 * cb.DAY * k) | {"actual": 2.0 + m}
            for k, m in enumerate((1.0, -1.0, 1.0, -1.0), 1)]  # fmt: skip
    got = {"at": at, "strikes": [2.0, 3.0]}
    later = _event([], at + 5 * cb.DAY) | {"actual": 99.0}
    chances = cb.gdp_anchor(now, got, 1, [*past, later], rows)
    assert chances == pytest.approx([0.5, 0.158655], abs=1e-5)
    assert cb.gdp_anchor(now, got, 1, past[:3], rows) is None


def test_cpi_anchor_falls_with_the_strike():
    bars = [Bar("2025-01-20T00:00:00+00:00", {"value": 0.3})]
    got = {"at": datetime(2025, 1, 25, tzinfo=UTC).timestamp(), "strikes": [0.2, 0.4]}
    low, high = cb.cpi_anchor(_event([]), got, bars)
    assert low > 0.5 > high
    assert cb.cpi_anchor(_event([]), got | {"at": 0.0}, bars) is None


def test_strike_of():
    assert cb.strike_of("↑ 150,000") == ("up", 150_000)
    assert cb.strike_of("↓ $85,000") == ("down", 85_000)
    assert cb.strike_of("All-time high") is None


def test_trades_gives_the_yes_price_in_time_order(tmp_path):
    rows = [{"time": "2026-01-01T00:00:02+00:00", "values": {"price": 0.9, "outcome": 1.0}},
            {"time": "2026-01-01T00:00:01+00:00", "values": {"price": 0.2, "outcome": 0.0}},
            {"time": "2026-01-01T00:00:03+00:00", "values": {"payout": 1.0}}]  # fmt: skip
    path = tmp_path / "m.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    times, found = cb.trades(path)
    assert found == pytest.approx([0.2, 0.1])
    assert times[1] - times[0] == 1


def test_btc_state_reads_only_finished_hours():
    t = np.arange(5) * 3600.0
    hours = {"t": t, "close": np.array([1, np.e, 1, np.e, 50]),
             "high": np.array([9.0, 3, 4, 3, 90]),
             "low": np.array([0.1, 2, 0.5, 2, 0.01])}  # fmt: skip
    spot, scale, high, low = cb.btc_state(hours, 3600, 4 * 3600, 8 * 3600)
    assert spot == pytest.approx(np.e)
    assert scale == pytest.approx(2.0)  # each hour moves the log by 1, for 4 hours
    assert (high, low) == (4, 0.5)


def _market(strike, paid, at=0.0, price=0.3):
    return {"strike": strike, "paid": paid, "trades": ([at], [price])}


def test_btc_board_drops_touched_and_stale_strikes():
    state = (100.0, 0.1, 110.0, 95.0)
    up = [_market(k, 0) for k in (105, 130, 115, 120)]
    got = cb.btc_board("E", "up", up, 100.0, 900.0, state)
    assert got["strikes"] == [115, 120, 130]
    assert got["anchor"] == pytest.approx([cm.touch(k, 100, 0.1) for k in (115, 120, 130)])
    down = [_market(k, 0) for k in (96, 90, 80, 85)]
    assert cb.btc_board("E", "down", down, 100.0, 900.0, state)["strikes"] == [-90, -85, -80]
    assert cb.btc_board("E", "up", up, 2.0 * cb.DAY, 9e9, state) is None
