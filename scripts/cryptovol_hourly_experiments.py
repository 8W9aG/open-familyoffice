"""Run the experiments of the paper on the strategy ``crypto-vol-managed-hourly`` (#2404).

Each run uses the harness's own market, policy and simulation. It reads the bars that
``scripts/backtest.py crypto-vol-managed-hourly`` pulled into its local store. The net run of
the rule must match its recorded backtest on each hour, or the script stops. The parent,
``crypto-vol-managed``, is read from its own recorded backtest. No run is recorded, so the
script adds no trial to the family. The variants run in parallel processes. The results go
to ``papers/crypto-vol-managed-hourly/results.jsonl``:

    uv run python scripts/backtest.py crypto-vol-managed-hourly
    uv run python scripts/cryptovol_hourly_experiments.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import json
import math
import multiprocessing
import os
import pickle
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_experiments as ce  # noqa: E402
import cryptovol_hourly_model as hm  # noqa: E402
import cryptovol_model as cm  # noqa: E402
import cryptovol_trend_experiments as te  # noqa: E402
import cryptovol_trend_model as tm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold, one_over_n  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.evaluation.stats.sharpe_test import hac_test  # noqa: E402

UNIT = "crypto-vol-managed-hourly"
PARENT = ce.UNIT
OUT = ce.ROOT / "papers" / UNIT / "results.jsonl"
SPLIT = "2017-12-31"  # the end of the thin hourly bars, which the data-quality check flags
WINDOWS = (24, 168, 720, 2160)  # the grid's windows, in hours: a day, a week, 30 and 90 days
HORIZONS = ("hourly", "daily", "weekly", "monthly", "quarterly")  # how often the grid acts
BUFFERS = (0.0, 0.1, 0.25, 0.5)  # the buffers of the registered window and frequency
# The weekday session that the harness counted before #2401: 252 days of 7 hours.
WEEKDAY_HOURS = 1764.0
HOURS_PER_YEAR = hm.HOURS  # and the 365 days of 24 hours that it counts since
STEP = 168  # the hours between two variance forecasts: one a week, so the weeks don't overlap
WEEK_LAGS = 4  # the Newey–West lags of the weekly forecast's loss gap
QUARTER_LAGS = 13  # and of the quarter's, whose 90 days ahead overlap 13 forecasts
# The runs of the daily comparison, each by its name in the results.
CURVES = ("rule-net", "parent-net", "btc-hold")
NULLS = ("parent-net", "quarterly-hourly-bars", "equal-net", "btc-hold")
SAVED = ce.CACHE.parent / "paper-2404" / "runs.pkl"  # delete it after a new backtest
LAB: ce.Lab | None = None  # the lab that each worker process inherits from the parent


def version(unit: units.Strategy, *, window: int | None = None, horizon: str | None = None,
            buffer: float | None = None, target: float | None = None,
            book: bool = False) -> units.Strategy:  # fmt: skip
    """The unit with other parameters. It is never recorded, so it is not a trial.

    Args:
        unit: The registered unit.
        window: The window, in hours, or None to keep it.
        horizon: When it acts, or None to keep it.
        buffer: The buffer, or None to keep it.
        target: The volatility target, or None to keep it.
        book: Whether to drop the target, for the book before it is scaled.

    Returns:
        The changed unit.
    """
    params = dict(unit.parameters)
    for key, value in (("vol_window", window), ("buffer", buffer), ("target_vol", target)):
        if value is not None:
            params[key] = value
    out = replace(unit, parameters=params, horizon=horizon or unit.horizon)
    if book:
        out = ce.variant(out, window=int(params["vol_window"]), target=None)
    return out


def _run(spec: tuple[str, dict[str, Any], bool]) -> tuple[str, Run]:  # pragma: no cover
    """Run one version of the rule, in a worker.

    Args:
        spec: Its name, the keywords of :func:`version`, and whether it pays no costs.

    Returns:
        The name and the run.
    """
    name, keys, gross = spec
    assert LAB is not None  # noqa: S101 (set before the pool forks)
    m, venue = LAB.m, LAB.settings.venue
    if gross:
        m, venue = ce.own_fees_off(ce.unspread(m)), ce.free(venue)
    return name, LAB.rule(version(LAB.unit, **keys), m, venue)


def specs(unit: units.Strategy) -> list[tuple[str, dict[str, Any], bool]]:
    """Every version of the rule that the paper runs.

    Args:
        unit: The registered unit.

    Returns:
        The specs that :func:`_run` reads.
    """
    window, horizon = int(unit.parameters["vol_window"]), unit.horizon
    old = float(unit.parameters["target_vol"]) * math.sqrt(HOURS_PER_YEAR / WEEKDAY_HOURS)
    out = [("rule-net", {}, False), ("rule-gross", {}, True),
           ("book-gross", {"book": True}, True),
           ("before-2401", {"target": old}, False)]  # fmt: skip
    for h in HORIZONS:
        for w in WINDOWS:
            for gross in (False, True):
                if (h, w) != (horizon, window):
                    out.append((f"grid-{h}-{w}-{'gross' if gross else 'net'}",
                                {"horizon": h, "window": w}, gross))  # fmt: skip
    out += [(f"buffer-{b}", {"buffer": b}, False) for b in BUFFERS
            if b != unit.parameters["buffer"]]  # fmt: skip
    return out


def all_runs(lab: ce.Lab) -> dict[str, Run]:  # pragma: no cover (harness)
    """The rule, its book, its versions and the nulls, run in parallel.

    Args:
        lab: The lab of the rule.

    Returns:
        Each run by its name.
    """
    global LAB  # noqa: PLW0603 (the workers inherit the lab when the pool forks)
    LAB = lab
    todo = specs(lab.unit)
    runs: dict[str, Run] = {}
    bar = Progress("versions of the rule", len(todo))
    ctx = multiprocessing.get_context("fork")
    with ctx.Pool(min(len(todo), max(1, (os.cpu_count() or 2) - 2))) as pool:
        for name, run in pool.imap_unordered(_run, todo):
            runs[name] = run
            bar.step()
    m, venue, tickers = lab.m, lab.settings.venue, list(lab.unit.tickers)
    runs["equal-net"] = lab.policy(one_over_n(tickers, m), m, venue, "quarterly")
    runs["btc-hold"] = lab.policy(buy_and_hold(["BTC-USD"], m), m, venue, None)
    return runs


def grid_line(name: str, run: Run, days: Sequence[str], bills: Sequence[float]) -> dict[str, Any]:
    """The measures of one version on the shared days, from its returns compounded into days.

    Args:
        name: The version's name.
        run: The run.
        days: The days that the rule and its parent share.
        bills: The daily bill returns on those days.

    Returns:
        The line.
    """
    own = dict(zip(*hm.to_days(run.times, run.returns), strict=True))
    got = cm.risk([own.get(d, 0.0) for d in days], bills, dd_se=False)
    keep = set(days)
    held = [sum(abs(w) for w in h.values()) for t, h in zip(run.times, run.held, strict=True)
            if t[:10] in keep]  # fmt: skip
    return {
        "experiment": "version",
        "name": name,
        "turnover": run.turnover,
        "mean_gross": math.fsum(held) / len(held),
        "start": days[0],
        "end": days[-1],
        **{k: got[k] for k in ("excess_sharpe", "a_year", "volatility", "max_dd")},
    }


def daily_runs(runs: Mapping[str, Run], parent: Mapping[str, Any],
               ) -> tuple[list[str], dict[str, list[float]], list[float]]:  # fmt: skip
    """The runs of the comparison on the days that the rule and its parent both cover.

    Args:
        runs: The hourly runs.
        parent: The parent's recorded backtest.

    Returns:
        The days, each run's daily returns on them, and the parent's daily bill returns.
    """
    pdays = [row[0][:10] for row in parent["series"]]
    pret = dict(zip(pdays, (row[1] for row in parent["series"]), strict=True))
    pbill = dict(zip(pdays, parent["bills"], strict=True))
    hourly = {}
    for name in ("rule-net", "rule-gross", "equal-net", "btc-hold", "before-2401"):
        hourly[name] = dict(zip(*hm.to_days(runs[name].times, runs[name].returns), strict=True))
    q = runs["grid-quarterly-2160-net"]
    hourly["quarterly-hourly-bars"] = dict(zip(*hm.to_days(q.times, q.returns), strict=True))
    # The first and the last day of the hourly run are part days, so they are left out.
    first, last = min(hourly["rule-net"]), max(hourly["rule-net"])
    days = [d for d in pdays if first < d < last]
    out = {"parent-net": [pret[d] for d in days]}
    out |= {k: [v.get(d, 0.0) for d in days] for k, v in hourly.items()}
    return days, out, [pbill[d] for d in days]


def compare_lines(days: Sequence[str], daily: Mapping[str, list[float]],
                  bills: Sequence[float]) -> list[dict[str, Any]]:  # fmt: skip
    """Each run's measures on the shared days, the Sharpe gaps and the regressions.

    Args:
        days: The shared days.
        daily: Each run's daily returns on them.
        bills: The daily bill returns.

    Returns:
        A ``run`` line for each run, a ``sharpe_gap`` line for each null in :data:`NULLS`, and
        a ``spanning`` line for the rule on each null.
    """
    out: list[dict[str, Any]] = []
    for name, rs in daily.items():
        print(f"measuring {name}", file=sys.stderr, flush=True)  # (#1120)
        out.append({"experiment": "run", "name": name, "start": days[0], "end": days[-1],
                    **cm.risk(rs, bills)})  # fmt: skip
    ex = {k: [r - b for r, b in zip(v, bills, strict=True)] for k, v in daily.items()}
    for null in NULLS:
        test = hac_test(ex["rule-net"], ex[null])
        out.append({"experiment": "sharpe_gap", "against": null,
                    "gap": test.delta * math.sqrt(cm.ANN), "se": test.se * math.sqrt(cm.ANN),
                    "p_value": test.p_value})  # fmt: skip
        got = cm.spanning(ex["rule-net"], ex[null], lags=ce.SPAN_LAGS)
        out.append({"experiment": "spanning", "managed": "rule-net", "base": null, **got})
    return out


def split_lines(days: Sequence[str], daily: Mapping[str, list[float]],
                bills: Sequence[float]) -> list[dict[str, Any]]:  # fmt: skip
    """The rule and its parent before and after :data:`SPLIT`, and by year and by quarter.

    Args:
        days: The shared days.
        daily: Each run's daily returns on them.
        bills: The daily bill returns.

    Returns:
        A ``split`` line for each side, a ``years`` line and a ``gaps`` line.
    """
    out: list[dict[str, Any]] = []
    for label, keep in (("before", lambda d: d <= SPLIT), ("after", lambda d: d > SPLIT)):
        idx = [i for i, d in enumerate(days) if keep(d)]
        row: dict[str, Any] = {"experiment": "split", "window": label, "days": len(idx)}
        for name in CURVES:
            got = cm.risk([daily[name][i] for i in idx], [bills[i] for i in idx], dd_se=False)
            row[name] = {k: got[k] for k in ("excess_sharpe", "excess_sharpe_se", "a_year",
                                             "volatility", "max_dd")}  # fmt: skip
        out.append(row)
    out.append({"experiment": "years",
                "rows": hm.by_year(days, {k: daily[k] for k in CURVES})})  # fmt: skip
    rows = tm.quarter_gaps(days, daily["rule-net"], daily["parent-net"])
    gaps = [r["log_gap"] for r in rows]
    early = [r["quarter"] <= "2017Q4" for r in rows]  # the quarters before the split
    sides = {"before": math.fsum(g for g, e in zip(gaps, early, strict=True) if e),
             "after": math.fsum(g for g, e in zip(gaps, early, strict=True) if not e)}  # fmt: skip
    out.append({"experiment": "gaps", "rows": rows, "total": math.fsum(gaps),
                "behind": sum(g < 0 for g in gaps), "sides": sides})  # fmt: skip
    return out


def forecast_lines(lab: ce.Lab) -> list[dict[str, Any]]:  # pragma: no cover (local store)
    """The two variance forecasts of each coin, scored, and its variance ratios by year.

    Args:
        lab: The lab of the rule.

    Returns:
        A ``forecast`` line for each coin, span and proxy, then a ``ratios`` line for each coin.
    """
    m, out = lab.m, []
    times = [t.isoformat() for t in m.times]
    window = int(lab.unit.parameters["vol_window"])
    for coin in lab.unit.tickers:
        closes = [m.closes[coin].get(t) for t in m.times]
        rows = hm.forecast_rows(times, closes, hours=window, days=90, step=STEP)
        for span, keep in (("all", rows), ("after", [r for r in rows if r["time"] > SPLIT])):
            for target, lags in (("week", WEEK_LAGS), ("quarter", QUARTER_LAGS)):
                out.append({"experiment": "forecast", "coin": coin, "span": span,
                            "first": keep[0]["time"][:10],
                            **hm.compare(keep, target, lags)})  # fmt: skip
        out.append({"experiment": "ratios", "coin": coin,
                    "rows": hm.variance_ratios(times, closes)})  # fmt: skip
    return out


def week_lines(runs: Mapping[str, Run], window: int) -> list[dict[str, Any]]:
    """The weeks by the book's trailing volatility: their ranks and thirds.

    Args:
        runs: The runs.
        window: The rule's window, in hours.

    Returns:
        The weeks' line, then a ``tertile`` line for each third.
    """
    book, rule = runs["book-gross"], runs["rule-net"]
    rows = hm.week_rows(book.times, book.returns, ce.exposure(rule), window)
    after = [r for r in rows if r["week"] > SPLIT]
    return [{"experiment": "weeks", "n": len(rows), "after_n": len(after), **hm.week_ranks(rows),
             "after": hm.week_ranks(after)},
            *({"experiment": "tertile", **t} for t in cm.tertiles(rows))]  # fmt: skip


def cost_line(
    runs: Mapping[str, Run], days: Sequence[str], daily: Mapping[str, list[float]],
    bills: Sequence[float],
) -> dict[str, Any]:  # fmt: skip
    """The costs' share of the result, and the turnover of the rule and of the book.

    Args:
        runs: The hourly runs.
        days: The shared days.
        daily: Each run's daily returns on them.
        bills: The daily bill returns.

    Returns:
        The line.
    """
    ex = {k: [r - b for r, b in zip(daily[k], bills, strict=True)]
          for k in ("rule-net", "rule-gross")}  # fmt: skip
    gross = cm.risk(daily["rule-gross"], bills, dd_se=False)
    return {"experiment": "costs", "days": len(days), "gross_sharpe": gross["excess_sharpe"],
            "gross_a_year": gross["a_year"], "turnover": runs["rule-net"].turnover,
            **cm.cost_share(ex["rule-gross"], ex["rule-net"])}  # fmt: skip


def record_line(record: Mapping[str, Any], worst: float) -> dict[str, Any]:
    """The recorded backtest's verdict, its checks and its factor loadings.

    Args:
        record: The recorded backtest.
        worst: The largest difference of the rebuilt run from the record in an hour.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    return {**te.record_line(record), "start": record["start"][:10], "end": record["end"][:10],
            "periods": record["periods"], "net": record["strategy, net"],
            "out_of_sample": record["out of sample"], "replication_error": worst}  # fmt: skip


def paper_trade_line(lines: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """How long a paper trade must run to see the Sharpe ratio, and the gap to the parent.

    Args:
        lines: The run, split and gap lines.

    Returns:
        The line. The years for the gap scale the gap's standard error from this sample.
    """
    rule = next(x for x in lines if x.get("name") == "rule-net")
    after = next(x for x in lines if x["experiment"] == "split" and x["window"] == "after")
    gap = next(x for x in lines if x["experiment"] == "sharpe_gap" and x["against"] == "parent-net")
    one_year = abs(gap["gap"]) / (gap["se"] * math.sqrt(rule["periods"] / cm.ANN))
    later = after["rule-net"]["excess_sharpe"]
    return {"experiment": "paper_trade", "sharpe": rule["excess_sharpe"],
            "years": cm.paper_trade_years(rule["excess_sharpe"]), "sharpe_after": later,
            "years_after": cm.paper_trade_years(later),
            "years_gap": cm.paper_trade_years(one_year)}  # fmt: skip


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    record, parent = te.recorded(UNIT), te.recorded(PARENT)
    lab = ce.lab(record, UNIT)
    print("running the rule, its versions and the nulls", file=sys.stderr, flush=True)  # (#1120)
    # The runs take about ten minutes, so a rerun of the measures reads them from a pickle
    # that only this script writes, outside the repository.
    if SAVED.exists():
        runs = pickle.loads(SAVED.read_bytes())  # noqa: S301 (this script's own file)
    else:
        runs = all_runs(lab)
        SAVED.parent.mkdir(parents=True, exist_ok=True)
        SAVED.write_bytes(pickle.dumps(runs))
    worst = te.check_record(runs["rule-net"], record, UNIT)
    days, daily, bills = daily_runs(runs, parent)
    lines = [record_line(record, worst), *compare_lines(days, daily, bills),
             *split_lines(days, daily, bills), cost_line(runs, days, daily, bills),
             *week_lines(runs, int(lab.unit.parameters["vol_window"])), *forecast_lines(lab),
             grid_line("rule-net", runs["rule-net"], days, bills),
             *(grid_line(k, v, days, bills) for k, v in sorted(runs.items())
               if k.startswith(("grid-", "buffer-", "before-")))]  # fmt: skip
    lines.append(paper_trade_line(lines))
    lines.append({"experiment": "curves",
                  **{k: cm.weekly(days, daily[k]) for k in CURVES}})  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ce.ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
