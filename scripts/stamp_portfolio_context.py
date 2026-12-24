"""Stamp the cost context in each portfolio record that was run with the current costs (#3747).

A portfolio record keeps its members' cost context (``portfolio_backtests.portfolio_context``).
A record made before #3747 has no such field, so ``portfolio_backtests.load_portfolio`` finds
it stale. Most of those records have no cached simulation, so ``scripts/rejudge.py`` can't
stamp them.

This script uses git history in place of a rerun. For each record, it reads the cost fields of
each held ticker in two versions of the repository. The first is main at the last commit before
the record's ``run`` time. The second is the commit that last wrote the record, for a PR that
changed the costs and ran the portfolio again. The cost fields are the fields that
``backtests.context_fingerprint`` hashes. They are the ticker's spread (its bps and its first
day), its contract and its events. Its hourly source is one too, when an hourly member has it.

When one version has the current cost fields for every held ticker, the run used the current
costs. Then the script adds the current context to the record. Otherwise it prints the
tickers that changed, and the record needs a rerun with ``scripts/backtest_portfolios.py``.

Usage::

    uv run python scripts/stamp_portfolio_context.py [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import yaml

from open_familyoffice import backtests
from open_familyoffice.evaluation.benchmarks import benchmark_tickers
from open_familyoffice.phases import portfolio_backtests
from open_familyoffice.units import HOURLY

ROOT = Path(__file__).resolve().parents[1]
TICKERS = "registry/tickers"


def costs(text: str | None, hourly: bool) -> dict[str, Any] | None:
    """The cost fields of a ticker's YAML file.

    Args:
        text: The file's text, or None when the file didn't exist.
        hourly: Whether an hourly strategy holds, benchmarks or reads the ticker. Only then
            does its hourly source count, as in ``backtests.context_fingerprint``.

    Returns:
        The spread's bps and first day, the contract and the events, and the hourly source
        when it counts. None when there was no file. The spread's page and the day it was
        read are left out, as ``backtests.context_fingerprint`` leaves them out.
    """
    if text is None:
        return None
    found = yaml.safe_load(text) or {}
    spread = found.get("spread")
    kept = ("contract", "events", "hourly") if hourly else ("contract", "events")
    return {"spread": None if spread is None else [spread.get("bps"), str(spread.get("since"))],
            **{k: found.get(k) for k in kept}}  # fmt: skip


def held_tickers(registry: Any, portfolio: Any) -> dict[str, bool]:
    """Every ticker whose cost fields go in the portfolio's context.

    Args:
        registry: The registry (``units.Registry``).
        portfolio: The portfolio (``units.Portfolio``).

    Returns:
        The traded, benchmark and read tickers of each held strategy, sorted. Each maps to
        whether an hourly strategy among them has it, so that its hourly source counts.
    """
    names: dict[str, bool] = {}
    for h in portfolio.holdings:
        s = registry.strategies[h.strategy]
        for name in [*s.tickers, *benchmark_tickers(registry, s), *s.reads]:
            names[name] = names.get(name, False) or s.horizon == HOURLY
    return dict(sorted(names.items()))


def git_show(commit: str, path: str) -> str | None:  # pragma: no cover (reads the repository)
    """A file's text at a commit.

    Args:
        commit: The commit.
        path: The file's path from the repository's root.

    Returns:
        The text, or None when the file didn't exist at that commit.
    """
    done = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True,
                          text=True, check=False)  # fmt: skip
    return done.stdout if done.returncode == 0 else None


def commit_before(when: str) -> str:  # pragma: no cover (reads the repository)
    """The last commit on main's first-parent line before a time.

    Args:
        when: The time, in ISO 8601.

    Returns:
        The commit's hash.
    """
    return subprocess.run(["git", "rev-list", "-1", "--first-parent", f"--before={when}",
                           "origin/main"], cwd=ROOT, capture_output=True, text=True,
                          check=True).stdout.strip()  # fmt: skip


def wrote(path: Path) -> str:  # pragma: no cover (reads the repository)
    """The last commit on main that changed a file.

    A PR that changes a ticker's costs and reruns a portfolio commits both at once. The run
    then used that commit's costs, which main had only after the run.

    Args:
        path: The file.

    Returns:
        The commit's hash.
    """
    return subprocess.run(["git", "log", "-1", "--format=%H", "origin/main", "--",
                           str(path.relative_to(ROOT))], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.strip()  # fmt: skip


def changed(names: Mapping[str, bool], then: Callable[[str], str | None],
            now: Callable[[str], str | None]) -> list[str]:  # fmt: skip
    """The tickers whose cost fields differ between two versions of the registry.

    Args:
        names: Each ticker, with whether its hourly source counts (:func:`held_tickers`).
        then: A ticker file's text in the old version, by its path.
        now: A ticker file's text now, by its path.

    Returns:
        The tickers that differ, in the order given.
    """
    paths = {n: f"{TICKERS}/{n}.yaml" for n in names}
    return [n for n, p in paths.items() if costs(then(p), names[n]) != costs(now(p), names[n])]


def stamped(text: str, context: str) -> str:
    """A record's text with its context put after its fingerprint, or replaced.

    Only that one line changes, so the rest of the file stays as its run wrote it.

    Args:
        text: The record's text.
        context: The context.

    Returns:
        The new text.

    Raises:
        ValueError: The record has no fingerprint line.
    """
    lines = text.splitlines(keepends=True)
    line = f'  "context": {json.dumps(context)},\n'
    kept = [x for x in lines if not x.startswith('  "context": ')]
    at = next((i for i, x in enumerate(kept) if x.startswith('  "fingerprint": ')), None)
    if at is None:
        raise ValueError("the record has no fingerprint")
    return "".join([*kept[: at + 1], line, *kept[at + 1 :]])


def stamp(registry: Any, pid: str, folder: Path,
          thens: Sequence[Callable[[str], str | None]], now: Callable[[str], str | None],
          write: bool = True) -> str:  # fmt: skip
    """Stamp one portfolio's record, when its run used the current costs.

    Args:
        registry: The registry (``units.Registry``).
        pid: The portfolio's id.
        folder: The folder of the portfolio records.
        thens: A file's text in each version of the repository that the run may have used,
            by its path: main before the run, and the commit that wrote the record. The
            record is stamped when one of them has the current costs.
        now: A file's text now, by its path.
        write: Whether to write the record. False only reports.

    Returns:
        One line that says what it did.
    """
    unit = registry.portfolios[pid]
    path = folder / f"{pid}.json"
    text = path.read_text(encoding="utf-8")
    record = json.loads(text)
    context = portfolio_backtests.portfolio_context(registry, unit)
    if record.get("fingerprint") != portfolio_backtests.portfolio_fingerprint(registry, unit):
        return f"{pid}: stale spec, rerun it"
    if record.get("context") == context:
        return f"{pid}: current"
    names = held_tickers(registry, unit)
    moved = [changed(names, then, now) for then in thens]
    if all(moved):
        return f"{pid}: costs changed since its run ({', '.join(moved[0])}), rerun it"
    if write:
        path.write_text(stamped(text, context), encoding="utf-8")
    return f"{pid}: stamped"


def main(argv: Sequence[str] | None = None) -> int:  # pragma: no cover (the registry and git)
    """Stamp every portfolio record that the current costs made.

    Args:
        argv: The command line's arguments, or None for ``sys.argv``.

    Returns:
        0, or 1 when a record needs a rerun.
    """
    from open_familyoffice import units

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="report, and write nothing")
    args = parser.parse_args(argv)
    registry = units.load()
    folder = backtests.PORTFOLIO_BACKTESTS
    rerun = 0
    for pid in sorted(registry.portfolios):
        run = json.loads((folder / f"{pid}.json").read_text(encoding="utf-8"))["run"]
        bases = (commit_before(run), wrote(folder / f"{pid}.json"))
        thens = [lambda p, c=c: git_show(c, p) for c in bases]
        line = stamp(registry, pid, folder, thens,
                     lambda p: (ROOT / p).read_text() if (ROOT / p).is_file() else None,
                     write=not args.dry_run)  # fmt: skip
        rerun += "rerun" in line
        print(line, flush=True)
    return 1 if rerun else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
