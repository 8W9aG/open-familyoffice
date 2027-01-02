"""Tests for the causal replay on Kalshi's event contracts (part of #1496)."""

from __future__ import annotations

import random
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from open_familyoffice import autoeval
from open_familyoffice.betting import event_replay
from open_familyoffice.betting.event_contracts import daily_closes, events_of
from open_familyoffice.betting.event_replay import NO, SIGNALS, YES, Contract, Order, Sell, Trade
from open_familyoffice.betting.prediction_series import PAYOUT
from open_familyoffice.contract_replay.feeds import SignalFeed, with_signals
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.data.markets import kalshi
from open_familyoffice.store.records import KNOWN
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2024, 1, 1, tzinfo=UTC)
NOW = datetime(2024, 4, 1, tzinfo=UTC)


def _at(days: float) -> datetime:
    return T0 + timedelta(days=days)


def _free(_price: float, _quantity: float, _maker: bool) -> float:
    return 0.0


def _flat(price: float, quantity: float, _maker: bool) -> float:
    return 0.01 * quantity  # a cent a contract, so a test can see the fee


def _contract(
    market: str = "M1",
    opened: float = 0.0,
    closes: float = 10.0,
    trades: Sequence[Trade] = (),
    payout: float | None = 1.0,
    settled: float | None = 11.0,
) -> Contract:
    return Contract(
        market, "KXCPI", _at(opened), _at(closes), tuple(trades), payout,
        _at(settled) if settled is not None else None,
    )  # fmt: skip


def _book(day: float, price: float, size: float = 1e6) -> list[Trade]:
    """A taker buy of each side at ``day`` + 1 hour, so either side can fill."""
    t = _at(day) + timedelta(hours=1)
    return [Trade(t, price, size, True), Trade(t + timedelta(minutes=1), price, size, False)]


def _strategy(sid: str = "test-contracts", tickers: tuple[str, ...] = ("KXCPI",)) -> Strategy:
    return Strategy(sid, "Test", "Test contract strategy.", "monthly", "prelive", tickers, (), {},
                    benchmark="cash")  # fmt: skip


def _registry(strategy: Strategy, dataset: str = "kalshi", market: str = "prediction markets"):
    ds = Dataset(dataset, dataset, "d", "p", "https://example.com", "free", ("daily",), "free",
                 "derived")  # fmt: skip
    tickers = {t: Ticker(t, t, market, "Kalshi", True, "USD", (Source(dataset, t),))
               for t in strategy.tickers}  # fmt: skip
    return Registry({dataset: ds}, tickers, {strategy.id: strategy}, {})


def _buy_all(side: str = YES, stake: float = 0.1):
    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order(c.market, side, stake) for c in open_], state

    return step


def test_trade_side_price_and_contract_known_and_last():
    t1, t2 = Trade(_at(1), 0.9, 5, True), Trade(_at(3), 0.8, 5, False)
    assert t1.side_price(YES) == 0.9
    assert t1.side_price(NO) == pytest.approx(0.1)
    c = _contract(trades=[t1, t2])
    seen = c.known(_at(2))
    assert seen.trades == (t1,) and seen.payout is None and seen.settled is None
    assert c.known(_at(3)).trades == (t1, t2)  # a trade at the decision's time is known
    assert c.last(_at(0)) is None
    assert c.last(_at(2)) is t1 and c.last(_at(5)) is t2


def test_is_contracts_and_series_of():
    strat = _strategy()
    assert event_replay.is_contracts(_registry(strat), strat) is True
    assert event_replay.is_contracts(_registry(strat, market="equities"), strat) is False
    empty = _strategy(tickers=())
    assert event_replay.is_contracts(_registry(empty), empty) is False
    assert event_replay.series_of(_registry(strat), strat) == [Source("kalshi", "KXCPI")]
    assert event_replay.series_of(_registry(strat, dataset="polymarket"), strat) == [
        Source("polymarket", "KXCPI")
    ]
    with pytest.raises(ValueError, match="only kalshi and polymarket"):
        event_replay.series_of(_registry(strat, dataset="betfair"), strat)


SIGNAL = Source("fred", "GDPNOW")


def _reading() -> Strategy:
    return replace(_strategy(), datasets=(SIGNAL,))


def test_a_strategys_datasets_are_its_signals_and_are_not_traded(tmp_path: Path):
    strat = _reading()
    assert event_replay.is_contracts(_registry(strat), strat) is True
    assert event_replay.series_of(_registry(strat), strat) == [Source("kalshi", "KXCPI")]
    store = Store(tmp_path)
    assert event_replay.signal_records(store, strat) == {SIGNAL: []}
    assert event_replay.signal_records(store, _strategy()) == {}


def _nowcasts(store: Store) -> None:
    """A nowcast of the quarter from 2024-01-01: 2.0 known on day 5, revised to 3.0 on day 8."""
    seen = datetime(2024, 6, 1, tzinfo=UTC)
    store.record(SIGNAL, [Bar("2024-01-01", {"value": 2.0, KNOWN: _at(5).timestamp()})], seen)
    store.record(SIGNAL, [Bar("2024-01-01", {"value": 3.0, KNOWN: _at(8).timestamp()})],
                 seen + timedelta(days=1))  # fmt: skip


def test_with_signals_gives_each_signal_as_known_at_the_decision(tmp_path: Path):
    store = Store(tmp_path)
    _nowcasts(store)
    records = event_replay.signal_records(store, _reading())
    assert [line["values"]["value"] for line in records[SIGNAL]] == [2.0, 3.0]
    params = {"margin": 1.0}
    assert with_signals(params, {}, _at(6)) is params
    early = with_signals(params, records, _at(4))
    assert early == {"margin": 1.0, SIGNALS: {SIGNAL: []}}
    first = with_signals(params, records, _at(5))[SIGNALS][SIGNAL]
    assert [(b.time, b.values["value"]) for b in first] == [("2024-01-01", 2.0)]
    later = with_signals(params, records, _at(9))[SIGNALS][SIGNAL]
    assert [b.values["value"] for b in later] == [3.0]
    assert params == {"margin": 1.0}  # the spec's own params are not changed


def test_with_signals_applies_the_datasets_back_fill_delay():
    line = {"time": T0.isoformat(), "values": {"value": 1.0}, "seen_at": _at(100).isoformat()}
    # Yahoo's bars are public a day after their time; FRED's need a known time or seen_at.
    yahoo, fred = Source("yahoo-finance", "X"), Source("fred", "X")
    delayed = with_signals({}, {yahoo: [line]}, _at(2))
    assert [b.values for b in delayed[SIGNALS][yahoo]] == [{"value": 1.0}]
    assert with_signals({}, {fred: [line]}, _at(2))[SIGNALS][fred] == []


BTC = Source("coinbase-exchange", "BTC-USD")


def _hourly_reading() -> Strategy:
    return replace(_strategy(), horizon="hourly", datasets=(BTC,))


def _btc(store: Store, hours: int) -> None:
    """Hourly closes 0, 1, ... from day 0, and one daily close of -1, all pulled on day 100."""
    bars = [Bar(_at(h / 24).isoformat(), {"close": float(h)}) for h in range(hours)]
    store.record(BTC, bars, _at(100), "hourly")
    store.record(BTC, [Bar(_at(0).isoformat(), {"close": -1.0})], _at(100))


def test_an_hourly_strategys_signals_are_hourly_bars_known_at_each_hours_end(tmp_path: Path):
    store = Store(tmp_path)
    _btc(store, 60)
    records = event_replay.signal_records(store, _hourly_reading())
    assert len(records[BTC]) == 60
    daily = event_replay.signal_records(store, replace(_hourly_reading(), horizon="daily"))
    assert [line["values"]["close"] for line in daily[BTC]] == [-1.0]
    seen: dict[datetime, list[float]] = {}

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        seen[at] = [b.values["close"] for b in params[SIGNALS][BTC]]
        params[SIGNALS][BTC].clear()  # a step that changes its list can't change a later one
        return [], state

    hour = timedelta(hours=1)
    markets = [_contract(closes=20.0, settled=21.0)]
    event_replay.replay(markets, step, {}, _at(4), fee=_free, every=hour, signals=records)
    assert seen[_at(1)] == [float(h) for h in range(24)]  # the bar that starts now isn't known
    assert seen[_at(1) + hour] == [float(h) for h in range(25)]
    seen.clear()
    # A decision each day reads daily bars, which are known a day after their start.
    event_replay.replay(markets, step, {}, _at(4), fee=_free, signals=daily)
    assert seen[_at(1)] == seen[_at(3)] == [-1.0]
    event_replay.replay(markets, step, {}, _at(4), fee=_free, signals=records)
    assert seen[_at(2)] == [float(h) for h in range(25)]


def test_a_signal_feed_puts_late_lines_in_time_order_and_replaces_revisions():
    def line(time: str, value: float, known: float) -> dict[str, Any]:
        return {"time": time, "values": {"value": value, KNOWN: _at(known).timestamp()},
                "seen_at": _at(50).isoformat()}  # fmt: skip

    lines = [line("2024-03", 3.0, 1), line("2024-01", 1.0, 2), line("2024-02", 2.0, 3),
             line("2024-01", 1.5, 4), line("2024-01", 1.6, 4)]  # fmt: skip
    feed = SignalFeed({SIGNAL: lines})

    def at(day: float) -> list[tuple[str, float]]:
        return [(b.time, b.values["value"]) for b in feed.params({}, _at(day))[SIGNALS][SIGNAL]]

    assert at(0.5) == []
    assert at(1) == [("2024-03", 3.0)]
    assert at(3) == [("2024-01", 1.0), ("2024-02", 2.0), ("2024-03", 3.0)]
    # Two lines of one time became known together: the one written last wins.
    assert at(4) == [("2024-01", 1.6), ("2024-02", 2.0), ("2024-03", 3.0)]


def test_autoeval_waits_for_an_hourly_contract_strategys_hourly_signal(tmp_path: Path):
    strat = _hourly_reading()
    store = Store(tmp_path)
    assert autoeval.missing(_registry(strat), store, strat) == [
        "kalshi/KXCPI", "coinbase-exchange/BTC-USD"]  # fmt: skip
    _record(store)
    store.record(BTC, [Bar(_at(0).isoformat(), {"close": 1.0})], _at(1))
    assert autoeval.missing(_registry(strat), store, strat) == ["coinbase-exchange/BTC-USD"]
    _btc(store, 2)
    assert autoeval.missing(_registry(strat), store, strat) == []


def test_replay_gives_step_the_signals_known_at_each_decision(tmp_path: Path):
    store = Store(tmp_path)
    _nowcasts(store)
    records = event_replay.signal_records(store, _reading())
    seen: dict[datetime, Any] = {}

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        seen[at] = params.get(SIGNALS)
        return [], state

    markets = [_contract(closes=20.0, settled=21.0)]
    event_replay.replay(markets, step, {}, _at(12), fee=_free, signals=records)
    assert seen[_at(4)] == {SIGNAL: []}
    assert [b.values["value"] for b in seen[_at(6)][SIGNAL]] == [2.0]
    assert [b.values["value"] for b in seen[_at(10)][SIGNAL]] == [3.0]
    seen.clear()
    event_replay.replay(markets, step, {}, _at(12), fee=_free)
    assert set(seen.values()) == {None}  # with no signals, step gets the spec's params
    seen.clear()
    event_replay.evaluate(_strategy(), markets, step, _at(12), signals=records)
    assert [b.values["value"] for b in seen[_at(10)][SIGNAL]] == [3.0]


def _record(store: Store) -> None:
    seen = datetime(2024, 6, 1, tzinfo=UTC)
    series = Source("kalshi", "KXCPI")
    store.record(series, [
        Bar(_at(0).isoformat(), {"A": _at(10).timestamp(), "B": _at(12).timestamp()}),
        Bar(_at(200).isoformat(), {"LATE": _at(210).timestamp()}),
    ], seen)  # fmt: skip
    store.record(Source("kalshi", "A"), [
        Bar(_at(0).isoformat(), {"rules": 1.0}),
        Bar(_at(1).isoformat(), {kalshi.PRICE: 0.9, kalshi.SIZE: 10.0, kalshi.YES_TAKER: 1.0}),
        Bar(_at(2).isoformat(), {kalshi.PRICE: 0.8, kalshi.SIZE: 4.0, kalshi.YES_TAKER: 0.0}),
        Bar(_at(11).isoformat(), {PAYOUT: 1.0}),
    ], seen)  # fmt: skip
    store.record(Source("kalshi", "B"), [
        Bar("2024-01-02T00:00:00", {kalshi.PRICE: 0.5, kalshi.SIZE: 1.0, kalshi.YES_TAKER: 1.0}),
        Bar(_at(150).isoformat(), {PAYOUT: 0.0}),
    ], seen)  # fmt: skip


def test_load_reads_membership_trades_and_payouts_up_to_the_end(tmp_path: Path):
    store = Store(tmp_path)
    _record(store)
    found = event_replay.load(store, [Source("kalshi", "KXCPI")], NOW)
    assert [c.market for c in found] == ["A", "B"]  # LATE opens after the end
    a, b = found
    assert a.series == "KXCPI" and a.opened == _at(0) and a.closes == _at(10)
    assert a.trades == (Trade(_at(1), 0.9, 10.0, True), Trade(_at(2), 0.8, 4.0, False))
    assert a.payout == 1.0 and a.settled == _at(11)
    assert b.trades[0].time == _at(1)  # a time with no zone reads as UTC
    assert b.payout is None and b.settled is None  # its payout comes after the end
    # A bar at the end itself is known.
    at_end = event_replay.load(store, [Source("kalshi", "KXCPI")], _at(11))
    assert at_end[0].payout == 1.0
    # An end after every market's open reads all of them.
    assert len(event_replay.load(store, [Source("kalshi", "KXCPI")], _at(300))) == 3


def test_fill_takes_only_later_same_side_taker_trades_within_the_window():
    trades = [
        Trade(_at(1), 0.90, 100, True),  # at the decision: too early
        Trade(_at(1) + timedelta(hours=1), 0.80, 100, False),  # the other side's taker
        Trade(_at(1) + timedelta(hours=2), 0.0, 100, True),  # a zero price can't fill
        Trade(_at(1) + timedelta(hours=3), 0.90, 3, True),
        Trade(_at(1) + timedelta(hours=4), 0.95, 100, True),
        Trade(_at(2) + timedelta(hours=1), 0.50, 100, True),  # after the window
    ]
    c = _contract(trades=trades)
    got = event_replay.fill(c, YES, _at(1), 10.0, _flat)
    # 3 at 0.90, then floor((10 - 2.70) / 0.95) = 7 at 0.95, with a cent a contract.
    assert got.quantity == 10
    assert got.fees == pytest.approx(0.10)
    assert got.cost == pytest.approx(2.70 + 6.65 + 0.10)
    no = event_replay.fill(c, NO, _at(1), 10.0, _free)
    assert no.quantity == 50 and no.cost == pytest.approx(10.0)  # 0.20 a no contract
    assert event_replay.fill(c, YES, _at(1), 0.5, _free).quantity == 0  # can't buy one
    assert event_replay.fill(c, YES, _at(5), 10.0, _free).quantity == 0  # no trade after


def test_fill_stops_at_the_close():
    c = _contract(closes=1.05, trades=[Trade(_at(1) + timedelta(hours=2), 0.5, 10, True)])
    assert event_replay.fill(c, YES, _at(1), 100.0, _free).quantity == 0


def test_leaks_and_position_mark_and_paid():
    c = _contract(trades=[Trade(_at(2), 0.7, 1, True)], payout=0.5)
    assert event_replay._leaks([c.known(_at(3))], _at(3)) is False
    assert event_replay._leaks([c.known(_at(1))], _at(1)) is False
    assert event_replay._leaks([c], _at(3)) is True  # a payout
    assert event_replay._leaks([replace_payout(c)], _at(1)) is True  # a later trade
    p = event_replay._Position(c, NO, 10, 4.0)
    assert p.mark(_at(1)) == 4.0  # no trade yet: its cost
    assert p.mark(_at(2)) == pytest.approx(3.0)  # 10 no contracts at 0.30
    assert p.paid() == pytest.approx(5.0)  # a 50/50 payout
    assert event_replay._Position(c, YES, 10, 4.0).paid() == pytest.approx(5.0)
    lost = _contract(payout=1.0)
    assert event_replay._Position(lost, NO, 10, 4.0).paid() == 0.0


def replace_payout(c: Contract) -> Contract:
    return Contract(c.market, c.series, c.opened, c.closes, c.trades, None, None)


def test_days_run_from_the_first_open_to_the_last_settlement_or_the_end():
    days = event_replay._days([_contract(opened=0.5, settled=5.0)], NOW)
    assert days[0] == _at(1) and days[-1] == _at(6)
    assert event_replay._days([_contract(settled=None, closes=8)], _at(4))[-1] == _at(4)


def test_replay_rejects_no_contracts_and_short_runs():
    with pytest.raises(ValueError, match="no contracts"):
        event_replay.replay([], _buy_all(), {}, NOW)
    with pytest.raises(ValueError, match="at least 2 periods"):
        event_replay.replay([_contract(closes=0.5, settled=0.6)], _buy_all(), {}, NOW)


def test_replay_ties_up_money_until_the_settlement_then_pays_out():
    # Bought at 0.5 on day 1; closes on day 3; a disputed payout of 1 lands on day 8.
    c = _contract(closes=3, settled=8, trades=_book(1, 0.5))
    rep = event_replay.replay([c], _buy_all(stake=0.1), {}, NOW, capital=1000.0, fee=_free)
    assert rep.filled == 1 and rep.orders == 2  # one miss, then a fill
    assert rep.staked == pytest.approx(100.0)
    wealth = 1000.0
    for r in rep.returns:
        wealth *= 1 + r
    assert wealth == pytest.approx(1100.0)  # 200 contracts paid 1 each
    # The position stays in the book until day 8 (settling at day 8 00:00 UTC).
    ends = [datetime.fromisoformat(t) for t in rep.times]
    held = [e for e, x in zip(ends, rep.exposures, strict=True) if x > 0]
    assert held[0] == _at(2) and held[-1] == _at(8)
    assert rep.position_returns == (pytest.approx(1.0),)
    assert rep.oracle_caught is True and rep.bills == ()


def test_replay_fraction_payout_fees_and_ignored_orders():
    c = _contract(closes=3, settled=4, payout=0.5, trades=_book(1, 0.5))

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order("NOT-OPEN", YES, 0.1), Order("M1", "maybe", 0.1),
                Order("M1", NO, 0.1), Order("M1", YES, 0.1)], state  # fmt: skip

    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_flat)
    assert rep.orders == 3  # both sides miss on day zero, then NO fills
    assert rep.filled == 1  # the no order fills; the repeat on the same market doesn't
    assert rep.fees == pytest.approx(2.0)  # 200 contracts at a cent
    assert rep.position_returns == (pytest.approx(100.0 / 102.0 - 1.0),)


def test_replay_skips_an_order_with_no_trade_to_fill_it():
    c = _contract(closes=3, settled=4, trades=[Trade(_at(0.5), 0.5, 10, True)])
    rep = event_replay.replay([c], _buy_all(), {}, NOW, fee=_free)
    assert rep.filled == 0 and set(rep.exposures) == {0.0}


def test_replay_earns_the_bill_rate_on_idle_cash():
    when = _at(-5).isoformat()
    bills = [{"time": when, "seen_at": when, "values": {"value": 3.6}}]
    c = _contract(closes=3, settled=4)
    rep = event_replay.replay([c], _buy_all(), {}, NOW, bills, fee=_free)
    assert rep.bills and rep.returns[0] == pytest.approx(0.036 / 360)
    assert rep.bill_gaps == (0, 0)


def _market(k: int, rng: random.Random) -> Contract:
    price = rng.choice((0.2, 0.4, 0.6, 0.8))
    wins = rng.random() < price  # each price is fair
    trades = _book(3 * k + 1, price)  # an hour after the day's decision
    return _contract(f"M{k}", opened=3 * k, closes=3 * k + 2, trades=trades,
                     payout=1.0 if wins else 0.0, settled=3 * k + 2.5)  # fmt: skip


def test_a_planted_oracle_beats_cash_and_is_caught_and_a_random_rule_does_not():
    rng = random.Random(7)
    markets = [_market(k, rng) for k in range(25)]  # all settle before NOW
    truth = {c.market: c.payout for c in markets}

    def oracle(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order(c.market, YES if c.payout == 1.0 else NO, 0.2) for c in open_], state

    def leak(c: Contract, at: datetime) -> Contract:
        return c  # the whole contract, payout and all

    cheat = event_replay.replay(markets, oracle, {}, NOW, feed=leak)
    assert cheat.oracle_caught is False
    assert sum(cheat.returns) > 0.5

    def coin(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order(c.market, rng.choice((YES, NO)), 0.2) for c in open_], state

    fair = event_replay.replay(markets, coin, {}, NOW)
    assert fair.oracle_caught is True
    assert fair.filled == len(truth)
    assert fair.fees > 0
    # A blind coin flip on fair prices earns 0 before fees, so well under the oracle.
    assert sum(fair.returns) < 0.1 < sum(cheat.returns)


def test_evaluate_judges_against_cash_with_the_replays_reports():
    rng = random.Random(3)
    markets = [_market(k, rng) for k in range(25)]
    ev = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW)
    assert ev.unit == "test-contracts" and ev.series
    assert len(ev.exposures) == len(ev.series) and any(x > 0 for x in ev.exposures)  # #3483
    names = {c.name for c in ev.checks}
    assert {"contract fills", "risk-free rate"} <= names
    assert ev.metrics["contracts bought"].value == 25.0
    assert "return on stake" in ev.metrics
    # A family given as a function of the run gets the run's times.
    seen: list[int] = []

    def family(times, returns, bills):
        seen.append(len(times))
        seen.append(len(bills))

    event_replay.evaluate(_strategy(), markets, _buy_all(), NOW, family=family)
    assert seen and seen[0] > 0
    assert seen[1] == 0  # and its bills: none were given
    # A run that buys nothing reports no return on stake.
    idle = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.0), NOW)
    assert "return on stake" not in idle.metrics


def test_autoeval_finds_missing_series_and_evaluates(tmp_path: Path, monkeypatch):
    strat = _strategy()
    reg = _registry(strat)
    store = Store(tmp_path)
    assert autoeval.missing(reg, store, strat) == ["kalshi/KXCPI"]
    _record(store)
    store.record(RISK_FREE, [Bar(_at(-1).isoformat(), {"value": 4.0})], _at(0))
    assert autoeval.missing(reg, store, strat) == []
    with pytest.raises(ValueError, match="no contract step"):
        autoeval.evaluate_one(reg, store, strat, NOW)
    monkeypatch.setattr(event_replay, "step_for", lambda unit: _buy_all(stake=0.01))
    seen: dict[str, Any] = {}
    real = event_replay.evaluate

    def spy(*args: Any, **kwargs: Any):
        seen.update(kwargs)
        return real(*args, **kwargs)

    monkeypatch.setattr(event_replay, "evaluate", spy)
    given: list[Any] = []
    load, times = event_replay.load, event_replay.event_times
    monkeypatch.setattr(event_replay, "load", lambda *a: given.append(a) or load(*a))
    monkeypatch.setattr(event_replay, "event_times", lambda *a: given.append(a) or times(*a))
    ev = autoeval.evaluate_one(reg, store, strat, NOW)
    assert ev.fingerprint is not None and ev.series
    assert callable(seen["family"])  # the ledger's earlier trials deflate the Sharpe ratio
    assert seen["signals"] == {} and seen["bill_records"] == store.records(RISK_FREE)
    venues = event_replay.venues_of(reg, [strat])
    assert given[0] == (store, reg, [strat])
    assert given[1][3:] == (venues, times(store, reg, [strat]))
    assert ev.at == NOW.isoformat() and ev.trials == 1
    # Another version is the family's second trial, and the same one again replaces it (#3954).
    other = replace(strat, parameters={"note": 1})
    assert [autoeval.evaluate_one(reg, store, other, NOW).trials for _ in range(2)] == [2, 2]


def test_autoeval_reads_a_contract_strategys_signals(tmp_path: Path, monkeypatch):
    strat = _reading()
    reg = _registry(strat)
    store = Store(tmp_path)
    _record(store)
    store.record(RISK_FREE, [Bar(_at(-1).isoformat(), {"value": 4.0})], _at(0))
    assert autoeval.missing(reg, store, strat) == ["fred/GDPNOW"]
    _nowcasts(store)
    assert autoeval.missing(reg, store, strat) == []
    monkeypatch.setattr(event_replay, "step_for", lambda unit: _buy_all(stake=0.01))
    seen: dict[str, Any] = {}
    real = event_replay.evaluate

    def spy(*args: Any, **kwargs: Any):
        seen.update(kwargs)
        return real(*args, **kwargs)

    monkeypatch.setattr(event_replay, "evaluate", spy)
    autoeval.evaluate_one(reg, store, strat, NOW)
    assert seen["signals"] == event_replay.signal_records(store, strat)


def test_step_for_finds_a_modules_step_or_none():
    from open_familyoffice.strategies.football.pricing import football_away_favourites as module
    from open_familyoffice.strategies.kalshi.trading import kalshi_quiet_dip_maker as sub

    assert event_replay.step_for(_strategy("football-away-favourites")) is module.step
    assert event_replay.step_for(_strategy("kalshi-quiet-dip-maker")) is sub.step
    assert event_replay.step_for(_strategy("own")) is None
    assert event_replay.step_for(_strategy("no-such-contract-module")) is None


def test_fill_charges_the_taker_fee():
    makers: list[bool] = []

    def fee(price: float, quantity: float, maker: bool) -> float:
        makers.append(maker)
        return 0.0

    c = _contract(trades=_book(1, 0.5))
    event_replay.fill(c, YES, _at(1), 10.0, fee)
    assert makers == [False]


def test_replay_gives_step_the_days_and_reports_exposure():
    seen: list[datetime] = []

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        seen.append(at)
        return [Order(c.market, YES, 0.1) for c in open_], state

    c = _contract(closes=3, settled=8, trades=_book(1, 0.5))
    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free)
    assert seen[0] == _at(1) and seen[1] == _at(2)
    # Filled at day 1 + 1h (23h of day 1), then held all 24h on day 2.
    assert rep.exposures[0] == pytest.approx(0.1 * 23 / 24)
    assert rep.exposures[1] == pytest.approx(0.1)
    assert rep.active[0] == pytest.approx(23 / 24) and rep.active[1] == pytest.approx(1.0)


def test_evaluate_records_the_bills_start_and_its_own_reports():
    when = _at(-5).isoformat()
    bills = [{"time": when, "seen_at": when, "values": {"value": 3.6}}]
    rng = random.Random(5)
    markets = [_market(k, rng) for k in range(25)]
    ev = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW,
                               bill_records=bills)  # fmt: skip
    assert ev.start == ev.series[0][0]
    assert ev.series[0][2] == pytest.approx(0.036 / 360)  # the benchmark is the bills
    assert 0 < ev.metrics["time in market"].value < 1
    assert ev.metrics["mean gross exposure"].value > 0
    assert "sharpe, excess" in ev.metrics
    assert "capital efficiency" in ev.metrics
    assert "in-market periods" in ev.metrics and ev.metrics["in-market periods"].value > 0
    assert "in-market return" in ev.metrics and ev.metrics["in-market return"].se is not None
    fills = next(c for c in ev.checks if c.name == "contract fills")
    assert fills.passed is True and fills.reason.startswith("25 of ")


def test_evaluate_is_seeded_and_runs_pbo_only_on_a_long_run():
    rng = random.Random(9)
    markets = [_market(k, rng) for k in range(25)]
    first = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW)
    rows = [[0.001 * ((k % 7) - 3) for k in range(len(first.series))]]
    family = (rows, 0.1)
    one = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW, family=family)
    two = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW, family=family)
    assert one.metrics == two.metrics and "pbo" in one.metrics
    short = [_contract(closes=3, settled=4, trades=_book(1, 0.5))]
    days = event_replay.replay(short, _buy_all(), {}, NOW, fee=_free).times
    few = ([[0.0] * len(days)], 0.1)
    brief = event_replay.evaluate(_strategy(), short, _buy_all(), NOW, family=few)
    assert len(days) < 16 and "pbo" not in brief.metrics


def test_fill_budget_counts_only_the_notional_not_the_fees():
    t = _at(1) + timedelta(hours=1)
    c = _contract(trades=[Trade(t, 0.90, 3, True), Trade(t + timedelta(hours=1), 0.73, 100, True)])
    got = event_replay.fill(c, YES, _at(1), 10.0, _flat)
    assert got.quantity == 13  # 3 at 0.90, then (10 - 2.70) / 0.73 = 10 more


def test_replay_returns_zero_once_the_bankroll_is_gone():
    c = _contract(closes=3, settled=4, payout=0.0, trades=_book(1, 0.5))
    rep = event_replay.replay([c], _buy_all(stake=1.0), {}, NOW, capital=1000.0, fee=_free)
    assert rep.returns[-2] == pytest.approx(-1.0) and rep.returns[-1] == 0.0
    assert rep.exposures[-1] == 0.0  # no bankroll, so no exposure


def test_evaluate_runs_pbo_on_exactly_sixteen_periods():
    c = [_contract(closes=3, settled=16, trades=_book(1, 0.5))]
    days = event_replay.replay(c, _buy_all(), {}, NOW, fee=_free).times
    assert len(days) == 16
    family = ([[0.001 * ((k % 5) - 2) for k in range(16)]], 0.1)
    assert "pbo" in event_replay.evaluate(_strategy(), c, _buy_all(), NOW, family=family).metrics


def test_fill_as_a_maker_takes_only_other_side_trades_through_the_limit():
    trades = [
        Trade(_at(1), 0.70, 100, False),  # at the decision: too early
        Trade(_at(1) + timedelta(hours=1), 0.70, 100, True),  # a taker of the same side
        Trade(_at(1) + timedelta(hours=2), 0.80, 100, False),  # at the limit: the queue
        Trade(_at(1) + timedelta(hours=3), 0.85, 100, False),  # above the limit
        Trade(_at(1) + timedelta(hours=4), 0.75, 3, False),  # through the limit
        Trade(_at(1) + timedelta(hours=5), 0.70, 100, False),
        Trade(_at(2) + timedelta(hours=1), 0.50, 100, False),  # after the window
    ]
    c = _contract(trades=trades)
    got = event_replay.fill(c, YES, _at(1), 8.2, _flat, limit=0.80)
    # 3, then floor((8.2 - 2.40) / 0.80) = 7, all at the limit of 0.80, with a cent a contract.
    assert got.quantity == 10
    assert got.cost == pytest.approx(8.0 + 0.10)
    assert event_replay.fill(c, YES, _at(1), 8.0, _free, limit=0.70).quantity == 0
    # A no bid at 0.20 fills against yes takers at a yes price above 0.80.
    no = _contract(trades=[Trade(_at(1) + timedelta(hours=1), 0.80, 100, True),
                           Trade(_at(1) + timedelta(hours=2), 0.85, 100, True),
                           Trade(_at(1) + timedelta(hours=3), 0.85, 100, False)])  # fmt: skip
    got = event_replay.fill(no, NO, _at(1), 4.0, _free, limit=0.20)
    assert got.quantity == 20 and got.cost == pytest.approx(4.0)
    assert event_replay.fill(no, NO, _at(1), 4.0, _free, limit=0.0).quantity == 0  # no price


def test_fill_charges_the_maker_fee_for_a_limit():
    makers: list[bool] = []

    def fee(price: float, quantity: float, maker: bool) -> float:
        makers.append(maker)
        return 0.0

    c = _contract(trades=_book(1, 0.5))
    event_replay.fill(c, YES, _at(1), 10.0, fee, limit=0.6)
    assert makers == [True]


def test_replay_fills_a_limit_order_as_a_maker():
    c = _contract(closes=3, settled=4, trades=[Trade(_at(1) + timedelta(hours=1), 0.4, 10, False)])

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order(x.market, YES, 0.1, 0.5) for x in open_], state

    rep = event_replay.replay([c], step, {}, NOW, capital=100.0, fee=_free)
    assert rep.filled == 1
    assert rep.staked == pytest.approx(5.0)  # the trade's 10 contracts at the limit of 0.5
    assert rep.position_returns == (pytest.approx(1.0),)  # each pays 1 for 0.5
    taker = event_replay.replay([c], _buy_all(), {}, NOW, capital=100.0, fee=_free)
    assert taker.filled == 0  # no taker bought yes


def test_fill_stops_at_the_end_of_the_window_and_can_buy_one_contract():
    c = _contract(trades=[Trade(_at(2), 0.5, 10, True)])  # exactly one window after the decision
    assert event_replay.fill(c, YES, _at(1), 10.0, _free).quantity == 0
    assert event_replay.fill(c, YES, _at(1.5), 0.5, _free).quantity == 1  # the budget for one


def test_replay_passes_the_state_on_and_reports_a_small_bankrolls_exposure():
    states: list[Any] = []

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        states.append(state)
        empty = Order("EMPTY", YES, 0.5)  # no trade fills it, and the next order still runs
        return [empty, *(Order(x.market, YES, 0.5) for x in open_)], len(states)

    c = _contract(closes=3, settled=8, trades=_book(1, 0.5))
    rep = event_replay.replay([c, _contract("EMPTY", closes=3, settled=8)], step, {}, NOW,
                              capital=1.0, fee=_free)  # fmt: skip
    assert states[:3] == [None, 1, 2]
    assert rep.filled == 1 and rep.staked == pytest.approx(0.5)  # one contract at 0.5
    assert rep.exposures[0] == pytest.approx(0.5 * 23 / 24)
    assert rep.exposures[1] == pytest.approx(0.5)


def test_replay_counts_the_periods_before_the_first_bill_rate():
    when = _at(2.5).isoformat()
    bills = [{"time": when, "seen_at": when, "values": {"value": 3.6}}]
    rep = event_replay.replay([_contract(closes=3, settled=4)], _buy_all(), {}, NOW, bills)
    assert rep.bill_gaps == (2, 0)


def test_step_of_is_an_hour_for_an_hourly_strategy_and_a_day_else():
    assert event_replay.step_of("hourly") == timedelta(hours=1)
    assert event_replay.step_of("daily") == event_replay.DAY
    assert event_replay.step_of("monthly") == event_replay.DAY


def test_times_run_each_step_of_a_day_and_stop_at_the_end():
    hour = timedelta(hours=1)
    assert event_replay._times(_at(1), event_replay.DAY, NOW) == [_at(1)]
    times = event_replay._times(_at(1), hour, NOW)
    assert len(times) == 24 and times[0] == _at(1) and times[-1] == _at(1) + 23 * hour
    # The run's end cuts the day, at and after it; the day's start stays.
    assert event_replay._times(_at(1), hour, _at(1) + 2 * hour)[-1] == _at(1) + 2 * hour
    assert event_replay._times(_at(1), hour, _at(1) - hour) == [_at(1)]


def test_fill_window_bounds_the_trades_that_fill():
    hour = timedelta(hours=1)
    late = [Trade(_at(1) + 2 * hour, 0.5, 10, True)]
    c = _contract(trades=late)
    assert event_replay.fill(c, YES, _at(1), 100.0, _free).quantity == 10
    assert event_replay.fill(c, YES, _at(1), 100.0, _free, window=hour).quantity == 0
    assert event_replay.fill(c, YES, _at(1), 100.0, _free, window=2 * hour).quantity == 0
    assert event_replay.fill(c, YES, _at(1), 100.0, _free, window=3 * hour).quantity == 10


def test_an_hourly_replay_decides_each_hour_and_fills_within_the_hour():
    hour = timedelta(hours=1)
    seen: list[datetime] = []

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        seen.append(at)
        return [Order(c.market, YES, 0.1) for c in open_ if at >= _at(1) + 5 * hour], state

    # A taker bought yes at 05:30 on day 1, so only the 05:00 decision fills, within its hour.
    c = _contract(closes=3, settled=4, trades=[Trade(_at(1) + 5.5 * hour, 0.5, 1e6, True)])
    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free, every=hour)
    assert seen[:3] == [_at(1), _at(1) + hour, _at(1) + 2 * hour]
    assert _at(1) + 23 * hour in seen and _at(2) in seen
    assert rep.filled == 1 and rep.staked == pytest.approx(100.0)
    assert rep.times[0] == _at(2).isoformat()  # the returns stay daily
    # A daily replay of the same rule decides at 00:00 only, before 05:00, so it buys nothing.
    daily = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free)
    assert daily.filled == 0


def test_evaluate_steps_by_the_strategys_horizon():
    hour = timedelta(hours=1)
    seen: list[datetime] = []

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        seen.append(at)
        return [], state

    c = _contract(closes=3, settled=4)
    hourly = Strategy("h", "H", "Hourly.", "hourly", "prelive", ("KXCPI",), (), {},
                      benchmark="cash")  # fmt: skip
    event_replay.evaluate(hourly, [c], step, _at(6))
    assert _at(1) + hour in seen
    seen.clear()
    event_replay.evaluate(_strategy(), [c], step, _at(6))
    assert _at(1) + hour not in seen


def test_replay_passes_its_step_to_fill_as_the_window():
    hour = timedelta(hours=1)
    # The only taker trade is at 01:30. The 00:00 decision's day fills it. Its hour doesn't,
    # but the 01:00 decision's hour does.
    c = _contract(closes=3, settled=4, trades=[Trade(_at(1) + 1.5 * hour, 0.5, 1e6, True)])
    first = _buy_all()

    def once(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return first(at, open_, params, state) if at == _at(1) else ([], state)

    assert event_replay.replay([c], once, {}, NOW, fee=_free).filled == 1
    assert event_replay.replay([c], once, {}, NOW, fee=_free, every=hour).filled == 0
    assert event_replay.replay([c], first, {}, NOW, fee=_free, every=hour).filled == 1


def test_fill_stops_at_the_first_trade_that_the_budget_cannot_buy():
    trades = [Trade(_at(1) + timedelta(hours=1), 0.9, 10, True),
              Trade(_at(1) + timedelta(hours=2), 0.5, 10, True)]  # fmt: skip
    assert event_replay.fill(_contract(trades=trades), YES, _at(1), 0.6, _free).quantity == 0


def test_replay_names_the_missing_contracts():
    with pytest.raises(ValueError, match="^no contracts: a contract replay needs at least one$"):
        event_replay.replay([], _buy_all(), {}, NOW)


def test_evaluate_gives_judge_the_runs_case(monkeypatch):
    rng = random.Random(5)
    markets = [_market(k, rng) for k in range(20)]
    cases = []
    real = event_replay.judge
    monkeypatch.setattr(event_replay, "judge", lambda case: cases.append(case) or real(case))
    given = []

    def family(times, returns, bills):
        given.append(returns)

    when = _at(-5).isoformat()
    bills = [{"time": when, "seen_at": when, "values": {"value": 5.0}}]
    ev = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW, seed=7,
                               family=family, bill_records=bills)  # fmt: skip
    case = cases[0]
    rep = event_replay.replay(markets, _buy_all(stake=0.05), {}, NOW, bills)
    assert case.kind == "strategies" and case.at == NOW.isoformat() and case.seed == 7
    assert case.oracle_caught is True
    assert case.bets == rep.filled > 0  # judged on its filled orders, not exposure (#3123)
    assert given == [rep.returns]
    from open_familyoffice.evaluation.harness_checks import after_tax_cash

    excess, gap = after_tax_cash(rep.times, rep.returns, rep.bills, rep.payoffs, "uk",
                                 event_replay.CAPITAL)  # fmt: skip
    assert case.excess_after_tax == pytest.approx(excess)
    assert case.sharpe_gap == pytest.approx(gap)
    from open_familyoffice.bootstrap_blocks.harness_gap import cash_gap_test

    # The monthly test over cash, after tax, with StepM's seed (#3583).
    assert case.times == rep.times
    assert case.gap_test == cash_gap_test(rep.times, rep.returns, rep.bills, rep.payoffs, "uk",
                                          event_replay.CAPITAL, 7)  # fmt: skip
    tax = next(c for c in ev.checks if c.name == "tax")
    assert tax.passed
    assert tax.reason == "after tax under uk, with open positions not sold at the end"


def test_evaluate_with_no_bills_or_family_judges_against_zero(monkeypatch):
    rng = random.Random(5)
    markets = [_market(k, rng) for k in range(20)]
    cases = []
    real = event_replay.judge
    monkeypatch.setattr(event_replay, "judge", lambda case: cases.append(case) or real(case))
    ev = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW, capital=500.0)
    case = cases[0]
    rep = event_replay.replay(markets, _buy_all(stake=0.05), {}, NOW, capital=500.0)
    assert {b for _, _, b in ev.series} == {0.0}  # no bills: the benchmark is 0
    assert case.variance == 0.0 and case.selected == 0
    assert case.seed == 0 and case.block == 5 and case.lags == 5
    assert case.exposure == pytest.approx(statistics.fmean(rep.exposures))
    assert case.end == rep.times[-1] and ev.end == ev.series[-1][0]
    assert list(case.rows[-1]) == list(rep.returns)  # the run's own capital


def test_a_resting_order_with_no_fill_doesnt_stop_the_next_one_from_filling():
    quiet = _contract("A", closes=10.0)  # no trades: it rests to its until
    busy = _contract("B", closes=10.0, trades=_book(3, 0.5))

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        if state:
            return [], state
        return [Order(c.market, YES, 0.1, until=_at(6)) for c in open_], True

    rep = event_replay.replay([quiet, busy], step, {}, _at(12), fee=_free)
    assert rep.orders == 2 and rep.filled == 1


def _bid(day: float, price: float, size: float = 1e6) -> Trade:
    """A taker sale of yes at ``day`` + 1 hour, as a taker buy of no."""
    return Trade(_at(day) + timedelta(hours=1), price, size, False)


def test_sell_takes_only_later_trades_in_which_a_taker_sold_the_side():
    makers = []

    def fee(price: float, quantity: float, maker: bool) -> float:
        makers.append(maker)
        return 0.01 * quantity

    c = _contract(closes=5, trades=[
        Trade(_at(1), 0.9, 10, False),  # at the exit time: not after it
        Trade(_at(1) + timedelta(hours=1), 0.6, 10, True),  # a taker bought yes: no bid
        Trade(_at(1) + timedelta(hours=2), 0.55, 3, False),
        Trade(_at(2), 0.5, 10, False),
        Trade(_at(3), 0.4, 10, False),  # at the end: not before it
    ])  # fmt: skip
    got = event_replay.sell(c, YES, 5, _at(1), _at(3), fee)
    assert got == event_replay.Sale(
        5,
        pytest.approx(0.55 * 3 + 1.0 - 0.05),
        pytest.approx(0.05),
        ((_at(1) + timedelta(hours=2), 3), (_at(2), 2)),
    )
    assert makers == [False, False]
    # A no holder sells to a taker who bought yes, at 1 less the yes price.
    got = event_replay.sell(c, NO, 100, _at(1), _at(3), _free)
    assert got == event_replay.Sale(
        10, pytest.approx(0.4 * 10), 0.0, ((_at(1) + timedelta(hours=1), 10),)
    )
    # The close ends the sale before the end that the caller gave.
    assert event_replay.sell(c, YES, 5, _at(1), _at(9), _free).quantity == 5
    assert event_replay.sell(c, YES, 5, _at(3), _at(9), _free).quantity == 0
    late = _contract(closes=2.5, trades=c.trades)
    assert event_replay.sell(late, YES, 50, _at(1), _at(9), _free).quantity == 13


def test_fill_gives_the_time_of_its_last_fill():
    c = _contract(trades=[Trade(_at(0.2), 0.5, 1, True), Trade(_at(0.7), 0.5, 1, True)])
    assert event_replay.fill(c, YES, _at(0), 10, _free).last == _at(0.7)
    assert event_replay.fill(c, NO, _at(0), 10, _free).last is None


def _wealth(rep: event_replay.Replay, capital: float) -> float:
    for r in rep.returns:
        capital *= 1 + r
    return capital


def test_replay_sells_a_held_order_its_hold_days_after_the_last_fill():
    # Bought 200 at 0.5 on day 1 + 1 hour; the exit opens on day 4 + 1 hour.
    c = _contract(closes=9, settled=10, payout=0.0, trades=[
        *_book(1, 0.5), _bid(4, 0.9, 1000), _bid(5, 0.7, 50), _bid(6, 0.6),
    ])  # fmt: skip

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order(c.market, YES, 0.1, hold=3.0) for c in open_], state

    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free)
    assert rep.sales == 2  # 50 on day 5, then the other 150 on day 6
    assert rep.position_returns == (pytest.approx(0.4), pytest.approx(0.2))
    assert _wealth(rep, 1000.0) == pytest.approx(1000.0 - 100.0 + 35.0 + 90.0)
    ends = [datetime.fromisoformat(t) for t in rep.times]
    held = [e for e, x in zip(ends, rep.exposures, strict=True) if x > 0]
    assert held[-1] == _at(7)  # held 1h into day 6 before selling; nothing held on day 7
    assert rep.active[5] == pytest.approx(1 / 24) and rep.active[6] == 0.0
    assert "2 sales before settlement" in event_replay._reports(rep, 1000.0)[1][1].reason
    assert "under uk" in event_replay._reports(rep, 1000.0)[1][2].reason
    # With no hold, the position waits for its payout of 0.
    rep = event_replay.replay([c], _buy_all(), {}, NOW, capital=1000.0, fee=_flat)
    assert rep.sales == 0 and rep.position_returns == (-1.0,)


def test_replay_sells_on_a_sell_order_and_charges_the_fee():
    c = _contract(closes=9, settled=10, payout=0.0, trades=[*_book(1, 0.5), _bid(3, 0.8)])

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        if at == _at(3):
            return [Sell("NOT-HELD"), Sell(c.market)], state
        return ([Order(c.market, YES, 0.1)] if at < _at(2) else []), state

    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_flat)
    assert rep.orders == 1 and rep.filled == 1 and rep.sales == 1  # a sell isn't a buy order
    # 200 bought at 0.5 with 2.00 of fees; sold at 0.8 less 2.00 of fees.
    assert rep.fees == pytest.approx(4.0)
    assert rep.position_returns == (pytest.approx(158.0 / 102.0 - 1.0),)
    assert _wealth(rep, 1000.0) == pytest.approx(1000.0 - 102.0 + 158.0)


def test_daily_closes_carry_the_last_price_forward_from_the_first_trade():
    c = _contract(trades=[Trade(_at(0) + timedelta(hours=1), 0.4, 1, True),
                          Trade(_at(2) + timedelta(hours=3), 0.6, 1, True)])  # fmt: skip
    at = _at(4) + timedelta(hours=5)
    assert daily_closes(c, at, 10) == [0.4, 0.4, 0.6, 0.6]
    assert daily_closes(c, at, 2) == [0.6, 0.6]
    assert daily_closes(c, _at(0.5), 3) == []


def test_replay_runs_on_exactly_three_days_and_sees_a_contract_from_its_open():
    seen: list[datetime] = []

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        seen.extend(at for c in open_ if c.market == "LATE")
        return [], state

    late = _contract("LATE", opened=2, closes=2.5, settled=None, payout=None)
    rep = event_replay.replay([_contract(closes=1.5, settled=2), late], step, {}, NOW, fee=_free)
    assert len(rep.returns) == 2  # three days: the first decides, two give returns
    assert seen == [_at(2)]  # a contract is open at the time that it opens


def test_replay_sells_each_exiting_position_and_keeps_its_last_contract():
    # M1 has no bid, so its sale waits; M2 sells 199 of its 200 contracts, then 1 settles.
    m1 = _contract("M1", closes=9, settled=10, trades=_book(1, 0.5))
    m2 = _contract("M2", closes=9, settled=10, trades=[*_book(1, 0.5), _bid(3, 0.6, 199)])

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order(c.market, YES, 0.1, hold=1.0) for c in open_], state

    m1 = replace(m1, trades=tuple(t for t in m1.trades if t.yes_taker))
    rep = event_replay.replay([m1, m2], step, {}, NOW, capital=1000.0, fee=_free)
    assert rep.sales == 1 and rep.position_returns[0] == pytest.approx(0.2)
    # M1's 200 and M2's last contract each pay 1 at the settlement.
    assert _wealth(rep, 1000.0) == pytest.approx(1000.0 - 200.0 + 0.6 * 199 + 200.0 + 1.0)


def test_reports_give_the_costs_the_return_on_stake_and_the_bill_check():
    c = _contract(closes=3, settled=4, payout=0.5, trades=_book(1, 0.5))
    when = _at(-5).isoformat()
    bills = [{"time": when, "seen_at": when, "values": {"value": 3.6}}]
    rep = event_replay.replay([c], _buy_all(), {}, NOW, bills, capital=1000.0, fee=_flat)
    metrics, checks = event_replay._reports(rep, 1000.0)
    assert metrics["costs"].value == pytest.approx(2.0 / 1000.0)
    assert metrics["return on stake"].value == pytest.approx(100.0 / 102.0 - 1.0)
    assert metrics["in-market excess over benchmark"].value == pytest.approx(
        metrics["in-market return"].value
    )
    assert checks[0].passed is True
    assert "fees 0.20% of starting capital" in checks[1].reason


def test_a_bankroll_under_one_still_has_returns(tmp_path: Path):
    store = Store(tmp_path)
    store.record(RISK_FREE, [Bar(_at(-1).isoformat(), {"value": 4.0})], _at(0))
    c = _contract(closes=3, settled=4, trades=_book(1, 0.5))
    rep = event_replay.replay([c], _buy_all(stake=0.0), {}, NOW, store.records(RISK_FREE),
                              capital=0.5, fee=_free)  # fmt: skip
    assert rep.returns and all(r > 0 for r in rep.returns)  # idle cash earns the bill rate


def test_a_sale_of_less_than_one_contract_counts():
    # Polymarket's shares are fractional, so a trade can sell half a share.
    t = _at(1) + timedelta(hours=1)
    trades = [Trade(t, 0.5, 0.5, True), Trade(t + timedelta(hours=1), 0.6, 0.5, False)]
    c = _contract(closes=5, settled=6, trades=trades)

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order(o.market, YES, 1.0, hold=0.0) for o in open_], state

    rep = event_replay.replay([c], step, {}, NOW, capital=1.0, fee=_free)
    assert rep.filled == 1 and rep.sales == 1
    assert rep.position_returns == (pytest.approx(0.2),)


HOUR = timedelta(hours=1)


def _once_at(when: datetime, *orders: Order):
    """A step that gives ``orders`` at ``when`` only."""

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return (list(orders) if at == when else []), state

    return step


def _yes(hours: float, size: float = 40, price: float = 0.5) -> Trade:
    return Trade(_at(1) + hours * HOUR, price, size, True)


def test_an_order_with_until_keeps_filling_after_its_first_step_until_that_time():
    # Taker buys of yes at 00:30, 02:00 (on a step boundary), 03:30, 04:00 (at until) and 05:00.
    c = _contract(closes=3, settled=4, trades=[_yes(0.5), _yes(2), _yes(3.5), _yes(4), _yes(5)])
    until = _once_at(_at(1), Order(c.market, YES, 0.1, until=_at(1) + 4 * HOUR))
    rep = event_replay.replay([c], until, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.orders == 1 and rep.filled == 1  # one order, though it filled in three steps
    assert rep.staked == pytest.approx(60.0)  # 3 × 40 at 0.5; the fill stops at until
    # With no until, the order fills only in its first hour.
    once = _once_at(_at(1), Order(c.market, YES, 0.1))
    rep = event_replay.replay([c], once, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.filled == 1 and rep.staked == pytest.approx(20.0)


def test_an_order_with_until_stops_at_the_close_when_that_is_first():
    c = _contract(closes=1 + 3 / 24, settled=4, trades=[_yes(0.5), _yes(2.5), _yes(3.5)])
    step = _once_at(_at(1), Order(c.market, YES, 0.1, until=_at(5)))
    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.staked == pytest.approx(40.0)  # 00:30 and 02:30; the close is at 03:00


def test_an_order_with_until_spends_only_the_budget_left_before_fees():
    # A budget of 100: 150 at 0.5 (75), then 50 of the next 150 (25), then nothing.
    c = _contract(closes=3, settled=4, trades=[_yes(0.5, 150), _yes(2.5, 150), _yes(3.5, 150)])
    step = _once_at(_at(1), Order(c.market, YES, 0.1, until=_at(2)))
    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_flat, every=HOUR)
    assert rep.fees == pytest.approx(2.0)  # a cent on each of 200 contracts
    assert rep.staked == pytest.approx(102.0)
    assert _wealth(rep, 1000.0) == pytest.approx(1000.0 - 102.0 + 200.0)  # each paid 1


def test_a_contract_is_not_open_at_its_close():
    seen: list[tuple[datetime, int]] = []

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        seen.append((at, len(open_)))
        return [], state

    event_replay.replay([_contract(closes=2, settled=4)], step, {}, NOW, fee=_free)
    assert (_at(1), 1) in seen and (_at(2), 0) in seen


def test_an_order_with_until_spends_at_most_the_cash_on_hand():
    # The order with until fixes a budget of 900, but the other order spends 900 first.
    a = _contract("A", closes=3, settled=4, trades=[_yes(0.5, 1e6)])
    b = _contract("B", closes=3, settled=4, trades=[_yes(0.5, 1e6)])
    step = _once_at(_at(1), Order("A", YES, 0.9, until=_at(2)), Order("B", YES, 0.9))
    rep = event_replay.replay([a, b], step, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.filled == 2 and rep.staked == pytest.approx(1000.0)


def test_a_later_order_is_dropped_while_an_order_with_until_is_on_the_book():
    c = _contract(closes=3, settled=4, trades=[_yes(1.5), _yes(2.5), _yes(3.5)])

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        until = _at(1) + 3 * HOUR if at == _at(1) else None
        return [Order(m.market, YES, 0.1, until=until) for m in open_], state

    # The 01:00 order comes before any fill, the 02:00 one after the first fill. Both are
    # dropped, so only the until order fills, at 01:30 and 02:30.
    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.orders == 1
    assert rep.filled == 1 and rep.staked == pytest.approx(40.0)


def test_an_order_with_until_that_ends_unfilled_frees_its_market():
    c = _contract(closes=3, settled=4, trades=[_yes(2.5)])

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        if at == _at(1):
            return [Order(c.market, YES, 0.1, until=_at(1) + HOUR)], state
        return ([Order(c.market, YES, 0.1)] if at == _at(1) + 2 * HOUR else []), state

    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.orders == 2 and rep.filled == 1 and rep.staked == pytest.approx(20.0)


def test_an_order_with_until_and_hold_sells_hold_days_after_its_last_fill():
    c = _contract(closes=9, settled=10, payout=0.0, trades=[
        *_book(1, 0.5, 100), *_book(2, 0.5, 100), _bid(4.5, 0.9, 1000), _bid(5.5, 0.6, 1000),
    ])  # fmt: skip
    step = _once_at(_at(1), Order(c.market, YES, 0.1, hold=3.0, until=_at(3)))
    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free)
    # Bought 100 on day 1 and 100 on day 2, so the exit opens on day 5 and sells at 0.6.
    assert rep.sales == 1 and rep.position_returns == (pytest.approx(0.2),)


def test_add_moves_an_exit_that_has_not_started_and_keeps_one_that_has():
    c = _contract()
    got = event_replay.Fill(10, 5.0, 0.0, _at(2))
    held: dict[str, event_replay._Position] = {}
    event_replay._add(held, Order(c.market, YES, 0.1), c, got, _at(2))
    assert held[c.market].exit is None and held[c.market].quantity == 10
    hold = Order(c.market, YES, 0.1, hold=1.0)
    event_replay._add(held, hold, c, got, _at(2))
    assert held[c.market].exit == _at(3) and held[c.market].cost == pytest.approx(10.0)
    event_replay._add(held, hold, c, replace(got, last=_at(4)), _at(2.5))
    assert held[c.market].exit == _at(5)  # not started at 2.5, so it moves
    event_replay._add(held, hold, c, replace(got, last=_at(6)), _at(5))
    assert held[c.market].exit == _at(5)  # started at 5, so it stays


def _from(start: datetime) -> Callable[[datetime], Any]:
    """``_flat`` at and after ``start``, and no fee before it."""
    return lambda when: _flat if when >= start else (lambda _p, _q, _m: 0.0)


def test_fill_and_sell_charge_each_trade_the_fee_at_its_own_time():
    """A fill window that crosses a venue's start date pays the fee on its later trades only."""
    c = _contract(trades=[Trade(_at(1) + timedelta(hours=1), 0.5, 100, True),
                          Trade(_at(1) + timedelta(hours=3), 0.5, 100, True),
                          _bid(1.2, 0.5, 100), _bid(1.4, 0.5, 100)])  # fmt: skip
    start = _at(1) + timedelta(hours=2)
    got = event_replay.fill(c, YES, _at(1), 1e6, fee_at=_from(start))
    assert got.quantity == 200 and got.fees == pytest.approx(1.0)  # 100 contracts at a cent
    sale = event_replay.sell(c, YES, 200, _at(1), _at(2),
                             fee_at=_from(_at(1) + timedelta(hours=6)))  # fmt: skip
    assert sale.quantity == 200 and sale.fees == pytest.approx(1.0)
    # A trade at the start itself pays the fee.
    at_start = event_replay.sell(c, YES, 200, _at(1), _at(2),
                                 fee_at=_from(_bid(1.4, 0.5).time))  # fmt: skip
    assert at_start.fees == pytest.approx(1.0)
    # Once the sale is done, a later trade is not an order, so it pays no fee for each order.
    done = event_replay.sell(c, YES, 100, _at(1), _at(2), lambda _p, _q, _m: 1.0)
    assert done == event_replay.Sale(
        100, pytest.approx(49.0), pytest.approx(1.0), ((_bid(1.2, 0.5).time, 100),)
    )


def _polymarket(venue: str, opened: datetime) -> Contract:
    first = opened + timedelta(days=1, hours=1)
    trades = [Trade(first, 0.5, 1e6, True), Trade(first + timedelta(minutes=1), 0.5, 1e6, False)]
    return Contract("PM", "BTC", opened, opened + timedelta(days=5), tuple(trades), 1.0,
                    opened + timedelta(days=6), venue)  # fmt: skip


@pytest.mark.parametrize(("venue", "opened", "pays"), [
    ("polymarket-economics", datetime(2026, 3, 4, tzinfo=UTC), False),  # listed before the start
    ("polymarket-economics", datetime(2026, 3, 5, tzinfo=UTC), True),
    ("polymarket-sports", datetime(2026, 3, 27, tzinfo=UTC), False),  # fills on 2026-03-28
    ("polymarket-sports", datetime(2026, 3, 29, tzinfo=UTC), True),  # fills on 2026-03-30
])  # fmt: skip
def test_replay_charges_a_polymarket_fill_only_once_its_venue_began_to_charge(
    venue: str, opened: datetime, pays: bool
):
    c = _polymarket(venue, opened)
    rep = event_replay.replay([c], _buy_all(), {}, opened + timedelta(days=8), capital=1000.0)
    assert rep.filled == 1
    assert (rep.fees > 0) is pays


def test_replay_with_its_own_fee_charges_every_fill_whatever_the_venues_start():
    c = _polymarket("polymarket-economics", datetime(2025, 1, 1, tzinfo=UTC))
    rep = event_replay.replay([c], _buy_all(), {}, datetime(2025, 1, 9, tzinfo=UTC),
                              capital=1000.0, fee=_flat)  # fmt: skip
    assert rep.fees == pytest.approx(2.0)  # 200 contracts at a cent


@pytest.mark.parametrize(("opened", "pays"), [
    (datetime(2026, 3, 4, tzinfo=UTC), False),
    (datetime(2026, 3, 5, tzinfo=UTC), True),
])  # fmt: skip
def test_a_resting_order_and_a_sale_pay_the_fee_only_on_a_market_listed_from_the_start(
    opened: datetime, pays: bool
):
    """A crypto market listed before Polymarket's start pays no fee on any path (#2507)."""
    first = opened + timedelta(days=1, hours=1)
    c = Contract("PM", "BTC", opened, opened + timedelta(days=9), (
        Trade(first, 0.5, 1e6, True), Trade(opened + timedelta(days=4, hours=1), 0.6, 1e6, False),
    ), 1.0, opened + timedelta(days=10), "polymarket-economics")  # fmt: skip

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        if at == opened + timedelta(days=1):
            return [Order(c.market, YES, 0.1, until=opened + timedelta(days=3))], state
        return ([Sell(c.market)] if at == opened + timedelta(days=4) else []), state

    rep = event_replay.replay([c], step, {}, opened + timedelta(days=12), capital=1000.0)
    assert rep.filled == 1 and rep.sales == 1
    assert (rep.fees > 0) is pays


RELEASE = Source("macro-calendar", "release.10")


def test_a_taker_order_does_not_fill_at_or_after_the_first_event_after_it():
    # A taker buy of yes at 01:00, at 12:30 (the release) and at 13:00.
    release = _at(1) + 12.5 * HOUR
    trades = [_yes(1, price=0.38), _yes(12.5, price=0.10), _yes(13, price=0.10)]
    c = replace(_contract(trades=trades), events=(_at(0.5), release, _at(3)))
    got = event_replay.fill(c, YES, _at(1), 1000.0, _free)
    assert got.quantity == 40 and got.last == _at(1) + HOUR  # only the 01:00 trade
    # With no event, the order fills all day, also at the prices after the release.
    assert event_replay.fill(replace(c, events=()), YES, _at(1), 1000.0, _free).quantity == 120
    # A decision after the release fills until the next event.
    assert event_replay.fill(c, YES, release, 1000.0, _free).quantity == 40
    # An event at the decision itself does not cut: only one after it does.
    at_event = replace(c, events=(_at(1),))
    assert event_replay.fill(at_event, YES, _at(1), 1000.0, _free).quantity == 120
    # A maker's order is not cut: its limit stays on the book through the release.
    other = [Trade(_at(1) + 13 * HOUR, 0.10, 40, False)]  # a taker of no, through a 0.5 limit
    maker = replace(_contract(trades=other), events=(release,))
    assert event_replay.fill(maker, YES, _at(1), 1000.0, _free, limit=0.5).quantity == 40


def test_a_taker_order_with_until_leaves_the_book_at_the_first_event():
    # Taker buys of yes at 00:30, 02:00 and 03:30; the release is at 03:00.
    c = replace(_contract(closes=3, settled=4, trades=[_yes(0.5), _yes(2), _yes(3.5)]),
                events=(_at(1) + 3 * HOUR,))  # fmt: skip
    step = _once_at(_at(1), Order(c.market, YES, 0.1, until=_at(1) + 5 * HOUR))
    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.staked == pytest.approx(40.0)  # 00:30 and 02:00, not 03:30
    # An until before the event ends the order first.
    early = _once_at(_at(1), Order(c.market, YES, 0.1, until=_at(1) + 1 * HOUR))
    rep = event_replay.replay([c], early, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.staked == pytest.approx(20.0)  # 00:30 only
    # A maker's order with until rests through the event: each taker of no goes through it.
    nos = [Trade(_at(1) + h * HOUR, 0.4, 40, False) for h in (0.5, 2, 3.5)]
    m = replace(_contract(closes=3, settled=4, trades=nos), events=c.events)
    limit = _once_at(_at(1), Order(m.market, YES, 0.1, limit=0.7, until=_at(1) + 5 * HOUR))
    rep = event_replay.replay([m], limit, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.staked == pytest.approx(84.0)  # 3 × 40 at 0.7


def test_a_taker_order_with_until_does_not_fill_in_a_step_after_the_event():
    """The order leaves the book at the event, so a trade a whole step later can't fill it."""
    c = replace(_contract(closes=3, settled=4, trades=[_yes(0.5), _yes(4.5)]),
                events=(_at(1) + 3 * HOUR,))  # fmt: skip
    step = _once_at(_at(1), Order(c.market, YES, 0.1, until=_at(1) + 6 * HOUR))
    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free, every=HOUR)
    assert rep.staked == pytest.approx(20.0)  # 00:30 only, not 04:30


def test_a_sale_does_not_sell_at_or_after_the_first_event_after_it():
    # Taker sales of yes (taker buys of no) at 01:00, at 12:30 (the release) and at 13:00.
    release = _at(1) + 12.5 * HOUR
    bids = [Trade(_at(1) + h * HOUR, 0.6, 10, False) for h in (1, 12.5, 13)]
    c = replace(_contract(trades=bids), events=(_at(0.5), release, _at(3)))
    assert event_replay.sell(c, YES, 30, _at(1), _at(2), _free).quantity == 10  # 01:00 only
    # With no event, the sale sells all day, also at the prices after the release.
    assert event_replay.sell(replace(c, events=()), YES, 30, _at(1), _at(2), _free).quantity == 30
    # A sale that starts at the release sells after it (13:00), until the next event.
    assert event_replay.sell(c, YES, 30, release, _at(2), _free).quantity == 10


def test_a_replay_sale_through_an_event_sells_the_rest_at_the_next_step():
    # Bought 200 at 0.5 on day 1; a Sell on day 3; the release is at 12:00 on day 3.
    release = _at(3) + 12 * HOUR
    c = replace(_contract(closes=9, settled=10, payout=0.0, trades=[
        *_book(1, 0.5), _bid(3, 0.8, 50), Trade(release + HOUR, 0.2, 1e6, False), _bid(4, 0.6),
    ]), events=(release,))  # fmt: skip

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        if at == _at(3):
            return [Sell(c.market)], state
        return ([Order(c.market, YES, 0.1)] if at < _at(2) else []), state

    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0, fee=_free)
    # 50 at 0.8 before the release; the other 150 at 0.6 on day 4, not at 0.2 after it.
    assert rep.sales == 2
    assert rep.position_returns == (pytest.approx(0.6), pytest.approx(0.2))


def _events_registry() -> Registry:
    strategy = _strategy()
    reg = _registry(strategy)
    kx = replace(reg.tickers["KXCPI"], events="CPI-RELEASE")
    cpi = Ticker("CPI-RELEASE", "CPI", "economic", "BLS", False, "USD", (RELEASE,),
                 tradable=False)  # fmt: skip
    return replace(reg, tickers={"KXCPI": kx, "CPI-RELEASE": cpi})


def test_events_of_and_event_times_read_each_series_scheduled_events(tmp_path: Path):
    reg = _events_registry()
    strategy = reg.strategies["test-contracts"]
    series = Source("kalshi", "KXCPI")
    assert events_of(reg, [strategy]) == {series: RELEASE}
    plain = _registry(strategy)  # its ticker names no events
    assert events_of(plain, [strategy]) == {}
    assert event_replay.event_times(Store(tmp_path), plain, [strategy]) == {}
    store = Store(tmp_path)
    with pytest.raises(ValueError, match="no bars .* macro-calendar/release.10$"):
        event_replay.event_times(store, reg, [strategy])
    store.record(RELEASE, [
        Bar(_at(2).isoformat(), {"released": 1.0}),
        Bar(_at(3).isoformat(), {"scheduled": 0.0, "statement": 1.0}),  # not on the calendar
        Bar(_at(4).isoformat(), {"scheduled": 1.0, "statement": 1.0}),
    ], datetime(2024, 6, 1, tzinfo=UTC))  # fmt: skip
    times = event_replay.event_times(store, reg, [strategy])
    assert times == {series: (_at(2), _at(4))}
    _record(store)
    a = event_replay.load(store, [series], NOW, events=times)[0]
    assert a.events == (_at(2), _at(4))
    assert a.cut(_at(1), _at(9)) == _at(2) and a.cut(_at(2), _at(9)) == _at(4)
    assert a.cut(_at(1), _at(1.5)) == _at(1.5)  # the end comes before the event
    assert a.cut(_at(4), _at(9)) == _at(9)  # no event after the decision
    assert event_replay.load(store, [series], NOW)[0].events == ()


def test_replay_records_payoffs_for_settlements_and_sales_and_leaves_open_untaxed():
    from open_familyoffice.costs.matching import PREDICTION, Payoff

    # Settlement: buy 100 at 0.50 + $1 fee ($51 cost), settle at 1.0 ($100) -> +$49 payoff.
    settled = _contract("S", closes=3, settled=4, payout=1.0, trades=_book(1, 0.5))
    # Open at evaluation time: settles after `at`, so never closed and produces no payoff.
    still_open = _contract("O", closes=20, settled=25, payout=1.0, trades=_book(1, 0.5))
    rep = event_replay.replay([settled, still_open], _buy_all(stake=0.05), {}, _at(10),
                              capital=1000.0, fee=_flat)  # fmt: skip
    assert rep.payoffs == (Payoff(_at(4).date(), pytest.approx(49.0), PREDICTION),)

    # Partial + full sale before settlement, with entry and exit fees included.
    # Buy 200 at 0.50 + $2 fee = $102 cost ($0.51/contract).
    # Sell 50 on day 5 at 0.70 - $0.50 fee = $34.50 proceeds, cost $25.50 -> +$9.00.
    # Sell 150 on day 6 at 0.60 - $1.50 fee = $88.50 proceeds, cost $76.50 -> +$12.00.
    sold = _contract("X", closes=9, settled=10, payout=0.0, trades=[
        *_book(1, 0.5), _bid(5, 0.7, 50), _bid(6, 0.6, 1000),
    ])  # fmt: skip

    def hold_step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order(c.market, YES, 0.1, hold=3.0) for c in open_], state

    sold_rep = event_replay.replay([sold], hold_step, {}, NOW, capital=1000.0, fee=_flat)
    assert sold_rep.payoffs == (
        Payoff(_at(5).date(), pytest.approx(9.0), PREDICTION),
        Payoff(_at(6).date(), pytest.approx(12.0), PREDICTION),
    )

    # A sale on the final day (after the last recorded period) is not in returns, so no payoff.
    late = _contract("L", closes=10, settled=12, payout=0.0, trades=[*_book(1, 0.5), _bid(5, 0.8)])

    def sell_on_last(
        at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any
    ):
        if at == _at(1):
            return [Order(c.market, YES, 0.1) for c in open_], state
        if at == _at(5):
            return [Sell("L")], state
        return [], state

    cutoff = event_replay.replay([late], sell_on_last, {}, _at(5) + timedelta(hours=12),
                                 capital=1000.0, fee=_free)  # fmt: skip
    assert cutoff.sales == 1 and cutoff.payoffs == ()
    # A sale on the penultimate day (the last recorded period) IS in returns, so it pays off.
    penult = event_replay.replay([late], sell_on_last, {}, _at(6) + timedelta(hours=12),
                                 capital=1000.0, fee=_free)  # fmt: skip
    assert penult.sales == 1 and len(penult.payoffs) == 1


def test_evaluate_applies_tax_to_excess_and_sharpe_gap_by_regime():
    # Winning trades yielding ~$20,000 net gain in one year (above the UK GBP 3,000 exemption).
    markets = [
        _contract(
            f"W{k}",
            opened=2 * k,
            closes=2 * k + 2,
            settled=2 * k + 3,
            payout=1.0,
            trades=_book(2 * k + 1, 0.5),
        )
        for k in range(4)
    ]
    ae = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW, regime="ae")
    uk = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW, regime="uk")
    us = event_replay.evaluate(_strategy(), markets, _buy_all(stake=0.05), NOW, regime="us")
    assert ae.metrics["excess after tax"].value > uk.metrics["excess after tax"].value
    assert uk.metrics["excess after tax"].value > us.metrics["excess after tax"].value
    assert ae.metrics["sharpe gap after tax"].value > uk.metrics["sharpe gap after tax"].value
    assert uk.metrics["sharpe gap after tax"].value > us.metrics["sharpe gap after tax"].value
    assert next(c for c in us.checks if c.name == "tax").reason == (
        "after tax under us, with open positions not sold at the end"
    )

    # Under US tax, gambling losses deduct up to 90% of winnings.
    # A small pre-tax gain can turn negative and fail the check.
    pair = [
        _contract("WIN", opened=0, closes=3, settled=4, payout=1.0, trades=_book(1, 0.48)),
        _contract("LOSS", opened=0, closes=3, settled=4, payout=0.0, trades=_book(1, 0.50)),
    ]
    ae_pair = event_replay.evaluate(_strategy(), pair, _buy_all(stake=0.25), NOW, regime="ae")
    us_pair = event_replay.evaluate(_strategy(), pair, _buy_all(stake=0.25), NOW, regime="us")
    assert ae_pair.metrics["sharpe gap after tax"].value > 0
    assert us_pair.metrics["sharpe gap after tax"].value < 0
    # Days in one month are too few for the monthly test, so the check fails both (#3583).
    for pair_run in (ae_pair, us_pair):
        check = next(c for c in pair_run.checks if c.name == "excess after costs and tax")
        assert check.passed is False and "over 1 month(s)" in check.reason
        assert pair_run.metrics["monthly sharpe gap p-value"].value == 1.0
    # Passing a leaky feed causes the planted look-ahead oracle check to fail.
    leaky = event_replay.evaluate(_strategy(), pair, _buy_all(stake=0.1), NOW, feed=lambda c, _t: c)
    assert next(c for c in leaky.checks if c.name == "look-ahead oracle").passed is False


def test_autoeval_forwards_regime_to_contract_evaluate(tmp_path: Path, monkeypatch):
    strat = _strategy()
    reg = _registry(strat)
    store = Store(tmp_path)
    _record(store)
    store.record(RISK_FREE, [Bar(_at(-1).isoformat(), {"value": 4.0})], _at(0))
    monkeypatch.setattr(event_replay, "step_for", lambda unit: _buy_all(stake=0.01))
    ev = autoeval.evaluate_one(reg, store, strat, NOW, regime="nz")
    tax = next(c for c in ev.checks if c.name == "tax")
    assert tax.passed and "under nz" in tax.reason


def test_tax_shares_edge_cases_ruin_and_early_tax_year():
    from datetime import date

    from open_familyoffice.evaluation.harness_checks import tax_shares

    times = ["2025-05-01T00:00:00+00:00", "2025-05-02T00:00:00+00:00"]
    # A tax year earlier than any period comes off period 0; a ruined period adds 0.
    shares = tax_shares(times, [0.0, -1.0], {date(2024, 4, 6): 100.0, date(2025, 4, 6): 500.0},
                        "uk", 1000.0)  # fmt: skip
    assert shares == [pytest.approx(0.1), 0.0]


def test_tax_shares_take_at_most_the_equity_left():
    """A tax over the equity left takes all of it, so the return after tax is -1 (#2810)."""
    from datetime import date

    from open_familyoffice.evaluation.harness_checks import tax_shares

    times = ["2025-05-01T00:00:00+00:00", "2025-05-02T00:00:00+00:00",
             "2025-05-03T00:00:00+00:00"]  # fmt: skip
    # The equity falls from 1000 to 20 by the last period, which pays the year's tax of 50.
    # Uncapped, the share is 50 / 20 = 2.5, and the return after tax is -0.6 - 2.5 = -3.1.
    returns = [0.0, -0.95, -0.6]
    shares = tax_shares(times, returns, {date(2025, 4, 6): 50.0}, "uk", 1000.0)
    assert shares == [0.0, 0.0, pytest.approx(0.4)]
    assert returns[2] - shares[2] == pytest.approx(-1.0)
    # Two tax years that come off one period are capped on their total. Each alone is
    # 1200 / 1500 = 0.8, under the cap of 1.5. Both are 1.6, over the cap.
    two = tax_shares(times[:1], [0.5], {date(2024, 4, 6): 1200.0, date(2025, 4, 6): 1200.0},
                     "uk", 1000.0)  # fmt: skip
    assert two == [pytest.approx(1.5)]
    # A share under the cap is not changed: 5 / 20 = 0.25, under 1 - 0.6 = 0.4.
    assert tax_shares(times, returns, {date(2025, 4, 6): 5.0}, "uk", 1000.0)[2] == (
        pytest.approx(0.25)
    )
    # A levered period that lost more than its equity has none left: the tax adds 0.
    assert tax_shares(times[:1], [-1.5], {date(2025, 4, 6): 15.0}, "uk", 1000.0) == [0.0]


def test_a_ruinous_tax_keeps_the_mean_excess_bounded():
    """A ruined run's mean excess after tax is at least -1 plus its gap before tax (#2810)."""
    from datetime import date

    from open_familyoffice.costs.tax import PREDICTION, Payoff
    from open_familyoffice.evaluation.harness_checks import after_tax_cash

    times = [f"2025-05-0{d}T00:00:00+00:00" for d in range(1, 5)]
    returns = [0.0, -0.9, -0.9, 0.0]  # 1000 to 10 by the end
    # A large gain, taxed at 24%, of which only 10 of equity is left to pay it.
    payoffs = [Payoff(date(2025, 5, 1), 100_000.0, PREDICTION)]
    excess, _ = after_tax_cash(times, returns, [], payoffs, "uk", 1000.0)
    assert excess == pytest.approx((0.0 - 0.9 - 0.9 - 1.0) / 4)


def test_day_exposure_helpers_handle_intraday_overlap_clamping_and_edge_cases():
    from open_familyoffice.betting.contract_fills import day_exposure, fill_events, sale_events

    d0, d1 = _at(1), _at(2)
    h = timedelta(hours=1)
    # Zero/negative span, 1-second span, and empty book edge cases.
    assert day_exposure(d0, d0, 100.0, 1, [], 1000.0) == (0.0, 0.0)
    assert day_exposure(d1, d0, 100.0, 1, [], 1000.0) == (0.0, 0.0)
    assert day_exposure(d0, d0 + timedelta(seconds=1), 100.0, 1, [], 1000.0) == (
        pytest.approx(0.1),
        pytest.approx(1.0),
    )
    assert day_exposure(d0, d1, 0.0, 0, [], 1000.0) == (0.0, 0.0)
    assert day_exposure(d0, d1, 200.0, 1, [], 1000.0) == (pytest.approx(0.2), pytest.approx(1.0))
    # Zero equity still tracks wall-clock active time, with 0 exposure.
    assert day_exposure(d0, d1, 200.0, 1, [], 0.0) == (0.0, pytest.approx(1.0))

    # Overlapping positions: A [00:00, 16:00] $100, B [08:00, 20:00] $100 -> union 20h, sum 2800$.h
    events = [(d0 + 8 * h, 100.0, 1), (d0 + 16 * h, -100.0, -1), (d0 + 20 * h, -100.0, -1)]
    exp, act = day_exposure(d0, d1, 100.0, 1, events, 1000.0)
    assert exp == pytest.approx((100.0 * 16 + 100.0 * 12) / (24 * 1000.0))
    assert act == pytest.approx(20 / 24)

    # Simultaneous open and close at the same timestamp: opens sort before closes.
    same_t = d0 + 6 * h
    sim = [(same_t, 50.0, 1), (same_t, -100.0, -1), (same_t, 100.0, 1)]
    exp_s, act_s = day_exposure(d0, d1, 0.0, 0, sim, 1000.0)
    assert exp_s == pytest.approx(50.0 * 18 / (24 * 1000.0))
    assert act_s == pytest.approx(18 / 24)

    # Clamping out-of-range timestamps, float dust zeroing at count == 0, and negative delta floor.
    clamped = [(d0 - h, 100.0, 1), (d0 + 6 * h, -99.9, -1), (d0 + 12 * h, 100.0, 1),
               (d0 + 18 * h, -200.0, 0), (d1 + h, -100.0, -1)]  # fmt: skip
    exp_c, act_c = day_exposure(d0, d1, 0.0, 0, clamped, 1000.0)
    assert exp_c == pytest.approx((100.0 * 6 + 100.0 * 6) / (24 * 1000.0))
    assert act_c == pytest.approx(18 / 24)

    # fill_events and sale_events leg conversions.
    f_legs = ((d0 + h, 40.0), (d0 + 3 * h, 60.0))
    assert fill_events(f_legs, True) == [(d0 + h, 40.0, 1), (d0 + 3 * h, 60.0, 0)]
    assert fill_events(f_legs, False) == [(d0 + h, 40.0, 0), (d0 + 3 * h, 60.0, 0)]
    s_legs = ((d0 + 10 * h, 30.0), (d0 + 14 * h, 70.0))
    assert sale_events(s_legs, 100.0, 200.0, True) == [
        (d0 + 10 * h, -60.0, 0),
        (d0 + 14 * h, -140.0, -1),
    ]
    assert sale_events(s_legs, 200.0, 200.0, False) == [
        (d0 + 10 * h, -30.0, 0),
        (d0 + 14 * h, -70.0, 0),
    ]


def test_replay_tracks_same_day_open_and_settle_exposure_and_capital_efficiency():
    # Fill at 00:01 and settle at 16:01 UTC the same day (16h window, #3125).
    m = timedelta(minutes=1)
    active_days = ((2, 1.0), (9, 1.0), (16, 1.0), (23, 0.0))
    contracts = [
        _contract(
            f"D{d}",
            opened=d - 1,
            closes=d + 12 / 24,
            settled=d + 16 / 24 + 1 / 1440,
            payout=payout,
            trades=[Trade(_at(d) + m, 0.7, 1e6, True)],
        )
        for d, payout in active_days
    ]
    # Anchor the replay span to 30 days with an untraded market.
    contracts.append(_contract("ANCHOR", opened=0, closes=30, settled=31, trades=()))

    def buy_same_day(
        at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any
    ):
        orders = [
            Order(c.market, YES, 0.10)
            for c in open_
            if c.market != "ANCHOR" and c.closes.date() == at.date()
        ]
        return orders, state

    ev = event_replay.evaluate(_strategy(), contracts, buy_same_day, _at(35), capital=1000.0)
    rep = event_replay.replay(contracts, buy_same_day, {}, _at(35), capital=1000.0, fee=_free)
    assert rep.filled == 4
    # Every active day has 16/24 active time and ~10% * (16/24) exposure (zero on idle days).
    nonzero = [i for i, e in enumerate(rep.exposures) if e > 0]
    assert len(nonzero) == 4
    for idx in nonzero:
        assert rep.active[idx] == pytest.approx(16 / 24)
        assert rep.exposures[idx] == pytest.approx(0.10 * 16 / 24, rel=1e-2)
    n_days = len(rep.times)
    assert ev.metrics["in-market periods"].value == 4.0
    assert ev.metrics["time in market"].value == pytest.approx(4 * (16 / 24) / n_days)
    assert ev.metrics["mean gross exposure"].value == pytest.approx(
        4 * 0.10 * (16 / 24) / n_days, rel=2e-2
    )
    assert ev.metrics["in-market return"].value > 0.0  # settlement gains and losses included
    # 3 wins (+3/7) and 1 loss (-1) on 16h holding windows -> modest capital efficiency, not >1000x.
    assert 0.0 < ev.metrics["capital efficiency"].value < 50.0


def test_replay_tracks_same_day_sell_multileg_until_and_overlapping_positions():
    h = timedelta(hours=1)
    # Same-day buy at 00:30 and full sell at 06:30 (6h held).
    intraday = _contract(
        "INTRA",
        opened=0,
        closes=5,
        settled=6,
        trades=[
            Trade(_at(1) + 0.5 * h, 0.5, 1e6, True),
            Trade(_at(1) + 6.5 * h, 0.6, 1e6, False),
        ],
    )

    def buy_and_sell(
        at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any
    ):
        if at == _at(1):
            return [Order("INTRA", YES, 0.2)], state
        if at == _at(1) + 6 * h:
            return [Sell("INTRA")], state
        return [], state

    rep = event_replay.replay([intraday], buy_and_sell, {}, NOW, capital=1000.0, fee=_free, every=h)
    assert rep.sales == 1
    assert rep.exposures[0] == pytest.approx(0.2 * 6 / 24)
    assert rep.active[0] == pytest.approx(6 / 24)
    assert rep.exposures[1] == 0.0 and rep.active[1] == 0.0

    # Two overlapping same-day contracts: A [02:00, 14:00] 10%, B [08:00, 20:00] 10%.
    a = _contract(
        "A",
        opened=0,
        closes=1.5,
        settled=1 + 14 / 24,
        trades=[Trade(_at(1) + 2 * h, 0.5, 1e6, True)],
    )
    b = _contract(
        "B",
        opened=0,
        closes=1.8,
        settled=1 + 20 / 24,
        trades=[Trade(_at(1) + 8 * h, 0.5, 1e6, True)],
    )
    anchor = _contract("Z", opened=0, closes=3, settled=4)
    rep_ov = event_replay.replay(
        [a, b, anchor], _buy_all(stake=0.1), {}, NOW, capital=1000.0, fee=_free
    )
    assert rep_ov.exposures[0] == pytest.approx((0.1 * 12 + 0.1 * 12) / 24)
    assert rep_ov.active[0] == pytest.approx(18 / 24)  # union [02:00, 20:00], not 24/24

    # Multi-step `until` fills 100 at 02:30 and 100 at 14:30.
    # Partial sales exit 50 at 18:30 and 150 at 22:30 on day 1.
    multi = _contract(
        "M",
        opened=0,
        closes=3,
        settled=4,
        trades=[
            Trade(_at(1) + 2.5 * h, 0.5, 100, True),
            Trade(_at(1) + 14.5 * h, 0.5, 100, True),
            Trade(_at(1) + 18.5 * h, 0.5, 50, False),
            Trade(_at(1) + 22.5 * h, 0.5, 150, False),
        ],
    )

    def until_then_sell(
        at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any
    ):
        if at == _at(1):
            return [Order("M", YES, 0.1, until=_at(1) + 16 * h)], state
        if at == _at(1) + 17 * h:
            return [Sell("M")], state
        return [], state

    rep_m = event_replay.replay(
        [multi], until_then_sell, {}, NOW, capital=1000.0, fee=_free, every=h
    )
    # [02:30, 14:30] 12h @ $50 + [14:30, 18:30] 4h @ $100 + [18:30, 22:30] 4h @ $75 = $1300-hours
    assert rep_m.exposures[0] == pytest.approx((50 * 12 + 100 * 4 + 75 * 4) / (24 * 1000.0))
    assert rep_m.active[0] == pytest.approx(20 / 24)
    assert rep_m.exposures[1] == 0.0 and rep_m.active[1] == 0.0


def test_replay_carryover_mark_and_ruin_day_exposure():
    h = timedelta(hours=1)
    # Buy 200 at 0.5 on day 1 + 1h; price rises to 0.75 at day 1 + 12h.
    # Day 2 starts at $150 mark on $1050 equity and settles at day 2 + 12h.
    c = _contract(
        "MARK",
        opened=0,
        closes=2 + 6 / 24,
        settled=2 + 12 / 24,
        payout=1.0,
        trades=[
            Trade(_at(1) + h, 0.5, 1e6, True),
            Trade(_at(1) + 12 * h, 0.75, 10, True),
        ],
    )
    rep = event_replay.replay([c], _buy_all(stake=0.1), {}, NOW, capital=1000.0, fee=_free)
    assert rep.exposures[0] == pytest.approx(0.1 * 23 / 24)
    assert rep.exposures[1] == pytest.approx((150.0 / 1050.0) * 12 / 24)
    assert rep.active[1] == pytest.approx(12 / 24)

    # Full ruin at midday on day 1: exposure reflects the 12h committed before wipeout, then 0.
    ruin = _contract(
        "RUIN",
        opened=0,
        closes=1 + 10 / 24,
        settled=1 + 12 / 24,
        payout=0.0,
        trades=[Trade(_at(1) + 6 * h, 0.5, 1e6, True)],
    )
    anchor = _contract("Z", opened=0, closes=3, settled=4)
    rep_r = event_replay.replay(
        [ruin, anchor], _buy_all(stake=1.0), {}, NOW, capital=1000.0, fee=_free
    )
    assert rep_r.exposures[0] == pytest.approx(6 / 24)
    assert rep_r.active[0] == pytest.approx(6 / 24)
    assert rep_r.returns[0] == pytest.approx(-1.0)
    assert rep_r.exposures[1] == 0.0 and rep_r.active[1] == 0.0


def test_fill_and_sell_need_exactly_one_of_a_fee_and_a_dated_fee():
    c = _contract(trades=[Trade(_at(1) + timedelta(hours=1), 0.5, 100, True)])
    with pytest.raises(TypeError, match=r"^give exactly one of fee and fee_at$"):
        event_replay.fill(c, YES, _at(1), 1e6)
    with pytest.raises(TypeError, match=r"^give exactly one of fee and fee_at$"):
        event_replay.sell(c, YES, 1, _at(1), _at(2), _flat, fee_at=_from(_at(1)))


@pytest.mark.parametrize(("opened", "fees"), [
    (datetime(2026, 3, 10, tzinfo=UTC), 1e6 * 0.25 * 0.25**2),  # crypto_fees: 0.25, exponent 2
    (datetime(2026, 4, 10, tzinfo=UTC), 1e6 * 0.01 * 0.25),  # crypto_fees_v2: 0.01
])  # fmt: skip
def test_replay_charges_a_crypto_market_the_curve_of_its_listing(opened: datetime, fees: float):
    """A market keeps the schedule of the date it was listed, as on Gamma (#2513)."""
    c = _polymarket("polymarket-economics", opened)
    rep = event_replay.replay([c], _buy_all(), {}, opened + timedelta(days=8), capital=1e7)
    assert rep.filled == 1
    assert rep.fees == pytest.approx(fees, rel=1e-6)
