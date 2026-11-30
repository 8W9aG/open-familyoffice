"""No strategy is posted without a backtest (scripts/backtest.py).

The maintainer decided on 2026-11-29 that a strategy can't be posted without its backtest. So
each strategy in the registry needs ``backtests/<id>.json``, written by the script, and the
strategy must not have changed since that run.
"""

import importlib
import json
import sys
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from open_familyoffice import units
from open_familyoffice.evaluation import VERDICTS
from open_familyoffice.units import Source

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
backtest = importlib.import_module("backtest")
REGISTRY = units.load()


@pytest.mark.parametrize("strategy", sorted(REGISTRY.strategies))
def test_every_strategy_has_a_backtest_of_its_current_rule(strategy):
    path = backtest.BACKTESTS / f"{strategy}.json"
    run = f"uv run python scripts/backtest.py {strategy} --store <a scratch folder>"
    assert path.exists(), f"{strategy} has no backtest: run `{run}` and commit {path.name}"
    kept = json.loads(path.read_text())
    unit = REGISTRY.strategies[strategy]
    assert kept["fingerprint"] == backtest.fingerprint(unit), (
        f"{strategy} changed since its backtest: run `{run}` again and commit {path.name}"
    )
    assert kept["strategy"] == strategy
    assert kept["verdict"] in VERDICTS
    assert kept["periods"] > 0 and kept["checks"]
    for side in ("strategy, net", "buy and hold"):
        assert set(kept[side]) == {"total", "a year", "volatility", "sharpe", "max drawdown"}


def test_every_backtest_belongs_to_a_registered_strategy():
    orphans = {p.stem for p in backtest.BACKTESTS.glob("*.json")} - set(REGISTRY.strategies)
    assert not orphans, f"remove the backtests of strategies that are gone: {sorted(orphans)}"


def test_the_fingerprint_changes_with_what_decides_the_result(tmp_path):
    unit = REGISTRY.strategies["spy-intraday-momentum"]
    base = backtest.fingerprint(unit)
    assert backtest.fingerprint(unit) == base  # the same strategy, the same hash
    changed = [
        replace(unit, parameters={**unit.parameters, "first_bar": 4}),
        replace(unit, tickers=("QQQ",)),
        replace(unit, horizon="daily"),
        replace(unit, datasets=(Source("fred", "VIXCLS"),)),
        replace(unit, rule={**unit.rule, "sizing": {"weights": "equal", "side": "long"}}),
    ]
    assert len({base, *(backtest.fingerprint(u) for u in changed)}) == len(changed) + 1
    assert backtest.fingerprint(replace(unit, description="new words")) == base
    coded = replace(unit, id="by-hand", rule=None)
    no_module = backtest.fingerprint(coded, tmp_path)
    (tmp_path / "by_hand.py").write_text("def targets(data, now):\n    return {}\n")
    with_module = backtest.fingerprint(coded, tmp_path)
    (tmp_path / "by_hand.py").write_text("def targets(data, now):\n    return {'SPY': 1.0}\n")
    assert len({no_module, with_module, backtest.fingerprint(coded, tmp_path)}) == 3


def test_a_record_keeps_the_verdict_the_metrics_and_no_series():
    unit = REGISTRY.strategies["spy-intraday-momentum"]
    rows = [["2024-01-01T00:00:00+00:00", 0.1, 0.0], ["2025-01-01T00:00:00+00:00", -0.1, 0.2]]
    checks = [{"name": "look-ahead oracle", "passed": True, "reason": "caught"}]
    result = {"series": rows, "verdict": "rejected", "checks": checks,
              "metrics": {"costs": {"value": 0.01, "se": None}, "other": {"value": 9}}}  # fmt: skip
    when = datetime(2026, 11, 29, tzinfo=UTC)
    kept = backtest.record(unit, result, when)
    assert kept["fingerprint"] == backtest.fingerprint(unit)
    assert kept["run"] == when.isoformat()
    assert (kept["start"], kept["end"], kept["periods"]) == (rows[0][0], rows[-1][0], 2)
    assert kept["verdict"] == "rejected" and kept["checks"] == checks
    assert kept["strategy, net"]["total"] == pytest.approx(-0.01)
    assert kept["buy and hold"]["total"] == pytest.approx(0.2)
    assert kept["metrics"] == {"costs": 0.01}  # only the kept metrics
    assert "series" not in kept
