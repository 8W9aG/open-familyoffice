"""Tests for Polymarket's monthly Bitcoin long shots while attention runs high (draw-1211121643)."""

# Reads data: units

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.betting.event_replay import step_for
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_monthly_attention_long_shots as m

AT = datetime(2025, 3, 1, tzinfo=UTC)
ID = "polymarket-btc-monthly-attention-long-shots"
DAY = timedelta(days=1)


def _bars(recent: float, usual: float = 100.0, count: int = 63, last: datetime = AT) -> list[Bar]:
    """``count`` daily bars: ``usual`` views a day, then 7 of ``recent``, the last at ``last``."""
    views = [usual] * (count - 7) + [recent] * 7
    return [Bar((last - (count - 1 - k) * DAY).isoformat(), {"views": v})
            for k, v in enumerate(views)]  # fmt: skip


def _contract(market: str, price: float | None, closes_in: float = 20) -> Contract:
    trades = () if price is None else (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "bitcoin-hit-price-monthly", AT - 10 * DAY, AT + closes_in * DAY,
                    trades, None, None)  # fmt: skip


def _orders(bars: list[Bar], open_: list[Contract], **params: float) -> list[Order]:
    orders, state = m.step(AT, open_, {**params, SIGNALS: {m.SIGNAL: bars}}, "kept")
    assert state == "kept"
    return orders


def test_attention_is_the_log_of_the_recent_mean_over_the_median_before_it():
    assert m.attention(_bars(125.0), AT, 7, 56) == pytest.approx(math.log(1.25))
    # The median ignores one wild day among the 56; the mean of the last 7 counts each day.
    bars = _bars(100.0)
    bars[0] = Bar(bars[0].time, {"views": 10_000.0})
    bars[-1] = Bar(bars[-1].time, {"views": 800.0})
    assert m.attention(bars, AT, 7, 56) == pytest.approx(math.log(200 / 100))
    # Only the last recent + base bars count.
    assert m.attention([Bar("2020-01-01T00:00:00+00:00", {"views": 1.0}), *_bars(125.0)],
                       AT, 7, 56) == pytest.approx(math.log(1.25))  # fmt: skip


def test_attention_is_unknown_with_too_few_bars_a_stale_last_bar_or_no_views():
    assert m.attention(_bars(125.0, count=62), AT, 7, 56) is None
    assert m.attention(_bars(125.0, last=AT - 2 * DAY), AT, 7, 56) == pytest.approx(math.log(1.25))
    assert m.attention(_bars(125.0, last=AT - 2 * DAY - timedelta(seconds=1)), AT, 7, 56) is None
    assert m.attention(_bars(0.0), AT, 7, 56) is None
    assert m.attention(_bars(125.0, usual=0.0), AT, 7, 56) is None


def test_it_buys_yes_on_long_shots_in_the_band_only_while_attention_is_high():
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
    orders = _orders(_bars(125.0), open_, **params)
    assert [o.market for o in orders] == ["MID", "LOW-EDGE", "HIGH-EDGE"]
    assert orders[0] == Order("MID", YES, 0.02)
    assert _orders(_bars(124.0), open_, **params) == []
    assert _orders(_bars(125.0, count=10), open_, **params) == []


def test_its_defaults_are_the_specs_parameters():
    params = units.load().strategies[ID].parameters
    assert params == {"recent": m.RECENT, "base": m.BASE, "ratio": m.RATIO,
                      "days_to_close": m.DAYS_TO_CLOSE, "low": m.LOW, "high": m.HIGH,
                      "stake": m.STAKE}  # fmt: skip
    assert [o.market for o in _orders(_bars(125.0), [_contract("M", 0.2)])] == ["M"]
    assert _orders(_bars(124.0), [_contract("M", 0.2)]) == []
    assert _orders([], [_contract("M", 0.2)]) == []


def test_small_counts_of_views_still_give_attention():
    assert m.attention(_bars(1.0, usual=0.5), AT, 7, 56) == pytest.approx(math.log(2))


def test_it_reads_each_parameter_by_its_name():
    # 3 recent days of 300 views over a median of 100 in the 10 days before: a ratio of 3.
    bars = _bars(100.0, count=13)
    bars[-3:] = [Bar(b.time, {"views": 300.0}) for b in bars[-3:]]
    params = {"recent": 3, "base": 10, "ratio": 3.0, "days_to_close": 5, "low": 0.1,
              "high": 0.2, "stake": 0.05}  # fmt: skip
    open_ = [
        _contract("IN", 0.15, closes_in=5),
        _contract("FAR", 0.15, closes_in=6),
        _contract("CHEAP", 0.09, closes_in=5),
        _contract("DEAR", 0.21, closes_in=5),
    ]
    assert _orders(bars, open_, **params) == [Order("IN", YES, 0.05)]
    assert _orders(bars, open_, **{**params, "ratio": 3.01}) == []
    # With the defaults, 13 bars are too few.
    assert _orders(bars, open_) == []


def test_it_buys_nothing_without_the_signal():
    orders, state = m.step(AT, [_contract("M", 0.2)], {}, "kept")
    assert (orders, state) == ([], "kept")
