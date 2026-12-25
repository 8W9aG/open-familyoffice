"""Tests for the bill-implied rate against the Fed threshold in doubt (draw-1223232338)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_doubt_bill_path as m

AT = datetime(2025, 7, 20, tzinfo=UTC)
SAID = datetime(2025, 6, 18, 18, tzinfo=UTC)
CLOSES = AT + timedelta(days=6)  # 24 of the 30 days are after the meeting: a share of 0.8


def _bar(day: datetime, value: float) -> Bar:
    return Bar(day.isoformat(), {"value": value})


def _month(change: float) -> list[Bar]:
    """The one-month yield: 9.0 up to the statement's day, 4.2 the day after, then the change."""
    day = datetime(2025, 6, 18, tzinfo=UTC)
    return [_bar(day - timedelta(days=1), 9.0), _bar(day, 9.0),
            _bar(day + timedelta(days=1), 4.2), _bar(day + timedelta(days=2), 7.0),
            _bar(AT - timedelta(days=2), 4.2 + change)]  # fmt: skip


def _signals(change: float = 0.0, rate: float = 4.33) -> dict:
    """The three series. The funds rate was 1 point lower on an older day."""
    old, last = AT - timedelta(days=9), AT - timedelta(days=2)
    return {m.MONTH_YIELD: _month(change),
            m.YIELD: [_bar(old, 4.4), _bar(last, 4.4)],
            m.SPREAD: [_bar(old, 5.4 - rate), _bar(last, 4.4 - rate)]}  # fmt: skip


def _params(change: float = 0.0, **extra: float) -> dict:
    return {SIGNALS: _signals(change), **extra}


def _contract(market: str, price: float, closes: datetime = CLOSES,
              events: tuple[datetime, ...] = (SAID,)) -> Contract:  # fmt: skip
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=90), closes, trades, None, None,
                    events=events)  # fmt: skip


@pytest.mark.parametrize(("rate", "upper"), [(4.33, 4.5), (4.25, 4.25), (4.26, 4.5),
                                              (0.08, 0.25), (4.4 - 0.15, 4.25)])  # fmt: skip
def test_upper_bound_rounds_up_to_a_quarter(rate: float, upper: float):
    assert m.upper_bound(rate) == upper


def test_moved_reads_from_the_first_day_after_the_statement():
    assert m.moved(_month(-0.2), SAID) == pytest.approx(-0.2)
    assert m.moved(_month(-0.2)[:2], SAID) is None
    assert m.moved(None, SAID) is None


def test_implied_divides_the_change_by_the_share_after_the_meeting():
    assert m.implied(4.5, -0.2, timedelta(days=6), 30) == pytest.approx(4.25)
    assert m.implied(4.5, -0.1, timedelta(days=15), 30) == pytest.approx(4.3)
    assert m.implied(4.5, -0.2, timedelta(days=30), 30) is None


def test_step_compares_the_implied_rate_with_the_threshold():
    # No change: 4.50 is implied, so 4.25 pays yes and 4.50 pays no.
    assert m.step(AT, [_contract("KXFED-25JUL-T4.25", 0.4)], _params(), "kept") == (
        [Order("KXFED-25JUL-T4.25", YES, m.STAKE)], "kept")  # fmt: skip
    assert m.step(AT, [_contract("KXFED-25JUL-T4.50", 0.4)], _params())[0] == [
        Order("KXFED-25JUL-T4.50", NO, m.STAKE)]  # fmt: skip
    # A priced cut of 0.25 in full: 4.25 pays no, and 4.00 still pays yes.
    assert m.step(AT, [_contract("KXFED-25JUL-T4.25", 0.4)], _params(-0.2))[0] == [
        Order("KXFED-25JUL-T4.25", NO, m.STAKE)]  # fmt: skip
    assert m.step(AT, [_contract("KXFED-25JUL-T4.00", 0.4)], _params(-0.2))[0] == [
        Order("KXFED-25JUL-T4.00", YES, m.STAKE)]  # fmt: skip


@pytest.mark.parametrize(("change", "side"), [(-0.09, YES), (-0.11, NO)])
def test_step_changes_side_at_half_a_step(change: float, side: str):
    # -0.10 over a share of 0.8 is -0.125, half a step.
    assert m.step(AT, [_contract("KXFED-25JUL-T4.25", 0.4)], _params(change))[0] == [
        Order("KXFED-25JUL-T4.25", side, m.STAKE)]  # fmt: skip


def test_step_takes_yes_at_exactly_half_a_step():
    # The change is 0, so the difference is exact: 4.50 less 4.375.
    assert m.step(AT, [_contract("KXFED-25JUL-T4.375", 0.4)], _params())[0] == [
        Order("KXFED-25JUL-T4.375", YES, m.STAKE)]  # fmt: skip


def test_step_buys_only_inside_the_band_with_its_edges():
    def bought(price: float, **extra: float) -> bool:
        return bool(m.step(AT, [_contract("KXFED-25JUL-T4.25", price)], _params(**extra))[0])

    assert [bought(p) for p in (0.14, 0.15, 0.8549, 0.86)] == [False, True, True, False]
    assert not bought(0.4, low=0.41)
    assert not bought(0.4, high=0.39)


def test_step_reads_only_the_threshold_in_doubt_of_each_near_meeting():
    later = _contract("KXFED-25AUG-T4.25", 0.5, AT + timedelta(days=15))
    edge = _contract("KXFED-25AUX-T4.25", 0.5, AT + timedelta(days=14))
    ladder = [_contract("KXFED-25JUL-T4.25", 0.7), _contract("KXFED-25JUL-T4.50", 0.45)]
    assert [o.market for o in m.step(AT, [*ladder, edge, later], _params())[0]] == [
        "KXFED-25JUL-T4.50", "KXFED-25AUX-T4.25"]  # fmt: skip


def test_step_reads_its_parameters():
    c = _contract("KXFED-25JUL-T4.25", 0.4)
    assert m.step(AT, [c], _params(stake=0.02))[0] == [Order(c.market, YES, 0.02)]
    assert m.step(AT, [c], _params(days_to_close=5))[0] == []
    # A span of 8 days puts a quarter of it after the meeting: -0.09 is then -0.36.
    assert m.step(AT, [c], _params(-0.09, month=8))[0] == [Order(c.market, NO, m.STAKE)]


def test_step_skips_a_meeting_that_the_yield_does_not_span_and_reads_the_next():
    far = _contract("KXFED-25JUL-T4.25", 0.4, AT + timedelta(days=9))
    near = _contract("KXFED-25JUX-T4.25", 0.4, AT + timedelta(days=10))
    assert m.step(AT, [far], _params(month=9))[0] == []
    both = m.step(AT, [near, _contract("KXFED-25JUL-T4.25", 0.4)], _params(month=9))[0]
    assert [o.market for o in both] == ["KXFED-25JUL-T4.25"]


def test_step_buys_nothing_without_a_statement_or_a_series():
    c = _contract("KXFED-25JUL-T4.25", 0.4)
    assert m.step(AT, [_contract("KXFED-25JUL-T4.25", 0.4, events=())], _params()) == ([], None)
    assert m.step(AT, [c], {}, "kept") == ([], "kept")
    for missing in (m.MONTH_YIELD, m.YIELD, m.SPREAD):
        signals = {k: v for k, v in _signals().items() if k != missing}
        assert m.step(AT, [c], {SIGNALS: signals})[0] == []
