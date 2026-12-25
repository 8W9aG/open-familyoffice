"""Bring the figures of the write-ups' Result lines up to date with the records (#4252).

``backtest.py``, ``rejudge.py`` and ``backtest_portfolios.py`` refresh the line of each unit
that they record. Run this script after a record changed in another way, or after you
edited a line by hand. ``open_familyoffice.site.result_line`` says which figures it reads.
Read each line that it changed: its words can be wrong for the new figures. It also names
each ratio that the record doesn't hold, which belongs in the write-up's body.

Usage::

    uv run python scripts/refresh_result_lines.py <id> [more ...]
    uv run python scripts/refresh_result_lines.py --all
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping, Sequence
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import backtests, units
from open_familyoffice.site import result_line, writeup

FOLDERS = {"strategies": backtests.BACKTESTS, "portfolios": backtests.PORTFOLIO_BACKTESTS}


def recorded(ids: Sequence[str]) -> list[tuple[str, str]]:
    """The units that have a record.

    Args:
        ids: The units' ids, or none for every unit.

    Returns:
        Each unit's kind and id.

    Raises:
        SystemExit: An id has no record.
    """
    found = [(kind, path.stem) for kind, folder in FOLDERS.items()
             for path in sorted(folder.glob("*.json")) if not ids or path.stem in ids]  # fmt: skip
    if missing := sorted(set(ids) - {unit for _, unit in found}):
        raise SystemExit(f"no record in {backtests.BACKTESTS} for {', '.join(missing)}")
    return found


def _unread(path: str, record: Mapping[str, Any]) -> list[str]:
    """The ratios in a write-up's Result line that its record doesn't hold.

    Args:
        path: The write-up, from the repository's root.
        record: The unit's record.

    Returns:
        The ratios. None for a unit with no write-up or no summary.
    """
    note = FOLDERS["strategies"].parent / path
    brief = writeup.split(note.read_text(encoding="utf-8"))[0] if note.is_file() else None
    return [] if brief is None else result_line.unread_ratios(brief.result, record)


def main(argv: Sequence[str] | None = None) -> None:
    """Refresh the named units' lines, or every unit's, and print the changed files.

    Args:
        argv: The command line's arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("units", nargs="*", help="the strategies or portfolios to refresh")
    parser.add_argument("--all", action="store_true", help="refresh every recorded unit")
    args = parser.parse_args(argv)
    if args.all == bool(args.units):
        parser.error("name the units, or pass --all")
    found = recorded(args.units)
    progress = Progress("reading records", len(found))
    changed, unread = [], []
    for kind, unit in found:
        record = json.loads((FOLDERS[kind] / f"{unit}.json").read_text(encoding="utf-8"))
        path = f"{units.REGISTRY.name}/{kind}/{unit}.md"
        if result_line.refresh_unit(kind, unit, record, FOLDERS["strategies"]):
            changed.append(path)
        unread += [f"{path}: {ratio} is not in the record" for ratio in _unread(path, record)]
        progress.step()
    for line in changed + unread:
        print(line)
    print(f"{len(changed)} of {len(found)} Result lines changed")


if __name__ == "__main__":
    main()
