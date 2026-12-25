"""Target-parallel PCMCI execution across processes (#971).

Tigramite runs PC1 (``run_pc_stable``) and MCI (``run_mci``) on one process. Both steps are
independent per target variable once PC1's parent sets are joined. Splitting targets across
worker processes with ``link_assumptions`` produces bit-for-bit identical results faster.

Each target is its own task, and the parent process counts the finished ones on a labinacan
``Progress``. So a run that takes an hour says how far it is once a minute (#2662).
"""

from __future__ import annotations

import contextlib
import functools
import math
import multiprocessing
import os
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np
from labinacan.progress import Progress
from scipy.stats import norm, rankdata
from threadpoolctl import threadpool_limits
from tigramite.data_processing import DataFrame
from tigramite.independence_tests.parcorr import ParCorr
from tigramite.pcmci import PCMCI

PARALLEL_MIN = 8  # minimum series count before auto-spawning worker processes
# How PCMCI transforms each series' changes before ParCorr (#2990).
SCORES = ("none", "normal", "winsorized")
# The default transform: normal scores beat PCMCI as built at 5 of 5 build dates (#2990, #3059).
DEFAULT_SCORES = "normal"
# The variables that set the thread count of a BLAS or OpenMP library when it loads (#2720).
THREAD_VARIABLES = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")  # fmt: skip
Parents = dict[int, list[tuple[int, int]]]


def normal_scores(
    data: np.ndarray, missing: float = 1e30, *, winsorize: bool = False
) -> np.ndarray:
    """Map each column's observed values to standard normal quantiles (#2990).

    Plain scores map rank ``r`` of ``n`` values to ``Phi^-1(r / (n + 1))`` (Liu et al., 2009).
    With ``winsorize=True``, the probabilities clamp to ``[delta, 1 - delta]`` at equation 6's
    threshold. Missing values stay missing.

    Args:
        data: The values, one column per series, with ``missing`` for a missing value.
        missing: Sentinel value marking missing entries.
        winsorize: When True, clamp the tail probabilities at the nonparanormal threshold.

    Returns:
        The normal scores, with ``missing`` where ``data`` has it.
    """
    out = data.copy()
    for j in range(data.shape[1]):
        have = data[:, j] != missing
        n = int(have.sum())
        if n < 2:
            continue
        probs = rankdata(data[have, j]) / (n + 1)
        if winsorize:
            delta = 1.0 / (4.0 * n**0.25 * math.sqrt(math.pi * math.log(n)))
            probs = np.clip(probs, delta, 1.0 - delta)
        out[have, j] = norm.ppf(probs)
    return out


def _one_thread(initializer: Callable[..., object] | None, initargs: tuple[Any, ...]) -> None:
    """Limit this worker to one BLAS thread, then call the caller's initializer (#2720).

    Each worker runs one target chunk, and the pool has one worker for each core. With the
    library's default, each worker starts one BLAS thread for each core, and the threads
    compete for the cores. The worker loaded NumPy's BLAS before this function runs, so
    ``threadpool_limits`` sets the libraries that are loaded. The variables set the libraries
    that load later.

    Args:
        initializer: The caller's initializer, or None.
        initargs: The arguments of ``initializer``.
    """
    os.environ.update(dict.fromkeys(THREAD_VARIABLES, "1"))
    threadpool_limits(limits=1)
    if initializer is not None:
        initializer(*initargs)


def make_pool(count: int, initializer: Callable[..., object] | None = None,
              initargs: tuple[Any, ...] = ()) -> ProcessPoolExecutor:  # fmt: skip
    """Create a spawn-based process pool that cleans up all workers on exit (#971).

    Each worker uses one BLAS thread (:func:`_one_thread`, #2720).

    Args:
        count: Number of worker processes.
        initializer: A function that each worker calls once when it starts, or None. The
            Granger build uses it to give each worker the data one time (#1509).
        initargs: The arguments of ``initializer``.

    Returns:
        Configured ``ProcessPoolExecutor`` using the ``spawn`` start method.
    """
    spawn = multiprocessing.get_context("spawn")
    return ProcessPoolExecutor(max_workers=count, mp_context=spawn, initializer=_one_thread,
                               initargs=(initializer, initargs))  # fmt: skip


def workers(n: int, jobs: int | None) -> int:
    """Resolve the number of worker processes for ``n`` target series.

    Args:
        n: Number of series (targets), at least 1.
        jobs: Requested workers. None runs in-process below :data:`PARALLEL_MIN` and uses all
            available cores at or above it. Negative values use all available cores.

    Returns:
        Worker count in ``[1, n]``.

    Raises:
        ValueError: ``jobs`` is 0.
    """
    if jobs == 0:
        raise ValueError("jobs must not be 0")
    if jobs is None:
        if n < PARALLEL_MIN:
            return 1
        return min(os.cpu_count() or 1, n)
    if jobs < 0:
        return min(os.cpu_count() or 1, n)
    return min(jobs, n)


def _assumptions(
    n: int, targets: Sequence[int], lags: int
) -> dict[int, dict[tuple[int, int], str]]:
    """Build Tigramite ``link_assumptions`` testing only incoming lagged links to ``targets``.

    Args:
        n: Total number of variables.
        targets: Target column indices owned by this worker.
        lags: Maximum lag to test.

    Returns:
        Mapping from each variable index to its candidate incoming lagged links.
    """
    links: dict[int, dict[tuple[int, int], str]] = {j: {} for j in range(n)}
    incoming = {(i, -tau): "-?>" for i in range(n) for tau in range(1, lags + 1)}
    for target in targets:
        links[target] = incoming
    return links


def _pcmci(data: np.ndarray, names: Sequence[str], missing: float, level: float) -> PCMCI:
    """Construct a silent Tigramite ``PCMCI`` runner with analytic ``ParCorr``.

    Args:
        data: Observations array shaped ``(T, N)``.
        names: Variable names in column order.
        missing: Sentinel value marking missing entries.
        level: Confidence interval level for ``ParCorr``.

    Returns:
        Configured ``PCMCI`` instance.
    """
    frame = DataFrame(data, var_names=list(names), missing_flag=missing)
    test = ParCorr(significance="analytic", confidence="analytic", conf_lev=level)
    return PCMCI(dataframe=frame, cond_ind_test=test, verbosity=0)


def _pc1_chunk(
    data: np.ndarray,
    names: Sequence[str],
    lags: int,
    alpha: float,
    missing: float,
    level: float,
    targets: list[int],
) -> Parents:
    """Run Tigramite PC1 for one chunk of target columns.

    Args:
        data: Observations array shaped ``(T, N)``.
        names: Variable names in column order.
        lags: Maximum lag to test.
        alpha: PC1 significance threshold.
        missing: Missing value sentinel.
        level: Confidence interval level.
        targets: Target indices to evaluate.

    Returns:
        Parent lists keyed by each target in ``targets``.
    """
    run = _pcmci(data, names, missing, level)
    found = run.run_pc_stable(
        tau_min=1,
        tau_max=lags,
        pc_alpha=alpha,
        link_assumptions=_assumptions(len(names), targets, lags),
    )
    return {t: found[t] for t in targets}


def _mci_chunk(
    data: np.ndarray,
    names: Sequence[str],
    lags: int,
    parents: Parents,
    missing: float,
    level: float,
    targets: list[int],
    val_only: bool,
) -> tuple[list[int], dict[str, np.ndarray]]:
    """Run Tigramite MCI for one chunk of target columns given joined ``parents``.

    Args:
        data: Observations array shaped ``(T, N)``.
        names: Variable names in column order.
        lags: Maximum lag to test.
        parents: Joined PC1 parents for every variable.
        missing: Missing value sentinel.
        level: Confidence interval level.
        targets: Target indices to evaluate.
        val_only: When True, compute only ``val_matrix`` and skip p-values and intervals.

    Returns:
        Target list paired with the sliced result matrices for those targets.
    """
    run = _pcmci(data, names, missing, level)
    res = run.run_mci(
        tau_min=1,
        tau_max=lags,
        parents=parents,
        link_assumptions=_assumptions(len(names), targets, lags),
        val_only=val_only,
    )
    out = {"val_matrix": res["val_matrix"][:, targets, :]}
    if not val_only:
        out["p_matrix"] = res["p_matrix"][:, targets, :]
        out["conf_matrix"] = res["conf_matrix"][:, targets, :, :]
    return targets, out


def _assemble(
    n: int, lags: int, parts: Sequence[tuple[list[int], dict[str, np.ndarray]]], val_only: bool
) -> dict[str, np.ndarray]:
    """Combine per-target MCI slices into full ``(n, n, lags + 1)`` Tigramite matrices.

    Args:
        n: Number of variables.
        lags: Maximum lag.
        parts: ``(targets, slices)`` outputs from :func:`_mci_chunk`.
        val_only: Whether only ``val_matrix`` was computed.

    Returns:
        Result dictionary matching ``PCMCI.run_mci``.
    """
    val = np.zeros((n, n, lags + 1))
    out: dict[str, np.ndarray] = {"val_matrix": val}
    if not val_only:
        out["p_matrix"] = np.ones((n, n, lags + 1))
        out["conf_matrix"] = np.zeros((n, n, lags + 1, 2))
    for targets, sliced in parts:
        val[:, targets, :] = sliced["val_matrix"]
        if not val_only:
            out["p_matrix"][:, targets, :] = sliced["p_matrix"]
            out["conf_matrix"][:, targets, :, :] = sliced["conf_matrix"]
    return out


def _each(
    pool: ProcessPoolExecutor | None,
    what: str,
    task: Callable[..., Any],
    args: Sequence[tuple[Any, ...]],
) -> list[Any]:
    """Call ``task`` once for each target, and report the targets done (#2662).

    The results are read in target order, so the error of a failed run is always the error of
    its first failed target. The tasks that haven't started are then cancelled, so that they
    don't hold a pool that the caller uses again.

    Args:
        pool: The worker pool, or None to run in this process.
        what: What the progress line counts, for example "pcmci daily fit: PC1 targets".
        task: The function that tests one target.
        args: The arguments of ``task`` for each target.

    Returns:
        The result for each target, in the order of ``args``.
    """
    progress = Progress(what, len(args))
    out = []
    futures = [] if pool is None else [pool.submit(task, *a) for a in args]
    waits = [f.result for f in futures] or [functools.partial(task, *a) for a in args]
    try:
        for wait in waits:
            out.append(wait())
            progress.step()
    finally:
        for future in futures:
            future.cancel()
    return out


def run_mci(
    data: np.ndarray,
    names: Sequence[str],
    lags: int,
    *,
    parents: Parents | None = None,
    alpha: float,
    missing: float,
    level: float,
    jobs: int | None = None,
    val_only: bool = False,
    pool: ProcessPoolExecutor | None = None,
    scores: str = DEFAULT_SCORES,
    what: str = "pcmci",
) -> tuple[dict[str, np.ndarray], Parents]:
    """Run PCMCI (PC1 if needed, then MCI), split across targets when ``workers > 1`` (#971).

    Args:
        data: Observations array shaped ``(T, N)``.
        names: Variable names in column order.
        lags: Maximum lag to test.
        parents: Optional precomputed parents; None runs PC1 first.
        alpha: PC1 significance threshold.
        missing: Missing value sentinel.
        level: Confidence interval level.
        jobs: Worker count, or None for automatic selection (:func:`workers`).
        val_only: Skip p-values and confidence intervals (for sign-agreement stretches).
        pool: Optional reusable ``ProcessPoolExecutor``.
        scores: How to transform each column before ParCorr, one of :data:`SCORES` (#2990).
        what: The run's name in its progress lines (#2662).

    Returns:
        ``(mci_results, parents)`` identical to single-process Tigramite.

    Raises:
        ValueError: ``scores`` is not one of :data:`SCORES`.
    """
    if scores not in SCORES:
        raise ValueError(f"scores {scores!r} is not one of {', '.join(SCORES)}")
    if scores != "none":
        data = normal_scores(data, missing, winsorize=scores == "winsorized")
    n = len(names)
    count = workers(n, jobs)
    if count > 1 and pool is None:
        owned: contextlib.AbstractContextManager[ProcessPoolExecutor | None] = make_pool(count)
    else:  # reuse the caller's pool across fit and stretches, and spawn none for one worker
        owned = contextlib.nullcontext(pool if count > 1 else None)
    with owned as active:
        if parents is None:
            found = _each(active, f"{what}: PC1 targets", _pc1_chunk,
                          [(data, names, lags, alpha, missing, level, [t])
                           for t in range(n)])  # fmt: skip
            parents = {t: links for part in found for t, links in part.items()}
        parts = _each(active, f"{what}: MCI targets", _mci_chunk,
                      [(data, names, lags, parents, missing, level, [t], val_only)
                       for t in range(n)])  # fmt: skip
    return _assemble(n, lags, parts, val_only), parents
