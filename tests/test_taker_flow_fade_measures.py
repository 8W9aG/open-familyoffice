"""Tests of the measures of the paper on ``polymarket-btc-monthly-taker-flow-fade`` (#1982)."""

from __future__ import annotations

import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import taker_flow_fade_measures as st  # noqa: E402
import taker_flow_fade_nulls as tn  # noqa: E402

from open_familyoffice.betting.contract_fills import Fill  # noqa: E402
from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade  # noqa: E402

T0 = datetime(2025, 3, 1, tzinfo=UTC)


def _pos(side=NO, cost=50.0, quantity=100.0, payout=1.0, fees=0.0, decided=T0, market="m"):
    return st.Position(market, side, decided, quantity, cost, fees, payout, 0.9, 600.0, 0.5,
                       cost)  # fmt: skip


def _contract(trades, payout=None):
    return Contract("m", "s", T0 - timedelta(days=30), T0 + timedelta(days=30), tuple(trades),
                    payout, None)  # fmt: skip


def test_position_reads_the_flow_known_at_the_decision_and_the_side_payout():
    trades = [
        Trade(T0 - timedelta(days=9), 0.2, 1000.0, False),  # before the lookback
        Trade(T0 - timedelta(days=2), 0.6, 300.0, True),
        Trade(T0 - timedelta(hours=1), 0.7, 100.0, False),
        Trade(T0 + timedelta(hours=1), 0.9, 500.0, True),
    ]  # after the decision
    got = Fill(10.0, 3.5, 0.1)
    p = st.position(_contract(trades, payout=0.0), NO, T0, got, 4.0, {"lookback": 7})
    assert p.flow == pytest.approx((300 - 100) / 400)
    assert p.volume == 400.0
    assert p.last == 0.7
    assert p.payout == 1.0  # no pays when yes paid 0
    assert p.price == pytest.approx(0.34)
    assert p.unit_cost == pytest.approx(0.35)
    assert p.ret == pytest.approx(10 / 3.5 - 1)
    yes = st.position(_contract(trades, payout=0.0), YES, T0, got, 4.0, {"lookback": 7})
    assert yes.payout == 0.0
    open_ = st.position(_contract(trades), YES, T0, got, 4.0, {})
    assert open_.payout is None and open_.ret is None


def test_recorder_keeps_only_fills_that_bought():
    calls = []

    def fake(contract, side, after, budget, *args, **kwargs):
        calls.append((args, kwargs))
        return Fill(5.0 if side == YES else 0.0, 2.0, 0.0)

    rec = st.Recorder(fake, {"lookback": 7})
    c = _contract([Trade(T0 - timedelta(hours=1), 0.4, 10.0, True)])
    assert rec(c, YES, T0, 3.0, "fee", limit=None).quantity == 5.0
    assert rec(c, NO, T0, 3.0).quantity == 0.0
    assert [p.side for p in rec.found] == [YES]
    assert rec.found[0].budget == 3.0
    assert calls[0] == (("fee",), {"limit": None})


def test_follow_flips_each_order_and_keeps_the_state():
    def step(at, open_, params, state):
        return [Order("a", YES, 0.02), Order("b", NO, 0.02)], "kept"

    orders, state = st.follow(step)(T0, [], {}, None)
    assert [o.side for o in orders] == [NO, YES]
    assert [o.market for o in orders] == ["a", "b"]
    assert state == "kept"
    assert st.no_fee(0.5, 100.0, False) == 0.0


def test_on_stake_and_group():
    won, lost = _pos(cost=40.0, payout=1.0), _pos(cost=60.0, payout=0.0, side=YES)
    assert st.on_stake([won, lost]) == pytest.approx(100 / 100 - 1)
    line = st.group("g", [won, lost])
    assert line["count"] == 2 and line["won"] == 1
    assert line["won_share"] == 0.5
    assert line["price"] == pytest.approx(0.5)
    assert line["excess_wins"] == pytest.approx(1 - 1.0)
    assert st.group("none", []) == {"experiment": "group", "group": "none", "count": 0}


def test_at_least_is_the_poisson_binomial_tail():
    assert st.at_least(0, [0.3, 0.6]) == pytest.approx(1.0)
    assert st.at_least(2, [0.3, 0.6]) == pytest.approx(0.18)
    assert st.at_least(1, [0.3, 0.6]) == pytest.approx(1 - 0.7 * 0.4)
    assert st.at_least(3, [0.5] * 4) == pytest.approx(5 / 16)


def test_bootstrap_of_a_sure_gain_never_falls_to_zero():
    out = st.bootstrap([0.5, 0.5, 0.5], [1.0, 2.0, 3.0], reps=200, seed=1)
    assert out["p05"] == pytest.approx(0.5) and out["p95"] == pytest.approx(0.5)
    assert out["at_or_below_0"] == 0.0
    mixed = st.bootstrap([1.0, -1.0], [1.0, 1.0], reps=400, seed=1)
    assert 0.6 < mixed["at_or_below_0"] < 0.9  # ties at 0 count as at or below
    assert mixed["p05"] == pytest.approx(-1.0) and mixed["p95"] == pytest.approx(1.0)


@pytest.mark.parametrize(
    ("question", "want"),
    [("Will Bitcoin reach $150,000 in March?", ("up", 150_000.0)),
     ("Will Bitcoin dip to $70,000 in June?", ("down", 70_000.0)),
     ("Will Bitcoin hit $1m in 2025?", ("up", 1_000_000.0)),
     ("Will Bitcoin drop to $92.5k in May?", ("down", 92_500.0)),
     ("Will Bitcoin fall to $60K by June 30?", ("down", 60_000.0)),
     ("Bitcoin Up or Down on September 12?", None)],
)  # fmt: skip
def test_parse(question, want):
    assert st.parse(question) == want


def test_with_move():
    # Takers bought yes on an upside strike (the rule bought no) after a rise: with the move.
    assert st.with_move(NO, "up", 0.05)
    assert not st.with_move(NO, "up", -0.05)
    # Takers bought no on an upside strike after a fall: with the move.
    assert st.with_move(YES, "up", -0.05)
    # Takers bought yes on a downside strike after a fall: with the move.
    assert st.with_move(NO, "down", -0.05)
    assert st.with_move(YES, "down", 0.05)


def test_move_reads_the_bar_that_closes_at_the_decision():
    closes = {T0 - timedelta(hours=1): 110.0, T0 - timedelta(days=7, hours=1): 100.0,
              T0: 999.0}  # fmt: skip
    assert st.move(closes, T0, 7) == pytest.approx(math.log(1.1))
    assert st.move(closes, T0, 3) is None
    assert st.move({}, T0, 7) is None


def test_null_draws_with_fixed_sides_and_no_market_twice():
    pool = [("a", 0.4, 1.0), ("b", 0.6, 0.0)]
    fee = st.FEE
    draws = tn.null_draws(pool, [YES, NO], 2, reps=50, seed=3)
    # Each draw holds both markets once. Yes on a wins, and no on b wins.
    a_yes, b_no = 1 / (0.4 + fee(0.4, 1.0, False)) - 1, 1 / (0.4 + fee(0.4, 1.0, False)) - 1
    a_no, b_yes = -1.0, -1.0
    assert set(round(d, 9) for d in draws) <= {round((a_yes + b_no) / 2, 9),
                                               round((a_no + b_yes) / 2, 9)}  # fmt: skip
    random_side = tn.null_draws(pool, None, 1, reps=400, seed=3)
    assert min(random_side) == pytest.approx(-1.0)
    assert max(random_side) > 1.0


def test_at_decision_prices_at_the_last_yes_price():
    fee = st.FEE
    p = st.Position("m", NO, T0, 1.0, 1.0, 0.0, 1.0, 0.9, 600.0, 0.7, 1.0)
    assert tn.at_decision([p]) == pytest.approx(1 / (0.3 + fee(0.3, 1.0, False)) - 1)


def test_summarise():
    line = tn.summarise("n", [0.1 * k for k in range(10)], 0.75)
    assert line["p_value"] == pytest.approx(0.2)
    assert line["size"] == 10 and line["p50"] == pytest.approx(0.5)
    assert len(line["values"]) == 10


def test_paper_trade_lengths():
    out = tn.paper_trade([0.5, -0.5, 1.5, 0.5], 10.0, 1.0)
    need = ((st.Z_ALPHA + st.Z_POWER) * out["sd"] / out["mean"]) ** 2
    assert out["mean"] == pytest.approx(0.5)
    assert out["positions"] == pytest.approx(need)
    assert out["years"] == pytest.approx(need / 10)
    assert out["positions_half"] == pytest.approx(4 * need)
    assert out["sharpe_years"] == pytest.approx(st.SHARPE_YEARS)
    assert out["sharpe_years_half"] == pytest.approx(4 * st.SHARPE_YEARS)


def test_groups_split_by_side_strike_span_move_and_price():
    early = _pos(side=NO, cost=30.0, payout=1.0, decided=T0, market="a")
    late = _pos(side=YES, cost=70.0, payout=0.0, decided=T0 + timedelta(days=120), market="b")
    unsettled = _pos(payout=None, market="c")
    rows = [
        {"market": "a", "direction": "up", "with_move": True},
        {"market": "b", "direction": "down", "with_move": False},
        {"market": "c", "direction": "up", "with_move": None},
    ]
    got = {x["group"]: x for x in st.groups([early, late, unsettled], rows)}
    assert got["all"]["count"] == 2
    assert got["bought no"]["count"] == 1 and got["bought yes"]["count"] == 1
    assert got["upside strike"]["won"] == 1 and got["downside strike"]["won"] == 0
    assert got["before the source's end"]["count"] == 1
    assert got["after the source's end"]["count"] == 1
    assert got["flow with Bitcoin's move"]["won"] == 1
    assert got["flow against Bitcoin's move"]["won"] == 0
    assert got["price 0.15-0.40"]["count"] == 1 and got["price 0.60-0.85"]["count"] == 1
    assert got["without the 4 best"]["count"] == 0


def test_run_line_reads_the_replay():
    class Rep:
        times = (
            "2025-01-01T00:00:00+00:00",
            "2025-07-02T00:00:00+00:00",
            "2026-01-01T00:00:00+00:00",
        )
        returns = (0.01, -0.02, 0.03)
        bills = (0.001, 0.001, 0.001)
        orders, filled, fees, staked = 3, 2, 100.0, 2000.0
        exposures = (0.0, 0.02, 0.04)

    line = st.run_line("r", Rep(), [_pos(cost=40.0, payout=1.0), _pos(payout=None)])
    assert line["settled"] == 1 and line["orders"] == 3 and line["filled"] == 2
    assert line["fees"] == pytest.approx(100 / st.CAPITAL)
    assert line["exposure"] == pytest.approx(0.02)
    assert line["on_stake"] == pytest.approx(100 / 40 - 1)
    assert line["won"] == 1.0
    assert line["max_dd"] == pytest.approx(0.02)
    empty = st.run_line("e", Rep(), [])
    assert empty["on_stake"] is None and empty["won"] is None


def test_eligible_needs_the_window_the_volume_the_band_and_a_payout():
    day = datetime(2025, 3, 2, tzinfo=UTC)
    params = {"days_to_close": 30, "lookback": 7, "min_volume": 500, "low": 0.15, "high": 0.85}

    def contract(market, price, size, payout=1.0, closes=day + timedelta(days=10)):
        trades = (Trade(day - timedelta(hours=5), price, size, True),)
        return Contract(market, "s", day - timedelta(days=1), closes, trades, payout, None)

    contracts = [
        contract("ok", 0.5, 600.0),
        contract("thin", 0.5, 100.0),
        contract("dear", 0.9, 600.0),
        contract("open", 0.5, 600.0, payout=None),
        contract("far", 0.5, 600.0, closes=day + timedelta(days=60)),
    ]
    pool = tn.eligible(contracts, params, day)
    assert pool == [("ok", 0.5, 1.0)]
    assert tn.eligible([contract("late", 0.5, 600.0)], params, day - timedelta(days=1)) == []


def test_position_rows_read_the_strike_the_move_and_the_spot():
    closes = {T0 - timedelta(hours=1): 110.0, T0 - timedelta(days=7, hours=1): 100.0}
    p = _pos(side=NO, cost=50.0, quantity=100.0, payout=1.0, market="m")
    rows = st.position_rows([p], {"m": "Will Bitcoin reach $121,000 in March?"}, closes, 7)
    row = rows[0]
    assert row["direction"] == "up" and row["strike"] == 121_000.0
    assert row["btc"] == 110.0
    assert row["move"] == pytest.approx(math.log(1.1))
    assert row["distance"] == pytest.approx(math.log(121_000 / 110))
    assert row["with_move"] is True  # takers bought yes on a rally
    assert row["fill_share"] == pytest.approx(1.0)
    bare = st.position_rows([p], {}, {}, 7)[0]
    assert bare["direction"] == "" and bare["move"] is None
    assert bare["distance"] is None and bare["with_move"] is None


def test_filled_record_and_curve_lines():
    a, b = _pos(cost=50.0), _pos(cost=30.0)
    b = st.Position("m", NO, T0, 1.0, 30.0, 0.0, 1.0, 0.9, 600.0, 0.5, 60.0)
    assert st.filled([a, b]) == pytest.approx(80 / 110)
    recorded = {
        "verdict": "paper trade",
        "start": "s",
        "end": "e",
        "periods": 3,
        "strategy, net": {"sharpe": 1.0},
        "buy and hold": {},
        "metrics": {},
        "checks": [],
    }
    line = st.record_line(recorded)
    assert line["experiment"] == "record" and line["net"] == {"sharpe": 1.0}

    class Rep:
        times = ("2025-01-01T00:00:00+00:00", "2025-01-02T00:00:00+00:00")
        returns = (0.1, -0.5)
        bills = (0.01, 0.01)

    rows = st.curve_line(Rep())["rows"]
    assert rows == [["2025-01-01", 1.1, 1.01], ["2025-01-02", 0.55, 1.0201]]
