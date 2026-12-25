"""Tests for the Kalshi dip buy between releases against the 2-year yield (draw-1218010809)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_dip_buy as dips
from open_familyoffice.strategies.kalshi.trading import kalshi_quiet_dip_against_yield as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, closes_in: float, now: float = 0.40) -> Contract:
    """A contract whose last yes trade, at ``now``, follows one at 50c two days before."""
    trades = (
        Trade(AT - timedelta(days=2), 0.50, 100, True),
        Trade(AT - timedelta(minutes=30), now, 100, False),
    )
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def _params(moved: float | None, **extra: float) -> dict:
    """Parameters with a 2-year yield that moved by ``moved`` points over 5 days, or no bars."""
    bars = None
    if moved is not None:
        bars = [
            Bar((AT - timedelta(days=6)).isoformat(), {"value": 4.0}),
            Bar((AT - timedelta(days=1)).isoformat(), {"value": 4.0 + moved}),
        ]
    return {SIGNALS: {k.SIGNAL: bars}, **extra}


def test_agrees_reads_the_side_against_the_yield():
    assert k.agrees(YES, 0.0) and k.agrees(YES, 0.1) and not k.agrees(YES, -0.01)
    assert k.agrees(NO, 0.0) and k.agrees(NO, -0.1) and not k.agrees(NO, 0.01)
    assert not k.agrees(YES, None) and not k.agrees(NO, None)


def test_step_buys_a_yes_low_only_when_the_yield_did_not_fall():
    open_ = [_contract("KXCPI-25MAR-T0.3", 20)]
    orders, state = k.step(AT, open_, _params(0.05), "kept")
    assert orders == [Order("KXCPI-25MAR-T0.3", YES, dips.STAKE)]
    assert state == "kept"
    assert k.step(AT, open_, _params(-0.05))[0] == []


def test_step_buys_a_no_low_only_when_the_yield_did_not_rise():
    open_ = [_contract("KXCPI-25MAR-T0.3", 20, now=0.60)]  # yes at its high: no at its low
    assert k.step(AT, open_, _params(-0.05))[0] == [Order("KXCPI-25MAR-T0.3", NO, dips.STAKE)]
    assert k.step(AT, open_, _params(0.05))[0] == []


def test_step_buys_nothing_without_the_yield():
    open_ = [_contract("KXCPI-25MAR-T0.3", 20)]
    assert k.step(AT, open_, _params(None), "kept") == ([], "kept")
    assert k.step(AT, open_, {})[0] == []


def test_step_skips_markets_with_no_threshold_or_outside_the_window():
    open_ = [
        _contract("KXCPI-25MAR-B0.3", 20),
        _contract("KXCPI-25MAR-T0.1", 6.9),
        _contract("KXCPI-25MAR-T0.2", 7),
        _contract("KXCPI-25MAR-T0.3", 30),
        _contract("KXCPI-25MAR-T0.4", 30.1),
    ]
    orders, _ = k.step(AT, open_, _params(0.0))
    assert orders == [
        Order("KXCPI-25MAR-T0.2", YES, dips.STAKE),
        Order("KXCPI-25MAR-T0.3", YES, dips.STAKE),
    ]


def test_step_skips_a_side_outside_the_band_or_not_at_its_low():
    cheap = _contract("KXCPI-25MAR-T0.1", 20, now=0.10)
    middle = Contract("KXCPI-25MAR-T0.2", "KXCPI", AT - timedelta(days=60), AT + timedelta(days=20),
                      (Trade(AT - timedelta(days=2), 0.30, 1, True),
                       Trade(AT - timedelta(days=1), 0.60, 1, True),
                       Trade(AT - timedelta(minutes=30), 0.45, 1, True)), None, None)  # fmt: skip
    assert k.step(AT, [cheap, middle], _params(0.0))[0] == []


def test_step_reads_its_parameters():
    open_ = [_contract("KXCPI-25MAR-T0.3", 3)]
    params = _params(0.0, min_days=1, days_to_close=5, stake=0.05, lookback=5, fresh=1,
                     low=0.3, high=0.5)  # fmt: skip
    assert k.step(AT, open_, params)[0] == [Order("KXCPI-25MAR-T0.3", YES, 0.05)]
    assert k.step(AT, open_, {**params, "low": 0.45})[0] == []


def _priced(market: str, before: float, now: float) -> Contract:
    """A contract 20 days from its close whose last yes trade, at ``now``, follows ``before``."""
    trades = (
        Trade(AT - timedelta(hours=12), before, 1, True),
        Trade(AT - timedelta(minutes=30), now, 1, False),
    )
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=20),
                    trades, None, None)  # fmt: skip


def test_step_reads_each_parameter_on_its_own():
    open_ = [_contract("KXCPI-25MAR-T0.3", 20)]
    assert k.step(AT, open_, _params(0.0, days_to_close=10))[0] == []
    assert k.step(AT, open_, _params(0.0, fresh=0.25))[0] == []
    assert k.step(AT, open_, _params(0.0, high=0.3))[0] == []
    assert k.step(AT, open_, _params(0.0, low=0.45))[0] == []


def test_step_reads_the_yield_over_the_lookback():
    bars = [
        Bar((AT - timedelta(days=6)).isoformat(), {"value": 4.0}),
        Bar((AT - timedelta(days=3)).isoformat(), {"value": 4.2}),
        Bar((AT - timedelta(days=1)).isoformat(), {"value": 4.1}),
    ]
    open_ = [_priced("KXCPI-25MAR-T0.3", 0.50, 0.40)]
    five = {SIGNALS: {k.SIGNAL: bars}}  # up 0.1 over 5 days: a yes low is bought
    assert k.step(AT, open_, five)[0] == [Order("KXCPI-25MAR-T0.3", YES, dips.STAKE)]
    one = {**five, "lookback": 1}  # down 0.1 over 1 day: it is not
    assert k.step(AT, open_, one)[0] == []


def test_step_reads_the_band_on_the_last_price_in_cents():
    edge = _priced("KXCPI-25MAR-T0.1", 0.90, 0.85)  # at the top of the band
    cents = _priced("KXCPI-25MAR-T0.2", 0.50, 0.1495)  # 15c in cents, under it in tenths
    assert k.step(AT, [edge, cents], _params(0.0))[0] == [
        Order("KXCPI-25MAR-T0.1", YES, dips.STAKE),
        Order("KXCPI-25MAR-T0.2", YES, dips.STAKE),
    ]


def test_step_goes_on_past_a_skipped_market():
    middle = Contract("KXCPI-25MAR-T0.1", "KXCPI", AT - timedelta(days=60), AT + timedelta(days=20),
                      (Trade(AT - timedelta(days=2), 0.30, 1, True),
                       Trade(AT - timedelta(days=1), 0.60, 1, True),
                       Trade(AT - timedelta(minutes=30), 0.45, 1, True)), None, None)  # fmt: skip
    cheap = _priced("KXCPI-25MAR-T0.2", 0.50, 0.10)
    no_threshold = _priced("KXCPI-25MAR-B0.3", 0.50, 0.40)
    later = _priced("KXCPI-25MAR-T0.4", 0.50, 0.40)
    orders, _ = k.step(AT, [middle, cheap, no_threshold, later], _params(0.0))
    assert orders == [Order("KXCPI-25MAR-T0.4", YES, dips.STAKE)]


def test_step_reads_the_last_trade_not_the_second():
    three = Contract("KXCPI-25MAR-T0.1", "KXCPI", AT - timedelta(days=60), AT + timedelta(days=20),
                     (Trade(AT - timedelta(days=2), 0.95, 1, True),
                      Trade(AT - timedelta(days=1), 0.90, 1, True),
                      Trade(AT - timedelta(minutes=30), 0.40, 1, True)), None, None)  # fmt: skip
    assert k.step(AT, [three], _params(0.0))[0] == [Order("KXCPI-25MAR-T0.1", YES, dips.STAKE)]
