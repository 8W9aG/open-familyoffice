"""Whether each strategy's status follows its verdict, by ``registry/README.md``'s rule (#3942).

A verdict can change when no one edits the strategy: the decision rule changes, or its family
grows. This module compares each strategy's status with its verdict now:

- A live strategy that a live portfolio holds stays live, whatever its verdict. The portfolio's
  own verdict is the ground (``docs/soundness.md`` §6, S7), so this only says so.
- Any other live strategy with the verdict "rejected" goes back to prelive at once.
- Any other live strategy with the verdict "candidate" stays live for :data:`GRACE` from the
  commit that gave it that verdict. Then it goes back to prelive.
- A prelive strategy with the verdict "paper trade" is listed, and a person decides.

``scripts/statuses.py`` prints the list, and each strategy's page shows its own note.
``tests/test_statuses.py`` fails while a rejected strategy breaks the rule.
"""

from __future__ import annotations

import json
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.backtests import BACKTESTS
from open_familyoffice.evaluation.evaluation import PROMOTED
from open_familyoffice.units import LIVE, PRELIVE

GRACE = timedelta(days=30)  # how long a live strategy keeps its status as a "candidate"
VERDICT = '  "verdict":'  # the start of a record's verdict line
HELD, DEMOTE, WAIT, PROMOTE = "held", "demote", "grace", "promote"  # what the rule says


@dataclass(frozen=True)
class Standing:
    """A strategy whose status and verdict disagree, and what the rule says.

    Attributes:
        strategy: Its id.
        status: Its status.
        verdict: Its verdict now.
        action: :data:`HELD`, :data:`DEMOTE`, :data:`WAIT` or :data:`PROMOTE`.
        note: Why, as a sentence.
    """

    strategy: str
    status: str
    verdict: str
    action: str
    note: str


def verdict_of(path: Path) -> str:
    """The verdict in one record, without parsing its series.

    ``backtests.dumps`` puts each short field on its own line before the series. The records are
    888 MB together, so this stops at the verdict's line.

    Args:
        path: The record's file.

    Returns:
        The verdict.
    """
    with path.open(encoding="utf-8") as lines:  # pragma: no mutate, equivalent: it is ASCII
        for line in lines:
            if line.startswith(VERDICT):
                value = line[len(VERDICT) :].strip()
                # The value ends in a quote, so what else is stripped changes nothing.
                return str(json.loads(value.rstrip(",")))  # pragma: no mutate, equivalent
    text = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: it is ASCII
    return str(json.loads(text)["verdict"])  # a record in another layout


def verdicts(folder: Path = BACKTESTS) -> dict[str, str]:
    """Each strategy's verdict in its recorded backtest.

    Args:
        folder: The folder of the records.

    Returns:
        The verdict, by the strategy's id.
    """
    return {p.stem: verdict_of(p) for p in sorted(folder.glob("*.json"))}


def changed(strategy: str, folder: Path = BACKTESTS) -> datetime | None:
    """When a strategy's record last changed its verdict, from git.

    Args:
        strategy: The strategy's id.
        folder: The folder of the records, inside the git checkout.

    Returns:
        The time of the newest commit that changed the record's verdict line. None when git
        or its history isn't there, as in a shallow clone, or no commit did.
    """
    command = [
        "git",
        "log",
        "-1",
        "--format=%aI",  # pragma: no mutate, equivalent: fromisoformat reads %ai too
        f"-G^{VERDICT}",
        "--",
        f"{strategy}.json",
    ]
    try:  # a git command that fails prints nothing on stdout
        out = subprocess.run(  # noqa: S603 (fixed arguments, no shell)
            command,
            cwd=folder,
            capture_output=True,
            text=True,
            check=False,  # pragma: no mutate, equivalent: None and the default are falsy too
        ).stdout.strip()
    except OSError:
        return None
    return datetime.fromisoformat(out) if out else None


def _live(unit: Any, verdict: str, holders: list[str], since: Callable[[str], datetime | None],
          now: datetime) -> Standing:  # fmt: skip
    """What the rule says of a live strategy whose verdict isn't "paper trade".

    Args:
        unit: The strategy.
        verdict: Its verdict.
        holders: The ids of the live portfolios that hold it.
        since: Gives the time that a strategy's verdict last changed (:func:`changed`).
        now: The time to judge at.

    Returns:
        The standing.
    """
    if holders:
        return Standing(unit.id, LIVE, verdict, HELD,
                        f"It stays live because the live portfolio {', '.join(holders)} holds "
                        "it. The portfolio's own verdict is the ground.")  # fmt: skip
    if verdict != "candidate":
        return Standing(unit.id, LIVE, verdict, DEMOTE,
                        "It goes back to prelive: no live portfolio holds it.")  # fmt: skip
    start = since(unit.id)
    if start is None:
        return Standing(unit.id, LIVE, verdict, WAIT,
                        f"It stays live for {GRACE.days} days after its verdict changed. Git "
                        "doesn't say when that was.")  # fmt: skip
    day = (start + GRACE).date().isoformat()
    if now >= start + GRACE:
        return Standing(unit.id, LIVE, verdict, DEMOTE,
                        f"It goes back to prelive: its {GRACE.days} days of grace ended on "
                        f"{day}.")  # fmt: skip
    return Standing(unit.id, LIVE, verdict, WAIT,
                    f"It stays live until {day}, unless a rerun gives the verdict "
                    f'"{PROMOTED}" before then.')  # fmt: skip


def review(registry: Any, found: Mapping[str, str | None], now: datetime,
           since: Callable[[str], datetime | None] = changed) -> list[Standing]:  # fmt: skip
    """Every strategy whose status and verdict disagree.

    Args:
        registry: The registry.
        found: Each strategy's verdict (:func:`verdicts`), or None. One with none is left out.
        now: The time to judge at.
        since: Gives the time that a strategy's verdict last changed.

    Returns:
        The standings, in the registry's order.
    """
    out = []
    for unit in registry.strategies.values():
        verdict = found.get(unit.id)
        if verdict is None:
            continue
        if unit.status == LIVE and verdict != PROMOTED:
            holders = [p for p in unit.portfolios if registry.portfolios[p].status == LIVE]
            out.append(_live(unit, verdict, holders, since, now))
        elif unit.status == PRELIVE and verdict == PROMOTED:
            out.append(Standing(unit.id, PRELIVE, verdict, PROMOTE,
                                "It can be paper traded. A person decides."))  # fmt: skip
    return out


def due(found: list[Standing]) -> list[str]:
    """The ``next-issue`` preflight's lines: one for each demotion that is due.

    Args:
        found: The standings (:func:`review`).

    Returns:
        The lines.
    """
    return [f"demotion due: strategies/{s.strategy} is {s.status} with the verdict "
            f'"{s.verdict}". {s.note} Set `status: {PRELIVE}` in its YAML.'
            for s in found if s.action == DEMOTE]  # fmt: skip
