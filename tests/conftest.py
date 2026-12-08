"""Shared pytest fixtures: isolated fetcher caches, no keys, and Ctrl-C for the agent loop."""

import os
import select
import signal
import subprocess
import sys
import time

import pytest

from open_familyoffice import web
from open_familyoffice.fetchers import clear_xbrl

# mutmut wraps each function of a mutated file in a trampoline, which doubles the call depth.
# The expression parser recurses once per level of a rule. So the deepest rule in the registry
# then passes Python's default limit of 1,000 while the tests load it (#1986).
sys.setrecursionlimit(max(sys.getrecursionlimit(), 4000))


@pytest.fixture(autouse=True)
def _clear_xbrl_cache():
    clear_xbrl()
    yield
    clear_xbrl()


@pytest.fixture(autouse=True)
def _no_modal_volume(monkeypatch):
    """No test reads the Modal Volume, whatever credentials this machine has (#1108).

    A test that wants a Volume passes a fake one.
    """
    from open_familyoffice import volume_seed

    monkeypatch.setattr(volume_seed, "from_env", lambda *_a, **_k: None)


API_KEYS = (*web.KEYS, "SEC_USER_AGENT")  # the keys fetchers read, and EDGAR's contact


@pytest.fixture(autouse=True)
def _no_api_keys(monkeypatch):
    """No test sees this machine's API keys, so none can reach a live API with them (#1420).

    A test that wants a key sets a fake one with ``monkeypatch.setenv``.
    """
    for key in API_KEYS:
        monkeypatch.delenv(key, raising=False)


# The line that scripts/agent_loop.sh writes to stderr when its trap handles the first Ctrl-C.
FIRST_CTRL_C_HANDLED = "stopping after run"


def _ctrl_c_twice(proc: subprocess.Popen, seconds: float = 30) -> str:
    """Send SIGINT to ``proc``, wait until the loop handles it, then send the second SIGINT.

    Linux does not queue standard signals. Two SIGINTs that are both pending before the loop
    runs become one, and then the loop does not stop at once (#1879). So the second SIGINT
    goes only after the loop writes ``FIRST_CTRL_C_HANDLED`` to stderr. ``proc`` must have
    ``stderr=subprocess.PIPE``. Returns the stderr read here: ``communicate`` gives only the
    rest. Raises ``AssertionError`` if the line does not come within ``seconds``.
    """
    proc.send_signal(signal.SIGINT)
    fd = proc.stderr.fileno()
    read = b""
    deadline = time.monotonic() + seconds
    while FIRST_CTRL_C_HANDLED.encode() not in read:
        left = deadline - time.monotonic()
        ready, _, _ = select.select([fd], [], [], max(left, 0))
        chunk = os.read(fd, 4096) if ready else b""
        if not chunk:
            raise AssertionError(f"the loop never handled the first Ctrl-C: {read.decode()!r}")
        read += chunk
    proc.send_signal(signal.SIGINT)
    return read.decode()


@pytest.fixture
def ctrl_c_twice():
    """Press Ctrl-C twice on an agent loop, the second only after the loop handles the first."""
    return _ctrl_c_twice
