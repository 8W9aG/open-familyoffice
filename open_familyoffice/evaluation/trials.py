"""The trial ledger: one row for every run of a strategy, rejected runs included (#7).

The deflated Sharpe ratio and every multiple-testing correction need the true number of
trials, with the ones that failed. So an evaluation reads its trial count from this ledger,
never from the author (`docs/soundness.md`, O1). The harness (#87) has one evaluate call,
which is the only writer, so a run can't skip the ledger.

A trial counts more than a parameter set. Its ``choices`` hold the design choices too. They
are the dates, the cleaning, the frequency, the weighting, the window lengths, and each
candidate signal with its sign and weight rules. A strategy revised after a failed test is
a new trial. A second run of one version of a strategy is the same trial, so it replaces the
first (#3954). An example is a run on newer data or under a newer decision rule. A ``planted``
trial, such as a look-ahead oracle that tests the harness, is kept but not counted.

Under the store's root:

- ``trials/<family>.jsonl``: one row per run, oldest first. The family is what DSR and
  PBO count within, by default the strategy's id. A run that replaces a trial has its number,
  and the newest row of a number is the trial.
- ``trials/<family>/<number>.json``: the trial's return series, as ``[[time, return], ...]``.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice.evaluation.stats.metrics import sharpe_ratio
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.store.store import Store
from open_familyoffice.units import ID

TRIALS = "trials"  # the ledger's folder in the store
VERSION = "fingerprint"  # the choice that holds the strategy's version (``backtests.fingerprint``)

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
        version: str | None = None,
    ) -> Trial:
        """Write one trial: its row, and its return series.

        With a ``version`` that the family counts already, it replaces that trial (#3954).

        Args:
            strategy: The strategy's id.
            returns: The trial's return series, as (time, return) pairs, oldest first.
            now: When it ran.
            family: What it counts within. None means the strategy's id.
            parameters: The strategy's parameters for this run.
            choices: The design choices for this run, beyond the parameters.
            agent: Who ran it.
            planted: Whether it is a planted test arm, which isn't counted.
            version: The strategy's fingerprint, kept as the choice :data:`VERSION`. With None,
                the trial is always a new one.

        Returns:
            The trial, with its number in the family.
        """
        family = _id(strategy if family is None else family, "family")
        series = _series(returns)
        fresh = planted or version is None  # a planted run never replaces a counted trial
        known = None if fresh else self.number(family, strategy, str(version))
        trial = Trial(
            number=known or len(self.trials(family)) + 1,
            family=family,
            strategy=_id(strategy, "strategy"),
            at=now.astimezone(UTC).isoformat(),
            parameters=dict(parameters or {}),
            choices=dict(choices or {}) | ({} if version is None else {VERSION: version}),
            agent=agent,
            planted=planted,
            sharpe=sharpe_ratio([r for _, r in series]),
            returns=len(series),
        )
        path = self.root / TRIALS / family / f"{trial.number}.json"
        write_atomic(path, json.dumps(series))  # whole, because it can replace a series
        self._append(Path(TRIALS) / f"{family}.jsonl", trial.__dict__)
        return trial

    def add_all(self, strategy: str, choices: Sequence[dict[str, Value]], now: datetime, *,
                family: str | None = None, agent: str = "") -> list[Trial]:  # fmt: skip
        """Write many trials with no return series, such as each test of a search, at once.

        Each one is a trial as :meth:`add` writes it, with an empty return series. The family
        is read once, so a search of thousands of tests needs no rereading.

        Args:
            strategy: The id of what ran, such as a graph's "graph-macro".
            choices: Each trial's design choices.
            now: When they ran.
            family: What they count within. None means ``strategy``.
            agent: Who ran them.

        Returns:
            The trials, numbered in order after the family's last.
        """
        family = _id(strategy if family is None else family, "family")
        strategy = _id(strategy, "strategy")
        start, at = len(self.trials(family)), now.astimezone(UTC).isoformat()
        folder = self.root / TRIALS / family
        folder.mkdir(parents=True, exist_ok=True)
        out = []
        for i, chosen in enumerate(choices, start=start + 1):
            trial = Trial(number=i, family=family, strategy=strategy, at=at,
                          choices=dict(chosen), agent=agent)  # fmt: skip
            path = folder / f"{i}.json"
            path.write_text("[]", encoding="utf-8")  # pragma: no mutate, equivalent: it is ASCII
            out.append(trial)
        if out:
            self._append(Path(TRIALS) / f"{family}.jsonl", *(t.__dict__ for t in out))
        return out

    def trials(self, family: str) -> list[Trial]:
        """Every trial of a family, planted ones included, oldest first.

        Args:
            family: The family.

        Returns:
            The trials. One that ran again is there once, in its first place, as it ran last.
        """
        rows = self._lines(Path(TRIALS) / f"{_id(family, 'family')}.jsonl")
        # The strategy is in the key, so two strategies that got one number stay two trials.
        return [Trial(**row) for row in {(r["number"], r["strategy"]): r for r in rows}.values()]

    def number(self, family: str, strategy: str, version: str) -> int | None:
        """The number of the counted trial that a version of a strategy has already (#3954).

        Args:
            family: The family.
            strategy: The strategy's id.
            version: Its fingerprint.

        Returns:
            The newest such trial's number, or None when the version has no trial.
        """
        wanted = (strategy, version)
        found = [t.number for t in self.trials(family)
                 if not t.planted and (t.strategy, t.choices.get(VERSION)) == wanted]  # fmt: skip
        return found[-1] if found else None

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

    def excess_sharpes(self, family: str, bills: Mapping[str, float],
                       without: int | None = None) -> list[float]:  # fmt: skip
        """Each counted trial's per-period Sharpe ratio over the bills, for DSR's variance.

        ``Trial.sharpe`` is over the raw returns, since the ledger keeps no bills. The
        verdict's DSR is over the excess over the bills (#1562), so its variance must be too.

        Args:
            family: The family.
            bills: The bill return of each time, such as a new run's. A time with none
                earns 0.
            without: The number of a trial to leave out, or None.

        Returns:
            The ratios, oldest trial first, leaving out trials that have none.
        """
        out = []
        for t in self.trials(family):
            if t.planted or t.number == without:
                continue
            excess = [r - bills.get(time, 0.0) for time, r in self.series(family, t.number)]
            if (ratio := sharpe_ratio(excess)) is not None:
                out.append(ratio)
        return out

    def on_times(self, family: str, times: Sequence[str],
                 without: int | None = None) -> tuple[list[list[float]], list[float]]:  # fmt: skip
        """The counted trials' returns on a new run's times, and their Sharpe ratios (#956).

        Args:
            family: The family.
            times: The new run's times, oldest first.
            without: The number of a trial to leave out, or None.

        Returns:
            One row for each counted trial, in trial order, with 0 at a time it has no return.
            Then each such trial's Sharpe ratio, leaving out trials that have none.
        """
        counted = [t for t in self.trials(family) if not t.planted and t.number != without]
        rows = []
        for t in counted:
            known = dict(self.series(family, t.number))
            rows.append([known.get(time, 0.0) for time in times])
        return rows, [t.sharpe for t in counted if t.sharpe is not None]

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
