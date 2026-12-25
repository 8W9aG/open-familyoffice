"""Tests for buying no on monthly Bitcoin long shots while Bitcoin is calm (draw-1213043454)."""

# Reads data: units

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting.event_contracts import NO, SIGNALS, Contract, Order, Trade
from open_familyoffice.betting.event_replay import step_for
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_monthly_calm_long_shot_fade as m

AT = datetime(2025, 3, 1, tzinfo=UTC)
ID = "polymarket-btc-monthly-calm-long-shot-fade"
DAY = timedelta(days=1)


def _bars(recent: float, usual: float = 0.04, count: int = 366, last: datetime = AT - DAY,
          tail: int = 30) -> list[Bar]:  # fmt: skip
    """``count`` daily closes whose returns alternate ±``usual``, then ±``recent`` for ``tail``."""
    moves = [usual] * (count - 1 - tail) + [recent] * tail
    logs = [0.0]
    for k, move in enumerate(moves):
        logs.append(logs[-1] + (move if k % 2 else -move))
    return [Bar((last - (count - 1 - k) * DAY).isoformat(), {"Close": 100.0 * math.exp(x)})
            for k, x in enumerate(logs)]  # fmt: skip


def _contract(market: str, price: float | None, closes_in: float = 20) -> Contract:
    trades = () if price is None else (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "bitcoin-hit-price-monthly", AT - 10 * DAY, AT + closes_in * DAY,
                    trades, None, None)  # fmt: skip


def _orders(bars: list[Bar], open_: list[Contract], **params: float) -> list[Order]:
    orders, state = m.step(AT, open_, {**params, SIGNALS: {m.SIGNAL: bars}}, "kept")
    assert state == "kept"
    return orders


def test_calm_is_the_recent_volatility_over_the_base_volatility():
    level = m.calm(_bars(0.02), AT, 30, 365)
    # 30 returns of ±2% and 335 of ±4%, with a mean of 0 by symmetry up to one return.
    assert level == pytest.approx(0.02 / math.sqrt((30 * 0.02**2 + 335 * 0.04**2) / 365), rel=1e-2)
    assert m.calm(_bars(0.04), AT, 30, 365) == pytest.approx(1.0, rel=1e-4)
    # Only the last base + 1 closes count.
    assert m.calm([Bar("2020-01-01T00:00:00+00:00", {"Close": 1.0}), *_bars(0.04)],
                  AT, 30, 365) == pytest.approx(1.0, rel=1e-4)  # fmt: skip


def test_calm_is_unknown_with_too_few_closes_a_gap_a_stale_close_or_no_moves():
    assert m.calm(_bars(0.02, count=365), AT, 30, 365) is None
    gap = _bars(0.02)
    del gap[100]
    assert m.calm([Bar("2020-01-01T00:00:00+00:00", {"Close": 1.0}), *gap], AT, 30, 365) is None
    assert m.calm(_bars(0.02, last=AT - 2 * DAY), AT, 30, 365) is not None
    assert m.calm(_bars(0.02, last=AT - 3 * DAY), AT, 30, 365) is None
    assert m.calm(_bars(0.0, usual=0.0), AT, 30, 365) is None


def test_it_buys_no_on_long_shots_in_the_band_only_while_bitcoin_is_calm():
    unit = units.load().strategies[ID]
    assert step_for(unit) is m.step
    open_ = [
        _contract("MID", 0.2),
        _contract("LOW-EDGE", 0.05),
        _contract("HIGH-EDGE", 0.35, closes_in=31),
        _contract("TOO-LOW", 0.04),
        _contract("TOO-HIGH", 0.36),
        _contract("NO-TRADE", None),
        _contract("TOO-FAR", 0.2, closes_in=31.01),
    ]
    params = dict(unit.parameters)
    orders = _orders(_bars(0.02), open_, **params)
    assert [o.market for o in orders] == ["MID", "LOW-EDGE", "HIGH-EDGE"]
    assert orders[0] == Order("MID", NO, 0.02)
    assert _orders(_bars(0.04), open_, **params) == []
    assert _orders(_bars(0.02, count=10), open_, **params) == []


def test_the_ratio_is_inclusive():
    bars = _bars(0.02)
    level = m.calm(bars, AT, 30, 365)
    assert level is not None
    open_ = [_contract("M", 0.2)]
    assert _orders(bars, open_, ratio=level) == [Order("M", NO, m.STAKE)]
    assert _orders(bars, open_, ratio=level - 1e-9) == []


def test_its_defaults_are_the_specs_parameters():
    params = units.load().strategies[ID].parameters
    assert params == {"recent": m.RECENT, "base": m.BASE, "ratio": m.RATIO,
                      "days_to_close": m.DAYS_TO_CLOSE, "low": m.LOW, "high": m.HIGH,
                      "stake": m.STAKE}  # fmt: skip
    assert [o.market for o in _orders(_bars(0.02), [_contract("M", 0.2)])] == ["M"]
    assert _orders(_bars(0.04), [_contract("M", 0.2)]) == []
    assert _orders([], [_contract("M", 0.2)]) == []


def test_it_reads_each_parameter_by_its_name():
    # 5 recent returns of ±1% after 15 of ±4%: 21 closes.
    bars = _bars(0.01, count=21, tail=5)
    params = {"recent": 5, "base": 20, "ratio": 0.5, "days_to_close": 5, "low": 0.1,
              "high": 0.2, "stake": 0.05}  # fmt: skip
    open_ = [
        _contract("IN", 0.15, closes_in=5),
        _contract("FAR", 0.15, closes_in=6),
        _contract("CHEAP", 0.09, closes_in=5),
        _contract("DEAR", 0.21, closes_in=5),
    ]
    assert _orders(bars, open_, **params) == [Order("IN", NO, 0.05)]
    assert _orders(bars, open_, **{**params, "ratio": 0.2}) == []
    # With the defaults, 21 closes are too few.
    assert _orders(bars, open_) == []


def test_it_buys_nothing_without_the_signal():
    orders, state = m.step(AT, [_contract("M", 0.2)], {}, "kept")
    assert (orders, state) == ([], "kept")
