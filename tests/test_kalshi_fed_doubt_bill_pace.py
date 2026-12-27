"""Tests for the equal-move implied rate against the Fed threshold in doubt (draw-1227182206)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_doubt_bill_pace as m

AT = datetime(2025, 7, 1, tzinfo=UTC)
LAST = AT - timedelta(days=1)
OLD = AT - timedelta(days=8)
# One statement has passed. The next two are 9 and 54 days ahead: shares of 0.9 and 0.4.
EVENTS = tuple(AT + timedelta(days=d) for d in (-40, 9, 54, 99))


def _bar(day: datetime, value: float) -> Bar:
    return Bar(day.isoformat(), {"value": value})


def _params(spread: float = 0.0, **extra: float) -> dict:
    """The two series. The funds rate is 4.33 now, and was 3.33 on an older day."""
    signals = {
        m.YIELD: [_bar(OLD, 4.4), _bar(LAST, 4.33 + spread)],
        m.SPREAD: [_bar(OLD, 1.07), _bar(LAST, spread), _bar(AT, 9.0)],
    }
    return {SIGNALS: signals, **extra}


def _contract(threshold: str, price: float, days: float = 9, events: tuple = EVENTS) -> Contract:
    """A market that closes six minutes before the time ``days`` days ahead."""
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    closes = AT + timedelta(days=days, minutes=-6)
    return Contract(f"KXFED-D{days}-T{threshold}", "KXFED", AT - timedelta(days=90),
                    closes, trades, None, None, events=events)  # fmt: skip


def _side(contract: Contract, params: dict) -> str | None:
    orders, _ = m.step(AT, [contract], params)
    return orders[0].side if orders else None


def test_pace_recovers_the_move_from_the_mean_rate_of_the_bill():
    # The rate rises by 0.25 at each of the two statements in the 90 days.
    rates = [4.0 + 0.25 * (day >= 9) + 0.25 * (day >= 54) for day in range(90)]
    assert m.pace(sum(rates) / 90 - 4.0, AT, EVENTS, 90) == pytest.approx(0.25)


def test_pace_counts_only_statements_ahead_inside_the_span():
    assert m.pace(0.13, AT, EVENTS, 90) == pytest.approx(0.1)
    # A statement at the decision has passed, and one 99 days ahead is outside.
    assert m.pace(0.09, AT, (AT, EVENTS[1], EVENTS[3]), 90) == pytest.approx(0.1)
    assert m.pace(0.1, AT, EVENTS[:1], 90) is None
    assert m.pace(0.1, AT, EVENTS[3:], 90) is None
    assert m.pace(0.1, AT, (AT + timedelta(days=90),), 90) is None
    assert m.pace(0.1, AT, (AT + timedelta(days=89),), 90) == pytest.approx(9.0)


def test_ahead_counts_to_the_first_statement_at_or_after_the_close():
    assert [m.ahead(_contract("4.25", 0.4, d), AT) for d in (7, 9, 54, 99)] == [1, 1, 2, 3]
    assert m.ahead(_contract("4.25", 0.4, 100), AT) is None
    exact = _contract("4.25", 0.4, events=(AT, AT + timedelta(days=9, minutes=-6)))
    assert m.ahead(exact, AT) == 1


def test_step_compares_the_implied_rate_with_the_threshold():
    # No spread: 4.50 is implied, so 4.25 pays yes and 4.50 pays no.
    assert m.step(AT, [_contract("4.25", 0.4)], _params(), "kept") == (
        [Order("KXFED-D9-T4.25", YES, m.STAKE)], "kept")  # fmt: skip
    assert _side(_contract("4.50", 0.4), _params()) == NO
    # A spread of 0.26 is a move of 0.20 at each meeting.
    assert _side(_contract("4.50", 0.4), _params(0.26)) == YES
    assert _side(_contract("4.25", 0.4), _params(-0.26)) == NO


def test_step_adds_one_move_for_each_meeting_ahead():
    # A spread of -0.13 is a cut of 0.10 a meeting: 4.40 after the first, 4.30 after the second.
    first, second = _contract("4.25", 0.4), _contract("4.25", 0.4, 54)
    orders, _ = m.step(AT, [second, first], _params(-0.13))
    assert orders == [Order(first.market, YES, m.STAKE), Order(second.market, NO, m.STAKE)]


def test_step_takes_yes_at_exactly_half_a_step():
    assert _side(_contract("4.375", 0.4), _params()) == YES


def test_step_buys_only_within_60_days_of_the_close():
    events = (AT + timedelta(days=61),)
    bought = [bool(_side(_contract("4.25", 0.4, d, events), _params())) for d in (60, 61)]
    assert bought == [True, False]
    assert _side(_contract("4.25", 0.4), _params(days_to_close=8)) is None


def test_step_reads_only_the_threshold_in_doubt():
    ladder = [_contract("4.25", 0.7), _contract("4.50", 0.45)]
    assert [o.market for o in m.step(AT, ladder, _params())[0]] == ["KXFED-D9-T4.50"]


def test_step_buys_only_inside_the_band_with_its_edges():
    assert [bool(_side(_contract("4.25", p), _params())) for p in (0.14, 0.15, 0.8549, 0.86)] == [
        False, True, True, False]  # fmt: skip
    assert _side(_contract("4.25", 0.4), _params(low=0.41)) is None
    assert _side(_contract("4.25", 0.4), _params(high=0.39)) is None
    # The band is on the side's own price: no at a yes price of 0.9 costs 0.1.
    assert _side(_contract("4.50", 0.9), _params()) is None


def test_step_reads_its_stake_and_span():
    c = _contract("4.25", 0.4)
    assert m.step(AT, [c], _params(stake=0.02))[0] == [Order(c.market, YES, 0.02)]
    assert _side(c, _params(-0.13)) == YES
    # Over 45 days, only the first statement counts, with a share of 0.8: a cut of 0.16.
    assert _side(c, _params(-0.13, quarter=45)) == NO


def test_step_goes_on_after_a_market_with_no_statement():
    # The first market's own events stop before its close, so it has no meeting.
    lost = _contract("4.25", 0.4, 8, EVENTS[:1])
    kept = _contract("4.25", 0.4, 9)
    assert [o.market for o in m.step(AT, [lost, kept], _params())[0]] == [kept.market]
    # The bill spans a statement, but none is at or after this market's close.
    late = _contract("4.25", 0.4, 20, EVENTS[:2])
    assert [o.market for o in m.step(AT, [late, kept], _params())[0]] == [kept.market]


def test_step_buys_nothing_without_a_market_or_a_series():
    c = _contract("4.25", 0.4)
    assert m.step(AT, [], _params(), "kept") == ([], "kept")
    assert m.step(AT, [c], {}, "kept") == ([], "kept")
    for missing in (m.YIELD, m.SPREAD):
        signals = {k: v for k, v in _params()[SIGNALS].items() if k != missing}
        assert m.step(AT, [c], {SIGNALS: signals})[0] == []
