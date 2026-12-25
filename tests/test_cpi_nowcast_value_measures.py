"""Tests of the measures of the paper on ``kalshi-cpi-nowcast-value`` (#2845)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import cpi_nowcast_value_measures as cm  # noqa: E402

from open_familyoffice.betting.contract_fills import FILL_WINDOW, Fill  # noqa: E402
from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade  # noqa: E402
from open_familyoffice.store.store import Bar  # noqa: E402
from open_familyoffice.strategies.kalshi import kalshi_cpi_nowcast_value as rule  # noqa: E402

AT = datetime(2025, 3, 20, tzinfo=UTC)
MARKET = "KXCPI-25MAR-T0.3"
RELEASES = [AT - timedelta(days=20), AT + timedelta(hours=12, minutes=30), AT + timedelta(days=28)]


def _contract(trades=(), payout=None, market=MARKET):
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=10),
                    tuple(trades), payout, None)  # fmt: skip


def _params(value):
    return {SIGNALS: {rule.NOWCAST: [Bar("2025-03-18T00:00:00+00:00", {"value": value})]}}


def _pos(*, side=YES, cost=50.0, quantity=100.0, payout=1.0, fees=0.0, chance=0.8,
         decided=AT, filled=None, release=None):  # fmt: skip
    return cm.Position(MARKET, side, decided, quantity, cost, fees, payout, chance, 0.5, cost,
                       filled, release)  # fmt: skip


def test_noter_keeps_the_rule_orders_and_notes_the_chance_of_each_side():
    c = _contract([Trade(AT - timedelta(hours=1), 0.60, 5, True)])
    noter = cm.Noter(rule.step)
    orders, state = noter(AT, [c], _params(0.49), "kept")
    assert orders == [Order(MARKET, YES, rule.STAKE)] and state == "kept"
    note = noter.notes[(MARKET, YES, AT)]
    assert note.nowcast == 0.49 and note.level == 0.3
    assert note.chance == pytest.approx(0.8413, abs=1e-4)
    noter(AT, [c], _params(0.21))
    assert noter.notes[(MARKET, NO, AT)].chance == pytest.approx(0.8413, abs=1e-4)


def test_noter_reads_the_error_from_the_parameters():
    noter = cm.Noter(lambda *a: ([Order(MARKET, YES, 0.03)], None))
    noter(AT, [], {**_params(0.49), "error": 0.28})
    assert noter.notes[(MARKET, YES, AT)].chance == pytest.approx(0.6915, abs=1e-4)


def test_noter_skips_an_order_that_it_cannot_judge_and_goes_on():
    orders = [Order("ODD", YES, 0.03), Order("KXCPI-25MAR-TX", YES, 0.03),
              Order("KXCPI-24JAN-T0.3", NO, 0.03), Order(MARKET, NO, 0.03)]  # fmt: skip
    noter = cm.Noter(lambda *a: (orders, None))
    assert noter(AT, [], _params(0.1))[0] == orders
    assert list(noter.notes) == [(MARKET, NO, AT)]  # no month, no level, then no nowcast
    empty = cm.Noter(lambda *a: (orders, None))
    empty(AT, [], {})
    assert empty.notes == {}


def test_position_measures():
    p = _pos(cost=50.0, fees=2.0, quantity=100.0, payout=1.0)
    assert p.price == pytest.approx(0.48)
    assert p.unit_cost == pytest.approx(0.50)
    assert p.ret == pytest.approx(1.0)
    assert p.profit == pytest.approx(50.0)
    lost = _pos(payout=0.0)
    assert lost.ret == pytest.approx(-1.0) and lost.profit == pytest.approx(-50.0)
    open_ = _pos(payout=None)
    assert open_.ret is None and open_.profit is None


def test_position_days_and_after_release():
    release = AT + timedelta(days=3, hours=12)
    assert _pos(release=release).days == 3
    assert _pos().days is None
    assert _pos(release=release, filled=release).after_release
    assert not _pos(release=release, filled=release - timedelta(seconds=1)).after_release
    assert not _pos(release=release).after_release
    assert not _pos(filled=release).after_release


def test_next_release_is_strictly_after():
    assert cm.next_release(RELEASES, AT) == RELEASES[1]
    assert cm.next_release(RELEASES, RELEASES[1]) == RELEASES[2]
    assert cm.next_release(RELEASES, RELEASES[2]) is None


def test_recorder_keeps_only_fills_that_bought_with_the_note_and_the_release():
    trades = [Trade(AT - timedelta(hours=2), 0.40, 5, True),
              Trade(AT + timedelta(hours=3), 0.45, 5, True)]  # fmt: skip
    last = AT + timedelta(hours=3)

    def fake(contract, side, after, budget, *args, **kwargs):
        return Fill(10.0 if side == YES else 0.0, 4.6, 0.1, last)

    notes = {(MARKET, YES, AT): cm.Decision(0.49, 0.3, 0.84)}
    rec = cm.Recorder(fake, notes, RELEASES)
    c = _contract(trades, payout=0.0)
    assert rec(c, YES, AT, 5.0, "fee").quantity == 10.0
    assert rec(c, NO, AT, 5.0).quantity == 0.0
    [p] = rec.found
    assert (p.market, p.side, p.decided, p.quantity, p.cost, p.fees) == (MARKET, YES, AT, 10.0,
                                                                         4.6, 0.1)  # fmt: skip
    assert p.payout == 0.0 and p.chance == 0.84 and p.last == 0.40
    assert p.budget == 5.0 and p.filled == last and p.release == RELEASES[1]
    no = cm.Recorder(lambda *a, **k: Fill(1.0, 0.5, 0.0), {}, RELEASES)
    no(c, NO, AT, 1.0)
    no(_contract(trades), NO, AT, 1.0)
    assert no.found[0].payout == 1.0 and no.found[0].chance is None
    assert no.found[0].last == pytest.approx(0.60)
    assert no.found[1].payout is None


def test_until_release_ends_the_window_at_the_next_release():
    seen = []

    def fake(contract, side, after, budget, fee, limit, window, **kwargs):
        seen.append((limit, window, kwargs))
        return Fill(0.0, 0.0, 0.0)

    cut = cm.until_release(fake, RELEASES)
    c = _contract()
    cut(c, YES, AT, 1.0, "fee", None, timedelta(days=1), charged_from=AT)
    assert seen[-1] == (None, timedelta(hours=12, minutes=30), {"charged_from": AT})
    cut(c, YES, AT, 1.0, "fee", 0.4, timedelta(hours=2))
    assert seen[-1][:2] == (0.4, timedelta(hours=2))  # a shorter window stays
    cut(c, YES, AT, 1.0, "fee")
    assert seen[-1][:2] == (None, min(FILL_WINDOW, timedelta(hours=12, minutes=30)))
    cut(c, YES, RELEASES[2], 1.0, "fee", None, timedelta(days=1))
    assert seen[-1][:2] == (None, timedelta(days=1))  # no release after: the replay's window


def test_without_hour_drops_the_trades_of_each_release_hour():
    release = RELEASES[1]
    trades = [Trade(release - timedelta(seconds=1), 0.4, 1, True), Trade(release, 0.1, 1, True),
              Trade(release + timedelta(minutes=59), 0.1, 1, True),
              Trade(release + timedelta(hours=1), 0.5, 1, True)]  # fmt: skip
    seen = []

    def fake(contract, side, after, budget, *args, **kwargs):
        seen.append(([t.price for t in contract.trades], args, kwargs))
        return Fill(0.0, 0.0, 0.0)

    cm.without_hour(fake, RELEASES)(_contract(trades), YES, AT, 1.0, "fee", limit=None)
    assert seen == [([0.4, 0.5], ("fee",), {"limit": None})]


def test_in_hour():
    assert not cm.in_hour(RELEASES[0] - timedelta(seconds=1), RELEASES)
    assert cm.in_hour(RELEASES[0], RELEASES)
    assert not cm.in_hour(RELEASES[0] + cm.HOUR, RELEASES)


def test_calibration_bands_the_chance_and_skips_empty_bands():
    ps = [_pos(chance=0.95, payout=1.0, cost=80.0), _pos(chance=0.91, payout=0.0, cost=70.0),
          _pos(chance=0.6, payout=1.0, cost=40.0), _pos(chance=None)]  # fmt: skip
    lines = cm.calibration(ps)
    assert [(x["low"], x["high"], x["count"]) for x in lines] == [(0.6, 0.7, 1), (0.9, 1.0, 2)]
    top = lines[1]
    assert top["chance"] == pytest.approx(0.93)
    assert top["won_share"] == 0.5 and top["price"] == pytest.approx(0.75)
    assert cm.calibration([_pos(chance=1.0)]) == []  # the top edge is open


def test_described_adds_the_chance_paid_and_profit():
    line = cm.described("g", [_pos(chance=0.8, payout=1.0), _pos(chance=None, payout=0.0)])
    assert line["count"] == 2 and line["chance"] == 0.8
    assert line["paid"] == 100.0 and line["profit"] == pytest.approx(0.0)
    assert cm.described("g", [_pos(chance=None)])["chance"] is None
    assert cm.described("g", []) == {"experiment": "group", "group": "g", "count": 0}


def test_groups_split_by_side_release_days_year_and_best():
    release = AT + timedelta(days=8)
    ps = [_pos(side=YES, payout=1.0, cost=10.0, release=release, filled=release),
          _pos(side=NO, payout=0.0, cost=50.0, release=release, filled=AT),
          _pos(side=NO, payout=1.0, cost=60.0, decided=AT - timedelta(days=400)),
          _pos(payout=None)]  # fmt: skip
    by = {x["group"]: x for x in cm.groups(ps)}
    assert by["all"]["count"] == 3
    assert by["bought yes"]["count"] == 1 and by["bought no"]["count"] == 2
    assert by["filled at or after the release"]["count"] == 1
    assert by["filled before the release"]["count"] == 2
    assert by["days 7-13"]["count"] == 2 and by["days 0-6"]["count"] == 0
    assert by["days 21-30"]["count"] == 0
    assert by["year 2024"]["count"] == 1 and by["year 2025"]["count"] == 2
    assert by["without the 1 best"]["profit"] == pytest.approx(40.0 - 50.0)  # drops +90
    assert by["without the 5 best"]["count"] == 0


def test_at_most_is_the_lower_tail():
    assert cm.at_most(0, [0.5, 0.5]) == pytest.approx(0.25)
    assert cm.at_most(1, [0.5, 0.5]) == pytest.approx(0.75)
    assert cm.at_most(2, [0.5, 0.5]) == pytest.approx(1.0)


def test_wins_line_tests_against_prices_costs_and_chances():
    ps = [_pos(payout=1.0, cost=50.0, fees=0.0, chance=0.9),
          _pos(payout=0.0, cost=50.0, fees=0.0, chance=0.9)]  # fmt: skip
    line = cm.wins_line(ps)
    assert line["won"] == 1 and line["count"] == 2
    assert line["expected_price"] == pytest.approx(1.0)
    assert line["expected_cost"] == pytest.approx(1.0)
    assert line["expected_chance"] == pytest.approx(1.8)
    assert line["p_value_price"] == pytest.approx(0.75)
    assert line["p_value_cost"] == pytest.approx(0.75)
    assert line["p_value_chance"] == pytest.approx(1 - 0.81)


def test_releases_line_sums_each_release():
    r1, r2 = AT, AT + timedelta(days=30)
    ps = [_pos(payout=1.0, cost=50.0, release=r1), _pos(payout=0.0, cost=20.0, release=r1),
          _pos(payout=0.0, cost=10.0, release=r2)]  # fmt: skip
    line = cm.releases_line(ps)
    assert line["count"] == 2 and line["made_money"] == 1
    assert line["mean"] == pytest.approx((30.0 - 10.0) / 2)
    assert line["se"] == pytest.approx(20.0)  # the sd of +30 and -10 is 28.3, over the root of 2
    one = cm.releases_line([_pos(release=r1)])
    assert one["se"] == 0.0 and one["count"] == 1


def test_position_rows_sort_by_decision():
    late = _pos(decided=AT + timedelta(days=1), payout=None)
    rows = cm.position_rows([late, _pos(release=AT + timedelta(days=2))])
    assert [r["decided"] for r in rows] == [AT.isoformat(), late.decided.isoformat()]
    first = rows[0]
    assert first["days"] == 2 and first["profit"] == 50.0 and first["after_release"] is False
    assert set(first) == {
        "decided",
        "market",
        "side",
        "chance",
        "last",
        "price",
        "unit_cost",
        "payout",
        "ret",
        "profit",
        "cost",
        "days",
        "after_release",
    }
    assert rows[1]["profit"] is None


def test_sharpe_se_is_lo_error_in_yearly_units():
    # A daily Sharpe ratio of 0.1 over 400 days: sqrt((1 + 0.005) / 400) a day, times sqrt(365).
    got = cm.sharpe_se(0.1 * 365**0.5, 400, 365.0)
    assert got == pytest.approx((1.005 / 400) ** 0.5 * 365**0.5)
    assert cm.sharpe_se(0.0, 100, 1.0) == pytest.approx(0.1)
