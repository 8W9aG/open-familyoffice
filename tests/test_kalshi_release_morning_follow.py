"""Tests for the rule that follows Kalshi's Fed and GDP markets after another data release."""

# Reads data: units
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro import kalshi_release_morning_follow as k
from open_familyoffice.units import Source, load

HOUR = timedelta(hours=1)
OUT = datetime(2026, 9, 4, 12, 30, tzinfo=UTC)  # a release
AT = OUT + 2.5 * HOUR  # a decision on the hour after it
CLOSE = AT + timedelta(days=30)


def _signals(*times: datetime, source: Source = k.RELEASES[1]) -> dict:
    return {SIGNALS: {source: [Bar(t.isoformat(), {"released": 1.0}) for t in times]}}


def _c(before: float | None, now: float | None, *, before_age: float = 2, now_age: float = 0.5,
       closes: datetime = CLOSE, at: datetime = AT) -> Contract:  # fmt: skip
    """A market with a trade ``before_age`` hours before the release and one ``now_age`` ago."""
    trades = []
    if before is not None:
        trades.append(Trade(OUT - before_age * HOUR, before, 5, True))
    if now is not None:
        trades.append(Trade(at - now_age * HOUR, now, 5, True))
    return Contract("M", "KXGDP", OUT - timedelta(days=60), closes, tuple(trades), None, None)


def _step(c: Contract, at: datetime = AT, **params) -> list[Order]:
    return k.step(at, [c], {**_signals(OUT), **params})[0]


def test_the_defaults_are_the_specs_parameters_and_datasets():
    spec = load().strategies["kalshi-release-morning-follow"]
    assert dict(spec.parameters) == {
        "days_to_close": k.DAYS_TO_CLOSE, "window": k.WINDOW, "base": k.BASE, "fresh": k.FRESH,
        "move": k.MOVE, "low": k.LOW, "high": k.HIGH, "stake": k.STAKE,
    }  # fmt: skip
    assert tuple(spec.datasets) == k.RELEASES


@pytest.mark.parametrize("source", k.RELEASES)
def test_last_release_reads_each_release(source):
    assert k.last_release(_signals(OUT, source=source)[SIGNALS], AT) == OUT


def test_last_release_is_the_latest_before_the_decision():
    old, new = OUT - timedelta(days=3), OUT + timedelta(days=5)
    signals = {**_signals(old, new)[SIGNALS], **_signals(OUT, source=k.RELEASES[0])[SIGNALS]}
    assert k.last_release(signals, AT) == OUT
    assert k.last_release(signals, OUT) == old  # a release at the decision is not news yet
    assert k.last_release(signals, old) is None
    assert k.last_release({}, AT) is None
    other = Source("macro-calendar", "release.53")
    assert k.last_release(_signals(OUT, source=other)[SIGNALS], AT) is None


def test_step_buys_the_side_of_the_move():
    assert _step(_c(0.40, 0.45)) == [Order("M", YES, k.STAKE)]
    assert _step(_c(0.40, 0.35)) == [Order("M", NO, k.STAKE)]
    assert _step(_c(0.40, 0.44)) == []
    assert _step(_c(0.40, 0.36)) == []
    assert _step(_c(0.40, 0.44), move=0.04, stake=0.1) == [Order("M", YES, 0.1)]


def test_step_returns_its_state_and_an_order_for_each_market():
    open_ = [_c(None, 0.50), _c(0.40, 0.50), _c(0.60, 0.50)]
    orders, state = k.step(AT, open_, _signals(OUT), "kept")
    assert [o.side for o in orders] == [YES, NO]
    assert state == "kept"
    assert k.step(AT, open_, {}, "kept") == ([], "kept")
    assert k.step(OUT + 7 * HOUR, open_, _signals(OUT), "kept") == ([], "kept")


def test_step_acts_only_in_the_window_after_a_release():
    for hours, bought in ((6, 1), (6.1, 0)):
        at = OUT + hours * HOUR
        assert len(_step(_c(0.40, 0.50, at=at), at)) == bought
    at = OUT + 7 * HOUR
    assert len(_step(_c(0.40, 0.50, at=at), at, window=7)) == 1


def test_step_needs_a_price_before_the_release_that_is_not_too_old():
    assert _step(_c(None, 0.50)) == []
    assert _step(_c(0.40, 0.50, before_age=0)) != []
    assert _step(_c(0.40, 0.50, before_age=72)) != []
    assert _step(_c(0.40, 0.50, before_age=72.1)) == []
    assert _step(_c(0.40, 0.50, before_age=3), base=2) == []


def test_step_needs_a_fresh_trade_after_the_release():
    assert _step(_c(0.40, None)) == []
    assert _step(_c(0.40, None), fresh=24) == []
    assert _step(_c(0.40, 0.50, now_age=1)) != []
    assert _step(_c(0.40, 0.50, now_age=1.1)) == []
    assert _step(_c(0.40, 0.50, now_age=1.1), fresh=2) != []


def test_step_buys_only_a_market_that_closes_soon():
    assert _step(_c(0.40, 0.50, closes=AT + timedelta(days=90))) != []
    assert _step(_c(0.40, 0.50, closes=AT + timedelta(days=90, hours=1))) == []
    assert _step(_c(0.40, 0.50), days_to_close=29) == []


def test_step_buys_only_a_side_in_the_band():
    assert _step(_c(0.80, 0.90)) != []
    assert _step(_c(0.80, 0.91)) == []
    assert _step(_c(0.02, 0.10)) != []
    assert _step(_c(0.02, 0.09)) == []
    # A fall buys no, whose price is 1 less the yes price.
    assert _step(_c(0.20, 0.10)) != []
    assert _step(_c(0.20, 0.09)) == []
    assert _step(_c(0.80, 0.904)) != []  # the price is read to the cent
    assert _step(_c(0.40, 0.50), high=0.49) == []
    # The band reads the price of the side bought: yes at 60c, and no at 40c.
    assert _step(_c(0.50, 0.60), high=0.55) == []
    assert _step(_c(0.70, 0.60), high=0.55) == [Order("M", NO, k.STAKE)]
    assert _step(_c(0.40, 0.50), low=0.51) == []


def test_step_reads_the_band_at_the_last_trade():
    trades = (Trade(OUT - HOUR, 0.40, 5, True), Trade(OUT + HOUR, 0.95, 5, True),
              Trade(AT - HOUR / 2, 0.60, 5, True))  # fmt: skip
    c = Contract("M", "KXGDP", OUT - timedelta(days=60), CLOSE, trades, None, None)
    assert _step(c) == [Order("M", YES, k.STAKE)]
