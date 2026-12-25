"""The option ``--shard K/N`` (tests/conftest.py), and the CI jobs that use it (#3840)."""

import argparse
import json
import random
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from conftest import in_shard, parse_shard
from reads_guard import affected

ROOT = Path(__file__).parents[1]
JOBS = yaml.safe_load((ROOT / ".github/workflows/labinacan-ci.yml").read_text())["jobs"]
GATE, SHARDS = JOBS["tests"], JOBS["test-shards"]


@pytest.mark.parametrize("count", [1, 3, 4, 20])
def test_each_test_is_in_exactly_one_shard_whatever_the_order(count):
    ids = [f"tests/test_a.py::test_{n}" for n in range(10)]
    shards = []
    for shard in range(1, count + 1):
        random.Random(shard).shuffle(ids)  # another machine, another order
        shards.append(in_shard(ids, shard, count))
    assert sorted(i for shard in shards for i in shard) == sorted(ids)
    assert max(map(len, shards)) - min(map(len, shards)) <= 1


@pytest.mark.parametrize("text", ["0/4", "5/4", "1/0", "1", "a/b", "-1/4", "1/4/2", ""])
def test_a_shard_that_is_not_k_of_n_is_refused(text):
    with pytest.raises(argparse.ArgumentTypeError, match="is not K/N"):
        parse_shard(text)


def test_parse_shard_reads_k_and_n():
    assert parse_shard("2/4") == (2, 4)


def _collected(*args: str) -> list[str]:
    """The tests that pytest collects from two test files with ``args``."""
    files = ["tests/test_workflows.py", "tests/test_shard.py"]
    command = [sys.executable, "-m", "pytest", "--collect-only", "-p", "no:cacheprovider"]
    run = subprocess.run(
        [*command, *args, *files], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return [line for line in run.stdout.splitlines() if "::" in line]


def test_pytest_runs_only_the_shard_it_is_given():
    every = _collected()
    first, second = _collected("--shard", "1/2"), _collected("--shard", "2/2")
    assert first and second
    assert sorted(first + second) == sorted(every)


def test_ci_runs_every_shard_and_takes_the_count_from_the_matrix():
    matrix = SHARDS["strategy"]["matrix"]["shard"]
    selected, every = re.fullmatch(r"\$\{\{ fromJSON\((\S+) \|\| '(.+)'\) \}\}", matrix).groups()
    assert selected == "needs.code-changes.outputs.shards"
    assert json.loads(every) == affected.shards(affected.Selection(None, ""))
    [step] = [s for s in SHARDS["steps"] if "SHARD" in s.get("env", {})]
    assert step["env"]["SHARD"] == "${{ matrix.shard }}/${{ strategy.job-total }}"
    assert '--shard "$SHARD"' in step["run"]


@pytest.mark.parametrize(
    ("tests", "coverage", "expected"),
    [
        ("", "", "--cov=a --cov=b --cov-report= --cov-fail-under=0 --durations=15"),  # main
        ("tests/x.py a/m.py", "true",
         "--cov=a --cov=b --cov-report= --cov-fail-under=0 --durations=15 tests/x.py a/m.py"),
        ("tests/x.py", "false", "--durations=15 tests/x.py"),
    ],
)  # fmt: skip
def test_a_shard_runs_the_selected_tests_and_measures_coverage_only_when_asked(
    tmp_path, tests, coverage, expected
):
    for name, line in (("pytest", 'printf "%s\\n" "$*"'), ("make", "echo a b")):
        (tmp_path / name).write_text(f"#!/bin/sh\n{line}\n")
        (tmp_path / name).chmod(0o755)
    [step] = [s for s in SHARDS["steps"] if "SHARD" in s.get("env", {})]
    env = {
        "PATH": f"{tmp_path}:/usr/bin:/bin",
        "SHARD": "1/2",
        "TESTS": tests,
        "COVERAGE": coverage,
    }
    run = subprocess.run(
        ["/bin/bash", "-e", "-c", step["run"]], env=env, capture_output=True, text=True, check=True
    )
    assert run.stdout == f"-n auto --shard 1/2 {expected}\n"


def test_only_a_full_run_checks_the_total_coverage():
    steps = {s.get("name"): s for s in GATE["steps"]}
    assert (
        steps["Branch coverage of the whole suite"]["if"]
        == "needs.code-changes.outputs.tests == ''"
    )
    measured = "needs.code-changes.outputs.coverage != 'false'"
    assert all(measured in s["if"] for s in GATE["steps"][1:] if s.get("run") != "coverage report")


def test_the_required_check_runs_whatever_happened_to_the_jobs_it_needs():
    # A skipped job counts as passing. So after a failed or cancelled shard, the required
    # check must run and fail, not be skipped.
    assert GATE["name"] == "Lint and tests"
    assert {"lint", "test-shards"} <= set(GATE["needs"])
    assert re.match(r"\$\{\{ always\(\) &&", GATE["if"])


@pytest.mark.parametrize("bad", ["failure", "cancelled", "skipped"])
def test_the_required_check_passes_only_when_lint_and_the_shards_did(bad):
    step = GATE["steps"][0]
    assert step["env"] == {
        "LINT": "${{ needs.lint.result }}",
        "SHARDS": "${{ needs.test-shards.result }}",
    }

    def code(lint: str, shards: str) -> int:
        env = {"LINT": lint, "SHARDS": shards}
        return subprocess.run(["/bin/bash", "-e", "-c", step["run"]], env=env).returncode

    assert code("success", "success") == 0
    assert code(bad, "success") != 0 and code("success", bad) != 0
