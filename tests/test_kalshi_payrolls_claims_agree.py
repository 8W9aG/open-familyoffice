"""Tests for the Kalshi payrolls rule that needs both claims series to agree (draw-1210085944)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_payrolls_claims_agree as k

AT = datetime(2025, 3, 21, tzinfo=UTC)
WEEK = "2025-03-15"  # the Saturday of the week with 12 March 2025
MARKET = "KXPAYROLLS-25MAR-T150000"


def _bars(values: list[float], last: str = WEEK) -> list[Bar]:
    end = date.fromisoformat(last)
    days = [end - timedelta(weeks=len(values) - 1 - i) for i in range(len(values))]
    return [Bar(f"{d}T00:00:00+00:00", {"value": v})
            for d, v in zip(days, values, strict=True)]  # fmt: skip


def _claims(change: float) -> list[Bar]:
    return _bars([200.0] * 4 + [200.0 * (1 + change)] * 4)


def _contract(market: str = MARKET, *prices: float, closes_in: float = 14) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=40),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _params(initial: float, continuing: float, **more: float) -> dict:
    return {SIGNALS: {k.INITIAL: _claims(initial), k.CONTINUING: _claims(continuing)}, **more}


def _order(market: str, side: str, stake: float = 0.05, closes_in: float = 14) -> Order:
    return Order(market, side, stake, until=AT + timedelta(days=closes_in))


def test_agreed_needs_every_change_to_pass_the_move_one_way():
    assert k.agreed([-0.03, -0.02], 0.02) == YES
    assert k.agreed([0.03, 0.02], 0.02) == NO
    assert k.agreed([-0.03, 0.03], 0.02) is None
    assert k.agreed([-0.03, -0.01], 0.02) is None
    assert k.agreed([-0.03, None], 0.02) is None
    assert k.agreed([None, None], 0.02) is None


def test_step_buys_the_side_both_series_favour_and_remembers_the_month():
    open_ = [_contract(MARKET, 0.9, 0.5)]
    orders, state = k.step(AT, open_, _params(-0.03, -0.03))
    assert orders == [_order(MARKET, YES)]
    assert state == frozenset({(2025, 3)})
    assert k.step(AT, open_, _params(0.03, 0.03))[0] == [_order(MARKET, NO)]
    assert k.step(AT, open_, _params(-0.03, 0.03))[0] == []
    assert k.step(AT, open_, _params(-0.03, -0.01))[0] == []
    assert k.step(AT, open_, {SIGNALS: {k.INITIAL: _claims(-0.03)}})[0] == []
    assert k.step(AT, open_, {}) == ([], frozenset())


def test_step_orders_a_month_only_once():
    open_ = [_contract(MARKET, 0.5)]
    assert k.step(AT, open_, _params(-0.03, -0.03), frozenset({(2025, 3)})) == (
        [], frozenset({(2025, 3)}))  # fmt: skip
    orders, state = k.step(AT, open_, _params(-0.03, -0.03), frozenset({(2025, 2)}))
    assert orders == [_order(MARKET, YES)]
    assert state == frozenset({(2025, 2), (2025, 3)})


def test_step_buys_the_market_nearest_50c_in_the_band():
    prices = {"A": 0.14, "B": 0.30, "C": 0.62, "D": 0.40, "E": 0.86}
    open_ = [_contract(f"KXPAYROLLS-25MAR-{n}", p) for n, p in prices.items()]
    assert k.step(AT, open_, _params(-0.03, -0.03))[0] == [_order("KXPAYROLLS-25MAR-D", YES)]
    # For no, the side's price is 1 less the yes price: D's no is 60c, C's no is 38c.
    assert k.step(AT, open_, _params(0.03, 0.03))[0] == [_order("KXPAYROLLS-25MAR-D", NO)]
    tied = [_contract("KXPAYROLLS-25MAR-Z", 0.4), _contract("KXPAYROLLS-25MAR-Y", 0.6)]
    assert k.step(AT, tied, _params(-0.03, -0.03))[0] == [_order("KXPAYROLLS-25MAR-Y", YES)]
    edge = [_contract("KXPAYROLLS-25MAR-A", 0.15), _contract("KXPAYROLLS-25MAR-B", 0.86)]
    assert k.step(AT, edge, _params(-0.03, -0.03))[0] == [_order("KXPAYROLLS-25MAR-A", YES)]
    edge = [_contract("KXPAYROLLS-25MAR-A", 0.14), _contract("KXPAYROLLS-25MAR-B", 0.85)]
    assert k.step(AT, edge, _params(-0.03, -0.03))[0] == [_order("KXPAYROLLS-25MAR-B", YES)]


def test_step_skips_a_market_and_goes_on():
    open_ = [
        _contract(MARKET),
        _contract("KXPAYROLLS", 0.5),
        _contract("KXPAYROLLS-25MAR-T1", 0.5, closes_in=31),
        _contract("KXPAYROLLS-25APR-T2", 0.5),  # its survey week isn't known yet
        _contract("KXPAYROLLS-25MAR-T3", 0.5, closes_in=30),
    ]
    orders, state = k.step(AT, open_, _params(-0.03, -0.03))
    assert orders == [_order("KXPAYROLLS-25MAR-T3", YES, closes_in=30)]
    assert state == frozenset({(2025, 3)})


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, 0.10, closes_in=40)]
    bars = _bars([200.0, 198.0])
    signals = {SIGNALS: {k.INITIAL: bars, k.CONTINUING: bars}}
    given = {"days_to_close": 45, "weeks": 1, "move": 0.005, "low": 0.05, "high": 0.2,
             "stake": 0.01}  # fmt: skip
    assert k.step(AT, open_, {**signals, **given})[0] == [_order(MARKET, YES, 0.01, 40)]
    for name, value in {"days_to_close": 39, "weeks": 2, "move": 0.02, "low": 0.11,
                        "high": 0.09}.items():  # fmt: skip
        assert k.step(AT, open_, {**signals, **given, name: value})[0] == []


def test_step_keeps_the_first_of_a_market_given_twice():
    twice = [_contract(MARKET, 0.5, closes_in=14), _contract(MARKET, 0.5, closes_in=20)]
    assert k.step(AT, twice, _params(-0.03, -0.03))[0] == [_order(MARKET, YES)]
