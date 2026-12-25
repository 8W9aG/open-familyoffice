"""The quotes' multiple at which a verdict changes (scripts/spread_breakeven.py, #2363)."""

# Reads data: docs/analyses/spread-breakeven.jsonl, docs/analyses/spread-breakeven.md, units

import importlib.util
import json
import sys
from pathlib import Path

import pytest

from open_familyoffice import units

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
_SPEC = importlib.util.spec_from_file_location(
    "spread_breakeven", ROOT / "scripts" / "spread_breakeven.py"
)
script = importlib.util.module_from_spec(_SPEC)
sys.modules["spread_breakeven"] = script  # dataclasses read the module
_SPEC.loader.exec_module(script)


@pytest.fixture(scope="module")
def registry():
    return units.load(ROOT / "registry")


def test_a_candidate_is_rejected_between_the_two_ends():
    found = script.search(lambda k: k < 5, True)
    assert found.holds < 5 <= found.changes
    assert found.changes - found.holds <= script.TOLERANCE * found.changes
    assert found.tried[:3] == ((2.0, True), (4.0, True), (8.0, False))


def test_a_candidate_at_every_multiple_has_no_change():
    found = script.search(lambda k: True, True)
    assert (found.holds, found.changes) == (script.TOP, None)
    assert [k for k, _ in found.tried] == [2.0, 4.0, 8.0, 16.0, 32.0]


def test_a_candidate_rejected_at_twice_its_quote():
    found = script.search(lambda k: k < 1.5, True)
    assert found.holds < 1.5 <= found.changes <= 2.0
    assert found.holds >= 1.0


def test_a_rejected_strategy_rejected_with_no_spread_does_not_depend_on_it():
    found = script.search(lambda k: False, False)
    assert (found.holds, found.changes, found.tried) == (None, None, ((0.0, False),))


def test_a_rejected_strategy_is_a_candidate_below_its_change():
    found = script.search(lambda k: k < 0.3, False)
    assert found.changes < 0.3 <= found.holds
    assert found.holds - found.changes <= script.TOLERANCE * found.holds
    assert found.tried[0] == (0.0, True)


def test_scaled_multiplies_only_the_quotes_from_2302(registry):
    double = script.scaled(registry, 2.0)
    apple = registry.tickers["AAPL"].spread.bps
    assert double.tickers["AAPL"].spread.bps == pytest.approx(2 * apple)
    assert double.tickers["SPY"].spread == registry.tickers["SPY"].spread  # #841's quote
    assert double.strategies is registry.strategies
    assert registry.tickers["AAPL"].spread.bps == pytest.approx(2.37)  # the original is kept


def test_scaled_to_zero_keeps_a_positive_quote(registry):
    assert 0 < script.scaled(registry, 0.0).tickers["AAPL"].spread.bps < 1e-6


def test_quoted_reads_only_the_quotes_from_2302(registry):
    assert script.quoted(registry, ["AAPL", "SPY", "GLD"]) == [registry.tickers["AAPL"].spread.bps]


def test_affected_needs_a_quote_and_a_record(registry, tmp_path):
    (tmp_path / "sp100-attention.json").write_text("{}")
    assert script.affected(registry, tmp_path) == ["sp100-attention"]
    assert "sp100-attention" in script.affected(registry, ROOT / "backtests")


def test_row_lists_each_run_in_the_order_tried():
    found = script.Search(1.0, 2.0, ((2.0, False), (1.5, True)))
    runs = {2.0: {"verdict": "rejected"}, 1.5: {"verdict": "candidate"}}
    out = script.row("x", "candidate", 2.468, found, runs)
    assert out["median quote, bp"] == 2.47
    assert [r["k"] for r in out["runs"]] == [2.0, 1.5]
    assert out["runs"][0]["verdict"] == "rejected"
    assert (out["holds at"], out["changes at"]) == (1.0, 2.0)


def test_rounded_keeps_none():
    assert script._rounded(None) is None
    assert script._rounded(0.98765) == 0.988
    assert script._rounded(float("nan")) is None
    assert script._rounded(float("inf")) is None


def test_change_names_where_the_verdict_changes():
    assert script.change({"verdict": "candidate", "holds at": 4.5, "changes at": 5.0}) == (
        "5× (holds at 4.5×)"
    )
    assert script.change({"verdict": "candidate", "holds at": 32.0, "changes at": None}) == (
        "above 32×"
    )
    assert script.change({"verdict": "rejected", "holds at": None, "changes at": None}) == (
        "never: rejected at 0×"
    )


def test_table_puts_passing_strategies_first_and_shows_no_value():
    runs = [{"k": 0.0, "sharpe": None, "dsr": None}]
    rows = [
        {"strategy": "a", "verdict": "rejected", "median quote, bp": 2.5, "holds at": None,
         "changes at": None, "runs": runs},
        {"strategy": "b", "verdict": "paper trade", "median quote, bp": 2.77, "holds at": 4.5,
         "changes at": 5.0, "runs": [{"k": 4.5, "sharpe": 0.628, "dsr": 0.951}]},
    ]  # fmt: skip
    lines = script.table(rows).splitlines()
    assert lines[0].startswith("| Strategy |") and lines[1].count("---") == 5
    assert lines[2] == "| `b` | paper trade | 2.77 bp | 5× (holds at 4.5×) | +0.63, 0.951 at 4.5× |"
    assert lines[3] == "| `a` | rejected | 2.5 bp | never: rejected at 0× | n/a, n/a at 0× |"


def test_the_page_shows_the_table_of_the_results():
    results = ROOT / "docs" / "analyses" / "spread-breakeven.jsonl"
    rows = [json.loads(line) for line in results.read_text().splitlines()]
    page = (ROOT / "docs" / "analyses" / "spread-breakeven.md").read_text()
    assert script.table(rows) in page
    assert results == script.OUT
