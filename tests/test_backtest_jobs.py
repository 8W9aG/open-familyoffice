"""Backtests in worker processes, for ``--jobs`` (scripts/backtest_jobs.py, #3198)."""

import sys
from pathlib import Path

import pytest
from labinacan.progress import QUIET_ENV

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import backtest_jobs as jobs  # noqa: E402


def test_each_family_is_one_task_in_the_order_of_the_run():
    roots = {"a": "a", "a1": "a", "b": "b", "a2": "a", "c1": "c", "d": "d"}
    targets = ["b", "a2", "c1", "a1", "d", "b", "a"]
    assert jobs.groups(roots, targets) == [["b"], ["a2", "a1", "a"], ["c1"], ["d"]]


def test_a_family_s_root_is_its_family_or_its_own_id():
    from types import SimpleNamespace

    from open_familyoffice import families

    assert families.root(SimpleNamespace(id="a1", family="a")) == "a"
    assert families.root(SimpleNamespace(id="a", family=None)) == "a"


def test_one_job_runs_the_tasks_here_in_order_and_keeps_going_after_a_failure(monkeypatch):
    monkeypatch.setenv(QUIET_ENV, "1")
    started = []

    def work(task):
        if task == "bad":
            raise SystemExit(f"{task}: no bars")
        return task.upper() + started[0]

    found = list(jobs.run_tasks(["a", "bad", "b"], work, 1, "units", initializer=started.append,
                                initargs=("!",)))  # fmt: skip
    assert [(task, result) for task, result, _ in found] == [("a", "A!"), ("bad", None),
                                                             ("b", "B!")]  # fmt: skip
    assert [str(error) for *_, error in found] == ["None", "bad: no bars", "None"]
    assert started == ["!"]  # once
    assert list(jobs.run_tasks([], work, 1, "units")) == []


def test_progress_counts_the_units_of_each_task(monkeypatch):
    counted = []

    class Counted:
        def __init__(self, what, total):
            counted.append((what, total))

        def step(self, n):
            counted.append(n)

    monkeypatch.setattr(jobs, "Progress", Counted)
    found = jobs.run_tasks([["a", "b"], ["c"]], len, 1, "units", size=len)
    assert [r for _, r, _ in found] == [2, 1]
    assert counted == [("units", 3), 2, 1]
    counted.clear()
    assert sorted(r for _, r, _ in jobs.run_tasks([["a", "b"], ["c"]], len, 2, "units", size=len))\
        == [1, 2]  # fmt: skip
    assert counted[0] == ("units", 3) and sorted(counted[1:]) == [1, 2]


def test_a_pool_gives_each_result_and_each_error():
    found = list(jobs.run_tasks([[1, 2], [3], "x", [-4]], max, 2, "units"))
    by_task = {str(task): (result, type(error).__name__) for task, result, error in found}
    assert by_task == {"[1, 2]": (2, "NoneType"), "[3]": (3, "NoneType"), "x": ("x", "NoneType"),
                       "[-4]": (-4, "NoneType")}  # fmt: skip
    found = list(jobs.run_tasks([[]], max, 3, "units"))  # max() of nothing fails
    assert [(r, type(e).__name__) for _, r, e in found] == [(None, "ValueError")]


@pytest.mark.parametrize("count", [0, -1])
def test_jobs_must_be_one_or_more(count):
    with pytest.raises(ValueError, match=f"--jobs must be 1 or more, not {count}"):
        list(jobs.run_tasks(["a"], len, count, "units"))


def test_the_failures_end_the_run_with_each_one_named():
    assert jobs.failed([], "tasks") is None
    stop = jobs.failed([("a, b", SystemExit("a: no bars")), ("c", ValueError("x"))], "tasks")
    assert isinstance(stop, SystemExit)
    assert str(stop) == "a, b: a: no bars\nc: x\n2 tasks failed"
