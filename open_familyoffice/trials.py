"""The trial ledger: one row for every run of a strategy, rejected runs included (#7).

The deflated Sharpe ratio and every multiple-testing correction need the true number of
trials, with the ones that failed. So an evaluation reads its trial count from this ledger,
never from the author (`docs/soundness.md`, O1). The harness (#87) has one evaluate call,
which is the only writer, so a run can't skip the ledger.

A trial counts more than a parameter set. Its ``choices`` hold the design choices too. They
are the dates, the cleaning, the frequency, the weighting, the window lengths, and each
candidate signal with its sign and weight rules. A strategy revised after a failed test is
a new trial. A ``planted`` trial, such as a look-ahead oracle that tests the harness, is
kept but not counted.

Under the store's root:

- ``trials/<family>.jsonl``: one row per trial, oldest first. The family is what DSR and
  PBO count within, by default the strategy's id.
- ``trials/<family>/<number>.json``: the trial's return series, as ``[[time, return], ...]``.
"""

from __future__ import annotations

import json
import math
import statistics
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice.store import Store
from open_familyoffice.units import ID

TRIALS = "trials"  # the ledger's folder in the store

Value = str | int | float | bool  # one parameter's or one choice's value


class TrialError(ValueError):
    """A trial is malformed: a bad id, a bad time, or a return that isn't a finite number."""


@dataclass(frozen=True)
class Trial:
    """One run of a strategy, as the ledger keeps it.

    Attributes:
        number: Its number in the family, from 1, never reused.
        family: What DSR and PBO count it within, by default the strategy's id.
        strategy: The strategy's id.
        at: When it ran, an ISO 8601 time in UTC.
        parameters: The strategy's parameters for this run.
        choices: The design choices for this run, beyond the parameters.
        agent: Who ran it: an agent's id, or the maintainer.
        planted: Whether it is a planted test arm, kept but not counted.
        sharpe: The per-period Sharpe ratio of its returns, or None with fewer than 2
            returns or none that differ.
        returns: How many returns it has.
    """

    number: int
    family: str
    strategy: str
    at: str
    parameters: dict[str, Value] = field(default_factory=dict)
    choices: dict[str, Value] = field(default_factory=dict)
    agent: str = ""
    planted: bool = False
    sharpe: float | None = None
    returns: int = 0


def _id(value: str, name: str) -> str:
    """``value``, after a check that it is a registry id, as a file name needs.

    Args:
        value: The value.
        name: What it is, for the error.

    Returns:
        The id.

    Raises:
        TrialError: It isn't a registry id.
    """
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise TrialError(f"{name} {value!r} is not a registry id")
    return value


def _series(returns: Sequence[tuple[str, float]]) -> list[tuple[str, float]]:
    """``returns``, after a check of each time and value, with the times in UTC.

    Args:
        returns: The return series, as (time, return) pairs, oldest first.

    Returns:
        The series, with each time as an ISO 8601 time in UTC.

    Raises:
        TrialError: A time isn't ISO 8601 with a zone, the times don't increase, or a
            return isn't a finite number.
    """
    out: list[tuple[str, float]] = []
    for time, r in returns:
        try:
            t = datetime.fromisoformat(time)
        except (TypeError, ValueError):
            raise TrialError(f"the time {time!r} is not an ISO 8601 time") from None
        if t.tzinfo is None:
            raise TrialError(f"the time {time!r} has no time zone")
        if isinstance(r, bool) or not isinstance(r, int | float) or not math.isfinite(r):
            raise TrialError(f"the return at {time} is {r!r}, not a finite number")
        utc = t.astimezone(UTC).isoformat()
        if out and utc <= out[-1][0]:
            raise TrialError(f"the time {time} doesn't follow {out[-1][0]}")
        out.append((utc, float(r)))
    return out


def sharpe(values: Sequence[float]) -> float | None:
    """The per-period Sharpe ratio of ``values``: their mean over their standard deviation.

    Args:
        values: The returns.

    Returns:
        The ratio, or None with fewer than 2 returns or none that differ.

    Examples:
        >>> sharpe([0.01, 0.03]), sharpe([0.01]), sharpe([0.02, 0.02])
        (1.4142135623730951, None, None)
    """
    if len(values) < 2:
        return None
    sd = statistics.stdev(values)
    return None if sd == 0 else statistics.fmean(values) / sd


class Ledger(Store):
    """The trial ledger, kept in the store's root beside the paper-trading ledgers."""

    def add(
        self,
        strategy: str,
        returns: Sequence[tuple[str, float]],
        now: datetime,
        *,
        family: str | None = None,
        parameters: dict[str, Value] | None = None,
        choices: dict[str, Value] | None = None,
        agent: str = "",
        planted: bool = False,
    ) -> Trial:
        """Write one trial: its row, and its return series.

        Args:
            strategy: The strategy's id.
            returns: The trial's return series, as (time, return) pairs, oldest first.
            now: When it ran.
            family: What it counts within. None means the strategy's id.
            parameters: The strategy's parameters for this run.
            choices: The design choices for this run, beyond the parameters.
            agent: Who ran it.
            planted: Whether it is a planted test arm, which isn't counted.

        Returns:
            The trial, with its number in the family.
        """
        family = _id(strategy if family is None else family, "family")
        series = _series(returns)
        trial = Trial(
            number=len(self.trials(family)) + 1,
            family=family,
            strategy=_id(strategy, "strategy"),
            at=now.astimezone(UTC).isoformat(),
            parameters=dict(parameters or {}),
            choices=dict(choices or {}),
            agent=agent,
            planted=planted,
            sharpe=sharpe([r for _, r in series]),
            returns=len(series),
        )
        path = self.root / TRIALS / family / f"{trial.number}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(series), encoding="utf-8")
        self._append(Path(TRIALS) / f"{family}.jsonl", trial.__dict__)
        return trial

    def trials(self, family: str) -> list[Trial]:
        """Every trial of a family, planted ones included, oldest first.

        Args:
            family: The family.

        Returns:
            The trials.
        """
        return [
            Trial(**row) for row in self._lines(Path(TRIALS) / f"{_id(family, 'family')}.jsonl")
        ]

    def count(self, family: str) -> int:
        """The family's trial count for DSR and the corrections: its trials that aren't planted.

        Args:
            family: The family.

        Returns:
            The count.
        """
        return sum(not t.planted for t in self.trials(family))

    def sharpes(self, family: str) -> list[float]:
        """Each counted trial's per-period Sharpe ratio, for DSR's variance of the trials.

        Args:
            family: The family.

        Returns:
            The ratios, oldest trial first, leaving out trials that have none.
        """
        return [t.sharpe for t in self.trials(family) if not t.planted and t.sharpe is not None]

    def series(self, family: str, number: int) -> list[tuple[str, float]]:
        """One trial's return series.

        Args:
            family: The family.
            number: The trial's number.

        Returns:
            The (time, return) pairs, oldest first.
        """
        path = self.root / TRIALS / _id(family, "family") / f"{number}.json"
        text = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: UTF-8
        return [(t, r) for t, r in json.loads(text)]

    def matrix(self, family: str) -> tuple[list[str], list[list[float]]]:
        """The counted trials' returns on the times they all share, for PBO, SPA and StepM.

        Args:
            family: The family.

        Returns:
            The shared times, oldest first, and one row of returns for each counted trial,
            in trial order. With no counted trial, both are empty.
        """
        counted = [t for t in self.trials(family) if not t.planted]
        series = [dict(self.series(family, t.number)) for t in counted]
        if not series:
            return [], []
        shared = sorted(set.intersection(*(set(s) for s in series)))
        return shared, [[s[time] for time in shared] for s in series]
