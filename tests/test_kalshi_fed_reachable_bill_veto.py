"""Tests for the Kalshi Fed far favourites with a bill veto within reach (draw-1220140146)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_contracts
from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_reachable_bill_veto as k
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_hike_follow import SPREAD, YIELD
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import SIGNAL

AT = datetime(2025, 3, 1, tzinfo=UTC)
UNIT = "kalshi-fed-reachable-bill-veto"


def _contract(market: str, price: float, closes_in: float = 60) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def _bills(moved: float) -> list[Bar]:
    """DTB3 bars whose change over the last 28 days is ``moved``."""
    old, new = AT - timedelta(days=30), AT - timedelta(days=1)
    return [Bar(old.isoformat(), {"value": 4.0}), Bar(new.isoformat(), {"value": 4.0 + moved})]


def _rate(rate: float) -> dict:
    """DGS3MO and T3MFF bars whose difference on two days ends at ``rate``."""
    days = [AT - timedelta(days=3), AT - timedelta(days=2)]
    yields = [Bar(d.isoformat(), {"value": 4.5}) for d in days]
    spreads = [Bar(days[0].isoformat(), {"value": 0.0}),
               Bar(days[1].isoformat(), {"value": 4.5 - rate})]  # fmt: skip
    return {YIELD: yields, SPREAD: spreads}


def _params(moved: float | None, rate: float | None = None) -> dict:
    params = dict(units.load().strategies[UNIT].parameters)
    signals = {} if moved is None else {SIGNAL: _bills(moved)}
    if rate is not None:
        signals |= _rate(rate)
    params[SIGNALS] = signals
    return params


# The funds rate is 4.33. One meeting is 30 days out and one 60 days out. So the market at 60
# days has two meetings and a reach of 0.50. 4.50 is near, and 3.50 and 5.00 are far.
OPEN = [_contract("KXFED-25MAY-T4.50", 0.80), _contract("KXFED-25MAY-T3.50", 0.90),
        _contract("KXFED-25MAY-T5.00", 0.10), _contract("KXFED-25MAY-T4.75", 0.20),
        _contract("NO-THRESHOLD", 0.80), _contract("KXFED-25APR-T4.50", 0.50, 30)]  # fmt: skip
NEAR_YES = Order("KXFED-25MAY-T4.50", YES, 0.02)
FAR_YES = Order("KXFED-25MAY-T3.50", YES, 0.02)
FAR_NO = Order("KXFED-25MAY-T5.00", NO, 0.02)
NEAR_NO = Order("KXFED-25MAY-T4.75", NO, 0.02)
ALL = [NEAR_YES, FAR_YES, FAR_NO, NEAR_NO]


def test_the_replay_finds_this_modules_step():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is k.step


def test_meetings_are_the_close_days_of_markets_with_a_threshold_after_the_decision():
    late = _contract("KXFED-25JUL-T4.00", 0.5, 120)
    past = _contract("KXFED-25FEB-T4.00", 0.5, -1)
    odd = _contract("NO-THRESHOLD", 0.5, 90)
    days = k.meetings([late, *OPEN, past, odd], AT)
    assert days == [date(2025, 3, 31), date(2025, 4, 30), date(2025, 6, 29)]


def test_in_reach_within_the_reach_for_each_meeting():
    assert k.in_reach(4.50, 4.33, 1, 0.25)
    assert not k.in_reach(4.75, 4.33, 1, 0.25)
    assert k.in_reach(4.75, 4.33, 2, 0.25)
    assert k.in_reach(4.83, 4.33, 2, 0.25)  # on the edge
    assert not k.in_reach(3.50, 4.33, 2, 0.25)


def test_an_unknown_rate_puts_every_market_in_reach():
    assert k.in_reach(9.00, None, 1, 0.25)


def test_a_small_or_unknown_move_keeps_every_favourite_with_a_threshold():
    assert k.step(AT, OPEN, _params(0.05, 4.33), "kept") == (ALL, "kept")
    assert k.step(AT, OPEN, _params(None, 4.33))[0] == ALL


def test_a_fall_vetoes_only_the_yes_favourite_in_reach():
    assert k.step(AT, OPEN, _params(-0.20, 4.33))[0] == [FAR_YES, FAR_NO, NEAR_NO]


def test_a_rise_vetoes_only_the_no_favourite_in_reach():
    assert k.step(AT, OPEN, _params(0.20, 4.33))[0] == [NEAR_YES, FAR_YES, FAR_NO]


def test_an_unknown_rate_is_the_parents_veto():
    assert k.step(AT, OPEN, _params(-0.20))[0] == [FAR_NO, NEAR_NO]
    assert k.step(AT, OPEN, _params(0.20))[0] == [NEAR_YES, FAR_YES]


def test_the_last_days_rate_is_read():
    # On the earlier day the rate is 4.50, at which 3.50 would be out of reach too. On the last
    # day it is 3.80, so 3.50 is in reach and a fall vetoes it. 4.50 is now out of reach, so the
    # rule keeps it.
    assert k.step(AT, OPEN, _params(-0.20, 3.80))[0] == [NEAR_YES, FAR_NO, NEAR_NO]


def test_the_specs_reach_is_read():
    params = _params(-0.20, 4.33) | {"reach": 0.50}
    assert k.step(AT, OPEN, params)[0] == [FAR_NO, NEAR_NO]


def test_params_with_no_signals_veto_nothing():
    params = {k: v for k, v in _params(None).items() if k != SIGNALS}
    assert k.step(AT, OPEN, params)[0] == ALL


def test_reach_lookback_and_move_have_defaults():
    params = {"min_days_to_close": 30, "days_to_close": 120, "low": 0.75, "high": 0.95,
              "stake": 0.02, SIGNALS: {SIGNAL: _bills(-0.20)} | _rate(4.33)}  # fmt: skip
    assert k.step(AT, OPEN, params)[0] == [FAR_YES, FAR_NO, NEAR_NO]


def test_a_market_that_closes_at_the_decision_is_not_a_meeting_ahead():
    now = _contract("KXFED-25MAR-T4.00", 0.5, 0)
    assert k.meetings([now, *OPEN], AT) == [date(2025, 3, 31), date(2025, 4, 30)]


def test_a_market_with_no_threshold_first_doesnt_stop_the_rest():
    assert k.step(AT, [_contract("NO-THRESHOLD", 0.80), *OPEN], _params(None, 4.33))[0] == ALL


def test_the_specs_lookback_is_read():
    # The older bar is 29 days back, so a 40-day lookback finds no bar that old.
    params = _params(-0.20, 4.33) | {"lookback": 40}
    assert k.step(AT, OPEN, params)[0] == ALL


def test_the_specs_move_is_read():
    params = _params(-0.20, 4.33) | {"move": 0.30}
    assert k.step(AT, OPEN, params)[0] == ALL
