"""Tests for the Kalshi CPI momentum rule with the CPI nowcast's filter (draw-1208223629)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_cpi_nowcast_momentum as k

AT = datetime(2025, 3, 20, tzinfo=UTC)
MARCH = (2025, 3)


def _bar(day: str, **values: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", values)


def _nowcasts(change: float) -> list[Bar]:
    # The second bar is known at 00:00 on 13 March, a week before AT. The third is known later.
    return [_bar("2025-03-11", value=9.0), _bar("2025-03-12", value=0.5),
            _bar("2025-03-13", value=-9.0), _bar("2025-03-19", value=0.5 + change)]  # fmt: skip


def _contract(market: str, before: float, now: float, *, closes_in: float = 10,
              before_age: float = 8, now_age: float = 1 / 24) -> Contract:  # fmt: skip
    trades = (Trade(AT - timedelta(days=before_age), before, 5, True),
              Trade(AT - timedelta(days=now_age), now, 5, True))  # fmt: skip
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def _params(bars: list[Bar], **more: float) -> dict:
    return {SIGNALS: {k.NOWCAST: bars}, **more}


UP = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60)
DOWN = _contract("KXCPI-25MAR-T0.4", 0.60, 0.40)


def test_nowcast_is_the_newest_known_at_the_time():
    bars = _nowcasts(0.1)
    assert k.nowcast(bars, MARCH, AT) == 0.6
    assert k.nowcast(bars, MARCH, AT - timedelta(seconds=1)) == -9.0
    assert k.nowcast(bars, MARCH, AT - timedelta(days=7)) == 0.5
    assert k.nowcast(bars, MARCH, datetime(2025, 3, 11, tzinfo=UTC)) is None
    assert k.nowcast([], MARCH, AT) is None


def test_nowcast_reads_prior_after_the_month_ends():
    bars = [_bar("2025-12-31", value=0.1), _bar("2026-01-02", value=0.7, prior=0.2),
            _bar("2026-01-14", value=0.8)]  # fmt: skip
    at = datetime(2026, 1, 20, tzinfo=UTC)
    assert k.nowcast(bars, (2025, 12), at) == 0.2  # the bar with no prior is passed over
    assert k.nowcast(bars, (2026, 1), at) == 0.8
    assert k.nowcast(bars, (2026, 1), datetime(2026, 1, 1, tzinfo=UTC)) is None
    assert k.nowcast(bars, (2025, 11), at) is None  # two months behind the newest bar


def test_step_follows_a_move_only_when_the_nowcast_moved_the_same_way():
    orders, state = k.step(AT, [UP, DOWN], _params(_nowcasts(0.05)), "kept")
    assert orders == [Order(UP.market, YES, k.STAKE)]
    assert state == "kept"
    assert k.step(AT, [UP, DOWN], _params(_nowcasts(-0.05)))[0] == [
        Order(DOWN.market, NO, k.STAKE)
    ]


def test_step_buys_nothing_when_the_nowcast_hardly_moved_or_is_missing():
    for change in (0.0, 0.005, -0.005):
        assert k.step(AT, [UP, DOWN], _params(_nowcasts(change)))[0] == []
    assert k.step(AT, [UP, DOWN], {})[0] == []
    # A nowcast now but none a week ago is no change.
    assert k.step(AT, [UP, DOWN], _params(_nowcasts(0.05)[-1:]))[0] == []


def test_step_skips_markets_as_the_move_rule_does_and_goes_on():
    open_ = [
        Contract("KXCPI-25MAR-T0.7", "KXCPI", AT, AT + timedelta(days=5), (), None, None),
        _contract("KXCPI-25MAR-T0.1", 0.40, 0.60, closes_in=31),
        _contract("KXCPI-25MAR-T0.2", 0.40, 0.60, now_age=2),
        _contract("KXCPI-25MAR-T0.5", 0.40, 0.60, before_age=6),
        _contract("KXCPI-25MAR-T0.6", 0.50, 0.55),
        _contract("KXCPI", 0.40, 0.60),
        _contract("KXCPI-25APR-T0.3", 0.40, 0.60),  # no nowcast of April yet
        UP,
    ]
    assert k.step(AT, open_, _params(_nowcasts(0.05)))[0] == [Order(UP.market, YES, k.STAKE)]


def test_step_includes_the_edges_of_its_windows():
    edge = _contract(UP.market, 0.40, 0.55, closes_in=30, before_age=7, now_age=1)
    assert k.step(AT, [edge], _params(_nowcasts(0.05)))[0] == [Order(UP.market, YES, k.STAKE)]


def test_step_reads_its_parameters():
    open_ = [_contract(UP.market, 0.40, 0.50, closes_in=40, before_age=3, now_age=2)]
    bars = [_bar("2025-03-16", value=0.5), _bar("2025-03-19", value=0.75)]
    params = _params(bars, days_to_close=45, lookback=3, fresh=3, move=0.1, cap=0.5,
                     stake=0.05, news=0.25)  # fmt: skip
    assert k.step(AT, open_, params)[0] == [Order(UP.market, YES, 0.05)]
    for name, value in {"days_to_close": 39, "lookback": 4, "fresh": 1, "move": 0.11,
                        "cap": 0.49, "news": 0.26}.items():  # fmt: skip
        assert k.step(AT, open_, {**params, name: value})[0] == [], name


def test_step_reads_the_last_trade_not_the_second():
    first, last = UP.trades
    middle = Trade(AT - timedelta(days=3), 0.42, 5, True)
    three = Contract(UP.market, UP.series, UP.opened, UP.closes, (first, middle, last), None, None)
    assert k.step(AT, [three], _params(_nowcasts(0.05)))[0] == [Order(UP.market, YES, k.STAKE)]
