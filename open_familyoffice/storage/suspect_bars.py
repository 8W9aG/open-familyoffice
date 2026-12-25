"""Suspect-bar robustness diagnostic for paper-trade futures strategies (#3051).

Data-quality checks flag large daily moves and suspect splits without changing the main
backtest. When a strategy reaches ``paper trade`` and reads futures, this diagnostic
reruns the rule with flagged futures bars replaced by the previous unflagged close:

- **(a) all flagged:** every flagged bar across the strategy's futures is flattened to the
  previous close (no move).
- **(b) unconfirmed only:** a flagged bar is flattened only when no registered peer moved
  the same way by at least :data:`CONFIRM_RATIO` of the move.

It reports the annualised Sharpe ratio over bills, the deflated Sharpe ratio (DSR), and the
verdict for both reruns as a non-gating warning check.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from datetime import date, datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.bootstrap_blocks.harness_gap import price_gap_test
from open_familyoffice.evaluation import evaluation
from open_familyoffice.evaluation.benchmarks import CASH, named_runs
from open_familyoffice.evaluation.evaluation import Check
from open_familyoffice.evaluation.harness_checks import _versus
from open_familyoffice.evaluation.verdict import Case, judge, mean_gross
from open_familyoffice.graph import edges
from open_familyoffice.phases.simulated import Rerun, Suspect, Unsimulated
from open_familyoffice.site import labels
from open_familyoffice.storage.suspect_data import (
    CONFIRM_RATIO,
    PEERS,
    flagged_bars,
    is_confirmed,
    peer_returns,
    peer_sources,
    replace_bars,
    unconfirmed_dates,
)
from open_familyoffice.units import Registry, Source, Strategy

if TYPE_CHECKING:
    from open_familyoffice.evaluation.harness import Family, FamilyOf, Records, Settings
    from open_familyoffice.strategies import Targets

WARNING = f"{evaluation.WARNING} (#3051)"
YEAR = 365.25  # calendar days a year, matching scripts/backtest.py
__all__ = [
    "CONFIRM_RATIO", "PEERS", "Outcome", "checks", "flagged_bars",
    "is_confirmed", "judged_checks", "judged_rerun", "peer_returns", "peer_sources", "prepared",
    "replace_bars", "simulated", "unconfirmed_dates",
]  # fmt: skip


@dataclass(frozen=True)
class Outcome:
    """Result of one suspect-bar rerun.

    Attributes:
        replaced: Total futures bars flattened across the strategy's futures.
        sharpe: Annualised Sharpe ratio over bills (Lo-adjusted, matching the record), or None.
        dsr: Deflated Sharpe ratio over the strategy's family, or None.
        verdict: The evaluator's verdict on the modified series.
    """

    replaced: int
    sharpe: float | None
    dsr: float | None
    verdict: str


def _simulate_rerun(registry: Registry, records: Records, strategy: Strategy,
                    targets: Targets, at: datetime, settings: Settings,
                    replaced: int) -> Rerun:  # fmt: skip
    """The simulate phase of one rerun on modified records: its run and its benchmarks.

    Args:
        registry: The registry.
        records: Modified stored lines.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: Evaluation timestamp.
        settings: Evaluation settings.
        replaced: Number of futures bars replaced in ``records``.

    Returns:
        The rerun's runs (``simulated.Rerun``).
    """
    from open_familyoffice.evaluation import harness

    m = harness.strategy_market(registry, records, strategy, at, settings)
    pol = harness.strategy_policy(registry, strategy, records, targets, settings.feed)
    run = harness.simulate(m, pol, settings.venue, settings.capital, strategy.horizon,
                           maker=settings.maker, max_gross=strategy.leverage)  # fmt: skip
    return Rerun(replaced, run, named_runs(registry, records, strategy, m, at, settings))


def judged_rerun(rerun: Rerun, strategy: Strategy, at: datetime, settings: Settings,
                 family: Family | FamilyOf | None, oracle_ok: bool) -> Outcome:  # fmt: skip
    """The judge phase of one rerun: its verdict, Sharpe ratio and DSR (no recursion).

    Args:
        rerun: The rerun's runs.
        strategy: The strategy.
        at: Evaluation timestamp.
        settings: Evaluation settings.
        family: Other trials of the strategy's ledger family, or callable aligning them.
        oracle_ok: Whether the main run caught the look-ahead oracle.

    Returns:
        The rerun's :class:`Outcome`.
    """
    run, runs = rerun.run, rerun.benchmarks
    k, _ = edges.judged(strategy.edges, strategy.source, run.times)
    if callable(family):
        resolved = family(run.times[k:], run.returns[k:], run.bills[k:])
    elif family is not None:
        need = len(run.returns) - k
        rows = [row[k:] if len(row) > need else list(row) for row in family[0]]
        resolved = (rows, family[1])
    else:
        resolved = None
    held = runs[0]
    excess, gap = _versus(run, runs, settings, k)
    others, variance = resolved if resolved else ([], 0.0)
    n = len(run.returns) - k
    case = Case(
        "strategies", strategy.id, at.isoformat(), run.times[0], run.times[-1],
        [*others, list(run.returns[k:])], len(others), variance, held.returns[k:], excess,
        oracle_ok, strategy.model is not None, min(5, n), min(5, n - 1), settings.seed,
        exposure=mean_gross(run.held[k:]), sharpe_gap=gap,
        cash_benchmark=strategy.benchmark == CASH, bills=run.bills[k:], times=run.times[k:],
        gap_test=price_gap_test(run, runs, settings, k),
    )  # fmt: skip
    judged = judge(case)
    start, end = datetime.fromisoformat(run.times[0]), datetime.fromisoformat(run.times[-1])
    years = (end - start).total_seconds() / (YEAR * 86400.0)
    sr = labels.summary(run.returns, years, run.bills)["sharpe"]
    sharpe = None if math.isnan(sr) else sr
    dsr = judged.metrics["dsr"].value if "dsr" in judged.metrics else None
    return Outcome(rerun.replaced, sharpe, dsr, judged.verdict)


def _apply(
    records: Records, futures: Mapping[str, Source], by_ticker: Mapping[str, AbstractSet[date]]
) -> dict[Source, Sequence[dict[str, Any]]]:
    """Return a copy of ``records`` with each ticker's ``by_ticker`` dates flattened.

    Args:
        records: Original stored lines.
        futures: Each futures ticker's primary price source.
        by_ticker: Dates to replace per ticker.

    Returns:
        Updated records mapping.
    """
    out = dict(records)
    for ticker, dates in by_ticker.items():
        src = futures[ticker]
        out[src] = replace_bars(records[src], dates)
    return out


def _simulate_both(registry: Registry, records: Records, futures: Mapping[str, Source],
                   strategy: Strategy, targets: Targets, at: datetime, settings: Settings,
                   flagged: Mapping[str, Sequence[tuple[datetime, float]]]
                   ) -> tuple[Rerun, Rerun]:  # fmt: skip
    """The simulate phase of both suspect-bar modes, (a) and (b), on a futures strategy.

    Args:
        registry: The registry.
        records: Stored lines (after bad-print cleaning).
        futures: Each futures ticker's primary price source.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: Evaluation timestamp.
        settings: Evaluation settings.
        flagged: Precomputed flagged bars per futures ticker.

    Returns:
        Mode (a)'s rerun, then mode (b)'s, which is the same one when no peer confirms a bar.
    """
    all_dates = {t: {dt.date() for dt, _ in bars} for t, bars in flagged.items()}
    total_flagged = sum(len(ds) for ds in all_dates.values())
    peers = {t: peer_returns(registry, records, t, at) for t in flagged}
    unconf_dates = unconfirmed_dates(flagged, peers)
    unconf_count = sum(len(ds) for ds in unconf_dates.values())
    rerun_a = _simulate_rerun(registry, _apply(records, futures, all_dates), strategy, targets,
                              at, settings, total_flagged)  # fmt: skip
    if unconf_dates == all_dates:
        return rerun_a, rerun_a
    rerun_b = _simulate_rerun(registry, _apply(records, futures, unconf_dates), strategy,
                              targets, at, settings, unconf_count)  # fmt: skip
    return rerun_a, rerun_b


def _fmt(outcome: Outcome) -> str:
    """Format one :class:`Outcome` for a check reason.

    Args:
        outcome: The rerun outcome.

    Returns:
        Compact summary of replaced bars, Sharpe ratio, DSR, and verdict.
    """
    sr = "n/a" if outcome.sharpe is None else f"{outcome.sharpe:.2f}"
    dsr = "n/a" if outcome.dsr is None else f"{outcome.dsr:.3f}"
    return f"{outcome.replaced} replaced -> Sharpe {sr}, DSR {dsr}, verdict {outcome.verdict}"


def _futures(registry: Registry, firsts: Mapping[str, Source],
             strategy: Strategy) -> dict[str, Source]:  # fmt: skip
    """Each futures ticker that the strategy trades, with its primary price source.

    Args:
        registry: The registry.
        firsts: Each strategy ticker's primary price source.
        strategy: The strategy.

    Returns:
        The futures tickers' sources, in the strategy's order.
    """
    return {t: firsts[t] for t in strategy.tickers if registry.tickers[t].contract is not None}


def prepared(registry: Registry, records: Records, firsts: Mapping[str, Source],
             strategy: Strategy, at: datetime, settings: Settings) -> Suspect | None:  # fmt: skip
    """The simulate phase's first part: the futures and their flagged bars, with no rerun.

    Args:
        registry: The registry.
        records: Stored lines (after bad-print cleaning).
        firsts: Each strategy ticker's primary price source.
        strategy: The strategy.
        at: Evaluation timestamp.
        settings: Evaluation settings.

    Returns:
        The diagnostic with no reruns yet, or None for a strategy that trades no future.
    """
    futures = _futures(registry, firsts, strategy)
    if not futures:
        return None
    flagged = flagged_bars(records, futures, at, strategy.horizon, settings.bad_tick_sigmas)
    return Suspect(tuple(futures), sum(len(bars) for bars in flagged.values()))


def simulated(registry: Registry, records: Records, firsts: Mapping[str, Source],
              strategy: Strategy, targets: Targets, at: datetime,
              settings: Settings) -> Suspect | None:  # fmt: skip
    """The simulate phase in full: the flagged bars, and both reruns when any is flagged.

    Args:
        registry: The registry.
        records: Stored lines (after bad-print cleaning).
        firsts: Each strategy ticker's primary price source.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: Evaluation timestamp.
        settings: Evaluation settings.

    Returns:
        The diagnostic's runs, or None for a strategy that trades no future.
    """
    futures = _futures(registry, firsts, strategy)
    if not futures:
        return None
    flagged = flagged_bars(records, futures, at, strategy.horizon, settings.bad_tick_sigmas)
    total = sum(len(bars) for bars in flagged.values())
    if not total:
        return Suspect(tuple(futures), 0)
    both = _simulate_both(registry, records, futures, strategy, targets, at, settings, flagged)
    return Suspect(tuple(futures), total, both)


def judged_checks(suspect: Suspect | None, strategy: Strategy, at: datetime,
                  settings: Settings, family: Family | FamilyOf | None, oracle_ok: bool,
                  verdict: str) -> tuple[Check, ...]:  # fmt: skip
    """The judge phase: the non-gating suspect-bar check of a paper-trade futures strategy.

    Args:
        suspect: The simulate phase's diagnostic (:func:`prepared` or :func:`simulated`).
        strategy: The strategy.
        at: Evaluation timestamp.
        settings: Evaluation settings.
        family: Other trials of the strategy's family.
        oracle_ok: Whether the main run caught the look-ahead oracle.
        verdict: The main run's verdict.

    Returns:
        A single-element tuple with the diagnostic check, or empty when not applicable.

    Raises:
        Unsimulated: The verdict is "paper trade" and bars are flagged, but the diagnostic
            holds no reruns.
    """
    if verdict != "paper trade" or suspect is None:
        return ()
    if not suspect.flagged:
        names = ", ".join(suspect.futures)
        msg = f"{WARNING}: 0 flagged bars across {names}; no rerun needed"
        return (Check("suspect bars", True, msg),)
    if not suspect.reruns:
        raise Unsimulated(f"{strategy.id}: the suspect-bar reruns were not simulated")
    a, b = (judged_rerun(r, strategy, at, settings, family, oracle_ok) for r in suspect.reruns)
    passed = a.verdict == "paper trade" and b.verdict == "paper trade"
    reason = (
        f"{WARNING}: {suspect.flagged} flagged futures bars; "
        f"(a) all flattened: {_fmt(a)}; (b) unconfirmed only: {_fmt(b)}"
    )
    return (Check("suspect bars", passed, reason),)


def checks(
    registry: Registry, records: Records, firsts: Mapping[str, Source],
    strategy: Strategy, targets: Targets, at: datetime, settings: Settings,
    family: Family | FamilyOf | None, oracle_ok: bool, verdict: str,
) -> tuple[Check, ...]:  # fmt: skip
    """Non-gating suspect-bar diagnostic check for paper-trade futures strategies (#3051).

    Both phases at once: it simulates the reruns only for a verdict of "paper trade".

    Args:
        registry: The registry.
        records: Stored lines (after bad-print cleaning).
        firsts: Each strategy ticker's primary price source.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: Evaluation timestamp.
        settings: Evaluation settings.
        family: Other trials of the strategy's family.
        oracle_ok: Whether the main run caught the look-ahead oracle.
        verdict: The main run's verdict.

    Returns:
        A single-element tuple with the diagnostic check, or empty when not applicable.
    """
    if verdict != "paper trade":
        return ()
    found = simulated(registry, records, firsts, strategy, targets, at, settings)
    return judged_checks(found, strategy, at, settings, family, oracle_ok, verdict)
