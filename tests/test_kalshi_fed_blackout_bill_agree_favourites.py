"""Tests for the Fed blackout favourites that one-month bills agree with (draw-1224003753)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting import event_contracts
from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import (
    kalshi_fed_blackout_bill_agree_favourites as m,
)

AT = datetime(2025, 7, 20, tzinfo=UTC)
SAID = datetime(2025, 6, 18, 18, tzinfo=UTC)
CLOSES = AT + timedelta(days=6)  # 24 of the 30 days are after the meeting: a share of 0.8
UNIT = "kalshi-fed-blackout-bill-agree-favourites"
RULE = {"days_to_close": 11, "low": 0.80, "high": 0.97, "stake": 0.10}


def _bar(day: datetime, value: float) -> Bar:
    return Bar(day.isoformat(), {"value": value})


def _signals(change: float = 0.0) -> dict:
    """The upper bound is 4.50 now and 3.50 on an older day. The yield moves by ``change``."""
    old, last = AT - timedelta(days=9), AT - timedelta(days=2)
    return {m.MONTH_YIELD: [_bar(SAID + timedelta(days=1), 4.2), _bar(last, 4.2 + change)],
            m.YIELD: [_bar(old, 4.4), _bar(last, 4.4)],
            m.SPREAD: [_bar(old, 1.07), _bar(last, 0.07)]}  # fmt: skip


def _params(change: float = 0.0, **extra: float) -> dict:
    return {**RULE, SIGNALS: _signals(change), **extra}


def _contract(market: str, price: float, closes: datetime = CLOSES,
              events: tuple[datetime, ...] = (SAID,)) -> Contract:  # fmt: skip
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=90), closes, trades, None, None,
                    events=events)  # fmt: skip


def _sides(contracts: list[Contract], params: dict) -> list[tuple[str, str]]:
    return [(o.market, o.side) for o in m.step(AT, contracts, params)[0]]


def test_the_replay_finds_this_modules_step():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is m.step
    assert strategy.parameters == {**RULE, "month": 30}


def test_step_rests_a_favourite_that_bills_agree_with():
    c = _contract("KXFED-25JUL-T4.25", 0.9)
    assert m.step(AT, [c], _params(), "kept") == (
        [Order(c.market, YES, 0.10, until=CLOSES)], "kept")  # fmt: skip


def test_step_skips_a_favourite_that_bills_oppose():
    # No change: 4.50 is implied, so bills favour yes at 4.25 and no at 4.50.
    ladder = [_contract("KXFED-25JUL-T4.25", 0.1), _contract("KXFED-25JUL-T4.50", 0.9),
              _contract("KXFED-25JUL-T4.00", 0.9), _contract("KXFED-25JUL-T4.75", 0.1)]  # fmt: skip
    assert _sides(ladder, _params()) == [("KXFED-25JUL-T4.00", YES), ("KXFED-25JUL-T4.75", NO)]


@pytest.mark.parametrize(("change", "yes"), [(-0.09, True), (-0.11, False)])
def test_step_changes_side_at_half_a_step(change: float, yes: bool):
    # -0.10 over a share of 0.8 is -0.125, half a step.
    assert bool(_sides([_contract("KXFED-25JUL-T4.25", 0.9)], _params(change))) is yes
    assert bool(_sides([_contract("KXFED-25JUL-T4.25", 0.1)], _params(change))) is not yes


def test_step_favours_yes_at_exactly_half_a_step():
    # The change is 0, so the difference is exact: 4.50 less 4.375.
    assert _sides([_contract("KXFED-25JUL-T4.375", 0.9)], _params())


def test_step_reads_the_month_and_goes_on_past_a_market_that_it_cannot_place():
    near = _contract("KXFED-25JUL-T4.25", 0.9)
    # A span of 8 days puts a quarter of it after the meeting: -0.09 is then -0.36.
    assert _sides([near], _params(-0.09, month=8)) == []
    far = _contract("KXFED-25JUX-T4.25", 0.9, AT + timedelta(days=10))
    unnamed = _contract("KXFED-25JUL-CUT", 0.9)
    assert _sides([far, unnamed, near], _params(month=9)) == [(near.market, YES)]


def test_step_spans_30_days_by_default():
    # Half a step is -0.125. A month of 30 days gives -0.0995 / 0.8 = -0.1244, so yes.
    # A month of 29 days gives -0.0995 / 0.793 = -0.1255, so no.
    c = _contract("KXFED-25JUL-T4.25", 0.9)
    assert _sides([c], _params(-0.0995))
    assert not _sides([c], _params(-0.0995, month=29))


def test_step_buys_nothing_without_a_statement_or_a_series():
    c = _contract("KXFED-25JUL-T4.25", 0.9)
    assert m.step(AT, [_contract(c.market, 0.9, events=())], _params(), "kept") == ([], "kept")
    assert m.step(AT, [c], RULE, "kept") == ([], "kept")
    for missing in (m.MONTH_YIELD, m.YIELD, m.SPREAD):
        signals = {k: v for k, v in _signals().items() if k != missing}
        assert m.step(AT, [c], {**RULE, SIGNALS: signals})[0] == []
