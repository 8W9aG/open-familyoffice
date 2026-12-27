"""A strategy's evaluation in two phases: simulate, then judge (#3196).

:func:`simulated_strategy` runs everything that runs the policy or reads records: the strategy,
its search, its benchmarks, the look-ahead oracle and its reports. :func:`judged_strategy`
reads only that bundle (:class:`simulated.Simulated`): it computes the tax, the verdict, the
harness's own checks and the metrics. ``harness.evaluate`` is the two together, so a strategy
judged from a cached bundle gets the record that a full run gives.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime

from labinacan.progress import Stages

from open_familyoffice.bootstrap_blocks.harness_gap import price_gap_test
from open_familyoffice.costs import a_shares, fxcarry
from open_familyoffice.evaluation import (
    betas,
    factors,
    harness,
    in_market,
    out_of_sample,
    survivorship,
)
from open_familyoffice.evaluation.benchmarks import (
    CASH,
    competitor_check,
    named_runs,
    side_simulated,
)
from open_familyoffice.evaluation.evaluation import Estimate, Evaluation
from open_familyoffice.evaluation.harness import STAGES, Family, FamilyOf, Records, Settings
from open_familyoffice.evaluation.harness_checks import _excess, _versus, with_checks
from open_familyoffice.evaluation.oracle import Oracle
from open_familyoffice.evaluation.searched import searched
from open_familyoffice.evaluation.stats.fragility import for_strategy as fragility
from open_familyoffice.evaluation.stats.stress import excess_runs, report
from open_familyoffice.evaluation.verdict import Case, mean_gross
from open_familyoffice.graph import edges
from open_familyoffice.phases.reference import judged, untimed
from open_familyoffice.phases.simulated import Simulated
from open_familyoffice.storage import bad_prints, suspect_bars
from open_familyoffice.store import pointintime, quality
from open_familyoffice.strategies import Targets
from open_familyoffice.units import Registry, Strategy

COMPETITOR = "excess over competitor"  # the metric's name (#961)


def simulated_strategy(  # long-function: the run, then each probe and report, in order
    registry: Registry, records: Records, strategy: Strategy, targets: Targets, at: datetime,
    settings: Settings, stages: Stages | None = None,
) -> Simulated:  # fmt: skip
    """The simulate phase: run the strategy, its search, its benchmarks, oracle and reports.

    Args:
        registry: The registry.
        records: Each of the strategy's series' stored lines: its tickers' first sources and
            its other series.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: When the evaluation is made. Only what was known by then is used.
        settings: The venue, the tax regime, the capital and StepM's seed.
        stages: The evaluation's stages, which this says the first four of, or None for its
            own (#1120).

    Returns:
        The bundle. Its suspect-bar diagnostic holds no reruns yet (:func:`with_reruns`).
    """
    tickers = list(strategy.tickers)
    firsts = {t: registry.tickers[t].price_in(records) for t in tickers}
    records, dropped = bad_prints.cleaned(records, firsts)  # for the market and the feed (#2414)
    m = harness.strategy_market(registry, records, strategy, at, settings)
    stages = stages or Stages(len(STAGES))  # an evaluation can take minutes (#1120)
    stages.next(f"{strategy.id}: {STAGES[0]}")
    pol = harness.strategy_policy(registry, strategy, records, targets, settings.feed)
    run = harness.simulate(m, pol, settings.venue, settings.capital, strategy.horizon,
                           maker=settings.maker, max_gross=strategy.leverage)  # fmt: skip
    stages.next(f"{strategy.id}: {STAGES[1]}")
    found = searched(registry, records, strategy, m, settings, run.bills)  # #435, #485
    pm, pc = (found[2], found[3]) if found else ({}, ())
    # The benchmarks, on the same times and costs. StepM takes the primary benchmark (#961).
    held = (runs := named_runs(registry, records, strategy, m, at, settings))[0]
    stages.next(f"{strategy.id}: {STAGES[2]}")
    oracle = Oracle(tickers[0])
    probe = harness.strategy_policy(registry, strategy, records, oracle, settings.feed)
    any(probe(t, {}) and oracle.saw_future for t in m.times[:-1])  # pragma: no mutate, equivalent
    stages.next(f"{strategy.id}: {STAGES[3]}")
    side, head, tail, comp = side_simulated(registry, records, strategy, run, runs, m, at,
                                            settings)  # #961, #1184  # fmt: skip
    reports = (report(run, m, records, at, settings, held)
               | betas.report(run, held, m.times, records, at)
               | factors.report(run, m.times, records, at) | side | pm  # factors: #1842
               | fragility(run, m, records, registry, strategy, targets, settings))  # fmt: skip
    over = excess_runs(run, m, settings, strategy.horizon)
    over |= {COMPETITOR: comp[1]} if comp else {}
    checks = (tail + pc + quality.checks(registry, records, firsts, at, strategy.horizon,
              settings.bad_tick_sigmas) + bad_prints.checks(dropped)
              + pointintime.checks(settings.features, m) + fxcarry.check(m, run)
              + a_shares.access(m))  # fmt: skip
    survivor = survivorship.of(registry, records, tickers, [strategy], run.times, at)
    return Simulated(
        "strategies", strategy.id, at, run, runs, not oracle.saw_future, survivor, reports, over,
        comp[0] if comp else None, head, checks, edges.check(strategy.edges, settings.graphs, at),
        (found[0], found[1]) if found else None,
        suspect_bars.prepared(registry, records, firsts, strategy, at, settings),
    )  # fmt: skip


def with_reruns(sim: Simulated, registry: Registry, records: Records, strategy: Strategy,
                targets: Targets, at: datetime, settings: Settings) -> Simulated:  # fmt: skip
    """The bundle with the suspect-bar reruns simulated, for a verdict of "paper trade" (#3051).

    Args:
        sim: The bundle from :func:`simulated_strategy`.
        registry: The registry.
        records: The strategy's series' stored lines, as given to :func:`simulated_strategy`.
        strategy: The strategy.
        targets: Its ``targets`` function.
        at: When the evaluation is made.
        settings: The evaluation's settings.

    Returns:
        The bundle with the reruns.
    """
    firsts = {t: registry.tickers[t].price_in(records) for t in strategy.tickers}
    records, _ = bad_prints.cleaned(records, firsts)  # as the run's own records (#2414)
    found = suspect_bars.simulated(registry, records, firsts, strategy, targets, at, settings)
    return replace(sim, suspect=found)


def needs_reruns(sim: Simulated, strategy: Strategy, at: datetime, settings: Settings,
                 family: Family | FamilyOf | None) -> bool:  # fmt: skip
    """Whether the judge phase needs suspect-bar reruns that the bundle doesn't hold.

    Args:
        sim: The bundle.
        strategy: The strategy.
        at: When the evaluation is made.
        settings: The evaluation's settings.
        family: The other trials of its ledger family, as :func:`judged_strategy` takes them.

    Returns:
        True when bars are flagged, no rerun is held, and the verdict is "paper trade".
    """
    suspect = sim.suspect
    if suspect is None or not suspect.flagged or suspect.reruns:
        return False
    return _verdict(sim, strategy, at, settings, family) == "paper trade"


def _verdict(sim: Simulated, strategy: Strategy, at: datetime, settings: Settings,
             family: Family | FamilyOf | None) -> str:  # fmt: skip
    """The verdict alone, as :func:`judged_strategy` gives it.

    Args:
        sim: The bundle.
        strategy: The strategy.
        at: When the evaluation is made.
        settings: The evaluation's settings.
        family: The other trials of its ledger family.

    Returns:
        The verdict.
    """
    case, _ = _case(sim, strategy, at, settings, family)
    return judged(case, strategy).verdict


def _case(sim: Simulated, strategy: Strategy, at: datetime, settings: Settings,
          family: Family | FamilyOf | None) -> tuple[Case, Family | None]:  # fmt: skip
    """The verdict's case, and the family that it reads.

    Args:
        sim: The bundle.
        strategy: The strategy.
        at: When the evaluation is made.
        settings: The evaluation's settings.
        family: The other trials of its ledger family, as returns on this run's times, and
            the variance of the family's Sharpe ratios, or a function of the run's times,
            returns and bills that gives them (#956), or None for one trial.

    Returns:
        The case, and the family on the judged periods: the given one, or else the search's.
    """
    run = sim.run
    # On graph edges the verdict reads from k, after the build (#2744); the record from 0 (#2789).
    k, _ = edges.judged(strategy.edges, strategy.source, run.times)
    if callable(family):  # it aligns the other trials on the window's times itself
        given = family(run.times[k:], run.returns[k:], run.bills[k:])
    else:
        given = ([row[k:] for row in family[0]], family[1]) if family else None
    found = sim.search
    resolved = given or (([row[k:] for row in found[0]], found[1]) if found else None)  # #956
    excess, gap = _versus(run, sim.benchmarks, settings, k)  # the mean and the Sharpe gap (#2948)
    # With no family there is one trial, whose DSR is its PSR, which takes no variance.
    others, variance = resolved if resolved else ([], 0.0)  # pragma: no mutate, equivalent
    n = len(run.returns) - k  # the periods that the verdict reads
    case = Case("strategies", strategy.id, at.isoformat(), run.times[0], run.times[-1],
                [*others, list(run.returns[k:])], len(others), variance,
                sim.benchmarks[0].returns[k:], excess, sim.oracle_ok, strategy.model is not None,
                min(5, n), min(5, n - 1), settings.seed, exposure=mean_gross(run.held[k:]),
                sharpe_gap=gap, cash_benchmark=strategy.benchmark == CASH,
                bills=run.bills[k:], times=run.times[k:],
                gap_test=price_gap_test(run, sim.benchmarks, settings, k))  # #3583  # fmt: skip
    return case, resolved


def judged_strategy(sim: Simulated, registry: Registry, strategy: Strategy, at: datetime,
                    settings: Settings, family: Family | FamilyOf | None = None
                    ) -> Evaluation:  # fmt: skip
    """The judge phase: the tax, the verdict, the harness's own checks and the metrics.

    ``suspect_bars.judged_checks`` raises ``simulated.Unsimulated`` through it when the verdict
    is "paper trade", futures bars are flagged, and the bundle holds no reruns.

    Args:
        sim: The bundle from :func:`simulated_strategy`.
        registry: The registry.
        strategy: The strategy.
        at: When the evaluation is made.
        settings: The venue, the tax regime, the capital and StepM's seed.
        family: The other trials of its ledger family (:func:`_case`).

    Returns:
        The evaluation record, with the verdict and the harness's own checks.

    """
    run = sim.run
    case, resolved = _case(sim, strategy, at, settings, family)
    held = sim.benchmarks[0]
    series = tuple((run.times[i], run.returns[i], held.returns[i]) for i in range(len(run.times)))
    over = {name: Estimate(_excess(run, b, settings)) for name, b in sim.excess_over.items()}
    used = tuple(sum(abs(w) for w in h.values()) for h in run.held)
    found = replace(judged(case, strategy), series=series, bills=run.bills,
                    trades=harness.spells(run.held), exposures=used)  # fmt: skip
    e = with_checks(found, run, registry, list(strategy.tickers), settings,
                    {**sim.reports, **in_market.report(run, held), **over},
                    sim.survivor, strategy.leverage)  # fmt: skip
    rival = (competitor_check(sim.competitor, over[COMPETITOR].value),) if sim.competitor else ()
    suspect = suspect_bars.judged_checks(sim.suspect, strategy, at, settings, resolved,
                                         sim.oracle_ok, found.verdict)  # fmt: skip
    oos = ((out_of_sample.check(out_of_sample.split(strategy.source, series)),)
           if strategy.source is not None else ())  # fmt: skip
    _, window = edges.judged(strategy.edges, strategy.source, run.times)
    return untimed(replace(e, checks=e.checks + sim.head_checks + rival + sim.checks + suspect
                           + oos + window + sim.edge_checks))  # fmt: skip
