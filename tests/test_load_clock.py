"""The clock of the tests' limits (tests/load_clock.py), and pytest's use of it (#3892)."""

import os
import subprocess
import sys
import threading
import time
import types
from pathlib import Path

import conftest
import load_clock
import pytest
import pytest_timeout

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def machine(monkeypatch):
    """A fake machine: its wall clock ``now``, which ``sleep`` moves on, and its ``load``."""
    fake = types.SimpleNamespace(now=100.0, load=0.0)
    monkeypatch.setattr(load_clock.os, "getloadavg", lambda: (fake.load, 0.0, 0.0))
    monkeypatch.setattr(load_clock.os, "cpu_count", lambda: 10)

    def sleep(seconds):
        fake.now += seconds

    monkeypatch.setattr(load_clock, "monotonic", lambda: fake.now)
    monkeypatch.setattr(load_clock, "time", types.SimpleNamespace(sleep=sleep))
    return fake


@pytest.mark.parametrize(("load", "expected"), [(0, 1), (10, 1), (20, 2), (230, 23)])
def test_the_slowdown_is_the_load_of_each_core_and_at_least_one(machine, load, expected):
    machine.load = load
    assert load_clock.slowdown() == expected


def test_a_machine_that_hides_its_cores_counts_as_one_core(machine, monkeypatch):
    monkeypatch.setattr(load_clock.os, "cpu_count", lambda: None)
    machine.load = 3.0
    assert load_clock.slowdown() == 3


def test_the_clock_divides_each_second_by_the_slowdown_at_that_time(machine):
    clock = load_clock.LoadClock()
    machine.now += 5
    assert clock.seconds() == 5  # an idle machine: the wall clock
    machine.load = 100.0
    machine.now += 20
    assert clock.seconds() == 7
    assert clock.seconds() == 7  # no time went by


@pytest.mark.parametrize(("load", "wall"), [(0, 3), (100, 30)])
def test_a_wait_that_never_ends_gives_up_later_on_a_busy_machine(machine, load, wall):
    machine.load = load
    assert not load_clock.wait_until(lambda: False, 3)
    assert machine.now - 100 == pytest.approx(wall, abs=0.1)


def test_a_wait_ends_when_the_condition_comes_true(machine):
    assert load_clock.wait_until(lambda: machine.now >= 102, 3)
    assert machine.now == pytest.approx(102, abs=0.1)


class Process:
    """A process that ends after ``needs`` seconds of the fake machine's wall clock."""

    def __init__(self, machine, needs):
        self.machine, self.ends = machine, machine.now + needs

    def communicate(self, timeout):
        if self.machine.now + timeout < self.ends:
            self.machine.now += timeout
            raise subprocess.TimeoutExpired("x", timeout, stderr=b"so far")
        return "out", "err"


def test_a_slow_process_may_take_longer_on_a_busy_machine(machine):
    machine.load = 100.0
    assert load_clock.communicate(Process(machine, 25), 3) == ("out", "err")
    machine.load = 0.0
    with pytest.raises(subprocess.TimeoutExpired) as late:
        load_clock.communicate(Process(machine, 25), 3)
    assert late.value.stderr == b"so far"


def test_a_call_comes_at_the_limit_and_not_after_a_cancel():
    called = threading.Event()
    cancel = load_clock.call_after(0.01, called.set, "soon")
    called.wait()
    cancel()  # after the call, this does nothing
    never = threading.Event()
    load_clock.call_after(3600, never.set, "later")()
    assert not never.is_set()
    assert "later" not in [thread.name for thread in threading.enumerate()]


def test_a_test_that_fakes_the_time_does_not_reach_its_limit(monkeypatch):
    ended = threading.Event()
    cancel = load_clock.call_after(3600, ended.set, "faked")
    with monkeypatch.context() as patch:
        patch.setattr(time, "monotonic", lambda: 1e9)  # the whole process's clock (#3907)
        jumped = ended.wait(2 * load_clock.READ_EVERY)  # the thread reads its clock in this time
    cancel()
    assert not jumped


def test_pytest_s_limit_is_on_the_clock_and_dumps_the_stacks_at_the_end(monkeypatch):
    started, ended = [], []
    monkeypatch.setattr(conftest, "call_after", lambda *args: started.append(args) or "cancel")
    monkeypatch.setattr(pytest_timeout, "timeout_timer", lambda *args: ended.append(args))
    item, settings = types.SimpleNamespace(nodeid="t.py::t"), types.SimpleNamespace(timeout=7)
    assert conftest.pytest_timeout_set_timer(item, settings) is True
    ((seconds, call, name),) = started
    assert (seconds, name, item.cancel_timeout) == (7, "time limit of t.py::t", "cancel")
    call()
    assert ended == [(item, settings)]


def test_a_test_that_hangs_still_ends_with_its_stack(tmp_path):
    hang = tmp_path / "test_hang.py"
    # The clock stands still until the test starts, so the limit can't end pytest's slow setup.
    hang.write_text(
        "import math, threading\nimport load_clock\n\n"
        "load_clock.slowdown = lambda: math.inf\n\n"
        "def test_hang():\n"
        "    load_clock.slowdown = lambda: 1.0\n"
        "    threading.Event().wait()\n"
    )
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "conftest", "-p", "no:cacheprovider",
         f"--rootdir={tmp_path}", "-c", os.devnull, "--timeout=0.1", str(hang)],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tests")},
        capture_output=True, text=True,
    )  # fmt: skip
    assert run.returncode == 1
    assert "Timeout" in run.stdout + run.stderr
    assert "in test_hang" in run.stdout + run.stderr
