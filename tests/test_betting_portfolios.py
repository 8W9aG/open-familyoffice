"""Tests for portfolios of sports-betting strategies (#1529)."""

from __future__ import annotations

import hashlib
import json
import statistics
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

import pytest
from click.testing import CliRunner

from open_familyoffice import backtests, cli, portfolio_weights, units
from open_familyoffice.betting import betting, betting_portfolios
from open_familyoffice.costs import cash
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.evaluation.harness_checks import tax_check
from open_familyoffice.evaluation.stats import metrics
from open_familyoffice.phases import portfolio_backtests
from open_familyoffice.pooling.pool_spec import PoolSpec
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Dataset, Holding, Portfolio, Registry, Source, Strategy, Ticker

NOW = datetime(2026, 1, 10, tzinfo=UTC)


def _day(n: int) -> str:
    """The ISO time of day ``n`` after 2025-01-06, a Monday."""
    return datetime(2025, 1, 6, tzinfo=UTC).replace(day=6 + n).isoformat()


def _rep(times, returns, bills=(), exposures=None, oracle=True, bets=0) -> betting.Replay:
    return betting.Replay(
        tuple(times), tuple(returns), tuple(bills), (0, 0),
        tuple(exposures or [0.0] * len(times)), 0.0, bets, float(bets), (0.0,) * bets, (), (),
        (), (), (), (), (), (), oracle,
    )  # fmt: skip


def _portfolio(weighting=None, window=None, weights=(None, None)) -> Portfolio:
    holdings = tuple(Holding(s, w) for s, w in zip(("a", "b"), weights, strict=True))
    return Portfolio("p", "P", "D", "prelive", holdings, weighting=weighting, window=window)


def _strategy(sid: str, tickers: tuple[str, ...], params=None, horizon="weekly") -> Strategy:
    return Strategy(sid, sid, "D.", horizon, "prelive", tickers, (), params or {},
                    benchmark="cash")  # fmt: skip


def _registry(*strategies: Strategy, portfolio: Portfolio | None = None) -> Registry:
    url = "https://www.football-data.co.uk"
    ds = Dataset("football-data", "football-data", "Matches", "football-data.co.uk", url, "free",
                 ("daily",), "free", "derived")  # fmt: skip
    tickers = {
        d: Ticker(d, d, "sports betting", "f", True, "GBP", (Source("football-data", d),))
        for d in ("E0", "I1")
    }
    tickers |= {
        "SPY": Ticker("SPY", "SPY", "equities", "y", True, "USD", (Source("prices", "SPY"),)),
    }  # fmt: skip
    folios = {portfolio.id: portfolio} if portfolio else {}
    return Registry({"football-data": ds}, tickers, {s.id: s for s in strategies}, folios)


def test_aligned_fills_cash_outside_a_members_dates_and_0_between_them():
    times = [_day(k) for k in range(5)]
    bills = [0.0, 0.1, 0.2, 0.3, 0.4]
    rep = _rep([_day(1), _day(3)], [0.5, -0.2], bills=[0.0, 0.05], exposures=[0.3, 0.6])
    returns, excess, exposures = betting_portfolios.aligned(rep, times, bills)
    assert returns == [0.0, 0.5, 0.0, -0.2, 0.4]
    assert excess == pytest.approx([0.0, 0.5, 0.0, -0.25, 0.0])
    assert exposures == [0.0, 0.3, 0.0, 0.6, 0.0]
    # With three dates, a time between the second and the last is still 0, not cash.
    three = _rep([_day(0), _day(1), _day(3)], [0.1, 0.2, 0.3])
    assert betting_portfolios.aligned(three, times, bills)[0] == [0.1, 0.2, 0.0, 0.3, 0.4]


def test_aligned_treats_a_rounding_excess_as_no_bet_and_reads_no_bills_as_0():
    times = [_day(0), _day(1)]
    rep = _rep(times, [0.01 + 1e-13, 0.02], bills=[0.01, 0.0])
    assert betting_portfolios.aligned(rep, times, [0.0, 0.0])[1] == [0.0, 0.02]
    bare = _rep(times, [0.03, -0.01])
    assert betting_portfolios.aligned(bare, times, [0.5, 0.5])[1] == [0.03, -0.01]


def test_from_returns_keeps_the_fixed_weights_without_a_rule_a_window_or_enough_history():
    fixed = {"a": 0.5, "b": 0.5}
    history = {"a": [0.1, -0.1, 0.2], "b": [0.0, 0.3, -0.2]}
    assert portfolio_weights.from_returns(None, fixed, history, 2) == fixed
    assert portfolio_weights.from_returns("hrp", fixed, history, None) == fixed
    assert portfolio_weights.from_returns("hrp", fixed, {"a": [0.1] * 3, "b": [0.2]}, 2) == fixed
    flat = {"a": [0.0] * 3, "b": [0.0] * 3}
    assert portfolio_weights.from_returns("hrp", fixed, flat, 2) == fixed


def test_from_returns_gives_a_flat_strategy_0_and_weighs_the_rest_by_the_rule():
    fixed = {"a": 0.5, "b": 0.5, "c": 0.0}
    history = {"a": [0.0, 0.1, -0.1, 0.1], "b": [0.0, 0.4, -0.4, 0.4], "c": [0.0] * 4}
    w = portfolio_weights.from_returns("inverse_volatility", fixed, history, 3)
    assert w == pytest.approx({"a": 0.8, "b": 0.2, "c": 0.0})
    # Only the last ``window`` returns count: here a's early swing is out of the window.
    history = {"a": [9.0, 0.1, -0.1], "b": [0.0, 0.2, -0.2]}
    w = portfolio_weights.from_returns("inverse_volatility", {"a": 0.5, "b": 0.5}, history, 2)
    assert w == pytest.approx({"a": 2 / 3, "b": 1 / 3})


def test_combine_rebalances_at_each_new_week_and_lets_the_sleeves_drift_between():
    # Days 0 to 6 are one ISO week, day 7 starts the next.
    times = [_day(0), _day(1), _day(7)]
    members = {"a": ([1.0, 0.0, 0.0], [0.0] * 3, [0.5, 0.5, 0.5]),
               "b": ([0.0, 0.5, 0.5], [0.0] * 3, [0.0, 1.0, 0.0])}  # fmt: skip
    returns, exposures, path = betting_portfolios.combine(_portfolio(), times, "weekly", members)
    # Day 0: 0.5 → 1.0 and 0.5 stay, so +50%. Day 1, drifted to 1.0 and 0.5: b's 0.5 → 0.75.
    # Day 7, rebalanced to 0.875 each: b's 0.875 → 1.3125.
    assert returns == pytest.approx([0.5, 0.25 / 1.5, 0.4375 / 1.75])
    assert exposures == pytest.approx([0.25, 1.0 / 1.5, 0.25])
    # The weights drift with the sleeves: 1.0 of 1.5 on day 1, then back to half each.
    assert path["a"] == pytest.approx([0.5, 2 / 3, 0.5])
    assert path["b"] == pytest.approx([0.5, 1 / 3, 0.5])
    for k, r in enumerate(returns):  # the return is the weighted sum of the sleeves' returns
        assert r == pytest.approx(sum(path[s][k] * members[s][0][k] for s in members))


def test_combine_stops_when_the_bankroll_is_gone():
    times = [_day(0), _day(1)]
    members = {"a": ([-1.0, 0.5], [0.0] * 2, [1.0, 1.0]), "b": ([-1.0, 0.5], [0.0] * 2, [1.0, 1.0])}
    returns, exposures, path = betting_portfolios.combine(_portfolio(), times, "daily", members)
    assert returns == [-1.0, 0.0] and exposures == [1.0, 0.0]
    assert path == {"a": [0.5, 0.0], "b": [0.5, 0.0]}


def test_combine_weighs_by_the_rule_on_the_excess_returns_before_the_rebalance():
    times = [_day(k) for k in range(4)]
    members = {"a": ([0.0, 0.1, -0.1, 0.1], [0.0, 0.1, -0.1, 0.1], [0.0] * 4),
               "b": ([0.0, 0.4, -0.4, 0.4], [0.0, 0.4, -0.4, 0.4], [0.0] * 4)}  # fmt: skip
    folio = _portfolio("inverse_volatility", 3)
    returns, _, path = betting_portfolios.combine(folio, times, "daily", members)
    # Days 0 to 2 have too little history, so equal weights. Day 3 reads days 0 to 2.
    assert returns[:3] == pytest.approx([0.0, 0.25, -0.25])
    assert returns[3] == pytest.approx(0.8 * 0.1 + 0.2 * 0.4)
    assert path["a"][3] == pytest.approx(0.8) and path["b"][3] == pytest.approx(0.2)


def test_evaluate_judges_the_portfolio_against_cash_with_each_sleeve_on_its_calendar():
    days = [date(2025, 1, 6) + timedelta(days=k) for k in range(30)]
    bills = [{"time": datetime(d.year, d.month, d.day, tzinfo=UTC).isoformat(),
              "seen_at": datetime(d.year, d.month, d.day, tzinfo=UTC).isoformat(),
              "values": {"value": 4.0}} for d in days]  # fmt: skip
    a_times = [datetime(d.year, d.month, d.day, tzinfo=UTC).isoformat() for d in days[::2]]
    b_times = [datetime(d.year, d.month, d.day, tzinfo=UTC).isoformat() for d in days[1::3]]
    a = _rep(a_times, [0.01 * (-1) ** k for k in range(len(a_times))], exposures=[0.1] * 15,
             bets=15)  # fmt: skip
    b = _rep(b_times, [0.02 * (-1) ** k for k in range(len(b_times))], exposures=[0.2] * 10,
             bets=10, oracle=False)  # fmt: skip
    ev = betting_portfolios.evaluate(_portfolio(), {"a": a, "b": b}, "weekly", NOW,
                                     bill_records=bills)  # fmt: skip
    assert ev.kind == "portfolios" and ev.unit == "p"
    times = sorted({*a_times, *b_times})
    assert [row[0] for row in ev.series] == times
    assert len(ev.bills) == len(times) and ev.bills[0] == 0.0 and ev.bills[1] > 0.0
    assert set(ev.members) == {"a", "b"} and len(ev.members["a"]) == len(times)
    assert ev.metrics["bets"].value == 25.0
    assert {"sharpe over cash", "sharpe over cash a", "sharpe over cash b"} <= set(ev.metrics)
    assert ev.members["a"][0] == a.returns[0] and ev.members["b"][1] == b.returns[0]
    rows = [(r, bill) for _t, r, bill in ev.series]
    assert ev.metrics["excess after tax"].value == pytest.approx(
        sum(r - bill for r, bill in rows) / len(rows)
    )
    # A book of bets alone is judged on its 25 bets, not its exposure (#3123).
    position = next(c for c in ev.checks if c.name == "position")
    assert position.passed and position.reason.startswith("it placed 25 bet(s) or filled order(s)")
    # Each sleeve's mean weight, and contributions that sum to the mean return (#1546).
    assert set(ev.weights) == {"a", "b"} and sum(ev.weights.values()) == pytest.approx(1.0)
    assert ev.weights["a"] != pytest.approx(0.5)  # the sleeves drift between rebalances
    shares = [ev.metrics[f"contribution {s} return"].value for s in ("a", "b")]
    assert sum(shares) == pytest.approx(statistics.fmean(r for _t, r, _b in ev.series))
    risks = [ev.metrics[f"contribution {s} risk"].value for s in ("a", "b")]
    assert sum(risks) == pytest.approx(1.0)
    over = [r - b for _t, r, b in ev.series]
    assert ev.metrics["psr"].value == pytest.approx(metrics.psr(over))  # over the bills (#1562)
    whole = cash.excess_sharpe([r for _t, r, _b in ev.series], ev.bills)
    assert ev.metrics["sharpe over cash"].value == pytest.approx(whole.value)
    want = cash.excess_sharpe(ev.members["a"], ev.bills)
    assert ev.metrics["sharpe over cash a"].value == pytest.approx(want.value)
    checks = {c.name: c for c in ev.checks}
    assert checks["look-ahead oracle"].passed is False  # b's oracle wasn't caught
    assert checks["risk-free rate"].passed is True
    alone = Portfolio("p", "P", "D", "prelive", (Holding("a", None),))
    late = betting_portfolios.evaluate(alone, {"a": a}, "weekly", NOW, bill_records=bills[10:])
    reason = {c.name: c for c in late.checks}["risk-free rate"].reason
    # a's dates are days 0, 2, ..., 28. The first rate is day 10's, so days 0 to 10 earn none.
    assert "the first 6 period(s) earn nothing" in reason
    bare = betting_portfolios.evaluate(alone, {"a": a}, "weekly", NOW)
    assert bare.bills == () and {c.name: c for c in bare.checks}["risk-free rate"].passed is False


def test_a_contribution_counts_a_sleeve_s_bill_return_while_it_holds_cash():
    days = [datetime(2025, 1, 6, tzinfo=UTC) + timedelta(days=k) for k in range(6)]
    bills = [{"time": d.isoformat(), "seen_at": d.isoformat(), "values": {"value": 40.0}}
             for d in days]  # fmt: skip
    times = [d.isoformat() for d in days]
    # a's own replay earned bills, so its excess returns differ from its returns.
    a = _rep(times, [0.01, -0.02, 0.03, -0.01, 0.02, 0.01], bills=[0.004] * 6)
    b = _rep(times[:2], [0.05, -0.04])  # cash at the bill rate after its last date
    ev = betting_portfolios.evaluate(_portfolio(), {"a": a, "b": b}, "daily", NOW,
                                     bill_records=bills)  # fmt: skip
    assert ev.members["b"][2:] == ev.bills[2:] and ev.bills[3] > 0.0
    # A sleeve's Sharpe ratio over cash reads its returns, not its returns less the bill rate.
    want = cash.excess_sharpe(ev.members["a"], ev.bills).value
    assert ev.metrics["sharpe over cash a"].value == pytest.approx(want)
    assert want != pytest.approx(
        cash.excess_sharpe(
            [r - b for r, b in zip(ev.members["a"], ev.bills, strict=True)], ev.bills
        ).value
    )
    shares = [ev.metrics[f"contribution {s} return"].value for s in ("a", "b")]
    assert sum(shares) == pytest.approx(statistics.fmean(r for _t, r, _b in ev.series))


def test_held_kind_tells_betting_from_price_portfolios_and_calls_both_mixed():
    bet, price = _strategy("a", ("E0",)), _strategy("b", ("SPY",))
    both = Portfolio("p", "P", "D", "prelive", (Holding("a", None), Holding("b", None)))
    only = Portfolio("q", "Q", "D", "prelive", (Holding("a", None),))
    none = Portfolio("r", "R", "D", "prelive", (Holding("b", None),))
    reg = _registry(bet, price)
    assert betting_portfolios.held_kind(reg, only) == betting_portfolios.BETS
    assert betting_portfolios.held_kind(reg, none) == betting_portfolios.PRICES
    assert betting_portfolios.held_kind(reg, both) == betting_portfolios.MIXED


def _matches() -> list[betting.Match]:
    out = []
    for k in range(6):
        for div in ("E0", "I1"):
            odds = {"Avg.pre.H": 2.0, "Avg.pre.D": 3.5, "Avg.pre.A": 4.0}
            out.append(betting.Match(div, "2425", date(2025, 1, 6) + timedelta(days=k), f"H{div}",
                                     f"A{div}", 1, 0, odds))  # fmt: skip
    return out


def _back_home(history, upcoming, params, state):
    return [betting.Forecast(m.key, (0.5, 0.3, 0.2), (betting.Bet(0, 1.0, "Avg", 2.0),))
            for m in upcoming], state  # fmt: skip


def test_replays_runs_each_strategy_on_its_own_divisions_with_its_stake():
    a = _strategy("a", ("E0",), {"unit_stake": 0.1})
    b = _strategy("b", ("I1",))
    folio = Portfolio("p", "P", "D", "prelive", (Holding("a", None), Holding("b", None)))
    days = [datetime(2025, 1, 6, tzinfo=UTC) + timedelta(days=k) for k in range(6)]
    bills = [{"time": d.isoformat(), "seen_at": d.isoformat(), "values": {"value": 4.0}}
             for d in days]  # fmt: skip
    runs = betting_portfolios.replays(_registry(a, b), folio, _matches(),
                                      {"a": _back_home, "b": _back_home}, bills)  # fmt: skip
    assert runs["a"].bills and runs["a"].bills[1] > 0.0
    assert runs["a"].bets == 6 and runs["b"].bets == 6
    # Each home win at 2.0 returns the stake: 10% of a's bankroll, 1% of b's by default.
    assert runs["a"].returns[0] == pytest.approx(0.1)
    assert runs["b"].returns[0] == pytest.approx(betting.UNIT_STAKE)


def _command(monkeypatch, tmp_path, reg, steps, matches, asked=None):
    def load(root, divisions, when):
        (asked if asked is not None else []).append((root, divisions, when))
        if isinstance(matches, Exception):
            raise matches
        return matches

    monkeypatch.setattr(units, "load", lambda *_a: reg)
    monkeypatch.setattr(betting, "step_for", lambda s: steps.get(s.id))
    monkeypatch.setattr(betting, "load_matches", load)
    args = ["evaluate-portfolio", "p", "--store", str(tmp_path / "store")]
    return CliRunner().invoke(cli.main, args)


def test_the_command_evaluates_a_betting_portfolio_and_records_it(tmp_path, monkeypatch):
    a, b = _strategy("a", ("E0",)), _strategy("b", ("I1",), horizon="daily")
    folio = Portfolio("p", "P", "D", "prelive", (Holding("a", None), Holding("b", None)))
    reg = _registry(a, b, portfolio=folio)
    store = Store(tmp_path / "store")
    for k in range(6):  # the bill rate, which idle cash earns
        day = datetime(2025, 1, 6, tzinfo=UTC) + timedelta(days=k)
        store.record(RISK_FREE, [Bar(day.isoformat(), {"value": 4.0})], day)
    asked: list = []
    steps = {"a": _back_home, "b": _back_home}
    replay, billed = betting_portfolios.replays, []

    def spy(*args):
        billed.append(len(args[4]))
        return replay(*args)

    monkeypatch.setattr(betting_portfolios, "replays", spy)
    before = datetime.now(UTC)
    out = _command(monkeypatch, tmp_path, reg, steps, _matches(), asked)
    assert out.exit_code == 0, out.output
    assert billed == [6]  # the replays get each day's bill rate
    assert out.output.startswith("p: ") and "look-ahead oracle" in out.output
    assert "pass  risk-free rate" in out.output
    [kept] = store.evaluations("portfolios", "p")
    # Idle cash earned the bill rate too, so a winning day returns more than the stake.
    assert kept.members["a"][1] > betting.UNIT_STAKE
    [(root, divisions, when)] = asked
    assert root == tmp_path / "store" and divisions == ["E0", "I1"]
    assert before <= when <= datetime.now(UTC)


def test_the_command_refuses_a_strategy_with_no_step_or_no_matches(tmp_path, monkeypatch):
    a, price = _strategy("a", ("E0",)), _strategy("b", ("SPY",))
    mixed = Portfolio("p", "P", "D", "prelive", (Holding("a", None), Holding("b", None)))
    out = _command(monkeypatch, tmp_path, _registry(a, price, portfolio=mixed), {}, _matches())
    assert out.exit_code != 0 and "no betting step() in strategies/ for a" in out.output
    folio = Portfolio("p", "P", "D", "prelive", (Holding("a", None),))
    out = _command(monkeypatch, tmp_path, _registry(a, portfolio=folio), {}, _matches())
    assert out.exit_code != 0 and "no betting step() in strategies/ for a" in out.output
    both = Portfolio("p", "P", "D", "prelive", (Holding("a", None), Holding("d", None)))
    out = _command(monkeypatch, tmp_path, _registry(a, _strategy("d", ("I1",)), portfolio=both),
                   {}, _matches())  # fmt: skip
    assert "no betting step() in strategies/ for a, d" in out.output
    two = Portfolio("p", "P", "D", "prelive", (Holding("a", None), Holding("c", None)))
    reg = _registry(a, _strategy("c", ("I1",)), portfolio=two)
    out = _command(monkeypatch, tmp_path, reg, {"a": _back_home, "c": _back_home}, [])
    assert out.exit_code != 0 and "for E0, I1" in out.output
    assert f"no match rows in {tmp_path / 'store'}/matches" in " ".join(out.output.split())
    gone = FileNotFoundError("no match file in /store/matches for D1")
    out = _command(monkeypatch, tmp_path, reg, {"a": _back_home, "c": _back_home}, gone)
    assert out.exit_code == 1 and "Error: no match file in /store/matches for D1" in out.output


def test_a_shared_pool_passes_its_cap_its_costs_and_its_block_on(monkeypatch):
    runs = {s: _rep([_day(0), _day(1)], [0.0, 0.1]) for s in "ab"}
    seen = []
    monkeypatch.setattr(betting_portfolios, "charges", lambda *a: ("charge", *a))
    monkeypatch.setattr(betting_portfolios, "weighed", lambda *a: seen.append(a) or "all")
    p = replace(_portfolio(units.SHARED_POOL), cap=0.4, pool=PoolSpec(2.0))
    times, bills = [_day(0), _day(1)], [0.0, 0.0]
    members = {s: ([], [0.1, 0.2], []) for s in "ab"}
    assert betting_portfolios.weigh(p, runs, times, bills, "daily", members) == "all"
    excess = {"a": [0.1, 0.2], "b": [0.1, 0.2]}
    assert seen == [(runs, excess, times, bills, 0.4, ("charge", runs, times), p.pool)]


def test_a_betting_portfolio_has_no_tax_check():
    runs = {s: _rep([_day(0), _day(1), _day(2)], [0.0, 0.1, -0.05]) for s in "ab"}
    ev = betting_portfolios.evaluate(_portfolio(), runs, "daily", NOW)
    assert tax_check("uk").name not in [c.name for c in ev.checks]


def test_a_portfolio_s_fingerprint_is_the_hash_of_each_field_that_is_set(monkeypatch):
    monkeypatch.setattr(backtests, "fingerprint", lambda s, code="default": f"{s.id}@{code}")
    reg = _registry(_strategy("a", ("E0",)), _strategy("b", ("E0",)))

    def sha(**extra):
        what = {"holdings": [{"strategy": s, "weight": None, "fingerprint": f"{s}@code"}
                             for s in "ab"], "weighting": "hrp", "window": 5, **extra}  # fmt: skip
        text = json.dumps(what, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(text.encode()).hexdigest()

    holdings = _portfolio().holdings
    bare = SimpleNamespace(holdings=holdings, weighting="hrp", window=5, cap=None)
    assert portfolio_backtests.portfolio_fingerprint(reg, bare, "code") == sha()
    pool = PoolSpec(2.0)
    regime = SimpleNamespace(hashed=lambda: {"level": 1}, signal=SimpleNamespace(id="s"))
    from datetime import date

    chosen = date(2026, 12, 25)
    full = SimpleNamespace(
        **{**vars(bare), "cap": 0.4}, buffer=0.1, regime=regime, pool=pool, chosen_by_results=chosen
    )
    assert portfolio_backtests.portfolio_fingerprint(reg, full, "code") == sha(
        cap=0.4, buffer=0.1, regime={"level": 1, "signal": "s@code"},
        pool=pool.hashed(), chosen_by_results="2026-12-25")  # fmt: skip


def test_betting_portfolio_forwards_chosen_by_results_to_verdict():
    from datetime import date

    runs = {s: _rep([_day(0), _day(1), _day(2)], [0.0, 0.1, -0.05]) for s in "ab"}
    p = replace(_portfolio(), chosen_by_results=date(2026, 12, 25))
    ev = betting_portfolios.evaluate(p, runs, "daily", NOW)
    sel = [c for c in ev.checks if c.name == "member selection"]
    assert len(sel) == 1 and not sel[0].passed and "2026-12-25" in sel[0].reason
