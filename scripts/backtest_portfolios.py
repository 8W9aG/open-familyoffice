"""Evaluate registered portfolios (#614), compare with 1/N, and save recorded backtests.

Runs ``portfolios.evaluated_portfolio`` on each registered portfolio and the 1/N baseline.
Logs every run to ``trials.Ledger``, computes #591 metrics, runs the #596 climb, and saves JSON.
The climb takes each strategy alone from the 1/N baseline's run, so no strategy runs again (#3199).
``--as-of record`` evaluates each portfolio at its record's ``run`` time (#3197). ``--jobs N``
evaluates the portfolios in ``N`` processes (``backtest_jobs``, #3198).
"""

from __future__ import annotations

import argparse
import faulthandler
import json
import math
import statistics
import sys
import time
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from labinacan.progress import Stages

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest as bt  # noqa: E402
import backtest_as_of  # noqa: E402
import backtest_jobs  # noqa: E402
from portfolio_record import portfolio_record as _portfolio_record  # noqa: E402

from open_familyoffice import backtests, cash, climb, crash, metrics, pool_score, units  # noqa: E402
from open_familyoffice.betting_portfolios import PRICES, held_kind, kind_of  # noqa: E402
from open_familyoffice.costs import VENUES  # noqa: E402
from open_familyoffice.harness import Settings  # noqa: E402
from open_familyoffice.phases import simulated  # noqa: E402
from open_familyoffice.portfolios import evaluated_portfolio  # noqa: E402
from open_familyoffice.store import Store  # noqa: E402
from open_familyoffice.strategies import records as strategy_records  # noqa: E402
from open_familyoffice.strategies import targets_for  # noqa: E402
from open_familyoffice.switching.regime import signals  # noqa: E402
from open_familyoffice.trials import Ledger  # noqa: E402
from open_familyoffice.units import Portfolio  # noqa: E402

ANN_DAYS = 252.0
CLIMB_RISK_ANN = 0.10  # 10%/yr risk target for the #596 pool-score greedy climb
CLIMB_CAP = 1.0  # unlevered capital cap L = 1.0


def _extra_stats(result: Any, bills: list[float]) -> dict[str, float]:
    """Compute #591 summary statistics from an Evaluation's return series and metrics.

    Args:
        result: Evaluation returned by ``evaluate_portfolio``.
        bills: Aligned daily bill returns.

    Returns:
        Dictionary of annualised return, vol, excess Sharpe, Sortino, drawdown, beta and overlap.
    """
    rets = [r for _t, r, _b in result.series]
    start, end = (datetime.fromisoformat(result.series[i][0]) for i in (0, -1))
    years = (end - start).days / bt.YEAR
    summ = bt.summary(rets, years)
    scale = math.sqrt(len(rets) / years)
    sr_ex = cash.excess_sharpe(rets, bills)
    try:
        sortino = metrics.sortino(rets)
        sort_est = (sortino.value * scale, (sortino.se or 0.0) * scale)
    except ValueError:  # no return below 0, as when the portfolio held nothing (#1383)
        sort_est = (math.nan, math.nan)
    m = result.metrics
    # Pull beta, down-beta, capital efficiency and overlap directly from harness metrics.
    return {
        "ann_ret": summ["a year"],
        "ann_vol": summ["volatility"],
        "sharpe_raw": summ["sharpe"],
        "excess_sharpe": sr_ex.value * scale,
        "excess_sharpe_se": (sr_ex.se or 0.0) * scale,
        "sortino": sort_est[0],
        "sortino_se": sort_est[1],
        "max_dd": summ["max drawdown"],
        "beta_bench": m["beta, benchmark"].value if "beta, benchmark" in m else math.nan,
        "down_beta": m["down beta, benchmark"].value if "down beta, benchmark" in m else math.nan,
        "beta_spy": m["beta, SPY"].value if "beta, SPY" in m else math.nan,
        "down_beta_spy": m["down beta, SPY"].value if "down beta, SPY" in m else math.nan,
        "turnover": m["turnover"].value if "turnover" in m else math.nan,
        "costs": m["costs"].value if "costs" in m else math.nan,
        "mean_gross": m["mean gross exposure"].value if "mean gross exposure" in m else math.nan,
        "time_in_market": m["time in market"].value if "time in market" in m else math.nan,
        "cap_eff": m["capital efficiency"].value if "capital efficiency" in m else math.nan,
        "cap_overlap": m["capital overlap"].value if "capital overlap" in m else math.nan,
    }


def _bills(recs: dict[Any, Any], result: Any) -> list[float]:
    """The bill return of each period of a portfolio's series, on its own times.

    Args:
        recs: Stored series records, with the bill rate's.
        result: The portfolio's evaluation.

    Returns:
        One bill return for each period of ``result.series``.
    """
    times = [datetime.fromisoformat(t) for t, _r, _b in result.series]
    bill_map = cash.bill_returns(recs.get(cash.RISK_FREE, ()), times)
    return [bill_map.get(t, 0.0) for t in times]


def by_day(series: list[tuple[str, float, float]]) -> dict[str, float]:
    """A portfolio's returns by calendar day, so that portfolios on other clocks line up (#1383).

    A crypto pool's bars start at 00:00 UTC and a stock pool's at 05:00 UTC. So the two
    never share a time, but they share most days.

    Args:
        series: The portfolio's ``(time, return, benchmark)`` triples, times in ISO 8601.

    Returns:
        Each return by its day, ``YYYY-MM-DD``.
    """
    return {t[:10]: r for t, r, _b in series}


def _compare_and_climb(
    recs: dict[Any, Any],
    evals: dict[str, Any],
    all_ids: list[str],
    strat_ids: list[str],
    alone: tuple[dict[str, pool_score.Member], tuple[str, ...]],
    ledger: Ledger,
    at: datetime,
) -> dict[str, Any]:
    """Compute #591 statistics, pairwise crash correlations and the #596 pool-score climb.

    Args:
        recs: Stored series records.
        evals: Map of portfolio id to Evaluation.
        all_ids: Ordered portfolio ids including the 1/N baseline.
        strat_ids: Strategy ids held in the pool.
        alone: Each strategy alone, as the climb's member, and the end of each of their
            periods. The 1/N baseline's run made them (:func:`_evaluate_one`, #3199).
        ledger: Trial ledger for logging climb steps.
        at: Evaluation timestamp.

    Returns:
        Dictionary of summary stats, correlations and climb entries.
    """
    stages = Stages(2)  # the pairs and the climb's bootstrap can take a minute (#1531)
    stages.next("statistics and pairwise correlations of the portfolios")
    # Each portfolio's bills on its own times: a crypto pool trades on days a stock pool doesn't.
    stats = {pid: _extra_stats(ev, _bills(recs, ev)) for pid, ev in evals.items()}
    # Pairwise all-period and worst-5% crash correlations across portfolios and 1/N, on the
    # days that both portfolios share.
    by_time = {pid: by_day(evals[pid].series) for pid in all_ids}
    pair_corr, pair_crash = {}, {}
    for a, b in ((a, b) for a in all_ids for b in all_ids if a < b):
        shared = sorted(by_time[a].keys() & by_time[b].keys())
        ra, rb = [by_time[a][t] for t in shared], [by_time[b][t] for t in shared]
        pair_corr[f"{a}__vs__{b}"] = statistics.correlation(ra, rb)
        pair_crash[f"{a}__vs__{b}"] = crash.crash_correlation(ra, rb)
    members, times = alone
    lbls = {
        s: json.loads((backtests.BACKTESTS / f"{s}.json").read_text())["verdict"] for s in strat_ids
    }
    stages.next("the #596 pool-score climb")
    cl, steps = climb.run(
        members,
        "pool-score-climb",
        at,
        CLIMB_RISK_ANN / math.sqrt(ANN_DAYS),
        CLIMB_CAP,
        lbls,
        reps=500,
        seed=0,
        factor=climb.factor_returns(recs, at, times),  # down beta breaks a tie (#609)
    )
    pool_score.record(ledger, "pool-score-climb", steps, at, agent="backtest_portfolios")
    return {"stats": stats, "pair_corr": pair_corr, "pair_crash": pair_crash, "climb": cl.to_dict()}


_WORKER: dict[str, Any] = {}  # a worker's registry, records, targets and settings (_load_worker)


def _load_worker(store_root: Path, strat_ids: list[str], settings: Settings) -> None:
    """Read the registry and the strategies' records once in a worker of ``--jobs`` (#3198).

    Args:
        store_root: The local store, filled with the strategies' daily series.
        strat_ids: The strategies that the portfolios hold.
        settings: Cost, tax and seed settings.
    """
    reg = units.load()
    held = [reg.strategies[s] for s in strat_ids]
    read = held + signals(reg.portfolios.values())  # and the regimes' conditions (#3126)
    _WORKER.update(reg=reg, settings=settings, targets={s.id: targets_for(s) for s in held},
                   recs=strategy_records(reg, Store(store_root), read))  # fmt: skip


Alone = tuple[dict[str, pool_score.Member], tuple[str, ...]]  # the climb's members and times


def _evaluate_one(task: tuple[Portfolio, datetime]) -> tuple[Any, float, Alone | None]:
    """Evaluate one portfolio in a worker that :func:`_load_worker` filled.

    Args:
        task: The portfolio, and when to evaluate it.

    Returns:
        The evaluation, the seconds that it took, and for the 1/N baseline each strategy
        alone as the climb's member, with the end of each period (``climb.members_of``,
        #3199). A registered portfolio gives None in its place.
    """
    (p, when), w, t0 = task, _WORKER, time.perf_counter()
    sim, ev = evaluated_portfolio(w["reg"], w["recs"], p, w["targets"], when, w["settings"])
    alone = None
    if p.id in w["reg"].portfolios:  # the 1/N baseline has no record to rejudge (#3196)
        simulated.keep(sim, w["reg"], w["settings"])
    else:
        alone = (climb.members_of(sim), tuple(sim.run.times))
    return ev, time.perf_counter() - t0, alone


def _evaluate_all(
    reg: units.Registry,
    recs: dict[str, Any],
    items: list[Portfolio],
    targets: dict[str, Any],
    settings: Settings,
    ledger: Ledger,
    at: datetime,
    times: Mapping[str, datetime] | None = None,
    jobs: int = 1,
    load: tuple[Path, list[str]] | None = None,
) -> tuple[dict[str, Any], dict[str, float], dict[str, Alone]]:
    """Evaluate every portfolio in ``items`` and record each trial in the ledger.

    Args:
        reg: Loaded registry.
        recs: Per-strategy market-data record maps.
        items: Portfolio units to evaluate.
        targets: Per-strategy target weights map.
        settings: Cost, tax and seed settings.
        ledger: Experiment ledger to record portfolio trials.
        at: Evaluation timestamp.
        times: Each portfolio's own evaluation time, by id, where it differs from ``at``.
        jobs: The number of processes (#3198). With 1, the portfolios are evaluated here.
        load: The store's root and the held strategies' ids, from which each worker reads
            the records again (:func:`_load_worker`). Needed when ``jobs`` is more than 1.

    Returns:
        Tuple of ``(evals, timings, alone)`` dictionaries keyed by portfolio id, in the order
        of ``items``. ``alone`` holds only the portfolios that aren't registered, such as the
        1/N baseline, with each strategy alone (:func:`_evaluate_one`). The ledger gets the
        trials in that order too, whatever ``jobs`` is.

    Raises:
        ValueError: ``jobs`` is more than 1 and ``load`` is None.
    """
    when = {p.id: (times or {}).get(p.id, at) for p in items}
    done: dict[str, tuple[Any, float, Alone | None]] = {}
    if jobs == 1:
        stages = Stages(len(items))  # each portfolio can take a minute or more (#1531)
        _WORKER.update(reg=reg, recs=recs, targets=targets, settings=settings)
        for p in items:
            stages.next(f"evaluating portfolio {p.id}")
            done[p.id] = _evaluate_one((p, when[p.id]))
    else:
        if load is None:
            raise ValueError("a pool of workers needs the store's root and the strategies' ids")
        for (p, _), result, error in backtest_jobs.run_tasks(
                [(p, when[p.id]) for p in items], _evaluate_one, jobs, "portfolios evaluated",
                initializer=_load_worker, initargs=(*load, settings)):  # fmt: skip
            if error is not None:
                raise error
            done[p.id] = result
    for p in items:
        ledger.add(p.id, [(t, r) for t, r, _b in done[p.id][0].series], when[p.id],
                   family=f"portfolio-{p.id}",
                   parameters={"weighting": p.weighting or "equal", "window": p.window or 0},
                   agent="backtest_portfolios")  # fmt: skip
    alone = {p.id: a for p in items if (a := done[p.id][2]) is not None}
    return ({p.id: done[p.id][0] for p in items}, {p.id: done[p.id][1] for p in items}, alone)


def chosen(registry: Any, only: Sequence[str] = ()) -> list[str]:
    """The portfolios to evaluate: every one that trades prices, or only the named ones.

    One run reads every series of its portfolios' strategies at one horizon. Two portfolios
    can read a series at two horizons, such as GLD hourly and daily, and then can't share a
    run (#840). Naming the portfolios lets a change re-record the ones it touches (#1352).

    Args:
        registry: The registry (``units.Registry``).
        only: The portfolios' ids, or none for every portfolio that trades prices.

    Returns:
        The ids, sorted.

    Raises:
        ValueError: A named id isn't a portfolio that trades prices.
    """
    portfolios = registry.portfolios
    every = sorted(p for p in portfolios if held_kind(registry, portfolios[p]) == PRICES)
    unknown = sorted(set(only) - set(every))
    if unknown:
        raise ValueError(f"not portfolios that hold no bets: {', '.join(unknown)}")
    return sorted(set(only)) if only else every


def run_all(store_root: Path, venue: str = "ibkr-us-stocks", regime: str = "uk",
            only: Sequence[str] = (), as_of: str | None = None,
            jobs: int = 1) -> dict[str, Any]:  # fmt: skip
    """Evaluate the registered portfolios, the 1/N baseline, and the #596 pool-score climb.

    Args:
        store_root: The local store, filled with the strategies' daily series.
        venue: Cost model venue key.
        regime: Tax regime code.
        only: The portfolios to evaluate (:func:`chosen`), or none for all of them.
        as_of: The ``--as-of`` value (``backtest_as_of.at``), or None for now. The baseline
            and the climb run at the newest of the portfolios' times.
        jobs: The number of processes that evaluate the portfolios (#3198).

    Returns:
        Summary dictionary of all portfolio evaluations, pairwise correlations and climb results.
    """
    stages = Stages(4)  # a run takes minutes, so it says where it is (#1120, #1531)
    stages.next("reading the strategies' records")
    reg = units.load()
    store, ledger = Store(store_root), Ledger(store_root)
    settings, now = Settings(VENUES[venue], regime, seed=0), datetime.now(UTC)
    pids = chosen(reg, only)  # with no bets or contracts (#1529)
    times = {p: backtest_as_of.at(as_of, backtests.PORTFOLIO_BACKTESTS / f"{p}.json", now)
             for p in pids}  # fmt: skip
    at = max(times.values(), default=now)
    strat_ids = list(dict.fromkeys(h.strategy for p in pids for h in reg.portfolios[p].holdings))
    strat_units = [reg.strategies[s] for s in strat_ids]
    recs = strategy_records(reg, store, strat_units + signals(reg.portfolios[p] for p in pids))
    targets = {s.id: targets_for(s) for s in strat_units}
    stages.next(f"evaluating {len(pids) + 1} portfolios")
    items = [*(reg.portfolios[p] for p in pids), equal_p := climb.one_over_n(strat_ids)]
    evals, timings, alone = _evaluate_all(reg, recs, items, targets, settings, ledger, at, times,
                                   jobs, (store_root, strat_ids))  # fmt: skip
    stages.next(f"writing {len(pids)} records to {backtests.PORTFOLIO_BACKTESTS}")
    backtests.PORTFOLIO_BACKTESTS.mkdir(parents=True, exist_ok=True)
    for pid in pids:
        text = backtests.dumps(_portfolio_record(reg, reg.portfolios[pid], evals[pid], times[pid]))
        (backtests.PORTFOLIO_BACKTESTS / f"{pid}.json").write_text(text)
        simulated.bind("portfolios", pid, times[pid], text)  # the record its cache made (#3196)
    all_ids = [*pids, equal_p.id]
    stages.next("comparing the portfolios and climbing the pool score")
    extra = _compare_and_climb(recs, evals, all_ids, strat_ids, alone[equal_p.id], ledger, at)
    verdicts = {pid: evals[pid].verdict for pid in all_ids}
    checks = {pid: [(c.name, c.passed, c.reason) for c in evals[pid].checks] for pid in all_ids}
    metrics = {
        pid: {k: {"value": v.value, "se": v.se} for k, v in evals[pid].metrics.items()}
        for pid in all_ids
    }
    return {
        **extra,
        "timings": timings,
        "verdicts": verdicts,
        "checks": checks,
        "all_metrics": metrics,
    }


def run_betting(store_root: Path, pid: str, venue: str = "ibkr-us-stocks", regime: str = "uk",
                as_of: str | None = None) -> Any:  # pragma: no cover (the store)  # fmt: skip
    """Evaluate one betting, contract or mixed portfolio, record its trial, and save its backtest.

    A betting portfolio (#1529) reads match tables. A contract portfolio reads Kalshi's
    contracts, as :func:`betting_portfolios.evaluate_contracts` does. A mixed portfolio reads
    each kind's data, and its price sleeves read their series (#1709).

    Args:
        store_root: The local store, with ``matches/<division>.jsonl``, the contracts' series
            or the price series, and DTB3's bill rates.
        pid: The portfolio's id.
        venue: The cost model's venue of the price sleeves.
        regime: The tax regime's code of the price sleeves.
        as_of: The ``--as-of`` value (``backtest_as_of.at``), or None for now.

    Returns:
        The evaluation.

    Raises:
        SystemExit: A strategy has no ``step`` function or no code, a division has no match
            file, the store has no matches, or the store has no bars of a series.
    """
    from open_familyoffice import betting_portfolios as bp
    from open_familyoffice.mixed_portfolios import evaluate_mixed

    reg, path = units.load(), backtests.PORTFOLIO_BACKTESTS / f"{pid}.json"
    unit, at = reg.portfolios[pid], backtest_as_of.at(as_of, path, datetime.now(UTC))
    kind = held_kind(reg, unit)
    settings = Settings(VENUES[venue], regime, seed=0)
    try:
        if kind == bp.MIXED:  # sleeves of each kind (#1709)
            ev = evaluate_mixed(reg, unit, Store(store_root), at, settings)
        elif kind == bp.CONTRACTS:
            ev = bp.evaluate_contracts(reg, unit, Store(store_root), at, regime=regime)
        else:
            ev = bp.evaluate_bets(reg, unit, Store(store_root), at)
    except ValueError as e:
        raise SystemExit(f"{pid}: {e}") from e
    Ledger(store_root).add(pid, [(t, r) for t, r, _b in ev.series], at, family=f"portfolio-{pid}",
                           parameters={"weighting": unit.weighting or "equal",
                                       "window": unit.window or 0},
                           agent="backtest_portfolios")  # fmt: skip
    backtests.PORTFOLIO_BACKTESTS.mkdir(parents=True, exist_ok=True)
    rec = _portfolio_record(reg, unit, ev, at)
    path.write_text(backtests.dumps(rec))
    return ev


def pull_held(store_root: Path, extra: Sequence[str] = ()) -> None:  # pragma: no cover (network)
    """Fill the store with every series that the portfolios' strategies read (#1040).

    It pulls through the shared cache of ``pullcache``, so a series is fetched once (#1093).

    Args:
        store_root: The local store.
        extra: More strategies to pull for, by id, such as a study's own portfolio (#1427).
    """
    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.event_contracts import events_of
    from open_familyoffice.pullcache import CACHE, pull_through, shared_store
    from open_familyoffice.schedule import DAILY, bar_horizon
    from open_familyoffice.strategies import harness_series, reads

    reg = units.load()
    held = {h.strategy for p in reg.portfolios.values() for h in p.holdings
            if kind_of(reg, reg.strategies[h.strategy]) == PRICES} | set(extra)  # fmt: skip
    plan = {}
    for unit in [*(reg.strategies[s] for s in sorted(held)), *signals(reg.portfolios.values())]:
        bars = bar_horizon(unit.horizon)
        plan |= {(source, bars): bars for source in reads(reg, unit)}
        plan |= {(rate, DAILY): DAILY for rate in harness_series(reg, unit)}  # #461, #1081
    others = [reg.strategies[h.strategy] for p in reg.portfolios.values() for h in p.holdings]
    plan |= {(s, DAILY): DAILY for s in events_of(reg, others).values()}  # (#2852)
    # The seed from the Modal Volume, when it can be read, runs under the pull's locks (#1108).
    print(pull_through(Store(store_root), shared_store(CACHE), FETCHERS, plan,
                       datetime.now(UTC), seed=bt.seed_cache))  # fmt: skip


def main() -> None:  # pragma: no cover
    """CLI entry point to evaluate portfolios and print a full #591 summary."""
    faulthandler.enable()  # a crash prints every thread's Python stack (#1771)
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, default=None,
                        help="the store; CACHE/portfolios by default (#1093)")  # fmt: skip
    parser.add_argument(
        "--out", type=Path, default=None, help="output path; CACHE/portfolios-summary.json"
    )
    parser.add_argument("--pull", action="store_true", help="fill the store from the network first")
    parser.add_argument("--only", action="append", default=[], metavar="ID",
                        help="evaluate only this portfolio; once for each (#1352)")  # fmt: skip
    parser.add_argument("--betting", default=None, metavar="ID",
                        help="record only this betting, contract or mixed portfolio "
                             "(#1529, #1709)")  # fmt: skip
    parser.add_argument("--jobs", type=int, default=1,
                        help="evaluate the portfolios in N processes (#3198)")  # fmt: skip
    backtest_as_of.add_option(parser)
    args = parser.parse_args()
    from open_familyoffice.pullcache import CACHE

    if args.betting:
        ev = run_betting(args.store or CACHE / "portfolios", args.betting, as_of=args.as_of)
        print(f"{args.betting}: {ev.verdict}")
        for check in ev.checks:
            print(f"  {'pass' if check.passed else 'fail'}  {check.name}: {check.reason}")
        for name, value in sorted(ev.metrics.items()):
            print(f"  {name}: {value.value:.6g}")
        return

    args.store = args.store or CACHE / "portfolios"
    args.out = args.out or CACHE / "portfolios-summary.json"
    if args.pull:
        pull_held(args.store)
    summary = run_all(args.store, only=args.only, as_of=args.as_of, jobs=args.jobs)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote full summary to {args.out}")


if __name__ == "__main__":
    main()
