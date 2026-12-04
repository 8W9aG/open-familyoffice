"""The draw of the next strategy or portfolio to build (#610)."""

import json
import random
from collections import Counter
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest
from click.testing import CliRunner

from open_familyoffice import draw as d
from open_familyoffice.units import (
    PREDICTION,
    SHARED_POOL,
    SPORTS_BETTING,
    WEIGHTINGS,
    Dataset,
    Holding,
    Portfolio,
    Registry,
    Source,
    Strategy,
    Ticker,
)

NOW = datetime(2026, 12, 1, 20, 40, 5, tzinfo=UTC)


def _dataset(i, frequencies=("daily",), strategies=()):
    return Dataset(i, i, "D", "p", "https://example.org/", "free", frequencies, "free", "derived",
                   strategies=list(strategies))  # fmt: skip


def _ticker(i, market, dataset="prices", tradable=True):
    return Ticker(i, i, market, "X", True, "USD", (Source(dataset, i),), tradable=tradable)


def _strategy(i, tickers, horizon="daily"):
    return Strategy(i, i, "D", horizon, "prelive", tuple(tickers), ())


def _registry(strategies=("s1", "s2"), portfolios=()):
    datasets = {"prices": _dataset("prices", strategies=["s1"]),
                "monthly": _dataset("monthly", ("monthly",)),
                "macro": _dataset("macro", strategies=["s1"])}  # fmt: skip
    tickers = {"AAA": _ticker("AAA", "equities"), "BBB": _ticker("BBB", "equities"),
               "GLD": _ticker("GLD", "commodities", "monthly"),
               "CPI": _ticker("CPI", "economic", "macro"),
               "OLD": _ticker("OLD", "bonds", tradable=False)}  # fmt: skip
    built = {"s1": _strategy("s1", ["AAA"]), "s2": _strategy("s2", ["GLD"], "monthly")}
    units = {s: built[s] for s in strategies}
    folios = {p: Portfolio(p, p, "D", "prelive", (Holding("s1", None), Holding("s2", None)))
              for p in portfolios}  # fmt: skip
    return Registry(datasets, tickers, units, folios)


# What can be priced


def test_a_dataset_prices_its_frequency_and_every_coarser_one():
    found = d.priced(_registry())
    assert found == {"equities": {"quarterly", "monthly", "weekly", "daily"},
                     "commodities": {"quarterly", "monthly"}}  # fmt: skip


def test_a_unit_s_markets_and_horizons():
    reg = _registry(portfolios=("p",))
    assert d.markets_of(reg, reg.strategies["s1"]) == {"equities"}
    assert d._built(reg, "strategies") == [("s1", {"equities"}, {"daily"}),
                                           ("s2", {"commodities"}, {"monthly"})]  # fmt: skip
    assert d._built(reg, "portfolios") == [("p", {"equities", "commodities"},
                                            {"daily", "monthly"})]  # fmt: skip


# The stages


def test_the_kind_is_a_strategy_ten_times_as_often_as_a_portfolio():
    kinds = Counter(d.draw(_registry(), seed, NOW).kind for seed in range(1100))
    assert kinds["portfolios"] / 1100 == pytest.approx(1 / 11, abs=0.02)


def test_with_too_few_strategies_a_portfolio_draw_is_a_strategy():
    reg = _registry(strategies=("s1",))
    seed = next(s for s in range(100) if random.Random(s).choices([0, 1], [10, 1])[0] == 1)
    found = d.draw(reg, seed, NOW)
    assert found.kind == "strategies"
    assert found.notes[0] == "kind: a portfolio needs two strategies to hold, so this is a strategy"


def test_revise_grows_more_likely_with_units_up_to_its_cap():
    rng = random.Random(1)
    rates = []
    for n in (0, 5, 20, 10_000):
        found = []
        for _ in range(4000):
            stub = d.Draw("x", "t", 0, "strategies")
            d._mode(rng, [None] * n, stub)
            found.append(stub.mode == "revise")
        rates.append(sum(found) / 4000)
    assert rates[0] == 0 and rates[1] == pytest.approx(5 / 25, abs=0.03)
    assert rates[2] == pytest.approx(0.5, abs=0.03)
    assert rates[3] == pytest.approx(d.REVISE_CAP, abs=0.03)


def test_weights_favour_options_with_few_units_and_none_held():
    assert d._weights(["a", "b", "c"], Counter({"a": 3}), {"c"}) == [0.25, 1.0, 0.5]


def test_a_market_or_horizon_with_no_dataset_is_drawn_again_and_recorded():
    reg = _registry()
    seen = [d.draw(reg, seed, NOW) for seed in range(60)]
    assert {x.market for x in seen} <= {"equities", "commodities"}
    assert all(x.horizon in d.priced(reg)[x.market] for x in seen)
    reasons = {r for x in seen for r in x.redraws}
    assert "market bonds: no registered dataset prices it" in reasons
    assert "horizon hourly: no registered dataset prices equities at it" in reasons


def test_a_portfolio_s_market_needs_a_strategy_in_it():
    reg = replace(_registry(), tickers={**_registry().tickers, "TLT": _ticker("TLT", "bonds")})
    stub = d.Draw("x", "t", 0, "portfolios")
    for seed in range(40):
        d._market(random.Random(seed), reg, stub, [], set())
        assert stub.market in {"equities", "commodities"}
    assert any("bonds: a portfolio needs a strategy in it" in r for r in stub.redraws)


def test_no_market_at_all_is_an_error():
    reg = Registry({"monthly": _dataset("monthly", ("monthly",))}, {}, {}, {})
    with pytest.raises(
        ValueError, match="^no market can be drawn: no registered dataset prices one$"
    ):
        d._market(random.Random(0), reg, d.Draw("x", "t", 0, "strategies"), [], set())


def test_horizons_with_many_units_are_drawn_less_often():
    reg = _registry()
    built = [("x", {"equities"}, {"daily"})] * 30  # thirty daily units
    seen = Counter()
    for seed in range(400):
        stub = d.Draw("x", "t", 0, "strategies", market="equities")
        d._horizon(random.Random(seed), reg, stub, built, set())
        seen[stub.horizon] += 1
    assert seen["daily"] < 40 < seen["weekly"]  # uniform would give each about 100


def test_held_markets_and_horizons_are_drawn_less_often():
    reg = _registry()
    free = Counter(d.draw(reg, s, NOW).market for s in range(600))
    held = Counter(d.draw(reg, s, NOW, {("equities", "daily"), ("equities", "monthly"),
                                        ("equities", "weekly"), ("equities", "quarterly")}).market
                   for s in range(600))  # fmt: skip
    assert held["equities"] < free["equities"]


# What a draw suggests


def test_a_revise_draw_names_a_unit_in_its_market_and_horizon():
    reg = _registry()
    drawn = {s: d.draw(reg, s, NOW) for s in range(500)}
    seed = next(s for s, x in drawn.items() if x.mode == "revise" and x.kind == "strategies")
    found = d.draw(reg, seed, NOW)
    assert found.unit == {"equities": "s1", "commodities": "s2"}[found.market]
    assert found.suggestions == {}


def test_a_revise_draw_with_nothing_to_revise_explores():
    stub = d.Draw("x", "t", 0, "strategies", "revise", "equities", "weekly")
    d._suggest(random.Random(0), _registry(), stub, d._built(_registry(), "strategies"))
    assert stub.mode == "explore" and stub.unit is None
    assert stub.notes == ["mode: no strategies in equities at weekly to revise, so explore"]


def test_an_explore_strategy_gets_the_least_used_tickers_and_datasets_first():
    stub = d.Draw("x", "t", 0, "strategies", "explore", "equities", "daily")
    d._suggest(random.Random(0), _registry(), stub, [])
    assert stub.suggestions["tickers"] == ["BBB", "AAA"]  # AAA is s1's
    assert stub.suggestions["datasets"] == ["prices"]
    assert stub.suggestions["signals"] == ["monthly", "macro"]  # s1 reads macro, so it is last
    for seed in range(10):  # whatever the ties' order, the one read stays last
        again = d.Draw("x", "t", 0, "strategies", "explore", "equities", "daily")
        d._suggest(random.Random(seed), _registry(), again, [])
        assert again.suggestions["signals"][-1] == "macro"
    monthly = d.Draw("x", "t", 0, "strategies", "explore", "commodities", "quarterly")
    d._suggest(random.Random(0), _registry(), monthly, [])
    assert monthly.suggestions["tickers"] == ["GLD"]
    ids = [str(i) for i in range(9)]
    picked = d._least(random.Random(0), ids, Counter({i: 1 for i in ids[:4]}))
    assert len(picked) == d.SUGGESTIONS and set(picked) == set(ids[4:])  # the unused, first


def test_an_explore_portfolio_holds_a_strategy_in_its_market():
    reg = _registry()
    for seed in range(30):
        stub = d.Draw("x", "t", 0, "portfolios", "explore", "commodities", "monthly")
        d._suggest(random.Random(seed), reg, stub, [])
        assert stub.suggestions["strategies"] == ["s1", "s2"]  # each once, s2 in the market
        assert stub.suggestions["weighting"][0] in WEIGHTINGS


def test_an_explore_portfolio_of_bets_never_draws_the_shared_pool():
    reg = _registry()
    for market in (SPORTS_BETTING, PREDICTION):
        gld = replace(reg.tickers["GLD"], market=market)  # s2 is in this market now
        reg = replace(reg, tickers={**reg.tickers, "GLD": gld})
        drawn = set()
        for seed in range(60):
            stub = d.Draw("x", "t", 0, "portfolios", "explore", market, "monthly")
            drawn |= set(d._portfolio(random.Random(seed), reg, stub)["weighting"])
        assert drawn == set(WEIGHTINGS) - {SHARED_POOL}
    reg = _registry()
    drawn = set()
    for seed in range(60):
        stub = d.Draw("x", "t", 0, "portfolios", "explore", "commodities", "monthly")
        drawn |= set(d._portfolio(random.Random(seed), reg, stub)["weighting"])
    assert SHARED_POOL in drawn


def test_an_explore_portfolio_with_a_betting_member_in_another_market_never_draws_the_pool():
    # The draw is in commodities (s2), and s1 bets: a mixed portfolio is sleeves (#1709).
    reg = _registry()
    for market in (SPORTS_BETTING, PREDICTION):
        aaa = replace(reg.tickers["AAA"], market=market)
        bets = replace(reg, tickers={**reg.tickers, "AAA": aaa})
        drawn = set()
        for seed in range(60):
            stub = d.Draw("x", "t", 0, "portfolios", "explore", "commodities", "monthly")
            drawn |= set(d._portfolio(random.Random(seed), bets, stub)["weighting"])
        assert drawn == set(WEIGHTINGS) - {SHARED_POOL}


# The ledger, the steps and the command


def test_the_ledger_records_each_draw_and_recent_ones_hold_their_place(tmp_path):
    folder = tmp_path / "registry" / "draws"
    assert d.entries(folder) == []
    first = d.draw(_registry(), 7, NOW - timedelta(days=d.CLAIM_DAYS, seconds=1))
    second = d.draw(_registry(), 8, NOW)
    d.record(folder, second)  # the newer first: entries come back in drawn_at order
    d.record(folder, first)
    lines = d.entries(folder)
    assert [e["id"] for e in lines] == [first.id, second.id]
    assert lines[1]["branch"] == f"experiment/{second.id}" and lines[1]["seed"] == 8
    assert d.held(lines, NOW) == {(second.market, second.horizon)}
    edge = [dict(lines[0], drawn_at=(NOW - timedelta(days=d.CLAIM_DAYS)).isoformat())]
    assert d.held(edge, NOW) == {(first.market, first.horizon)}  # exactly the days: still held
    assert second.id == "draw-1201204005"


# One file per draw, so two draws never conflict (#1076)


def test_two_draws_add_two_new_files_and_change_no_existing_one(tmp_path):
    folder = tmp_path / "draws"
    first = d.draw(_registry(), 1, NOW)
    path = d.record(folder, first)
    assert path == folder / f"{first.id}.json" == d.path_of(folder, first)
    before = path.read_bytes()
    second = d.draw(_registry(), 2, NOW + timedelta(seconds=1))
    d.record(folder, second)
    assert sorted(p.name for p in folder.iterdir()) == [f"{first.id}.json", f"{second.id}.json"]
    assert path.read_bytes() == before  # the first draw's file is untouched
    assert before.decode() == json.dumps(d.asdict(first) | {"branch": first.branch},
                                         indent=2) + "\n"  # fmt: skip


def test_a_draw_whose_id_is_taken_is_refused_not_overwritten(tmp_path):
    folder = tmp_path / "draws"
    first = d.draw(_registry(), 1, NOW)
    path = d.record(folder, first)
    before = path.read_bytes()
    with pytest.raises(FileExistsError):
        d.record(folder, d.draw(_registry(), 2, NOW))  # the same second, so the same id
    assert path.read_bytes() == before


def test_the_shared_ledger_file_never_comes_back():
    from pathlib import Path

    root = Path(__file__).parents[1]
    assert not (root / "registry" / "draws.jsonl").exists()
    assert (
        not (root / ".gitattributes").exists()
        or "draws" not in (root / ".gitattributes").read_text()
    )
    assert Path("registry/draws") == d.LEDGER
    for path in (root / d.LEDGER).glob("*.json"):  # each draw's file is named by its id
        assert json.loads(path.read_text())["id"] == path.stem


def test_the_steps_fill_in_the_id_branch_and_unit():
    explore = d.Draw("draw-1", "t", 0, "strategies", "explore", "equities", "daily",
                     suggestions={"tickers": ["AAA"]})  # fmt: skip
    steps = d.steps(explore)
    assert steps[0] == "git fetch origin && git switch -c experiment/draw-1 origin/main"
    assert steps[1] == 'read the suggestions: {"tickers": ["AAA"]}'
    assert steps[2] == ("write the thesis in registry/strategies/<id>.md before any test: the "
                        "claim, the mechanism, its sources, the exact rule, the result expected "
                        "and what refutes it")  # fmt: skip
    assert steps[3].startswith("git add registry/draws/draw-1.json registry/strategies/<id>.md")
    assert "uv run python scripts/backtest.py <id>" in steps[4]  # through the cache (#1093)
    assert steps[5] == (
        "write up the result in registry/strategies/<id>.md, whatever it is, "
        "and open a literature issue for each new source"
    )
    revise = d.Draw("draw-2", "t", 0, "portfolios", "revise", "bonds", "daily", unit="p1")
    steps = d.steps(revise)
    assert steps[1] == ("read registry/portfolios/p1.yaml and registry/portfolios/p1.md: "
                        "address what failed there, as a new trial in the same family")  # fmt: skip
    # The revision is a new unit: the steps never write over p1 or run it (#1217).
    assert steps[2].startswith("write the thesis in registry/portfolios/<id>.md")
    assert steps[3].startswith("git add registry/draws/draw-2.json registry/portfolios/<id>.md")
    assert steps[4] == ("write registry/portfolios/<id>.yaml as a spec, then run: uv run "
                        "open-familyoffice evaluate-portfolio <id> --store <folder>")  # fmt: skip
    assert steps[-1] == "land it with the land-experiment skill"
    revised = d.Draw("draw-3", "t", 0, "strategies", "revise", "bonds", "daily", unit="s1")
    assert d.steps(revised)[4] == (
        "write registry/strategies/<id>.yaml as a spec with `family:` naming the root of s1's "
        "family: s1's own `family`, or s1 when it has none, then run: "
        "uv run python scripts/backtest.py <id>"
    )
    assert "family" not in d.steps(explore)[4]


def test_the_command_draws_records_and_prints_the_steps(tmp_path, monkeypatch):
    from open_familyoffice import cli, units

    monkeypatch.setattr(units, "load", lambda root: _registry())
    args = ["draw", "--registry", str(tmp_path), "--seed", "4"]
    result = CliRunner().invoke(cli.main, [*args, "--steps"])
    assert result.exit_code == 0, result.output
    shown = json.loads(result.output.split("\n1. ")[0])
    assert shown["seed"] == 4 and shown["branch"].startswith("experiment/draw-")
    assert "\n7. land it with the land-experiment skill" in result.output
    assert len(d.entries(tmp_path / "draws")) == 1
    dry = CliRunner().invoke(cli.main, [*args, "--dry-run"])
    assert dry.exit_code == 0 and "\n1. " not in dry.output
    assert len(d.entries(tmp_path / "draws")) == 1  # a dry run leaves the ledger
    clock = CliRunner().invoke(cli.main, ["draw", "--registry", str(tmp_path), "--dry-run"])
    assert clock.exit_code == 0 and json.loads(clock.output)["seed"] >= 0


def test_the_ledger_records_the_driver_only_for_a_model_that_isnt_claude(tmp_path, monkeypatch):
    from open_familyoffice import cli, units

    one = d.draw(_registry(), 1, NOW)
    assert "driver" not in json.loads(d.record(tmp_path / "a", one).read_text())
    kept = json.loads(d.record(tmp_path / "b", one, "deepseek/deepseek-flash").read_text())
    assert kept["driver"] == "deepseek/deepseek-flash"

    # The command reads the driver from the environment that scripts/provider.py sets.
    monkeypatch.setattr(units, "load", lambda root: _registry())
    monkeypatch.setenv(d.DRIVER, "muse/muse-spark-1.3-contributor")
    result = CliRunner().invoke(cli.main, ["draw", "--registry", str(tmp_path), "--seed", "5"])
    assert result.exit_code == 0, result.output
    (path,) = (tmp_path / "draws").glob("*.json")
    assert json.loads(path.read_text())["driver"] == "muse/muse-spark-1.3-contributor"
    monkeypatch.setenv(d.DRIVER, "")  # an empty value records no driver
    args = ["draw", "--registry", str(tmp_path / "c"), "--seed", "6"]
    result = CliRunner().invoke(cli.main, args)
    (path,) = (tmp_path / "c" / "draws").glob("*.json")
    assert "driver" not in json.loads(path.read_text())


def test_an_hourly_draw_in_a_market_with_no_long_hourly_source_is_noted():
    reg = _registry()
    reg.datasets["prices"] = _dataset("prices", ("daily", "hourly"))
    note = ("horizon hourly: no ticker in equities has a long hourly source, so a backtest reads "
            "about 730 days of Yahoo's hourly bars, too few to judge (#1360)")  # fmt: skip

    def hourly_notes(registry):
        found = []
        for seed in range(200):
            stub = d.Draw("x", "t", 0, "strategies", market="equities")
            d._horizon(random.Random(seed), registry, stub, [], set())
            found.append((stub.horizon, stub.notes))
        return found

    seen = hourly_notes(reg)
    assert {h for h, _ in seen} >= {"hourly", "daily"}
    assert all(notes == ([note] if h == "hourly" else []) for h, notes in seen)
    long = Ticker("AAA", "A", "equities", "X", True, "USD", (Source("prices", "AAA"),),
                  hourly=Source("prices", "AAA.H"))  # fmt: skip
    other = Ticker("ZZZ", "Z", "bonds", "X", True, "USD", (Source("prices", "ZZZ"),),
                   hourly=Source("prices", "ZZZ.H"))  # fmt: skip
    with_long = replace(reg, tickers={**reg.tickers, "AAA": long})
    assert all(not notes for _, notes in hourly_notes(with_long))
    with_other = replace(reg, tickers={**reg.tickers, "ZZZ": other})  # another market's
    assert any(notes for _, notes in hourly_notes(with_other))


def test_only_a_draw_held_in_the_same_market_weighs_its_horizon_down():
    reg = _registry()

    def horizons(held):
        out = []
        for seed in range(100):
            stub = d.Draw("x", "t", 0, "strategies", market="equities")
            d._horizon(random.Random(seed), reg, stub, [], held)
            out.append(stub.horizon)
        return out

    assert horizons({("commodities", "daily")}) == horizons(set())
    assert horizons({("equities", "daily")}) != horizons(set())
