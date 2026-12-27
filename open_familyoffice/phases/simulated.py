"""The simulate step of an evaluation, kept so that a change to the judging rejudges it (#3196).

An evaluation has two phases. The simulate phase runs the strategy's or the portfolio's
policy, its benchmarks, its search, its oracle and its probes. The judge phase reads only
those runs: it computes the tax, the verdict, the harness's own checks and the metrics. This
module holds what the simulate phase gives (:class:`Simulated`) and keeps it in a local cache.

A cache file holds one bundle, for one unit and one as-of time. With the bundle it keeps a
SHA-256 for each package definition that the simulate phase used (``phases.source_keys``).
``scripts/rejudge.py`` reads a bundle only when each of those is the same now. A change to a
judging module (``source_keys.JUDGING``) doesn't change those hashes, so the record is judged
again in milliseconds and not simulated again.

The cache is never committed, because an hourly run's fills are large. Machines share it through
the private Modal Volume (``phases.simulation_volume``, #3216). Pickle is its format, because a
run holds trades, dividends and marks keyed by tuples, and only this project writes the files.
"""

from __future__ import annotations

import atexit
import gzip
import io
import pickle
import sys
import zlib
from collections.abc import Iterator, Mapping, Sequence
from collections.abc import Set as AbstractSet
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.data.moved import Unpickler
from open_familyoffice.evaluation.evaluation import Check, Estimate
from open_familyoffice.evaluation.runs import Run
from open_familyoffice.phases.source_keys import MARK, source_hashes, stale
from open_familyoffice.storage.files import digest, write_atomic

SIMULATIONS = "simulations"  # the cache's folder, beside the backtests' store, never in git
NAMED = 5  # the most changed definitions that a refusal names
TOOL_NAME = "open-familyoffice simulation"  # its name in sys.monitoring


class Unsimulated(LookupError):
    """The judge phase needs a run that the bundle doesn't hold, so only a full rerun can judge."""


@dataclass(frozen=True)
class Rerun:
    """One suspect-bar rerun's simulation (``storage.suspect_bars``, #3051).

    Attributes:
        replaced: The futures bars that it flattened.
        run: The strategy's run on the flattened bars.
        benchmarks: Its benchmark runs on the same market.
    """

    replaced: int
    run: Run
    benchmarks: Sequence[Run]


@dataclass(frozen=True)
class Suspect:
    """The suspect-bar diagnostic's simulate phase, for a strategy that trades futures.

    Attributes:
        futures: The futures tickers that it trades.
        flagged: The flagged bars over all of them. With 0, no rerun is needed.
        reruns: Mode (a), every flagged bar flattened, then mode (b), only the bars that no
            peer confirms. Empty until a verdict of "paper trade" asks for them.
    """

    futures: tuple[str, ...]
    flagged: int
    reruns: tuple[Rerun, ...] = ()


@dataclass(frozen=True)
class Simulated:  # the attributes are the simulate phase's outputs, one by one
    """Everything that an evaluation computes by running a policy or reading records.

    Attributes:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: When the evaluation is made.
        run: The unit's run.
        benchmarks: Its benchmark runs, the primary first, with their ``check`` when they
            are ``one_over_n.BenchmarkRuns``.
        oracle_ok: Whether the run caught the planted look-ahead oracle.
        survivor: The survivorship check (``survivorship.of``).
        reports: The metrics that need no judging: stress, betas, factors, fragility, 1/N,
            the search's placebo, a portfolio's contributions and capital use.
        excess_over: The runs that a metric reads as the unit's excess over them after tax,
            by the metric's name. The judge phase computes them, because tax is judging.
        competitor: The competitor's ticker for the non-gating check (#961), or None.
        head_checks: The checks before the competitor's check (the benchmark's own).
        checks: The checks after it that need no judging, in the harness's order.
        edge_checks: The graph edges' checks (``edges.check``), last in the record.
        search: The search family's other trials and variance (``searched``), or None.
        suspect: The suspect-bar diagnostic, or None for a unit that trades no future.
        members: A portfolio's holdings' returns alone, by id.
        exposure: A portfolio's holdings' gross exposure alone in each period, by id (#3199).
        weights: A portfolio's holdings' mean weights, by id.
        used: The functions that ran in the simulate phase (:func:`used_sources`), or None
            when they couldn't be collected.
    """

    kind: str
    unit: str
    at: datetime
    run: Run
    benchmarks: Sequence[Run]
    oracle_ok: bool
    survivor: Check
    reports: Mapping[str, Estimate] = field(default_factory=dict)
    excess_over: Mapping[str, Run] = field(default_factory=dict)
    competitor: str | None = None
    head_checks: tuple[Check, ...] = ()
    checks: tuple[Check, ...] = ()
    edge_checks: tuple[Check, ...] = ()
    search: tuple[list[list[float]], float] | None = None
    suspect: Suspect | None = None
    members: Mapping[str, tuple[float, ...]] = field(default_factory=dict)
    exposure: Mapping[str, tuple[float, ...]] = field(default_factory=dict)
    weights: Mapping[str, float] = field(default_factory=dict)
    used: frozenset[str] | None = None


@dataclass(frozen=True)
class Cached:
    """A bundle with what it was simulated from, as one cache file holds them.

    Attributes:
        simulated: The bundle.
        fingerprint: The unit's spec fingerprint (``backtests.fingerprint``).
        context: The cost context without the protocol (``backtests.cost_context``).
        settings: The evaluation's settings (``harness.Settings``).
        sources: The SHA-256 of the source that the simulate phase used (``source_hashes``).
    """

    simulated: Simulated
    fingerprint: str
    context: str
    settings: Any
    sources: Mapping[str, str]


def _free_tool() -> int | None:
    """A free ``sys.monitoring`` tool id, from the last one down.

    Returns:
        The id, or None when every id is in use, such as under several profilers.
    """
    for tool in range(5, 0, -1):  # 0 is the debugger's; coverage takes 1, profilers 2
        if sys.monitoring.get_tool(tool) is None:
            return tool
    return None


# Coverage can't trace a monitoring callback, and tests/test_simulated.py asserts on what it
# keeps. It runs as any function of the process starts, so a mutant of it breaks mutmut itself.
# For the same reason, it calls no function of the package.
def _started(code: Any, _offset: int) -> Any:  # pragma: no cover, no mutate block
    """Keep a function that starts, and stop its event.

    Args:
        code: The function's code object.
        _offset: The instruction's offset, not read.

    Returns:
        ``sys.monitoring.DISABLE``, so each function reports once and a run stays fast.
    """
    name = f"{code.co_filename}{MARK}{code.co_qualname}"
    for kept in (_STARTED, *_BLOCKS):
        kept.add(name)
    return sys.monitoring.DISABLE


def _watch() -> bool:
    """Start to collect each function that starts in this process, until it ends (#4233).

    Returns:
        False when no monitoring tool is free. Then nothing is collected.
    """
    tool = _free_tool()
    if tool is None:
        return False
    events = sys.monitoring.events
    sys.monitoring.use_tool_id(tool, TOOL_NAME)
    sys.monitoring.register_callback(tool, events.PY_START, _started)
    sys.monitoring.set_events(tool, events.PY_START)
    # The interpreter clears this module as it ends, and still starts functions after that.
    atexit.register(sys.monitoring.set_events, tool, events.NO_EVENTS)
    return True


_STARTED: set[str] = set()  # each function that started since this module's import
_BLOCKS: list[set[str]] = []  # the same for each open block of used_sources
WATCHING = _watch()  # from the import on, so that the code that prepares a run is known too


@contextmanager
def used_sources() -> Iterator[set[str] | None]:
    """Collect each Python function that starts inside the block, with its source file.

    Yields:
        The functions, each as ``<file>::<qualified name>``, in a set that fills as the block runs.
        None when the process isn't watched (:func:`_watch`). Then nothing may be cached,
        because the key would be incomplete.
    """
    if not WATCHING:
        yield None
        return
    seen: set[str] = set()
    _BLOCKS.append(seen)
    sys.monitoring.restart_events()  # a function that started before reports again
    try:
        yield seen
    finally:
        _BLOCKS.pop()


def default_root() -> Path:
    """The cache's root: a folder beside the backtests' local store (``pullcache.CACHE``).

    Returns:
        ``<the store's parent>/simulations``.
    """
    from open_familyoffice.store.pullcache import CACHE  # a cycle through the strategies

    return CACHE.parent / SIMULATIONS


def path(kind: str, unit: str, at: datetime, root: Path | None = None) -> Path:
    """The cache file of one unit's bundle at one as-of time.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: The as-of time.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        ``<root>/<kind>/<unit>/<at>.pkl.gz``, with the time's colons made safe.
    """
    return (root or default_root()) / kind / unit / f"{at.isoformat().replace(':', '-')}.pkl.gz"


def sidecar(kind: str, unit: str, at: datetime, root: Path | None = None) -> Path:
    """The file beside a cache file with the SHA-256 of each record made from it, one a line.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: The as-of time.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        ``<at>.record`` beside ``<at>.pkl.gz``.
    """
    found = path(kind, unit, at, root)
    return found.with_name(found.name.removesuffix(".pkl.gz") + ".record")


def checksum(kind: str, unit: str, at: datetime, root: Path | None = None) -> Path:
    """The file beside a cache file with the SHA-256 of its bytes, to find damage (#4372).

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: The as-of time.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        ``<at>.sha256``. A bundle from before #4372 has none.
    """
    return sidecar(kind, unit, at, root).with_suffix(".sha256")


def write_bundle(kind: str, unit: str, at: datetime, data: bytes, root: Path | None = None) -> Path:
    """Write a cache file and its checksum, bound to no record yet.

    The old checksum goes first, so a write that stops half way never leaves a wrong one.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: The as-of time.
        data: The file's bytes.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        The cache file.
    """
    out, total = path(kind, unit, at, root), checksum(kind, unit, at, root)
    total.unlink(missing_ok=True)
    sidecar(kind, unit, at, root).unlink(missing_ok=True)  # it named the old bundle's records
    write_atomic(out, data)
    write_atomic(total, digest(data))
    return out


def bind(kind: str, unit: str, at: datetime, text: str, root: Path | None = None) -> bool:
    """Add a record to those that a cached bundle made, so that a rejudge can read it.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: The as-of time.
        text: The record's text, as written to ``backtests/``.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        Whether a bundle was there to bind.
    """
    if not path(kind, unit, at, root).is_file():
        return False
    if not bound(kind, unit, at, text, root):  # main's record stays bound beside a branch's
        with sidecar(kind, unit, at, root).open("a") as f:
            f.write(f"\n{digest(text)}")
    return True


def bound(kind: str, unit: str, at: datetime, text: str, root: Path | None = None) -> bool:
    """Whether a record is one that the cached bundle made (:func:`bind`).

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: The as-of time.
        text: The record's text.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        True when a bound SHA-256 is the record's.
    """
    return (f := sidecar(kind, unit, at, root)).is_file() and digest(text) in f.read_text().split()


def save(cached: Cached, root: Path | None = None) -> Path:
    """Write one bundle to its cache file, through a temporary file, bound to no record yet.

    Args:
        cached: The bundle and its key.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        The file.
    """
    sim = cached.simulated
    data = gzip.compress(pickle.dumps(cached, protocol=pickle.HIGHEST_PROTOCOL))
    return write_bundle(sim.kind, sim.unit, sim.at, data, root)


def load(kind: str, unit: str, at: datetime, root: Path | None = None) -> Cached | None:
    """Read one bundle from its cache file.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: The as-of time.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        The bundle and its key, or None when no file exists, or it is damaged, names what
        no bundle needs, holds another object, or no longer unpickles after a class moved.
    """
    found = path(kind, unit, at, root)
    if not found.is_file():
        return None
    try:  # the unpickler refuses a name that no bundle needs (#3846)
        cached = Unpickler(io.BytesIO(gzip.decompress(found.read_bytes()))).load()
    except (AttributeError, ImportError, EOFError, pickle.UnpicklingError, TypeError,
            OSError, zlib.error, ValueError, LookupError, OverflowError,
            MemoryError):  # fmt: skip
        return None
    return cached if isinstance(cached, Cached) else None


def watched(used: AbstractSet[str] | None,
            more: AbstractSet[str] | None = frozenset()) -> frozenset[str] | None:  # fmt: skip
    """The functions of one or two monitored blocks together, or None when either has none.

    Args:
        used: The first block's functions (:func:`used_sources`).
        more: A second block's functions, or the empty set when there was no second block.

    Returns:
        Their union.
    """
    return None if used is None or more is None else frozenset(used | more)


def traded(simulated: Simulated) -> frozenset[str]:
    """The assets that the judge phase can tax: each one that a run of the bundle traded.

    The tax reads a run's marks (``offshore_funds.marks``) only for these. So only their
    entries in the table of funds can change a record (#4297).

    Args:
        simulated: The bundle.

    Returns:
        The assets of the unit's run, its benchmarks, the runs that a metric is an excess
        over, and the suspect-bar reruns.
    """
    runs = [simulated.run, *simulated.benchmarks, *simulated.excess_over.values()]
    for rerun in simulated.suspect.reruns if simulated.suspect else ():
        runs += [rerun.run, *rerun.benchmarks]
    return frozenset(t.asset for run in runs for t in run.taxed)


def unit_keys(registry: Any, kind: str, unit: str) -> tuple[str, str]:
    """A unit's spec fingerprint and its cost context without the protocol.

    The cost context is ``backtests.context_fingerprint`` at protocol 1. Every unit hashes
    the same version there, so a protocol bump keeps the key. A change to a spread, a
    contract or an hourly source changes it.

    Args:
        registry: The registry (``units.Registry``).
        kind: "strategies" or "portfolios".
        unit: The unit's id.

    Returns:
        The fingerprint and the context. A portfolio's context covers each held strategy
        (``portfolio_backtests.portfolio_context``).
    """
    # Imported here: a cycle through the harness.
    from open_familyoffice.backtests import context_fingerprint, fingerprint
    from open_familyoffice.phases.portfolio_backtests import (
        portfolio_context,
        portfolio_fingerprint,
    )

    if kind == "strategies":
        strategy = registry.strategies[unit]
        return fingerprint(strategy), context_fingerprint(registry, strategy, 1)
    portfolio = registry.portfolios[unit]
    return portfolio_fingerprint(registry, portfolio), portfolio_context(registry, portfolio)


def refusal(cached: Cached, registry: Any, kind: str, unit: str) -> str:
    """Why a cached simulation can't judge the unit now, or empty when it can.

    Args:
        cached: The cache file's content.
        registry: The registry.
        kind: "strategies" or "portfolios".
        unit: The unit's id.

    Returns:
        The reason, or "".
    """
    fingerprint, context = unit_keys(registry, kind, unit)
    if cached.fingerprint != fingerprint:
        return "its spec changed since the simulation"
    if cached.context != context:
        return "its cost context changed since the simulation"
    if changed := stale(cached.sources):
        more = f" and {len(changed) - NAMED} more" if len(changed) > NAMED else ""
        return f"simulation code changed: {', '.join(changed[:NAMED])}{more}"
    return ""


def keep(simulated: Simulated, registry: Any, settings: Any,
         root: Path | None = None) -> Path | None:  # fmt: skip
    """Cache a bundle, when its key is complete.

    Args:
        simulated: The bundle.
        registry: The registry, for the unit's keys (:func:`unit_keys`).
        settings: The evaluation's settings. A custom feed or a graph reader can't be
            pickled or compared, so a bundle made with one is not cached.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        The file, or None when nothing was cached: the functions used are unknown, or the
        settings can't be kept or pickled, such as a cost model with a lambda. Then an older
        bundle at the same time is removed.
    """
    from open_familyoffice.data.markets.actions import basis  # a cycle through the harness

    used, where = simulated.used, (simulated.kind, simulated.unit, simulated.at, root)
    if used is not None and settings.feed is basis and settings.graphs is None:
        fingerprint, context = unit_keys(registry, simulated.kind, simulated.unit)
        sources = source_hashes(used, _STARTED, traded(simulated))
        cached = Cached(simulated, fingerprint, context, settings, sources)
        try:
            return save(cached, root)
        except (pickle.PicklingError, AttributeError, TypeError):  # a backtest never fails on it
            pass
    # An older bundle at this time didn't make the record that comes next, so it goes.
    path(*where).unlink(missing_ok=True)
    sidecar(*where).unlink(missing_ok=True)
    checksum(*where).unlink(missing_ok=True)
    return None
