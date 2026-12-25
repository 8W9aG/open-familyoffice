"""Evaluate each strategy on the Volume for each version of it, with no one running it (#876).

The maintainer decided on 2026-11-29 that a strategy is run automatically when no evaluation
exists for it. A version is the strategy's fingerprint (:func:`backtests.fingerprint`): its
tickers, datasets, horizon, parameters and rule, or its code. A prelive or live strategy is
evaluated when the store has neither an evaluation nor a recorded failure for its fingerprint.
So each version is one trial in the ledger (#7), and a run with no change adds none.

An evaluation from before a change to the decision rule is out of date. A run evaluates live
strategies first, then alternates new and out-of-date prelive ones (``phases.out_of_date``,
#3954, #4327). It judges from the cached simulation where that still fits, and replaces the
version's trial, so the family's count stays as it was.

``scripts/modal_app.py``'s ``evaluate_new`` calls :func:`run` each hour, after the tick:

- A strategy with a series that the tick hasn't pulled yet is skipped, and isn't a trial.
  It runs on a later tick, when its data is there.
- An evaluation that raises is recorded as a failure, with its fingerprint and reason
  (:class:`Evaluations`). It isn't retried until the strategy changes, and the others go on.
  An out-of-date evaluation that fails is also retried after the next change to the rule.
- At most ``cap`` strategies run each time, and none starts after the time budget. The rest
  wait for the next run.
"""

from __future__ import annotations

import dataclasses
import statistics
import time
from collections.abc import Callable
from datetime import datetime
from functools import partial
from itertools import chain, zip_longest
from pathlib import Path
from typing import Any

from open_familyoffice.backtests import fingerprint
from open_familyoffice.betting import betting, event_replay
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.data import kalshi_matches
from open_familyoffice.data.markets import football
from open_familyoffice.evaluation.evaluation import Evaluation
from open_familyoffice.evaluation.harness import Family, FamilyOf, Settings, evaluated
from open_familyoffice.evaluation.stats.metrics import sharpe_ratio
from open_familyoffice.evaluation.trials import Ledger
from open_familyoffice.evaluation.verdict import PROTOCOL_VERSION, over_bills
from open_familyoffice.phases import simulated, strategy_phases
from open_familyoffice.phases.out_of_date import newest_fit, out_of_date
from open_familyoffice.schedule import DAILY
from open_familyoffice.store.store import Store
from open_familyoffice.strategies import harness_series, records, targets_for
from open_familyoffice.units import LIVE, PRELIVE, Registry, Strategy

FAILURES = "failures"  # the folder of each unit's failed evaluations, beside evaluations/
CAP = 3  # the most strategies evaluated in one run
BUDGET = 40 * 60  # seconds after which a run starts no other strategy, under Modal's hour
VENUE = "ibkr-us-stocks"  # the cost model, as evaluate_strategy charges by default
REGIME = "uk"  # the tax regime, as evaluate_strategy applies by default


class Evaluations(Store):
    """The store, with each strategy's failed evaluations beside its evaluations."""

    def fail(self, unit: str, at: datetime, version: str, reason: str) -> None:
        """Keep one failed evaluation of a strategy.

        Args:
            unit: The strategy's id.
            at: When it failed.
            version: The strategy's fingerprint when it failed.
            reason: The error, cut to 300 characters.
        """
        self._append(Path(FAILURES) / "strategies" / f"{unit}.jsonl",
                     {"at": at.isoformat(), "fingerprint": version,
                      "reason": reason[:300], "protocol": PROTOCOL_VERSION})  # fmt: skip

    def failures(self, unit: str) -> list[dict[str, Any]]:
        """Every failed evaluation of a strategy, oldest first.

        Args:
            unit: The strategy's id.

        Returns:
            Each failure's ``at``, ``fingerprint``, ``reason`` and, since #3954, ``protocol``.
        """
        return self._lines(Path(FAILURES) / "strategies" / f"{unit}.jsonl")

    def latest(self, unit: str, version: str) -> tuple[Evaluation | None, dict[str, Any] | None]:
        """The latest evaluation and the latest failure of a version of a strategy.

        Args:
            unit: The strategy's id.
            version: Its fingerprint.

        Returns:
            The two, each None when no evaluation or no failure has that fingerprint.
        """
        made = [e for e in self.evaluations("strategies", unit) if e.fingerprint == version]
        failed = [f for f in self.failures(unit) if f["fingerprint"] == version]
        return made[-1] if made else None, failed[-1] if failed else None


def failure(kind: str, unit: Any, store: Path, record: Any) -> dict[str, Any] | None:
    """A strategy's latest failed automatic evaluation, if it is newer than its evaluation (#894).

    Args:
        kind: The unit's kind.
        unit: The unit.
        store: The store folder.
        record: The unit's latest evaluation, or None.

    Returns:
        The failure's ``at`` and ``reason``, and ``changed``: True when the strategy has
        changed since, so it will be tried again. None when there is no newer failure.
    """
    if kind != "strategies":
        return None
    found = Evaluations(store).failures(unit.id)
    if not found or (record is not None and record.at >= found[-1]["at"]):
        return None
    last = found[-1]
    return {"at": last["at"], "reason": last["reason"],
            "changed": last["fingerprint"] != fingerprint(unit)}  # fmt: skip


def evaluate_one(registry: Registry, store: Store, unit: Strategy, now: datetime,
                 venue: str = VENUE, regime: str = REGIME) -> Evaluation:  # fmt: skip
    """Put a strategy through the harness, stamp its fingerprint, and record it.

    The ``evaluate`` command and :func:`run` both call it, so a deliberate rerun and an
    automatic one record the same thing.

    Args:
        registry: The registry.
        store: The store.
        unit: The strategy.
        now: The evaluation's time.
        venue: The cost model's venue, a key of ``costs.VENUES``.
        regime: The tax regime's code.

    Returns:
        The evaluation.

    Raises:
        ValueError: The strategy has neither a rule nor code.
    """
    earlier = _earlier(store, unit)
    sim, settings = None, Settings(VENUES[venue], regime, graphs=store.graph)
    if betting.is_betting(registry, unit):
        step = betting.step_for(unit)
        if step is None:
            raise ValueError(f"{unit.id} has no betting step() in strategies/")
        divisions = [registry.tickers[t].sources[0].symbol for t in unit.tickers]
        matches = betting.load_matches(store.root, divisions, now)
        result = betting.evaluate(
            unit,
            matches,
            step,
            now,
            # DAILY is the default of records(), so a mutant that drops it is equivalent.
            bill_records=store.records(RISK_FREE, DAILY),  # pragma: no mutate
            family=earlier,
        )
    elif event_replay.is_contracts(registry, unit):
        result = _contracts(registry, store, unit, now, earlier, regime)
    else:
        code = targets_for(unit)
        if code is None:
            raise ValueError(f"{unit.id} has no rule, and no code in strategies/")
        sim, result = evaluated(registry, records(registry, store, [unit]), unit, code, now,
                                settings, family=earlier)  # fmt: skip
    result = _record(store, unit, result, now)
    if sim is not None:
        _keep(sim, registry, store, unit, settings)
    return result


def _earlier(store: Store, unit: Strategy) -> FamilyOf | None:
    """The other trials of a strategy's family, without the trial that this run replaces.

    Args:
        store: The store, whose root holds the ledger.
        unit: The strategy.

    Returns:
        As :func:`trials_before`. None for a passive strategy: a reference is no trial (#3933).
    """
    if unit.passive is not None:
        return None
    ledger, family = Ledger(store.root), unit.family or unit.id  # a revision's root (#1217)
    return trials_before(ledger, family, ledger.number(family, unit.id, fingerprint(unit)))


def _record(store: Store, unit: Strategy, result: Evaluation, now: datetime) -> Evaluation:
    """Keep an evaluation, stamped with the strategy's fingerprint, and its trial.

    Args:
        store: The store.
        unit: The strategy.
        result: The evaluation.
        now: When it ran.

    Returns:
        The evaluation as kept.
    """
    version = fingerprint(unit)
    result = dataclasses.replace(result, fingerprint=version)
    store.evaluate(result)
    if unit.passive is None:
        Ledger(store.root).add(unit.id, [(t, r) for t, r, _ in result.series], now,
                               parameters=dict(unit.parameters), version=version,
                               family=unit.family or unit.id)  # fmt: skip
    return result


def judge_again(registry: Registry, store: Store, unit: Strategy, now: datetime,
                old: Evaluation) -> Evaluation:  # fmt: skip
    """Judge a strategy under the current decision rule, and record it (#3954).

    Args:
        registry: The registry.
        store: The store.
        unit: The strategy.
        now: The run's time.
        old: The out-of-date evaluation. The new one never reads older data.

    Returns:
        The evaluation: from a cached simulation when one fits, or else from a full run.
    """
    settings = Settings(VENUES[VENUE], REGIME)  # pragma: no mutate, equivalent: the default regime
    root, since = store.root / simulated.SIMULATIONS, datetime.fromisoformat(old.at)
    found = newest_fit(registry, unit, root, settings, since)
    if found is None:
        return evaluate_one(registry, store, unit, now)
    sim = found.simulated
    try:
        result = strategy_phases.judged_strategy(sim, registry, unit, sim.at, found.settings,
                                                 _earlier(store, unit))  # fmt: skip
    except simulated.Unsimulated:  # a new "paper trade" needs its suspect-bar reruns (#3051)
        return evaluate_one(registry, store, unit, now)
    return _record(store, unit, result, now)


def _keep(sim: simulated.Simulated, registry: Registry, store: Store, unit: Strategy,
          settings: Settings) -> None:  # fmt: skip
    """Cache a strategy's simulation under the store's root, so a change to the judging can read it.

    On Modal the store is the Volume, so any machine can make the record from it (#3216). Only
    a registered strategy is kept, because the cache's key comes from the registry.

    Args:
        sim: The simulate phase's bundle.
        registry: The registry.
        store: The store.
        unit: The strategy.
        settings: The evaluation's settings. The graph reader is left out, because only the
            simulate phase reads it, and the cache can't compare it.
    """
    if registry.strategies.get(unit.id) == unit:
        simulated.keep(sim, registry, dataclasses.replace(settings, graphs=None),
                       store.root / simulated.SIMULATIONS)  # fmt: skip


def _contracts(registry: Registry, store: Store, unit: Strategy, now: datetime,
               family: FamilyOf | None, regime: str = REGIME) -> Evaluation:  # fmt: skip
    """Replay a prediction-market strategy on its series' contracts in the store (#1496).

    Args:
        registry: The registry.
        store: The store, with each series' markets.
        unit: The strategy.
        now: The evaluation's time.
        family: The family's earlier trials.
        regime: The tax regime's code.

    Returns:
        The evaluation.

    Raises:
        ValueError: The strategy has no ``step`` in strategies/.
    """
    step = event_replay.step_for(unit)
    if step is None:
        raise ValueError(f"{unit.id} has no contract step() in strategies/")
    sources = event_replay.series_of(registry, unit)
    contracts = event_replay.load(
        store,
        sources,
        now,
        event_replay.venues_of(registry, [unit]),
        event_replay.event_times(store, registry, [unit]),
    )
    # DAILY is the default of records(), so a mutant that drops it is equivalent.
    bills = store.records(RISK_FREE, DAILY)  # pragma: no mutate
    signals = event_replay.signal_records(store, unit)
    return event_replay.evaluate(unit, contracts, step, now, bill_records=bills, family=family,
                                 signals=signals, regime=regime)  # fmt: skip


def trials_before(ledger: Ledger, family: str, without: int | None = None) -> FamilyOf:
    """The ledger's earlier trials of a family, as ``evaluate`` deflates for them (#956).

    Args:
        ledger: The trial ledger.
        family: The family: the strategy's ``family``, or its id when it has none.
        without: The number of the trial that the run replaces, or None (#3954).

    Returns:
        A function of a run's times, returns and bills. It gives the earlier trials' returns
        on those times and the variance of every trial's Sharpe ratio, the run's own
        included. With bills, each ratio is over them (#1562). It gives None when the
        family has no earlier trial.
    """

    def family_on(
        times: tuple[str, ...], returns: tuple[float, ...], bills: tuple[float, ...] = ()
    ) -> Family | None:
        """The earlier trials on a run's times, and the variance of the trials' ratios.

        Args:
            times: The run's times.
            returns: The run's returns.
            bills: The run's bill return each period, or empty for none.

        Returns:
            The family, or None with no earlier trial.
        """
        rows, ratios = ledger.on_times(family, times, without)
        if not rows:
            return None
        if bills:  # the stored ratios are raw, so take each trial's own series over the bills
            over = dict(zip(times, bills, strict=True))
            ratios = ledger.excess_sharpes(family, over, without)
        own = sharpe_ratio(over_bills(returns, bills))
        ratios = [*ratios, *([own] if own is not None else [])]
        return rows, statistics.variance(ratios) if len(ratios) > 1 else 0.0

    return family_on


def missing(registry: Registry, store: Store, unit: Strategy) -> list[str]:
    """The series of a strategy that the store has no line of yet, other than the cash's rates.

    Args:
        registry: The registry.
        store: The store.
        unit: The strategy.

    Returns:
        Each such series as ``<dataset>/<symbol>``. The bill rate and a pair's short rates are
        optional (``strategies.harness_series``, #461, #1081).
    """
    if betting.is_betting(registry, unit):
        tables = [registry.tickers[t].sources[0] for t in unit.tickers]
        absent = [s for s in tables if not football.has(store.root, s.symbol)]
        absent += [s for s in unit.datasets if s.dataset == kalshi_matches.DATASET
                   and not kalshi_matches.has(store.root, s.symbol)]  # fmt: skip
        return [f"{s.dataset}/{s.symbol}" for s in absent]
    if event_replay.is_contracts(registry, unit):
        traded = event_replay.series_of(registry, unit)  # contracts have daily bars (#1495)
        absent = [s for s in traded if not store.bars(s)]
        absent += [s for s, lines in event_replay.signal_records(store, unit).items() if not lines]
        return [f"{s.dataset}/{s.symbol}" for s in absent]
    found, optional = records(registry, store, [unit]), harness_series(registry, unit)
    return [f"{s.dataset}/{s.symbol}" for s, lines in found.items()
            if s not in optional and not lines]  # fmt: skip


def run(registry: Registry, store: Evaluations, now: datetime, cap: int = CAP,
        budget: float = BUDGET, clock: Callable[[], float] = time.monotonic,
        evaluate_unit: Callable[..., Evaluation] = evaluate_one,
        again: Callable[..., Evaluation] = judge_again) -> dict[str, str]:  # fmt: skip
    """Evaluate live strategies first, then alternate new and out-of-date prelive ones.

    Args:
        registry: The registry.
        store: The store.
        now: The run's time.
        cap: The most strategies to evaluate.
        budget: Seconds after which no other strategy starts.
        clock: The clock the budget is measured on.
        evaluate_unit: Evaluates one strategy (:func:`evaluate_one`).
        again: Judges one out-of-date evaluation again (:func:`judge_again`).

    Returns:
        What happened to each strategy it looked at, by id: "evaluated: <verdict>",
        "skipped: ...", "failed: ...", or "waits: ..." past the cap or the budget. An
        out-of-date one's verdict is followed by the one before it.
    """
    report: dict[str, str] = {}
    started, ran = clock(), 0
    for unit, old in _due(registry, store):
        full = ran >= cap or clock() - started >= budget
        # Finding what is missing reads each series, so many waiting ones would take long.
        absent = [] if full else missing(registry, store, unit)
        if full:
            report[unit.id] = "waits: for the next run"
        elif absent:  # not pulled yet: no trial, and a later run tries again
            report[unit.id] = f"skipped: no data yet for {', '.join(absent)}"
        else:
            ran += 1
            work = evaluate_unit if old is None else partial(again, old=old)
            report[unit.id] = _attempt(registry, store, unit, now, work)
            if old is not None:
                report[unit.id] += f" (was {old.verdict})"
    return report


def _due(registry: Registry, store: Evaluations) -> list[tuple[Strategy, Evaluation | None]]:
    """The prelive and live strategies to evaluate, live first then new and out-of-date mixed.

    Args:
        registry: The registry.
        store: The store.

    Returns:
        Each strategy with the evaluation to judge again, or None for a version that was
        neither evaluated nor failed. Live strategies come first, new before out-of-date.
        Prelive new and out-of-date strategies alternate after them (#4327).
    """
    live_new: list[tuple[Strategy, Evaluation | None]] = []
    live_old: list[tuple[Strategy, Evaluation | None]] = []
    new: list[tuple[Strategy, Evaluation | None]] = []
    old: list[tuple[Strategy, Evaluation | None]] = []
    for unit in registry.strategies.values():
        if unit.status not in (PRELIVE, LIVE):
            continue
        record, failed = store.latest(unit.id, fingerprint(unit))
        is_live = unit.status == LIVE
        if record is None and failed is None:
            (live_new if is_live else new).append((unit, None))
        elif record is not None and out_of_date(registry, unit, record, failed):
            (live_old if is_live else old).append((unit, record))
    mixed = [pair for pair in chain.from_iterable(zip_longest(new, old)) if pair is not None]
    return live_new + live_old + mixed


def _attempt(registry: Registry, store: Evaluations, unit: Strategy, now: datetime,
             evaluate_unit: Callable[..., Evaluation]) -> str:  # fmt: skip
    """Evaluate one strategy, or record why it failed, without stopping the run.

    Args:
        registry: The registry.
        store: The store.
        unit: The strategy.
        now: The run's time.
        evaluate_unit: Evaluates one strategy.

    Returns:
        "evaluated: <verdict>", or "failed: <the error>".
    """
    try:
        return f"evaluated: {evaluate_unit(registry, store, unit, now).verdict}"
    except Exception as error:  # noqa: BLE001 (one strategy mustn't stop the others)
        reason = f"{type(error).__name__}: {error}"
        store.fail(unit.id, now, fingerprint(unit), reason)
        return f"failed: {reason}"[:300]
