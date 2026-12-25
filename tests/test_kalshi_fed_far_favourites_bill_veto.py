"""Tests for the Kalshi Fed far favourites with a bill-yield veto (draw-1218051937)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_contracts
from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_far_favourites_bill_veto as k
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import SIGNAL

AT = datetime(2025, 3, 1, tzinfo=UTC)
UNIT = "kalshi-fed-far-favourites-bill-veto"


def _contract(market: str, price: float, closes_in: float = 60) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def _bills(moved: float) -> list[Bar]:
    """DTB3 bars whose change over the last 28 days is ``moved``."""
    old, new = AT - timedelta(days=30), AT - timedelta(days=1)
    return [Bar(old.isoformat(), {"value": 4.0}), Bar(new.isoformat(), {"value": 4.0 + moved})]


def _params(moved: float | None) -> dict:
    params = dict(units.load().strategies[UNIT].parameters)
    params[SIGNALS] = {} if moved is None else {SIGNAL: _bills(moved)}
    return params


OPEN = [_contract("KXFED-25MAY-T4.50", 0.80), _contract("KXFED-25MAY-T4.75", 0.20),
        _contract("NO-THRESHOLD", 0.80), _contract("KXFED-25MAY-T5.00", 0.50)]  # fmt: skip
BOTH = [Order("KXFED-25MAY-T4.50", YES, 0.02), Order("KXFED-25MAY-T4.75", NO, 0.02)]


def test_the_replay_finds_this_modules_step():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is k.step


def test_vetoed_only_when_the_move_favours_the_other_side():
    assert k.vetoed(YES, NO)
    assert k.vetoed(NO, YES)
    assert not k.vetoed(YES, YES)
    assert not k.vetoed(NO, None)


def test_a_small_or_unknown_move_keeps_every_favourite_with_a_threshold():
    assert k.step(AT, OPEN, _params(0.05), "kept") == (BOTH, "kept")
    assert k.step(AT, OPEN, _params(None))[0] == BOTH


def test_a_rise_vetoes_the_no_favourite():
    assert k.step(AT, OPEN, _params(0.20))[0] == [BOTH[0]]


def test_a_fall_vetoes_the_yes_favourite():
    assert k.step(AT, OPEN, _params(-0.20))[0] == [BOTH[1]]


def test_params_with_no_signals_veto_nothing():
    params = {k: v for k, v in _params(None).items() if k != SIGNALS}
    assert k.step(AT, OPEN, params)[0] == BOTH


def test_lookback_and_move_default_to_the_bill_lead_units():
    # The yield rose 0.20 over 29 days. The default lookback of 28 days reads that rise. It is
    # more than the default move of 0.15, so the rule vetoes the no favourite.
    params = {"min_days_to_close": 30, "days_to_close": 120, "low": 0.75, "high": 0.95,
              "stake": 0.02, SIGNALS: {SIGNAL: _bills(0.20)}}  # fmt: skip
    assert k.step(AT, OPEN, params)[0] == [BOTH[0]]


def test_the_specs_lookback_is_read():
    # The older bar is 29 days back, so a 40-day lookback finds no bar that old.
    params = _params(0.20) | {"lookback": 40}
    assert k.step(AT, OPEN, params)[0] == BOTH


def test_the_specs_move_is_read():
    params = _params(0.20) | {"move": 0.30}
    assert k.step(AT, OPEN, params)[0] == BOTH
