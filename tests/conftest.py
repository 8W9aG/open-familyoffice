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
from collections.abc import Mapping
from pathlib import Path

import pytest
import pytest_timeout
from load_clock import LoadClock, call_after, communicate, wait_until
from reads_guard import Guard

from open_familyoffice.data.filings import equity_totals
from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.fetchers import clear_xbrl
from open_familyoffice.site import literature, paper_index
from open_familyoffice.site_cache import memo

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


GUARD = Guard()
sys.addaudithook(GUARD.hook)


def _test_file(node) -> str:
    """The file of a test or of a module of tests, relative to the repository's root."""
    return os.path.relpath(node.path, ROOT)


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_make_collect_report(collector):
    """Note what a test file reads when pytest imports it, such as its parameters (#3131)."""
    if not isinstance(collector, pytest.Module):
        return (yield)
    GUARD.start(_test_file(collector))
    try:
        return (yield)
    finally:
        GUARD.current = None


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_protocol(item):
    """Note what a test and its fixtures read (#3131)."""
    GUARD.start(_test_file(item))
    try:
        return (yield)
    finally:
        GUARD.current = None


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    """Fail a test whose file reads a tracked file that it doesn't declare (#3131)."""
    result = yield
    GUARD.check(_test_file(item))
    return result


def pytest_timeout_set_timer(item, settings):
    """Count the time limit of ``item`` on a clock that slows with the machine's load (#3892).

    This takes the place of pytest-timeout's own timer, for the ``timeout`` setting and for each
    ``timeout`` marker. At the limit, pytest-timeout still dumps every thread's stack and ends
    the process. Its own hook cancels the timer through ``item.cancel_timeout``.
    """
    item.cancel_timeout = call_after(
        settings.timeout,
        lambda: pytest_timeout.timeout_timer(item, settings),
        f"time limit of {item.nodeid}",
    )
    return True


@pytest.fixture(autouse=True, scope="module")
def _new_memo_versions():
    """Each test file reads the memoed code's version itself (#3131).

    The memo keeps a version for the whole process. Without this, only the first test file that
    asks for one reads the source, so the order of the files decides what the guard sees.
    """
    for kept in memo._MEMOS:
        kept._version = None


@pytest.fixture(autouse=True, scope="module")
def _new_equity_totals():
    """Each test file reads the list of false equity lines itself (#5138).

    The process keeps the list. Without this, only the first test file that needs it reads the
    file, so the order of the files decides what the guard sees.
    """
    equity_totals.listed.cache_clear()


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
    from open_familyoffice.store import volume_seed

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


# The keys that the fetchers read, and the contacts for EDGAR and Squiggle.
API_KEYS = (*web.KEYS, "SEC_USER_AGENT", "SQUIGGLE_USER_AGENT")


@pytest.fixture(autouse=True)
def _no_api_keys(monkeypatch):
    """No test sees this machine's API keys, so none can reach a live API with them (#1420).

    A test that wants a key sets a fake one with ``monkeypatch.setenv``.
    """
    for key in API_KEYS:
        monkeypatch.delenv(key, raising=False)


# The longest that one run of scripts/agent_loop.sh may take in a test, on a LoadClock. A loop
# with a fake run takes about 2 s on an idle machine. A test that runs the loop more than once
# sets its pytest timeout from this (#2367).
LOOP_SECONDS = 120


def loop_env(cwd: Path | str | None, env: Mapping[str, str] | None = None) -> dict[str, str]:
    """``env`` for a loop that starts in ``cwd``, where git looks for a repository in ``cwd`` only.

    With no ``cwd`` or no ``env``, it takes this process's. Without this limit, git also looks
    in each parent folder. When pytest's temporary folder is inside a checkout, a test's loop
    then finds the real repository, and resets a real worktree (#5024).
    """
    parent = Path(cwd or Path.cwd()).absolute().parent
    return {**(os.environ if env is None else env), "GIT_CEILING_DIRECTORIES": str(parent)}


def run_loop(
    args: list[str],
    *,
    cwd: Path | str | None = None,
    env: Mapping[str, str] | None = None,
    **kwargs,
) -> subprocess.CompletedProcess[str]:
    """Run scripts/agent_loop.sh with ``args``, and return its result with text output.

    The loop gets ``env`` through :func:`loop_env`, so it finds no repository above ``cwd``.
    The other ``kwargs`` go to :class:`subprocess.Popen`. A loop that runs for more than
    :data:`LOOP_SECONDS` fails the test. The failure gives the stderr that the loop wrote
    until then, so it shows where the loop was (#2367).
    """
    with subprocess.Popen(
        args, cwd=cwd, env=loop_env(cwd, env),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **kwargs,
    ) as proc:  # fmt: skip
        try:
            out, err = communicate(proc, LOOP_SECONDS)
        except subprocess.TimeoutExpired as late:
            proc.kill()
            # On a timeout, subprocess gives the output read so far as bytes, even with text=True.
            err = late.stderr
            if isinstance(err, bytes):
                err = err.decode(errors="replace")
            pytest.fail(f"the loop ran for more than {LOOP_SECONDS} s. Its stderr: {err!r}")
    return subprocess.CompletedProcess(args, proc.returncode, out, err)


# The line that scripts/agent_loop.sh writes to stderr when its trap handles the first Ctrl-C.
FIRST_CTRL_C_HANDLED = "stopping after run"


# macOS's /bin/bash 3.2 sometimes loses a SIGINT: its trap never runs (#2333). A person then
# presses Ctrl-C again, so the helpers below press again too, after these many seconds. The
# first press waits longer, because a loop that handled it but is slow to say so would take a
# second press as "stop now". Both count on a LoadClock, as do the limits of the helpers (#3892).
FIRST_PRESS_AGAIN = 5.0
SECOND_PRESS_AGAIN = 2.0


def _ctrl_c_once(proc: subprocess.Popen, seconds: float = 60) -> str:
    """Press Ctrl-C on the loop ``proc`` until it writes ``FIRST_CTRL_C_HANDLED`` to stderr.

    The press is sent again each ``FIRST_PRESS_AGAIN`` seconds with no line, because bash 3.2
    can lose one (#2333). ``proc`` must have ``stderr=subprocess.PIPE``. Returns the stderr
    read here: ``communicate`` gives only the rest. Raises ``AssertionError`` if the loop
    closes stderr first, or if the line does not come within ``seconds``.
    """
    fd = proc.stderr.fileno()
    read = b""
    clock, press_at = LoadClock(), 0.0
    while FIRST_CTRL_C_HANDLED.encode() not in read:
        now = clock.seconds()
        if now >= seconds:
            raise AssertionError(f"the loop never handled the first Ctrl-C: {read.decode()!r}")
        if now >= press_at:  # the first press, or no line since the last one
            proc.send_signal(signal.SIGINT)
            press_at = now + FIRST_PRESS_AGAIN
        ready, _, _ = select.select([fd], [], [], 0.05)
        if ready:
            chunk = os.read(fd, 4096)
            if not chunk:
                raise AssertionError(f"the loop ended before it handled Ctrl-C: {read.decode()!r}")
            read += chunk
    return read.decode()


def _ctrl_c_twice(proc: subprocess.Popen, seconds: float = 60, stop: float = 60) -> str:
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
    clock = LoadClock()
    while clock.seconds() < stop:
        proc.send_signal(signal.SIGINT)
        if wait_until(lambda: proc.poll() is not None, SECOND_PRESS_AGAIN):
            return read
    raise AssertionError(f"the loop did not stop after Ctrl-C twice: {read!r}")


@pytest.fixture
def ctrl_c_once():
    """Press Ctrl-C on an agent loop until it says it will stop after the current run."""
    return _ctrl_c_once


@pytest.fixture
def ctrl_c_twice():
    """Press Ctrl-C twice on an agent loop, the second only after the loop handles the first."""
    return _ctrl_c_twice
