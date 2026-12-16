"""The time at which a rerun of a backtest is evaluated: now, a given time, or its record's (#3197).

A rerun as of now reads the bars that came after the last run, so every record changes. A
rerun with ``--as-of record`` evaluates each unit at its record's ``run`` time. The harness
then sees only the bars known at that time, which cuts the data at the record's ``end``. So
the rerun of a unit that a change doesn't touch writes the same record, and ``git diff``
shows only the records that the change touched.
"""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

RECORD = "record"  # the --as-of value that reruns each unit at its record's run time
OPTION = "--as-of"


def add_option(parser: argparse.ArgumentParser) -> None:
    """Add the ``--as-of`` option to a backtest script's parser.

    Args:
        parser: The script's parser.
    """
    parser.add_argument(OPTION, default=None, metavar=f"{RECORD}|ISO",
                        help=f"evaluate as of this time, or '{RECORD}' for each record's "
                             "own run time, so an unaffected record stays the same "
                             "(#3197); now by default")  # fmt: skip


def at(spec: str | None, path: Path, now: datetime) -> datetime:
    """The time at which to evaluate one unit.

    Args:
        spec: The ``--as-of`` value: None for now, :data:`RECORD` for the time in the
            unit's record, or an ISO 8601 time. A time with no zone is in UTC.
        path: The unit's record, such as ``backtests/<id>.json``.
        now: The time of this run.

    Returns:
        The time of the evaluation.

    Raises:
        SystemExit: The value is :data:`RECORD` and the unit has no record, or the value is
            not an ISO 8601 time.

    Examples:
        >>> now = datetime(2026, 12, 16, tzinfo=UTC)
        >>> at(None, Path("none.json"), now) == now
        True
        >>> at("2026-01-02T03:04:05", Path("none.json"), now).isoformat()
        '2026-01-02T03:04:05+00:00'
    """
    if spec is None:
        return now
    if spec == RECORD:
        if not path.is_file():
            raise SystemExit(f"{path} has no record to rerun as of: run it in full first")
        return datetime.fromisoformat(json.loads(path.read_text(encoding="utf-8"))["run"])
    try:
        when = datetime.fromisoformat(spec)
    except ValueError as e:
        raise SystemExit(f"{OPTION} takes '{RECORD}' or an ISO 8601 time, not {spec!r}") from e
    return when if when.tzinfo is not None else when.replace(tzinfo=UTC)
