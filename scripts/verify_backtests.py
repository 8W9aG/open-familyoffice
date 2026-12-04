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
import json
import os
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backtest_inputs import INPUTS, differences, digest, load  # noqa: E402
from backtest_inputs import path as inputs_path  # noqa: E402

from open_familyoffice.backtests import BACKTESTS, dumps  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
Rerun = Callable[[Any, Mapping[str, Any], Mapping[Any, Any], str, str], dict[str, Any]]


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
    data, venue, regime = load(blob)
    new = again(registry, kept, data, venue, regime)
    return [f"{strategy}: {d}" for d in differences(kept, new)]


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
    args = parser.parse_args(argv)
    from open_familyoffice import units, volume_seed

    checked = args.strategies or changed(args.base)
    volume = volume_seed.from_env() if checked else None
    if checked and volume is None:
        print("no Modal credentials: the inputs on the Volume can't be read", file=sys.stderr)
        return 1
    registry = units.load()
    problems = [p for s in checked for p in verify(s, registry, volume)]
    text = report(problems, checked)
    print(text)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
