"""Run the experiments of the paper on a gated member of ``crypto-vol-managed`` (#2228, #2446).

The members are ``crypto-vol-managed-trend`` (the default) and its 12-month revision,
``crypto-vol-managed-trend-12m``. Each run uses the harness's own market, policy and
simulation. It reads the bars that ``scripts/backtest.py <unit> --family`` pulled into the
unit's local store. The net runs of the rule and of its parent, ``crypto-vol-managed``, must
match their recorded backtests on each day that they share. If not, the script stops. No run is
recorded, so the script adds no trial to the family. The results go to
``papers/<unit>/results.jsonl``:

    uv run python scripts/backtest.py <unit> --family
    uv run python scripts/cryptovol_trend_experiments.py [<unit>]

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_experiments as ce  # noqa: E402
import cryptovol_model as cm  # noqa: E402
import cryptovol_trend_model as tm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold, one_over_n  # noqa: E402
from open_familyoffice.evaluation.harness import Market, Run  # noqa: E402
from open_familyoffice.evaluation.stats.sharpe_test import hac_test  # noqa: E402
from open_familyoffice.evaluation.verdict import DSR_LEVEL  # noqa: E402

UNIT = "crypto-vol-managed-trend"  # the default unit; the 12-month revision has a paper too
UNITS = (UNIT, "crypto-vol-managed-trend-12m")  # the gated members, each with its paper (#2446)
PARENT = ce.UNIT
SPLIT = "2017-12-31"  # the end of Harvey et al.'s samples, which the unit's source names
LOOKBACKS = (30, 60, 90, 180, 365)  # the diagnostic grid's lookbacks, in days
HORIZONS = ("quarterly", "monthly", "weekly", "daily")  # how often the diagnostic grid acts
AHEAD = 30  # the days ahead whose volatility the asymmetry regression reads
EARLY = "2026-12-02"  # the last day of the parent's paper, before the fall of 3 to 5 December
DRAWS = 5000  # the random gates
SEED = 0  # their seed
# The spanning regressions: the run, then the run it is regressed on.
SPANS = (("rule-net", "parent-net"), ("rule-net", "equal-net"), ("rule-net", "btc-hold"))
NULLS = ("parent-net", "parent-matched", "equal-net", "equal-matched", "btc-hold")
CURVES = ("rule-net", "parent-net", "btc-hold")


def recorded(name: str) -> dict[str, Any]:
    """A unit's recorded backtest.

    Args:
        name: The unit's id.

    Returns:
        The record.
    """
    return json.loads((ce.ROOT / "backtests" / f"{name}.json").read_text())


def check_record(run: Run, record: Mapping[str, Any], name: str) -> float:
    """Stop unless a run matches its recorded backtest on each day.

    The run can start later than the record, when the rule that sets the market's span reads a
    longer window (#2446). Its days must then be the record's last days. Its first day is not
    compared, because on that day it buys its book from cash and the recorded run rebalances.

    Args:
        run: The net run.
        record: The recorded backtest.
        name: The unit's id, for the message.

    Returns:
        The largest difference on a day that is compared.

    Raises:
        SystemExit: The run differs from the record.
    """
    days = [row[0] for row in record["series"]]
    skip = len(days) - len(run.times)  # the record's days before the run starts
    if skip < 0 or list(run.times) != days[skip:]:
        raise SystemExit(f"{name} runs on other days than its recorded backtest")
    pairs = list(zip(run.returns, record["series"][skip:], strict=True))[1 if skip else 0 :]
    worst = max(abs(a - b[1]) for a, b in pairs)
    if worst > ce.TOLERANCE:
        raise SystemExit(f"{name} differs from its recorded backtest by {worst:.2e}")
    return worst


def mean_gross(run: Run) -> float:
    """The run's mean gross exposure.

    Args:
        run: The run.

    Returns:
        The mean of the summed absolute weights over the days.
    """
    return math.fsum(ce.exposure(run)) / len(run.held)


def excess(run: Run) -> list[float]:
    """The run's daily returns over the bills.

    Args:
        run: The run.

    Returns:
        Each day's return less the bill return.
    """
    return [r - b for r, b in zip(run.returns, run.bills, strict=True)]


def all_runs(lab: ce.Lab, parent: units.Strategy) -> dict[str, Run]:  # pragma: no cover (harness)
    """The rule, its parent, their parts and the nulls.

    Args:
        lab: The lab of the rule.
        parent: The parent unit.

    Returns:
        Each run by its name.
    """
    m, venue, unit = lab.m, lab.settings.venue, lab.unit
    bare, nofee = ce.own_fees_off(ce.unspread(m)), ce.free(venue)  # no spread and no fee
    tickers = list(unit.tickers)
    gate_only = ce.variant(unit, window=int(unit.parameters["vol_window"]), target=None)
    runs = {"rule-net": lab.rule(unit, m, venue), "rule-gross": lab.rule(unit, bare, nofee),
            "parent-net": lab.rule(parent, m, venue),
            "parent-gross": lab.rule(parent, bare, nofee),
            "gate-only": lab.rule(gate_only, m, venue),
            "equal-net": lab.policy(one_over_n(tickers, m), m, venue, unit.horizon),
            "btc-hold": lab.policy(buy_and_hold(["BTC-USD"], m), m, venue, None)}  # fmt: skip
    # The matched nulls hold the rule's mean exposure, with no gate.
    g = mean_gross(runs["rule-net"])
    share = g / mean_gross(runs["parent-net"])
    runs["parent-matched"] = lab.policy(ce.times_gross(lab.policy_of(parent), share), m, venue,
                                        unit.horizon)  # fmt: skip
    runs["equal-matched"] = lab.policy(ce.scaled(tickers, m, g), m, venue, unit.horizon)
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
                    "mean_gross": mean_gross(run), "turnover": run.turnover})  # fmt: skip
    for managed, base in SPANS:
        got = cm.spanning(excess(runs[managed]), excess(runs[base]), lags=ce.SPAN_LAGS)
        out.append({"experiment": "spanning", "managed": managed, "base": base, **got})
    for null in NULLS:
        test = hac_test(excess(runs["rule-net"]), excess(runs[null]))
        out.append({"experiment": "sharpe_gap", "against": null,
                    "gap": test.delta * math.sqrt(cm.ANN), "se": test.se * math.sqrt(cm.ANN),
                    "p_value": test.p_value})  # fmt: skip
    return out


def record_line(record: Mapping[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, its checks and its factor loadings.

    Args:
        record: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
    """
    checks = [c for c in record["checks"] if c["name"] != "bad tick"]
    return {"experiment": "record", "verdict": record["verdict"], "run": record["run"][:10],
            "fingerprint": record["fingerprint"], "split": SPLIT, "metrics": record["metrics"],
            "factors": record["factors"],
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(record["checks"]) - len(checks)}  # fmt: skip


def mechanism_lines(m: Market, tickers: Sequence[str], window: int) -> list[dict[str, Any]]:
    """What a coin's trailing return says about its next quarter and about its volatility.

    Args:
        m: The market.
        tickers: The coins.
        window: The rule's window, in days.

    Returns:
        A ``coins`` line with each coin-quarter and the split by sign, then one ``asymmetry``
        line for each coin.
    """
    times = sorted(set().union(*(m.closes[t] for t in tickers)))
    closes = {t: [m.closes[t].get(d) for d in times] for t in tickers}
    first = m.times[0].isoformat()
    rows = [r for r in tm.coin_rows([d.isoformat() for d in times], closes, window)
            if r["quarter"] >= cm.quarters([first])[0][0]]  # fmt: skip
    out = [{"experiment": "coins", "rows": rows, **tm.by_sign(rows)}]
    for t in tickers:
        series = [m.closes[t][d] for d in sorted(m.closes[t])]
        out.append({"experiment": "asymmetry", "coin": t, "past": window, "ahead": AHEAD,
                    **tm.asymmetry(series, window, AHEAD)})  # fmt: skip
    return out


def gate_states(lab: ce.Lab, parent: units.Strategy,
                ) -> tuple[dict, dict, dict]:  # fmt: skip  # pragma: no cover (harness)
    """The gate's state at each quarter's start, and the parent's weights for every state.

    Args:
        lab: The lab of the rule.
        parent: The parent unit.

    Returns:
        The coins that the gate left open in each quarter, the coins that the parent held, and
        the parent's targets for each set of open coins.
    """
    tickers = tuple(lab.unit.tickers)
    subsets: tuple[tm.State, ...] = ((), *((t,) for t in tickers), tickers)
    policies = {s: lab.policy_of(replace(parent, tickers=list(s))) for s in subsets if s}
    rule, states, held, weights = lab.policy_of(lab.unit), {}, {}, {}
    for label, start, _stop in cm.quarters([t.isoformat() for t in lab.m.times]):
        now = lab.m.times[start]
        weights[label] = {s: policies[s](now, {}) if s else {} for s in subsets}
        mine = rule(now, {})
        states[label] = tuple(t for t in tickers if mine.get(t, 0.0) > 0)
        held[label] = tuple(t for t in tickers if weights[label][tickers].get(t, 0.0) > 0)
    return states, held, weights


def gap_lines(runs: Mapping[str, Run], states: Mapping[str, tm.State],
              held: Mapping[str, tm.State]) -> list[dict[str, Any]]:  # fmt: skip
    """The gap to the parent, quarter by quarter, and its split into avoided and missed.

    Args:
        runs: The runs (:func:`all_runs`).
        states: The coins that the gate left open in each quarter.
        held: The coins that the parent held in each quarter.

    Returns:
        The ``gaps`` line, then a ``without`` line: the two Sharpe ratios with the
        quarter of the largest missed gain left out.
    """
    rule, parent = runs["rule-net"], runs["parent-net"]
    rows = tm.quarter_gaps(rule.times, rule.returns, parent.returns)
    for r in rows:
        mine, theirs = states[r["quarter"]], held[r["quarter"]]
        r["state"] = "all" if mine == theirs else ("some" if mine else "none")
        r["open"] = list(mine)
    worst = min(rows, key=lambda r: r["log_gap"])["quarter"]
    span = next((a, b) for q, a, b in cm.quarters(rule.times) if q == worst)
    cut = {}
    for name in ("rule-net", "parent-net"):
        keep = [(r, b) for i, (r, b) in enumerate(zip(runs[name].returns, runs[name].bills,
                                                      strict=True))
                if not span[0] <= i < span[1]]  # fmt: skip
        got = cm.risk([r for r, _ in keep], [b for _, b in keep], dd_se=False)
        cut[name] = {k: got[k] for k in ("excess_sharpe", "a_year")}
    last = SPLIT[:4] + "Q4"  # the last quarter of the source's samples
    sides = {"before": [r for r in rows if r["quarter"] <= last],
             "after": [r for r in rows if r["quarter"] > last]}  # fmt: skip
    return [{"experiment": "gaps", "rows": rows, **tm.gap_split(rows),
             "sides": {k: tm.gap_split(v) for k, v in sides.items()}},
            {"experiment": "without", "quarter": worst, **cut}]  # fmt: skip


def placebo_lines(lab: ce.Lab, runs: Mapping[str, Run], states: Mapping[str, tm.State],
                  held: Mapping[str, tm.State], weights: Mapping[str, Any],
                  ) -> list[dict[str, Any]]:  # fmt: skip  # pragma: no cover (harness)
    """Random gates that close as often as the real one, through the same simulation.

    Args:
        lab: The lab of the rule.
        runs: The runs (:func:`all_runs`).
        states: The coins that the gate left open in each quarter.
        held: The coins that the parent held in each quarter.
        weights: The parent's targets for each set of open coins.

    Returns:
        One line, with the summary and each draw's Sharpe ratio and drawdown.

    Raises:
        SystemExit: The real gate, run this way, doesn't give the rule's returns.
    """
    m, venue, horizon = lab.m, lab.settings.venue, lab.unit.horizon
    rule, parent = runs["rule-net"], runs["parent-net"]
    again = lab.policy(tm.gated(weights, states), m, venue, horizon)
    if max(abs(a - b) for a, b in zip(again.returns, rule.returns, strict=True)) > 1e-12:
        raise SystemExit("the gated parent doesn't reproduce the rule")
    labels = list(states)
    # The quarters before every coin has its windows keep their own state. The windows are
    # the parent's volatility window and the rule's lookback, which can be longer (#2446).
    times = [t.isoformat() for t in m.times]
    starts = [times[a] for _q, a, _b in cm.quarters(times)]
    days = {t: [d.isoformat() for d in m.closes[t]] for t in lab.unit.tickers}
    lookback = int(lab.unit.parameters["lookback"])
    fixed = max(next(i for i, q in enumerate(labels) if len(held[q]) == len(lab.unit.tickers)),
                tm.first_full(starts, days, lookback))  # fmt: skip
    rng, draws = random.Random(SEED), []
    order = [states[q] for q in labels]
    bar = Progress("random gates", DRAWS)
    for _ in range(DRAWS):
        gate = dict(zip(labels, tm.shuffled(order, fixed, rng), strict=True))
        run = lab.policy(tm.gated(weights, gate), m, venue, horizon)
        got = cm.risk(run.returns, run.bills, dd_se=False)
        draws.append({"excess_sharpe": got["excess_sharpe"], "max_dd": got["max_dd"],
                      "dsr": tm.family_dsr(run.returns, parent.returns, run.bills)})  # fmt: skip
        bar.step()
    mine, theirs = (cm.risk(r.returns, r.bills, dd_se=False) for r in (rule, parent))
    return [{"experiment": "placebo", "seed": SEED, "fixed": fixed, "level": DSR_LEVEL,
             "rule_dsr": tm.family_dsr(rule.returns, parent.returns, rule.bills),
             **tm.placebo(mine, draws, theirs, DSR_LEVEL),
             "sharpes": [round(d["excess_sharpe"], 4) for d in draws],
             "drawdowns": [round(d["max_dd"], 4) for d in draws],
             "dsrs": [round(d["dsr"], 4) for d in draws]}]  # fmt: skip


def small(run: Run) -> dict[str, float]:
    """The measures that a diagnostic line keeps.

    Args:
        run: The run.

    Returns:
        The Sharpe ratio over bills, the yearly return, the drawdown and the mean exposure.
    """
    got = cm.risk(run.returns, run.bills, dd_se=False)
    return {**{k: got[k] for k in ("excess_sharpe", "a_year", "max_dd")},
            "mean_gross": mean_gross(run)}  # fmt: skip


def lag_lines(lab: ce.Lab, parent: units.Strategy,
              ) -> list[dict[str, Any]]:  # fmt: skip  # pragma: no cover (harness)
    """The rule with other lookbacks, frequencies and quarterly calendars: a diagnostic.

    Args:
        lab: The lab of the rule.
        parent: The parent unit.

    Returns:
        A ``grid`` line for each frequency and lookback (None for the parent, which has no
        gate), then a ``calendar`` line for each quarterly calendar of the rule and the parent.
    """
    print(
        "running the lookbacks, frequencies and calendars", file=sys.stderr, flush=True
    )  # (#1120)
    m, venue, unit, out = lab.m, lab.settings.venue, lab.unit, []
    bare, nofee = ce.own_fees_off(ce.unspread(m)), ce.free(venue)  # no spread and no fee
    for horizon in HORIZONS:
        for lookback in (None, *LOOKBACKS):
            version = parent if lookback is None else replace(
                unit, parameters={**unit.parameters, "lookback": lookback})  # fmt: skip
            run = lab.rule(replace(version, horizon=horizon), m, venue)
            gross = small(lab.rule(replace(version, horizon=horizon), bare, nofee))
            mine = horizon == unit.horizon and lookback == unit.parameters["lookback"]
            out.append({"experiment": "grid", "horizon": horizon, "lookback": lookback,
                        "registered": mine, "gross_sharpe": gross["excess_sharpe"],
                        **small(run)})  # fmt: skip
    for month in range(3):
        for name, version in (("rule", unit), ("parent", parent)):
            run = lab.policy(tm.staggered(lab.policy_of(version), month), m, venue, "monthly")
            out.append({"experiment": "calendar", "month": month, "name": name, **small(run)})
    return out


def window_lines(runs: Mapping[str, Run]) -> list[dict[str, Any]]:
    """The results of the rule, its parent and BTC by crypto cycle and by the source's split.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        A line for each window. The split's lines also give the Sharpe ratios over bills.
    """
    times = runs["rule-net"].times
    last = times[-1][:10]
    sides = (("before", times[0][:10], SPLIT), ("after", "2018-01-01", last))
    out = []
    for kind, spans in (("cycle", ce.CYCLES), ("split", sides)):
        for label, start, end in spans:
            row: dict[str, Any] = {"experiment": kind, "window": label}
            for name in CURVES:
                run = runs[name]
                row[name] = cm.window_return(times, run.returns, start, end)
                if kind == "split":
                    inside = [(r, b) for t, r, b in zip(times, run.returns, run.bills, strict=True)
                              if start <= t[:10] <= end]  # fmt: skip
                    got = cm.risk([r for r, _ in inside], [b for _, b in inside], dd_se=False)
                    row[name] |= {k: got[k] for k in ("excess_sharpe", "excess_sharpe_se")}
            row["bills"] = cm.window_return(times, runs["rule-net"].bills, start, end)
            out.append(row)
    return out


def early_line(runs: Mapping[str, Run]) -> dict[str, Any]:
    """The Sharpe ratio and the drawdown of the rule and its parents up to :data:`EARLY`.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The line.
    """
    out: dict[str, Any] = {"experiment": "early", "end": EARLY}
    stop = sum(t[:10] <= EARLY for t in runs["rule-net"].times)
    for name in ("rule-net", "parent-net", "parent-matched"):
        got = cm.risk(runs[name].returns[:stop], runs[name].bills[:stop], dd_se=False)
        out[name] = {k: got[k] for k in ("excess_sharpe", "a_year", "max_dd")}
    return out


def paper_trade_line(lines: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """How long a paper trade must run to see the Sharpe ratio, and the gap to the parent.

    The years for the gap scale the standard error that the sample gives. They ask how long a
    one-sided 5% test with 80% power needs, if the true gap has the size measured here.

    Args:
        lines: The run and the window lines.

    Returns:
        The line.
    """
    whole = next(x for x in lines if x.get("name") == "rule-net")["excess_sharpe"]
    after = next(x for x in lines if x["experiment"] == "split" and x["window"] == "after")
    later = after["rule-net"]["excess_sharpe"]
    gap = next(x for x in lines if x["experiment"] == "sharpe_gap" and x["against"] == "parent-net")
    sample = next(x for x in lines if x.get("name") == "rule-net")["periods"] / cm.ANN
    # The error falls with the root of the years, so a one-year error is se × √sample.
    one_year = abs(gap["gap"]) / (gap["se"] * math.sqrt(sample))
    return {"experiment": "paper_trade", "sharpe": whole, "years": cm.paper_trade_years(whole),
            "sharpe_after": later, "years_after": cm.paper_trade_years(later),
            "years_gap": cm.paper_trade_years(one_year)}  # fmt: skip


def curve_line(runs: Mapping[str, Run]) -> dict[str, Any]:
    """The weekly wealth and drawdown of the rule, its parent and BTC.

    Args:
        runs: The runs (:func:`all_runs`).

    Returns:
        The line.
    """
    times = runs["rule-net"].times
    return {"experiment": "curves", **{k: cm.weekly(times, runs[k].returns) for k in CURVES}}


def main(argv: Sequence[str] | None = None) -> None:  # pragma: no cover (harness, local store)
    """Run every experiment on one gated unit and write the results to its paper.

    Args:
        argv: The arguments: the unit, one of :data:`UNITS` (default :data:`UNIT`).
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("unit", nargs="?", default=UNIT, choices=UNITS)
    name = parser.parse_args(argv).unit
    record = recorded(name)
    lab = ce.lab(record, name)
    parent = lab.registry.strategies[PARENT]
    print("running the rule, its parent and the nulls", file=sys.stderr, flush=True)  # (#1120)
    runs = all_runs(lab, parent)
    worst = max(check_record(runs["rule-net"], record, name),
                check_record(runs["parent-net"], recorded(PARENT), PARENT))  # fmt: skip
    states, held, weights = gate_states(lab, parent)
    lines = [*run_lines(runs), {**record_line(record), "replication_error": worst},
             {"experiment": "costs",  # over the bills, as each Sharpe ratio in the paper is
              **cm.cost_share(excess(runs["rule-gross"]), excess(runs["rule-net"]))},
             early_line(runs),
             *mechanism_lines(lab.m, lab.unit.tickers, int(lab.unit.parameters["lookback"])),
             *gap_lines(runs, states, held),
             *placebo_lines(lab, runs, states, held, weights), *lag_lines(lab, parent),
             *window_lines(runs)]  # fmt: skip
    lines += [paper_trade_line(lines), curve_line(runs)]
    out = ce.ROOT / "papers" / name / "results.jsonl"  # the paper's folder is the unit's id
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {out.relative_to(ce.ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
