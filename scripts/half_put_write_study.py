"""Compute the results of the paper on the half put-writing portfolio (#4195).

The unit is ``options-weekly-put-write-half-fixed-weights-buffer``. The study replays its
committed backtest on the harness, and stops if a day differs. On the same market it then runs
the parent and smaller books of the same members. It runs each book under several levels of the
futures' spreads (``scripts/half_put_write_lab.py``). It writes ``results.jsonl`` in the paper's
folder:

    uv run python scripts/half_put_write_study.py

Every book but the two recorded portfolios is a diagnostic, and none is a new trial.
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import pickle
import sys
from collections.abc import Callable
from dataclasses import replace
from multiprocessing import get_context
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import half_put_write_lab as hp  # noqa: E402
import half_put_write_measures as hm  # noqa: E402

from open_familyoffice.bootstrap_blocks.harness_gap import price_gap_test  # noqa: E402
from open_familyoffice.evaluation.harness import Market, Run, benchmark_runs  # noqa: E402
from open_familyoffice.evaluation.stats.selection import _lrv_root, stepm  # noqa: E402
from open_familyoffice.evaluation.verdict import FWER, alphas  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402

KEEP = CACHE.parent / "i4195" / "data.pkl"  # the data as the study first read it
BOTH = (hp.RECORDED, hp.STEPS3)
CURVE = [k / 10 for k in range(11)]  # put-writing's weights, with the rest split equally
SEEDS = range(5)
WORKERS = 18
LAGS = 5  # StepM's block and its Newey-West lags, as portfolios.judged_portfolio sets them

_LAB: dict[str, Any] = {}  # each worker inherits the lab through the fork


def books() -> dict[str, tuple[dict[str, float], float | None]]:
    """The diagnostic books: each one's weights and its trading buffer."""
    w = hp.MEMBERS
    out: dict[str, tuple[dict[str, float], float | None]] = {
        hm.OWN: (dict(w), 0.25),
        "no buffer": (dict(w), None),
        hm.HALF: ({hp.PUT: w[hp.PUT]}, 0.25),
        "without bonds": ({s: w[s] for s in (hp.PUT, hp.COMMODITY)}, 0.25),
        "without commodities": ({s: w[s] for s in (hp.PUT, hp.BONDS)}, 0.25),
        "without put-writing": ({s: w[s] for s in (hp.COMMODITY, hp.BONDS)}, 0.25),
        **{s: ({s: 1.0}, None) for s in w},
    }
    for x in CURVE:
        rest = (1 - x) / 2
        out[f"curve {x:.1f}"] = ({hp.PUT: x, hp.COMMODITY: rest, hp.BONDS: rest}, 0.25)
    return out


def baskets() -> dict[str, list[str]]:
    """The tickers of each benchmark that is bought and held."""
    futures = sorted(hp.STEP)
    funds = ["AGG", "CBOE-PUT", "HYG", "IEF", "TLT"]
    return {"all 20": sorted(futures + funds), "the 15 futures": futures,
            "the 5 funds": funds, "CBOE-PUT": ["CBOE-PUT"]}  # fmt: skip


def market(level: str, *, reported: bool = False) -> Market:  # pragma: no cover (the lab)
    """The market at a level of the futures' spreads.

    Args:
        level: The level.
        reported: Whether to read each bar of volume 0 as a bar that reports no volume. The
            harness itself does so since #4191, so a new run gives both readings the same.
    """
    lab: hp.Lab = _LAB["lab"]
    m = hp.at_level(lab.m, lab.raw, level)
    if reported:
        m = replace(m, volumes={t: {k: v for k, v in bars.items() if v}
                                for t, bars in m.volumes.items()})  # fmt: skip
    return m


def run_book(name: str, m: Market) -> Run:  # pragma: no cover (the lab)
    """Run a diagnostic book, or the parent.

    Args:
        name: The book's name.
        m: The market.
    """
    lab: hp.Lab = _LAB["lab"]
    if name == hm.PARENT:
        return lab.run(lab.registry.portfolios[hp.PARENT], m)
    return lab.run(hp.book(*books()[name]), m)


def slim(run: Run) -> dict[str, Any]:
    """What the measures read of a run.

    Args:
        run: The run.

    Returns:
        Its times, returns, bills and costs a period, and its cut and total fills.
    """
    return {"times": list(run.times), "returns": np.array(run.returns),
            "bills": np.array(run.bills), "drags": np.array(run.drags),
            "fills": len(run.trades), "capped": run.capped,
            "traded": [t.day.isoformat() for t in run.trades]}  # fmt: skip


def held_run(m: Market, basket: str) -> Run:  # pragma: no cover (the lab)
    """The evaluator's own benchmark: the basket bought and held, with futures resized weekly.

    Args:
        m: The market.
        basket: The basket's name.
    """
    return benchmark_runs(m, baskets()[basket], hp.SETTINGS.venue, hp.SETTINGS.capital,
                          hp.HORIZON)[0]  # fmt: skip


def alpha(run: Run, held: Run) -> dict[str, float]:
    """The verdict's test of alpha against the benchmark, with the evaluator's own settings.

    Args:
        run: The book's run.
        held: The benchmark's run.

    Returns:
        The alpha a year, its Newey-West t-statistic, and whether StepM picks it (1 or 0).
    """
    series = alphas([run.returns], held.returns, bills=run.bills)[0]
    a, n = np.array(series), len(series)
    t = a.mean() / (_lrv_root(a - a.mean(), LAGS) / np.sqrt(n))
    picked = stepm([series], [0.0] * n, FWER, LAGS, LAGS, seed=hp.SETTINGS.seed)
    return {"alpha": float(a.mean() * hm.cut(slim(run), hm.SPANS["full"])[2]), "t": float(t),
            "picked": float(bool(picked))}  # fmt: skip


def job(task: tuple[Any, ...]) -> tuple[tuple[Any, ...], Any]:  # pragma: no cover (the lab)
    """One task of the pool.

    Args:
        task: Its kind, then its arguments.

    Returns:
        The task and its result.
    """
    kind, name, level, *rest = task
    if kind == "book":
        return task, slim(run_book(name, market(level)))
    if kind == "rolls":  # the book with free rolls: every one, the futures', or one future's
        m = market(level)
        free = set(m.roll_bars) if rest[0] in ("all", "futures") else {rest[0]}
        kept = {t: bars for t, bars in m.roll_bars.items() if t not in free}
        gone = {} if rest[0] == "all" else m.replications
        return task, slim(run_book(name, replace(m, roll_bars=kept, replications=gone)))
    if kind == "held":
        return task, slim(held_run(market(level), name))
    if kind == "alpha":
        m = market(level)
        return task, alpha(run_book(name, m), held_run(m, "all 20"))
    basket, first, seed, reported = rest
    m = market(level, reported=reported)
    run = run_book(name, m)
    rivals = benchmark_runs(m, baskets()[basket], hp.SETTINGS.venue, hp.SETTINGS.capital,
                            hp.HORIZON)  # fmt: skip
    start = next(i for i, t in enumerate(run.times) if t[:10] >= first)
    settings = replace(hp.SETTINGS, seed=seed)
    tests = [price_gap_test(run, [b], settings, start) for b in rivals]
    return task, {"tests": [{"gap": t.gap, "p": t.p_value, "months": t.months, "block": t.block}
                            for t in tests], "capped": run.capped}  # fmt: skip


def tasks() -> list[tuple[Any, ...]]:
    """Every task of the study. A gap task gives the verdict's own check, after tax."""
    full, claim = hm.SPANS["full"][0], hm.SPANS[hm.CLAIM][0]
    named = [*books(), hm.PARENT]
    out: list[tuple[Any, ...]] = [("book", n, level) for n in named for level in BOTH]
    others = [level for level in hp.LEVELS if level not in BOTH]
    out += [("book", n, level) for level in others for n in (hm.OWN, hp.COMMODITY, hm.PARENT)]
    out += [("rolls", hm.OWN, level, t) for level in BOTH for t in ("all", "futures", *hp.STEP)]
    out += [("rolls", n, level, t) for n in (hp.COMMODITY, hm.PARENT, "no buffer")
            for level in BOTH for t in ("all", "futures")]  # fmt: skip
    out += [("alpha", hm.OWN, level) for level in hp.LEVELS]
    out += [("held", b, level) for b in baskets() for level in BOTH]
    out += [("gap", hm.OWN, level, "all 20", full, 0, False) for level in hp.LEVELS]
    out += [("gap", n, level, "all 20", full, 0, False)
            for n in (hm.HALF, hm.PARENT) for level in BOTH]  # fmt: skip
    out += [("gap", hm.OWN, level, "all 20", claim, 0, False) for level in BOTH]
    out += [("gap", hm.OWN, level, b, full, 0, False)
            for b in list(baskets())[1:] for level in BOTH]  # fmt: skip
    out += [("gap", hm.OWN, level, "all 20", full, 0, True) for level in BOTH]
    out += [("gap", hm.OWN, hp.RECORDED, "all 20", full, s, False) for s in SEEDS if s]
    return out


def pooled(work: Callable[[Any], tuple[Any, Any]], todo: list[Any]) -> dict[Any, Any]:
    """Every task's result, from several processes.

    Args:
        work: Does one task, and gives the task and its result.
        todo: The tasks.

    Returns:
        Each result by its task, in an order that does not depend on which process ends first.
    """
    found = {}
    with get_context("fork").Pool(min(WORKERS, os.cpu_count() or 1)) as pool:
        for k, (task, result) in enumerate(pool.imap_unordered(work, todo), 1):
            found[task] = result
            if k % 25 == 0 or k == len(todo):
                print(f"{k} of {len(todo)} tasks", flush=True)
    return by_name(found)


def by_name(found: dict[Any, Any]) -> dict[Any, Any]:
    """The results in the order of their tasks' names, so that each call writes the same file.

    Args:
        found: The results by task.
    """
    return dict(sorted(found.items(), key=lambda item: repr(item[0])))


def gap_rows(found: dict[Any, Any]) -> list[dict]:
    """The verdict's excess check for each book, level, basket, span and seed.

    Args:
        found: The results by task.

    Returns:
        One ``gap`` row a task, whose ``p`` is the check's: the largest of the basket's tests.
    """
    rows = []
    for (_, name, level, basket, first, seed, reported), got in (
        (t, r) for t, r in found.items() if t[0] == "gap"
    ):
        hardest = max(got["tests"], key=lambda t: (t["p"], -t["gap"]))
        rows.append({"kind": "gap", "book": name, "level": level, "basket": basket,
                     "first": first, "seed": seed, "volume 0 left out": reported,
                     **hardest, "tests": got["tests"], "capped": got["capped"]})  # fmt: skip
    return sorted(rows, key=lambda r: json.dumps([r[k] for k in list(r)[1:7]]))


def futures_rows(lab: hp.Lab, own: Run) -> list[dict]:  # pragma: no cover (the lab)
    """The mean weight of the futures in the portfolio and in its benchmark.

    Args:
        lab: The lab.
        own: The portfolio's run.

    Returns:
        One ``futures`` row for each book and span, with the benchmark's first holdings.
    """
    basket = held_run(lab.m, "all 20")
    rows = []
    for name, run in ((hm.OWN, own), ("all 20", basket)):
        weight = np.array([sum(w for t, w in held.items() if t in hp.STEP) for held in run.held])
        for span in ("full", hm.CLAIM):
            inside = np.array([t[:10] >= hm.SPANS[span][0] for t in run.times])
            rows.append({"kind": "futures", "book": name, "span": span,
                         "weight": float(weight[inside].mean()),
                         "first held": sorted(run.held[0])})  # fmt: skip
    return rows


def main() -> None:  # pragma: no cover (the local store)
    """Run every task, then write the rows."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--keep", type=Path, default=KEEP, help="the file that keeps the data")
    reuse = "run only the tasks that the last call did not, when a task's own work is the same"
    parser.add_argument("--reuse", action="store_true", help=reuse)
    args = parser.parse_args()
    _LAB["lab"] = lab = hp.lab(args.keep)
    own = lab.run(hp.book(*books()[hm.OWN]))
    committed = hp.record(hp.UNIT)
    rows = [{"kind": "replay", "periods": len(own.times), "run": committed["run"],
             "first": own.times[0][:10], "last": own.times[-1][:10],
             "largest_gap": hp.matches(own, committed)}]  # fmt: skip
    kept = args.keep.with_name("runs.pkl")
    found = pickle.loads(kept.read_bytes()) if args.reuse else {}  # noqa: S301, this script's file
    if missing := [t for t in tasks() if t not in found]:
        found = by_name(found | pooled(job, missing))
        kept.write_bytes(pickle.dumps(found))
    runs = {(n, level): r for (kind, n, level, *_), r in found.items() if kind == "book"}
    held = {(n, level): r for (kind, n, level, *_), r in found.items() if kind == "held"}
    free = {(n, level, t): r for (kind, n, level, *more), r in found.items() if kind == "rolls"
            for t in more}  # fmt: skip
    rows += hm.spread_rows(lab.m, lab.raw)
    rows += futures_rows(lab, own)
    rows += hm.span_rows(runs | held)
    rows += hm.level_rows(runs, found)
    rows += [{"kind": "alpha", "book": n, "level": level, **r}
             for (kind, n, level, *_), r in found.items() if kind == "alpha"]  # fmt: skip
    rows += hm.cost_rows(runs, free)
    rows += hm.hurdle_rows(runs)
    rows += list(itertools.chain(*pooled(hm.versus, hm.versus_tasks(runs)).values()))
    rows += gap_rows(found)
    rows += hm.crash_rows(runs)
    rows += hm.trial_rows(runs, hm.searched(lab.registry.strategies))
    rows += hm.factor_rows(runs, committed["run"])
    rows += hm.length_rows(rows)
    rows += hm.path_rows(runs, held)
    out = hp.ROOT / "papers" / hp.UNIT / "results.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {len(rows)} rows to {out}")


if __name__ == "__main__":
    main()
