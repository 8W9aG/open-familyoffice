"""Tests for the two-bill implied rate against the Fed threshold in doubt (draw-1227040759)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_doubt_bill_forward as m

AT = datetime(2025, 7, 1, tzinfo=UTC)
LAST = AT - timedelta(days=1)
OLD = AT - timedelta(days=8)


def _bar(day: datetime, value: float) -> Bar:
    return Bar(day.isoformat(), {"value": value})


def _params(difference: float = 0.0, **extra: float) -> dict:
    """The three series. The funds rate is 4.33 now, and was 3.33 on an older day."""
    signals = {
        m.MONTH_YIELD: [_bar(OLD, 1.0), _bar(LAST, 4.4 - difference), _bar(AT, 1.0)],
        m.YIELD: [_bar(OLD, 4.4), _bar(LAST, 4.4)],
        m.SPREAD: [_bar(OLD, 1.07), _bar(LAST, 0.07)],
    }
    return {SIGNALS: signals, **extra}


def _contract(threshold: str, price: float, days: float = 30, meeting: str = "25JUL") -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(f"KXFED-{meeting}-T{threshold}", "KXFED", AT - timedelta(days=90),
                    AT + timedelta(days=days), trades, None, None)  # fmt: skip


def _side(contract: Contract, params: dict) -> str | None:
    orders, _ = m.step(AT, [contract], params)
    return orders[0].side if orders else None


def test_gap_reads_the_last_day_that_has_both():
    longer = [_bar(OLD, 4.0), _bar(LAST, 4.5)]
    shorter = [_bar(OLD, 3.9), _bar(LAST, 4.2), _bar(AT, 1.0)]
    assert m.gap(longer, shorter) == pytest.approx(0.3)
    assert m.gap(longer[:1], shorter) == pytest.approx(0.1)
    assert m.gap(longer[:1], shorter[1:]) is None
    assert m.gap(None, shorter) is None
    assert m.gap(longer, None) is None


@pytest.mark.parametrize("days", [18, 25, 30, 36, 42])
def test_priced_recovers_the_move_from_the_mean_rates_of_two_bills(days: int):
    # Each bill's yield is the mean of the daily rates over its days.
    rates = [4.0 if day < days else 4.25 for day in range(90)]
    difference = sum(rates) / 90 - sum(rates[:30]) / 30
    assert m.priced(difference, timedelta(days=days), 30, 90) == pytest.approx(0.25)


@pytest.mark.parametrize(("days", "changes"), [(25, False), (42, False), (23, True)])
def test_the_window_keeps_the_meeting_after_from_changing_the_side(days: int, changes: bool):
    rates = [4.0 if day < days + 42 else 4.25 for day in range(90)]
    move = m.priced(sum(rates) / 90 - 4.0, timedelta(days=days), 30, 90)
    assert (move >= m.STEP / 2) is changes


def test_priced_is_none_when_the_gap_holds_no_share_of_the_move():
    assert m.priced(0.1, timedelta(days=90), 30, 90) is None
    assert m.priced(0.1, timedelta(0), 30, 90) is None
    assert m.priced(0.1, timedelta(days=89), 30, 90) == pytest.approx(9.0)


def test_step_compares_the_implied_rate_with_the_threshold():
    # No gap: 4.50 is implied, so 4.25 pays yes and 4.50 pays no.
    assert m.step(AT, [_contract("4.25", 0.4)], _params(), "kept") == (
        [Order("KXFED-25JUL-T4.25", YES, m.STAKE)], "kept")  # fmt: skip
    assert _side(_contract("4.50", 0.4), _params()) == NO
    # At 30 days the share is two thirds, so a gap of -0.17 prices a cut of about 0.25.
    assert _side(_contract("4.25", 0.4), _params(-0.17)) == NO
    assert _side(_contract("4.00", 0.4), _params(-0.17)) == YES
    assert _side(_contract("4.50", 0.4), _params(0.17)) == YES


@pytest.mark.parametrize(("difference", "side"), [(-0.08, YES), (-0.09, NO)])
def test_step_changes_side_at_half_a_step(difference: float, side: str):
    assert _side(_contract("4.25", 0.4), _params(difference)) == side


def test_step_takes_yes_at_exactly_half_a_step():
    # The gap is 0, so the difference is exact: 4.50 less 4.375.
    assert _side(_contract("4.375", 0.4), _params()) == YES


def test_step_buys_only_from_42_to_25_days_before_the_close():
    bought = [bool(_side(_contract("4.25", 0.4, days), _params()))
              for days in (24.9, 25, 42, 42.1)]  # fmt: skip
    assert bought == [False, True, True, False]
    assert _side(_contract("4.25", 0.4), _params(min_days=31)) is None
    assert _side(_contract("4.25", 0.4), _params(days_to_close=29)) is None


def test_step_reads_only_the_next_meeting():
    near, far = _contract("4.25", 0.4, 10), _contract("4.25", 0.4, 40, "25AUG")
    assert m.step(AT, [far, near], _params())[0] == []
    later = _contract("4.25", 0.4, 26)
    assert [o.market for o in m.step(AT, [far, later], _params())[0]] == [later.market]


def test_step_reads_only_the_threshold_in_doubt():
    ladder = [_contract("4.25", 0.7), _contract("4.50", 0.45)]
    assert [o.market for o in m.step(AT, ladder, _params())[0]] == ["KXFED-25JUL-T4.50"]


def test_step_buys_only_inside_the_band_with_its_edges():
    assert [bool(_side(_contract("4.25", p), _params())) for p in (0.14, 0.15, 0.8549, 0.86)] == [
        False, True, True, False]  # fmt: skip
    assert _side(_contract("4.25", 0.4), _params(low=0.41)) is None
    assert _side(_contract("4.25", 0.4), _params(high=0.39)) is None
    # The band is on the side's own price: no at a yes price of 0.9 costs 0.1.
    assert _side(_contract("4.50", 0.9), _params()) is None


def test_step_reads_its_stake_and_spans():
    c = _contract("4.25", 0.4)
    assert m.step(AT, [c], _params(stake=0.02))[0] == [Order(c.market, YES, 0.02)]
    assert _side(c, _params(-0.07)) == YES
    # A quarter of 60 days leaves half after the meeting: a gap of -0.07 is then -0.14.
    assert _side(c, _params(-0.07, quarter=60)) == NO
    # A month of 45 days has a third after it: the share is a third, and the move -0.21.
    assert _side(c, _params(-0.07, month=45)) == NO
    # A quarter of 30 days ends at the meeting, so it prices no move.
    assert _side(c, _params(-0.07, quarter=30)) is None


def test_step_buys_nothing_without_a_market_or_a_series():
    c = _contract("4.25", 0.4)
    assert m.step(AT, [], _params(), "kept") == ([], "kept")
    assert m.step(AT, [c], {}, "kept") == ([], "kept")
    for missing in (m.MONTH_YIELD, m.YIELD, m.SPREAD):
        signals = {k: v for k, v in _params()[SIGNALS].items() if k != missing}
        assert m.step(AT, [c], {SIGNALS: signals})[0] == []
