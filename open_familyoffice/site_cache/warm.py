"""Parallel warming of the site build's Monte Carlo and tearsheet caches (#5013).

A cold site build computes the circular-block-bootstrap bands (:mod:`charts.monte_carlo`)
and the tearsheet parts (:func:`site.tearsheet.part`) for every unit. Running them one
after another takes most of a cold build. This module streams the units and finds entries
missing from the active caches. It computes them in worker processes with a bounded
in-flight window so peak memory stays small.
"""

from __future__ import annotations

import itertools
import multiprocessing
import os
import pickle
from collections.abc import Iterator
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from labinacan.progress import Progress
from threadpoolctl import threadpool_limits

from open_familyoffice import backtests as recorded
from open_familyoffice.charts import monte_carlo
from open_familyoffice.evaluation.stats.bootstrap import monte_carlo as run_monte_carlo
from open_familyoffice.phases import judged, portfolio_backtests
from open_familyoffice.portfolios import weight
from open_familyoffice.site import tearsheet
from open_familyoffice.site_cache import memo as site_memo
from open_familyoffice.store.store import Store

MIN_MISSES = 4  # fewest cache misses before spawning worker processes
KINDS = ("strategies", "portfolios")
THREAD_VARIABLES = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
_Result = tuple[str, bytes] | None


@dataclass(frozen=True)
class _Task:
    """One unit's missing cache entries to compute in a worker process."""

    part: tuple[str, tuple[Any, ...]] | None
    mc: tuple[Path, tuple[float, ...], tuple[float, ...]] | None


def _limit_threads() -> None:
    """Limit each worker process to one BLAS thread so workers don't compete for cores."""
    os.environ.update(dict.fromkeys(THREAD_VARIABLES, "1"))
    threadpool_limits(limits=1)


def _compute(task: _Task) -> _Result:
    """Compute one unit's missing Monte Carlo and tearsheet cache entries in a worker.

    Args:
        task: The missing cache inputs for one unit.

    Returns:
        ``(part_key, pickled_part)`` when ``part`` was computed, else None.
    """
    if task.mc is not None:
        mc_path, returns, benchmark = task.mc
        monte_carlo.write_cache(mc_path, run_monte_carlo(returns, benchmark))
    if task.part is not None:
        part_key, part_args = task.part
        part_fn: Any = tearsheet.part
        built = part_fn.__wrapped__(*part_args)
        # Any pickle protocol gives back the same value.
        return part_key, pickle.dumps(built, protocol=5)  # pragma: no mutate
    return None


def _weights(kind: str, unit: Any) -> dict[str, float | None] | None:
    """A portfolio's fixed member weights, matching :func:`site._tearsheet`.

    Args:
        kind: The unit's kind.
        unit: The strategy or portfolio.

    Returns:
        Member weights by strategy id for a portfolio, or None for a strategy.
    """
    if kind != "portfolios":
        return None
    fixed = getattr(unit, "weighting", None) in (None, "equal")
    return {h.strategy: weight(unit, h) if fixed else None for h in unit.holdings}


def _part_args(
    record: Any, kept: Any, weights: dict[str, float | None] | None
) -> tuple[Any, ...] | None:
    """The arguments that :func:`tearsheet.part` takes for one unit, or None when too short.

    Args:
        record: The store's evaluation when it counts, or None.
        kept: The recorded backtest, or None.
        weights: Fixed portfolio member weights, or None.

    Returns:
        The positional argument tuple for :func:`tearsheet.part`, or None.
    """
    if record is not None and len(record.series) >= tearsheet.MIN_RETURNS:
        # Match tearsheet.backtest's member-share extraction from record.metrics.
        named = {sid: f"contribution {sid} return" for sid in record.members}
        shares = {sid: record.metrics[k].value for sid, k in named.items() if k in record.metrics}
        return (
            tearsheet.BACKTEST_TITLE,
            record.series,
            (),
            record.bills,
            record.members,
            weights,
            record.weights,
            shares,
            record.trades,
        )
    if kept is not None and len(kept.series) >= tearsheet.MIN_RETURNS:
        return (
            tearsheet.RECORDED_TITLE,
            kept.series,
            (),
            kept.bills,
            kept.members,
            weights,
            kept.weights,
            kept.contributions,
            kept.trades,
        )
    return None


def _task_for(
    kind: str,
    unit: Any,
    store_obj: Store | None,
    folder: Path,
    registry: Any,
    mc_dir: Path | None,
    memo_on: bool,
    seen_parts: set[str],
    seen_mc: set[Path],
) -> _Task | None:
    """Inspect one unit and return its missing cache work, or None when all caches hit.

    Args:
        kind: The unit's kind (``"strategies"`` or ``"portfolios"``).
        unit: The strategy or portfolio.
        store_obj: Opened store, or None.
        folder: Recorded backtests folder.
        registry: The loaded registry.
        mc_dir: Active Monte Carlo disk cache folder, or None.
        memo_on: Whether the site disk memo is active.
        seen_parts: Part cache keys already queued in this pass.
        seen_mc: Monte Carlo cache paths already queued in this pass.

    Returns:
        A :class:`_Task` for the missing entries, or None when nothing needs computing.
    """
    kept = (
        recorded.load(unit, folder)
        if kind == "strategies"
        else portfolio_backtests.load_portfolio(
            unit, registry, folder / recorded.PORTFOLIO_BACKTESTS.name
        )
    )
    raw = None
    if store_obj is not None:
        records = store_obj.evaluations(kind, unit.id)
        raw = records[-1] if records else None
    record = judged.choose(raw, kept, registry, unit).record
    # Deduplicate identical series across units so workers never compute the same key twice.
    part_job: tuple[str, tuple[Any, ...]] | None = None
    if memo_on:
        candidate = _part_args(record, kept, _weights(kind, unit))
        if candidate is not None:
            found = site_memo.key(candidate, {})
            if found not in seen_parts and not site_memo.has(tearsheet.part, found):
                seen_parts.add(found)
                part_job = (found, candidate)
    mc_job: tuple[Path, tuple[float, ...], tuple[float, ...]] | None = None
    if mc_dir is not None:
        series = monte_carlo.active_series(record, kept)
        if series is not None:
            rets = tuple(float(row[1]) for row in series)
            bench = tuple(float(row[2]) for row in series)
            path = monte_carlo.cache_path(rets, bench, mc_dir)
            if path not in seen_mc and not path.is_file():
                seen_mc.add(path)
                mc_job = (path, rets, bench)
    if part_job is None and mc_job is None:
        return None
    return _Task(part_job, mc_job)


def _drain(futures: set[Future[_Result]], progress: Progress) -> int:
    """Wait for at least one worker future to finish and store its memo result.

    Args:
        futures: In-flight worker futures, modified in place.
        progress: Progress reporter stepped once per finished future.

    Returns:
        Number of futures completed.
    """
    # FIRST_COMPLETED overlaps draining with new submissions without changing results.
    done, _ = wait(futures, return_when=FIRST_COMPLETED)  # pragma: no mutate, equivalent
    futures.difference_update(done)
    for future in done:
        result = future.result()
        if result is not None:
            site_memo.put(tearsheet.part, result[0], result[1])
        progress.step()
    return len(done)


def _iter_tasks(
    registry: Any,
    store: Path | None,
    folder: Path,
    mc_dir: Path | None,
    memo_on: bool,
    progress: Progress,
) -> Iterator[_Task]:
    """Yield missing cache tasks across strategies and portfolios, stepping hits on ``progress``.

    Args:
        registry: The loaded unit registry.
        store: The store folder, or None.
        folder: Recorded backtests folder.
        mc_dir: Active Monte Carlo disk cache folder, or None.
        memo_on: Whether the site disk memo is active.
        progress: Progress reporter stepped immediately for units that hit every cache.

    Yields:
        One :class:`_Task` per unit with at least one cache miss.
    """
    store_obj = Store(store) if store is not None else None
    seen_parts: set[str] = set()
    seen_mc: set[Path] = set()
    for kind in KINDS:
        for unit in getattr(registry, kind).values():
            task = _task_for(
                kind, unit, store_obj, folder, registry, mc_dir, memo_on, seen_parts, seen_mc
            )
            if task is None:
                progress.step()
            else:
                yield task


def warm(
    registry: Any,
    store: Path | None,
    folder: Path,
    *,
    workers: int | None = None,
    min_misses: int = MIN_MISSES,
) -> int:
    """Compute cold Monte Carlo and tearsheet cache misses in parallel (#5013).

    Streams strategies and portfolios with at most ``2 * workers`` tasks in flight so peak
    memory stays bounded. Spawns no worker pool when caches are inactive, ``workers <= 1``,
    or fewer than ``min_misses`` units miss the cache.

    Args:
        registry: The loaded unit registry.
        store: The store folder, or None.
        folder: The folder of the recorded backtests.
        workers: Worker process count, or None for ``os.cpu_count() or 1``.
        min_misses: Minimum cache misses before starting a worker pool.

    Returns:
        The number of units warmed in worker processes.
    """
    mc_dir = monte_carlo.active_cache()
    memo_on = site_memo.active_folder() is not None
    count = (os.cpu_count() or 1) if workers is None else workers
    if (mc_dir is None and not memo_on) or count <= 1:
        return 0
    total = sum(len(getattr(registry, kind)) for kind in KINDS)
    progress = Progress("unit caches checked", total)  # pragma: no mutate, equivalent: label
    tasks = _iter_tasks(registry, store, folder, mc_dir, memo_on, progress)
    queued: list[_Task] = []
    for task in tasks:
        queued.append(task)
        if len(queued) >= min_misses:
            break
    if len(queued) < min_misses:
        return 0
    limit = count * 2  # pragma: no mutate, equivalent: bounds only in-flight memory
    warmed = 0
    ctx = multiprocessing.get_context("spawn")  # pragma: no mutate, equivalent: macOS default
    with ProcessPoolExecutor(max_workers=count, mp_context=ctx, initializer=_limit_threads) as pool:
        pending: set[Future[_Result]] = set()
        for task in itertools.chain(queued, tasks):
            pending.add(pool.submit(_compute, task))
            while len(pending) >= limit:  # pragma: no mutate, equivalent: bounds in-flight memory
                warmed += _drain(pending, progress)
        while pending:
            warmed += _drain(pending, progress)
    if memo_on:
        site_memo.flush()
    return warmed
