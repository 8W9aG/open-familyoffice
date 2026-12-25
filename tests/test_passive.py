"""Passive strategies: bought at fixed weights and held, judged as a reference (#3933)."""

# Reads data: open_familyoffice, registry/draws, units

from collections import Counter
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from open_familyoffice import autoeval, draw, strategies, tick
from open_familyoffice.backtests import fingerprint
from open_familyoffice.evaluation.evaluation import REFERENCE, Check, Estimate, Evaluation
from open_familyoffice.evaluation.exposure_benchmark import NULL_P, NULL_PCT
from open_familyoffice.evaluation.harness import (
    Settings,
    benchmark_runs,
    evaluate,
    simulate,
    strategy_policy,
)
from open_familyoffice.evaluation.harness import strategy_market as market_of
from open_familyoffice.evaluation.one_over_n import shares
from open_familyoffice.evaluation.trials import Ledger
from open_familyoffice.fields import RegistryError
from open_familyoffice.phases import reference, strategy_phases
from open_familyoffice.phases.simulated import Suspect
from open_familyoffice.portfolios import combined, evaluate_portfolio
from open_familyoffice.research import draws as research_draws
from open_familyoffice.research.markets import strategy_horizons
from open_familyoffice.site.unit_index import best, counts
from open_familyoffice.sizing import passive
from open_familyoffice.sizing.book import booked, reads_book
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.strategies import targets_for
from open_familyoffice.units import Source, load
from tests.test_autoeval import NOW, _prices
from tests.test_autoeval import _world as _stored
from tests.test_baskets import ON_BASKET, PAIR
from tests.test_draw import _registry as _drawn
from tests.test_harness import AT, FLAT, FREE, _line, _registry, _walk
from tests.test_portfolios import TARGETS
from tests.test_portfolios import _world as _pool
from tests.test_tick import T0, _status, code
from tests.test_unit_index import _row
from tests.test_units import RATES, STRATEGY, _write, root  # noqa: F401 (root is a fixture)

ACTIVE = """fill: open
source: {cite: A (2015), published: 2015}
model: {provider: p, id: m, released: 2024-01-01, prompt_version: v1}
"""
BLOCK = "passive:\n  weights: {weights}\n  rebalance: {rebalance}\n"


def _yaml(tickers="AAA", weights="{AAA: 1}", rebalance="none", benchmark="BBB"):
    named = f"benchmark: {benchmark}\n" if benchmark else ""
    return (STRATEGY.format(tickers=tickers) + named
            + BLOCK.replace("{weights}", weights).replace("{rebalance}", rebalance))  # fmt: skip


def _hold(s, weights, rebalance=passive.NONE, **changes):
    """The strategy ``s`` as a passive one."""
    return replace(s, passive=passive.Passive(weights, rebalance), tickers=tuple(weights),
                   **changes)  # fmt: skip


def _records(**starts):
    """A random walk for each ticker, from its own start day."""
    return {Source("prices", t): _walk(120, seed=i)[start:]
            for i, (t, start) in enumerate(starts.items())}  # fmt: skip


def _run(reg, s, records, model=FREE):
    m = market_of(reg, records, s, AT, Settings(model))
    return m, simulate(m, strategy_policy(reg, s, records, targets_for(s)), model, 1e5, s.horizon)


# The registry


def test_a_passive_block_gives_the_weights_and_the_rebalance(root):  # noqa: F811
    _write(root, "strategies", "core", _yaml("AAA, BBB", "{BBB: 0.4, AAA: 0.6}", "horizon"))
    s = load(root).strategies["core"]
    assert s.passive == passive.Passive({"AAA": 0.6, "BBB": 0.4}, "horizon")
    assert s.benchmark == "BBB" and s.rule is None  # a mix may hold its benchmark
    assert load(root).strategies["pair"].passive is None


def test_the_fields_beside_the_passive_block_are_still_read(root):  # noqa: F811
    _write(root, "baskets", "two", PAIR)
    _write(root, "strategies", "on", ON_BASKET.format(basket="two"))
    s = load(root).strategies["on"]
    assert s.baskets and s.wanted == () and s.search == {} and s.edges == ()


def test_an_active_strategy_keeps_the_fields_that_a_passive_one_can_t_have(root):  # noqa: F811
    _write(root, "strategies", "open", STRATEGY.format(tickers="AAA") + ACTIVE)
    s = load(root).strategies["open"]
    assert s.passive is None and s.fill == "open" and s.model.prompt_version == "v1"
    assert s.source.cite == "A (2015)"


def test_the_default_benchmark_is_spy(root):  # noqa: F811
    _write(root, "strategies", "core", _yaml(benchmark=None))
    with pytest.raises(RegistryError, match=r"^strategies/core: benchmark 'SPY' is not in"):
        load(root)
    assert passive.benchmark(root, {}, None) is None  # another strategy has no default


def test_a_passive_strategy_can_t_be_its_own_benchmark(root):  # noqa: F811
    _write(root, "strategies", "core", _yaml(benchmark="AAA"))
    with pytest.raises(RegistryError, match=r"^strategies/core: its benchmark AAA is all that it "
                                            r"holds: name another ticker, or 'cash'$"):  # fmt: skip
        load(root)
    _write(root, "strategies", "core", _yaml(benchmark="cash"))
    assert load(root).strategies["core"].benchmark == "cash"


@pytest.mark.parametrize(("text", "message"), [
    (_yaml() + RATES, "a passive strategy has no signal: remove datasets$"),
    (_yaml() + "family: pair\nleverage: 2\n",
     "a passive strategy has no signal: remove leverage, family$"),
    (_yaml().replace("horizon: daily", "horizon: hourly"), "a passive strategy can't be hourly$"),
    (_yaml(weights="[AAA]"), "passive weights must give each of its tickers a weight$"),
    (_yaml(weights="{BBB: 1}"), "passive weights must give each of its tickers a weight$"),
    (_yaml(weights="{AAA: 0}"), "the passive weight of AAA is not positive$"),
    (_yaml(weights="{AAA: true}"), "the passive weight of AAA is not positive$"),
    (_yaml(weights="{AAA: all}"), "the passive weight of AAA is not positive$"),
    (_yaml(weights="{AAA: 0.9}"), "the passive weights don't sum to 1$"),
    (_yaml(rebalance="weekly"), "rebalance 'weekly' is not one of horizon, none$"),
    (_yaml() + "  cap: 1\n", "unknown cap$"),
])  # fmt: skip
def test_a_wrong_block_is_refused(root, text, message):  # noqa: F811
    _write(root, "strategies", "core", text)
    with pytest.raises(RegistryError, match=r"core\.yaml: " + message):
        load(root)


def test_a_passive_strategy_holds_only_what_it_can_buy_and_keep(root):  # noqa: F811
    path = root / "tickers" / "AAA.yaml"
    path.write_text(path.read_text().replace("market: equities", "market: sports betting"))
    _write(root, "strategies", "core", _yaml())
    with pytest.raises(RegistryError, match=r"^strategies/core: a passive strategy can't hold AAA: "
                                            r"its tickers are in equities, bonds, "):  # fmt: skip
        load(root)


def test_no_family_rests_on_a_passive_strategy(root):  # noqa: F811
    _write(root, "strategies", "core", _yaml())
    _write(root, "strategies", "rev", STRATEGY.format(tickers="AAA") + "family: core\n")
    with pytest.raises(RegistryError, match=r"^strategies/rev: family 'core' is passive, so it is "
                                            r"no trial$"):  # fmt: skip
        load(root)


def test_what_it_holds_is_in_the_fingerprint():
    _, s = _registry(["AAA", "BBB"])
    a = _hold(s, {"AAA": 0.5, "BBB": 0.5})
    found = [s, a, _hold(s, {"AAA": 0.6, "BBB": 0.4}), _hold(s, a.passive.weights, "horizon")]
    assert len({fingerprint(u) for u in found}) == 4


# The backtest


@pytest.mark.parametrize("starts", [{"AAA": 0}, {"AAA": 0, "BBB": 0}, {"AAA": 0, "BBB": 40}])
def test_equal_weights_never_rebalanced_are_the_default_buy_and_hold(starts):
    reg, s = _registry(list(starts))
    records = _records(**starts)
    records[Source("prices", "AAA")][50]["values"]["Dividends"] = 3.0  # both reinvest it
    s = _hold(s, dict.fromkeys(starts, 1 / len(starts)))
    m, run = _run(reg, s, records, FLAT)
    default = benchmark_runs(m, list(starts), FLAT, 1e5, "daily")
    hold = next(r for r in default if len(r.trades) == len(run.trades))
    assert run.returns == hold.returns and run.trades == hold.trades and run.costs > 0


def test_a_monthly_rebalance_is_the_reset_benchmark():
    reg, s = _registry(["AAA", "BBB"])
    s = _hold(s, {"AAA": 0.5, "BBB": 0.5}, passive.HORIZON, horizon="monthly")
    m, run = _run(reg, s, _records(AAA=0, BBB=0), FLAT)
    runs = benchmark_runs(m, ["AAA", "BBB"], FLAT, 1e5, "monthly")
    assert run.returns in [r.returns for r in runs[:2]]
    assert 2 < len(run.trades) < 12  # the start, then two trades a month


def test_a_rebalance_reinvests_a_dividend_that_was_paid_into_cash():
    reg, s = _registry(["AAA"])
    records = _records(AAA=0)
    m = market_of(reg, records, s, AT, Settings(FLAT))
    day = m.times[5]
    m = replace(m, dividends={"AAA": {day: 5.0}}, pay_lags={"AAA": {day.date(): 1}})
    held = {}
    for rebalance in passive.REBALANCE:
        hold = targets_for(_hold(s, {"AAA": 1.0}, rebalance))
        run = simulate(m, passive.policy(reg, records, hold), FLAT, 1e5, None)
        held[rebalance] = run.held[-1]["AAA"]
    assert held[passive.HORIZON] == 1.0 and held[passive.NONE] < 0.99


def test_the_book_is_shared_by_the_weights_of_the_listed_tickers():
    reg, s = _registry(["AAA", "BBB"])
    s = _hold(s, {"AAA": 0.75, "BBB": 0.25}, passive.HORIZON)
    _, run = _run(reg, s, _records(AAA=0, BBB=40))
    assert run.held[0] == {"AAA": 1.0} and run.held[45] == {"AAA": 0.75, "BBB": 0.25}
    assert shares(["BBB"], s.passive.weights) == {"BBB": 1.0}


def test_with_no_rebalance_the_book_starts_at_the_weights_and_then_drifts():
    reg, s = _registry(["AAA", "BBB"])
    _, run = _run(reg, _hold(s, {"AAA": 0.75, "BBB": 0.25}), _records(AAA=0, BBB=0))
    assert run.held[0] == {"AAA": 0.75, "BBB": 0.25} and len(run.trades) == 2
    assert run.held[-1]["AAA"] != pytest.approx(0.75, abs=1e-6)


def test_a_ticker_is_listed_from_the_series_that_the_run_read():
    reg, s = _registry(["AAA", "BBB"])
    hourly = Source("hourly", "AAA")
    reg.tickers["AAA"] = replace(reg.tickers["AAA"], hourly=hourly)
    hold = targets_for(_hold(s, {"AAA": 0.5, "BBB": 0.5}, passive.HORIZON))
    late = _records(AAA=40, BBB=0)
    day = market_of(reg, late, s, AT, Settings(FREE)).times[0]
    assert passive.policy(reg, late, hold)(day, {}) == {"BBB": 1.0}  # no daily bar of AAA yet
    both = {**late, hourly: _walk(120, seed=0)}
    assert passive.policy(reg, both, hold)(day, {}) == {"AAA": 0.5, "BBB": 0.5}


def test_a_ticker_with_no_close_yet_has_no_span():
    day = datetime(2020, 1, 2, tzinfo=UTC)
    assert day not in passive._Span([])
    assert day not in passive._Span([_line(0, {"Close": 0.0}), _line(0, {"Volume": 5.0})])
    assert day in passive._Span([_line(0, {"Close": 1.0})])  # one trading date
    assert day.replace(day=1) not in passive._Span([_line(0, {"Close": 1.0})])


# The verdict and the trials


def test_its_verdict_is_a_reference_with_no_test_of_an_edge():
    reg, s = _registry(["AAA", "BBB"])
    s = _hold(s, {"AAA": 1.0}, benchmark="BBB")
    reg.strategies["s"] = s
    e = evaluate(reg, _records(AAA=0, BBB=0), s, targets_for(s), AT, Settings(FREE))
    assert e.verdict == REFERENCE and e.trials == 1
    names = [c.name for c in e.checks]
    assert names[:3] == ["look-ahead oracle", "position", REFERENCE]
    assert not {"deflated Sharpe ratio", "StepM", "excess after costs and tax"} & set(names)
    assert not {"pool candidate", "competitor"} & set(names)  # it has no timing to test
    assert not {"exposure null p-value", "exposure null percentile"} & set(e.metrics)
    assert not {"dsr", "pbo"} & set(e.metrics) and {"sharpe", "excess after tax"} <= set(e.metrics)
    note = next(c for c in e.checks if c.name == REFERENCE)
    assert note.passed and note.reason == reference.REASON
    active = replace(s, passive=None)
    judged = evaluate(reg, _records(AAA=0, BBB=0), active,
                      lambda _d, now: {"AAA": 1.0 if now.day % 2 else 0.5}, AT,
                      Settings(FREE))  # its exposure varies, so the null applies  # fmt: skip
    assert judged.verdict != REFERENCE and "dsr" in judged.metrics
    assert "pool candidate" in {c.name for c in judged.checks}
    assert "exposure null p-value" in judged.metrics


def test_a_reference_needs_no_rerun_on_flattened_suspect_bars():
    reg, s = _registry(["AAA", "BBB"])
    s = _hold(s, {"AAA": 1.0}, benchmark="BBB")
    settings = Settings(FREE)
    sim = strategy_phases.simulated_strategy(reg, _records(AAA=0, BBB=0), s, targets_for(s), AT,
                                             settings)  # fmt: skip
    sim = replace(sim, suspect=Suspect(("AAA",), 1))
    assert strategy_phases._verdict(sim, s, AT, settings, None) == REFERENCE
    assert not strategy_phases.needs_reruns(sim, s, AT, settings, None)


def test_only_a_reference_loses_its_competitor_check_and_its_null():
    checks = (Check("competitor", False, "its own ticker"), Check("tax", True, "after tax"))
    metrics = dict.fromkeys((NULL_P, NULL_PCT, "sharpe"), Estimate(0.5))
    e = Evaluation("strategies", "s", "t", "t0", "t1", 1, metrics, checks, REFERENCE)
    assert [c.name for c in reference.untimed(e).checks] == ["tax"]
    assert set(reference.untimed(e).metrics) == {"sharpe"}
    rejected = replace(e, verdict="rejected")
    assert reference.untimed(rejected) is rejected


def test_a_passive_evaluation_writes_no_trial(tmp_path):
    registry, s, store = _stored(tmp_path)
    _prices(store)
    held = _hold(s, {"AAA": 1.0}, benchmark="cash")
    registry.strategies["s"] = held
    assert autoeval.run(registry, store, NOW) == {"s": "evaluated: reference"}
    assert Ledger(tmp_path).count("s") == 0
    assert autoeval.run(registry, store, NOW) == {}  # its version is done


def test_an_active_revision_is_deflated_by_the_trial_before_it(tmp_path, monkeypatch):
    registry, s, store = _stored(tmp_path)
    _prices(store)
    monkeypatch.setattr(autoeval, "targets_for", lambda _u: lambda _d, _n: {"AAA": 1.0})
    first = autoeval.evaluate_one(registry, store, s, NOW)
    revised = replace(s, parameters={"n": 2})
    second = autoeval.evaluate_one(registry, store, revised, NOW)
    assert (first.trials, second.trials) == (1, 2)
    found = [t.choices["fingerprint"] for t in Ledger(tmp_path).trials("s")]
    assert found == [fingerprint(s), fingerprint(revised)]


# A portfolio and the tick


def test_a_portfolio_holds_a_passive_core_beside_an_active_sleeve():
    reg, p, records = _pool()
    reg.strategies["a"] = _hold(reg.strategies["a"], {"AAA": 1.0}, benchmark="BBB")
    targets = {"a": targets_for(reg.strategies["a"]), "b": TARGETS["b"]}
    e = evaluate_portfolio(reg, records, p, targets, AT, Settings(FREE))
    plain = evaluate_portfolio(*_pool()[::2], p, TARGETS, AT, Settings(FREE))
    assert [r for _, r, _ in e.series] == pytest.approx([r for _, r, _ in plain.series])
    assert e.verdict in ("rejected", "candidate", "paper trade")  # the portfolio is a trial
    assert set(e.members) == {"a", "b"}


def test_a_passive_member_drifts_on_its_own_book_in_a_portfolio():
    reg, p, _ = _pool(weights=(0.5, 0.5))
    reg.strategies["a"] = _hold(reg.strategies["a"], {"AAA": 0.5, "BBB": 0.5})
    lines = {"AAA": [10.0, 20.0, 20.0], "BBB": [10.0, 10.0, 10.0]}
    records = {Source("prices", t): [_line(d, {"Close": c}) for d, c in enumerate(cs)]
               for t, cs in lines.items()}  # fmt: skip
    days = [datetime.fromisoformat(x["time"]) for x in records[Source("prices", "AAA")]]
    closes = {t: dict(zip(days, cs, strict=True)) for t, cs in lines.items()}
    targets = {"a": targets_for(reg.strategies["a"]), "b": lambda _d, _n: {}}
    policy = combined(reg, p, records, targets, closes=closes)
    assert policy(days[0], {}) == {"AAA": 0.25, "BBB": 0.25}
    # AAA doubled, so its own book is 2/3 and 1/3, whatever the portfolio's weights drifted to.
    assert policy(days[1], {"AAA": 0.9}) == pytest.approx({"AAA": 1 / 3, "BBB": 1 / 6})


def test_a_book_is_kept_only_when_it_holds_every_target():
    _, s = _registry(["AAA", "BBB"])
    target, held = {"AAA": 0.5, "BBB": 0.5}, {"AAA": 0.7, "BBB": 0.3}
    never = _hold(s, target)
    assert booked(never, target, held) == held
    assert booked(never, target, {"AAA": 1.0}) == target  # BBB just listed
    assert booked(never, target, {}) == target
    assert booked(replace(never, passive=passive.Passive(target, "horizon")), target, held) == (
        target)  # fmt: skip
    assert reads_book(never) and not reads_book(s) and booked(s, target, held) == target
    buffered = replace(s, rule={"sizing": {"buffer": "b"}}, parameters={"b": 0.5})
    near = {"AAA": 0.6, "BBB": 0.4}  # within half of each target, so neither trades
    assert reads_book(buffered) and booked(buffered, target, near) == near


def test_the_tick_buys_once_and_then_lets_the_book_drift(root, tmp_path):  # noqa: F811
    _write(root, "strategies", "core", _yaml("AAA, BBB", "{AAA: 0.5, BBB: 0.5}"))
    _status(root, "core", "live")
    reg, store = load(root), Store(tmp_path / "data")
    for t, closes in {"AAA": [10.0, 10.0, 20.0, 20.0], "BBB": [10.0] * 4}.items():
        for day, c in enumerate(closes, start=1):  # each bar is seen on its own day
            bar = Bar(f"2026-01-0{day}T00:00:00+00:00", {"Close": c})
            store.record(Source("prices", t), [bar], datetime(2026, 1, day, 12, tzinfo=UTC))
    s = reg.strategies["core"]
    acts = [tick.act_strategy(reg, store, s, datetime(2026, 1, d, 1, tzinfo=UTC), code({}))
            for d in (2, 5)]  # fmt: skip
    ledger = store.ledger("strategies", "core")
    assert acts == ["acted", "acted"]
    assert ledger[0]["targets"] == {"AAA": 0.5, "BBB": 0.5}
    assert ledger[1]["targets"] == pytest.approx({"AAA": 2 / 3, "BBB": 1 / 3})
    data = strategies.Data(reg, {Source("prices", t): [] for t in ("AAA", "BBB")})
    assert targets_for(s)(data, T0) == {}  # no price yet, so nothing to buy


# The draw


def _with_passive():
    reg = _drawn()
    held = _hold(reg.strategies["s1"], {"BBB": 1.0}, id="core", horizon="weekly")
    reg.strategies["core"] = held
    return reg


def test_a_draw_never_returns_or_counts_a_passive_strategy():
    plain, reg = _drawn(), _with_passive()
    kinds = Counter()
    for seed in range(400):
        found, want = draw.draw(reg, seed, NOW), draw.draw(plain, seed, NOW)
        assert found == want  # the same draw as with no passive strategy
        assert found.unit != "core" and "core" not in found.suggestions.get("strategies", [])
        kinds[found.kind, found.mode] += 1
    assert kinds["strategies", "revise"] and kinds["portfolios", "explore"]
    assert strategy_horizons(reg, "equities") == {"daily"}
    assert research_draws.used(reg) == research_draws.used(plain)
    del reg.strategies["s2"]  # one strategy and a passive one are too few for a portfolio
    assert {draw.draw(reg, s, NOW).kind for s in range(60)} == {"strategies", "research"}


# The site


def test_the_index_ranks_and_counts_a_reference_after_the_trials():
    rows = [_row("ref", REFERENCE, 2.0), _row("bad", "rejected", 0.1), _row("none", None, None)]
    assert [r.unit.id for r in best(rows)] == ["bad", "ref", "none"]
    assert counts(rows) == {"rejected": 1, "reference": 1, "not evaluated": 1}
