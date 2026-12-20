"""The ``pool`` block of a shared-pool portfolio: its budget, sizes and gates (#3485)."""

from __future__ import annotations

from dataclasses import replace

import pytest
import yaml

from open_familyoffice import backtests
from open_familyoffice.fields import RegistryError
from open_familyoffice.phases import portfolio_backtests
from open_familyoffice.pooling.pool_spec import PoolSpec, read
from open_familyoffice.units import Holding, Portfolio, Registry, _portfolio
from open_familyoffice.weightings import SHARED_POOL, fixed_weights

CALM = {"id": "calm", "series": {"dataset": "fred", "symbol": "V"}, "test": "zscore-at-most",
        "window": 9, "level": 1.0, "reason": "why"}  # fmt: skip


def _path(tmp_path):
    (tmp_path / "regimes.yaml").write_text(yaml.safe_dump({"regimes": [CALM]}))
    return tmp_path / "portfolios" / "p.yaml"


def _read(tmp_path, block, weighting=SHARED_POOL):
    return read(_path(tmp_path), {"pool": block}, weighting, ["a", "b"])


def test_a_portfolio_reads_its_pool_block(tmp_path):
    data = {"name": "P", "description": "D", "status": "prelive", "weighting": SHARED_POOL,
            "strategies": [{"strategy": "a"}, {"strategy": "b"}],
            "pool": {"budget": 10, "sizes": {"a": 2}, "gates": {"b": "calm"}}}  # fmt: skip
    pool = _portfolio(_path(tmp_path), data).pool
    rule = {k: v for k, v in CALM.items() if k != "reason"}
    assert pool == PoolSpec(10.0, {"a": 2.0}, {"b": "calm"}, {"calm": rule})
    assert pool.hashed() == {"budget": 10.0, "sizes": {"a": 2.0}, "gates": {"b": "calm"},
                             "rules": {"calm": rule}, "search": [1, 0.0]}  # fmt: skip
    del data["pool"]
    assert _portfolio(_path(tmp_path), data).pool is None


def test_an_empty_block_gives_the_defaults_and_needs_no_regimes(tmp_path):
    found = read(tmp_path / "portfolios" / "p.yaml", {"pool": {}}, SHARED_POOL, ["a"])
    assert found == PoolSpec(1.0, {}, {}, {})


@pytest.mark.parametrize(
    ("block", "match"),
    [
        ({"budget": 0}, "the pool's budget is 0: give a number above 0 and at most 10"),
        ({"budget": 10.5}, "the pool's budget is 10.5"),
        ({"budget": True}, "the pool's budget is True"),
        ({"budget": "3"}, "the pool's budget is '3'"),
        ({"sizes": {"a": 0}}, "the pool's size of a is not a number above 0"),
        ({"sizes": ["a"]}, "the pool's sizes is not a mapping by strategy"),
        ({"sizes": {"z": 1, "y": 1}}, "the pool's sizes names y, z, not held"),
        ({"gates": {"z": "calm"}}, "the pool's gates names z, not held"),
        ({"gates": {"a": "panic"}}, "the pool's gates name panic, no regime of"),
        ({"size": 1}, "unknown size"),
        ({"search": {"trials": 9}}, "missing variance"),
        ({"search": {"trials": 1, "variance": 1}}, "search has 1 trials: give 2 or more"),
        ({"search": {"trials": True, "variance": 1}}, "search has True trials"),
        ({"search": {"trials": 2.5, "variance": 1}}, "search has 2.5 trials"),
        ({"search": {"trials": 9, "variance": 0}}, "variance of the pool's search is not above"),
    ],
)
def test_a_bad_block_is_refused(tmp_path, block, match):
    with pytest.raises(RegistryError, match=match) as error:
        _read(tmp_path, block)
    assert str(error.value).startswith(f"{tmp_path / 'portfolios' / 'p.yaml'}: ")


def test_gates_with_no_regime_are_listed_with_the_file_of_the_regimes(tmp_path):
    with pytest.raises(RegistryError) as error:
        _read(tmp_path, {"gates": {"a": "panic", "b": "fear"}})
    file = tmp_path / "regimes.yaml"
    assert str(error.value).endswith(f": the pool's gates name fear, panic, no regime of {file}")


def test_a_portfolio_s_error_names_its_file(tmp_path):
    data = {"name": "P", "description": "D", "status": "prelive", "weighting": SHARED_POOL,
            "strategies": [{"strategy": "a"}, {"strategy": "b"}]}  # fmt: skip
    path = _path(tmp_path)
    for bad in ({"cap": 2}, {"buffer": 2}, {"wanted": 1}):
        with pytest.raises(RegistryError) as error:
            _portfolio(path, {**data, **bad})
        assert str(error.value).startswith(f"{path}: ")


def test_a_block_states_its_search(tmp_path):
    found = _read(tmp_path, {"search": {"trials": 2, "variance": 1}})
    assert (found.trials, found.variance) == (2, 1.0)


def test_a_block_needs_the_shared_pool(tmp_path):
    with pytest.raises(RegistryError, match="goes only with the shared_pool weighting"):
        _read(tmp_path, {}, "equal")


def test_fixed_weights_are_for_all_or_none_and_sum_to_1(tmp_path):
    assert fixed_weights(tmp_path, [None, None]) == []
    assert fixed_weights(tmp_path, [0.4, 0.6]) == [0.4, 0.6]
    with pytest.raises(RegistryError, match="give every strategy a weight, or none"):
        fixed_weights(tmp_path, [0.5, None])
    with pytest.raises(RegistryError, match=r"the weights sum to 0\.9, not 1"):
        fixed_weights(tmp_path, [0.4, 0.5])


def test_the_fingerprint_reads_the_block_and_the_gate_s_rule(monkeypatch):
    monkeypatch.setattr(backtests, "fingerprint", lambda *_a: "f")
    plain = Portfolio("p", "P", "D", "prelive", (Holding("a", None),), weighting=SHARED_POOL)
    reg = Registry({}, {}, {"a": None}, {})
    gate = PoolSpec(1.0, {}, {"a": "calm"}, {"calm": {"level": 1.0}})
    moved = replace(gate, rules={"calm": {"level": 2.0}})
    prints = [portfolio_backtests.portfolio_fingerprint(reg, replace(plain, pool=x))
              for x in (None, PoolSpec(), gate, moved)]  # fmt: skip
    assert len(set(prints)) == 4
