"""Shared pytest fixtures: isolated fetcher caches, no keys, and Ctrl-C for the agent loop.

It also adds the option ``--shard``.
"""

import argparse
import os
import re
import select
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from open_familyoffice import literature, paper_index
from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.fetchers import clear_xbrl

# mutmut wraps each function of a mutated file in a trampoline, which doubles the call depth.
# The expression parser recurses once per level of a rule. So the deepest rule in the registry
# then passes Python's default limit of 1,000 while the tests load it (#1986).
sys.setrecursionlimit(max(sys.getrecursionlimit(), 4000))


def parse_shard(text: str) -> tuple[int, int]:
    """The shard and the number of shards that ``text``, such as ``2/4``, names.

    Raises ``argparse.ArgumentTypeError`` unless ``text`` is K/N with K from 1 to N.
    """
    match = re.fullmatch(r"([0-9]+)/([0-9]+)", text)
    if not match or not 1 <= int(match[1]) <= int(match[2]):
        raise argparse.ArgumentTypeError(f"{text!r} is not K/N with K from 1 to N")
    return int(match[1]), int(match[2])


def in_shard(node_ids: list[str], shard: int, count: int) -> set[str]:
    """The tests of ``node_ids`` that ``shard`` of ``count`` runs: every ``count``-th one.

    It counts in sorted order, because two machines can list a folder in different orders. So
    each test is in exactly one shard, and the slow tests of one file go to different shards.
    """
    return set(sorted(node_ids)[shard - 1 :: count])


def pytest_addoption(parser):
    """Add ``--shard K/N``, with which CI splits the suite over N jobs (#3840)."""
    parser.addoption("--shard", type=parse_shard, metavar="K/N", help="run shard K of N")


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    """With ``--shard``, keep only the tests of that shard."""
    if config.getoption("shard") is None:
        return
    kept = in_shard([item.nodeid for item in items], *config.getoption("shard"))
    config.hook.pytest_deselected(items=[item for item in items if item.nodeid not in kept])
    items[:] = [item for item in items if item.nodeid in kept]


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


@pytest.fixture(autouse=True)
def _no_simulation_cache(monkeypatch, tmp_path):
    """No test writes this machine's cache of simulations (#3196).

    A test that calls a backtest script keeps and binds its bundles under ``tmp_path``.
    """
    from open_familyoffice.phases import simulated

    monkeypatch.setattr(simulated, "default_root", lambda: tmp_path / simulated.SIMULATIONS)


# The folders whose README.md the site build generates, each with the module that writes it.
# Git ignores both files, so a checkout can have an old copy, or none.
ROOT = Path(__file__).parents[1]
INDEX_FOLDERS = {literature: ROOT / literature.LITERATURE, paper_index: ROOT / paper_index.PAPERS}
REAL_INDEXES = frozenset(str(folder / mod.INDEX) for mod, folder in INDEX_FOLDERS.items())


def _refuse_index_writes(event: str, args: tuple) -> None:
    """Fail a test that opens a real generated index to write it (#3701).

    Another worker can build the site at that moment, and its pages then change between two
    builds. This is an audit hook, so it sees each ``open`` of this process, whatever code calls
    it. It does not see a subprocess.
    """
    if event != "open":
        return
    path, _, flags = args
    if isinstance(path, int) or not flags & (os.O_WRONLY | os.O_RDWR):
        return  # a file that is already open, or a read
    if os.path.abspath(os.fsdecode(path)) in REAL_INDEXES:
        raise AssertionError(f"a test writes the real {os.fsdecode(path)}: use tmp_path (#3701)")


sys.addaudithook(_refuse_index_writes)


@pytest.fixture(autouse=True)
def _no_real_index(monkeypatch):
    """No test writes the real literature or papers index (#3701).

    ``site.main`` writes both. Here ``write_index`` does nothing for the real folder, and
    works as usual for any other.
    """

    def skip_real(module, real):
        write = module.write_index

        def write_index(folder=real, *args, **kwargs):
            if Path(folder).resolve() == real.resolve():
                return folder / module.INDEX
            return write(folder, *args, **kwargs)

        return write_index

    for module, real in INDEX_FOLDERS.items():
        monkeypatch.setattr(module, "write_index", skip_real(module, real))


@pytest.fixture(autouse=True)
def _no_standing_odds(monkeypatch):
    """No tick in a test pulls the odds of a division that no strategy holds (#1504).

    A test of that pull sets ``paper_trading.betting.STANDING`` itself.
    """
    from open_familyoffice.paper_trading import betting

    monkeypatch.setattr(betting, "STANDING", {})


API_KEYS = (*web.KEYS, "SEC_USER_AGENT")  # the keys fetchers read, and EDGAR's contact


@pytest.fixture(autouse=True)
def _no_api_keys(monkeypatch):
    """No test sees this machine's API keys, so none can reach a live API with them (#1420).

    A test that wants a key sets a fake one with ``monkeypatch.setenv``.
    """
    for key in API_KEYS:
        monkeypatch.delenv(key, raising=False)


# The longest that one run of scripts/agent_loop.sh may take in a test. A loop with a fake run
# takes about 2 s. Under load, each of its 25 or so process starts can take about 1 s. With 60
# loops at once and a load of 600, the slowest took 68 s. In a full `make test`, one took more
# than 60 s (#2367). A test that runs the loop more than once sets its pytest timeout from this.
LOOP_SECONDS = 120


def run_loop(args: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    """Run scripts/agent_loop.sh with ``args``, and return its result with text output.

    ``kwargs`` go to :func:`subprocess.run`. A loop that runs for more than
    :data:`LOOP_SECONDS` fails the test. The failure gives the stderr that the loop wrote
    until then, so it shows where the loop was (#2367).
    """
    try:
        return subprocess.run(
            args, capture_output=True, text=True, check=False, timeout=LOOP_SECONDS, **kwargs
        )
    except subprocess.TimeoutExpired as late:
        # On a timeout, subprocess gives the output read so far as bytes, even with text=True.
        err = late.stderr
        if isinstance(err, bytes):
            err = err.decode(errors="replace")
        pytest.fail(f"the loop ran for more than {LOOP_SECONDS} s. Its stderr: {err!r}")


# The line that scripts/agent_loop.sh writes to stderr when its trap handles the first Ctrl-C.
FIRST_CTRL_C_HANDLED = "stopping after run"


# macOS's /bin/bash 3.2 sometimes loses a SIGINT: its trap never runs (#2333). A person then
# presses Ctrl-C again, so the helpers below press again too, after these many seconds. The
# first press waits longer, because a loop that handled it but is slow to say so would take a
# second press as "stop now".
FIRST_PRESS_AGAIN = 5.0
SECOND_PRESS_AGAIN = 2.0


def _ctrl_c_once(proc: subprocess.Popen, seconds: float = 30) -> str:
    """Press Ctrl-C on the loop ``proc`` until it writes ``FIRST_CTRL_C_HANDLED`` to stderr.

    The press is sent again each ``FIRST_PRESS_AGAIN`` seconds with no line, because bash 3.2
    can lose one (#2333). ``proc`` must have ``stderr=subprocess.PIPE``. Returns the stderr
    read here: ``communicate`` gives only the rest. Raises ``AssertionError`` if the loop
    closes stderr first, or if the line does not come within ``seconds``.
    """
    fd = proc.stderr.fileno()
    read = b""
    deadline = time.monotonic() + seconds
    while FIRST_CTRL_C_HANDLED.encode() not in read:
        left = deadline - time.monotonic()
        if left <= 0:
            raise AssertionError(f"the loop never handled the first Ctrl-C: {read.decode()!r}")
        proc.send_signal(signal.SIGINT)
        press_end = time.monotonic() + min(FIRST_PRESS_AGAIN, left)
        while FIRST_CTRL_C_HANDLED.encode() not in read:
            ready, _, _ = select.select([fd], [], [], max(press_end - time.monotonic(), 0))
            if not ready:
                break  # no line yet: press again
            chunk = os.read(fd, 4096)
            if not chunk:
                raise AssertionError(f"the loop ended before it handled Ctrl-C: {read.decode()!r}")
            read += chunk
    return read.decode()


def _ctrl_c_twice(proc: subprocess.Popen, seconds: float = 30, stop: float = 10) -> str:
    """Press Ctrl-C on the loop ``proc``, and once it handles that, press until ``proc`` ends.

    Linux does not queue standard signals. Two SIGINTs that are both pending before the loop
    runs become one, and then the loop does not stop at once (#1879). So the second press
    goes only after the loop writes ``FIRST_CTRL_C_HANDLED`` (``_ctrl_c_once``). It is sent
    again each ``SECOND_PRESS_AGAIN`` seconds while ``proc`` runs, because bash 3.2 can lose
    one (#2333). Returns the stderr read here: ``communicate`` gives only the rest. Raises
    ``AssertionError`` if the first press is not handled within ``seconds``, or if ``proc``
    does not end within ``stop`` seconds of the second press.
    """
    read = _ctrl_c_once(proc, seconds)
    deadline = time.monotonic() + stop
    while True:
        left = deadline - time.monotonic()
        if left <= 0:
            raise AssertionError(f"the loop did not stop after Ctrl-C twice: {read!r}")
        proc.send_signal(signal.SIGINT)
        try:
            proc.wait(timeout=min(SECOND_PRESS_AGAIN, left))
        except subprocess.TimeoutExpired:
            continue  # still running: press again
        return read


@pytest.fixture
def ctrl_c_once():
    """Press Ctrl-C on an agent loop until it says it will stop after the current run."""
    return _ctrl_c_once


@pytest.fixture
def ctrl_c_twice():
    """Press Ctrl-C twice on an agent loop, the second only after the loop handles the first."""
    return _ctrl_c_twice
