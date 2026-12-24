"""Run the experiments of the paper on ``crypto-vol-managed-variance`` (#2501).

The rule scales the quarterly Bitcoin and Ether book of ``crypto-vol-managed`` by its trailing
variance, not its volatility. Each run uses the harness's own market, policy and simulation.
It reads the bars that ``scripts/backtest.py crypto-vol-managed-variance --family`` pulled
into the unit's local store. The net runs of the rule and of its parent must match their
recorded backtests on each day. If not, the script stops. No run is recorded, so the script
adds no trial to the family. The results go to
``papers/crypto-vol-managed-variance/results.jsonl``:

    uv run python scripts/backtest.py crypto-vol-managed-variance --family
    uv run python scripts/cryptovol_variance_experiments.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import copy
import json
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_experiments as ce  # noqa: E402
import cryptovol_model as cm  # noqa: E402
import cryptovol_trend_experiments as te  # noqa: E402
import cryptovol_variance_model as vm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold, one_over_n  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.evaluation.stats.sharpe_test import hac_test  # noqa: E402

UNIT = "crypto-vol-managed-variance"
PARENT = ce.UNIT
OUT = ce.ROOT / "papers" / UNIT / "results.jsonl"
SPLIT = "2015-12-31"  # Moreira and Muir's sample end, which the unit's source names
VOLS = (0.2, 0.3, 0.4, 0.5, 0.6, 0.8)  # the sweep's targets: a volatility, or its square
# The spanning regressions: the run, then the run it is regressed on.
SPANS = (("rule-net", "parent-net"), ("rule-net", "book-net"), ("rule-net", "equal-net"))
NULLS = ("parent-net", "parent-matched", "equal-net", "equal-matched", "btc-hold")
CURVES = ("rule-net", "parent-matched", "parent-net", "btc-hold")
WINDOWS = ("rule-net", "parent-net", "parent-matched", "equal-net", "btc-hold")


def with_target(unit: units.Strategy, vol: float) -> units.Strategy:
    """The unit with another target: ``vol`` for a volatility scale, its square for a variance.

    Args:
        unit: The rule or its parent.
        vol: The target volatility.

    Returns:
        The changed unit. It is never recorded, so it is not a trial.
    """
    params = dict(unit.parameters)
    if "target_var" in params:
        params["target_var"] = vol * vol
    else:
        params["target_vol"] = vol
    return replace(unit, rule=copy.deepcopy(unit.rule), parameters=params)


def all_runs(lab: ce.Lab, parent: units.Strategy) -> dict[str, Run]:  # pragma: no cover (harness)
    """The rule, its parent, the parent at the rule's mean exposure, and the nulls.

    The parent at the rule's mean exposure also has the rule's realised volatility, so it is
    the volatility scale at the same risk.

    Args:
        lab: The lab of the rule.
        parent: The parent unit.

    Returns:
        Each run by its name.
    """
    m, venue, unit = lab.m, lab.settings.venue, lab.unit
    bare, nofee = ce.own_fees_off(ce.unspread(m)), ce.free(venue)  # no spread and no fee
    tickers = list(unit.tickers)
    book = ce.variant(parent, window=int(parent.parameters["vol_window"]), target=None)
    runs = {"rule-net": lab.rule(unit, m, venue), "rule-gross": lab.rule(unit, bare, nofee),
            "parent-net": lab.rule(parent, m, venue),
            "book-net": lab.rule(book, m, venue), "book-gross": lab.rule(book, bare, nofee),
            "equal-net": lab.policy(one_over_n(tickers, m), m, venue, unit.horizon),
            "btc-hold": lab.policy(buy_and_hold(["BTC-USD"], m), m, venue, None)}  # fmt: skip
    rule = runs["rule-net"]
    # The parent's weights times a constant share, so that its mean exposure is the rule's.
    share = te.mean_gross(rule) / te.mean_gross(runs["parent-net"])
    runs["parent-matched"] = lab.policy(ce.times_gross(lab.policy_of(parent), share), m, venue,
                                        unit.horizon)  # fmt: skip
    runs["equal-matched"] = lab.policy(ce.scaled(tickers, m, te.mean_gross(rule)), m, venue,
                                       unit.horizon)  # fmt: skip
    for name, run in runs.items():
        if run.times != rule.times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs


def run_lines(runs: Mapping[str, Run]) -> list[dict[str, Any]]:
    """Each run's measures, the regressions on the nulls, and the tests of the Sharpe gaps.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        A ``run`` line for each run, a ``spanning`` line for each pair in :data:`SPANS`, and a
        ``sharpe_gap`` line for each null in :data:`NULLS`.
    """
    out: list[dict[str, Any]] = []
    for name, run in runs.items():
        print(f"measuring {name}", file=sys.stderr, flush=True)  # (#1120)
        out.append({"experiment": "run", "name": name, "start": run.times[0][:10],
                    "end": run.times[-1][:10], **cm.risk(run.returns, run.bills),
                    "mean_gross": te.mean_gross(run), "turnover": run.turnover})  # fmt: skip
    for managed, base in SPANS:
        got = cm.spanning(te.excess(runs[managed]), te.excess(runs[base]), lags=ce.SPAN_LAGS)
        out.append({"experiment": "spanning", "managed": managed, "base": base, **got})
    for null in NULLS:
        test = hac_test(te.excess(runs["rule-net"]), te.excess(runs[null]))
        out.append({"experiment": "sharpe_gap", "against": null,
                    "gap": test.delta * math.sqrt(cm.ANN), "se": test.se * math.sqrt(cm.ANN),
                    "p_value": test.p_value})  # fmt: skip
    return out


def sweep_lines(lab: ce.Lab, parent: units.Strategy,
                runs: Mapping[str, Run]) -> list[dict[str, Any]]:  # fmt: skip  # pragma: no cover
    """Both scales over the targets of :data:`VOLS`, and each read at the rule's volatility.

    The sweep is a diagnostic, not trials: the verdict reads only the registered target.

    Args:
        lab: The lab of the rule.
        parent: The parent unit.
        runs: The runs (:func:`all_runs`), for the rule's own volatility.

    Returns:
        A ``sweep`` line for each scale and target, then one ``same_risk`` line.
    """
    out: list[dict[str, Any]] = []
    bar = Progress("the sweep of both scales", 2 * len(VOLS))  # (#1120)
    for scale, unit in (("variance", lab.unit), ("volatility", parent)):
        for vol in VOLS:
            run = lab.rule(with_target(unit, vol), lab.m, lab.settings.venue)
            got = cm.risk(run.returns, run.bills, dd_se=False)
            out.append({"experiment": "sweep", "scale": scale, "target_vol": vol,
                        "excess_sharpe": got["excess_sharpe"], "a_year": got["a_year"],
                        "volatility": got["volatility"], "max_dd": got["max_dd"],
                        "mean_gross": te.mean_gross(run)})  # fmt: skip
            bar.step()
    rule = runs["rule-net"]
    vol = cm.risk(rule.returns, rule.bills, dd_se=False)["volatility"]
    same: dict[str, Any] = {"experiment": "same_risk", "rule_volatility": vol}
    for scale in ("variance", "volatility"):
        pts = [x for x in out if x["scale"] == scale]
        same[f"{scale}_scale"] = {k: vm.at_volatility(pts, vol, k)
                       for k in ("excess_sharpe", "max_dd", "a_year", "mean_gross")}  # fmt: skip
    # Each variance target beside the volatility scale read at the same realised volatility.
    scaled = [x for x in out if x["scale"] == "volatility"]
    low, high = min(x["volatility"] for x in scaled), max(x["volatility"] for x in scaled)
    same["pairs"] = [{"target_vol": x["target_vol"], "volatility": x["volatility"],
                      "variance_scale": {k: x[k] for k in ("excess_sharpe", "max_dd")},
                      "volatility_scale": {k: vm.at_volatility(scaled, x["volatility"], k)
                                           for k in ("excess_sharpe", "max_dd")}}
                     for x in out if x["scale"] == "variance"
                     and low <= x["volatility"] <= high]  # fmt: skip
    return [*out, same]


def mechanism_lines(runs: Mapping[str, Run], window: int) -> list[dict[str, Any]]:
    """The quarters by trailing volatility, with each scale's exposure, and the slope tests.

    The variance scale is the mean-variance weight when a quarter's expected return does not
    change with its volatility. The volatility scale is that weight when the return per unit
    of risk does not change. So the two slopes test which scale the quarters favour.

    Args:
        runs: The runs (:func:`all_runs`).
        window: The rule's trailing window, in days.

    Returns:
        The quarters' line, then one line for each third.
    """
    times, book = runs["rule-net"].times, runs["book-gross"].returns
    rule = cm.quarter_rows(times, book, vm.rebalanced(ce.exposure(runs["rule-net"])), window)
    par = cm.quarter_rows(times, book, vm.rebalanced(ce.exposure(runs["parent-net"])), window)
    rows = vm.merge_exposure(rule, par)
    prior = [r["prior_vol"] for r in rows]
    pay = [r["next_return"] / r["next_vol"] for r in rows]
    return [{"experiment": "quarters", "rows": rows,
             "rank_prior_next_vol": cm.rank_correlation(prior, [r["next_vol"] for r in rows]),
             "rank_prior_next_return": cm.rank_correlation(prior,
                                                           [r["next_return"] for r in rows]),
             "rank_prior_pay": cm.rank_correlation(prior, pay),
             "slope_return": vm.slope(prior, [r["next_return"] for r in rows]),
             "slope_pay": vm.slope(prior, pay)},
            *({"experiment": "third", **t} for t in vm.thirds(rows))]  # fmt: skip


def window_lines(runs: Mapping[str, Run]) -> list[dict[str, Any]]:
    """The results of the runs in :data:`WINDOWS` by crypto cycle and by half.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        A line for each window. The halves also give the Sharpe ratios over bills.
    """
    times = runs["rule-net"].times
    out = []
    for kind, spans in (("cycle", ce.CYCLES), ("half", ce.HALVES)):
        for label, start, end in spans:
            row: dict[str, Any] = {"experiment": kind, "window": label}
            for name in WINDOWS:
                run = runs[name]
                row[name] = cm.window_return(times, run.returns, start, end)
                if kind == "half":
                    inside = [(r, b) for t, r, b in zip(times, run.returns, run.bills, strict=True)
                              if start <= t[:10] <= end]  # fmt: skip
                    got = cm.risk([r for r, _ in inside], [b for _, b in inside], dd_se=False)
                    row[name] |= {k: got[k] for k in ("excess_sharpe", "excess_sharpe_se")}
            row["bills"] = cm.window_return(times, runs["rule-net"].bills, start, end)
            out.append(row)
    return out


def paper_trade_line(lines: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """How long a paper trade must run to see the Sharpe ratio, and the gap to the parent.

    Args:
        lines: The run, the half and the Sharpe-gap lines.

    Returns:
        The line. ``years_gap`` is the length that a one-sided 5% test with 80% power needs,
        if the true gap to the parent at the same exposure has the size measured here.
    """
    rule = next(x for x in lines if x.get("name") == "rule-net")
    later = next(x for x in lines if x["experiment"] == "half" and x["window"] == "2021-2026")
    gap = next(
        x for x in lines if x["experiment"] == "sharpe_gap" and x["against"] == "parent-matched"
    )
    sample = rule["periods"] / cm.ANN
    # The error falls with the root of the years, so a one-year error is se × √sample.
    one_year = abs(gap["gap"]) / (gap["se"] * math.sqrt(sample))
    whole, half = rule["excess_sharpe"], later["rule-net"]["excess_sharpe"]
    return {
        "experiment": "paper_trade",
        "sharpe": whole,
        "years": cm.paper_trade_years(whole),
        "sharpe_later": half,
        "years_later": cm.paper_trade_years(half),
        "years_gap": cm.paper_trade_years(one_year) if one_year > 0 else math.inf,
    }


def curve_line(runs: Mapping[str, Run]) -> dict[str, Any]:
    """The weekly wealth and drawdown of the runs in :data:`CURVES`, and each scale's exposure.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The line.
    """
    times = runs["rule-net"].times
    exposure = {k: [[t[:10], round(e, 4)] for t, e in
                    zip(times[::7], ce.exposure(runs[k])[::7], strict=True)]
                for k in ("rule-net", "parent-net")}  # fmt: skip
    return {
        "experiment": "curves",
        "exposure": exposure,
        **{k: cm.weekly(times, runs[k].returns) for k in CURVES},
    }


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results to the paper's folder."""
    record = te.recorded(UNIT)
    lab = ce.lab(record, UNIT)
    parent = lab.registry.strategies[PARENT]
    print("running the rule, its parent and the nulls", file=sys.stderr, flush=True)  # (#1120)
    runs = all_runs(lab, parent)
    worst = max(te.check_record(runs["rule-net"], record, UNIT),
                te.check_record(runs["parent-net"], te.recorded(PARENT), PARENT))  # fmt: skip
    lines = [*run_lines(runs),
             {**te.record_line(record), "split": SPLIT, "replication_error": worst,
              "after": record["out of sample"]["after"]},
             {"experiment": "costs",  # over the bills, as each Sharpe ratio in the paper is
              **cm.cost_share(te.excess(runs["rule-gross"]), te.excess(runs["rule-net"]))},
             *mechanism_lines(runs, int(lab.unit.parameters["vol_window"])),
             *window_lines(runs), *sweep_lines(lab, parent, runs)]  # fmt: skip
    lines += [paper_trade_line(lines), curve_line(runs)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ce.ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
