"""scripts/rejudge.py: judge recorded backtests again from their cached simulations (#3196)."""

# Reads data: open_familyoffice

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import rejudge  # noqa: E402
from backtest import record  # noqa: E402
from portfolio_record import portfolio_record  # noqa: E402
from test_simulated import AT, FREE, _fixture, _timed  # noqa: E402

from open_familyoffice import __version__, backtests, portfolios  # noqa: E402
from open_familyoffice.evaluation.harness import Settings, evaluated  # noqa: E402
from open_familyoffice.phases import simulated, source_keys  # noqa: E402


@pytest.fixture
def recorded(tmp_path):
    """A strategy's and a portfolio's records, and their cached simulations."""
    reg, strat, folio, records = _fixture()
    base, root = tmp_path / "backtests", tmp_path / "cache"
    (base / "portfolios").mkdir(parents=True)
    settings = Settings(FREE)
    sim, e = evaluated(reg, records, strat, _timed, AT, settings)
    simulated.keep(sim, reg, settings, root)
    (base / "s.json").write_text(text := backtests.dumps(record(strat, e.to_dict(), AT, reg)))
    assert simulated.bind("strategies", "s", AT, text, root)
    p_sim, pe = portfolios.evaluated_portfolio(reg, records, folio, {"s": _timed}, AT, settings)
    simulated.keep(p_sim, reg, settings, root)
    (base / "portfolios" / "p.json").write_text(
        text := backtests.dumps(portfolio_record(reg, folio, pe, AT))
    )
    assert simulated.bind("portfolios", "p", AT, text, root)
    return reg, base, root


def test_an_unchanged_record_is_judged_the_same(recorded):
    reg, base, root = recorded
    for kind, unit in (("strategies", "s"), ("portfolios", "p")):
        found = rejudge.rejudge(reg, kind, unit, base, root)
        assert found == rejudge.Outcome(unit, rejudge.SAME) and found.line() == f"{unit}: same"
    assert rejudge.recorded("strategies", base) == ["s"]
    assert rejudge.recorded("portfolios", base) == ["p"]


@pytest.mark.parametrize("before", [False, True], ids=["new bundle", "bundle before #3738"])
def test_a_version_bump_alone_leaves_a_record_judged_from_its_simulation(
    recorded, tmp_path, monkeypatch, before
):
    reg, base, root = recorded
    released = tmp_path / "open_familyoffice"
    shutil.copytree(source_keys.PACKAGE, released, ignore=shutil.ignore_patterns("__pycache__"))
    init = released / "__init__.py"
    if before:  # such a bundle also holds the hash of the file with the version
        cached = simulated.load("strategies", "s", AT, root)
        sources = {**cached.sources, "__init__.py": hashlib.sha256(init.read_bytes()).hexdigest()}
        simulated.save(replace(cached, sources=sources), root)
        simulated.bind("strategies", "s", AT, (base / "s.json").read_text(), root)
    init.write_text(init.read_text().replace(f'"{__version__}"', '"999.0.0"'))
    assert '__version__ = "999.0.0"' in init.read_text()
    monkeypatch.setattr(source_keys, "PACKAGE", released)
    assert rejudge.rejudge(reg, "strategies", "s", base, root).status == rejudge.SAME
    harness = released / "evaluation" / "harness.py"
    harness.write_text("changed = True\n")  # the copy is what is compared
    found = rejudge.rejudge(reg, "strategies", "s", base, root)
    changed = source_keys.stale(simulated.load("strategies", "s", AT, root).sources)
    assert all(key.startswith("evaluation/harness.py::") for key in changed) and len(changed) > 5
    names = f"{', '.join(changed[:5])} and {len(changed) - 5} more"
    assert found.reason == f"simulation code changed: {names}"


@pytest.mark.parametrize(("count", "end"), [(5, "4"), (6, "4 and 1 more")])
def test_a_refusal_names_at_most_five_changed_definitions(recorded, monkeypatch, count, end):
    reg, base, root = recorded
    monkeypatch.setattr(source_keys, "stale", lambda _s: [str(n) for n in range(count)])
    found = rejudge.rejudge(reg, "strategies", "s", base, root)
    assert found.reason == f"simulation code changed: 0, 1, 2, 3, {end}"


def _edit(path: Path, root: Path, *, bind: bool = True, **kw) -> dict:
    """Change some of a record's keys, bind the bundle to it, and give the old record."""
    old = json.loads(path.read_text())
    path.write_text(text := backtests.dumps(old | kw))
    if bind:
        simulated.bind("strategies", path.stem, AT, text, root)
    return old


def test_a_record_that_judging_changes_is_rewritten_with_what_changed(recorded):
    reg, base, root = recorded
    path = base / "s.json"
    old = _edit(path, root, verdict="paper trade", checks=[
        {"name": "tax", "passed": False, "reason": "an old rule"},
        {"name": "gone", "passed": True, "reason": "no longer run"}])  # fmt: skip
    dry = rejudge.rejudge(reg, "strategies", "s", base, root, write=False)
    assert dry.status == rejudge.REWRITTEN
    assert json.loads(path.read_text())["verdict"] == "paper trade"  # a dry run writes nothing
    found = rejudge.rejudge(reg, "strategies", "s", base, root)
    assert found.verdicts == ("paper trade", old["verdict"])
    assert found.checks[0] == old["checks"][0]["name"] and found.checks[-1] == "gone"
    assert "tax" in found.checks and json.loads(path.read_text()) == old
    again = rejudge.rejudge(reg, "strategies", "s", base, root)  # bound to the rewritten record
    assert again.status == rejudge.SAME
    head = f"s: rewritten, verdict paper trade -> {old['verdict']}, checks: "
    assert found.line().startswith(head)


def test_a_rewritten_record_refreshes_the_writeups_result_line(recorded):
    reg, base, root = recorded
    note = base.parent / "registry" / "strategies" / "s.md"
    note.parent.mkdir(parents=True)
    note.write_text("## In brief\n\n- **Claim:** a.\n- **Rule:** b.\n"
                    "- **Result:** Sharpe +99.00; x.\n")  # fmt: skip
    old = _edit(base / "s.json", root, metrics={})
    rejudge.rejudge(reg, "strategies", "s", base, root, write=False)
    assert "Sharpe +99.00" in note.read_text()  # a dry run writes nothing
    rejudge.rejudge(reg, "strategies", "s", base, root)
    assert f"Sharpe {old['strategy, net']['sharpe']:+.2f}; x." in note.read_text()


def test_a_record_changed_outside_the_verdict_lists_no_verdict(recorded):
    reg, base, root = recorded
    _edit(base / "s.json", root, metrics={})
    found = rejudge.rejudge(reg, "strategies", "s", base, root)
    assert (found.status, found.verdicts, found.checks) == (rejudge.REWRITTEN, None, ())
    assert found.line() == "s: rewritten"


@pytest.mark.parametrize(("change", "reason"), [
    ("no record", "no record"),
    ("other time", "no cached simulation at the record's run time"),
    ("spec", "its spec changed since the simulation"),
    ("costs", "its cost context changed since the simulation"),
    ("code", "simulation code changed: harness.py"),
    ("other run", "its record isn't the one made from the cached simulation"),
])  # fmt: skip
def test_a_record_that_only_a_full_rerun_can_give_is_refused(recorded, monkeypatch, change, reason):
    reg, base, root = recorded
    path = base / "s.json"
    if change == "no record":
        path.unlink()
    if change == "other time":
        _edit(path, root, bind=False, run="2020-01-01T00:00:00+00:00")
    if change in ("spec", "costs"):
        keys = simulated.unit_keys(reg, "strategies", "s")
        fake = ("other", keys[1]) if change == "spec" else (keys[0], "other")
        monkeypatch.setattr(simulated, "unit_keys", lambda *_a: fake)
    if change == "code":
        real = source_keys.stale
        monkeypatch.setattr(source_keys, "stale",
                            lambda s: ["harness.py"] if real(s) == [] else [])  # fmt: skip
    if change == "other run":
        _edit(path, root, bind=False, metrics={})
    found = rejudge.rejudge(reg, "strategies", "s", base, root)
    assert found == rejudge.Outcome("s", rejudge.REFUSED, reason)
    assert found.line() == f"s: refused, {reason}"


def test_a_paper_trade_with_no_reruns_or_a_bad_family_is_refused(recorded, monkeypatch):
    reg, base, root = recorded

    def unsimulated(*_a):
        raise simulated.Unsimulated("s: the suspect-bar reruns were not simulated")

    monkeypatch.setattr("open_familyoffice.phases.strategy_phases.judged_strategy", unsimulated)
    found = rejudge.rejudge(reg, "strategies", "s", base, root)
    assert found.reason == "s: the suspect-bar reruns were not simulated"

    def no_member(*_a):
        raise ValueError("t has no record")

    monkeypatch.setattr(backtests, "recorded_family", no_member)
    assert rejudge.rejudge(reg, "strategies", "s", base, root).reason == "t has no record"


def test_the_family_is_read_from_the_records_beside_it(recorded, monkeypatch):
    reg, base, root = recorded
    seen = []
    monkeypatch.setattr(backtests, "recorded_family", lambda r, u, f: seen.append(f) or None)
    rejudge.rejudge(reg, "strategies", "s", base, root)
    assert seen == [base]


def test_changed_checks_name_each_change_once_new_order_first():
    def check(name, passed, reason):
        return {"name": name, "passed": passed, "reason": reason}

    old = [check("a", True, "x"), check("b", True, "y"), check("c", True, "z")]
    new = [check("d", True, "w"), check("b", False, "y"), check("a", True, "x")]
    assert rejudge.changed_checks(old, new) == ("d", "b", "c")
    assert rejudge.changed_checks(old, old) == ()


def test_folder_of_each_kind():
    assert rejudge.folder("strategies", Path("b")) == Path("b")
    assert rejudge.folder("portfolios", Path("b")) == Path("b") / "portfolios"
    refused = replace(rejudge.Outcome("x", rejudge.SAME), status=rejudge.REFUSED)
    assert refused.line() == "x: refused, "


def test_a_record_judged_again_on_a_branch_leaves_mains_bound(recorded):
    reg, base, root = recorded
    path = base / "s.json"
    main = path.read_text()
    _edit(path, root, verdict="paper trade")
    assert rejudge.rejudge(reg, "strategies", "s", base, root).status == rejudge.REWRITTEN
    assert simulated.bound("strategies", "s", AT, main, root)


def test_the_newest_simulation_makes_the_record_whatever_the_record_is(recorded):
    reg, base, root = recorded
    path = base / "s.json"
    text = path.read_text()
    simulated.sidecar("strategies", "s", AT, root).unlink()  # as Modal leaves it
    path.unlink()
    found = rejudge.rejudge(reg, "strategies", "s", base, root, at=AT)
    assert found.status == rejudge.REWRITTEN and path.read_text() == text
    assert found.verdicts == (rejudge.NO_VERDICT, json.loads(text)["verdict"])
    assert found.checks == tuple(dict.fromkeys(c["name"] for c in json.loads(text)["checks"]))
    assert rejudge._run_of("strategies", "s", base) == AT
    assert rejudge.rejudge(reg, "strategies", "s", base, root).status == rejudge.SAME  # bound now
    _edit(path, root, bind=False, run="2020-01-01T00:00:00+00:00")  # another run's record
    again = rejudge.rejudge(reg, "strategies", "s", base, root, at=AT)
    assert again.status == rejudge.REWRITTEN and path.read_text() == text


def test_only_records_without_their_simulation_here_are_wanted(recorded, tmp_path):
    _reg, base, root = recorded
    text = (base / "s.json").read_text()
    assert rejudge.wanted("strategies", ["s", "none"], base, root) == []
    assert rejudge.wanted("strategies", ["s"], base, tmp_path / "empty") == [("s", AT, text)]
    simulated.sidecar("strategies", "s", AT, root).write_text("another")
    assert rejudge.wanted("strategies", ["s"], base, root) == [("s", AT, text)]
