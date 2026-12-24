"""Tests for the rule that follows the next Fed meeting's repricing after a statement."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi import kalshi_fed_post_decision_follow as k

SAID = datetime(2026, 10, 28, 18, tzinfo=UTC)  # a statement
AT = SAID + timedelta(hours=3)  # a decision 3 hours after it
NEXT = datetime(2026, 12, 9, 18, 55, tzinfo=UTC)  # the next meeting's close
LATER = datetime(2027, 1, 27, 18, 55, tzinfo=UTC)  # the meeting after
EVENTS = (SAID - timedelta(days=42), SAID, NEXT + timedelta(minutes=10))
HOUR = timedelta(hours=1)


def _c(market: str, before: float | None, now: float | None, *, closes: datetime = NEXT,
       now_age: float = 0.5, events: tuple[datetime, ...] = EVENTS) -> Contract:  # fmt: skip
    """A market with one trade 2 hours before the statement and one ``now_age`` hours ago."""
    trades = []
    if before is not None:
        trades.append(Trade(SAID - 2 * HOUR, before, 5, True))
    if now is not None:
        trades.append(Trade(AT - timedelta(hours=now_age), now, 5, True))
    return Contract(market, "KXFED", SAID - timedelta(days=90), closes, tuple(trades), None,
                    None, events=events)  # fmt: skip


def test_statement_is_the_latest_event_at_or_before_the_decision():
    assert k.statement([_c("KXFED-26DEC-T4.00", 0.5, 0.5)], AT) == SAID
    assert k.statement([_c("KXFED-26DEC-T4.00", 0.5, 0.5)], SAID) == SAID
    early = SAID - timedelta(days=42)
    assert k.statement([_c("KXFED-26DEC-T4.00", 0.5, 0.5)], SAID - HOUR) == early
    # The latest over all contracts wins, whatever their order.
    old = _c("A-T1.00", 0.5, 0.5, events=(early,))
    assert k.statement([old, _c("B-T1.00", 0.5, 0.5)], AT) == SAID
    assert k.statement([_c("B-T1.00", 0.5, 0.5), old], AT) == SAID
    assert k.statement([_c("A-T1.00", 0.5, 0.5, events=())], AT) is None
    assert k.statement([], AT) is None


def test_in_doubt_picks_the_next_meetings_market_nearest_50c_at_the_statement():
    open_ = [
        _c("KXFED-26DEC-T3.75", 0.97, 0.98),
        _c("KXFED-26DEC-T4.00", 0.70, 0.40),
        _c("KXFED-26DEC-T4.25", 0.20, 0.50),
        _c("KXFED-27JAN-T4.25", 0.50, 0.50, closes=LATER),  # a later meeting
        _c("KXFED-26DEC-NOID", 0.50, 0.50),  # no threshold in the id
        _c("KXFED-26DEC-T4.50", None, 0.50),  # no trade by the statement
    ]
    assert k.in_doubt(open_, AT, SAID).market == "KXFED-26DEC-T4.00"


def test_in_doubt_breaks_a_tie_by_the_market_id():
    open_ = [_c("KXFED-26DEC-T4.25", 0.40, 0.40), _c("KXFED-26DEC-T4.00", 0.60, 0.60)]
    assert k.in_doubt(open_, AT, SAID).market == "KXFED-26DEC-T4.00"


def test_in_doubt_reads_the_next_meeting_by_its_close_day():
    # A market of the same meeting that closes later that day is in the meeting.
    open_ = [_c("KXFED-26DEC-T4.00", 0.90, 0.90),
             _c("FED-26DEC-T4.00", 0.55, 0.55, closes=NEXT + 3 * HOUR)]  # fmt: skip
    assert k.in_doubt(open_, AT, SAID).market == "FED-26DEC-T4.00"


def test_in_doubt_is_none_with_no_priced_market_of_the_next_meeting():
    assert k.in_doubt([], AT, SAID) is None
    assert k.in_doubt([_c("KXFED-26DEC-NOID", 0.5, 0.5)], AT, SAID) is None
    # A market that closed by the decision is not the next meeting.
    assert k.in_doubt([_c("KXFED-26OCT-T4.00", 0.5, 0.5, closes=SAID - HOUR)], AT, SAID) is None
    # The next meeting's markets have no trade by the statement; a later meeting's don't count.
    open_ = [_c("KXFED-26DEC-T4.00", None, 0.5), _c("KXFED-27JAN-T4.00", 0.5, 0.5, closes=LATER)]
    assert k.in_doubt(open_, AT, SAID) is None


def _follow(c: Contract, move: float = 0.10) -> str | None:
    return k.follow(c, AT, SAID, HOUR, move)


def test_follow_buys_the_side_of_a_move_of_move_or_more():
    assert _follow(_c("M-T1.00", 0.50, 0.60)) == YES
    assert _follow(_c("M-T1.00", 0.50, 0.59)) is None
    assert _follow(_c("M-T1.00", 0.50, 0.40)) == NO
    assert _follow(_c("M-T1.00", 0.50, 0.41)) is None
    assert _follow(_c("M-T1.00", 0.50, 0.55), move=0.05) == YES
    # Prices are read in whole cents: 0.2 to 0.3 is exactly 10c.
    assert _follow(_c("M-T1.00", 0.2, 0.3)) == YES
    assert _follow(_c("M-T1.00", 0.5049, 0.4049)) == NO


def test_follow_needs_a_fresh_trade_and_a_trade_by_the_statement():
    assert _follow(_c("M-T1.00", 0.50, 0.60, now_age=1)) == YES
    assert _follow(_c("M-T1.00", 0.50, 0.60, now_age=1.1)) is None
    assert _follow(_c("M-T1.00", None, 0.60)) is None
    assert _follow(_c("M-T1.00", None, None)) is None


def _step(open_, at=AT, **params):
    return k.step(at, open_, params)[0]


def test_step_orders_the_side_of_the_move_with_the_stake_and_hold():
    open_ = [_c("KXFED-26DEC-T4.00", 0.55, 0.30), _c("KXFED-26DEC-T3.75", 0.95, 0.99)]
    assert _step(open_) == [Order("KXFED-26DEC-T4.00", NO, k.STAKE, hold=k.HOLD)]
    assert _step(open_, stake=0.2, hold=3) == [Order("KXFED-26DEC-T4.00", NO, 0.2, hold=3)]


def test_step_acts_only_in_the_window_after_a_statement():
    open_ = [_c("KXFED-26DEC-T4.00", 0.50, 0.70, now_age=0)]
    assert _step(open_, at=SAID + 23 * HOUR, fresh=24) == [
        Order("KXFED-26DEC-T4.00", YES, k.STAKE, hold=k.HOLD)
    ]
    assert _step(open_, at=SAID + 24 * HOUR, fresh=48) == []
    assert _step(open_, at=SAID + 24 * HOUR, fresh=48, window=25) != []
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.70, events=())]) == []


def test_step_orders_nothing_without_a_market_or_a_move():
    assert _step([_c("KXFED-26DEC-NOID", 0.50, 0.70)]) == []
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.55)]) == []


def test_step_buys_only_a_side_in_the_band():
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.95)]) != []
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.96)]) == []
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.05)]) != []
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.04)]) == []
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.70)], high=0.6) == []
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.30)], low=0.75) == []


def test_in_doubt_prefers_50c_to_51c():
    open_ = [_c("KXFED-26DEC-T4.00", 0.51, 0.51), _c("KXFED-26DEC-T4.25", 0.50, 0.50)]
    assert k.in_doubt(open_, AT, SAID).market == "KXFED-26DEC-T4.25"
    open_ = [_c("KXFED-26DEC-T4.00", 0.49, 0.49), _c("KXFED-26DEC-T4.25", 0.50, 0.50)]
    assert k.in_doubt(open_, AT, SAID).market == "KXFED-26DEC-T4.25"


def test_follow_reads_the_age_of_the_last_trade_not_an_earlier_one():
    trades = (Trade(SAID - 2 * HOUR, 0.50, 5, True), Trade(AT - 2 * HOUR, 0.55, 5, True),
              Trade(AT - HOUR / 2, 0.60, 5, True))  # fmt: skip
    c = Contract("M-T1.00", "KXFED", SAID - timedelta(days=90), NEXT, trades, None, None)
    assert _follow(c) == YES


def test_follow_reads_a_large_move_in_whole_cents():
    assert _follow(_c("M-T1.00", 0.02, 0.97), move=0.95) == YES
    assert _follow(_c("M-T1.00", 0.02, 0.96), move=0.95) is None


def test_step_reads_the_move_from_its_params():
    open_ = [_c("KXFED-26DEC-T4.00", 0.50, 0.56)]
    assert _step(open_) == []
    assert _step(open_, move=0.05) == [Order("KXFED-26DEC-T4.00", YES, k.STAKE, hold=k.HOLD)]


def test_step_buys_a_side_at_its_low_and_rounds_its_price_to_the_cent():
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.30)], low=0.70) != []
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.30)], low=0.71) == []
    assert _step([_c("KXFED-26DEC-T4.00", 0.50, 0.9549)]) != []


def test_in_doubt_leaves_out_a_market_that_closes_at_the_decision():
    open_ = [_c("KXFED-26OCT-T4.00", 0.50, 0.50, closes=AT), _c("KXFED-26DEC-T4.00", 0.90, 0.90)]
    assert k.in_doubt(open_, AT, SAID).market == "KXFED-26DEC-T4.00"


def test_step_reads_the_band_at_the_last_trade():
    trades = (Trade(SAID - 2 * HOUR, 0.50, 5, True), Trade(AT - 2 * HOUR, 0.99, 5, True),
              Trade(AT - HOUR / 2, 0.60, 5, True))  # fmt: skip
    c = Contract("KXFED-26DEC-T4.00", "KXFED", SAID - timedelta(days=90), NEXT, trades, None,
                 None, events=EVENTS)  # fmt: skip
    assert _step([c]) == [Order("KXFED-26DEC-T4.00", YES, k.STAKE, hold=k.HOLD)]
