"""A record's inputs on the Volume, and its rerun on other hardware (#2003)."""

import gzip
import importlib
import json
import subprocess
import sys
from pathlib import Path

import pytest
from modal.exception import NotFoundError

from open_familyoffice.units import Source

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
inputs = importlib.import_module("backtest_inputs")
verify = importlib.import_module("verify_backtests")
backtest = importlib.import_module("backtest")

ROWS = {
    Source("yahoo-finance", "SPY"): [{"time": "2026-01-02", "values": {"close": 1.5}}],
    Source("fred", "DGS3MO"): [{"time": "2026-01-02", "values": {"value": 4.2}, "seen_at": "x"}],
}


class Volume:
    """A Volume that holds files in memory, as ``modal.Volume`` reads and writes them."""

    def __init__(self, missing=FileNotFoundError):
        self.files = {}
        self.missing = missing

    def read_file(self, where):
        if where not in self.files:
            raise self.missing(where)
        return iter([self.files[where][:5], self.files[where][5:]])

    def batch_upload(self, force=False):
        volume = self

        class Batch:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def put_file(self, f, where):
                assert force
                volume.files[where] = f.read()

        return Batch()


class Registry:
    """A registry with one strategy of each kind that :func:`verify.covered` reads."""

    def __init__(self, ids):
        self.strategies = dict.fromkeys(ids, object())


def test_the_inputs_come_back_as_they_went_in():
    blob = inputs.dump(ROWS, "ibkr-us-stocks", "uk")
    assert inputs.load(blob) == (ROWS, "ibkr-us-stocks", "uk")
    assert json.loads(gzip.decompress(blob))["series"][0]["dataset"] == "fred"  # sorted


def test_the_same_inputs_give_the_same_digest():
    # The gzip header holds no time, so a second dump has the same bytes and digest.
    one, two = inputs.dump(ROWS, "v", "r"), inputs.dump(dict(reversed(ROWS.items())), "v", "r")
    assert one == two
    assert inputs.digest(one) == inputs.digest(two) != inputs.digest(inputs.dump(ROWS, "v", "s"))
    assert len(inputs.digest(one)) == 64


def test_the_inputs_have_one_path_for_each_strategy_and_digest():
    assert str(inputs.path("s", "ab")) == "backtest-inputs/s/ab.json.gz"


def test_equal_records_have_no_difference():
    record = {"verdict": "rejected", "metrics": {"sharpe": 0.5, "n": 3}, "series": [[1, 0.1]]}
    assert inputs.differences(record, json.loads(json.dumps(record))) == []


def test_floats_agree_within_the_tolerance_only():
    assert inputs.differences({"a": 1.0}, {"a": 1.0 + 5e-10}) == []
    assert inputs.differences({"a": 1.0}, {"a": 1.0 + 2e-9}) == [f"/a: 1.0, rerun {1.0 + 2e-9!r}"]
    assert inputs.differences({"a": 0.0}, {"a": 1e-300}) == ["/a: 0.0, rerun 1e-300"]
    assert inputs.differences(2.0, 2.0 + 1e-9, tolerance=1e-3) == []
    # Cross-platform 1-ULP libm step (~5.55e-17) on tiny non-zero DSR values agrees.
    assert inputs.differences({"dsr": 1.003974681168529e-12}, {"dsr": 1.0040301923197603e-12}) == []
    assert inputs.differences({"dsr": 1e-12}, {"dsr": 2e-12}) == ["/dsr: 1e-12, rerun 2e-12"]


def test_two_nans_agree_and_a_nan_against_a_number_does_not():
    nan = float("nan")
    assert inputs.differences({"sharpe": nan}, {"sharpe": nan}) == []
    assert inputs.differences({"sharpe": nan}, {"sharpe": 1.0}) == ["/sharpe: nan, rerun 1.0"]
    assert inputs.differences({"sharpe": 0.0}, {"sharpe": nan}) == ["/sharpe: 0.0, rerun nan"]
    assert inputs.differences({"sharpe": 1}, {"sharpe": nan}) == ["/sharpe: 1, rerun nan"]


def test_an_int_and_a_float_compare_as_numbers():
    assert inputs.differences({"a": 1}, {"a": 1.0}) == []
    assert inputs.differences([1.0], [2]) == ["/0: 1.0, rerun 2"]
    assert inputs.differences({"a": 3}, {"a": 4}) == ["/a: 3, rerun 4"]


def test_a_bool_is_not_a_number():
    assert inputs.differences({"passed": True}, {"passed": 1}) == ["/passed: True, rerun 1"]
    assert inputs.differences({"passed": 1.0}, {"passed": True}) == ["/passed: 1.0, rerun True"]
    assert inputs.differences(True, False) == ["/: True, rerun False"]


def test_each_other_value_must_be_equal():
    assert inputs.differences({"v": "kept"}, {"v": "rejected"}) == ["/v: 'kept', rerun 'rejected'"]
    assert inputs.differences({"v": None}, {"v": 0.0}) == ["/v: None, rerun 0.0"]
    assert inputs.differences({"v": [1]}, {"v": {"a": 1}}) == ["/v: [1], rerun {'a': 1}"]


def test_a_key_on_one_side_only_is_a_difference():
    got = inputs.differences({"a": 1, "b": {"c": 2}}, {"a": 1, "b": {"d": 2}})
    assert got == ["/b/c: only in the committed record", "/b/d: only in the rerun"]


def test_a_list_of_another_length_is_one_difference():
    assert inputs.differences({"s": [1, 2]}, {"s": [1]}) == ["/s: 2 items, rerun 1"]
    assert inputs.differences([1], []) == ["/: 1 items, rerun 0"]
    assert inputs.differences([[1, 2.0]], [[1, 2.5]]) == ["/0/1: 2.0, rerun 2.5"]


def test_the_backtest_saves_its_inputs_on_the_volume_and_records_their_digest():
    volume = Volume()
    kept = inputs.saved_inputs({"strategy": "s", "verdict": "x"}, ROWS, "v", "r", volume)
    found = kept.pop(inputs.INPUTS)
    assert kept == {"strategy": "s", "verdict": "x"}
    assert inputs.load(volume.files[f"backtest-inputs/s/{found}.json.gz"]) == (ROWS, "v", "r")


def test_with_no_volume_the_backtest_records_no_inputs(capsys):
    kept = inputs.saved_inputs({"strategy": "s"}, ROWS, "v", "r", None)
    assert kept == {"strategy": "s"}
    assert "s: no Modal credentials" in capsys.readouterr().err


def _setup(tmp_path, record, volume, blob=None):
    """Write a record, and put its inputs on the Volume."""
    blob = inputs.dump(ROWS, "v", "r") if blob is None else blob
    found = inputs.digest(inputs.dump(ROWS, "v", "r"))
    (tmp_path / "s.json").write_text(json.dumps({**record, inputs.INPUTS: found}))
    volume.files[str(inputs.path("s", found))] = blob
    return found


def _no_rerun(*_):
    raise AssertionError("no rerun was expected")


def test_a_rerun_that_agrees_has_no_problem(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "covered", lambda *_: True)
    volume, seen = Volume(), []
    found = _setup(tmp_path, {"strategy": "s", "a": 1.0}, volume)

    def again(registry, kept, data, venue, regime):
        seen.append((data, venue, regime))
        return {"strategy": "s", "a": 1.0 + 1e-12, inputs.INPUTS: found}

    assert verify.verify("s", Registry(["s"]), volume, tmp_path, again) == []
    assert seen == [(ROWS, "v", "r")]


def test_a_rerun_that_disagrees_is_a_problem(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "covered", lambda *_: True)
    volume = Volume()
    found = _setup(tmp_path, {"strategy": "s", "verdict": "kept"}, volume)
    got = verify.verify(
        "s",
        Registry(["s"]),
        volume,
        tmp_path,
        lambda *_: {"strategy": "s", "verdict": "rejected", "inputs": found},
    )
    assert got == ["s: /verdict: 'kept', rerun 'rejected'"]


def test_a_record_with_no_inputs_is_a_problem(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "covered", lambda *_: True)
    (tmp_path / "s.json").write_text(json.dumps({"strategy": "s"}))
    got = verify.verify("s", Registry(["s"]), Volume(), tmp_path, _no_rerun)
    assert got == ["s: the record has no inputs. Run scripts/backtest.py with Modal credentials,"
                   " so that it saves them on the Volume"]  # fmt: skip


@pytest.mark.parametrize("missing", [FileNotFoundError, NotFoundError])
def test_inputs_missing_from_the_volume_are_a_problem(tmp_path, monkeypatch, missing):
    monkeypatch.setattr(verify, "covered", lambda *_: True)
    (tmp_path / "s.json").write_text(json.dumps({"strategy": "s", "inputs": "ab"}))
    got = verify.verify("s", Registry(["s"]), Volume(missing), tmp_path, _no_rerun)
    assert got == ["s: no inputs on the Volume at backtest-inputs/s/ab.json.gz"]


def test_another_error_of_the_volume_stops_the_run(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "covered", lambda *_: True)
    (tmp_path / "s.json").write_text(json.dumps({"strategy": "s", "inputs": "ab"}))
    with pytest.raises(PermissionError):
        verify.verify("s", Registry(["s"]), Volume(PermissionError), tmp_path, _no_rerun)


def test_inputs_with_another_digest_are_a_problem(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "covered", lambda *_: True)
    volume = Volume()
    found = _setup(tmp_path, {"strategy": "s"}, volume, blob=inputs.dump(ROWS, "v", "other"))
    got = verify.verify("s", Registry(["s"]), volume, tmp_path, _no_rerun)
    assert got == [f"s: the inputs on the Volume don't have the digest {found}"]


def test_a_record_of_no_strategy_is_a_problem(tmp_path):
    (tmp_path / "s.json").write_text(json.dumps({"strategy": "s"}))
    got = verify.verify("s", Registry([]), Volume(), tmp_path, _no_rerun)
    assert got == ["s: no such strategy in the registry"]


def test_a_betting_or_contract_strategy_is_not_rerun_yet(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(verify, "covered", lambda *_: False)
    (tmp_path / "s.json").write_text(json.dumps({"strategy": "s"}))
    assert verify.verify("s", Registry(["s"]), Volume(), tmp_path, _no_rerun) == []
    assert "s: a betting or contract strategy, not rerun yet" in capsys.readouterr().out


def test_the_harness_strategies_are_covered_and_the_others_are_not():
    from open_familyoffice import betting, event_replay, units

    registry = units.load()
    kinds = {s: verify.covered(registry, u) for s, u in registry.strategies.items()}
    assert any(kinds.values())
    for s, u in registry.strategies.items():
        other = betting.is_betting(registry, u) or event_replay.is_contracts(registry, u)
        assert kinds[s] is not other


def test_the_changed_records_are_the_added_and_modified_strategies(tmp_path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.com")
    git("config", "user.name", "t")
    folder = tmp_path / "backtests"
    (folder / "portfolios").mkdir(parents=True)
    for name in ("kept", "changed", "gone"):
        (folder / f"{name}.json").write_text("{}")
    git("add", ".")
    git("commit", "-q", "-m", "base")
    git("checkout", "-q", "-b", "pr")
    (folder / "changed.json").write_text('{"a": 1}')
    (folder / "new.json").write_text("{}")
    (folder / "portfolios" / "p.json").write_text("{}")
    (folder / "notes.md").write_text("")
    (folder / "gone.json").unlink()
    git("add", "-A")
    git("commit", "-q", "-m", "pr")
    assert verify.changed("main", tmp_path) == ["changed", "new"]


def test_the_report_says_what_was_checked_and_each_problem():
    assert verify.report([], []) == "No backtest record changed: nothing to rerun."
    assert verify.report([], ["a"]) == (
        "Reran 1 backtest record(s) on other hardware (#2003). Each agrees with its committed"
        " record."
    )
    assert verify.report(["a: /x: 1, rerun 2"], ["a", "b"]) == (
        "Reran 2 backtest record(s) on other hardware (#2003). 1 problem(s):\n\n- a: /x: 1, rerun 2"
    )


def test_worker_count_and_sequential_verify_all_keep_order(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "covered", lambda *_: True)
    monkeypatch.setattr(verify.os, "cpu_count", lambda: 4)
    assert verify._worker_count(0, 0) == 1
    assert verify._worker_count(0, 1) == 1
    assert verify._worker_count(0, 2) == 2
    assert verify._worker_count(0, 10) == 4
    assert verify._worker_count(2, 10) == 2

    volume = Volume()
    blob = inputs.dump(ROWS, "v", "r")
    found = inputs.digest(blob)
    for name in ("a", "b"):
        (tmp_path / f"{name}.json").write_text(json.dumps({"strategy": name, inputs.INPUTS: found}))
        volume.files[str(inputs.path(name, found))] = blob
    # Custom rerun callable runs sequentially and preserves strategy order.
    got = verify.verify_all(
        ["b", "a"],
        Registry(["a", "b"]),
        volume,
        tmp_path,
        again=lambda _, kept, *__: {"strategy": kept["strategy"], "diff": 1, inputs.INPUTS: found},
        jobs=2,
    )
    assert [line.split(":", 1)[0] for line in got] == ["b", "a"]


def test_parallel_verify_all_collects_errors_and_results_in_order(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "covered", lambda *_: True)
    volume = Volume()
    blob = inputs.dump(ROWS, "v", "r")
    found = inputs.digest(blob)
    for name in ("a", "b"):
        (tmp_path / f"{name}.json").write_text(json.dumps({"strategy": name, inputs.INPUTS: found}))
        volume.files[str(inputs.path(name, found))] = blob

    class FakePool:
        def __init__(self, max_workers, mp_context, initializer):
            self.max_workers = max_workers
            self.mp_context = mp_context

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return False

        def submit(self, fn, strategy, kept, blob_bytes):
            res = (strategy, [f"{strategy}: mismatch"] if strategy == "a" else [])
            return type("F", (), {"result": staticmethod(lambda r=res: r)})()

    monkeypatch.setattr(verify, "ProcessPoolExecutor", FakePool)
    monkeypatch.setattr(verify, "as_completed", lambda futs: reversed(list(futs)))
    (tmp_path / "missing.json").write_text(json.dumps({"strategy": "missing"}))
    ordered = verify.verify_all(
        ["missing", "b", "a"], Registry(["a", "b", "missing"]), volume, tmp_path, jobs=2
    )
    assert ordered == [
        "missing: the record has no inputs. Run scripts/backtest.py with Modal credentials,"
        " so that it saves them on the Volume",
        "a: mismatch",
    ]
    # All-invalid input skips spinning up a process pool.
    (tmp_path / "missing2.json").write_text(json.dumps({"strategy": "missing2"}))
    assert (
        len(
            verify.verify_all(
                ["missing", "missing2"], Registry(["missing", "missing2"]), volume, tmp_path, jobs=2
            )
        )
        == 2
    )


def test_large_blobs_run_in_process_and_reuse_parsed_inputs_by_digest(tmp_path, monkeypatch):
    monkeypatch.setattr(verify, "covered", lambda *_: True)
    monkeypatch.setattr(verify, "LARGE_BLOB", 1)
    volume = Volume()
    blob_a = inputs.dump(ROWS, "v", "r")
    blob_b = inputs.dump(ROWS, "v", "s")
    dig_a, dig_b = inputs.digest(blob_a), inputs.digest(blob_b)
    for name, blob, dig in (("a1", blob_a, dig_a), ("a2", blob_a, dig_a), ("b1", blob_b, dig_b)):
        (tmp_path / f"{name}.json").write_text(json.dumps({"strategy": name, inputs.INPUTS: dig}))
        volume.files[str(inputs.path(name, dig))] = blob
    loads = 0
    orig_load = verify.load

    def counted_load(b):
        nonlocal loads
        loads += 1
        return orig_load(b)

    monkeypatch.setattr(verify, "load", counted_load)
    monkeypatch.setattr(verify, "rerun", lambda _, kept, *__: dict(kept))

    def fail_pool(*_, **__):
        raise AssertionError("ProcessPoolExecutor should not start for large blobs")

    monkeypatch.setattr(verify, "ProcessPoolExecutor", fail_pool)
    got = verify.verify_all(
        ["a1", "a2", "b1"],
        Registry(["a1", "a2", "b1"]),
        volume,
        tmp_path,
        again=verify.rerun,
        jobs=2,
    )
    assert got == []
    assert loads == 2  # a1 and a2 share dig_a; b1 loads dig_b
