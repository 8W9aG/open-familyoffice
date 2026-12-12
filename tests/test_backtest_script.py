"""The backtest script's metrics (scripts/backtest.py)."""

import importlib
import math
import sys
from pathlib import Path

import pytest

from open_familyoffice.labels import FLAT
from open_familyoffice.metrics import eta, lag1

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
backtest = importlib.import_module("backtest")


def test_the_summary_compounds_annualises_and_finds_the_worst_fall():
    returns = [0.1, -0.5, 0.2, 0.1]  # 1.1, 0.55, 0.66, 0.726
    got = backtest.summary(returns, years=2.0)
    assert got["total"] == pytest.approx(0.726 - 1)
    assert got["a year"] == pytest.approx(0.726**0.5 - 1)
    assert got["max drawdown"] == pytest.approx(0.55 / 1.1 - 1)
    sd = math.sqrt(sum((r + 0.025) ** 2 for r in returns) / 4)  # the mean is -0.025
    assert got["volatility"] == pytest.approx(sd * math.sqrt(2))  # 4 periods over 2 years
    # Lo's η(q) at the returns' lag-1 autocorrelation annualises the ratio (#2745).
    assert got["sharpe"] == pytest.approx(-0.025 / sd * eta(2, lag1(returns)))
    assert got["sharpe"] != pytest.approx(-0.025 / sd * math.sqrt(2))


def test_the_sortino_ratio_charges_only_the_losses():
    returns = [0.1, -0.05, 0.02, -0.01]
    down = math.sqrt((0.05**2 + 0.01**2) / 4)  # over all four periods
    got = backtest.summary(returns, years=2.0)
    assert got["sortino"] == pytest.approx(0.015 / down * eta(2, lag1(returns)))
    assert math.isnan(backtest.summary([0.01, 0.02], years=1.0)["sortino"])  # no loss
    assert math.isnan(backtest.summary([-FLAT], years=1.0)["sortino"])  # a downside of FLAT is none


def test_a_flat_series_has_no_sharpe_ratio_and_no_drawdown():
    got = backtest.summary([0.0, 0.0], years=1.0)
    assert math.isnan(got["sharpe"])
    assert got["max drawdown"] == 0.0
    assert got["total"] == 0.0


@pytest.mark.parametrize(("returns", "years"), [([], 1.0), ([0.1], 0.0), ([0.1], -1.0)])
def test_an_empty_series_or_span_is_refused(returns, years):
    with pytest.raises(ValueError, match="at least one return over a positive span"):
        backtest.summary(returns, years)


def test_the_table_sets_the_strategy_beside_its_benchmark():
    rows = [["2024-01-01T00:00:00+00:00", 0.1, 0.0], ["2025-01-01T00:00:00+00:00", -0.1, 0.2]]
    text = backtest.table(rows)
    assert text.splitlines()[0] == "2024-01-01 to 2025-01-01, 2 periods"
    assert "| Total | -1.0% | +20.0% |" in text  # 1.1 × 0.9 and 1.0 × 1.2
    assert "| Volatility | 14.1% | 14.1% |" in text and "| Max drawdown | -10.0% | 0.0% |" in text
    assert "| Sharpe ratio | +0.00 | +1.41 |" in text  # 2 periods a year


def test_missing_tickers_lists_strategy_and_benchmark_tickers_with_no_bars():
    import tempfile

    from open_familyoffice.units import Source, load
    from tests.test_units import _write

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        from tests.test_units import DATASET, STRATEGY, TICKER

        _write(root, "datasets", "prices", DATASET)
        _write(root, "tickers", "AAA", TICKER.format(symbol="AAA"))
        _write(root, "tickers", "BBB", TICKER.format(symbol="BBB"))
        _write(
            root,
            "strategies",
            "pair",
            STRATEGY.format(tickers="AAA, BBB") + "benchmark: BBB\n",
        )
        reg = load(root)
        unit = reg.strategies["pair"]
        a_src, b_src = Source("prices", "AAA"), Source("prices", "BBB")
        assert backtest.missing_tickers(reg, unit, {a_src: [{"time": "t"}], b_src: []}) == ["BBB"]
        assert backtest.missing_tickers(reg, unit, {a_src: [], b_src: []}) == ["AAA", "BBB"]
        assert (
            backtest.missing_tickers(reg, unit, {a_src: [{"time": "t"}], b_src: [{"time": "t"}]})
            == []
        )


def test_failed_reads_lists_the_rule_s_series_whose_pull_failed():
    from open_familyoffice.units import Source

    sources = [Source("sec-insiders", "320193"), Source("fred", "DGS10"), Source("x", "y")]
    statuses = {"sec-insiders/320193": "error: KeyError: 'AFF10B5ONE'", "fred/DGS10": "ok",
                "prices/AAA": "error: no bars"}  # fmt: skip
    assert backtest.failed_reads(statuses, sources) == ["sec-insiders/320193"]
    assert backtest.failed_reads({"fred/DGS10": "not due"}, sources) == []


def test_summary_line_formats_verdict_metrics_and_path():
    kept = {
        "strategy": "demo-strat",
        "verdict": "candidate",
        "start": "2010-01-04T00:00:00+00:00",
        "end": "2026-12-01T00:00:00+00:00",
        "periods": 4200,
        "strategy, net": {"a year": 0.123, "sharpe": 1.15, "max drawdown": -0.184},
        "metrics": {"deflated sharpe": 0.962},
    }
    line = backtest.summary_line(kept, ROOT / "backtests" / "demo-strat.json")
    assert line == (
        "demo-strat: candidate | 2010-01-04..2026-12-01 (4200) | "
        "a year +12.3% | Sharpe +1.15 | DD -18.4% | DSR 0.962 | backtests/demo-strat.json"
    )
    plain = backtest.summary_line({**kept, "metrics": {}})
    assert "DSR" not in plain and "backtests/" not in plain


def test_family_members_expands_and_deduplicates_in_order():
    from types import SimpleNamespace

    registry = SimpleNamespace(
        strategies={
            "base": SimpleNamespace(id="base", family=None),
            "rev-b": SimpleNamespace(id="rev-b", family="base"),
            "rev-a": SimpleNamespace(id="rev-a", family="base"),
            "other": SimpleNamespace(id="other", family=None),
        }
    )
    assert backtest.family_members(registry, ["rev-b", "other"]) == [
        "rev-b",
        "base",
        "rev-a",
        "other",
    ]
