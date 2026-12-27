"""The simulate phase's bundle, its cache, and the two phases of an evaluation (#3196)."""

# Reads data: open_familyoffice

from __future__ import annotations

import gzip
import hashlib
import json
import pickle
import subprocess
import sys
import zlib
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import portfolios
from open_familyoffice.costs import cash
from open_familyoffice.costs.costs import CostModel
from open_familyoffice.costs.matching import Trade
from open_familyoffice.data.markets.actions import basis
from open_familyoffice.evaluation.evaluation import Check
from open_familyoffice.evaluation.harness import Run, Settings, evaluate, evaluated
from open_familyoffice.fees.rules import no_fee
from open_familyoffice.phases import portfolio_backtests, simulated, source_keys, strategy_phases
from open_familyoffice.phases.simulated import Rerun, Simulated, Suspect, Unsimulated
from open_familyoffice.storage import suspect_bars
from open_familyoffice.units import Dataset, Holding, Portfolio, Registry, Source, Strategy, Ticker

# The package's own fee rule, because a cached bundle can name no function of a test (#3846).
FREE = CostModel("test", no_fee, "https://example.org/", "2026-01-01", "direct")
AT = datetime(2026, 12, 1, tzinfo=UTC)
DAYS = 80


def _bars(prices: list[float]) -> list[dict]:
    """Daily price lines from 2024-01-01."""
    out = []
    for i, p in enumerate(prices):
        t = (datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=i)).isoformat()
        out.append({"time": t, "seen_at": t, "values": {"Close": p, "High": p, "Low": p}})
    return out


def _fixture() -> tuple[Registry, Strategy, Portfolio, dict]:
    """Two equities and the bills: a strategy on both, with SPY its competitor, and a portfolio."""
    ds = Dataset("prices", "Prices", "D", "P", "https://example.org/", "free", ("daily",), "free",
                 "raw")  # fmt: skip
    tickers = {t: Ticker(t, t, "equities", "X", True, "USD", (Source("prices", t),))
               for t in ("AAA", "SPY")}  # fmt: skip
    strat = Strategy("s", "S", "D", "daily", "prelive", ("AAA", "SPY"), ())
    folio = Portfolio("p", "P", "D", "prelive", (Holding("s", 1.0),))
    reg = Registry({"prices": ds}, tickers, {"s": strat}, {"p": folio})
    bills = [{"time": line["time"], "seen_at": line["time"], "values": {"value": 2.0}}
             for line in _bars([0.0] * DAYS)]  # fmt: skip
    records = {Source("prices", "AAA"): _bars([100 * 1.003**i * (1 + 0.02 * (i % 3 - 1))
                                               for i in range(DAYS)]),
               Source("prices", "SPY"): _bars([200 * 1.001**i for i in range(DAYS)]),
               cash.RISK_FREE: bills}  # fmt: skip
    return reg, strat, folio, records


def _timed(_data, now):
    """Hold AAA on odd days and SPY on even ones."""
    return {"AAA": 0.6} if now.day % 2 else {"SPY": 0.4}


def _dumped(e) -> str:
    """An evaluation as sorted JSON, so NaN equals NaN."""
    return json.dumps(e.to_dict(), sort_keys=True)


def test_a_strategy_judged_from_its_cached_bundle_gets_the_full_run_s_record(tmp_path):
    reg, strat, _folio, records = _fixture()
    settings = Settings(FREE)
    sim, e = evaluated(reg, records, strat, _timed, AT, settings)
    assert _dumped(e) == _dumped(evaluate(reg, records, strat, _timed, AT, settings))
    # The after-tax excesses come from the judge phase, from the runs the bundle keeps.
    assert set(sim.excess_over) == {"excess over inverse volatility", strategy_phases.COMPETITOR,
                                    "excess over exposure-matched buy and hold"}  # fmt: skip
    assert not set(sim.excess_over) & set(sim.reports)
    assert sim.competitor == "SPY" and "competitor" in [c.name for c in e.checks]
    assert sim.used and any("harness.py::" in f for f in sim.used)
    path = simulated.keep(sim, reg, settings, tmp_path)
    cached = simulated.load("strategies", "s", AT, tmp_path)
    again = strategy_phases.judged_strategy(cached.simulated, reg, strat, AT, cached.settings)
    assert path == simulated.path("strategies", "s", AT, tmp_path) and _dumped(again) == _dumped(e)
    assert (cached.fingerprint, cached.context) == simulated.unit_keys(reg, "strategies", "s")
    # Of the funds, only the entries of the assets that the runs traded are in the key (#4297).
    funds = {k for k in cached.sources if k.startswith("offshore_funds/__init__.py::FUNDS")}
    assert funds == {f"offshore_funds/__init__.py::FUNDS[{a}]" for a in ("AAA", "SPY")}


def test_a_levered_strategy_s_record_names_its_gross_cap():
    reg, strat, _folio, records = _fixture()
    levered = replace(strat, leverage=1.5)
    reg = replace(reg, strategies={"s": levered})
    e = evaluate(reg, records, levered, _timed, AT, Settings(FREE))
    (found,) = [c for c in e.checks if c.name == "leverage"]
    assert "gross cap 1.5x" in found.reason


def test_a_portfolio_judged_from_its_cached_bundle_gets_the_full_run_s_record(tmp_path):
    reg, _strat, folio, records = _fixture()
    settings = Settings(FREE, seed=1)
    sim, e = portfolios.evaluated_portfolio(reg, records, folio, {"s": _timed}, AT, settings)
    full = portfolios.evaluate_portfolio(reg, records, folio, {"s": _timed}, AT, settings)
    assert _dumped(e) == _dumped(full) and sim.members and sim.weights == {"s": 1.0}
    simulated.keep(sim, reg, settings, tmp_path)
    cached = simulated.load("portfolios", "p", AT, tmp_path)
    again = portfolios.judged_portfolio(cached.simulated, reg, folio, AT, cached.settings)
    assert _dumped(again) == _dumped(e)


def test_the_simulate_phase_runs_no_judging_code():
    # A judging module's function in the simulate phase would put its file in the cache's key.
    # Then a change to it could no longer rejudge without a new simulation.
    reg, strat, folio, records = _fixture()
    sim, _ = evaluated(reg, records, strat, _timed, AT, Settings(FREE))
    folio_sim, _ = portfolios.evaluated_portfolio(reg, records, folio, {"s": _timed}, AT,
                                                  Settings(FREE))  # fmt: skip
    for used in (sim.used, folio_sim.used):
        files = {key.split("::")[0] for key in source_keys.source_hashes(used, used)}
        assert "evaluation/harness.py" in files and not source_keys.JUDGING & files


def test_used_sources_collects_the_functions_that_start_in_each_open_block():
    def twice():
        """Starts before the blocks and in both."""

    def outer():
        """Starts in the outer block only."""

    def late():
        """Starts after the blocks."""

    twice()
    with simulated.used_sources() as seen:
        with simulated.used_sources() as inner:
            twice()
        outer()
    late()
    named = {f: f"{__file__}::{f.__qualname__}" for f in (twice, outer, late)}
    assert named[twice] in seen & inner and named[outer] in seen - inner
    assert named[late] not in seen | inner
    assert set(named.values()) <= simulated._STARTED
    assert simulated._BLOCKS == []


def test_the_watch_starts_with_the_import_and_ends_before_the_interpreter_does():
    # The interpreter still starts functions after it clears the modules.
    code = ("import sys, logging; from open_familyoffice.phases import simulated as s\n"
            "def own(): pass\n"
            "own()\n"
            "assert s.WATCHING and '<string>::own' in s._STARTED\n"
            "assert s.TOOL_NAME in map(sys.monitoring.get_tool, range(6))\n")  # fmt: skip
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=False)
    assert (done.returncode, done.stderr) == (0, "")


def test_the_watch_takes_a_free_tool_and_gives_it_back_at_exit(monkeypatch):
    calls, ends = [], []
    events = sys.monitoring.events

    class Monitoring:
        """Records each call, in place of the real one that the process already uses."""

        def __getattr__(self, name):
            return events if name == "events" else lambda *a: calls.append((name, *a))

    monkeypatch.setattr(simulated, "_free_tool", lambda: 3)
    monkeypatch.setattr(simulated.sys, "monitoring", Monitoring())
    monkeypatch.setattr(simulated.atexit, "register", lambda f, *a: ends.append((f, a)))
    assert simulated._watch() is True
    [(end, args)] = ends
    end(*args)
    assert calls == [
        ("use_tool_id", 3, simulated.TOOL_NAME),
        ("register_callback", 3, events.PY_START, simulated._started),
        ("set_events", 3, events.PY_START),
        ("set_events", 3, events.NO_EVENTS),
    ]


def test_nothing_is_watched_when_no_tool_is_free(monkeypatch):
    monkeypatch.setattr(simulated, "_free_tool", lambda: None)
    assert simulated._watch() is False


def test_used_sources_yields_none_when_the_process_is_not_watched(monkeypatch):
    monkeypatch.setattr(simulated, "WATCHING", False)
    with simulated.used_sources() as seen:
        pass
    assert seen is None


def test_free_tool_takes_the_highest_free_id(monkeypatch):
    taken = {5: "x", 4: "y"}
    monkeypatch.setattr(simulated.sys.monitoring, "get_tool", taken.get)
    assert simulated._free_tool() == 3
    monkeypatch.setattr(simulated.sys.monitoring, "get_tool", lambda _t: "busy")
    assert simulated._free_tool() is None


def test_watched_joins_two_blocks_and_gives_none_when_either_has_none():
    assert simulated.watched({"a"}) == frozenset({"a"})
    assert simulated.watched({"a"}, {"b"}) == frozenset({"a", "b"})
    assert simulated.watched(None) is None
    assert simulated.watched({"a"}, None) is None


def _sim(**kw) -> Simulated:
    """A small bundle."""
    run = Run(("2026-01-01T00:00:00+00:00",), (0.01,), 0.0, 0.0, (), False)
    survivor = Check("survivorship", True, "")
    return Simulated("strategies", "s", AT, run, (run,), True, survivor, **kw)


def test_save_and_load_round_trip_and_load_gives_none_for_no_file_or_a_bad_one(tmp_path):
    cached = simulated.Cached(_sim(), "f", "c", Settings(FREE), {"a.py": "x"})
    out = simulated.save(cached, tmp_path)
    assert out.name == "2026-12-01T00-00-00+00-00.pkl.gz" and not list(tmp_path.rglob("*.part"))
    assert simulated.load("strategies", "s", AT, tmp_path) == cached
    assert simulated.load("strategies", "other", AT, tmp_path) is None
    # The second one names a function that no bundle needs, so it is never called (#3846).
    # The last one is a class that a bundle needs, and no bundle.
    for bad in (b"not a pickle", pickle.dumps(print), pickle.dumps(_sim())):
        out.write_bytes(gzip.compress(bad))
        assert simulated.load("strategies", "s", AT, tmp_path) is None


def test_load_gives_none_for_a_damaged_file(tmp_path, monkeypatch):  # #4372
    out = simulated.save(simulated.Cached(_sim(), "f", "c", Settings(FREE), {}), tmp_path)
    data = out.read_bytes()
    middle = len(data) // 2
    flipped = (
        data[:middle] + bytes(b ^ 0xFF for b in data[middle : middle + 8]) + data[middle + 8 :]
    )
    wrong_sum = data[:-8] + bytes(4) + data[-4:]
    for bad in (b"no gzip", data[:middle], flipped, wrong_sum, data[:10] + b"\xff" * 20):
        out.write_bytes(bad)
        assert simulated.load("strategies", "s", AT, tmp_path) is None
    out.write_bytes(data)
    for error in (OSError, zlib.error, ValueError, IndexError, KeyError, OverflowError,
                  MemoryError):  # fmt: skip

        def fail(_file, error=error):
            raise error("damaged")

        monkeypatch.setattr(simulated, "Unpickler", fail)
        assert simulated.load("strategies", "s", AT, tmp_path) is None


def test_a_saved_bundle_has_its_checksum_until_it_goes(tmp_path):  # #4372
    where = ("strategies", "s", AT, tmp_path)
    cached = simulated.Cached(_sim(), "f", "c", Settings(FREE), {})
    out, total = simulated.save(cached, tmp_path), simulated.checksum(*where)
    assert total.name == "2026-12-01T00-00-00+00-00.sha256" and total.parent == out.parent
    assert total.read_text() == hashlib.sha256(out.read_bytes()).hexdigest()
    assert simulated.keep(_sim(), None, Settings(FREE), tmp_path) is None
    assert not total.exists() and not out.exists()


def test_a_write_that_stops_leaves_no_wrong_checksum(tmp_path, monkeypatch):  # #4372
    simulated.write_bundle("strategies", "s", AT, b"old", tmp_path)

    def full(_path, _data):
        raise OSError("disk full")

    monkeypatch.setattr(simulated, "write_atomic", full)
    with pytest.raises(OSError, match="disk full"):
        simulated.write_bundle("strategies", "s", AT, b"new", tmp_path)
    assert not simulated.checksum("strategies", "s", AT, tmp_path).exists()


def test_a_bundle_pickled_before_2151_loads_with_the_moved_module_s_names(tmp_path):
    cached = simulated.Cached(_sim(), "f", "c", Settings(FREE, feed=basis), {"actions.py": "x"})
    out = simulated.save(cached, tmp_path)
    text = pickle.dumps(cached, protocol=3)  # protocol 3 names each global as plain text
    old = text.replace(b"open_familyoffice.data.markets.actions\n", b"open_familyoffice.actions\n")
    assert old != text
    out.write_bytes(gzip.compress(old))
    assert simulated.load("strategies", "s", AT, tmp_path) == cached


def test_a_bundle_is_bound_to_the_record_made_from_it_until_it_is_saved_again(tmp_path):
    assert not simulated.bind("strategies", "s", AT, "record", tmp_path)  # no bundle yet
    cached = simulated.Cached(_sim(), "f", "c", Settings(FREE), {})
    simulated.save(cached, tmp_path)
    assert not simulated.bound("strategies", "s", AT, "record", tmp_path)
    assert simulated.bind("strategies", "s", AT, "record", tmp_path)
    assert simulated.bound("strategies", "s", AT, "record", tmp_path)
    assert not simulated.bound("strategies", "s", AT, "another", tmp_path)
    simulated.save(cached, tmp_path)
    assert not simulated.bound("strategies", "s", AT, "record", tmp_path)


def test_the_default_root_is_beside_the_backtests_store(monkeypatch):
    from open_familyoffice.store.pullcache import CACHE

    monkeypatch.undo()  # the real root, which conftest moves; this test only reads paths
    assert simulated.default_root() == CACHE.parent / "simulations"
    found = simulated.path("portfolios", "p", AT).parent
    assert found == CACHE.parent / "simulations" / "portfolios" / "p"


def test_keep_caches_only_a_complete_key(tmp_path, monkeypatch):
    monkeypatch.setattr(simulated, "unit_keys", lambda _r, kind, unit: (f"{kind}:{unit}", "ctx"))
    used = frozenset({f"{simulated.__file__}::watched"})
    assert simulated.keep(_sim(), None, Settings(FREE), tmp_path) is None  # no files
    custom = Settings(FREE, feed=lambda *a: a)
    assert simulated.keep(_sim(used=used), None, custom, tmp_path) is None
    assert simulated.keep(_sim(used=used), None, Settings(FREE, graphs=lambda *_a: None),
                          tmp_path) is None  # fmt: skip
    path = simulated.keep(_sim(used=used), None, Settings(FREE), tmp_path)
    cached = simulated.load("strategies", "s", AT, tmp_path)
    assert path is not None and cached.fingerprint == "strategies:s" and cached.context == "ctx"
    assert "phases/simulated.py::watched" in cached.sources
    assert simulated.bind("strategies", "s", AT, "record", tmp_path)
    lambdas = CostModel("x", lambda *_a: 0.0, "https://example.org/", "2026-01-01", "direct")
    assert simulated.keep(_sim(used=used), None, Settings(lambdas), tmp_path) is None
    assert simulated.load("strategies", "s", AT, tmp_path) is None  # the older bundle went
    assert not simulated.bound("strategies", "s", AT, "record", tmp_path)


def test_traded_gives_the_assets_of_every_run_that_the_judge_can_tax():
    def ran(asset: str, **kw) -> Run:
        """A run that traded one asset."""
        return Run((), (), 0.0, 0.0, (Trade(asset, AT.date(), 1.0, 1.0),), False, **kw)

    survivor = Check("survivorship", True, "")
    sim = Simulated("strategies", "s", AT, ran("A", resized=ran("B").trades), (ran("C"),), True,
                    survivor, excess_over={"x": ran("D")})  # fmt: skip
    assert simulated.traded(sim) == {"A", "B", "C", "D"}
    suspect = Suspect(("ES",), 1, (Rerun(1, ran("E"), (ran("F"),)),))
    assert simulated.traded(replace(sim, suspect=suspect)) == {"A", "B", "C", "D", "E", "F"}


def test_unit_keys_hash_the_spec_and_the_costs_without_the_protocol(monkeypatch):
    from open_familyoffice import backtests

    reg, strat, folio, _ = _fixture()
    fingerprint, context = simulated.unit_keys(reg, "strategies", "s")
    assert fingerprint == backtests.fingerprint(strat)
    assert context == backtests.context_fingerprint(reg, strat, 1)
    monkeypatch.setattr(backtests, "PROTOCOL_VERSION", 99)
    assert simulated.unit_keys(reg, "strategies", "s") == (fingerprint, context)
    p_fingerprint, p_context = simulated.unit_keys(reg, "portfolios", "p")
    assert p_fingerprint == portfolio_backtests.portfolio_fingerprint(reg, folio)
    one = backtests.context_fingerprint(reg, strat, 1)
    assert p_context == hashlib.sha256(one.encode()).hexdigest()
    spread = replace(
        reg, tickers={**reg.tickers, "AAA": replace(reg.tickers["AAA"], contract=None, events="x")}
    )
    assert simulated.unit_keys(spread, "portfolios", "p")[1] != p_context


def _rerun(verdict_of: dict, monkeypatch, verdict: str = "paper trade") -> list:
    """Make each rerun's judging give ``verdict_of[replaced]``, and record the calls."""
    calls = []

    def judged(rerun, _strategy, _at, _settings, family, _oracle_ok):
        calls.append((rerun.replaced, family))
        return suspect_bars.Outcome(rerun.replaced, 1.0, 0.99, verdict_of[rerun.replaced])

    monkeypatch.setattr(suspect_bars, "judged_rerun", judged)
    return calls


def test_suspect_bar_check_judges_cached_reruns_and_asks_for_missing_ones(monkeypatch):
    _, strat, _, _ = _fixture()
    run = _sim().run
    calls = _rerun({3: "paper trade", 1: "reject"}, monkeypatch)
    both = Suspect(("ES",), 3, (Rerun(3, run, (run,)), Rerun(1, run, (run,))))
    family = ([[0.01, 0.02]], 0.5)
    args = (strat, AT, Settings(FREE), family, True)
    (check,) = suspect_bars.judged_checks(both, *args, "paper trade")
    assert not check.passed and calls == [(3, family), (1, family)]
    assert "3 flagged futures bars" in check.reason and "verdict reject" in check.reason
    assert suspect_bars.judged_checks(both, *args, "reject") == ()
    assert suspect_bars.judged_checks(None, *args, "paper trade") == ()
    (none,) = suspect_bars.judged_checks(Suspect(("ES", "NQ"), 0), *args, "paper trade")
    assert none.passed and "0 flagged bars across ES, NQ" in none.reason
    with pytest.raises(Unsimulated, match="s: the suspect-bar reruns were not simulated"):
        suspect_bars.judged_checks(Suspect(("ES",), 2), *args, "paper trade")


def test_the_judge_phase_gives_the_suspect_bar_check_the_family_of_its_case(monkeypatch):
    reg, strat, _, records = _fixture()
    sim, _ = evaluated(reg, records, strat, _timed, AT, Settings(FREE))
    seen = []
    monkeypatch.setattr(suspect_bars, "judged_checks", lambda *a: seen.append(a[4]) or ())
    family = ([[x / 2 for x in sim.run.returns]], 0.5)
    strategy_phases.judged_strategy(sim, reg, strat, AT, Settings(FREE), family)
    assert seen == [family]


def test_needs_reruns_only_for_flagged_bars_with_no_reruns_and_a_paper_trade(monkeypatch):
    _, strat, _, _ = _fixture()
    run = _sim().run
    verdicts = iter(["paper trade", "reject"])
    monkeypatch.setattr(strategy_phases, "_verdict", lambda *_a: next(verdicts))
    args = (strat, AT, Settings(FREE), None)
    assert not strategy_phases.needs_reruns(_sim(), *args)
    assert not strategy_phases.needs_reruns(_sim(suspect=Suspect(("ES",), 0)), *args)
    held = Suspect(("ES",), 2, (Rerun(2, run, (run,)),) * 2)
    assert not strategy_phases.needs_reruns(_sim(suspect=held), *args)
    assert strategy_phases.needs_reruns(_sim(suspect=Suspect(("ES",), 2)), *args)
    assert not strategy_phases.needs_reruns(_sim(suspect=Suspect(("ES",), 2)), *args)


def test_evaluated_simulates_the_reruns_only_when_the_verdict_asks(monkeypatch):
    reg, strat, _, records = _fixture()
    asked = []
    monkeypatch.setattr(strategy_phases, "needs_reruns", lambda *_a: True)
    monkeypatch.setattr(strategy_phases, "with_reruns",
                        lambda sim, *_a: asked.append(1) or replace(sim, checks=(
                            Check("rerun", True, "simulated"),)))  # fmt: skip
    sim, e = evaluated(reg, records, strat, _timed, AT, Settings(FREE))
    assert asked == [1] and "rerun" in [c.name for c in e.checks] and sim.used


def test_with_reruns_simulates_the_suspect_bars_on_the_cleaned_records(monkeypatch):
    reg, strat, _, records = _fixture()
    seen = []
    monkeypatch.setattr(suspect_bars, "simulated",
                        lambda _r, recs, firsts, *_a: seen.append((recs, firsts)) or
                        Suspect(("ES",), 0))  # fmt: skip
    out = strategy_phases.with_reruns(_sim(), reg, records, strat, _timed, AT, Settings(FREE))
    assert out.suspect == Suspect(("ES",), 0)
    assert set(seen[0][1]) == {"AAA", "SPY"} and Source("prices", "AAA") in seen[0][0]


def test_the_simulate_phase_says_its_stages_and_keeps_the_prepared_suspect_bars(
    monkeypatch, capsys
):
    reg, strat, _, records = _fixture()
    monkeypatch.setattr(suspect_bars, "prepared", lambda *_a: Suspect(("ES",), 3))
    sim = strategy_phases.simulated_strategy(reg, records, strat, _timed, AT, Settings(FREE))
    assert sim.suspect == Suspect(("ES",), 3)
    said = [line for line in capsys.readouterr().err.splitlines() if line.startswith("[")]
    total = len(strategy_phases.STAGES)
    assert said[0] == f"[1/{total}] s: {strategy_phases.STAGES[0]}"


def test_prepared_and_simulated_give_none_for_a_strategy_with_no_future():
    reg, strat, _, records = _fixture()
    firsts = {t: Source("prices", t) for t in strat.tickers}
    assert suspect_bars.prepared(reg, records, firsts, strat, AT, Settings(FREE)) is None
    assert suspect_bars.simulated(reg, records, firsts, strat, _timed, AT, Settings(FREE)) is None


def test_the_verdict_s_case_carries_the_sharpe_gap_over_the_hardest_benchmark(monkeypatch):
    from open_familyoffice.evaluation.harness_checks import _versus

    reg, strat, _, records = _fixture()
    cases = []
    real = strategy_phases.Case
    monkeypatch.setattr(strategy_phases, "Case", lambda *a, **k: cases.append(real(*a, **k))
                        or cases[-1])  # fmt: skip
    sim, _ = evaluated(reg, records, strat, _timed, AT, Settings(FREE))
    gap = _versus(sim.run, sim.benchmarks, Settings(FREE))[1]
    assert cases[-1].sharpe_gap == gap != 0.0


def test_a_portfolio_reads_a_ticker_s_hourly_source_when_the_records_hold_it():
    # Ticker.price_in picks the hourly source when the run read it; the records hold only that.
    reg, _strat, folio, records = _fixture()
    hourly = Source("prices", "AAA-hourly")
    aaa = replace(reg.tickers["AAA"], hourly=hourly)
    reg = replace(reg, tickers={**reg.tickers, "AAA": aaa})
    records = {hourly if s == Source("prices", "AAA") else s: lines for s, lines in records.items()}
    sim = portfolios.simulated_portfolio(reg, records, folio, {"s": _timed}, AT, Settings(FREE))
    assert len(sim.run.returns) == DAYS - 1 and sim.members["s"] == sim.run.returns


def test_checks_simulate_and_judge_the_reruns_at_the_evaluation_s_time(monkeypatch):
    _, strat, _, _ = _fixture()
    run = _sim().run
    found = Suspect(("ES",), 1, (Rerun(1, run, (run,)), Rerun(1, run, (run,))))
    monkeypatch.setattr(suspect_bars, "simulated", lambda *_a: found)
    seen = []

    def judged(rerun, _strategy, at, *_a):
        seen.append(at)
        return suspect_bars.Outcome(rerun.replaced, 1.0, 0.99, "paper trade")

    monkeypatch.setattr(suspect_bars, "judged_rerun", judged)
    args = (None, {}, {}, strat, _timed, AT, Settings(FREE), None, True)
    (check,) = suspect_bars.checks(*args, "paper trade")
    assert check.passed and seen == [AT, AT]
    assert suspect_bars.checks(*args, "reject") == ()


def test_a_sidecar_lists_each_record_once_in_the_cache_s_own_folder(tmp_path):
    root = tmp_path / "elsewhere"  # not the default root
    out = simulated.save(simulated.Cached(_sim(), "f", "c", Settings(FREE), {}), root)
    assert gzip.decompress(out.read_bytes())[1] == pickle.HIGHEST_PROTOCOL
    side = simulated.sidecar("strategies", "s", AT, root)
    assert side == root / "strategies" / "s" / "2026-12-01T00-00-00+00-00.record"
    for text in ("one", "two", "one"):
        assert simulated.bind("strategies", "s", AT, text, root)
    want = [hashlib.sha256(text.encode()).hexdigest() for text in ("one", "two")]
    assert side.read_text().split() == want
    total = simulated.checksum("strategies", "s", AT, root)
    left = sorted(p.name for p in out.parent.iterdir())
    assert left == [out.name, side.name, total.name]  # no part left
