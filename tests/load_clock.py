"""A clock for the limits of the tests, which runs slower when the machine is busy (#3892).

A limit in wall-clock seconds fails a test that is only slow. At a load of 230 on 10 cores, a
process gets about 1/23 of a core. A limit of 180 s then allows about 8 s of work. This clock
divides each second by that slowdown. A test that hangs still reaches its limit, because the
clock never stops. On a machine with a free core, it is the wall clock.

It keeps the real ``monotonic`` from its import. A test can set ``time.monotonic``, and that
changes it for the thread that counts the test's limit too (#3907).
"""

import os
import subprocess
import threading
import time
from collections.abc import Callable
from time import monotonic

# The seconds between two readings of the load. The kernel's average moves over a minute.
READ_EVERY = 1.0


def slowdown() -> float:
    """How many processes want each core, from the load of the last minute, and at least 1."""
    return max(1.0, os.getloadavg()[0] / (os.cpu_count() or 1))


class LoadClock:
    """The seconds since its start, each divided by the slowdown at the time.

    Read it about once each :data:`READ_EVERY` seconds: the whole time since the last reading
    counts at the slowdown of this one.
    """

    def __init__(self) -> None:
        self._seconds, self._read_at = 0.0, monotonic()

    def seconds(self) -> float:
        """The seconds on this clock now."""
        now = monotonic()
        self._seconds += (now - self._read_at) / slowdown()
        self._read_at = now
        return self._seconds


def wait_until(done: Callable[[], object], seconds: float, every: float = 0.05) -> bool:
    """Whether ``done()`` came true within ``seconds`` of a :class:`LoadClock`."""
    clock = LoadClock()
    while not done():
        if clock.seconds() >= seconds:
            return False
        time.sleep(every)
    return True


def communicate(proc: subprocess.Popen, seconds: float) -> tuple:
    """``proc.communicate()``, within ``seconds`` of a :class:`LoadClock`.

    Raises ``subprocess.TimeoutExpired`` at the limit, with the output so far, and leaves
    ``proc`` running.
    """
    clock = LoadClock()
    while True:
        try:
            return proc.communicate(timeout=min(READ_EVERY, seconds))
        except subprocess.TimeoutExpired:
            if clock.seconds() >= seconds:
                raise


def call_after(seconds: float, call: Callable[[], object], name: str) -> Callable[[], None]:
    """Run ``call`` in a thread after ``seconds`` of a :class:`LoadClock`.

    Returns a function that cancels it, and waits for the thread to end.
    """
    cancelled, clock = threading.Event(), LoadClock()

    def run() -> None:
        while (left := seconds - clock.seconds()) > 0:
            if cancelled.wait(min(READ_EVERY, left)):
                return
        call()

    thread = threading.Thread(target=run, name=name, daemon=True)
    thread.start()

    def cancel() -> None:
        cancelled.set()
        thread.join()

    return cancel
