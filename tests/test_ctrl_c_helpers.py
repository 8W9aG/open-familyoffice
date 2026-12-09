"""Tests for the Ctrl-C helpers in conftest.py, against a fake loop that loses presses (#2333)."""

from __future__ import annotations

import subprocess
import sys
import textwrap

import pytest

# A fake agent loop. It drops its first LOST presses, as bash 3.2 sometimes does. Then it
# says that it will stop after the run, drops LOST_AGAIN more, and exits 130 on the next. While
# it exits it ignores presses, as agent_loop.sh does. With NEVER it handles no press. With QUIT
# it ends at the first press without a word. It writes with os.write: a press that comes while
# the handler is inside sys.stderr.write calls the handler again, and the buffered writer fails.
FAKE_LOOP = textwrap.dedent(
    """
    import os, signal, sys, time
    lost, lost_again, mode = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    presses = 0
    def on_int(sig, frame):
        global presses
        presses += 1
        if mode == "never" or presses <= lost:
            return
        if mode == "quit":
            os._exit(0)
        if presses == lost + 1:
            os.write(2, b"stopping after run 1 finishes\\n")
        elif presses > lost + 1 + lost_again:
            signal.signal(signal.SIGINT, signal.SIG_IGN)  # as the loop's trap '' INT
            os.write(2, f"stopping now after {presses} presses\\n".encode())
            os._exit(130)
    signal.signal(signal.SIGINT, on_int)
    print("ready", flush=True)
    while True:
        time.sleep(0.01)
    """
)


@pytest.fixture
def fast(monkeypatch, ctrl_c_once):
    """Press again after 0.2 s, not 5 s and 2 s, so that a lost press costs little time."""
    monkeypatch.setitem(ctrl_c_once.__globals__, "FIRST_PRESS_AGAIN", 0.2)
    monkeypatch.setitem(ctrl_c_once.__globals__, "SECOND_PRESS_AGAIN", 0.2)


def _fake(lost: int = 0, lost_again: int = 0, mode: str = "loop") -> subprocess.Popen[str]:
    proc = subprocess.Popen(
        [sys.executable, "-c", FAKE_LOOP, str(lost), str(lost_again), mode],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )  # fmt: skip
    assert proc.stdout.readline() == "ready\n"  # its handler is set
    return proc


@pytest.mark.parametrize(("lost", "lost_again"), [(0, 0), (2, 0), (0, 2), (1, 1)])
def test_presses_again_until_the_loop_stops(fast, ctrl_c_twice, lost, lost_again):
    proc = _fake(lost, lost_again)
    first = ctrl_c_twice(proc)
    assert "stopping after run 1 finishes" in first
    _, err = proc.communicate(timeout=10)
    assert proc.returncode == 130
    assert "stopping now" in err


def test_one_press_stops_after_the_run(fast, ctrl_c_once):
    proc = _fake(lost=1)
    assert "stopping after run 1 finishes" in ctrl_c_once(proc)
    assert proc.poll() is None  # one handled press doesn't stop the loop at once
    proc.kill()
    proc.communicate(timeout=10)


def test_a_loop_that_never_handles_a_press_fails_the_test(fast, ctrl_c_once):
    proc = _fake(mode="never")
    with pytest.raises(AssertionError, match="never handled the first Ctrl-C"):
        ctrl_c_once(proc, seconds=1)
    proc.kill()
    proc.communicate(timeout=10)


def test_a_loop_that_ends_without_handling_the_press_fails_the_test(fast, ctrl_c_once):
    proc = _fake(mode="quit")
    with pytest.raises(AssertionError, match="ended before it handled Ctrl-C"):
        ctrl_c_once(proc)
    proc.communicate(timeout=10)


def test_a_loop_that_wont_stop_at_once_fails_the_test(fast, ctrl_c_twice):
    proc = _fake(lost_again=1000)
    with pytest.raises(AssertionError, match="did not stop after Ctrl-C twice"):
        ctrl_c_twice(proc, stop=1)
    proc.kill()
    proc.communicate(timeout=10)
