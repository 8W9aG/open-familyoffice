"""Tests for the rule that bets on one more Fed hike after a hike."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_hike_follow as k

SAID = datetime(2026, 9, 16, 18, tzinfo=UTC)  # a statement that hiked
AT = datetime(2026, 9, 19, tzinfo=UTC)  # a decision three days after it
NEXT = datetime(2026, 10, 28, 18, 55, tzinfo=UTC)  # the next meeting's close
LATER = datetime(2026, 12, 9, 18, 55, tzinfo=UTC)  # the meeting after
LAST = datetime(2027, 1, 27, 18, 55, tzinfo=UTC)  # a third meeting
EVENTS = (SAID - timedelta(days=42), SAID, NEXT + timedelta(minutes=5))


def _bar(day: date, value: float) -> Bar:
    return Bar(datetime(day.year, day.month, day.day, tzinfo=UTC).isoformat(), {"value": value})


def _signals(rates: dict[date, float], spread: float = 0.10) -> dict:
    """The yield and spread bars that give ``rates`` as the funds rate."""
    days = sorted(rates)
    return {
        k.YIELD: [_bar(d, rates[d] + spread) for d in days],
        k.SPREAD: [_bar(d, spread) for d in days],
    }


HIKE = {date(2026, 9, 15): 3.63, date(2026, 9, 16): 3.63, date(2026, 9, 17): 3.88}


def _c(market: str, price: float | None, closes: datetime = NEXT) -> Contract:
    trades = () if price is None else (Trade(AT - timedelta(hours=2), price, 5, True),)
    return Contract(market, "KXFED", SAID - timedelta(days=200), closes, trades, None, None,
                    events=EVENTS)  # fmt: skip


def test_funds_rate_is_the_yield_less_the_spread_on_days_with_both():
    yields = [_bar(date(2026, 9, 15), 3.90), _bar(date(2026, 9, 16), 3.95)]
    spreads = [_bar(date(2026, 9, 16), 0.30), _bar(date(2026, 9, 17), 0.20)]
    rate = k.funds_rate(yields, spreads)
    assert list(rate) == [date(2026, 9, 16)]
    assert abs(rate[date(2026, 9, 16)] - 3.65) < 1e-9
    assert k.funds_rate(None, spreads) == {}
    assert k.funds_rate(yields, None) == {}


def test_hiked_gives_the_new_rate_after_a_rise_over_the_statement():
    assert k.hiked(HIKE, SAID, 0.15) == 3.88
    # The day after the statement counts, not the statement's own day.
    flat_after = {date(2026, 9, 16): 3.63, date(2026, 9, 17): 3.65}
    assert k.hiked(flat_after, SAID, 0.15) is None
    # A rise of exactly the least counts, read in whole basis points.
    assert k.hiked({date(2026, 9, 16): 3.63, date(2026, 9, 17): 3.78}, SAID, 0.15) == 3.78
    assert k.hiked({date(2026, 9, 16): 3.63, date(2026, 9, 17): 3.77}, SAID, 0.15) is None
    # A rise of 0.99 is under a least of 1.00, however large the rise.
    assert k.hiked({date(2026, 9, 16): 3.63, date(2026, 9, 17): 4.62}, SAID, 1.00) is None
    # A cut is not a hike.
    assert k.hiked({date(2026, 9, 16): 3.88, date(2026, 9, 17): 3.63}, SAID, 0.15) is None


def test_hiked_compares_the_nearest_days_on_each_side():
    rates = {date(2026, 9, 10): 3.38, date(2026, 9, 16): 3.63, date(2026, 9, 17): 3.88,
             date(2026, 9, 30): 4.40}  # fmt: skip
    assert k.hiked(rates, SAID, 0.15) == 3.88
    # A rise before the statement is not this statement's hike.
    assert k.hiked({date(2026, 9, 10): 3.38, date(2026, 9, 16): 3.63,
                    date(2026, 9, 17): 3.63}, SAID, 0.15) is None  # fmt: skip


def test_hiked_is_none_without_a_day_on_each_side():
    assert k.hiked({date(2026, 9, 16): 3.63}, SAID, 0.15) is None
    assert k.hiked({date(2026, 9, 17): 3.88}, SAID, 0.15) is None
    assert k.hiked({}, SAID, 0.15) is None


def test_targets_takes_the_lowest_threshold_above_the_rate_at_the_next_meetings():
    open_ = [
        _c("KXFED-26OCT-T3.75", 0.95),
        _c("KXFED-26OCT-T4.00", 0.50),
        _c("KXFED-26OCT-T4.25", 0.10),
        _c("KXFED-26DEC-T4.25", 0.30, LATER),
        _c("KXFED-26DEC-T4.00", 0.70, LATER),
        _c("KXFED-27JAN-T4.00", 0.70, LAST),  # a third meeting
        _c("KXFED-26OCT-NOID", 0.50),  # no threshold in the id
        _c("KXFED-26SEP-T4.00", 0.50, AT - timedelta(hours=1)),  # closed by the decision
        _c("KXFED-26SEP-T4.25", 0.50, AT),  # closes at the decision
    ]
    chosen = k.targets(open_, AT, 3.88, 2)
    assert [c.market for c in chosen] == ["KXFED-26OCT-T4.00", "KXFED-26DEC-T4.00"]
    assert [c.market for c in k.targets(open_, AT, 3.88, 1)] == ["KXFED-26OCT-T4.00"]
    assert len(k.targets(open_, AT, 3.88, 3)) == 3


def test_targets_skips_a_meeting_with_no_threshold_above_the_rate():
    open_ = [_c("KXFED-26OCT-T3.75", 0.95), _c("KXFED-26DEC-T4.00", 0.50, LATER)]
    assert [c.market for c in k.targets(open_, AT, 3.88, 2)] == ["KXFED-26DEC-T4.00"]
    # A threshold equal to the rate is not above it.
    assert k.targets([_c("KXFED-26OCT-T4.00", 0.5)], AT, 4.00, 2) == []
    assert k.targets([], AT, 3.88, 2) == []


def test_targets_breaks_a_tie_by_the_market_id():
    open_ = [_c("KXFED-26OCT-T4.00", 0.5), _c("FED-26OCT-T4", 0.5, NEXT + timedelta(hours=1))]
    assert [c.market for c in k.targets(open_, AT, 3.88, 2)] == ["FED-26OCT-T4"]


PARAMS = {"rise": 0.15, "meetings": 2, "low": 0.20, "high": 0.60, "stake": 0.10}


def _step(open_, rates=HIKE, at=AT, params=None):
    return k.step(at, open_, {**(params or PARAMS), SIGNALS: _signals(rates)})


def test_step_buys_yes_at_each_target_in_the_band():
    open_ = [_c("KXFED-26OCT-T4.00", 0.58), _c("KXFED-26DEC-T4.00", 0.20, LATER)]
    orders, state = _step(open_)
    assert orders == [Order("KXFED-26OCT-T4.00", YES, 0.10), Order("KXFED-26DEC-T4.00", YES, 0.10)]
    assert state is None


def test_step_skips_a_target_outside_the_band_or_with_no_trade():
    open_ = [_c("KXFED-26OCT-T4.00", 0.61), _c("KXFED-26DEC-T4.00", 0.19, LATER)]
    assert _step(open_)[0] == []
    open_ = [_c("KXFED-26OCT-T4.00", 0.60), _c("KXFED-26DEC-T4.00", None, LATER)]
    assert _step(open_)[0] == [Order("KXFED-26OCT-T4.00", YES, 0.10)]


def test_step_does_nothing_without_a_hike_or_a_statement():
    open_ = [_c("KXFED-26OCT-T4.00", 0.50)]
    flat = {date(2026, 9, 16): 3.63, date(2026, 9, 17): 3.64}
    assert _step(open_, flat)[0] == []
    no_events = [Contract("KXFED-26OCT-T4.00", "KXFED", SAID - timedelta(days=200), NEXT,
                          (Trade(AT, 0.5, 5, True),), None, None)]  # fmt: skip
    assert _step(no_events)[0] == []
    assert k.step(AT, open_, PARAMS)[0] == []  # no signals at all


def test_step_reads_its_defaults():
    open_ = [_c("KXFED-26OCT-T4.00", 0.50)]
    assert k.step(AT, open_, {SIGNALS: _signals(HIKE)})[0] == [
        Order("KXFED-26OCT-T4.00", YES, k.STAKE)
    ]


def test_step_reads_each_parameter():
    open_ = [_c("KXFED-26OCT-T4.00", 0.70), _c("KXFED-26DEC-T4.00", 0.70, LATER)]
    params = {"rise": 0.30, "meetings": 1, "low": 0.65, "high": 0.75, "stake": 0.05}
    # A rise of 0.25 is under a least of 0.30.
    assert _step(open_, params=params)[0] == []
    bigger = {**HIKE, date(2026, 9, 17): 3.98}
    assert _step(open_, bigger, params=params)[0] == [Order("KXFED-26OCT-T4.00", YES, 0.05)]
    # The band's ends are read from the parameters.
    assert _step(open_, bigger, params={**params, "low": 0.71})[0] == []
    assert _step(open_, bigger, params={**params, "high": 0.69})[0] == []
