"""The simulate step of an evaluation, kept so that a change to the judging rejudges it (#3196).

An evaluation has two phases. The simulate phase runs the strategy's or the portfolio's
policy, its benchmarks, its search, its oracle and its probes. The judge phase reads only
those runs: it computes the tax, the verdict, the harness's own checks and the metrics. This
module holds what the simulate phase gives (:class:`Simulated`) and keeps it in a local cache.

A cache file holds one bundle, for one unit and one as-of time. With the bundle it keeps a
SHA-256 for each package source file that the simulate phase used (:func:`used_sources`),
except the one that holds the version (:data:`VERSIONED`).
``scripts/rejudge.py`` reads a bundle only when each of those files is the same now. A change
to a judging module (:data:`JUDGING`) doesn't change those hashes, so the record is judged
again in milliseconds and not simulated again.

The cache is never committed, because an hourly run's fills are large. Machines share it through
the private Modal Volume (``phases.simulation_volume``, #3216). Pickle is its format, because a
run holds trades, dividends and marks keyed by tuples, and only this project writes the files.
"""

from __future__ import annotations

import ast
import gzip
import hashlib
import io
import pickle
import sys
from collections.abc import Iterator, Mapping, Sequence
from collections.abc import Set as AbstractSet
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from open_familyoffice.data.markets import Unpickler, moved_path
from open_familyoffice.evaluation import Check, Estimate
from open_familyoffice.runs import Run
from open_familyoffice.storage.files import digest, write_atomic

PACKAGE = Path(__file__).resolve().parents[1]  # only this package's files are hashed
SIMULATIONS = "simulations"  # the cache's folder, beside the backtests' store, never in git
# The judge phase's own modules. The import walk of :func:`source_hashes` doesn't follow
# them, so a change to them keeps the bundle. A function of one that the simulate phase runs
# is still hashed, so the key stays right if that happens (tests/test_simulated.py).
JUDGING = frozenset({"verdict", "harness_checks", "tax", "out_of_sample", "selection",
                     "overfitting"})  # fmt: skip
# The package's root file. It holds only a docstring and ``__version__``, which each release
# changes and no simulation reads, so it is never compared (#3738). tests/test_simulated.py
# fails when it holds anything else.
VERSIONED = "__init__.py"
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
        used: The source files whose functions ran in the simulate phase
            (:func:`used_sources`), or None when they couldn't be collected.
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
        sources: The SHA-256 of each package source file that the simulate phase used, by path.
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


@contextmanager
def used_sources() -> Iterator[set[str] | None]:
    """Collect the source file of each Python function that starts inside the block.

    Each function reports once, and then its event is turned off (``sys.monitoring.DISABLE``),
    so a run takes almost no more time.

    Yields:
        The set of files, filled as the block runs, or None when no monitoring tool is free.
        Then nothing may be cached, because the key would be incomplete.
    """
    tool = _free_tool()
    if tool is None:
        yield None
        return
    seen: set[str] = set()
    events = sys.monitoring.events

    # Coverage can't trace a monitoring callback; tests/test_simulated.py asserts on ``seen``.
    def started(code: Any, _offset: int) -> Any:  # pragma: no cover
        """Keep the function's file, and stop its event.

        Args:
            code: The function's code object.
            _offset: The instruction's offset, not read.

        Returns:
            ``sys.monitoring.DISABLE``.
        """
        seen.add(code.co_filename)
        return sys.monitoring.DISABLE

    sys.monitoring.use_tool_id(tool, TOOL_NAME)
    sys.monitoring.register_callback(tool, events.PY_START, started)
    sys.monitoring.set_events(tool, events.PY_START)
    sys.monitoring.restart_events()  # a function turned off in an earlier block reports again
    try:
        yield seen
    finally:
        sys.monitoring.set_events(tool, events.NO_EVENTS)
        sys.monitoring.register_callback(tool, events.PY_START, None)
        sys.monitoring.free_tool_id(tool)


def _module_file(name: str) -> Path | None:
    """The package file of a dotted module name, or None when it isn't in the package.

    Args:
        name: Such as ``open_familyoffice.harness`` or ``open_familyoffice.storage``.

    Returns:
        The module's file, or the package's ``__init__.py``.
    """
    parts = name.split(".")
    if parts[0] != PACKAGE.name:
        return None
    base = PACKAGE.joinpath(*parts[1:])
    for path in (base.with_suffix(".py"), base / "__init__.py"):
        if path.is_file():
            return path
    return None


def imported(path: Path) -> set[Path]:
    """The package files that one file imports, anywhere in it.

    Args:
        path: A package source file.

    Returns:
        Each imported module's file. For ``from open_familyoffice import a, b``, ``a`` and
        ``b`` count when they are modules.
    """
    out: set[Path] = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names = [node.module, *(f"{node.module}.{a.name}" for a in node.names)]
        else:
            continue
        out |= {f for n in names if (f := _module_file(n)) is not None}
    return out


def _judging(path: Path) -> bool:
    """Whether a package file is one of the judge phase's own modules (:data:`JUDGING`).

    Args:
        path: A package source file.

    Returns:
        True for a top-level module named in :data:`JUDGING`.
    """
    return path.parent == PACKAGE and path.stem in JUDGING


def source_hashes(used: set[str]) -> dict[str, str]:
    """The SHA-256 of each package file that the simulate phase used or that those import.

    The import step catches a constant that a used file reads from a module whose functions
    didn't run. It goes one level, and not into :data:`JUDGING`. :data:`VERSIONED` is left out.

    Args:
        used: The files that :func:`used_sources` collected.

    Returns:
        Each file's SHA-256, by its path in the package, sorted by path.
    """
    ran = {p for f in used if (p := Path(f).resolve()).is_relative_to(PACKAGE) and p.is_file()}
    near = {i for p in ran for i in imported(p) if not _judging(i)}
    return {str(p.relative_to(PACKAGE)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted((ran | near) - {PACKAGE / VERSIONED})}  # fmt: skip


def stale(sources: Mapping[str, str]) -> list[str]:
    """The hashed files that changed or went since the bundle was simulated.

    A bundle from before #3738 also holds the hash of :data:`VERSIONED`, which is ignored.

    Args:
        sources: The bundle's hashes (:attr:`Cached.sources`).

    Returns:
        Each such file's path in the package, sorted.
    """

    def now(name: str) -> str | None:
        """The file's SHA-256 now, or None when it is gone.

        Args:
            name: The file's path in the package.

        Returns:
            The hash, or None.
        """
        path = PACKAGE / moved_path(name)  # a bundle from before #2151 names the old path
        return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None

    return sorted(n for n, sha in sources.items() if n != VERSIONED and now(n) != sha)


def default_root() -> Path:
    """The cache's root: a folder beside the backtests' local store (``pullcache.CACHE``).

    Returns:
        ``<the store's parent>/simulations``.
    """
    from open_familyoffice.pullcache import CACHE  # a cycle through the strategies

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
    out = path(sim.kind, sim.unit, sim.at, root)
    write_atomic(out, gzip.compress(pickle.dumps(cached, protocol=pickle.HIGHEST_PROTOCOL)))
    sidecar(sim.kind, sim.unit, sim.at, root).unlink(missing_ok=True)  # no record made it yet
    return out


def load(kind: str, unit: str, at: datetime, root: Path | None = None) -> Cached | None:
    """Read one bundle from its cache file.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: The as-of time.
        root: The cache's root, or None for :func:`default_root`.

    Returns:
        The bundle and its key, or None when no file exists or it no longer unpickles,
        such as after a class it holds moved.
    """
    found = path(kind, unit, at, root)
    if not found.is_file():
        return None
    try:  # this project's own file (module docstring)
        cached: Cached = Unpickler(io.BytesIO(gzip.decompress(found.read_bytes()))).load()
    except (AttributeError, ImportError, EOFError, pickle.UnpicklingError, TypeError):
        return None
    return cached


def watched(used: AbstractSet[str] | None,
            more: AbstractSet[str] | None = frozenset()) -> frozenset[str] | None:  # fmt: skip
    """The files of one or two monitored blocks together, or None when either has none.

    Args:
        used: The first block's files (:func:`used_sources`).
        more: A second block's files, or the empty set when there was no second block.

    Returns:
        Their union.
    """
    return None if used is None or more is None else frozenset(used | more)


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
        The file, or None when nothing was cached: the files used are unknown, or the
        settings can't be kept or pickled, such as a cost model with a lambda. Then an older
        bundle at the same time is removed.
    """
    from open_familyoffice.data.markets.actions import basis  # a cycle through the harness

    used, where = simulated.used, (simulated.kind, simulated.unit, simulated.at, root)
    if used is not None and settings.feed is basis and settings.graphs is None:
        fingerprint, context = unit_keys(registry, simulated.kind, simulated.unit)
        cached = Cached(simulated, fingerprint, context, settings, source_hashes(set(used)))
        try:
            return save(cached, root)
        except (pickle.PicklingError, AttributeError, TypeError):  # a backtest never fails on it
            pass
    # An older bundle at this time didn't make the record that comes next, so it goes.
    path(*where).unlink(missing_ok=True)
    sidecar(*where).unlink(missing_ok=True)
    return None
