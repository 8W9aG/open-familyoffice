"""Tests of the measures of the paper on ``kalshi-gdp-stock-quarter`` (#3170)."""

# Reads data: backtests/kalshi-gdp-stock-prior-quarter.json

from __future__ import annotations

import json
import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import gdp_stock_quarter_measures as gm  # noqa: E402
import gdp_stock_quarter_study as study  # noqa: E402

from open_familyoffice.betting.contract_fills import Fill  # noqa: E402
from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade  # noqa: E402
from open_familyoffice.store.store import Bar  # noqa: E402
from open_familyoffice.strategies.kalshi import kalshi_gdp_stock_quarter as rule  # noqa: E402

CLOSES = datetime(2025, 4, 30, 12, 30, tzinfo=UTC)  # resolves on the quarter from 2025-01-01
IN_QUARTER = datetime(2025, 3, 3, tzinfo=UTC)
AFTER_QUARTER = datetime(2025, 4, 10, tzinfo=UTC)
MARKET = "KXGDP-25APR30-T2.0"


def _contract(trades=(), payout=None, market=MARKET, closes=CLOSES):
    return Contract(market, "KXGDP", closes - timedelta(days=120), closes, tuple(trades),
                    payout, None)  # fmt: skip


def _params(before, inside):
    bars = [Bar("2024-12-31T00:00:00+00:00", {"Close": before}),
            Bar("2025-02-28T00:00:00+00:00", {"Close": inside})]  # fmt: skip
    return {SIGNALS: {rule.SIGNAL: bars}}


def _pos(*, side=YES, cost=50.0, quantity=100.0, payout=1.0, fees=0.0, move=0.06,
         decided=IN_QUARTER, closes=CLOSES, market=MARKET):  # fmt: skip
    return gm.Position(market, side, decided, closes, quantity, cost, fees, payout, move, 0.5,
                       cost)  # fmt: skip


def _quarter(month, day=30, year=2025):
    return datetime(year, month, day, 12, 30, tzinfo=UTC)


def test_noter_keeps_the_rule_orders_and_notes_the_move():
    c = _contract([Trade(IN_QUARTER - timedelta(hours=1), 0.40, 5, True)])
    noter = gm.Noter(rule.step)
    orders, state = noter(IN_QUARTER, [c], _params(100.0, 110.0), "kept")
    assert orders == [Order(MARKET, YES, rule.STAKE)] and state == "kept"
    assert noter.notes[(MARKET, YES, IN_QUARTER)] == pytest.approx(math.log(1.1))


def test_noter_skips_an_order_whose_move_is_unknown():
    noter = gm.Noter(lambda *a: ([Order(MARKET, NO, 0.03)], None))
    assert noter(IN_QUARTER, [_contract()], {})[0] == [Order(MARKET, NO, 0.03)]
    assert noter.notes == {}


def test_opposite_flips_each_side_and_keeps_the_rest():
    orders = [Order("A", YES, 0.03), Order("B", NO, 0.02)]
    flipped = gm.opposite(lambda at, open_, params, state=None: (orders, state))
    got, state = flipped(IN_QUARTER, [], {}, "s")
    assert got == [Order("A", NO, 0.03), Order("B", YES, 0.02)] and state == "s"


def test_position_measures_and_the_quarter():
    p = _pos(cost=50.0, fees=2.0, quantity=100.0, payout=1.0)
    assert p.price == pytest.approx(0.48) and p.unit_cost == pytest.approx(0.50)
    assert p.ret == pytest.approx(1.0) and p.profit == pytest.approx(50.0)
    assert p.quarter == "2025-01-01" and not p.ended
    assert _pos(decided=AFTER_QUARTER).ended
    assert _pos(decided=datetime(2025, 4, 1, tzinfo=UTC)).ended  # the next quarter's first day
    open_ = _pos(payout=None)
    assert open_.ret is None and open_.profit is None


def test_recorder_keeps_only_fills_that_bought_with_the_move():
    trades = [Trade(IN_QUARTER - timedelta(hours=2), 0.40, 5, True)]

    def fake(contract, side, after, budget, *args, **kwargs):
        return Fill(10.0 if side == YES else 0.0, 4.6, 0.1, None)

    rec = gm.Recorder(fake, {(MARKET, YES, IN_QUARTER): 0.07})
    c = _contract(trades, payout=0.0)
    assert rec(c, YES, IN_QUARTER, 5.0, "fee", window=1).quantity == 10.0
    assert rec(c, NO, IN_QUARTER, 5.0).quantity == 0.0
    [p] = rec.found
    assert (p.market, p.side, p.decided, p.closes) == (MARKET, YES, IN_QUARTER, CLOSES)
    assert (p.quantity, p.cost, p.fees, p.budget) == (10.0, 4.6, 0.1, 5.0)
    assert p.payout == 0.0 and p.move == 0.07 and p.last == 0.40
    no = gm.Recorder(lambda *a, **k: Fill(1.0, 0.5, 0.0), {})
    no(c, NO, IN_QUARTER, 1.0)
    no(_contract(trades), NO, IN_QUARTER, 1.0)
    assert no.found[0].payout == 1.0 and no.found[0].move is None
    assert no.found[0].last == pytest.approx(0.60) and no.found[1].payout is None


def test_described_adds_quarters_money_and_profit():
    line = gm.described("g", [_pos(payout=1.0), _pos(payout=0.0, closes=_quarter(7))])
    assert line["count"] == 2 and line["quarters"] == 2
    assert line["paid"] == 100.0 and line["profit"] == pytest.approx(0.0)
    assert gm.described("none", []) == {"experiment": "group", "group": "none", "count": 0}


def test_by_quarter_drops_unsettled_positions_and_orders_quarters():
    late = _pos(closes=_quarter(7), market="B")
    early = _pos(market="A")
    open_ = _pos(payout=None, closes=_quarter(10))
    got = gm.by_quarter([late, open_, early])
    assert list(got) == ["2025-01-01", "2025-04-01"]
    assert got["2025-01-01"] == [early] and got["2025-04-01"] == [late]


def test_groups_split_by_side_timing_year_and_best_quarters():
    q1 = [_pos(side=YES, payout=1.0, cost=40.0), _pos(side=YES, payout=1.0, cost=40.0)]
    q2 = [_pos(side=NO, payout=0.0, closes=_quarter(7), decided=AFTER_QUARTER + timedelta(90))]
    q3 = [_pos(side=NO, payout=1.0, cost=80.0, closes=_quarter(1, 30, 2026),
               decided=datetime(2025, 11, 1, tzinfo=UTC))]  # fmt: skip
    lines = {x["group"]: x for x in gm.groups([*q1, *q2, *q3, _pos(payout=None)])}
    assert lines["all"]["count"] == 4
    assert lines["bought yes"]["count"] == 2 and lines["bought no"]["count"] == 2
    assert lines["quarter ended"]["count"] == 1 and lines["quarter in progress"]["count"] == 3
    assert lines["year 2025"]["count"] == 4  # q3 resolves on the quarter from 2025-10-01
    assert lines["without the 1 best quarters"]["count"] == 2  # q1 made 120, the most
    assert lines["without the 1 best quarters"]["quarters"] == 2
    assert lines["without the 3 best quarters"]["count"] == 0


def test_quarter_rows_sum_each_quarter_and_keep_its_largest_move():
    rows = gm.quarter_rows([_pos(move=0.06, cost=40.0), _pos(move=-0.08, side=NO, payout=0.0),
                            _pos(move=None, closes=_quarter(7))])  # fmt: skip
    first, second = rows
    assert first["quarter"] == "2025-01-01" and first["sides"] == [NO, YES]
    assert first["count"] == 2 and first["won"] == 1 and first["paid"] == 90.0
    assert first["profit"] == pytest.approx(10.0) and first["move"] == -0.08
    assert first["price"] == pytest.approx(0.45)
    assert second["move"] is None


def test_quarters_line_tests_the_quarters_as_units():
    rows = [{"profit": v} for v in (30.0, 10.0, -5.0, 5.0)]
    line = gm.quarters_line(rows)
    assert line["count"] == 4 and line["made_money"] == 3
    assert line["mean"] == pytest.approx(10.0) and line["total"] == pytest.approx(40.0)
    assert line["se"] == pytest.approx(7.3598, abs=1e-4)
    assert line["t"] == pytest.approx(10.0 / 7.3598, abs=1e-4)
    assert line["p_value_sign"] == pytest.approx(5 / 16)
    assert line["top_share"] == pytest.approx(45.0 / 40.0)
    one = gm.quarters_line([{"profit": 0.0}])
    assert one["se"] == 0.0 and one["t"] is None and one["top_share"] is None


def test_calibration_bands_the_price_paid():
    lines = gm.calibration([_pos(cost=20.0), _pos(cost=30.0, payout=0.0), _pos(cost=85.0)])
    assert [(x["low"], x["count"]) for x in lines] == [(0.15, 2), (0.65, 1)]
    assert lines[0]["price"] == pytest.approx(0.25) and lines[0]["won_share"] == 0.5


def test_wins_line_against_the_prices_paid():
    line = gm.wins_line([_pos(cost=50.0), _pos(cost=50.0, payout=0.0)])
    assert line["won"] == 1 and line["count"] == 2
    assert line["expected_price"] == pytest.approx(1.0)
    assert line["p_value_price"] == pytest.approx(0.75)
    assert line["p_value_cost"] == pytest.approx(0.75)


def test_position_rows_in_decision_order():
    rows = gm.position_rows([_pos(decided=AFTER_QUARTER, market="B"), _pos(market="A")])
    assert [r["market"] for r in rows] == ["A", "B"]
    assert rows[1]["ended"] and rows[0]["quarter"] == "2025-01-01"
    assert rows[0]["profit"] == pytest.approx(50.0) and rows[0]["move"] == 0.06


def test_sibling_line_reads_the_family_trial_record():
    line = study.sibling_line()
    rec = json.loads((study.ROOT / "backtests" / f"{study.SIBLING}.json").read_text())
    assert line["unit"] == study.SIBLING and line["verdict"] == rec["verdict"]
    assert line["dsr"] == rec["metrics"]["dsr"]
