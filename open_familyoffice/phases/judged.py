"""Which of a unit's two records counts: its evaluation on the Volume, or its repo backtest (#3942).

A unit can have an evaluation in the store and a recorded backtest in ``backtests/``. The one
judged under the newer version of the decision rule (``verdict.PROTOCOL_VERSION``) counts. With
the same version, the later one counts. A record with no known version is older than any record
with one. The site's pages, the index, the ranking and the climb's labels all use
:func:`choose`, so they show one verdict.

A backtest's ``run`` is the time its data is as of, and a rejudge keeps it. So the version
comes from the record, and not from the time.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

from open_familyoffice.backtests import Recorded, context_fingerprint
from open_familyoffice.costs.contracts import moving_rolls, reads_future
from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.verdict import PROTOCOL, PROTOCOL_VERSION, applies
from open_familyoffice.units import HOURLY


class StaleVerdictError(ValueError):
    """A page would show a verdict from an older decision rule than its repo record's."""


@dataclass(frozen=True)
class Choice:
    """The record that counts for one unit.

    Attributes:
        record: The evaluation, when it counts. None when the repo's record counts, or when
            there is no evaluation.
        old: The evaluation that the repo's record replaces, or None.
        protocol: The version of the rule that judged the evaluation, or None when unknown.
        repo: The version that judged the repo's record, or None when unknown.
    """

    record: Evaluation | None
    old: Evaluation | None
    protocol: int | None
    repo: int | None

    def without_rows(self) -> Choice:
        """The choice with each evaluation's summary only.

        Returns:
            The same choice, whose evaluations have no value for each period
            (:func:`without_rows`).
        """
        return replace(self, record=without_rows(self.record), old=without_rows(self.old))


def without_rows(record: Evaluation | None) -> Evaluation | None:
    """An evaluation without the values that it has for each period (#5018).

    These values are almost all of a record's memory. The site's build holds one record for
    each unit, so with them it held 2.8 GiB for the strategies alone.

    Args:
        record: The evaluation, or None.

    Returns:
        The evaluation with its metrics, checks and verdict, and with no series, bills,
        members' returns, trades or exposures. None for None.
    """
    if record is None:
        return None
    return replace(record, series=(), bills=(), members={}, trades=(), exposures=())


def applied(version: int, registry: Any, unit: Any) -> int:
    """The newest version up to ``version`` that changed the rule for a unit.

    Args:
        version: The version of the rule at the time of the judgment.
        registry: The registry.
        unit: The strategy or the portfolio.

    Returns:
        The version from ``verdict.applies`` for a strategy, and ``version`` for a portfolio.
    """
    if hasattr(unit, "holdings"):
        return applies(
            True,
            version,
            futures=True,
            moving=True,
            chosen=getattr(unit, "chosen_by_results", None) is not None,
        )
    return applies(
        bool(unit.edges),
        version,
        futures=reads_future(registry, unit),
        hourly=unit.horizon == HOURLY,
        moving=bool(moving_rolls(registry, unit)),
    )


def repo_protocol(kept: Recorded | None, registry: Any, unit: Any) -> int | None:
    """The version of the decision rule that judged a recorded backtest.

    A strategy's record holds the version inside its context's hash. So this compares the
    hash at each version, newest first. A portfolio's record holds the version itself.

    Args:
        kept: The recorded backtest, or None.
        registry: The registry, or None.
        unit: The strategy or the portfolio.

    Returns:
        The version, or None when the record doesn't tell it: there is no record or no
        registry, the portfolio's record is older than #3942, or the costs changed since.
    """
    if kept is None or registry is None:
        return None
    if hasattr(unit, "holdings"):
        found = kept.record.get(PROTOCOL)
        return None if found is None else applied(int(found), None, unit)
    context = kept.record.get("context")
    for version in range(PROTOCOL_VERSION, 0, -1):
        if context == context_fingerprint(registry, unit, version):
            return applied(version, registry, unit)
    return None


def evaluation_protocol(record: Evaluation, registry: Any, unit: Any) -> int | None:
    """The version of the decision rule that judged an evaluation, as it applies to the unit.

    Args:
        record: The evaluation.
        registry: The registry, or None.
        unit: The strategy or the portfolio.

    Returns:
        The version, or None with no registry, or for an evaluation from before #3942.
    """
    stamped = record.metrics.get(PROTOCOL)
    if stamped is None or registry is None:
        return None
    return applied(int(stamped.value), registry, unit)


def choose(record: Evaluation | None, kept: Recorded | None, registry: Any, unit: Any) -> Choice:
    """Choose between a unit's latest evaluation and its recorded backtest.

    Args:
        record: The store's latest evaluation, or None.
        kept: The recorded backtest, or None.
        registry: The registry, or None. With None, no version is known, so the time decides.
        unit: The strategy or the portfolio.

    Returns:
        The choice.
    """
    repo = repo_protocol(kept, registry, unit)
    if record is None:
        return Choice(None, None, None, repo)
    protocol = evaluation_protocol(record, registry, unit)
    if kept is None:
        return Choice(record, None, protocol, None)
    # A tie on the version and the time goes to the evaluation, which counts the ledger's trials.
    ours = (protocol or 0, datetime.fromisoformat(record.at))
    theirs = (repo or 0, datetime.fromisoformat(kept.run))
    return Choice(record, None, protocol, repo) if ours >= theirs else Choice(
        None, record, protocol, repo)  # fmt: skip


def check(found: Mapping[str, Choice]) -> None:
    """Fail when a unit would show a verdict from an older rule than its repo record's.

    :func:`choose` never gives such a choice. This stops the build if a later change does.

    Args:
        found: Each unit's choice, by its id.

    Raises:
        StaleVerdictError: At least one unit would. The message names them.
    """
    behind = [f"{unit} (protocol {c.protocol or 'unknown'}, and {c.repo} in the repo)"
              for unit, c in sorted(found.items())
              if c.record is not None and (c.protocol or 0) < (c.repo or 0)]  # fmt: skip
    if behind:
        raise StaleVerdictError(f"the site would show an out-of-date verdict: {', '.join(behind)}")
