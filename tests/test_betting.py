"""Tests for the sports-betting evaluator, checks, and Dixon–Coles strategy (#742)."""

# Reads data: open_familyoffice/strategies

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import autoeval, tick
from open_familyoffice.betting import betting, betting_checks
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.data.markets import football
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.strategies.football.pricing import dixon_coles_football as dcf
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

NOW = datetime(2026, 1, 10, tzinfo=UTC)


def _match(
    day: date,
    home: str,
    away: str,
    hg: int | None,
    ag: int | None,
    pre: tuple[float, float, float] | None = (2.10, 3.40, 3.60),
    closing: tuple[float, float, float] | None = (2.00, 3.50, 3.80),
    book: str = "Avg",
    close_book: str = "PS",
    division: str = "E0",
) -> betting.Match:
    odds: dict[str, float] = {}
    if pre is not None:
        for o, p in zip(betting.OUTCOMES, pre, strict=True):
            odds[f"{book}.pre.{o}"] = p
    if closing is not None:
        for o, p in zip(betting.OUTCOMES, closing, strict=True):
            odds[f"{close_book}.closing.{o}"] = p
    return betting.Match(division, "2425", day, home, away, hg, ag, odds)


def _strategy(
    sid: str = "dixon-coles-football",
    params: dict | None = None,
    tickers: tuple[str, ...] = ("E0",),
) -> Strategy:
    return Strategy(
        sid,
        "Test Betting",
        "Test betting strategy.",
        "daily",
        "prelive",
        tickers,
        (),
        params or {},
        benchmark="cash",
    )


def _registry(strategy: Strategy) -> Registry:
    ds = Dataset(
        "football-data",
        "football-data",
        "Football match table",
        "football-data.co.uk",
        "https://www.football-data.co.uk/data.php",
        "free",
        ("daily",),
        "free",
        "derived",
    )
    tickers = {
        t: Ticker(
            t,
            t,
            "sports betting",
            "football-data.co.uk",
            True,
            "GBP",
            (Source("football-data", t),),
        )
        for t in strategy.tickers
    }
    return Registry({"football-data": ds}, tickers, {strategy.id: strategy}, {})


def _bills(days: list[date], rate: float = 4.0) -> list[dict]:
    return [
        {
            "time": datetime(d.year, d.month, d.day, tzinfo=UTC).isoformat(),
            "seen_at": datetime(d.year, d.month, d.day, tzinfo=UTC).isoformat(),
            "values": {"value": rate},
        }
        for d in days
    ]


def test_match_helpers_outcomes_three_way_and_blind():
    m = _match(date(2025, 1, 5), "A", "B", 2, 1)
    assert m.key == ("2025-01-05", "A", "B")
    assert m.outcome == 0
    assert _match(date(2025, 1, 5), "A", "B", 1, 1).outcome == 1
    assert _match(date(2025, 1, 5), "A", "B", 0, 2).outcome == 2
    assert _match(date(2025, 1, 5), "A", "B", None, 1).outcome is None
    assert m.three_way("Avg", football.PRE) == (2.10, 3.40, 3.60)
    assert m.three_way("Missing", football.PRE) is None
    bad = betting.Match(
        "E0",
        "2425",
        date(2025, 1, 5),
        "A",
        "B",
        1,
        0,
        {"Avg.pre.H": 1.0, "Avg.pre.D": 3.0, "Avg.pre.A": 3.0},
    )
    assert bad.three_way("Avg", football.PRE) is None
    blind = m.blind()
    assert blind.home_goals is None and blind.away_goals is None
    assert all(".pre." in k for k in blind.odds) and not any(".closing." in k for k in blind.odds)


def test_replay_and_evaluate_produce_verdict_scores_clv_and_benchmarks():
    start = date(2025, 1, 1)
    # Include two matches on day 0 (same calendar date) and one without closing odds.
    matches = [
        _match(start, "A", "B", 2, 1),
        _match(start, "C", "D", 2, 0, closing=None),
        *[
            _match(start + timedelta(days=i), "A", "B", 2 if i % 2 == 0 else 0, 1)
            for i in range(1, 12)
        ],
    ]

    def simple_step(history, upcoming, params, state):
        fcs = [
            betting.Forecast(
                m.key,
                (0.55, 0.25, 0.20),
                (betting.Bet(0, 1.0, "Avg", m.odds["Avg.pre.H"]),),
            )
            for m in upcoming
        ]
        return fcs, (state or 0) + 1

    strat = _strategy(params={"bookmaker": "Avg", "unit_stake": 0.05})
    bills = _bills([start + timedelta(days=i) for i in range(12)])
    ev = betting.evaluate(strat, matches, simple_step, NOW, bill_records=bills)
    assert ev.verdict in ("rejected", "candidate", "paper trade")
    assert len(ev.series) == 12
    # The excess check's test reads calendar months, not each day as a month (#3583).
    check = next(c for c in ev.checks if c.name == "excess after costs and tax")
    assert "over 1 month(s)" in check.reason
    assert len(ev.exposures) == 12 and any(x > 0 for x in ev.exposures)  # each day's stake (#3483)
    # The record keeps its bills, the cash benchmark's returns, as the harness's do (#1534).
    assert ev.bills == tuple(r[2] for r in ev.series) and max(ev.bills) > 0
    assert ev.metrics["bets"].value == 13.0
    assert ev.metrics["costs"].value > 0.0
    assert ev.metrics["log score"].value > 0.0
    assert ev.metrics["closing log score"].value > 0.0
    assert ev.metrics["brier score"].value > 0.0
    assert ev.metrics["closing brier score"].value > 0.0
    assert "clv" in ev.metrics and "clv beat rate" in ev.metrics
    assert "random null roi" in ev.metrics and "favourite roi" in ev.metrics
    assert "mean margin" in ev.metrics
    # ρ̂₁ of the excess beside the Sharpe ratio, and in MinTRL's error (#2745).
    from open_familyoffice.costs import cash
    from open_familyoffice.evaluation.stats.metrics import (
        lag1,
        min_track_record,
        moments,
        sharpe_ratio,
    )

    returns = [r[1] for r in ev.series]
    assert ev.metrics["autocorrelation"].value == pytest.approx(
        lag1(cash.excess(returns, ev.bills))
    )
    rho = lag1(returns)
    assert rho != 0.0
    assert ev.metrics["min track record"].value == pytest.approx(
        min_track_record(sharpe_ratio(returns), *moments(returns), rho=rho)
    )
    names = {c.name: c for c in ev.checks}
    assert names["look-ahead oracle"].passed is True
    assert "log score vs closing" in names and "brier score vs closing" in names
    assert "closing line value" in names and "betting benchmarks" in names
    assert "betting margin" in names
    # A losing run (Sharpe <= 0) omits min track record.
    losing = [_match(start + timedelta(days=i), "A", "B", 0, 2 if i else 1) for i in range(6)]
    ev_loss = betting.evaluate(strat, losing, simple_step, NOW)
    assert "min track record" not in ev_loss.metrics
    assert ev_loss.bills == ()  # no bill records: no bills


def test_planted_oracle_catches_leaked_goals_or_closing_odds():
    start = date(2025, 1, 1)
    matches = [_match(start + timedelta(days=i), "A", "B", 1, 0) for i in range(6)]

    def step(history, upcoming, params, state):
        fcs = [
            betting.Forecast(
                m.key,
                (0.60, 0.20, 0.20),
                (betting.Bet(0, 1.0, "Avg", m.odds["Avg.pre.H"]),),
            )
            for m in upcoming
        ]
        return fcs, state

    # Leaking the unblinded Match exposes goals and closing odds; oracle rejects the run.
    ev = betting.evaluate(_strategy(), matches, step, NOW, feed_blind=lambda m: m)
    assert ev.verdict == "rejected"
    oracle = next(c for c in ev.checks if c.name == "look-ahead oracle")
    assert oracle.passed is False
    # Also verify _oracle_probe rejects future history and closing-only leaks directly.
    m0 = matches[0]
    assert betting._oracle_probe([m0], [m0.blind()], m0.played) is False
    closing_only = betting.Match(
        "E0", "2425", m0.played, "A", "B", None, None, {"PS.closing.H": 2.0}
    )
    assert betting._oracle_probe([], [closing_only], m0.played) is False


def test_bet_validation_edge_cases_and_min_active_dates():
    m = _match(date(2025, 1, 1), "A", "B", 2, 0)
    with pytest.raises(ValueError, match="invalid bet"):
        betting._settle_bet(betting.Bet(3, 1.0, "Avg", 2.10), m, 100.0, None)
    with pytest.raises(ValueError, match="invalid bet"):
        betting._settle_bet(betting.Bet(0, 0.0, "Avg", 2.10), m, 100.0, None)
    with pytest.raises(ValueError, match="do not match pre-match price"):
        betting._settle_bet(betting.Bet(0, 1.0, "Avg", 9.99), m, 100.0, None)
    # A bookmaker with only one outcome priced (no full 3-way) settles with vig = 0.0.
    partial = betting.Match("E0", "2425", date(2025, 1, 1), "A", "B", 2, 0, {"Solo.pre.H": 2.5})
    pnl, vig, u_pnl, clv = betting._settle_bet(
        betting.Bet(0, 1.0, "Solo", 2.5), partial, 100.0, None
    )
    assert (
        pnl == pytest.approx(150.0) and vig == 0.0 and u_pnl == pytest.approx(1.5) and clv is None
    )
    # Fewer than 2 active forecast dates raises ValueError.
    with pytest.raises(ValueError, match="at least 2"):
        betting.replay([m], lambda h, u, p, s: ([], s), {})


def test_replay_handles_ruin_no_closing_odds_and_single_score():
    start = date(2025, 1, 1)
    # All away wins while betting home with 100% stake causes ruin on day 1.
    m1 = _match(start, "A", "B", 0, 2, pre=(2.0, 3.5, 3.5), closing=(2.0, 3.5, 3.5))
    m2 = _match(start + timedelta(days=1), "A", "B", 0, 2, pre=None, closing=None)
    m3 = _match(start + timedelta(days=2), "A", "B", 1, 0, pre=(2.0, 3.5, 3.5), closing=None)

    def all_in(history, upcoming, params, state):
        fcs = []
        for m in upcoming:
            bets = (
                (
                    betting.Bet(0, 1.0, "Avg", m.odds["Avg.pre.H"]),
                    betting.Bet(0, 1.0, "Avg", m.odds["Avg.pre.H"]),
                )
                if "Avg.pre.H" in m.odds
                else ()
            )
            fcs.append(betting.Forecast(m.key, (0.5, 0.25, 0.25), bets))
        # Also include a bogus key to ensure replay skips unmatched keys cleanly.
        fcs.append(betting.Forecast(("1999-01-01", "X", "Y"), (0.5, 0.25, 0.25), ()))
        return fcs, state

    rep = betting.replay([m1, m2, m3], all_in, {}, capital=100.0, unit_stake=1.0)
    assert rep.bets == 1 and rep.returns[0] == pytest.approx(-1.0)
    assert rep.returns[1] == 0.0 and rep.exposures[1] == 0.0
    # Single-observation proper score and CLV produce mean without DM checks or SE.
    sm, sc = betting_checks.score_reports(rep)
    assert "log score" in sm and "log score diff" not in sm
    assert betting_checks.mean_estimate([0.1]).se is None
    assert not any(c.name == "log score vs closing" for c in sc)
    # Empty scores return no score metrics or checks.
    empty_rep = betting.Replay(
        (), (), (), (0, 0), (), 0.0, 0, 0.0, (), (), (), (), (), (), (), (), (), True
    )
    assert betting_checks.score_reports(empty_rep) == ({"bets": Estimate(0.0)}, ())


def test_dixon_coles_football_strategy_and_sizing_modes():
    start = date(2023, 8, 1)
    teams = ["Strong", "Mid", "Weak"]
    matches: list[betting.Match] = []
    day = 0
    for rnd in range(18):
        for i, h in enumerate(teams):
            for j, a in enumerate(teams):
                if i == j:
                    continue
                hg = 3 if h == "Strong" else 1 if h == "Mid" else 0
                ag = 0 if a == "Weak" else 1
                # No odds for first 2 rounds, then generous odds so bets trigger.
                pre = None if rnd < 2 else (2.50, 3.40, 3.60)
                closing = None if rnd < 2 else (1.90, 3.60, 4.20)
                matches.append(_match(start + timedelta(days=day), h, a, hg, ag, pre, closing))
                day += 2
    # Add an unseen team fixture and a no-odds fixture on the same day after warmup.
    matches.append(_match(start + timedelta(days=day), "BrandNew", "Strong", 0, 2))
    matches.append(
        _match(start + timedelta(days=day), "Strong", "Mid", 2, 1, pre=None, closing=None)
    )

    strat_unit = _strategy(
        params={
            "xi": 0.0065,
            "threshold": 1.05,
            "bookmaker": "Avg",
            "sizing": "unit",
            "min_half_weeks": 5.0,
            "refit_days": 14,
        }
    )
    ev = betting.evaluate(strat_unit, matches, dcf.step, NOW)
    assert ev.metrics["bets"].value > 0
    assert ev.metrics["clv"].value > 0

    strat_kelly = _strategy(
        params={
            "xi": 0.0065,
            "threshold": 1.05,
            "bookmaker": "Avg",
            "sizing": "kelly",
            "kelly_fraction": 0.25,
            "min_half_weeks": 5.0,
            "refit_days": 14,
        }
    )
    ev_k = betting.evaluate(strat_kelly, matches, dcf.step, NOW)
    assert ev_k.metrics["bets"].value > 0
    # Zero kelly_fraction produces zero-size stakes that are not placed as bets.
    strat_zero_k = _strategy(
        params={
            "xi": 0.0065,
            "threshold": 1.05,
            "bookmaker": "Avg",
            "sizing": "kelly",
            "kelly_fraction": 0.0,
            "min_half_weeks": 5.0,
            "refit_days": 14,
        }
    )
    assert betting.evaluate(strat_zero_k, matches, dcf.step, NOW).metrics["bets"].value == 0.0
    with pytest.raises(ValueError, match="sizing"):
        dcf._stake(0.6, 2.0, "unknown", 0.25)
    assert dcf._stake(0.6, 2.5, "unit", 0.25) == pytest.approx(1.0)
    assert dcf._stake(0.6, 2.5, "kelly", 0.25) == pytest.approx(((0.6 * 2.5 - 1.0) / 1.5) * 0.25)
    assert dcf.step([], [], {}, None) == ([], dcf._State(None, (), 0, None))

    # Strict threshold boundary (> not >=) and state preservation across no-odds dates.
    _, fitted = dcf.step(
        matches[:24],
        [matches[24].blind()],
        {"min_half_weeks": 1.0, "refit_days": 30},
        None,
    )
    assert fitted.model is not None and fitted.last_fit == matches[24].played
    assert fitted.seen == 24
    # History containing only unplayed matches (no goals) yields empty results cleanly.
    unplayed = _match(date(2024, 1, 1), "A", "B", None, None)
    assert dcf.step([unplayed], [unplayed], {"min_half_weeks": 1.0}, None)[0] == []
    # _pre_prices falls back to PRE_BOOKS when preferred book is absent.
    b365_only = _match(date(2024, 1, 1), "A", "B", 1, 0, pre=(2.1, 3.3, 3.7), book="B365")
    assert betting._pre_prices(b365_only, "Avg") == ("B365", (2.1, 3.3, 3.7))
    m_bound = _match(matches[24].played + timedelta(days=3), "Strong", "Weak", None, None)
    probs = dcf.dixon_coles.predict(fitted.model, "Strong", "Weak")
    assert probs is not None
    prices = m_bound.three_way("Avg", football.PRE)
    assert prices is not None
    exact_fc = dcf._match_forecast(fitted.model, m_bound, "Avg", probs[0] * prices[0], "unit", 0.25)
    assert exact_fc is not None and all(b.outcome != 0 for b in exact_fc.bets)
    no_odds_day = _match(
        matches[24].played + timedelta(days=2), "Strong", "Weak", None, None, pre=None, closing=None
    )
    fcs_empty, after_gap = dcf.step(
        matches[:24], [no_odds_day], {"min_half_weeks": 1.0, "refit_days": 30}, fitted
    )
    assert fcs_empty == [] and after_gap.last_fit == fitted.last_fit

    # Replay zero-bet costs, sub-1.0 positive capital, mean_estimate SE, and zero-bet benchmarks.
    two_days = [
        _match(date(2024, 3, 1), "A", "B", 2, 0),
        _match(date(2024, 3, 8), "B", "A", 1, 1),
    ]
    rep_none = betting.replay(
        two_days,
        lambda h, u, p, s: ([betting.Forecast(u[0].key, (0.5, 0.25, 0.25), ())], None),
        {},
    )
    assert rep_none.costs == 0.0 and rep_none.bets == 0
    zero_metrics, zero_checks = betting_checks.score_reports(rep_none)
    assert "roi" not in zero_metrics
    assert any(c.name == "betting benchmarks" for c in zero_checks)
    rep_small = betting.replay(
        two_days,
        lambda h, u, p, s: (
            [betting.Forecast(u[0].key, (0.5, 0.25, 0.25), (betting.Bet(0, 1.0, "Avg", 2.10),))],
            None,
        ),
        {},
        capital=0.5,
    )
    assert rep_small.bets == 2 and rep_small.costs > 0.0
    est = betting_checks.mean_estimate([0.0, 2.0, 0.0, 2.0, 0.0, 2.0])
    assert est.se is not None and est.se < 0.6


def test_load_matches_names_each_division_with_no_file_and_reads_none(tmp_path: Path):
    """A division with no file stops the run, in place of dropping its matches (#1558)."""
    (tmp_path / football.MATCHES).mkdir()
    (tmp_path / football.MATCHES / "E0.jsonl").write_text("", encoding="utf-8")
    assert betting.load_matches(tmp_path, ["E0"], NOW) == []
    where = tmp_path / football.MATCHES
    with pytest.raises(FileNotFoundError) as caught:
        betting.load_matches(tmp_path, ["D1", "E0", "SP1"], NOW)
    assert str(caught.value) == f"no match file in {where} for D1, SP1"


def test_betting_loads_matches_autoeval_and_skips_tick_pulls(tmp_path: Path):
    strat = _strategy(params={"min_half_weeks": 1.0, "threshold": 1.05, "refit_days": 7})
    reg = _registry(strat)
    assert betting.is_betting(reg, strat) is True
    assert betting.step_for(strat) is dcf.step
    assert betting.step_for(_strategy("football-pi-ratings")) is not None
    assert betting.step_for(_strategy("own")) is None
    assert betting.step_for(_strategy("no-such-betting-module")) is None
    # Tick does not try to pull football-data match tables as bar series.
    needs = tick._active_needs(reg)
    assert all(src.dataset != "football-data" for src, _ in needs)

    store = Store(tmp_path)
    assert autoeval.missing(reg, store, strat) == ["football-data/E0"]
    # Save synthetic E0 matches into the store and evaluate through autoeval.evaluate_one.
    rows = []
    start = date(2024, 1, 1)
    for k in range(16):
        h, a = ("A", "B") if k % 2 == 0 else ("B", "A")
        rows.append(
            {
                "division": "E0",
                "season": "2324",
                "date": (start + timedelta(days=k * 3)).isoformat(),
                "kickoff": None,
                "home": h,
                "away": a,
                "home_goals": 2 if h == "A" else 0,
                "away_goals": 1,
                "odds": {
                    "Avg.pre.H": 2.4,
                    "Avg.pre.D": 3.4,
                    "Avg.pre.A": 3.5,
                    "PS.closing.H": 2.1,
                    "PS.closing.D": 3.5,
                    "PS.closing.A": 3.8,
                },
            }
        )
    football.save(tmp_path, "E0", rows, NOW)
    store.record(
        RISK_FREE,
        [Bar(datetime(2024, 1, 1, tzinfo=UTC).isoformat(), {"value": 4.0})],
        datetime(2024, 1, 2, tzinfo=UTC),
    )
    assert autoeval.missing(reg, store, strat) == []
    ev = autoeval.evaluate_one(reg, store, strat, NOW)
    assert ev.unit == strat.id and ev.fingerprint is not None
    assert any(b > 0.0 for _, _, b in ev.series)
    checks_by_name = {c.name: c for c in ev.checks}
    assert checks_by_name["risk-free rate"].passed is True
    assert isinstance(checks_by_name["brier score vs closing"].passed, bool)
    # A second run of one version is the same trial, and another version is a new one (#3954).
    assert (ev.trials, autoeval.evaluate_one(reg, store, strat, NOW).trials) == (1, 1)
    other = replace(strat, parameters={**strat.parameters, "note": 1})
    assert autoeval.evaluate_one(reg, store, other, NOW).trials == 2
    # Missing step() module raises ValueError in autoeval.evaluate_one.
    bad = _strategy("no-such-betting-module")
    with pytest.raises(ValueError, match="no betting step"):
        autoeval.evaluate_one(_registry(bad), store, bad, NOW)
    # Family argument passed as a plain tuple works too.
    matches = betting.load_matches(tmp_path, ["E0"], NOW)
    family_rows = [[0.0] * len(ev.series)]
    ev_fam = betting.evaluate(strat, matches, dcf.step, NOW, family=(family_rows, 0.01))
    assert ev_fam.trials == 2
    # A family function gets the run's times, returns and bills (#1562).
    given = []
    ev_of = betting.evaluate(
        strat, matches, dcf.step, NOW, family=lambda *run: given.append(run) or (family_rows, 0.01)
    )
    ((times, returns, run_bills),) = given
    assert ev_of.trials == 2 and len(times) == len(returns) and run_bills == ev_of.bills


def _bet_home(history, upcoming, params, state):
    fcs = [betting.Forecast(m.key, (0.55, 0.25, 0.20),
                            (betting.Bet(0, 1.0, "Avg", m.odds["Avg.pre.H"]),))
           for m in upcoming]  # fmt: skip
    return fcs, state


@pytest.mark.parametrize(("days", "blocks"), [(16, 16), (15, None), (3, None)])
def test_evaluate_judges_its_excess_over_cash_with_its_exposure(monkeypatch, days, blocks):
    from open_familyoffice.evaluation import verdict

    seen = []
    monkeypatch.setattr(betting, "judge", lambda case: seen.append(case) or verdict.judge(case))
    start = date(2025, 1, 1)
    matches = [_match(start + timedelta(days=i), "A", "B", i % 2, 1) for i in range(days)]
    ev = betting.evaluate(_strategy(params={"unit_stake": 0.05, "bookmaker": "Avg"}), matches,
                          _bet_home, NOW, bill_records=_bills([start]), seed=3)  # fmt: skip
    (case,) = seen
    assert (case.kind, ev.kind) == ("strategies", "strategies")
    assert (case.start, case.end) == (ev.series[0][0], ev.series[-1][0])
    assert case.cash_benchmark is True  # StepM on r − b, the excess over cash (#961)
    assert case.bills == ev.bills and max(case.bills) > 0  # the PSR and DSR over them (#1562)
    # Its mean gross exposure: one bet a day, of the strategy's unit stake, not the default.
    assert case.exposure == pytest.approx(0.05, rel=0.2)
    assert ev.metrics["mean gross exposure"].value == case.exposure
    assert (case.seed, case.lags, case.block) == (3, min(5, days - 1), min(5, days))
    assert case.variance == 0.0 and len(case.rows) == 1  # no family: one trial
    assert len(case.benchmark) == days and case.pbo_blocks == blocks


def test_betting_null_matches_price_range_and_bet_count():
    with pytest.raises(ValueError, match="reps must be at least 1"):
        betting_checks.betting_null([2.0], [1.0], [1.0], [(2.0, 1.0)], reps=0)
    assert betting_checks.betting_null([], [], [], [(2.0, 1.0)]) is None
    assert betting_checks.betting_null([2.0], [1.0], [1.0], []) is None
    assert betting_checks.betting_null([2.0], [0.0], [0.0], [(2.0, 1.0)]) is None

    # Pool has winning favourites (1.20), losing underdogs (2.50), nearby 3.00, and longshots.
    # A strategy betting in [2.40, 2.60] must be compared only against that price range.
    pool = (
        [(1.20, 0.20)] * 20
        + [(2.50, -1.0)] * 20
        + [(2.50, 1.50)] * 2
        + [(3.00, 20.0)] * 20
        + [(8.00, 7.00)] * 20
    )
    res = betting_checks.betting_null([2.50] * 4, [1.0] * 4, [1.50] * 4, pool, reps=200, seed=5)
    assert res is not None
    null_mean, null_se, pct, pval = res
    assert null_mean < 0.0  # reflects [2.40, 2.60] pool, not the winning 1.20 or 8.00 outcomes
    assert null_se > 0.0 and pct == pytest.approx(1.0) and pval == pytest.approx(1 / 201)

    # Narrow exact match triggers 10% widening; tiny pool falls back to full pool and replacement.
    widen = betting_checks.betting_null(
        [2.00], [1.0], [1.0], [(2.10, -1.0)] * 12 + [(5.00, 4.0)] * 12, reps=1, seed=0
    )
    assert widen is not None and widen[0] == pytest.approx(-1.0) and widen[1] == 0.0
    fallback = betting_checks.betting_null(
        [2.00, 2.00, 2.00], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [(5.00, -1.0)], reps=10, seed=0
    )
    assert fallback is not None and fallback[0] == pytest.approx(-1.0)


def test_betting_evaluate_reports_in_market_capital_efficiency_and_pool_candidate():
    from open_familyoffice.evaluation import exposure_benchmark
    from open_familyoffice.evaluation import in_market as im

    start = date(2025, 1, 1)
    # 210 match days, 7 months: the excess check's monthly test needs 6 (#3583). The strategy
    # bets on its 15 winning days at a tiny stake. Its mean gross exposure is < 1%, but it
    # beats the null.
    # From protocol 12 a betting run is judged on its bets, not its exposure (#3123).
    win_days = set(range(10, 210, 14))
    matches = [
        _match(
            start + timedelta(days=i),
            "A",
            "B",
            2 if i in win_days else 0,
            1,
            pre=(2.50 + 0.05 * (i % 3), 3.40, 3.20),
        )
        for i in range(210)
    ]

    def selective_step(history, upcoming, params, state):
        fcs = []
        for m in upcoming:
            idx = (m.played - start).days
            bets = (betting.Bet(0, 1.0, "Avg", m.odds["Avg.pre.H"]),) if idx in win_days else ()
            fcs.append(betting.Forecast(m.key, (0.5, 0.25, 0.25), bets))
        return fcs, state

    strat = _strategy(params={"bookmaker": "Avg", "unit_stake": 0.01})
    bills = _bills([start + timedelta(days=i) for i in range(210)])
    ev = betting.evaluate(strat, matches, selective_step, NOW, bill_records=bills, seed=1)
    checks = {c.name: c for c in ev.checks}
    assert ev.metrics["mean gross exposure"].value < 0.01 and ev.at == NOW.isoformat()
    assert ev.verdict == "paper trade" and checks["position"].passed is True
    assert checks["position"].reason.startswith(f"it placed {len(win_days)} bet(s)")
    assert checks[im.POOL_CHECK].passed is True
    assert ev.metrics["capital efficiency"].value > 0
    assert ev.metrics["random null roi"].se is not None and ev.metrics["random null roi"].se > 0
    assert ev.metrics[im.IN_PERIODS].value == float(len(win_days))
    assert ev.metrics[im.IN_SHARPE].se is not None
    assert ev.metrics[exposure_benchmark.NULL_P].value <= 0.05
    bench_reason = checks["betting benchmarks"].reason
    assert "price-matched random-bet null" in bench_reason
    assert "mean margin" in bench_reason and "favourite" in bench_reason
    # Zero-bet replay falls back to all-match random_rois under "random null roi".
    no_bets_rep = betting.Replay(
        ("2025-01-01T00:00:00+00:00", "2025-01-02T00:00:00+00:00"),
        (0.0, 0.0), (), (0, 0), (0.0, 0.0), 0.0, 0, 0.0, (), (), (), (), (), (),
        (-0.08, -0.04), (0.05, 0.05), (-0.02, -0.02), True,
    )  # fmt: skip
    no_bets_m, _ = betting_checks.score_reports(no_bets_rep, seed=0)
    assert no_bets_m["random null roi"].value == pytest.approx(-0.06)

    # Replay with bets and pool_outcomes but no random_rois still emits betting benchmarks check.
    bare_rep = betting.Replay(
        ("2025-01-01T00:00:00+00:00", "2025-01-02T00:00:00+00:00"),
        (0.01, 0.0),
        (),
        (0, 0),
        (0.01, 0.0),
        0.0,
        1,
        1.0,
        (1.5,),
        (),
        (),
        (),
        (),
        (),
        (),
        (),
        (),
        True,
        (2.5,),
        (1.0,),
        ((2.5, -1.0), (2.5, -1.0)),
    )
    sm, sc = betting_checks.score_reports(bare_rep, seed=0)
    assert sm["roi"].value == pytest.approx(1.5)
    assert exposure_benchmark.NULL_P in sm
    assert any(c.name == "betting benchmarks" and "mean margin" not in c.reason for c in sc)

    # Default bookmaker is Avg, state carries across days, and 100% staked cash earns no bill rate.
    two_books = []
    for i in range(3):
        m = _match(start + timedelta(days=i), "A", "B", 2, 0, pre=(2.0, 3.5, 3.5), book="Avg")
        odds_both = dict(m.odds) | {"PS.pre.H": 1.5, "PS.pre.D": 4.0, "PS.pre.A": 5.0}
        two_books.append(
            betting.Match(m.division, m.season, m.played, m.home, m.away, 2, 0, odds_both)
        )

    def stateful_all_in(history, upcoming, params, state):
        step_n = (state or 0) + 1

        def bets_for(m):
            return (betting.Bet(0, 1.0, "Avg", m.odds["Avg.pre.H"]),) if step_n >= 2 else ()

        return [betting.Forecast(m.key, (0.5, 0.25, 0.25), bets_for(m)) for m in upcoming], step_n

    rep_state = betting.replay(
        two_books,
        stateful_all_in,
        {},
        bill_records=_bills([start + timedelta(days=i) for i in range(3)], rate=36.0),
        capital=100.0,
        unit_stake=1.0,
    )
    # Pool uses Avg (2.0), not PS (1.5); state carried so days 2 and 3 placed bets.
    assert (2.0, 1.0) in rep_state.pool_outcomes and (1.5, 0.5) not in rep_state.pool_outcomes
    assert rep_state.bets == 2
    # On day 2, 100% of equity is staked, so idle cash is 0 and bill rate adds nothing.
    assert rep_state.returns[1] == pytest.approx(1.0)


def test_the_extra_reports_use_the_seed_and_charge_capital_efficiency_over_the_bills():
    from open_familyoffice.evaluation import exposure_benchmark

    n = 30
    times = tuple(f"2025-01-{d:02d}T00:00:00+00:00" for d in range(1, n + 1))
    returns = tuple(0.004 if i % 3 else -0.002 for i in range(n))
    exposures = tuple(0.5 if i % 2 else 0.0 for i in range(n))
    bills = (0.001,) * n
    outcomes = tuple((2.0 + 0.1 * (i % 5), 1.0 if i % 2 else -1.0) for i in range(40))
    rep = betting.Replay(times, returns, bills, (0, 0), exposures, 0.0, 10, 10.0,
                         (0.1,) * 10, (), (), (), (), (), (), (), (), True,
                         (2.2,) * 10, (1.0,) * 10, outcomes)  # fmt: skip
    seeded, _ = betting_checks.extra_reports(rep, 1000.0, 0.25, seed=7)
    other, _ = betting_checks.extra_reports(rep, 1000.0, 0.25, seed=8)
    scored, _ = betting_checks.score_reports(rep, seed=7)
    assert seeded[exposure_benchmark.NULL_P] == scored[exposure_benchmark.NULL_P]
    assert seeded[exposure_benchmark.NULL_P] != other[exposure_benchmark.NULL_P]
    efficiency = exposure_benchmark.capital_efficiency_metric(returns, exposures, bills, times)
    over_zero = exposure_benchmark.capital_efficiency_metric(returns, exposures, (), times)
    assert seeded["capital efficiency"] == efficiency["capital efficiency"]
    assert efficiency != over_zero  # the bills change it, so the test sees them passed
