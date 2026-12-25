"""Paper trading of a climbed pool, from its members' own records (#3485)."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from open_familyoffice import tick
from open_familyoffice.betting import betting, contract_paper, event_replay
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.costs.costs import PAPER_VENUE, VENUES
from open_familyoffice.evaluation.harness import CAPITAL
from open_familyoffice.pooling import paper
from open_familyoffice.pooling.pool_spec import PoolSpec
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import SHARED_POOL, Holding, Portfolio, Registry, Source, Strategy
from tests.test_harness import FREE

START = datetime(2026, 1, 5, 0, 7, tzinfo=UTC)  # the pool's first tick
VIX = Source("fred", "VIXCLS")
UP = {"series": {"dataset": "fred", "symbol": "VIXCLS"}, "test": "change-above",
      "window": 2, "level": 0.0}  # fmt: skip
KINDS = {"bet": "bets", "contract": "contracts", "price": "prices"}


def _day(k: int, hour: int = 0) -> datetime:
    return datetime(2026, 1, k, hour, tzinfo=UTC)


def _pool(spec=None, held=("bet", "contract", "price"), status="live") -> Portfolio:
    return Portfolio("p", "P", "D", status, tuple(Holding(s, None) for s in held),
                     weighting=SHARED_POOL, pool=spec or PoolSpec(3.0))  # fmt: skip


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A registry of one member of each kind, and their ledgers from 2 to 10 January."""
    kind = lambda r, s: KINDS[r.strategies[s.id].id]  # noqa: E731 (it needs the registry)
    monkeypatch.setattr(betting, "is_betting", lambda r, s: kind(r, s) == "bets")
    monkeypatch.setattr(event_replay, "is_contracts", lambda r, s: kind(r, s) == "contracts")
    store = Store(tmp_path)
    for k in range(2, 11):
        end = _day(k).isoformat()
        row = [end, 0.01, 0.0, 0.2 if k % 2 else 0.0]
        store.act_bets("strategies", "bet", _day(k), [], [], [], [row] if k % 2 else
                       [[end, 0.0, 0.0, 0.0]])  # fmt: skip
        store.act_contracts("strategies", "contract", _day(k), [], [[end, 0.002, 0.0, 0.5]])
        store.act("strategies", "price", _day(k), {"SPY": 0.5}, {"SPY": 100.0 * 1.02**k})
    strategies = {s: SimpleNamespace(id=s) for s in KINDS}
    return Registry({}, {}, strategies, {}), store


def _act(world, p, now=None, model=FREE):
    registry, store = world
    return paper.act(registry, store, p, p.pool, now or _day(10, 1), model)


def _rows(store):
    return [row for line in store.ledger("portfolios", "p") for row in line["returns"]]


def test_a_pool_starts_then_records_each_period_of_the_three_kinds_once(world):
    store, p = world[1], _pool()
    assert _act(world, p, START) == "started" and _rows(store) == []
    assert store.last_action("portfolios", "p") == START
    assert _act(world, p) == "acted"
    rows = _rows(store)
    # The period that ends on the 5th began before the start, and so did the 6th's.
    assert [r[0] for r in rows] == [_day(k).isoformat() for k in (7, 8, 9, 10)]
    assert rows[0][1] == pytest.approx(0.01 + 0.002 + 0.01)  # price: half of 2%
    assert rows[1][1] == pytest.approx(0.002 + 0.01)  # no bet on the 8th
    assert [r[3] for r in rows[:2]] == pytest.approx([0.2 + 0.5 + 0.5, 0.5 + 0.5])
    assert _act(world, p) == "nothing new" and _rows(store) == rows
    assert [line["orders"] for line in store.ledger("portfolios", "p")] == [[], []]


def test_a_period_waits_until_every_member_s_record_covers_it(world):
    store, p = world[1], _pool()
    _act(world, p, START)
    for k in (11, 12):
        store.act_contracts("strategies", "contract", _day(k), [],
                            [[_day(k).isoformat(), 0.002, 0.0, 0.5]])  # fmt: skip
    assert _act(world, p) == "acted"
    assert _rows(store)[-1][0] == _day(10).isoformat()
    store.act_bets("strategies", "bet", _day(11), [], [], [], [[_day(11).isoformat(), 0, 0, 0]])
    store.act("strategies", "price", _day(11), {"SPY": 0.5}, {"SPY": 100.0 * 1.02**11})
    assert _act(world, p, _day(11, 1)) == "acted"
    assert len(store.ledger("portfolios", "p")[-1]["returns"]) == 1
    assert _rows(store)[-1][0] == _day(11).isoformat()


def test_the_sizes_and_gates_of_the_spec_apply(world):
    store = world[1]
    bars = [Bar((_day(1) - timedelta(days=20 - k)).isoformat(), {"value": float(-k)})
            for k in range(28)]  # it falls each day, so the gate stays shut  # fmt: skip
    store.record(VIX, bars, _day(10))
    spec = PoolSpec(3.0, {"contract": 2.0}, {"bet": "up", "price": "up"}, {"up": UP})
    p = _pool(spec)
    _act(world, p, START)
    assert _act(world, p) == "acted"
    assert [r[1] for r in _rows(store)] == pytest.approx([0.004] * 4)
    assert [r[3] for r in _rows(store)] == pytest.approx([1.0] * 4)


def test_a_member_with_no_record_or_a_missing_regime_is_said(world):
    registry, store = world
    p = _pool(PoolSpec(1.0, {}, {"bet": "up"}, {"up": UP}))
    _act(world, p, START)
    assert _act(world, p).startswith("error: ValueError: the store has no fred/VIXCLS")
    (store.root / "ledgers" / "strategies" / "price.jsonl").unlink()
    assert _act(world, _pool()) == "price has no paper period yet"
    (store.root / "ledgers" / "strategies" / "bet.jsonl").unlink()
    assert _act(world, _pool()) == "bet has no paper period yet"
    assert len(store.ledger("portfolios", "p")) == 1
    assert registry.portfolios == {}


def test_a_period_from_before_the_capital_was_kept_counts_as_all_of_it():
    found = paper.track([{"returns": [["t1", 0.1, 0.01]]}, {"at": "x"},
                         {"returns": [["t2", 0.2, 0.02, 0.3]]}])  # fmt: skip
    assert found == paper.Track(("t1", "t2"), (0.1, 0.2), (0.01, 0.02), (1.0, 0.3))


def test_a_price_member_earns_the_bill_rate_on_its_idle_cash():
    ledger = [{"at": _day(k).isoformat(), "targets": {}, "prices": {}} for k in (5, 6, 7)]
    bills = [{"seen_at": _day(1).isoformat(), "time": _day(1).isoformat(),
              "values": {"value": 3.65}}]  # fmt: skip
    run = paper.price_track(ledger, FREE, bills)
    assert run.returns == pytest.approx(run.bills) and run.returns[0] > 0
    assert run.exposures == (0.0, 0.0)
    assert run.oracle_caught is True and run.capital == CAPITAL and run.model is FREE
    assert run.run.returns == run.hold.returns == run.returns
    assert run.market.cash and [t.isoformat() for t in run.market.times][-1] == run.times[-1]


def test_the_tick_sends_a_pool_here_and_pulls_its_gates_series(world, monkeypatch):
    registry, store = world
    gated = _pool(PoolSpec(1.0, {}, {"bet": "up"}, {"up": UP}))
    registry.portfolios["p"] = gated
    seen = []
    monkeypatch.setattr(paper, "act", lambda *a: seen.append(a) or "acted")
    assert tick.act_portfolio(registry, store, "p", START) == "acted"
    assert seen == [(registry, store, gated, gated.pool, START, VENUES[PAPER_VENUE])]
    bare = Registry({}, {}, {}, {"p": gated})
    assert tick._active_needs(bare) == {(VIX, "daily"): ["daily"]}
    for other in (replace(gated, status="retired"), replace(gated, pool=None)):
        assert tick._active_needs(Registry({}, {}, {}, {"p": other})) == {}


def test_the_site_shows_the_pool_s_own_periods(world):
    registry, store = world
    p = _pool()
    _act(world, p, START)
    _act(world, p)
    part = contract_paper.paper(registry, "portfolios", p, store, FREE)
    assert part is not None
    assert (part.start, part.end) == (_day(7).isoformat(), _day(10).isoformat())


def test_the_first_period_counts_when_it_starts_at_the_pool_s_start(world):
    p = _pool()
    _act(world, p, _day(7))
    _act(world, p)
    assert [r[0] for r in _rows(world[1])] == [_day(k).isoformat() for k in (8, 9, 10)]


def test_the_calendar_s_first_period_has_no_known_start_so_it_never_counts(world):
    p = _pool()
    _act(world, p, _day(1))
    _act(world, p)
    assert _rows(world[1])[0][0] == _day(3).isoformat()  # the members' first ends on the 2nd


def test_the_evaluation_s_rule_gets_the_cap_the_bills_and_the_costs(world, monkeypatch):
    registry, store = world
    p = replace(_pool(), cap=0.4)
    rate = [Bar(_day(1).isoformat(), {"value": 3.6})]
    store.record(RISK_FREE, rate, _day(1))
    _act(world, p, START)
    seen = {}
    real = paper.weighed

    def spy(*args):
        seen["weighed"] = args
        return real(*args)

    def charges(runs, times):
        seen["charges"] = (runs, times)

    monkeypatch.setattr(paper, "weighed", spy)
    monkeypatch.setattr(paper, "charges", charges)
    assert _act(world, p) == "acted"
    runs, _excess, times, bills, cap, charge, _spec = seen["weighed"]
    assert cap == 0.4 and charge is None and list(runs) == list(KINDS)
    assert seen["charges"] == (runs, times)
    assert bills[1:] == pytest.approx([3.6 / 100 / 360] * (len(times) - 1))
    assert _rows(store)[0][2] == pytest.approx(3.6 / 100 / 360)


def test_a_shut_gate_s_sale_of_a_price_member_pays_its_costs(world, monkeypatch):
    seen = []

    def charges(_runs, _times):
        return lambda sid, _k, moved: seen.append(sid) or 0.01 * moved

    monkeypatch.setattr(paper, "charges", charges)
    inside = {"price": (True, True, True, True, True, False, False, False)}
    monkeypatch.setattr(paper, "labelled", lambda spec, *_a: replace(spec, inside=inside))
    p = _pool(PoolSpec(3.0, {}, {"price": "up"}, {"up": UP}))
    _act(world, p, START)
    assert _act(world, p) == "acted" and set(seen) == {"price"}


def test_a_long_error_of_a_pool_is_cut_to_300_characters(world, monkeypatch):
    def fail(*_args):
        raise ValueError("x" * 400)

    _act(world, _pool(), START)
    monkeypatch.setattr(paper, "periods", fail)
    assert len(_act(world, _pool())) == 300


def test_a_series_that_is_pulled_hourly_only_doesn_t_stop_the_others(world):
    news, rate = Source("gdelt", "SPY"), Source("fred", "DGS10")
    s = Strategy("n", "N", "D", "daily", "live", (), (news, rate), {}, benchmark="cash")
    assert (rate, "daily") in tick._active_needs(Registry({}, {}, {"n": s}, {}))
