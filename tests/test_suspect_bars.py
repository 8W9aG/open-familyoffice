"""Tests for the suspect-bar robustness diagnostic (#3051)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest

from open_familyoffice import units
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.costs.contracts import Contract
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation import harness
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.storage import suspect_bars, suspect_data
from open_familyoffice.strategies import harness_series
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2020, 1, 2, 0, 0, tzinfo=UTC)
SEEN = datetime(2025, 1, 1, 0, 0, tzinfo=UTC)
YAHOO_DATASET = Dataset(
    id="yahoo-finance",
    name="Yahoo Finance",
    description="Yahoo Finance",
    provider="Yahoo",
    url="https://finance.yahoo.com",
    access="free",
    frequencies=("daily",),
    survivorship="biased",
    publish="derived",
)


def _bar(day: datetime, close: float, *, open_: float | None = None) -> dict[str, Any]:
    """One stored daily OHLC bar."""
    o = close if open_ is None else open_
    return {
        "time": day.isoformat(),
        "seen_at": SEEN.isoformat(),
        "values": {"Open": o, "High": max(o, close), "Low": min(o, close), "Close": close},
    }


def _trading_days(n: int, start: datetime = T0) -> list[datetime]:
    """Return ``n`` weekday timestamps starting at ``start``."""
    out: list[datetime] = []
    cur = start
    while len(out) < n:
        if cur.weekday() < 5:
            out.append(cur)
        cur += timedelta(days=1)
    return out


def _series_from_returns(
    days: list[datetime], returns: list[float], start_price: float = 100.0
) -> list[dict[str, Any]]:
    """Build stored OHLC lines from a sequence of daily returns."""
    price = start_price
    lines = [_bar(days[0], price)]
    for day, ret in zip(days[1:], returns, strict=True):
        price = price * (1.0 + ret)
        lines.append(_bar(day, price))
    return lines


def _mini_registry(*, with_contract: bool = True, with_peer: bool = True) -> Registry:
    """Minimal registry with one futures ticker (ES) and optional peer ETF (SPY)."""
    contract = (
        Contract(50.0, ("H", "M", "U", "Z"), "front month", "calendar", "none")
        if with_contract
        else None
    )
    tickers: dict[str, Ticker] = {
        "ES": Ticker(
            "ES",
            "E-mini S&P 500",
            "futures",
            "CME",
            True,
            "USD",
            (Source("yahoo-finance", "ES=F"),),
            contract=contract,
        ),
    }
    if with_peer:
        tickers["SPY"] = Ticker(
            "SPY",
            "SPDR S&P 500",
            "equities",
            "NYSE Arca",
            True,
            "USD",
            (Source("yahoo-finance", "SPY"),),
        )
    strat = Strategy(
        id="fut-long",
        name="Long ES",
        status="paper trade",
        description="Always long ES",
        tickers=("ES",),
        datasets=(),
        horizon="daily",
        parameters={},
        rule=None,
        benchmark="cash",
    )
    return Registry(
        datasets={"yahoo-finance": YAHOO_DATASET},
        tickers=tickers,
        strategies={"fut-long": strat},
        portfolios={},
    )


def test_peer_sources_collects_etfs_and_secondary_sources():
    reg = _mini_registry(with_contract=True, with_peer=True)
    # Also add a secondary source to ES
    es = reg.tickers["ES"]
    sec = Source("alpha-vantage", "ES")
    reg_two = Registry(
        datasets={},
        tickers={
            **reg.tickers,
            "ES": Ticker(
                es.id,
                es.name,
                es.market,
                es.venue,
                es.regulated,
                es.currency,
                (*es.sources, sec),
                contract=es.contract,
            ),
        },
        strategies=reg.strategies,
        portfolios={},
    )
    peers = suspect_data.peer_sources(reg_two, ["ES", "SPY", "UNKNOWN"])
    assert peers == [sec, Source("yahoo-finance", "SPY")]
    # Non-futures ticker returns no peers
    assert suspect_data.peer_sources(_mini_registry(with_contract=False), ["ES"]) == []


def test_harness_series_includes_futures_peers_before_spy():
    reg = units.load()
    unit = reg.strategies["futures-risk-parity-commodities-vol-target"]
    series = harness_series(reg, unit)
    symbols = {s.symbol for s in series}
    assert {"SPY", "IVV", "QQQ", "IEF", "TLT", "GLD", "MGC=F", "DBB"} <= symbols


def test_replace_bars_flattens_single_and_consecutive_flagged_dates():
    days = _trading_days(6)
    lines = [
        _bar(days[0], 100.0),
        _bar(days[1], 102.0),
        _bar(days[2], 125.0, open_=120.0),  # flagged spike
        _bar(days[3], 130.0, open_=126.0),  # consecutive flagged
        _bar(days[4], 103.0),
        _bar(days[5], 104.0),
    ]
    replaced = suspect_data.replace_bars(lines, {days[2].date(), days[3].date()})
    closes = [row["values"]["Close"] for row in replaced]
    assert closes == [100.0, 102.0, 102.0, 102.0, 103.0, 104.0]
    assert replaced[2]["values"]["Open"] == 102.0
    assert replaced[2]["values"]["High"] == 102.0
    assert replaced[2]["values"]["Low"] == 102.0
    assert replaced[3]["values"]["Open"] == 102.0
    # Empty dates returns identical lines
    assert suspect_data.replace_bars(lines, set()) == lines
    # First bar flagged with no previous close is left untouched
    untouched = suspect_data.replace_bars(lines, {days[0].date()})
    assert untouched[0]["values"]["Close"] == 100.0


def test_is_confirmed_and_unconfirmed_dates():
    d1, d2, d3 = date(2020, 5, 1), date(2020, 5, 4), date(2020, 5, 5)
    t1 = datetime(2020, 5, 1, tzinfo=UTC)
    t2 = datetime(2020, 5, 4, tzinfo=UTC)
    t3 = datetime(2020, 5, 5, tzinfo=UTC)
    flagged = {"ES": [(t1, -0.06), (t2, 0.08), (t3, -0.05)]}
    peers = {
        "ES": [
            {
                d1: -0.03,  # exact 0.5 ratio, same sign -> confirmed
                d2: -0.08,  # opposite sign -> NOT confirmed
                # d3 missing -> NOT confirmed
            }
        ]
    }
    assert suspect_data.is_confirmed(d1, -0.06, peers["ES"])
    assert not suspect_data.is_confirmed(d1, -0.06, [{d1: -0.029}])
    assert not suspect_data.is_confirmed(d1, 0.0, [{d1: 0.0}])
    assert not suspect_data.is_confirmed(d2, 0.08, peers["ES"])
    assert not suspect_data.is_confirmed(d3, -0.05, peers["ES"])
    assert suspect_data.unconfirmed_dates(flagged, peers) == {"ES": {d2, d3}}
    # When all are confirmed, ticker is omitted
    assert suspect_data.unconfirmed_dates({"ES": [(t1, -0.06)]}, peers) == {}


def test_flagged_bars_and_peer_returns_detect_spike_and_peer():
    reg = _mini_registry(with_contract=True, with_peer=True)
    days = _trading_days(80)
    # Small steady returns with two >4sigma spikes on days[65] and days[70]
    rets = [0.002 if i % 2 == 0 else -0.001 for i in range(79)]
    rets[64] = 0.05  # day 65: confirmed by SPY
    rets[69] = -0.05  # day 70: unconfirmed by SPY
    peer_rets = list(rets)
    peer_rets[69] = 0.001  # SPY does not drop on day 70

    es_src = Source("yahoo-finance", "ES=F")
    spy_src = Source("yahoo-finance", "SPY")
    recs = {
        es_src: _series_from_returns(days, rets),
        spy_src: _series_from_returns(days, peer_rets),
    }
    flagged = suspect_data.flagged_bars(recs, {"ES": es_src}, SEEN, "daily")
    assert set(flagged) == {"ES"}
    flagged_days = {t.date() for t, _ in flagged["ES"]}
    assert days[65].date() in flagged_days
    assert days[70].date() in flagged_days

    p_maps = suspect_data.peer_returns(reg, recs, "ES", SEEN)
    assert len(p_maps) == 1
    assert p_maps[0][days[65].date()] == pytest.approx(0.05)
    unconf = suspect_data.unconfirmed_dates(flagged, {"ES": p_maps})
    assert days[65].date() not in unconf["ES"]
    assert days[70].date() in unconf["ES"]


def test_checks_skips_non_paper_trade_or_non_futures():
    reg = _mini_registry(with_contract=True, with_peer=True)
    strat = reg.strategies["fut-long"]
    firsts = {"ES": Source("yahoo-finance", "ES=F")}
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    # Non-paper-trade verdict -> no check
    assert (
        suspect_bars.checks(
            reg,
            {},
            firsts,
            strat,
            lambda d, n: {"ES": 1.0},
            SEEN,
            settings,
            None,
            True,
            "candidate",
        )
        == ()
    )
    # Non-futures ticker -> no check even on paper trade
    reg_eq = _mini_registry(with_contract=False, with_peer=False)
    assert (
        suspect_bars.checks(
            reg_eq,
            {},
            firsts,
            reg_eq.strategies["fut-long"],
            lambda d, n: {"ES": 1.0},
            SEEN,
            settings,
            None,
            True,
            "paper trade",
        )
        == ()
    )


def test_harness_evaluate_emits_suspect_bars_check_for_paper_trade_futures():
    reg = _mini_registry(with_contract=True, with_peer=True)
    strat = reg.strategies["fut-long"]
    days = _trading_days(120)
    # Strong steady uptrend so the strategy earns verdict "paper trade" vs cash
    rets = [0.004 if i % 2 == 0 else 0.002 for i in range(119)]
    rets[70] = 0.04  # >4sigma spike confirmed by SPY
    rets[90] = 0.04  # >4sigma spike unconfirmed by SPY
    peer_rets = list(rets)
    peer_rets[90] = 0.001

    es_src = Source("yahoo-finance", "ES=F")
    spy_src = Source("yahoo-finance", "SPY")
    recs = {
        es_src: _series_from_returns(days, rets),
        spy_src: _series_from_returns(days, peer_rets),
    }
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    ev = harness.evaluate(reg, recs, strat, lambda _d, _n: {"ES": 1.0}, SEEN, settings)
    assert ev.verdict == "paper trade"
    sb = [c for c in ev.checks if c.name == "suspect bars"]
    assert len(sb) == 1
    assert sb[0].passed is True
    assert "(a) all flattened: 2 replaced ->" in sb[0].reason
    assert "(b) unconfirmed only: 1 replaced ->" in sb[0].reason
    assert "verdict paper trade" in sb[0].reason


def test_checks_reports_zero_flagged_bars_without_rerunning():
    reg = _mini_registry(with_contract=True, with_peer=True)
    strat = reg.strategies["fut-long"]
    days = _trading_days(80)
    rets = [0.003 if i % 2 == 0 else 0.001 for i in range(79)]
    es_src = Source("yahoo-finance", "ES=F")
    recs = {es_src: _series_from_returns(days, rets)}
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    out = suspect_bars.checks(
        reg,
        recs,
        {"ES": es_src},
        strat,
        lambda _d, _n: {"ES": 1.0},
        SEEN,
        settings,
        None,
        True,
        "paper trade",
    )
    assert len(out) == 1
    assert out[0].name == "suspect bars"
    assert out[0].passed is True
    assert "0 flagged bars across ES; no rerun needed" in out[0].reason


def test_the_reruns_reuse_mode_a_when_no_peers_are_available():
    reg = _mini_registry(with_contract=True, with_peer=False)
    strat = reg.strategies["fut-long"]
    days = _trading_days(100)
    rets = [0.004 if i % 2 == 0 else 0.002 for i in range(99)]
    rets[70] = 0.05
    es_src = Source("yahoo-finance", "ES=F")
    recs = {es_src: _series_from_returns(days, rets)}
    settings = Settings(VENUES["ibkr-us-stocks"], "uk", seed=7)
    found = suspect_bars.simulated(
        reg, recs, {"ES": es_src}, strat, lambda _d, _n: {"ES": 1.0}, SEEN, settings
    )
    assert found is not None and found.flagged == 1 and found.futures == ("ES",)
    a, b = found.reruns
    assert a is b and a.replaced == 1  # mode (b) is mode (a): no peer confirms a bar
    judged = []
    real_judge = suspect_bars.judge
    suspect_bars.judge = lambda c: judged.append(c) or real_judge(c)
    try:
        out = suspect_bars.judged_rerun(a, strat, SEEN, settings, None, True)
    finally:
        suspect_bars.judge = real_judge
    assert len(judged) == 1 and judged[0].at == SEEN.isoformat() and judged[0].seed == 7
    assert out.replaced == 1
    # 100 trading days are under the 6 months that the excess check's test needs (#3583).
    assert out.verdict == "candidate"
    assert out.sharpe is not None and out.sharpe > 0
    assert out.dsr is not None and out.dsr > 0.95


def test_flagged_bars_respects_sigmas_splits_and_backfill_delay():
    days = _trading_days(80)
    rets = [0.002 if i % 2 == 0 else -0.001 for i in range(79)]
    rets[64] = 0.006  # ~3.5 sigma: caught at sigmas=2.0, not at default 4.0
    rets[70] = 1.0  # 2:1 unadjusted split jump -> caught by suspect_splits even at high sigmas
    es_src = Source("yahoo-finance", "ES=F")
    lines = _series_from_returns(days, rets)
    # Tight sigmas catches the 3.5-sigma bar; default 4.0 does not
    tight = suspect_data.flagged_bars({es_src: lines}, {"ES": es_src}, SEEN, "daily", sigmas=2.0)
    wide = suspect_data.flagged_bars({es_src: lines}, {"ES": es_src}, SEEN, "daily", sigmas=1000.0)
    assert days[65].date() in {t.date() for t, _ in tight["ES"]}
    assert days[71].date() in {t.date() for t, _ in wide["ES"]}
    assert dict(wide["ES"])[days[71]] == pytest.approx(1.0)
    assert days[65].date() not in {t.date() for t, _ in wide["ES"]}

    # Backfill delay test: Yahoo daily backfill delay is 1 day, hourly is 1 hour.
    # At days[71] + 2h (with seen_at 5 days later), hourly sees days[71] but daily does not.
    at_bar = days[71] + timedelta(hours=2)
    late_lines = [{**row, "seen_at": (at_bar + timedelta(days=5)).isoformat()} for row in lines]
    daily_res = suspect_data.flagged_bars(
        {es_src: late_lines}, {"ES": es_src}, at_bar, "daily", sigmas=1000.0
    )
    hourly_res = suspect_data.flagged_bars(
        {es_src: late_lines}, {"ES": es_src}, at_bar, "hourly", sigmas=1000.0
    )
    assert daily_res == {}
    assert "ES" in hourly_res


def test_peer_returns_skips_missing_first_peer_and_reads_second():
    reg = _mini_registry(with_contract=True, with_peer=True)
    # Add IVV as second peer for ES; omit SPY from records so continue != break
    ivv = Ticker(
        "IVV",
        "iShares Core S&P 500",
        "equities",
        "NYSE Arca",
        True,
        "USD",
        (Source("yahoo-finance", "IVV"),),
    )
    reg2 = Registry(
        datasets=reg.datasets,
        tickers={**reg.tickers, "IVV": ivv},
        strategies=reg.strategies,
        portfolios={},
    )
    days = _trading_days(5)
    ivv_src = Source("yahoo-finance", "IVV")
    # Sub-1.0 prices verify close > 0 (not > 1); seen_at after at_bar verifies daily backfill delay
    ivv_lines = _series_from_returns(days, [0.01, -0.02, 0.03, 0.01], start_price=0.5)
    at_bar = days[3]
    ivv_lines = [{**row, "seen_at": (at_bar + timedelta(days=5)).isoformat()} for row in ivv_lines]
    recs = {ivv_src: ivv_lines}
    maps = suspect_data.peer_returns(reg2, recs, "ES", at_bar)
    assert len(maps) == 1
    assert days[0].date() not in maps[0]
    assert maps[0][days[1].date()] == pytest.approx(0.01)
    # Exactly 2 bars is enough for 1 return (kills len(bars) < 3); 1 bar is skipped
    two_bar = {ivv_src: _series_from_returns(days[:2], [0.02])}
    assert len(suspect_data.peer_returns(reg2, two_bar, "ES", SEEN)) == 1
    assert suspect_data.peer_returns(reg2, {ivv_src: [_bar(days[0], 100.0)]}, "ES", SEEN) == []


def test_replace_bars_ignores_invalid_closes_and_sorts_by_datetime():
    # Two timestamps where string order differs from chronological order (+05:00 vs -05:00)
    t_early = "2020-01-02T10:00:00+05:00"  # 05:00 UTC
    t_mid = "2020-01-02T09:00:00-05:00"  # 14:00 UTC
    t_flag = "2020-01-03T09:00:00-05:00"  # next day, flagged
    lines = [
        {"time": t_early, "seen_at": SEEN.isoformat(), "values": {"Close": 50.0}},
        {"time": t_mid, "seen_at": SEEN.isoformat(), "values": {"Close": 100.0}},
        {
            "time": "2020-01-02T11:00:00+00:00",
            "seen_at": SEEN.isoformat(),
            "values": {"Close": None},
        },
        {
            "time": "2020-01-02T12:00:00+00:00",
            "seen_at": SEEN.isoformat(),
            "values": {"Close": 0.0},
        },
        {"time": t_flag, "seen_at": SEEN.isoformat(), "values": {"Close": 200.0}},
    ]
    out = suspect_data.replace_bars(lines, {date(2020, 1, 3)})
    assert out[-1]["values"]["Close"] == 100.0


def test_fmt_formats_values_and_none():
    assert (
        suspect_bars._fmt(suspect_bars.Outcome(2, 0.71, 0.998, "paper trade"))
        == "2 replaced -> Sharpe 0.71, DSR 0.998, verdict paper trade"
    )
    assert (
        suspect_bars._fmt(suspect_bars.Outcome(0, None, None, "rejected"))
        == "0 replaced -> Sharpe n/a, DSR n/a, verdict rejected"
    )


def _rerun(reg, recs, strat, at, settings, family):
    """One suspect-bar rerun, simulated and then judged, of a strategy holding ES."""
    rerun = suspect_bars._simulate_rerun(reg, recs, strat, lambda _d, _n: {"ES": 1.0}, at,
                                         settings, 1)  # fmt: skip
    return suspect_bars.judged_rerun(rerun, strat, at, settings, family, True)


def test_rerun_passes_case_fields_horizon_maker_and_k_slice(monkeypatch):
    reg = _mini_registry(with_contract=True, with_peer=False)
    strat = Strategy(
        id="fut-weekly",
        name="Weekly ES",
        status="paper trade",
        description="Weekly ES",
        tickers=("ES",),
        datasets=(),
        horizon="weekly",
        parameters={},
        rule=None,
        benchmark="cash",
        source="asness-2012",
        leverage=1.5,
    )
    reg2 = Registry(
        datasets=reg.datasets,
        tickers=reg.tickers,
        strategies={"fut-weekly": strat},
        portfolios={},
    )
    days = _trading_days(80)
    rets = [0.004 if i % 2 == 0 else 0.002 for i in range(79)]
    es_src = Source("yahoo-finance", "ES=F")
    es_lines = _series_from_returns(days, rets)
    # Give each bar a slight intraday dip so resting maker buy orders trade through
    for row in es_lines:
        row["values"]["Low"] = row["values"]["Close"] * 0.99
    bill_lines = [
        {"time": d.isoformat(), "seen_at": d.isoformat(), "values": {"value": 2.0}} for d in days
    ]
    recs = {es_src: es_lines, RISK_FREE: bill_lines}
    custom_feed = lambda records, at, delay=None: suspect_bars.consistent(records, at, delay)  # noqa: E731
    settings = Settings(VENUES["ibkr-us-stocks"], "uk", maker=True, feed=custom_feed)

    seen_cases: list[Any] = []
    seen_sim: list[tuple[Any, Any, Any]] = []
    seen_k: list[Any] = []
    seen_feeds: list[Any] = []
    seen_sources: list[Any] = []
    real_judge = suspect_bars.judge
    real_sim = harness.simulate
    real_versus = suspect_bars._versus
    real_policy = harness.strategy_policy

    def spy_judge(case):
        seen_cases.append(case)
        return real_judge(case)

    seen_runs: list[Any] = []

    def spy_sim(m, pol, venue, capital, horizon=None, *, maker=False, max_gross=1.0):
        seen_sim.append((horizon, maker, max_gross))
        res = real_sim(m, pol, venue, capital, horizon, maker=maker, max_gross=max_gross)
        seen_runs.append(res)
        return res

    def spy_versus(run, runs, st, k):
        seen_k.append(k)
        return real_versus(run, runs, st, k)

    def spy_policy(reg_arg, strat_arg, rec_arg, targ_arg, feed=None):
        seen_feeds.append(feed)
        return real_policy(reg_arg, strat_arg, rec_arg, targ_arg, feed)

    def spy_judged(ed, src, ts):
        seen_sources.append(src)
        return 5, ()

    monkeypatch.setattr(suspect_bars, "judge", spy_judge)
    monkeypatch.setattr(harness, "simulate", spy_sim)
    monkeypatch.setattr(suspect_bars, "_versus", spy_versus)
    monkeypatch.setattr(harness, "strategy_policy", spy_policy)
    monkeypatch.setattr(suspect_bars.edges, "judged", spy_judged)

    # A pre-sliced family (74 periods = 79 - 5): judged_rerun does not slice it again
    pre_sliced = ([[0.001] * 74], 0.01)
    out = _rerun(reg2, recs, strat, SEEN, settings, pre_sliced)
    assert seen_sim[0] == ("weekly", True, 1.5)
    assert seen_k == [5]
    assert seen_feeds == [custom_feed]
    assert seen_sources == ["asness-2012"]
    assert len(seen_cases) == 1
    c = seen_cases[0]
    assert (c.kind, c.unit) == ("strategies", "fut-weekly")
    assert c.end == days[-1].isoformat()
    assert c.start == seen_runs[0].times[0] and c.cash_benchmark is True  # benchmark: cash
    assert c.block == min(5, len(c.rows[-1]))
    assert c.lags == min(5, len(c.rows[-1]) - 1)
    assert c.exposure is not None and c.exposure > 0
    assert c.bills is not None and len(c.bills) == len(c.rows[-1])
    assert out.replaced == 1
    # Verify exact annualisation uses 86400s/day
    run0 = seen_runs[0]
    expected_years = (
        datetime.fromisoformat(run0.times[-1]) - datetime.fromisoformat(run0.times[0])
    ).total_seconds() / (suspect_bars.YEAR * 86400.0)
    expected_sr = suspect_bars.labels.summary(run0.returns, expected_years, run0.bills)["sharpe"]
    assert out.sharpe == pytest.approx(expected_sr, rel=1e-7)

    # Callable family with short judged window (n = 3 < 5) checks times arg and n = len - k
    seen_fam_times: list[Any] = []

    def fam_cb(ts, rs, bs):
        seen_fam_times.append(ts)

    monkeypatch.setattr(suspect_bars.edges, "judged", lambda _e, _s, _t: (76, ()))
    _rerun(reg2, recs, strat, SEEN, settings, fam_cb)
    assert seen_fam_times and len(seen_fam_times[0]) == 3
    assert seen_cases[-1].block == 3
    assert seen_cases[-1].lags == 2


def test_a_rerun_s_benchmarks_read_the_registry(monkeypatch):
    # The named benchmark is a registry ticker, so the rerun passes the registry on (#3196).
    reg = _mini_registry(with_contract=True, with_peer=False)
    strat = reg.strategies["fut-long"]
    days = _trading_days(20)
    recs = {Source("yahoo-finance", "ES=F"): _series_from_returns(days, [0.001] * 19)}
    seen = []
    real = suspect_bars.named_runs
    monkeypatch.setattr(suspect_bars, "named_runs", lambda r, *a: seen.append(r) or real(r, *a))
    settings = Settings(VENUES["ibkr-us-stocks"], "uk")
    rerun = suspect_bars._simulate_rerun(reg, recs, strat, lambda _d, _n: {"ES": 1.0}, SEEN,
                                         settings, 2)  # fmt: skip
    assert seen == [reg] and rerun.replaced == 2 and rerun.benchmarks
