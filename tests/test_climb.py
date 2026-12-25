"""The climb: the pool score over every strategy, whatever its verdict label (#598)."""

# Reads data: site

import random
import statistics
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from click.testing import CliRunner
from labinacan.site import build as site_build

from open_familyoffice import cli, climb, strategies, units
from open_familyoffice.climb import Climb, Climbs, Entry
from open_familyoffice.data.markets import fetchers
from open_familyoffice.evaluation.evaluation import Check, Estimate, Evaluation
from open_familyoffice.evaluation.harness import Run, Settings
from open_familyoffice.evaluation.trials import Ledger
from open_familyoffice.site import site
from tests.test_harness import AT, FREE
from tests.test_portfolios import TARGETS, _world
from tests.test_units import root  # noqa: F401  (root is a fixture)

NOW = datetime(2026, 11, 29, tzinfo=UTC)
LOOSE = 1e9  # a cap so loose that it never binds
TEMPLATES = climb.Path(__file__).parents[1] / "templates"


def run_of(mean, seed, n=300):
    r = random.Random(seed)
    xs = [r.gauss(0, 0.01) for _ in range(n)]
    shift = mean - statistics.fmean(xs)
    returns = tuple(x + shift for x in xs)
    return Run(tuple(f"t{i}" for i in range(n)), returns, 0.0, 0.0, (), False,
               ({"A": 1.0},) * n)  # fmt: skip


def evaluation(unit, verdict):
    return Evaluation("strategies", unit, "2026-11-28T00:00:00+00:00", "2026-01-01T00:00:00+00:00",
                      "2026-06-01T00:00:00+00:00", 3,
                      {"dsr": Estimate(0.5)}, (Check("x", False, "y"),), verdict, ())  # fmt: skip


# The climb


def test_a_rejected_strategy_is_scored_can_join_and_keeps_its_label():
    runs = {"good": run_of(0.003, 1, 1000), "rejected": run_of(0.003, 2, 1000),
            "poor": run_of(-0.002, 3, 1000)}  # fmt: skip
    label = {"good": "candidate", "rejected": "rejected"}
    result, steps = climb.run(climb.members(runs), "main", NOW, 0.01, LOOSE, label, reps=100)
    assert set(result.members) == {"good", "rejected"}  # the label doesn't keep it out
    by = {(e.step, e.strategy): e for e in result.entries}
    assert by[(0, "rejected")].label == "rejected" and by[(0, "poor")].label == "unevaluated"
    assert len(result.entries) == 3 + 2 + 1 == sum(len(s.scores) for s in steps)


def test_a_candidate_that_lowers_the_score_is_still_recorded():
    runs = {"good": run_of(0.002, 1), "poor": run_of(-0.002, 3)}
    result, _ = climb.run(climb.members(runs), "main", NOW, 0.01, LOOSE, {}, reps=100)
    last = [e for e in result.entries if e.strategy == "poor"][-1]
    assert last.score < 0 and not last.chosen and last.low is not None and last.low <= 0
    assert result.members == ["good"]


def test_a_climb_starts_from_a_given_pool_and_names_it():
    runs = {"good": run_of(0.002, 1), "other": run_of(0.002, 2)}
    result, _ = climb.run(climb.members(runs), "main", NOW, 0.01, LOOSE, {}, ["good"], reps=50,
                          seed=2)  # fmt: skip
    assert result.start == ("good",) and result.members[0] == "good"
    assert {e.strategy for e in result.entries} == {"other"}
    assert (result.at, result.risk, result.cap) == (NOW.isoformat(), 0.01, LOOSE)


def test_the_climb_passes_its_seed_and_draws_to_the_selection(monkeypatch):
    seen = []

    def spy(members, start, risk, cap, *, reps, seed, ties):
        seen.append((reps, seed))
        return []

    monkeypatch.setattr(climb.pool_score, "select", spy)
    climb.run(climb.members({"a": run_of(0.001, 1)}), "p", NOW, 0.01, 1.0, {}, reps=7, seed=3)
    climb.run(climb.members({"a": run_of(0.001, 1)}), "p", NOW, 0.01, 1.0, {})
    assert seen == [(7, 3), (1000, 0)]


def test_each_strategy_runs_alone_on_one_market_of_all_their_tickers():
    reg, _p, records = _world()
    runs = climb.alone_runs(reg, records, ["a", "b"], TARGETS, AT, Settings(FREE))
    assert set(runs) == {"a", "b"} and runs["a"].times == runs["b"].times
    assert all(h == {"AAA": 1.0} for h in runs["a"].held)
    assert all(h == {"BBB": 1.0} for h in runs["b"].held)


def test_the_market_takes_each_ticker_s_back_fill_delay(monkeypatch):
    reg, _p, records = _world()
    seen = []
    real = climb.portfolios.market

    def spy(lines, at, delays, quotes):
        seen.append(delays)
        return real(lines, at, delays, quotes)

    monkeypatch.setattr(climb.portfolios, "market", spy)
    monkeypatch.setitem(fetchers.BACKFILL, "prices", timedelta(days=3))
    climb.alone_runs(reg, records, ["a", "b"], TARGETS, AT, Settings(FREE))
    assert seen == [{"AAA": timedelta(days=3), "BBB": timedelta(days=3)}]


def _spiked(records):
    """The test world's records with one bad print in AAA's closes (#2414)."""
    lines = records[units.Source("prices", "AAA")]
    bad = {**lines[60], "values": {**lines[60]["values"],
                                   "Close": lines[59]["values"]["Close"] * 3}}  # fmt: skip
    return {**records, units.Source("prices", "AAA"): [*lines[:60], bad, *lines[61:]]}


@pytest.mark.parametrize("spike", [False, True])
def test_the_1_over_n_portfolio_s_run_gives_the_members_that_alone_runs_gives(spike):
    from open_familyoffice.portfolios import simulated_portfolio

    reg, _p, records = _world()
    records = _spiked(records) if spike else records
    sim = simulated_portfolio(reg, records, climb.one_over_n(["a", "b"]), TARGETS, AT,
                              Settings(FREE))  # fmt: skip
    runs = climb.alone_runs(reg, records, ["a", "b"], TARGETS, AT, Settings(FREE))
    assert climb.members_of(sim) == climb.members(runs)
    assert sim.run.times == runs["a"].times
    if spike:  # the bad print is dropped from the climb's run, as from the portfolio's
        assert max(runs["a"].returns) < 0.5


def test_the_members_of_a_run_are_its_returns_over_its_bills():
    run = Run(("t0", "t1"), (0.03, -0.01), 0.0, 0.0, (), False, ({"A": 1.0}, {"A": -0.5}),
              (0.01, 0.02))  # fmt: skip
    sim = SimpleNamespace(run=run, members={"a": run.returns}, exposure={"a": [1.0, 0.5]})
    want = climb.pool_score.Member((pytest.approx(0.02), pytest.approx(-0.03)), (1.0, 0.5))
    assert climb.members_of(sim) == {"a": want} == climb.members({"a": run})
    bare = SimpleNamespace(run=replace(run, bills=()), members=sim.members, exposure=sim.exposure)
    assert climb.members_of(bare)["a"].returns == (0.03, -0.01)  # no bills: the raw returns
    short = SimpleNamespace(run=replace(run, bills=(0.01,)), members=sim.members,
                            exposure=sim.exposure)  # fmt: skip
    with pytest.raises(ValueError):  # bills on other periods are refused, not cut short
        climb.members_of(short)


def test_the_1_over_n_portfolio_holds_each_strategy_with_an_equal_weight():
    p = climb.one_over_n(["b", "a"])
    assert (p.id, p.weighting) == ("equal-1-over-n", "equal")
    assert [(h.strategy, h.weight) for h in p.holdings] == [("b", None), ("a", None)]
    assert (p.name, p.status) == ("Equal weight (1/N) baseline", "prelive")
    assert p.description == "1/N benchmark over the held #425 strategies."


def test_the_labels_are_each_strategy_s_latest_verdict(tmp_path):
    store = Climbs(tmp_path)
    store.evaluate(evaluation("a", "candidate"))
    store.evaluate(evaluation("a", "rejected"))
    registry = SimpleNamespace(strategies={
        s: SimpleNamespace(id=s, edges=(), tickers=(), reads=(), datasets=()) for s in ("a", "b")
    }, tickers={})  # fmt: skip
    found = climb.labels(store, ["a", "b"], registry, tmp_path / "none")
    assert found == {"a": "rejected", "b": "unevaluated"}


# The store


def sample(at="2026-11-29T00:00:00+00:00", pool="main", score=0.5):
    return Climb(pool, at, 0.01, 2.0, ("x",), (
        Entry(0, "a", "rejected", score, 0.1, 0.2, True),
        Entry(0, "b", "candidate", -0.1, None, None, False),
        Entry(1, "b", "candidate", -0.2, 0.05, -0.3, False),
    ))  # fmt: skip


def test_a_climb_round_trips_through_the_store(tmp_path):
    store = Climbs(tmp_path)
    assert store.climbs("main") == []
    store.save(sample())
    store.save(sample(at="2026-11-30T00:00:00+00:00"))
    found = store.climbs("main")
    assert found[0] == sample() and len(found) == 2
    assert found[0].members == ["x", "a"]
    assert Climb.from_dict(sample().to_dict()) == sample()


def test_each_strategy_s_score_is_its_last_step_in_its_latest_climb(tmp_path):
    store = Climbs(tmp_path)
    store.save(sample(score=0.5))
    store.save(sample(at="2026-11-30T00:00:00+00:00", score=0.7))
    store.save(sample(at="2026-11-29T12:00:00+00:00", pool="other", score=0.9))
    assert store.scores() == {"a": 0.7, "b": -0.2}  # the later climb wins across pools
    (tmp_path / climb.CLIMBS / "empty.jsonl").write_text("")
    assert store.scores() == {"a": 0.7, "b": -0.2}
    assert Climbs(tmp_path / "none").scores() == {}


# The command


@pytest.fixture
def world(monkeypatch):
    reg, _p, records = _world()
    monkeypatch.setattr(units, "load", lambda *a: reg)
    monkeypatch.setattr(strategies, "implementation", lambda s: TARGETS.get(s))
    runs = {"a": run_of(0.002, 1), "b": run_of(-0.002, 3)}
    monkeypatch.setattr(climb, "alone_runs", lambda *a: runs)
    return reg


def test_the_command_climbs_records_every_trial_and_saves_the_climb(world, tmp_path):
    out = CliRunner().invoke(cli.main, ["climb", "main", "--store", str(tmp_path),
                                        "--risk", "0.01", "--cap", "1e9"])  # fmt: skip
    assert out.exit_code == 0, out.output
    assert "joins  a (unevaluated)" in out.output and "main: a" in out.output
    saved = Climbs(tmp_path).climbs("main")
    assert len(saved) == 1 and saved[0].members == ["a"]
    assert Ledger(tmp_path).count("pool-main") == len(saved[0].entries) == 3


def test_the_command_skips_a_strategy_with_no_code(world, tmp_path, monkeypatch):
    monkeypatch.setattr(strategies, "implementation", lambda s: TARGETS["a"] if s == "a" else None)
    out = CliRunner().invoke(cli.main, ["climb", "main", "--store", str(tmp_path),
                                        "--risk", "0.01", "--cap", "1e9"])  # fmt: skip
    assert out.exit_code == 0, out.output
    assert "skipped b: no code" in out.output


def test_the_command_refuses_no_code_an_unknown_start_or_a_missing_target(world, tmp_path,
                                                                          monkeypatch):  # fmt: skip
    base = ["climb", "main", "--store", str(tmp_path)]
    missing = CliRunner().invoke(cli.main, [*base, "--cap", "1"])
    assert missing.exit_code != 0 and "--risk" in missing.output
    unknown = CliRunner().invoke(cli.main, [*base, "--risk", "0.01", "--cap", "1",
                                            "--start", "zz"])  # fmt: skip
    assert unknown.exit_code != 0 and "the start pool isn't among them: zz" in unknown.output
    monkeypatch.setattr(strategies, "implementation", lambda s: None)
    none = CliRunner().invoke(cli.main, [*base, "--risk", "0.01", "--cap", "1"])
    assert none.exit_code != 0 and "no strategy has code" in none.output


# The site


def test_the_site_lists_every_strategy_with_its_label_and_score_and_shows_the_climb(
        root, tmp_path):  # noqa: F811  # fmt: skip
    store = tmp_path / "store"
    s = Climbs(store)
    s.evaluate(replace(evaluation("pair", "rejected"), trials=4))
    s.save(Climb("mix", "2026-11-29T00:00:00+00:00", 0.01, 2.0, (), (
        Entry(0, "pair", "rejected", 1.5e-4, 2e-5, 1e-4, True),
        Entry(0, "hold-a", "unevaluated", -3e-5, None, None, False),
    )))  # fmt: skip
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root, store),))
    index = (out / "strategies" / "index.html").read_text()
    assert ">Rejected<" in index and ">4<" in index and "0.000150" in index
    assert "not evaluated" in index and "-0.000030" in index  # hold-a, never evaluated
    mix = (out / "portfolios" / "mix.html").read_text()
    assert "The climb" in mix and ">yes<" in mix and ">no<" in mix and "-3.00e-05" in mix
    assert 'href="../strategies/pair.html"' in mix and "The pool after the climb" in mix


def test_without_a_store_or_a_climb_the_pages_say_so(root, tmp_path):  # noqa: F811
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    assert "No climb yet." in (out / "portfolios" / "mix.html").read_text()
    index = (out / "strategies" / "index.html").read_text()
    assert "not evaluated" in index
    empty = tmp_path / "empty"
    out2 = tmp_path / "dist2"
    site_build.build(out2, templates=TEMPLATES, sections=(site.units_section(root, empty),))
    assert "No climb yet." in (out2 / "portfolios" / "mix.html").read_text()


def test_each_strategy_runs_alone_at_its_own_horizon():
    reg, _p, records = _world()
    reg.strategies["a"] = replace(reg.strategies["a"], horizon="monthly")
    swing = {"a": lambda d, _n: {"AAA": 1.0 if len(d.ticker("AAA")) % 2 else 0.5},
             "b": lambda d, _n: {"BBB": 1.0 if len(d.ticker("BBB")) % 2 else 0.5}}  # fmt: skip
    runs = climb.alone_runs(reg, records, ["a", "b"], swing, AT, Settings(FREE))
    months = {t.day.month for t in runs["a"].trades}
    assert len(runs["a"].trades) == len(months)  # one trade at the start of each month
    assert len(runs["b"].trades) > 3 * len(months)  # daily: it trades on most days


def test_a_strategy_alone_earns_the_bill_rate_on_its_idle_cash():
    from open_familyoffice.costs.cash import RISK_FREE
    from tests.test_cash import _rate

    reg, _p, records = _world()
    start = datetime(2020, 1, 1, tzinfo=UTC)
    rates = [_rate(d - 1, 5.0, start + timedelta(days=d)) for d in range(150)]
    idle = {"a": lambda _d, _n: {}, "b": lambda _d, _n: {}}
    runs = climb.alone_runs(reg, {**records, RISK_FREE: rates}, ["a"], idle, AT, Settings(FREE))
    assert runs["a"].bills and all(r > 0 for r in runs["a"].returns)


def test_the_command_refuses_a_pool_that_reads_one_series_at_two_bars(world, tmp_path,
                                                                     monkeypatch):  # fmt: skip
    def mixed(registry, store, held):
        raise ValueError("prices/AAA is read as hourly and as daily bars")

    monkeypatch.setattr(strategies, "records", mixed)
    out = CliRunner().invoke(cli.main, ["climb", "main", "--store", str(tmp_path),
                                        "--risk", "0.01", "--cap", "1e9"])  # fmt: skip
    assert out.exit_code != 0 and "prices/AAA is read as hourly and as daily bars" in out.output


def _member(returns):
    return climb.pool_score.Member(tuple(returns), (1.0,) * len(returns))


def _noise(n, seed, sd=0.01):
    r = random.Random(seed)
    return [r.gauss(0, sd) for _ in range(n)]


def test_the_crash_correlation_is_with_the_pool_at_the_step():
    n = 400
    p, a = _noise(n, 1), _noise(n, 2)
    x = [v + e for v, e in zip(a, _noise(n, 3, 0.002), strict=True)]  # follows a, not p
    members = {"p": _member(p), "a": _member(a), "x": _member(x)}
    ties = climb.tie_breaks(members, [])
    alone, joined = ties(["p"], "x")[0], ties(["p", "a"], "x")[0]
    assert joined > alone + 0.2  # a in the pool makes x crash with it
    pooled = [(u + v) / 2 for u, v in zip(p, a, strict=True)]
    assert joined == pytest.approx(climb.crash.crash_correlation(x, pooled))
    assert ties([], "x") == (climb.math.inf, climb.math.inf)  # no pool, no factor


def test_the_down_beta_is_on_the_factor_s_known_days():
    n = 200
    m = _noise(n, 4)
    y = [2 * min(v, 0) + 0.5 * max(v, 0) for v in m]
    factor = [None, *m[1:]]  # the first period's factor isn't known
    down = climb.tie_breaks({"y": _member(y)}, factor)([], "y")[1]
    assert down == pytest.approx(2.0)
    one_side = [abs(v) for v in m]  # no day below 0: no down beta
    assert climb.tie_breaks({"y": _member(y)}, one_side)([], "y")[1] == climb.math.inf


def test_too_few_crash_periods_rank_last():
    members = {"p": _member(_noise(20, 5)), "x": _member(_noise(20, 6))}
    assert climb.tie_breaks(members, [])(["p"], "x")[0] == climb.math.inf


def test_select_asks_the_ties_with_the_pool_at_each_step():
    pools = []

    def ties(pool, candidate):
        pools.append(tuple(pool))

    runs = {"strong": run_of(0.004, 15), "weak": run_of(0.003, 16)}
    members = {s: climb.pool_score.member(r) for s, r in runs.items()}
    steps = climb.pool_score.select(members, [], 0.01, LOOSE, reps=50, ties=ties)
    chosen = [s.chosen for s in steps if s.chosen]
    assert len(chosen) == 2 and (chosen[0],) in pools  # the second step's pool holds the first


def test_the_climb_passes_its_tie_breaks_with_the_factor(monkeypatch):
    got = {}

    def spy(members, start, risk, cap, *, reps, seed, ties):
        got["ties"] = ties
        return []

    monkeypatch.setattr(climb.pool_score, "select", spy)
    runs = {"a": run_of(0.001, 1, n=200)}
    m = _noise(200, 7)
    climb.run(climb.members(runs), "p", NOW, 0.01, 1.0, {}, factor=m)
    y = runs["a"].returns
    assert got["ties"]([], "a")[1] == pytest.approx(
        climb.betas.split(list(y), m, climb.betas.LAGS)[0].value)  # fmt: skip


def test_the_factor_is_on_the_runs_periods():
    from tests.test_betas import factor

    days = [datetime(2026, 1, d, tzinfo=UTC) for d in range(1, 6)]
    records = factor([(d, 0.01 * i) for i, d in enumerate(days)])
    ends = days[1::2]  # the 2nd and the 4th day
    run = Run(tuple(e.isoformat() for e in ends), (0.0, 0.0), 0.0, 0.0, (), False)
    got = climb.factor_returns(records, NOW, run.times)
    assert got[0] is None  # the first period's start isn't kept
    assert got[1] == pytest.approx((1.02) * (1.03) - 1)  # the 3rd and 4th days
    assert climb.factor_returns(records, NOW, ()) == []


def test_the_down_beta_needs_two_factor_days_on_each_side_of_0():
    y = [0.01, -0.03, 0.02, 0.005, -0.01, 0.015]
    two_each = [-0.01, -0.02, 0.01, 0.02, None, None]
    ys, ms = y[:4], [-0.01, -0.02, 0.01, 0.02]
    want = climb.betas.split(ys, ms, 3)[0].value  # the lags change only the error
    assert climb.tie_breaks({"y": _member(y)}, two_each)([], "y")[1] == pytest.approx(want)
    one_down = [-0.01, 0.0, 0.01, 0.02, 0.03, None]  # 0 is on neither side
    assert climb.tie_breaks({"y": _member(y)}, one_down)([], "y")[1] == climb.math.inf
    one_up = [-0.01, -0.02, -0.03, 0.0, 0.0, 0.01]
    assert climb.tie_breaks({"y": _member(y)}, one_up)([], "y")[1] == climb.math.inf
