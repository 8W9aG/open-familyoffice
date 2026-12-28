"""Tests for following a Fed repricing only when the 2-year yield agrees."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_post_decision_yield_agree as m

SAID = datetime(2025, 5, 7, 18, tzinfo=UTC)
AT = datetime(2025, 5, 9, 0, tzinfo=UTC)  # 30 hours later, when the day's yield is known
CLOSES = datetime(2025, 6, 18, 18, tzinfo=UTC)
BASE = timedelta(hours=72)


def _yields(change: float, *later: float) -> list[Bar]:
    """The yield on 5, 6 and 7 May 2025, with ``change`` on the 7th, then on later days."""
    values = [3.0, 4.0, 4.0 + change, *later]
    return [Bar(f"2025-05-{5 + i:02d}T00:00:00+00:00", {"value": v}) for i, v in enumerate(values)]


def _params(change: float = 0.05, **extra: float) -> dict:
    return {SIGNALS: {m.YIELD: _yields(change)}, **extra}


def _contract(market: str, before: float, now: float, *, closes: datetime = CLOSES,
              age: float = 1, last: datetime = AT) -> Contract:  # fmt: skip
    trades = (Trade(SAID - timedelta(hours=age), before, 5, True), Trade(last, now, 5, True))
    return Contract(market, "KXFED", SAID - timedelta(days=90), closes, trades, None, None,
                    events=(SAID,))  # fmt: skip


def _bought(c: Contract, at: datetime = AT, change: float = 0.05, **extra: float) -> list[Order]:
    return m.step(at, [c], _params(change, **extra))[0]


@pytest.mark.parametrize(
    ("change", "side"), [(0.03, YES), (0.029, YES), (0.02, None), (-0.03, NO), (-0.02, None)]
)
def test_yield_side_is_the_sign_of_the_change_on_the_statements_day(change, side):
    assert m.yield_side(_yields(change), SAID, 0.03) == side


def test_yield_side_reads_no_later_day():
    assert m.yield_side(_yields(0.05, 1.0), SAID, 0.03) == YES


def test_yield_side_is_none_until_the_statements_day_is_known():
    assert m.yield_side(_yields(0.05)[:2], SAID, 0.03) is None
    assert m.yield_side(_yields(0.05)[2:], SAID, 0.03) is None  # no day before it
    assert m.yield_side(_yields(0.05)[1:], SAID, 0.03) == YES
    assert m.yield_side(None, SAID, 0.03) is None


def test_in_doubt_takes_the_market_nearest_50c_at_the_statement_in_each_meeting():
    july = CLOSES + timedelta(days=42)
    ladder = [
        _contract("KXFED-25JUL-T4.00", 0.40, 0.5, closes=july),
        _contract("KXFED-25JUN-T4.25", 0.45, 0.9),
        _contract("KXFED-25JUN-T4.00", 0.55, 0.9),  # as near, and first by its id
        _contract("KXFED-25JUN-T4.50", 0.20, 0.5),
        _contract("KXFED-25JUN-H0", 0.50, 0.5),  # no threshold in its id
    ]
    found = m.in_doubt(ladder, AT, SAID, 2, BASE)
    assert [c.market for c in found] == ["KXFED-25JUN-T4.00", "KXFED-25JUL-T4.00"]
    assert [c.market for c in m.in_doubt(ladder, AT, SAID, 1, BASE)] == ["KXFED-25JUN-T4.00"]


def test_in_doubt_measures_from_50c_on_either_side():
    under, over = _contract("X-T4.50", 0.49, 0.5), _contract("X-T4.25", 0.52, 0.5)
    assert m.in_doubt([over, under], AT, SAID, 1, BASE) == [under]


def test_in_doubt_leaves_out_an_old_price_and_a_closed_market():
    old = _contract("KXFED-25JUN-T4.25", 0.50, 0.6, age=73)
    kept = _contract("KXFED-25JUN-T4.50", 0.20, 0.3, age=72)
    assert m.in_doubt([old, kept], AT, SAID, 2, BASE) == [kept]
    assert m.in_doubt([old], AT, SAID, 2, BASE) == []
    assert m.in_doubt([kept], CLOSES, SAID, 2, BASE) == []
    new = Contract("KXFED-25JUN-T4.75", "KXFED", SAID, CLOSES,
                   (Trade(AT, 0.5, 5, True),), None, None)  # fmt: skip
    assert m.in_doubt([new], AT, SAID, 2, BASE) == []  # no trade by the statement


def test_step_buys_the_side_that_the_price_and_the_yield_share():
    up, down = _contract("X-T4.25", 0.50, 0.55), _contract("X-T4.25", 0.50, 0.45)
    until = AT + timedelta(hours=24)
    assert m.step(AT, [up], _params(), "kept") == ([Order(up.market, YES, 0.10, until=until)],
                                                   "kept")  # fmt: skip
    assert _bought(down, change=-0.05) == [Order(down.market, NO, 0.10, until=until)]
    assert _bought(up, change=-0.05) == [] == _bought(down)  # the two disagree


def test_step_needs_the_least_move_of_the_price_and_a_fresh_trade():
    assert _bought(_contract("X-T4.25", 0.50, 0.54)) == []
    hour = timedelta(hours=1)
    assert _bought(_contract("X-T4.25", 0.50, 0.55, last=AT - hour))
    assert not _bought(_contract("X-T4.25", 0.50, 0.55, last=AT - hour - timedelta(seconds=1)))


def test_step_acts_only_inside_the_window_after_a_statement():
    c = _contract("X-T4.25", 0.50, 0.60)
    end = SAID + timedelta(hours=72)
    late = _contract("X-T4.25", 0.50, 0.60, last=end - timedelta(minutes=30))
    assert _bought(late, end - timedelta(minutes=1))
    assert _bought(late, end) == []
    assert m.step(SAID - timedelta(minutes=1), [c], _params(), "kept") == ([], "kept")
    assert m.step(AT, [c], {}, "kept") == ([], "kept")  # no yield


def test_step_keeps_the_side_inside_the_band():
    assert _bought(_contract("X-T4.25", 0.80, 0.90))
    assert _bought(_contract("X-T4.25", 0.80, 0.904))  # rounded to the cent
    assert not _bought(_contract("X-T4.25", 0.80, 0.91))
    assert _bought(_contract("X-T4.25", 0.03, 0.10))
    assert not _bought(_contract("X-T4.25", 0.03, 0.09))
    assert _bought(_contract("X-T4.25", 0.20, 0.10), change=-0.05)  # no at 90c
    assert not _bought(_contract("X-T4.25", 0.20, 0.09), change=-0.05)


@pytest.mark.parametrize(
    "extra",
    [{"window": 30}, {"yield_move": 0.06}, {"meetings": 0}, {"base": 0.5}, {"move": 0.11},
     {"low": 0.61}, {"high": 0.59}],
)  # fmt: skip
def test_step_reads_each_parameter_that_stops_an_order(extra):
    c = _contract("X-T4.25", 0.50, 0.60)
    assert _bought(c)
    assert _bought(c, **extra) == []


def test_step_reads_fresh_stake_and_rest():
    old = _contract("X-T4.25", 0.50, 0.60, last=AT - timedelta(hours=2))
    assert _bought(old) == []
    assert _bought(old, fresh=2, stake=0.02, rest=3) == [
        Order(old.market, YES, 0.02, until=AT + timedelta(hours=3))
    ]
