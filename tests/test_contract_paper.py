"""Paper trading of a prediction-market strategy in the hourly tick (#1755)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from open_familyoffice import tick
from open_familyoffice.betting import contract_paper, event_replay
from open_familyoffice.betting.event_replay import NO, YES, Contract, Order, Sell
from open_familyoffice.betting.prediction_series import PAYOUT
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.data.markets import kalshi
from open_familyoffice.site import site
from open_familyoffice.site.tearsheet import PAPER_TITLE
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import (
    LIVE,
    Dataset,
    Holding,
    Portfolio,
    Registry,
    Source,
    Strategy,
    Ticker,
)

T0 = datetime(2024, 1, 1, tzinfo=UTC)
SERIES = Source("kalshi", "KXCPI")
TICK = timedelta(minutes=7)  # the tick runs at minute 7 of each hour

NO_MARKETS = {"kalshi": lambda _url: {"markets": []}}  # the order books' reader, offline (#2648)


def _at(days: float) -> datetime:
    return T0 + timedelta(days=days)


def _strategy(horizon: str = "daily", sid: str = "test-contracts") -> Strategy:
    return Strategy(sid, "Test", "Test contract strategy.", horizon, LIVE, ("KXCPI",), (), {},
                    benchmark="cash")  # fmt: skip


def _registry(*strategies: Strategy, portfolios: Mapping[str, Portfolio] | None = None) -> Registry:
    ds = Dataset("kalshi", "kalshi", "d", "p", "https://example.com", "free", ("daily",), "free",
                 "derived")  # fmt: skip
    ticker = Ticker("KXCPI", "KXCPI", "prediction markets", "Kalshi", True, "USD", (SERIES,))
    return Registry({"kalshi": ds}, {"KXCPI": ticker}, {s.id: s for s in strategies},
                    dict(portfolios or {}))  # fmt: skip


def _trade(day: float, price: float, yes_taker: bool, size: float = 1000.0) -> Bar:
    return Bar(
        (_at(day) + timedelta(hours=1)).isoformat(),
        {kalshi.PRICE: price, kalshi.SIZE: size, kalshi.YES_TAKER: 1.0 if yes_taker else 0.0},
    )


def _record(store: Store) -> None:
    """Market A: opens on day 0, closes on day 10, pays 1 on day 11. B closed before the run."""
    seen = datetime(2025, 1, 1, tzinfo=UTC)
    store.record(SERIES, [Bar(_at(-30).isoformat(), {"OLD": _at(-20).timestamp()}),
                          Bar(_at(0).isoformat(), {"A": _at(10).timestamp()})], seen)  # fmt: skip
    bars = [
        b
        for day in range(10)
        for b in (_trade(day, 0.5 + 0.02 * day, True), _trade(day + 0.5, 0.5 + 0.02 * day, False))
    ]
    store.record(Source("kalshi", "A"), [*bars, Bar(_at(11).isoformat(), {PAYOUT: 1.0})], seen)
    store.record(Source("kalshi", "OLD"), [_trade(-25, 0.5, True)], seen)
    store.record(RISK_FREE, [Bar(_at(-1).isoformat(), {"value": 5.0})], _at(-1))


def _buy(stake: float = 0.1):
    calls: list[tuple[datetime, list[Contract]]] = []

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        calls.append((at, list(open_)))
        return [Order(c.market, YES, stake) for c in open_], state

    step.calls = calls  # type: ignore[attr-defined]
    return step


def test_decision_time_is_the_replays_newest_time_once():
    store_less = _strategy()
    hourly = _strategy("hourly")

    class Fake:
        last: datetime | None = None

        def last_action(self, kind: str, unit: str) -> datetime | None:
            assert kind == "strategies"
            return self.last

    fake: Any = Fake()
    now = _at(3) + timedelta(hours=5) + TICK
    assert contract_paper.decision_time(fake, store_less, now) == _at(3)
    assert contract_paper.decision_time(fake, hourly, now) == _at(3) + timedelta(hours=5)
    fake.last = _at(3)
    assert contract_paper.decision_time(fake, store_less, now) == "not due"
    assert contract_paper.decision_time(fake, hourly, now) == _at(3) + timedelta(hours=5)
    fake.last = _at(3) + timedelta(hours=5)
    assert contract_paper.decision_time(fake, hourly, now) == "not due"
    fake.last = _at(2)
    assert contract_paper.decision_time(fake, store_less, now) == _at(3)


def test_encode_and_decode_round_trip_orders_and_sales():
    order = Order("A", NO, 0.2, limit=0.4, hold=2.0)
    assert contract_paper.encode(order) == {"market": "A", "side": NO, "stake": 0.2,
                                            "limit": 0.4, "hold": 2.0, "until": None}  # fmt: skip
    assert contract_paper.encode(Sell("A")) == {"market": "A", "sell": True}
    until = Order("C", YES, 0.1, until=_at(3))
    assert contract_paper.encode(until)["until"] == _at(3).isoformat()  # JSON, not a datetime
    for o in (order, Order("B", YES, 0.1), until, Sell("A")):
        assert contract_paper.decode(contract_paper.encode(o)) == o
    # A ledger entry from before until existed has no such key.
    assert contract_paper.decode({"market": "B", "side": YES, "stake": 0.1}) == Order("B", YES, 0.1)


def test_orders_step_gives_the_recorded_orders_only_at_their_times():
    ledger = [{"at": _at(1).isoformat(), "orders": [{"market": "A", "sell": True}]},
              {"at": _at(2).isoformat(), "orders": []}]  # fmt: skip
    step = contract_paper.orders_step(ledger)
    assert step(_at(1), [], {}, "s") == ([Sell("A")], "s")
    assert step(_at(2), [], {}, None) == ([], None)
    assert step(_at(3), [], {}, None) == ([], None)


def test_act_records_the_decision_from_known_trades_once(tmp_path: Path):
    store, s = Store(tmp_path), _strategy()
    _record(store)
    reg, step = _registry(s), _buy()
    assert contract_paper.act(reg, store, s, _at(2) + TICK, lambda _s: step) == "acted"
    at, seen = step.calls[0]
    assert at == _at(2)
    assert [c.market for c in seen] == ["A"]  # OLD closed before the decision
    assert all(t.time <= _at(2) for t in seen[0].trades) and seen[0].payout is None
    assert len(seen[0].trades) == 4
    line = store.ledger("strategies", s.id)[0]
    assert line == {"at": _at(2).isoformat(),
                    "orders": [{"market": "A", "side": YES, "stake": 0.1, "limit": None,
                                "hold": None, "until": None}],
                    "returns": []}  # fmt: skip
    assert store.last_action("strategies", s.id) == _at(2)
    assert contract_paper.act(reg, store, s, _at(2) + 2 * TICK, lambda _s: step) == "not due"
    assert len(store.ledger("strategies", s.id)) == 1


def test_act_gives_step_the_signals_known_at_the_decision(tmp_path: Path):
    store = Store(tmp_path)
    _record(store)
    signal = Source("fred", "GDPNOW")
    store.record(signal, [Bar("2024-01-01", {"value": 2.0, "known": _at(1).timestamp()}),
                          Bar("2024-04-01", {"value": 1.0, "known": _at(5).timestamp()})],
                 _at(6))  # fmt: skip
    s = replace(_strategy(), datasets=(signal,))
    reg = _registry(s)
    seen = []

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        seen.append(params[event_replay.SIGNALS])
        return [], state

    assert contract_paper.act(reg, store, s, _at(2) + TICK,
                              lambda got: step if got is s else None) == "acted"  # fmt: skip
    assert [b.values["value"] for b in seen[0][signal]] == [2.0]  # day 5's isn't known yet


def test_act_gives_an_hourly_step_the_hourly_bars_that_have_closed(tmp_path: Path):
    store = Store(tmp_path)
    _record(store)
    btc = Source("coinbase-exchange", "BTC-USD")
    bars = [Bar(_at(1 + h / 24).isoformat(), {"close": float(h)}) for h in range(30)]
    store.record(btc, bars, _at(50), "hourly")
    s = replace(_strategy(), horizon="hourly", datasets=(btc,))
    seen = []

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        seen.append([b.values["close"] for b in params[event_replay.SIGNALS][btc]])
        return [], state

    assert contract_paper.act(_registry(s), store, s, _at(2) + TICK, lambda _s: step) == "acted"
    assert seen == [[float(h) for h in range(24)]]  # the bar that starts at day 2 isn't known


def test_act_sees_a_contract_that_opens_at_the_decision(tmp_path: Path):
    store, s = Store(tmp_path), _strategy()
    _record(store)
    step = _buy()
    assert contract_paper.act(_registry(s), store, s, _at(0) + TICK, lambda _s: step) == "acted"
    assert step.calls[0][0] == _at(0) and [c.market for c in step.calls[0][1]] == ["A"]


def test_act_without_code_or_with_a_failing_step_records_nothing(tmp_path: Path):
    store, s = Store(tmp_path), _strategy()
    _record(store)
    reg = _registry(s)
    assert contract_paper.act(reg, store, s, _at(2) + TICK, lambda _s: None) == "no code"

    def broken(*_args: Any) -> Any:
        raise RuntimeError("boom")

    assert contract_paper.act(reg, store, s, _at(2) + TICK, lambda _s: broken) == (
        "error: RuntimeError: boom"
    )
    assert store.ledger("strategies", s.id) == []
    assert store.last_action("strategies", s.id) is None


def _ticks(store: Store, reg: Registry, s: Strategy, step: Any, days: range) -> None:
    for day in days:
        assert contract_paper.act(reg, store, s, _at(day) + TICK, lambda _s: step) == "acted"


def test_the_ledgers_periods_match_the_backtests_replay_and_settle_at_the_payout(tmp_path: Path):
    store, s = Store(tmp_path), _strategy()
    _record(store)
    reg = _registry(s)
    _ticks(store, reg, s, _buy(), range(1, 15))
    ledger = store.ledger("strategies", s.id)
    assert ledger[0]["returns"] == []  # nothing ends after the first decision yet
    rows = [row for line in ledger for row in line["returns"]]
    times = [row[0] for row in rows]
    assert times == sorted(set(times))  # each period once, in order
    assert times[0] == _at(2).isoformat() and times[-1] == _at(12).isoformat()
    # The backtest's replay of the same step, from the first decision, gives the same periods.
    contracts = event_replay.load(store, [SERIES], _at(14))
    rep = event_replay.replay([c for c in contracts if c.closes > _at(1)], _buy(), {}, _at(14),
                              store.records(RISK_FREE))  # fmt: skip
    expected = [[t, r, b] for t, r, b in zip(rep.times, rep.returns, rep.bills, strict=True)
                if datetime.fromisoformat(t) > _at(1)]  # fmt: skip
    assert [r[0] for r in rows] == [e[0] for e in expected]
    for got, want in zip(rows, expected, strict=True):
        assert got[1] == pytest.approx(want[1]) and got[2] == pytest.approx(want[2])
    # It bought on day 1 at 0.52, and the payout of 1 came on day 11: that day's return jumps.
    by_time = {row[0]: row[1] for row in rows}
    assert by_time[_at(11).isoformat()] > 0.0
    assert rep.filled == 1
    part = contract_paper.part_of(ledger)
    assert part is not None and part.start == _at(2).isoformat()


def test_a_ledger_that_caught_up_records_each_missed_period_once(tmp_path: Path):
    store, s = Store(tmp_path), _strategy()
    _record(store)
    reg = _registry(s)
    _ticks(store, reg, s, _buy(), range(1, 2))
    # The tick didn't run for days, then acted again.
    _ticks(store, reg, s, _buy(), range(6, 8))
    rows = [row[0] for line in store.ledger("strategies", s.id) for row in line["returns"]]
    assert rows == [_at(d).isoformat() for d in range(2, 8)]


def test_periods_with_no_ledger_or_no_contract_are_none():
    s = _strategy()
    assert contract_paper.periods([], [], s, _at(5)) == []
    ledger = [{"at": _at(1).isoformat(), "orders": [], "returns": []}]
    assert contract_paper.periods(ledger, [], s, _at(5)) == []  # the replay has no contract


def test_periods_without_a_bill_rate_give_zero_bills(tmp_path: Path):
    store, s = Store(tmp_path), _strategy()
    _record(store)
    ledger = [{"at": _at(1).isoformat(), "orders": [], "returns": []}]
    rows = contract_paper.periods(ledger, event_replay.load(store, [SERIES], _at(4)), s, _at(4))
    assert [r[0] for r in rows] == [_at(d).isoformat() for d in (2, 3, 4)]
    assert all(r[1] == 0.0 and r[2] == 0.0 for r in rows)


def test_part_of_needs_enough_periods():
    assert contract_paper.part_of([]) is None
    ledger = [
        {"at": _at(1).isoformat(), "orders": [], "returns": []},
        {
            "at": _at(5).isoformat(),
            "orders": [],
            "returns": [[_at(d).isoformat(), 0.01 * d, 0.0001] for d in (2, 3, 4, 5)],
        },
    ]
    part = contract_paper.part_of(ledger)
    assert part is not None
    assert part.start == _at(2).isoformat() and part.end == _at(5).isoformat()
    assert PAPER_TITLE in str(part.equity)


def test_the_tick_acts_a_live_contract_strategy_and_a_portfolio_says_it_cant_hold_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    store, s = Store(tmp_path), _strategy()
    _record(store)
    p = Portfolio("test-pool", "Pool", "d", LIVE, (Holding(s.id, None),), ["KXCPI"])
    reg = _registry(s, replace(s, id="test-prelive", status="prelive"),
                    portfolios={p.id: p})  # fmt: skip
    step = _buy()
    monkeypatch.setattr(event_replay, "step_for", lambda _s: step)
    report = tick.run(reg, store, _at(3) + TICK, fetchers={"kalshi": lambda *a, **k: []},
                      depth=NO_MARKETS)  # fmt: skip
    assert report.actions == {
        "strategies/test-contracts": "acted",
        "portfolios/test-pool": "test-contracts trades contracts, which a paper portfolio "
        "can't hold yet",
    }
    assert store.ledger("strategies", "test-prelive") == []


def test_the_site_shows_a_contract_strategys_paper_part_from_its_ledger(tmp_path: Path):
    store, s = Store(tmp_path), _strategy()
    _record(store)
    reg = _registry(s)
    _ticks(store, reg, s, _buy(), range(1, 8))
    parts = site._tearsheet("strategies", s, tmp_path, tmp_path / "none", reg)
    assert parts["paper"] is not None
    assert parts["paper"].start == _at(2).isoformat()


def test_paper_gives_a_price_strategys_part_from_its_targets(tmp_path: Path):
    from open_familyoffice.costs.costs import VENUES

    store = Store(tmp_path)
    price = replace(_strategy(sid="test-prices"), tickers=("SPY",))
    reg = _registry(price)
    reg.tickers["SPY"] = Ticker("SPY", "SPY", "equities", "NYSE", True, "USD",
                                (Source("yahoo", "SPY"),))  # fmt: skip
    for day, close in ((1, 100.0), (2, 101.0), (3, 102.0), (4, 101.0), (5, 103.0)):
        store.act("strategies", price.id, _at(day), {"SPY": 1.0}, {"SPY": close})
    part = contract_paper.paper(reg, "strategies", price, store, VENUES["ibkr-us-stocks"])
    assert part is not None and part.start == _at(2).isoformat()  # the first return
    # A portfolio's ledger is never read as a contract strategy's.
    assert contract_paper.paper(reg, "portfolios", price, store, VENUES["ibkr-us-stocks"]) is None


def test_part_of_takes_its_ratios_over_the_recorded_bills():
    from open_familyoffice.site.tearsheet import part

    rows = [(_at(d).isoformat(), 0.01 * d, 0.001 * d * d) for d in (2, 3, 4, 5)]
    ledger = [{"at": _at(1).isoformat(), "orders": [], "returns": [list(r) for r in rows]}]
    found = contract_paper.part_of(ledger)
    assert found is not None
    assert found.numbers == part(PAPER_TITLE, rows, (), [b for _, _, b in rows]).numbers
    assert found.numbers != part(PAPER_TITLE, rows).numbers


def test_act_charges_the_fee_of_the_tickers_venue(tmp_path: Path):
    s = _strategy()
    found = []
    for folder, fees in (("kalshi", None), ("poly", "polymarket-sports")):
        store = Store(tmp_path / folder)
        _record(store)
        reg = _registry(s)
        reg.tickers["KXCPI"] = replace(reg.tickers["KXCPI"], fees=fees)
        _ticks(store, reg, s, _buy(), range(1, 5))
        found.append(
            [row[1] for line in store.ledger("strategies", s.id) for row in line["returns"]]
        )
    assert len(found[0]) == len(found[1]) == 3
    assert found[0] != found[1]


def test_the_tick_acts_a_live_contract_strategy_after_a_prelive_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    store, s = Store(tmp_path), _strategy()
    _record(store)
    reg = _registry(replace(s, id="a-prelive", status="prelive"), s)
    monkeypatch.setattr(event_replay, "step_for", lambda _s: _buy())
    report = tick.run(reg, store, _at(3) + TICK, fetchers={"kalshi": lambda *a, **k: []},
                      depth=NO_MARKETS)  # fmt: skip
    assert report.actions == {"strategies/test-contracts": "acted"}


def test_the_site_reads_a_shared_pools_capital_used(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    s = _strategy()
    monkeypatch.setattr(site, "used_by", lambda u, metrics: {"seen": metrics == {}, "unit": u is s})
    parts = site._tearsheet("strategies", s, None, tmp_path / "none", _registry(s))
    assert parts["capital_used"] == {"seen": True, "unit": True}


def test_an_hourly_contract_strategy_pulls_its_series_each_hour_and_decides_on_the_new_trades(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    """Each hourly decision sees the trades up to its hour, as the replay does (#1812)."""
    store, s = Store(tmp_path), _strategy("hourly")
    _record(store)
    pulled: list[datetime] = []

    def fetch(symbol: str, horizon: str, last: str | None, root: Path | None = None) -> list[Bar]:
        """Record a trade in market A half an hour before the tick's hour, as a pull would."""
        assert symbol == SERIES.symbol and horizon == "daily" and root == tmp_path
        trade = Bar((pulled[-1] - timedelta(minutes=30)).isoformat(),
                    {kalshi.PRICE: 0.9, kalshi.SIZE: 1000.0, kalshi.YES_TAKER: 1.0})  # fmt: skip
        Store(root).record(Source("kalshi", "A"), [trade], pulled[-1])
        return []

    step = _buy()
    monkeypatch.setattr(event_replay, "step_for", lambda _s: step)
    for hour in (5, 6):
        at = _at(3) + timedelta(hours=hour)
        pulled.append(at)
        report = tick.run(_registry(s), store, at + TICK, fetchers={"kalshi": fetch},
                          depth=NO_MARKETS)  # fmt: skip
        assert report.pulls == {"kalshi/KXCPI": "ok", "order-books/kalshi": "ok"}
        assert report.actions == {"strategies/test-contracts": "acted"}
    (first, _), (second, seen) = step.calls
    assert (first, second) == (_at(3) + timedelta(hours=5), _at(3) + timedelta(hours=6))
    newest = max(t.time for t in seen[0].trades)
    assert newest == _at(3) + timedelta(hours=5, minutes=30)  # pulled in the same day


def test_an_hourly_strategy_s_periods_replay_at_its_own_step(monkeypatch: pytest.MonkeyPatch):
    seen = []

    def replay(*_args: Any, **kwargs: Any) -> Any:
        seen.append(kwargs)
        raise ValueError("no contract")

    monkeypatch.setattr(event_replay, "replay", replay)
    ledger = [{"at": _at(1).isoformat(), "orders": [], "returns": []}]
    assert contract_paper.periods(ledger, [], _strategy("hourly"), _at(5)) == []
    assert seen == [{"every": timedelta(hours=1)}]


def test_part_of_reads_a_line_with_no_returns_as_no_periods():
    rows = [[_at(d).isoformat(), 0.01 * d, 0.0001] for d in (2, 3, 4, 5)]
    full = contract_paper.part_of([{"returns": rows}])
    assert full is not None
    assert contract_paper.part_of([{"at": _at(1).isoformat()}, {"returns": rows}]) == full
