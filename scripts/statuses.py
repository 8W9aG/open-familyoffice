"""List each strategy whose status and verdict disagree, and what the rule says of it (#3942).

The rule is in ``registry/README.md`` (*Status and verdict*), and ``phases/statuses.py``
applies it to the recorded backtests::

    uv run python scripts/statuses.py

A pull request that bumps ``PROTOCOL_VERSION`` puts this table in its body. A reader then sees
the new rule beside the statuses that it changes.
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from open_familyoffice import units  # noqa: E402
from open_familyoffice.phases import statuses  # noqa: E402


def table(found: Sequence[statuses.Standing]) -> str:
    """The standings as a Markdown table.

    Args:
        found: The standings.

    Returns:
        The table, or a sentence that says there are none.
    """
    if not found:
        return "Every strategy's status follows its verdict."
    head = ["| Strategy | Status | Verdict | Action | Why |", "| --- | --- | --- | --- | --- |"]
    return "\n".join([*head, *(f"| `{s.strategy}` | {s.status} | {s.verdict} | {s.action} | "
                               f"{s.note} |" for s in found)])  # fmt: skip


def current() -> list[statuses.Standing]:
    """The standings of this checkout's registry and records, now.

    Returns:
        The standings.
    """
    return statuses.review(units.load(), statuses.verdicts(), datetime.now(UTC))


def due() -> list[str]:
    """The ``next-issue`` preflight's line for each demotion that is due.

    Returns:
        The lines.
    """
    return statuses.due(current())


if __name__ == "__main__":
    print(table(current()))
