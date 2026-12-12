"""Evaluate registered portfolios (#614), compare with 1/N, and save recorded backtests.

Runs ``portfolios.evaluate_portfolio`` on each registered portfolio and the 1/N baseline.
Logs every run to ``trials.Ledger``, computes #591 metrics, runs the #596 climb, and saves JSON.
"""

from __future__ import annotations

import argparse
import faulthandler
import json
import math
import statistics
import sys
import time
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from labinacan.progress import Stages

sys.path.insert(0, str(Path(__file__).resolve().parent))
import backtest as bt  # noqa: E402

from open_familyoffice import backtests, cash, climb, crash, metrics, pool_score, units  # noqa: E402
from open_familyoffice.betting_portfolios import (  # noqa: E402
    CONTRACTS,
    PRICES,
    held_kind,
    kind_of,
)
from open_familyoffice.capital import CAPITAL_USED  # noqa: E402
from open_familyoffice.costs import VENUES  # noqa: E402
from open_familyoffice.harness import Settings  # noqa: E402
from open_familyoffice.portfolios import evaluate_portfolio  # noqa: E402
from open_familyoffice.store import Store  # noqa: E402
from open_familyoffice.strategies import records as strategy_records  # noqa: E402
from open_familyoffice.strategies import targets_for  # noqa: E402
from open_familyoffice.trials import Ledger  # noqa: E402
from open_familyoffice.units import Holding, Portfolio  # noqa: E402

ANN_DAYS = 252.0
CLIMB_RISK_ANN = 0.10  # 10%/yr risk target for the #596 pool-score greedy climb
CLIMB_CAP = 1.0  # unlevered capital cap L = 1.0


def _portfolio_record(  # long-function: one record, key by key
    registry: units.Registry,
    unit: Portfolio,
    result: Any,
    when: datetime,
) -> dict[str, Any]:
    """Build a serializable ``backtests/portfolios/<id>.json`` record, with its return series.

    Args:
        registry: Loaded registry.
        unit: The portfolio unit.
        result: Evaluation from ``portfolios.evaluate_portfolio``.
        when: Evaluation timestamp.

    Returns:
        Derived summary dictionary for ``backtests/portfolios/<id>.json``, with each period's
        net and benchmark returns and each held strategy's returns alone, which are derived
        results.
    """
    done = result.to_dict()
    series = done["series"]
    start, end = datetime.fromisoformat(series[0][0]), datetime.fromisoformat(series[-1][0])
    years = (end - start).days / bt.YEAR
    bills = [float(b) for b in done.get(backtests.BILLS, [])]  # the ratios are over them (#1348)
    return {
        "portfolio": unit.id,
        "fingerprint": backtests.portfolio_fingerprint(registry, unit),
        "run": when.isoformat(),
        "start": series[0][0],
        "end": series[-1][0],
        "periods": len(series),
        "verdict": done["verdict"],
        "checks": done["checks"],
        backtests.NET: bt.summary([float(r[1]) for r in series], years, bills),
        backtests.BENCHMARK: bt.summary([float(r[2]) for r in series], years, bills),
        "metrics": {
            k: v["value"]
            for k, v in done["metrics"].items()
            if k in backtests.KEPT or k.startswith(CAPITAL_USED)
        },  # (#1427)
        backtests.SERIES: backtests.compact(series),  # the page's charts are drawn from it (#1040)
        **({backtests.BILLS: [round(b, backtests.DIGITS) for b in bills]} if bills else {}),
        **bt.factor_fits(done["metrics"]),  # the factor fits (#1842)
        # Each strategy alone on the portfolio's times, which the page draws beside it (#1351).
        backtests.MEMBERS: {
            sid: [round(float(r), backtests.DIGITS) for r in rs]
            for sid, rs in done.get(backtests.MEMBERS, {}).items()
        },
        # Each strategy's mean weight, and its share of the mean return a period (#1519).
        # The share uses the weight in force in each period. A rule such as HRP changes it.
        backtests.WEIGHTS: {
            sid: round(float(w), backtests.DIGITS) for sid, w in done.get("weights", {}).items()
        },
        backtests.CONTRIBUTIONS: {
            sid: round(float(done["metrics"][key]["value"]), backtests.DIGITS)
            for sid in done.get(backtests.MEMBERS, {})
            if (key := f"contribution {sid} return") in done["metrics"]
        },
    }


def _extra_stats(result: Any, bills: list[float]) -> dict[str, float]:
    """Compute #591 summary statistics from an Evaluation's return series and metrics.

    Args:
        result: Evaluation returned by ``evaluate_portfolio``.
        bills: Aligned daily bill returns.

    Returns:
        Dictionary of annualised return, vol, excess Sharpe, Sortino, drawdown, beta and overlap.
    """
    rets = [r for _t, r, _b in result.series]
    start, end = (
        datetime.fromisoformat(result.series[0][0]),
        datetime.fromisoformat(result.series[-1][0]),
    )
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
    reg: units.Registry,
    recs: dict[Any, Any],
    evals: dict[str, Any],
    all_ids: list[str],
    strat_ids: list[str],
    targets: dict[str, Any],
    settings: Settings,
    ledger: Ledger,
    at: datetime,
) -> dict[str, Any]:
    """Compute #591 statistics, pairwise crash correlations and the #596 pool-score climb.

    Args:
        reg: Loaded registry.
        recs: Stored series records.
        evals: Map of portfolio id to Evaluation.
        all_ids: Ordered portfolio ids including the 1/N baseline.
        strat_ids: Strategy ids held in the pool.
        targets: Strategy targets callables.
        settings: Harness settings.
        ledger: Trial ledger for logging climb steps.
        at: Evaluation timestamp.

    Returns:
        Dictionary of summary stats, correlations and climb entries.
    """
    stages = Stages(3)  # the climb runs each strategy alone, which can take minutes (#1531)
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
    stages.next(f"each of {len(strat_ids)} strategies alone")
    alone = climb.alone_runs(reg, recs, strat_ids, targets, at, settings)
    lbls = {
        s: json.loads((backtests.BACKTESTS / f"{s}.json").read_text())["verdict"] for s in strat_ids
    }
    stages.next("the #596 pool-score climb")
    cl, steps = climb.run(
        alone,
        "pool-score-climb",
        at,
        CLIMB_RISK_ANN / math.sqrt(ANN_DAYS),
        CLIMB_CAP,
        lbls,
        reps=500,
        seed=0,
        factor=climb.factor_returns(recs, at, alone),  # down beta breaks a tie (#609)
    )
    pool_score.record(ledger, "pool-score-climb", steps, at, agent="backtest_portfolios")
    return {"stats": stats, "pair_corr": pair_corr, "pair_crash": pair_crash, "climb": cl.to_dict()}


def _evaluate_all(
    reg: units.Registry,
    recs: dict[str, Any],
    items: list[Portfolio],
    targets: dict[str, Any],
    settings: Settings,
    ledger: Ledger,
    at: datetime,
) -> tuple[dict[str, Any], dict[str, float]]:
    """Evaluate every portfolio in ``items`` and record each trial in the ledger.

    Args:
        reg: Loaded registry.
        recs: Per-strategy market-data record maps.
        items: Portfolio units to evaluate.
        targets: Per-strategy target weights map.
        settings: Cost, tax and seed settings.
        ledger: Experiment ledger to record portfolio trials.
        at: Evaluation timestamp.

    Returns:
        Tuple of ``(evals, timings)`` dictionaries keyed by portfolio id.
    """
    evals: dict[str, Any] = {}
    timings: dict[str, float] = {}
    stages = Stages(len(items))  # each portfolio can take a minute or more (#1531)
    for p in items:
        stages.next(f"evaluating portfolio {p.id}")
        t0 = time.perf_counter()
        ev = evaluate_portfolio(reg, recs, p, targets, at, settings)
        timings[p.id] = time.perf_counter() - t0
        evals[p.id] = ev
        ledger.add(
            p.id,
            [(t, r) for t, r, _b in ev.series],
            at,
            family=f"portfolio-{p.id}",
            parameters={"weighting": p.weighting or "equal", "window": p.window or 0},
            agent="backtest_portfolios",
        )
    return evals, timings


def equal_weight(strat_ids: list[str]) -> Portfolio:
    """The 1/N reference portfolio over the exact same strategy set, for comparison.

    Args:
        strat_ids: The strategies that the registered portfolios hold.

    Returns:
        A portfolio that holds each of them with equal weight.
    """
    return Portfolio(
        "equal-1-over-n",
        "Equal weight (1/N) baseline",
        "1/N benchmark over the held #425 strategies.",
        "prelive",
        tuple(Holding(s, None) for s in strat_ids),
        weighting="equal",
    )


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
            only: Sequence[str] = ()) -> dict[str, Any]:  # fmt: skip
    """Evaluate the registered portfolios, the 1/N baseline, and the #596 pool-score climb.

    Args:
        store_root: The local store, filled with the strategies' daily series.
        venue: Cost model venue key.
        regime: Tax regime code.
        only: The portfolios to evaluate (:func:`chosen`), or none for all of them.

    Returns:
        Summary dictionary of all portfolio evaluations, pairwise correlations and climb results.
    """
    stages = Stages(4)  # a run takes minutes, so it says where it is (#1120, #1531)
    stages.next("reading the strategies' records")
    reg = units.load()
    store, ledger = Store(store_root), Ledger(store_root)
    settings, at = Settings(VENUES[venue], regime, seed=0), datetime.now(UTC)
    pids = chosen(reg, only)  # with no bets or contracts (#1529)
    strat_ids = list(dict.fromkeys(h.strategy for p in pids for h in reg.portfolios[p].holdings))
    strat_units = [reg.strategies[s] for s in strat_ids]
    recs = strategy_records(reg, store, strat_units)
    targets = {s.id: targets_for(s) for s in strat_units}
    equal_p = equal_weight(strat_ids)
    stages.next(f"evaluating {len(pids) + 1} portfolios")
    evals, timings = _evaluate_all(
        reg, recs, [*(reg.portfolios[p] for p in pids), equal_p], targets, settings, ledger, at
    )
    stages.next(f"writing {len(pids)} records to {backtests.PORTFOLIO_BACKTESTS}")
    backtests.PORTFOLIO_BACKTESTS.mkdir(parents=True, exist_ok=True)
    for pid in pids:
        rec = _portfolio_record(reg, reg.portfolios[pid], evals[pid], at)
        (backtests.PORTFOLIO_BACKTESTS / f"{pid}.json").write_text(backtests.dumps(rec))
    all_ids = [*pids, equal_p.id]
    stages.next("comparing the portfolios and climbing the pool score")
    extra = _compare_and_climb(reg, recs, evals, all_ids, strat_ids, targets, settings, ledger, at)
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


def run_betting(
    store_root: Path, pid: str, venue: str = "ibkr-us-stocks", regime: str = "uk"
) -> Any:  # pragma: no cover (it reads the store)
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

    Returns:
        The evaluation.

    Raises:
        SystemExit: A strategy has no ``step`` function or no code, a division has no match
            file, the store has no matches, or the store has no bars of a series.
    """
    from open_familyoffice import betting_portfolios as bp
    from open_familyoffice.mixed_portfolios import evaluate_mixed

    reg, at = units.load(), datetime.now(UTC)
    unit = reg.portfolios[pid]
    kind = held_kind(reg, unit)
    settings = Settings(VENUES[venue], regime, seed=0)
    try:
        if kind == bp.MIXED:  # sleeves of each kind (#1709)
            ev = evaluate_mixed(reg, unit, Store(store_root), at, settings)
        else:
            run = bp.evaluate_contracts if kind == bp.CONTRACTS else bp.evaluate_bets
            ev = run(reg, unit, Store(store_root), at)
    except ValueError as e:
        raise SystemExit(f"{pid}: {e}") from e
    Ledger(store_root).add(pid, [(t, r) for t, r, _b in ev.series], at, family=f"portfolio-{pid}",
                           parameters={"weighting": unit.weighting or "equal",
                                       "window": unit.window or 0},
                           agent="backtest_portfolios")  # fmt: skip
    backtests.PORTFOLIO_BACKTESTS.mkdir(parents=True, exist_ok=True)
    rec = _portfolio_record(reg, unit, ev, at)
    (backtests.PORTFOLIO_BACKTESTS / f"{pid}.json").write_text(backtests.dumps(rec))
    return ev


def pull_held(store_root: Path, extra: Sequence[str] = ()) -> None:  # pragma: no cover (network)
    """Fill the store with every series that the portfolios' strategies read (#1040).

    It pulls through the shared cache of ``pullcache``, so a series is fetched once (#1093).

    Args:
        store_root: The local store.
        extra: More strategies to pull for, by id, such as a study's own portfolio (#1427).
    """
    from open_familyoffice.fetchers import FETCHERS
    from open_familyoffice.pullcache import CACHE, SHARED, pull_through
    from open_familyoffice.schedule import DAILY, bar_horizon
    from open_familyoffice.event_contracts import events_of
    from open_familyoffice.strategies import harness_series, reads

    reg = units.load()
    held = {h.strategy for p in reg.portfolios.values() for h in p.holdings
            if kind_of(reg, reg.strategies[h.strategy]) == PRICES} | set(extra)  # fmt: skip
    plan = {}
    for unit in (reg.strategies[s] for s in sorted(held)):
        bars = bar_horizon(unit.horizon)
        plan |= {(source, bars): bars for source in reads(reg, unit)}
        plan |= {(rate, DAILY): DAILY for rate in harness_series(reg, unit)}  # #461, #1081
    contract = [reg.strategies[h.strategy] for p in reg.portfolios.values() for h in p.holdings
                if kind_of(reg, reg.strategies[h.strategy]) == CONTRACTS]  # fmt: skip
    # The scheduled events that cancel a contract strategy's taker orders (#2852).
    plan |= {(source, DAILY): DAILY for source in events_of(reg, contract).values()}
    bt.seed_cache(Store(CACHE / SHARED), plan)  # from the Modal Volume, when it can be read (#1108)
    print(pull_through(Store(store_root), Store(CACHE / SHARED), FETCHERS, plan,
                       datetime.now(UTC)))  # fmt: skip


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
    args = parser.parse_args()
    from open_familyoffice.pullcache import CACHE

    if args.betting:
        ev = run_betting(args.store or CACHE / "portfolios", args.betting)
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
    summary = run_all(args.store, only=args.only)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote full summary to {args.out}")


if __name__ == "__main__":
    main()
