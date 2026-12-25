"""A rerun of a backtest as of its record's time leaves an unaffected record unchanged (#3197)."""

# Reads data: open_familyoffice

import importlib
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import backtests
from open_familyoffice.evaluation.harness import Settings, evaluate
from open_familyoffice.portfolios import evaluate_portfolio
from open_familyoffice.units import Source
from tests.test_harness import AT, FREE, T0, _hold, _registry, _walk
from tests.test_portfolios import TARGETS, _world

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
as_of = importlib.import_module("backtest_as_of")
backtest = importlib.import_module("backtest")
bp = importlib.import_module("backtest_portfolios")

NOW = datetime(2026, 12, 16, 6, tzinfo=UTC)


def _recorded(tmp_path, run):
    path = tmp_path / "unit.json"
    path.write_text(json.dumps({"run": run.isoformat()}))
    return path


def test_with_no_value_the_run_is_evaluated_now(tmp_path):
    assert as_of.at(None, tmp_path / "missing.json", NOW) == NOW


def test_record_reads_the_time_of_the_unit_s_record(tmp_path):
    run = datetime(2026, 3, 4, 5, 6, 7, tzinfo=UTC)
    assert as_of.at(as_of.RECORD, _recorded(tmp_path, run), NOW) == run


def test_record_with_no_record_stops_the_run(tmp_path):
    missing = tmp_path / "missing.json"
    with pytest.raises(SystemExit, match="has no record to rerun as of: run it in full first"):
        as_of.at(as_of.RECORD, missing, NOW)


@pytest.mark.parametrize(("spec", "want"), [
    ("2026-01-02T03:04:05+00:00", datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)),
    ("2026-01-02T03:04:05", datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)),  # no zone: UTC
    ("2026-01-02T05:04:05+02:00", datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)),
])  # fmt: skip
def test_an_iso_time_is_the_time_of_the_run(tmp_path, spec, want):
    got = as_of.at(spec, tmp_path / "missing.json", NOW)
    assert got == want and got.tzinfo is not None


def test_a_value_that_is_not_a_time_stops_the_run(tmp_path):
    with pytest.raises(SystemExit, match="--as-of takes 'record' or an ISO 8601 time, not 'x'"):
        as_of.at("x", tmp_path / "missing.json", NOW)


def test_the_option_reaches_the_parser():
    import argparse

    parser = argparse.ArgumentParser()
    as_of.add_option(parser)
    assert parser.parse_args([]).as_of is None
    assert parser.parse_args(["--as-of", "record"]).as_of == as_of.RECORD


def test_a_strategy_rerun_as_of_its_record_with_newer_bars_writes_the_same_record(tmp_path):
    reg, s = _registry(["AAA"])
    lines, source = _walk(120, seed=7), Source("prices", "AAA")
    first = T0 + timedelta(days=59, hours=2)  # after day 59 is seen, before day 60 is
    old = evaluate(reg, {source: lines[:60]}, s, _hold, first, Settings(FREE))
    path = tmp_path / "s.json"
    path.write_text(backtests.dumps(backtest.record(s, old.to_dict(), first, reg)))
    # The store now has 60 more bars. A rerun as of the record sees none of them.
    at = as_of.at(as_of.RECORD, path, NOW)
    again = evaluate(reg, {source: lines}, s, _hold, at, Settings(FREE))
    assert backtests.dumps(backtest.record(s, again.to_dict(), at, reg)) == path.read_text()
    # A rerun as of now takes the new bars in, so the record changes.
    later = backtest.record(s, evaluate(reg, {source: lines}, s, _hold, AT, Settings(FREE))
                            .to_dict(), AT, reg)  # fmt: skip
    assert later["periods"] > json.loads(path.read_text())["periods"]


class _Ledger:
    def __init__(self):
        self.times = []

    def add(self, _unit, _returns, at, **_kwargs):
        self.times.append(at)


def test_a_portfolio_rerun_as_of_its_record_with_newer_bars_writes_the_same_record(tmp_path):
    reg, p, records = _world()
    first = T0 + timedelta(days=80, hours=2)  # after day 80 is seen, before day 81 is
    cut = {s: lines[:81] for s, lines in records.items()}
    old = bp._portfolio_record(reg, p, evaluate_portfolio(reg, cut, p, TARGETS, first,
                                                          Settings(FREE)), first)  # fmt: skip
    path = tmp_path / "p.json"
    path.write_text(backtests.dumps(old))
    times, ledger = {p.id: as_of.at(as_of.RECORD, path, NOW)}, _Ledger()
    evals, _, _ = bp._evaluate_all(reg, records, [p], TARGETS, Settings(FREE), ledger, AT, times)
    assert ledger.times == [first]  # the trial is logged at the portfolio's own time
    assert backtests.dumps(bp._portfolio_record(reg, p, evals[p.id], first)) == path.read_text()
