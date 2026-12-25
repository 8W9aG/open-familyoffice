"""Paper fills for daily/slower strategies and portfolios match the backtest (#1262).

Each strategy and portfolio acts at the start of its newest closed bar. It reads only data
visible before that bar closes, and fills at that bar's close.
"""

# Reads data: units

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import portfolios, tick, tick_reads, units
from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.evaluation.harness import CAPITAL, market, simulate, strategy_policy
from open_familyoffice.rules import spec
from open_familyoffice.rules.bartime import HOUR
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.site import tearsheet
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.strategies import targets_for
from open_familyoffice.units import Holding, Portfolio, Registry, Strategy
from tests.test_harness import FREE

NY_MIDNIGHT = 5  # winter New York midnight in UTC (EST = UTC-5)


def _momentum_strategy(sid: str, ticker: str, horizon: str = DAILY) -> Strategy:
    """A live rule that goes long ``ticker`` when its last one-bar return is positive."""
    rule = spec.check(
        {
            "score": {"return": {"of": {"price": {}}, "window": "w"}},
            "when": {
                "gt": {
                    "a": {"return": {"of": {"price": {}}, "window": "w"}},
                    "b": {"value": {"name": "floor"}},
                }
            },
            "sizing": {"weights": "equal", "side": "long"},
        },
        {"w": 1, "floor": 0.0},
    )
    return Strategy(
        sid,
        sid,
        "Momentum",
        horizon,
        "live",
        (ticker,),
        (),
        parameters={"w": 1, "floor": 0.0},
        rule=rule,
    )


def _yahoo_registry(*strategies: Strategy, portfolio: Portfolio | None = None) -> Registry:
    """A minimal registry reusing real Yahoo tickers for the given strategies and portfolio."""
    real = units.load()
    needed = {t for s in strategies for t in s.tickers}
    return Registry(
        {"yahoo-finance": real.datasets["yahoo-finance"]},
        {t: real.tickers[t] for t in needed},
        {s.id: s for s in strategies},
        {portfolio.id: portfolio} if portfolio else {},
    )


def test_daily_strategy_paper_ledger_matches_backtest_decisions_fills_and_returns(tmp_path):
    strategy = _momentum_strategy("spy-mom", "SPY")
    registry = _yahoo_registry(strategy)
    source = registry.tickers["SPY"].sources[0]
    days = [datetime(2026, 1, d, NY_MIDNIGHT, tzinfo=UTC) for d in (2, 5, 6, 7, 8)]
    closes = [100.0, 110.0, 105.0, 120.0, 132.0]

    store = Store(tmp_path / "live")
    for day, close in zip(days, closes, strict=True):
        seen = (day + timedelta(days=1)).replace(hour=0, minute=7)
        store.record(source, [Bar(day.isoformat(), {"Close": close})], seen, DAILY)
        assert tick.act_strategy(registry, store, strategy, seen, lambda _id: None) == "acted"

    ledger = store.ledger("strategies", strategy.id)
    records = {source: store.records(source, DAILY)}
    delay = backfill(DAILY)[source.dataset]
    m = market({"SPY": records[source]}, days[-1] + timedelta(days=30), {"SPY": delay})
    policy = strategy_policy(registry, strategy, records, targets_for(strategy))
    backtest = simulate(m, policy, FREE, CAPITAL, DAILY)

    assert [line["at"] for line in ledger] == [d.isoformat() for d in days]
    assert [line["prices"]["SPY"] for line in ledger] == closes
    assert [line["targets"] for line in ledger] == [policy(d, {}) for d in days]
    # Day 2 (Jan 6) reads Jan 2 to Jan 5 (+10%) and goes long.
    # It fills at Jan 6's close (105), not Jan 5's close (110).
    assert ledger[2] == {
        "at": days[2].isoformat(),
        "targets": {"SPY": 1.0},
        "prices": {"SPY": 105.0},
    }

    # Replaying the paper ledger produces the exact same returns as the backtest.
    made = tearsheet.paper_market(ledger)
    assert made is not None
    paper_run = simulate(made[0], made[1], FREE, CAPITAL)
    assert paper_run.returns == pytest.approx(backtest.returns)

    # Planting an extreme close on Jan 6 changes its fill price, not its decision.
    planted = Store(tmp_path / "planted")
    for day, close in zip(days[:3], [100.0, 110.0, 1e6], strict=True):
        seen = (day + timedelta(days=1)).replace(hour=0, minute=7)
        planted.record(source, [Bar(day.isoformat(), {"Close": close})], seen, DAILY)
        tick.act_strategy(registry, planted, strategy, seen, lambda _id: None)
    assert planted.ledger("strategies", strategy.id)[2] == {
        "at": days[2].isoformat(),
        "targets": {"SPY": 1.0},
        "prices": {"SPY": 1e6},
    }


def test_a_buffered_strategys_paper_ledger_keeps_the_weights_the_backtest_holds(
    tmp_path, monkeypatch
):
    sizing = {"weights": "equal", "side": "long", "buffer": "band"}
    rule = spec.check({"score": {"price": {}}, "sizing": sizing}, {"band": 0.1})
    strategy = replace(_momentum_strategy("spy-band", "SPY"), rule=rule, parameters={"band": 0.1})
    registry = _yahoo_registry(strategy)
    source = registry.tickers["SPY"].sources[0]
    monkeypatch.setattr(tick.code, "targets_for", lambda *_a: lambda _d, _n: {"SPY": 0.5})
    days = [datetime(2026, 1, d, NY_MIDNIGHT, tzinfo=UTC) for d in (2, 5, 6, 7)]
    store = Store(tmp_path)
    for day, close in zip(days, [100.0, 120.0, 144.0, 144.0], strict=True):
        seen = (day + timedelta(days=1)).replace(hour=0, minute=7)
        store.record(source, [Bar(day.isoformat(), {"Close": close})], seen, DAILY)
        assert tick.act_strategy(registry, store, strategy, seen, lambda _id: None) == "acted"
    paper = [line["targets"]["SPY"] for line in store.ledger("strategies", strategy.id)]
    # The first rise of 20% takes 0.5 to 0.6 / 1.1, inside the buffer, so it stays. The second
    # takes that to 0.59, past the buffer, so it trades back to 0.5 (#3566).
    assert paper == pytest.approx([0.5, 0.6 / 1.1, 0.5, 0.5])

    records = {source: store.records(source, DAILY)}
    m = market({"SPY": records[source]}, days[-1] + timedelta(days=30),
               {"SPY": backfill(DAILY)[source.dataset]})  # fmt: skip
    policy = strategy_policy(registry, strategy, records, lambda _d, _n: {"SPY": 0.5})
    backtest = simulate(m, policy, FREE, CAPITAL, DAILY)
    assert [held["SPY"] for held in backtest.held] == pytest.approx(paper[:-1])


def test_weekly_strategy_acts_once_per_week_on_first_closed_bar(tmp_path):
    strategy = _momentum_strategy("spy-weekly", "SPY", horizon="weekly")
    registry = _yahoo_registry(strategy)
    source = registry.tickers["SPY"].sources[0]
    store = Store(tmp_path)
    # Mon, Tue, Wed of ISO week 2, then Mon of ISO week 3.
    days = [datetime(2026, 1, d, NY_MIDNIGHT, tzinfo=UTC) for d in (5, 6, 7, 12)]
    statuses = []
    for i, day in enumerate(days):
        seen = (day + timedelta(days=1)).replace(hour=0, minute=7)
        store.record(source, [Bar(day.isoformat(), {"Close": 100.0 + i})], seen, DAILY)
        statuses.append(tick.act_strategy(registry, store, strategy, seen, lambda _id: None))
    assert statuses == ["acted", "not due", "not due", "acted"]
    assert [line["at"] for line in store.ledger("strategies", strategy.id)] == [
        days[0].isoformat(),
        days[3].isoformat(),
    ]


def test_is_closed_handles_open_daily_and_hourly_bars_across_datasets(tmp_path):
    now = datetime(2026, 1, 6, 0, 7, tzinfo=UTC)
    # Yahoo daily bars close once their trading date ends in UTC (NY 05:00 and BTC 00:00).
    assert tick_reads._is_closed(datetime(2026, 1, 5, 5, tzinfo=UTC), "yahoo-finance", DAILY, now)
    assert tick_reads._is_closed(datetime(2026, 1, 5, 0, tzinfo=UTC), "yahoo-finance", DAILY, now)
    assert not tick_reads._is_closed(
        datetime(2026, 1, 6, 0, tzinfo=UTC), "yahoo-finance", DAILY, now
    )
    assert not tick_reads._is_closed(
        datetime(2026, 1, 5, 5, tzinfo=UTC),
        "yahoo-finance",
        DAILY,
        datetime(2026, 1, 5, 22, 7, tzinfo=UTC),
    )
    # Zero-delay daily datasets (e.g., sec-edgar) close at their own timestamp, not next day.
    assert tick_reads._is_closed(datetime(2026, 1, 6, 0, tzinfo=UTC), "sec-edgar", DAILY, now)
    # Hourly Yahoo bars close one hour after their start.
    bar_15 = datetime(2026, 1, 5, 15, tzinfo=UTC)
    assert not tick_reads._is_closed(
        bar_15, "yahoo-finance", HOURLY, bar_15 + timedelta(minutes=59)
    )
    assert tick_reads._is_closed(bar_15, "yahoo-finance", HOURLY, bar_15 + HOUR)
    # Datasets with no back-fill delay close at their own timestamp.
    assert tick_reads._is_closed(now, "prices", DAILY, now)
    assert not tick_reads._is_closed(now + timedelta(seconds=1), "prices", DAILY, now)

    # End-to-end: a live BTC-USD tick at 00:07 UTC skips today's open bar and fills yesterday's.
    btc = _momentum_strategy("btc-mom", "BTC-USD")
    registry = _yahoo_registry(btc)
    source = registry.tickers["BTC-USD"].sources[0]
    store = Store(tmp_path)
    store.record(
        source,
        [
            Bar("2026-01-04T00:00:00+00:00", {"Close": 90.0}),
            Bar("2026-01-05T00:00:00+00:00", {"Close": 100.0}),
            Bar("2026-01-06T00:00:00+00:00", {"Close": 999.0}),
        ],
        now,
        DAILY,
    )
    assert tick.act_strategy(registry, store, btc, now, lambda _id: None) == "acted"
    assert store.ledger("strategies", btc.id) == [
        {"at": "2026-01-05T00:00:00+00:00", "targets": {}, "prices": {"BTC-USD": 100.0}}
    ]


def test_windowed_daily_portfolio_matches_backtest_with_zero_lookahead(tmp_path):
    s_spy = _momentum_strategy("spy-mom", "SPY")
    s_tlt = _momentum_strategy("tlt-mom", "TLT")
    portfolio = Portfolio(
        "iv-mix",
        "IV Mix",
        "Inverse-vol daily portfolio",
        "live",
        (Holding("spy-mom", None), Holding("tlt-mom", None)),
        tickers=("SPY", "TLT"),
        weighting="inverse_volatility",
        window=3,
    )
    registry = _yahoo_registry(s_spy, s_tlt, portfolio=portfolio)
    src_spy = registry.tickers["SPY"].sources[0]
    src_tlt = registry.tickers["TLT"].sources[0]

    days = [datetime(2026, 1, d, NY_MIDNIGHT, tzinfo=UTC) for d in (2, 5, 6, 7, 8, 9, 12)]
    spy_closes = [100.0, 102.0, 105.0, 109.0, 114.0, 120.0, 127.0]
    tlt_closes = [100.0, 100.5, 101.2, 101.8, 102.5, 103.1, 103.8]

    def run_live(folder, last_spy):
        store = Store(folder)
        for i, day in enumerate(days):
            seen = (day + timedelta(days=1)).replace(hour=0, minute=7)
            spy_px = last_spy if i == len(days) - 1 else spy_closes[i]
            store.record(src_spy, [Bar(day.isoformat(), {"Close": spy_px})], seen, DAILY)
            store.record(src_tlt, [Bar(day.isoformat(), {"Close": tlt_closes[i]})], seen, DAILY)
            assert tick.act_strategy(registry, store, s_spy, seen, lambda _id: None) == "acted"
            assert tick.act_strategy(registry, store, s_tlt, seen, lambda _id: None) == "acted"
            assert tick.act_portfolio(registry, store, portfolio.id, seen) == "acted"
        return store

    store = run_live(tmp_path / "base", spy_closes[-1])
    planted = run_live(tmp_path / "planted", 1000.0)

    ledger = store.ledger("portfolios", portfolio.id)
    planted_ledger = planted.ledger("portfolios", portfolio.id)
    # Planting 1000.0 on the final day changes only its fill price, not its IV weights or targets.
    assert planted_ledger[-1]["targets"] == pytest.approx(ledger[-1]["targets"])
    assert planted_ledger[-1]["prices"]["SPY"] == 1000.0

    # Compare the entire replayed paper return series against the backtest.
    records = {src_spy: store.records(src_spy, DAILY), src_tlt: store.records(src_tlt, DAILY)}
    delays = {"SPY": backfill(DAILY)[src_spy.dataset], "TLT": backfill(DAILY)[src_tlt.dataset]}
    m = market({"SPY": records[src_spy], "TLT": records[src_tlt]}, days[-1] + timedelta(days=30),
               delays)  # fmt: skip
    targets_map = {"spy-mom": targets_for(s_spy), "tlt-mom": targets_for(s_tlt)}
    policy = portfolios.combined(registry, portfolio, records, targets_map)
    backtest = simulate(m, policy, FREE, CAPITAL, DAILY)

    assert [line["at"] for line in ledger] == [d.isoformat() for d in days]
    for line, day in zip(ledger, days, strict=True):
        assert line["targets"] == pytest.approx(policy(day, {}))
    made = tearsheet.paper_market(ledger)
    assert made is not None
    paper_run = simulate(made[0], made[1], FREE, CAPITAL)
    assert paper_run.returns == pytest.approx(backtest.returns)


def test_a_weekly_sleeve_drifts_alike_in_the_tick_and_the_backtest(tmp_path):
    def spread(sid: str, tickers: tuple[str, ...], horizon: str) -> Strategy:
        """A rule that holds each of ``tickers`` at an equal share, so its book can drift."""
        rule = spec.check(
            {"score": {"value": {"name": "one"}}, "sizing": {"weights": "equal", "side": "long"}},
            {"one": 1.0},
        )
        return Strategy(sid, sid, "Spread", horizon, "live", tickers, (),
                        parameters={"one": 1.0}, rule=rule)  # fmt: skip

    weekly = spread("both-weekly", ("SPY", "TLT"), "weekly")
    daily = _momentum_strategy("tlt-daily", "TLT")
    portfolio = Portfolio("mix", "Mix", "Weekly and daily", "live",
                          (Holding(weekly.id, None), Holding(daily.id, None)),
                          tickers=("SPY", "TLT"))  # fmt: skip
    registry = _yahoo_registry(weekly, daily, portfolio=portfolio)
    src_spy, src_tlt = (registry.tickers[t].sources[0] for t in ("SPY", "TLT"))
    days = [datetime(2026, 1, d, NY_MIDNIGHT, tzinfo=UTC) for d in (5, 6, 7, 8, 9, 12, 13)]
    spy = [100.0, 104.0, 103.0, 110.0, 108.0, 115.0, 117.0]
    tlt = [100.0, 99.0, 101.0, 100.5, 102.0, 101.0, 103.0]
    store = Store(tmp_path)
    for i, day in enumerate(days):
        seen = (day + timedelta(days=1)).replace(hour=0, minute=7)
        store.record(src_spy, [Bar(day.isoformat(), {"Close": spy[i]})], seen, DAILY)
        store.record(src_tlt, [Bar(day.isoformat(), {"Close": tlt[i]})], seen, DAILY)
        for s in (weekly, daily):
            assert tick.act_strategy(registry, store, s, seen, lambda _id: None) in {
                "acted",
                "not due",
            }
        assert tick.act_portfolio(registry, store, portfolio.id, seen) == "acted"
    # The weekly sleeve acted on the first bar of each week only (#2068).
    acted = [line["at"] for line in store.ledger("strategies", weekly.id)]
    assert acted == [days[0].isoformat(), days[5].isoformat()]

    records = {src_spy: store.records(src_spy, DAILY), src_tlt: store.records(src_tlt, DAILY)}
    delays = {"SPY": backfill(DAILY)[src_spy.dataset], "TLT": backfill(DAILY)[src_tlt.dataset]}
    m = market({"SPY": records[src_spy], "TLT": records[src_tlt]}, days[-1] + timedelta(days=30),
               delays)  # fmt: skip
    targets_map = {weekly.id: targets_for(weekly), daily.id: targets_for(daily)}
    policy = portfolios.combined(registry, portfolio, records, targets_map, closes=m.closes)
    ledger = store.ledger("portfolios", portfolio.id)
    assert [line["at"] for line in ledger] == [d.isoformat() for d in days]
    for line, day in zip(ledger, days, strict=True):
        assert line["targets"] == pytest.approx(policy(day, {}))
    # On 13 January the weekly book of 12 January has drifted from its half in each ticker.
    up, down = 117.0 / 115.0, 103.0 / 101.0
    half = 0.5 * up / (up + down)  # its weight in the portfolio times its drifted share of SPY
    assert ledger[-1]["targets"]["SPY"] == pytest.approx(half) and half != pytest.approx(0.25)


def test_mixed_hourly_and_daily_portfolio_syncs_targets_and_falls_back_to_daily(tmp_path):
    daily_s = _momentum_strategy("tlt-daily", "TLT", horizon=DAILY)
    hourly_s = _momentum_strategy("eur-hourly", "EURUSD", horizon=HOURLY)
    portfolio = Portfolio(
        "mixed",
        "Mixed",
        "Daily plus hourly",
        "live",
        (Holding("tlt-daily", None), Holding("eur-hourly", None)),
        tickers=("EURUSD", "TLT"),
        weighting="inverse_volatility",
        window=2,
    )
    registry = _yahoo_registry(daily_s, hourly_s, portfolio=portfolio)
    src_tlt = registry.tickers["TLT"].sources[0]
    src_eur = registry.tickers["EURUSD"].price(HOURLY)
    store = Store(tmp_path)

    # Empty store: portfolio has no closed bar yet.
    now = datetime(2026, 1, 6, 16, 7, tzinfo=UTC)
    assert tick.act_portfolio(registry, store, portfolio.id, now) == "no new bar"

    # Record closed daily TLT bars (Jan 1, 2, 5) and an open Jan 6 bar before any EURUSD bars.
    for d, px in ((1, 94.0), (2, 95.0), (5, 98.0)):
        day = datetime(2026, 1, d, NY_MIDNIGHT, tzinfo=UTC)
        store.record(src_tlt, [Bar(day.isoformat(), {"Close": px})],
                     (day + timedelta(days=1)).replace(hour=0, minute=7), DAILY)  # fmt: skip
    store.record(
        src_tlt,
        [Bar(datetime(2026, 1, 6, NY_MIDNIGHT, tzinfo=UTC).isoformat(), {"Close": 999.0})],
        now,
        DAILY,
    )
    # With no hourly bars yet, the portfolio falls back to TLT's closed daily bar (Jan 5).
    assert tick_reads.portfolio_decision_time(registry, store, portfolio, now) == datetime(
        2026, 1, 5, NY_MIDNIGHT, tzinfo=UTC
    )
    assert tick.act_portfolio(registry, store, portfolio.id, now) == "tlt-daily has not acted yet"

    # Add closed hourly EURUSD bars (Jan 6 13:00, 14:00, 15:00) and a still-open 16:00 bar.
    h_starts = [datetime(2026, 1, 6, h, tzinfo=UTC) for h in (13, 14, 15)]
    for i, start in enumerate(h_starts):
        store.record(src_eur, [Bar(start.isoformat(), {"Close": 1.10 + 0.01 * i})], start + HOUR,
                     HOURLY)  # fmt: skip
    store.record(
        src_eur,
        [Bar(datetime(2026, 1, 6, 16, tzinfo=UTC).isoformat(), {"Close": 9.99})],
        now,
        HOURLY,
    )

    # If only hourly acted and daily hasn't acted yet, portfolio refuses to act.
    assert tick.act_strategy(registry, store, hourly_s, now, lambda _id: None) == "acted"
    assert tick.act_portfolio(registry, store, portfolio.id, now) == "tlt-daily has not acted yet"

    # Once daily also acts, portfolio records at 15:00 with EURUSD's hourly targets and close.
    # It falls back to TLT's daily targets, close, and IV closes.
    assert tick.act_strategy(registry, store, daily_s, now, lambda _id: None) == "acted"
    assert tick.act_portfolio(registry, store, portfolio.id, now) == "acted"
    entry = store.ledger("portfolios", portfolio.id)[0]
    assert entry["at"] == h_starts[-1].isoformat()
    assert entry["prices"] == {"EURUSD": 1.12, "TLT": 98.0}
    assert set(entry["targets"]) == {"EURUSD", "TLT"}

    # Verify portfolio_closes reads hourly bars when preferred and falls back to daily,
    # using back-fill delays for bars whose seen_at is later than ``at``.
    assert tick_reads.portfolio_closes(
        registry, store, ("EURUSD", "TLT"), h_starts[-1], HOURLY
    ) == {
        "EURUSD": [1.10, 1.11],
        "TLT": [94.0, 95.0, 98.0],
    }
    backfilled = Store(tmp_path / "backfilled")
    backfilled.record(
        src_eur,
        [Bar(start.isoformat(), {"Close": 1.10 + 0.01 * i}) for i, start in enumerate(h_starts)],
        h_starts[-1] + timedelta(days=5),
        HOURLY,
    )
    assert tick_reads.portfolio_closes(registry, backfilled, ("EURUSD",), h_starts[-1], HOURLY) == {
        "EURUSD": [1.10, 1.11]
    }

    # targets_at ignores ledger entries recorded after ``at``.
    assert (
        tick_reads.targets_at(
            [{"at": "2026-01-07T00:00:00+00:00", "targets": {"TLT": 1.0}}], h_starts[-1]
        )
        is None
    )


def test_weekly_portfolio_returns_not_due_on_subsequent_days_of_same_week(tmp_path):
    weekly_s = _momentum_strategy("spy-w", "SPY", horizon="weekly")
    portfolio = Portfolio(
        "w-pool", "W", "Weekly pool", "live", (Holding("spy-w", 1.0),), tickers=("SPY",)
    )
    registry = _yahoo_registry(weekly_s, portfolio=portfolio)
    source = registry.tickers["SPY"].sources[0]
    store = Store(tmp_path)
    mon = datetime(2026, 1, 5, NY_MIDNIGHT, tzinfo=UTC)
    tue = datetime(2026, 1, 6, NY_MIDNIGHT, tzinfo=UTC)
    store.record(source, [Bar(mon.isoformat(), {"Close": 100.0})],
                 datetime(2026, 1, 6, 0, 7, tzinfo=UTC), DAILY)  # fmt: skip
    assert tick.act_strategy(registry, store, weekly_s, datetime(2026, 1, 6, 0, 7, tzinfo=UTC),
                             lambda _id: None) == "acted"  # fmt: skip
    assert tick.act_portfolio(registry, store, portfolio.id,
                              datetime(2026, 1, 6, 0, 7, tzinfo=UTC)) == "acted"  # fmt: skip
    store.record(source, [Bar(tue.isoformat(), {"Close": 101.0})],
                 datetime(2026, 1, 7, 0, 7, tzinfo=UTC), DAILY)  # fmt: skip
    assert tick.act_portfolio(registry, store, portfolio.id,
                              datetime(2026, 1, 7, 0, 7, tzinfo=UTC)) == "not due"  # fmt: skip
    # By default (fallback=False), daily fills never read hourly bars (#840); fallback=True does.
    eur = replace(weekly_s, id="eur-only", tickers=("EURUSD",))
    reg_eur = _yahoo_registry(eur)
    src_eur = reg_eur.tickers["EURUSD"].price(HOURLY)
    store.record(src_eur, [Bar(mon.isoformat(), {"Close": 1.15})], mon + HOUR, HOURLY)
    assert tick_reads.fills(reg_eur, store, ("EURUSD",), mon, DAILY) == {}
    assert tick_reads.fills(reg_eur, store, ("EURUSD",), mon, DAILY, fallback=True) == {
        "EURUSD": 1.15
    }
    assert tick_reads.portfolio_closes(
        reg_eur, store, ("EURUSD",), mon + timedelta(days=1), DAILY
    ) == {"EURUSD": [1.15]}
