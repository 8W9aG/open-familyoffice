"""A strategy's own parameter search, counted as trials (#435)."""

import statistics
from dataclasses import replace
from pathlib import Path

import pytest

from open_familyoffice import search, spec
from open_familyoffice.fields import RegistryError
from open_familyoffice.harness import Settings, evaluate
from open_familyoffice.strategies import point_targets, targets_for
from open_familyoffice.units import Source
from tests.test_harness import AT, FREE, _registry, _walk

HERE = Path("registry/strategies/s.yaml")
PRICE = {"price": {}}
RULE = {"score": {"return": {"of": PRICE, "window": "lookback"}},
        "sizing": {"weights": "equal", "side": "long", "top": "holdings"}}  # fmt: skip
PARAMETERS = {"lookback": 20, "holdings": 1}


# Reading the grid


def test_a_grid_names_parameters_with_two_or_more_values_of_their_type():
    assert search.parse(HERE, {"lookback": [5, 10]}, PARAMETERS) == {"lookback": (5, 10)}
    assert search.parse(HERE, {}, PARAMETERS) == {}


@pytest.mark.parametrize(("data", "message"), [
    ([5, 10], "search is not a mapping"),
    ({"window": [5, 10]}, "search names 'window', which is not a parameter"),
    ({"lookback": [5]}, "search for 'lookback' needs a list of 2 or more values"),
    ({"lookback": 5}, "search for 'lookback' needs a list of 2 or more values"),
    ({"lookback": [5, 10.0]}, "each value searched for 'lookback' is a int"),
    ({"lookback": [5, True]}, "each value searched for 'lookback' is a int"),
])  # fmt: skip
def test_a_malformed_grid_is_refused(data, message):
    with pytest.raises(RegistryError, match=f"^registry/strategies/s.yaml: {message}"):
        search.parse(HERE, data, PARAMETERS)


def test_the_points_are_every_combination_with_the_search_cleared():
    _, s = _registry(["AAA"])
    s = replace(s, parameters={"a": 1, "b": "x", "c": True},
                search={"a": (1, 2), "b": ("x", "y")})  # fmt: skip
    got = search.points(s)
    assert [p.parameters for p in got] == [{"a": 1, "b": "x", "c": True},
                                           {"a": 1, "b": "y", "c": True},
                                           {"a": 2, "b": "x", "c": True},
                                           {"a": 2, "b": "y", "c": True}]  # fmt: skip
    assert all(p.search == {} for p in got) and s.parameters == {"a": 1, "b": "x", "c": True}


# The family of trials


def test_the_best_point_stands_in_for_the_run_and_the_rest_are_its_family():
    runs = [[0.01, -0.01, 0.02], [0.02, 0.0, 0.03], [0.0, 0.0, 0.0], [0.03]]
    others, variance = search.family(runs)
    assert others == [runs[0], runs[2], runs[3]]  # the second has the best ratio
    ratios = [statistics.fmean(r) / statistics.stdev(r) for r in runs[:2]] + [0.0, 0.0]
    assert variance == pytest.approx(statistics.variance(ratios))


# The evaluation, and point 4: a search of N lags counts as N trials


def _setup():
    registry, s = _registry(["AAA", "BBB"])
    s = replace(s, rule=spec.check(RULE, PARAMETERS), parameters=PARAMETERS)
    registry.strategies["s"] = s
    records = {Source("prices", "AAA"): _walk(160, 1), Source("prices", "BBB"): _walk(160, 2)}
    return registry, s, records


def test_a_searched_strategy_gets_the_dsr_of_its_points_run_as_separate_trials():
    registry, s, records = _setup()
    lags = (5, 10, 20, 40)
    searched = replace(s, search={"lookback": lags})
    points = search.points(searched)
    series = [[r for _, r, _ in evaluate(registry, records, p, point_targets(p), AT,
                                         Settings(FREE)).series] for p in points]  # fmt: skip
    others, variance = search.family(series)
    best = next(i for i, r in enumerate(series) if r not in others)
    # A strategy that tuned itself to the best lag runs as that lag does.
    tuned = evaluate(registry, records, searched, point_targets(points[best]), AT,
                     Settings(FREE))  # fmt: skip
    separate = evaluate(registry, records, points[best], point_targets(points[best]), AT,
                        Settings(FREE), family=(others, variance))  # fmt: skip
    assert len(others) == len(lags) - 1  # 4 points: 4 trials
    assert tuned.metrics["dsr"].value == pytest.approx(separate.metrics["dsr"].value)
    alone = evaluate(registry, records, points[best], point_targets(points[best]), AT,
                     Settings(FREE))  # fmt: skip
    assert tuned.metrics["dsr"].value < alone.metrics["dsr"].value  # one trial deflates less


def test_a_code_strategy_with_a_grid_needs_with_parameters(monkeypatch):
    registry, s, records = _setup()
    coded = replace(s, id="coded", rule=None, search={"lookback": (5, 10)})
    monkeypatch.setattr("open_familyoffice.searched.point_targets", lambda p: None)
    with pytest.raises(ValueError, match="coded declares a search, but its code has no with_"):
        evaluate(registry, records, coded, targets_for(s), AT, Settings(FREE))


def test_point_targets_binds_a_rule_or_a_module_s_with_parameters(monkeypatch):
    import importlib
    import types

    _, s, _ = _setup()
    assert point_targets(s) is not None
    module = types.SimpleNamespace(with_parameters=lambda params: ("bound", params))
    asked = []
    monkeypatch.setattr(importlib, "import_module", lambda name: asked.append(name) or module)
    coded = replace(s, id="my-code", rule=None)
    assert point_targets(coded) == ("bound", PARAMETERS)
    assert asked == ["open_familyoffice.strategies.my_code"]
    monkeypatch.setattr(importlib, "import_module", lambda name: types.SimpleNamespace())
    assert point_targets(coded) is None


def test_a_ratio_needs_two_returns_that_differ():
    assert search._sharpe([0.01]) == 0.0 and search._sharpe([0.01, 0.01]) == 0.0
    assert search._sharpe([0.01, 0.03]) == pytest.approx(0.02 / statistics.stdev([0.01, 0.03]))


def test_each_point_runs_through_the_evaluation_s_feed(monkeypatch):
    import open_familyoffice.harness as harness

    registry, s, records = _setup()
    feeds = []
    real = harness.strategy_policy

    def watch(registry, strategy, records, targets, feed):
        feeds.append(feed)
        return real(registry, strategy, records, targets, feed)

    monkeypatch.setattr(harness, "strategy_policy", watch)
    sentinel = harness.basis
    searched = replace(s, search={"lookback": (5, 10)})
    evaluate(registry, records, searched, targets_for(s), AT, Settings(FREE, feed=sentinel))
    # The run, the oracle, the two search points, and the fragility probe's five crisis reruns.
    assert len(feeds) == 2 + 1 + 1 + 5
    assert all(f is sentinel for f in feeds)


def test_a_strategy_file_with_a_search_loads_it():
    from open_familyoffice import units

    data = {"name": "S", "description": "D", "horizon": "daily", "status": "prelive",
            "tickers": ["AAA"], "parameters": {"lookback": 20},
            "search": {"lookback": [10, 20]}}  # fmt: skip
    assert units._strategy(HERE, data).search == {"lookback": (10, 20)}
    with pytest.raises(RegistryError, match="^registry/strategies/s.yaml: edges"):
        units._strategy(HERE, data | {"edges": "macro"})
    with pytest.raises(RegistryError, match="^registry/strategies/s.yaml: search is not"):
        units._strategy(HERE, data | {"search": "lookback"})  # the error names the file
