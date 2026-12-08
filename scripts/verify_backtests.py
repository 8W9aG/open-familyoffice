"""Rerun each backtest record that a pull request adds or changes, and compare (#2003).

The project's machine can change a number with no crash (#1793), so a record made there is
not final until other hardware agrees. CI runs this on a GitHub runner. For each changed
``backtests/<strategy>.json``, it reads the run's inputs from the Volume
(``scripts/backtest_inputs.py``). Then it runs the harness at the record's ``run`` time and
compares the two records. It exits 1 on any difference, on missing inputs, or on a record
that has no ``inputs``.

Usage::

    uv run python scripts/verify_backtests.py [--base origin/main] [strategy ...]
"""

from __future__ import annotations

import argparse
import contextlib
import gc
import json
import multiprocessing
import os
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest_inputs import INPUTS, differences, digest, load  # noqa: E402
from backtest_inputs import path as inputs_path  # noqa: E402

from open_familyoffice.backtests import BACKTESTS, dumps  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
Rerun = Callable[[Any, Mapping[str, Any], Mapping[Any, Any], str, str], dict[str, Any]]
_WORKER_REGISTRY: Any = None
# Large gzipped blobs expand to hundreds of MB of JSON and risk OOM across parallel workers.
# Verify them in-process instead, reusing parsed inputs across strategies with the same digest.
LARGE_BLOB = 32 * 1024 * 1024


def changed(base: str, cwd: Path = ROOT) -> list[str]:
    """The strategies whose record the branch adds or changes since ``base``.

    A removed record needs no rerun. Portfolios' records (``backtests/portfolios/``) are not
    strategies' records, so they are not in the list.

    Args:
        base: The base commit or branch, such as ``origin/main``.
        cwd: The repository's root.

    Returns:
        The strategies' ids, sorted.
    """
    out = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", "--diff-filter=AM", f"{base}...HEAD",
         "--", "backtests/*.json"],
        cwd=cwd, check=True, capture_output=True, text=True,
    ).stdout  # fmt: skip
    names = [Path(line) for line in out.splitlines() if line]
    return sorted(p.stem for p in names if p.parent == Path("backtests"))


def covered(registry: Any, unit: Any) -> bool:
    """Whether the rerun covers a strategy: one that the harness runs.

    A sports-betting or a contract strategy reads its matches or its markets in another way,
    so its inputs are not saved yet.

    Args:
        registry: The registry (``units.Registry``).
        unit: The strategy (``units.Strategy``).

    Returns:
        True for a strategy that the harness runs.
    """
    from open_familyoffice import betting, event_replay

    return not (betting.is_betting(registry, unit) or event_replay.is_contracts(registry, unit))


def rerun(
    registry: Any, kept: Mapping[str, Any], data: Mapping[Any, Any], venue: str, regime: str
) -> dict[str, Any]:  # pragma: no cover (the harness, run by the CI job)
    """Run the harness again on a record's inputs, at the record's time, and give its record.

    Args:
        registry: The registry (``units.Registry``).
        kept: The committed record.
        data: The rows that the first run read.
        venue: The cost model's venue key.
        regime: The tax regime's code.

    Returns:
        The rerun's record, as its file would hold it, with the committed ``inputs``.
    """
    from backtest import record

    from open_familyoffice.backtests import recorded_family
    from open_familyoffice.costs import VENUES
    from open_familyoffice.harness import Settings, evaluate
    from open_familyoffice.strategies import targets_for

    unit = registry.strategies[kept["strategy"]]
    at = datetime.fromisoformat(kept["run"])
    result = evaluate(registry, data, unit, targets_for(unit), at, Settings(VENUES[venue], regime),
                      family=recorded_family(registry, unit))  # fmt: skip
    found = record(unit, result.to_dict(), at, registry)
    return dict(json.loads(dumps({**found, INPUTS: kept[INPUTS]})))


def _prepare(
    strategy: str, registry: Any, volume: Any, folder: Path = BACKTESTS
) -> tuple[dict[str, Any], bytes] | list[str]:
    """Validate a strategy's record and read its saved inputs from the Volume.

    Args:
        strategy: The strategy's id.
        registry: The registry (``units.Registry``).
        volume: The Volume, which holds the inputs.
        folder: The folder of the records.

    Returns:
        ``(kept, blob)`` when ready to rerun, else problem lines (empty if uncovered).
    """
    kept = json.loads((folder / f"{strategy}.json").read_text(encoding="utf-8"))
    unit = registry.strategies.get(strategy)
    if unit is None:
        return [f"{strategy}: no such strategy in the registry"]
    if not covered(registry, unit):
        print(f"{strategy}: a betting or contract strategy, not rerun yet (#2003)")
        return []
    found = kept.get(INPUTS)
    if found is None:
        return [f"{strategy}: the record has no inputs. Run scripts/backtest.py with Modal"
                " credentials, so that it saves them on the Volume"]  # fmt: skip
    blob = _read(volume, str(inputs_path(strategy, found)))
    if blob is None:
        return [f"{strategy}: no inputs on the Volume at {inputs_path(strategy, found)}"]
    if digest(blob) != found:
        return [f"{strategy}: the inputs on the Volume don't have the digest {found}"]
    return kept, blob


def verify(strategy: str, registry: Any, volume: Any, folder: Path = BACKTESTS,
           again: Rerun = rerun) -> list[str]:  # fmt: skip
    """The problems of one record: each way that its rerun disagrees, or why it can't run.

    Args:
        strategy: The strategy's id.
        registry: The registry (``units.Registry``).
        volume: The Volume, which holds the inputs.
        folder: The folder of the records.
        again: The function that reruns a record (:func:`rerun`).

    Returns:
        One line for each problem. Empty when the rerun agrees, or when the rerun doesn't
        cover the strategy (:func:`covered`).
    """
    ready = _prepare(strategy, registry, volume, folder)
    if isinstance(ready, list):
        return ready
    kept, blob = ready
    data, venue, regime = load(blob)
    new = again(registry, kept, data, venue, regime)
    return [f"{strategy}: {d}" for d in differences(kept, new)]


def _worker_count(jobs: int, total: int) -> int:
    """How many worker processes to use for ``total`` records.

    Args:
        jobs: Requested worker count, or 0 for automatic (one per CPU).
        total: Number of records to verify.

    Returns:
        Worker count, at least 1 and at most ``total`` (or 1 when ``total <= 1``).
    """
    if total <= 1:
        return 1
    wanted = jobs if jobs > 0 else (os.cpu_count() or 1)
    return max(1, min(wanted, total))


def _init_worker() -> None:  # pragma: no cover (worker process setup)
    """Load the registry once per worker process and cap BLAS threads."""
    global _WORKER_REGISTRY
    for var in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ.setdefault(var, "1")
    from open_familyoffice import units

    _WORKER_REGISTRY = units.load()


def _rerun_blob(
    strategy: str, kept: Mapping[str, Any], blob: bytes
) -> tuple[str, list[str]]:  # pragma: no cover (worker process body)
    """Rerun one prepared strategy in a worker process and return its problems.

    Args:
        strategy: The strategy's id.
        kept: The committed record.
        blob: The gzipped inputs bytes from the Volume.

    Returns:
        ``(strategy, problems)`` for the parent to collect in order.
    """
    data, venue, regime = load(blob)
    new = rerun(_WORKER_REGISTRY, kept, data, venue, regime)
    issues = [f"{strategy}: {d}" for d in differences(kept, new)]
    del data, new
    gc.collect()
    return strategy, issues


def _drain_one(pending: dict[Any, str], found: dict[str, list[str]], done: int, total: int) -> int:
    """Wait for one finished future, record its issues, and print progress.

    Args:
        pending: In-flight futures mapped to strategy ids (mutated in place).
        found: Collected issues mapped by strategy id (mutated in place).
        done: Count of strategies already completed.
        total: Total strategies scheduled for verification.

    Returns:
        Updated count of completed strategies.
    """
    finished = next(as_completed(pending))
    pending.pop(finished)
    strategy, issues = finished.result()
    found[strategy] = issues
    done += 1
    status = "ok" if not issues else f"{len(issues)} problem(s)"
    print(f"[{done}/{total}] {strategy}: {status}", flush=True)
    return done


def _verify_in_process(
    strategy: str,
    kept: Mapping[str, Any],
    blob: bytes,
    registry: Any,
    again: Rerun,
    cache: list[Any],
    done: int,
    total: int,
) -> tuple[list[str], int]:
    """Verify one large-blob strategy in-process, reusing parsed inputs across matching digests.

    Args:
        strategy: Strategy id.
        kept: Committed backtest record.
        blob: Gzipped inputs bytes from the Volume.
        registry: Loaded registry.
        again: Rerun callable.
        cache: Single-entry mutable cache ``[digest, data, venue, regime]`` or empty list.
        done: Completed strategy count so far.
        total: Total strategies scheduled.

    Returns:
        ``(issues, updated_done)``.
    """
    digest_id = kept[INPUTS]
    if not cache or cache[0] != digest_id:
        cache.clear()
        gc.collect()
        data, venue, regime = load(blob)
        cache[:] = [digest_id, data, venue, regime]
    new = again(registry, kept, cache[1], cache[2], cache[3])
    issues = [f"{strategy}: {d}" for d in differences(kept, new)]
    del new
    gc.collect()
    done += 1
    status = "ok" if not issues else f"{len(issues)} problem(s)"
    print(f"[{done}/{total}] {strategy}: {status}", flush=True)
    return issues, done


def verify_all(
    strategies: Sequence[str],
    registry: Any,
    volume: Any,
    folder: Path = BACKTESTS,
    again: Rerun = rerun,
    jobs: int = 0,
) -> list[str]:
    """Verify every strategy in ``strategies``, using worker processes when ``jobs != 1``.

    Args:
        strategies: Strategy ids to verify.
        registry: The registry (``units.Registry``).
        volume: The Volume holding the saved inputs.
        folder: The folder of the records.
        again: The rerun callable (custom callables run in-process).
        jobs: Worker count (0 = automatic, 1 = sequential).

    Returns:
        All problem lines, ordered by ``strategies``.
    """
    workers = _worker_count(jobs, len(strategies))
    if workers == 1 or again is not rerun:
        return [p for s in strategies for p in verify(s, registry, volume, folder, again)]
    # Read blobs on the main thread; run large blobs in-process to avoid worker OOM and reuse JSON.
    found: dict[str, list[str]] = {}
    cache: list[Any] = []
    ctx = multiprocessing.get_context("spawn")
    with contextlib.ExitStack() as stack:
        pool: ProcessPoolExecutor | None = None
        pending: dict[Any, str] = {}
        done, total = 0, len(strategies)
        for strategy in strategies:
            item = _prepare(strategy, registry, volume, folder)
            if isinstance(item, list):
                found[strategy] = item
                continue
            kept, blob = item
            if len(blob) >= LARGE_BLOB:
                while pending:
                    done = _drain_one(pending, found, done, total)
                found[strategy], done = _verify_in_process(
                    strategy, kept, blob, registry, again, cache, done, total
                )
                continue
            if pool is None:
                pool = stack.enter_context(
                    ProcessPoolExecutor(
                        max_workers=workers, mp_context=ctx, initializer=_init_worker
                    )
                )
            pending[pool.submit(_rerun_blob, strategy, kept, blob)] = strategy
            if len(pending) >= workers:
                done = _drain_one(pending, found, done, total)
        while pending:
            done = _drain_one(pending, found, done, total)
    return [p for s in strategies for p in found.get(s, ())]


def _read(volume: Any, where: str) -> bytes | None:
    """A file's bytes from the Volume, or None when the Volume has no such file.

    Args:
        volume: The Volume.
        where: The file's path, from the Volume's root.

    Returns:
        The bytes, or None.
    """
    from modal.exception import NotFoundError

    try:
        return b"".join(volume.read_file(where))
    except (FileNotFoundError, NotFoundError):
        return None


def report(problems: Sequence[str], checked: Sequence[str]) -> str:
    """The run's summary, in Markdown, for the log and the job's summary.

    Args:
        problems: Each problem that :func:`verify` found.
        checked: The strategies that were checked.

    Returns:
        The summary.
    """
    if not checked:
        return "No backtest record changed: nothing to rerun."
    head = f"Reran {len(checked)} backtest record(s) on other hardware (#2003)."
    if not problems:
        return f"{head} Each agrees with its committed record."
    return "\n".join([f"{head} {len(problems)} problem(s):", "", *(f"- {p}" for p in problems)])


def main(argv: Sequence[str] | None = None) -> int:  # pragma: no cover (Modal and the harness)
    """Rerun the changed records, print the result, and give the exit code.

    Args:
        argv: The command line's arguments, or None for this process's.

    Returns:
        0 when every record agrees, else 1.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("strategies", nargs="*", help="these records, not the changed ones")
    parser.add_argument("--base", default="origin/main", help="the branch to diff against")
    parser.add_argument(
        "-j", "--jobs", type=int, default=0, help="worker processes (0 = one per CPU)"
    )
    args = parser.parse_args(argv)
    from open_familyoffice import units, volume_seed

    checked = args.strategies or changed(args.base)
    # Only touch Modal when at least one record needs verification.
    volume = volume_seed.from_env() if checked else None
    if checked and volume is None:
        print("no Modal credentials: the inputs on the Volume can't be read", file=sys.stderr)
        return 1
    registry = units.load()
    problems = verify_all(checked, registry, volume, jobs=args.jobs)
    text = report(problems, checked)
    print(text)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
