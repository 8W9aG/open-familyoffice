"""Run backtests in worker processes, for ``--jobs`` (#3198).

``scripts/backtest.py`` and ``scripts/backtest_portfolios.py`` once ran one unit at a time,
because their shared cache had no locks. The cache now locks each series
(``pullcache.pull_through``). So :func:`run_tasks` runs the units in a pool of processes, and
labinacan's ``Progress`` counts the finished units (#1120).

A strategy's family statistics read the records of the other members of its family
(``backtests.recorded_family``). So :func:`groups` puts each family in one task, in the order
of the command line. Then the records are the same as in a run one at a time.
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Iterator, Mapping, Sequence
from concurrent.futures import as_completed
from typing import Any

from labinacan.progress import Progress


def groups(families: Mapping[str, str | None], targets: Sequence[str]) -> list[list[str]]:
    """The strategies of a run as tasks: one task for each family, and one for each lone strategy.

    Args:
        families: Each strategy's family, or None when it has none.
        targets: The strategies, in the order of the run.

    Returns:
        The tasks, in the order of their first strategy. Each task keeps its strategies in
        the order of ``targets``.
    """
    tasks: dict[str, list[str]] = {}
    for strategy in dict.fromkeys(targets):
        family = families.get(strategy)
        tasks.setdefault(strategy if family is None else f"family {family}", []).append(strategy)
    return list(tasks.values())


@functools.cache
def _registry() -> Any:  # pragma: no cover (the registry)
    """The registry, read once in each process.

    Returns:
        The registry (``units.Registry``).
    """
    from open_familyoffice import units

    return units.load()


def backtest_group(task: tuple[list[str], dict[str, Any]]) -> list[str]:  # pragma: no cover
    """Run and record one task of ``scripts/backtest.py``: a family, or a lone strategy.

    Args:
        task: The strategies, and the command line's options (``backtest.record_all``).

    Returns:
        Each strategy's summary line.
    """
    import backtest  # here, as ``backtest`` imports this module

    group, options = task
    return backtest.record_all(group, options, _registry())


Outcome = tuple[Any, Any, BaseException | None]  # a task, its result, and its error


def run_tasks(tasks: Sequence[Any], work: Callable[[Any], Any], jobs: int, what: str,
              size: Callable[[Any], int] = lambda _task: 1,
              initializer: Callable[..., object] | None = None,
              initargs: tuple[Any, ...] = ()) -> Iterator[Outcome]:  # fmt: skip
    """Run ``work`` on each task, in this process or in a pool of ``jobs`` processes.

    A task that fails doesn't stop the others. Its error comes back in place of a result.

    Args:
        tasks: The tasks. In a pool, each one and its result must pickle.
        work: The function of one task. In a pool, it must be a module's function.
        jobs: The number of processes. With 1, the tasks run here, in order.
        what: What ``Progress`` counts, such as "strategies backtested".
        size: The number of units in a task, for ``Progress``.
        initializer: A function that each worker calls once, and this process calls once
            when ``jobs`` is 1, or None.
        initargs: The arguments of ``initializer``.

    Yields:
        Each task, its result or None, and its error or None. With 1 job, in the order of
        ``tasks``. In a pool, in the order in which they finish.

    Raises:
        ValueError: ``jobs`` is less than 1.
    """
    if jobs < 1:
        raise ValueError(f"--jobs must be 1 or more, not {jobs}")
    progress = Progress(what, sum(size(t) for t in tasks))
    if jobs == 1:
        if initializer is not None:
            initializer(*initargs)
        for task in tasks:
            yield (task, *_attempt(work, task))
            progress.step(size(task))
        return
    from open_familyoffice.pcmci_parallel import make_pool  # one BLAS thread a worker (#2720)

    with make_pool(min(jobs, len(tasks)) or 1, initializer, initargs) as pool:
        futures = {pool.submit(work, task): task for task in tasks}
        for future in as_completed(futures):
            task, error = futures[future], future.exception()
            yield task, None if error is not None else future.result(), error
            progress.step(size(task))


def _attempt(work: Callable[[Any], Any], task: Any) -> tuple[Any, BaseException | None]:
    """Run ``work`` on ``task`` here, and catch its error as a pool would.

    Args:
        work: The function of one task.
        task: The task.

    Returns:
        The result and None, or None and the error. ``SystemExit`` counts as an error, as a
        backtest raises it for a unit that can't run.
    """
    try:
        return work(task), None
    except (Exception, SystemExit) as e:  # a KeyboardInterrupt still stops the run
        return None, e


def failed(errors: Sequence[tuple[str, BaseException]], what: str) -> SystemExit | None:
    """The error that ends a run in which some units failed, or None when none did.

    Args:
        errors: Each failed task's name, and its error.
        what: The name of the units, such as "strategies".

    Returns:
        A ``SystemExit`` that names each failure, or None.
    """
    if not errors:
        return None
    lines = [f"{name}: {error}" for name, error in errors]
    return SystemExit("\n".join([*lines, f"{len(errors)} {what} failed"]))
