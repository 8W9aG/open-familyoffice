"""Run the experiments of the paper on ``crypto-vol-managed-variance-30d`` (#2544).

The rule is ``crypto-vol-managed-variance`` with a 30-day window in place of 90 days. The
30-day window lets the rule start one quarter before its 90-day relatives. So the script
uses two labs. The first runs the rule over its own whole span. The second runs the rule, its
90-day relative, the root ``crypto-vol-managed`` and the nulls over the span that all three
share. Each net run must match its recorded backtest on each day that it shares with that
record, or the script stops. The rule's run from the shared start is the exception. It
differs from its record while Ether trades little. The harness caps each fill at a share of
the bar's volume, and the record has more money to trade. The script records where.
No run is recorded, so the script adds no trial to the family. The results go to
``papers/crypto-vol-managed-variance-30d/results.jsonl``:

    uv run python scripts/backtest.py crypto-vol-managed-variance-30d --family
    uv run python scripts/cryptovol_window_experiments.py

Then draw the figures with ``scripts/paper_figures.py``.
"""

from __future__ import annotations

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
import cryptovol_window_model as wm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.benchmarks import buy_and_hold, one_over_n  # noqa: E402
from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.evaluation.stats.sharpe_test import hac_test  # noqa: E402

UNIT = "crypto-vol-managed-variance-30d"
VARIANCE = "crypto-vol-managed-variance"  # the rule's parent: the same rule on 90 days
ROOT_UNIT = ce.UNIT  # the family's root, which scales by volatility over 90 days
OUT = ce.ROOT / "papers" / UNIT / "results.jsonl"
SPLIT = "2015-12-31"  # Moreira and Muir's sample end, which the unit's source names
SHARED = "2016-01-02"  # the first day of the 90-day members' runs
FORECAST = (30, 90)  # the trailing windows whose forecasts the paper compares, in days
AHEADS = (30, 90)  # the days ahead whose volatility a month-start forecast reads
SWEEP = (14, 30, 45, 60, 90, 120)  # the sweep's windows, in days; a diagnostic, not trials
# The Sharpe-gap tests: the run, then the run it is tested against.
GAPS = (("rule-net", "variance-net"), ("rule-at-variance", "variance-net"),
        ("rule-net", "root-net"), ("rule-net", "root-matched"), ("rule-net", "equal-net"),
        ("rule-net", "btc-hold"))  # fmt: skip
# The spanning regressions: the run, then the run it is regressed on.
SPANS = (("rule-net", "variance-net"), ("rule-net", "root-net"), ("rule-net", "equal-net"))
CURVES = ("rule-net", "variance-net", "root-matched", "btc-hold")
WINDOWS = ("rule-net", "variance-net", "root-net", "root-matched", "equal-net", "btc-hold")


def with_window(unit: units.Strategy, window: int) -> units.Strategy:
    """The unit with another trailing window, for its weights and for its scale.

    Args:
        unit: A unit of the family.
        window: The trailing window, in days.

    Returns:
        The changed unit. It is never recorded, so it is not a trial.
    """
    return replace(unit, parameters={**unit.parameters, "vol_window": window})


def matched(lab: ce.Lab, unit: units.Strategy, run: Run, gross: float) -> Run:  # pragma: no cover
    """A unit's run at another mean exposure: its weights times one constant share.

    Args:
        lab: The lab to run in.
        unit: The unit.
        run: The unit's own net run, for its mean exposure.
        gross: The mean exposure to match. It must be at most the run's own.

    Returns:
        The run.
    """
    share = gross / te.mean_gross(run)
    return lab.policy(ce.times_gross(lab.policy_of(unit), share), lab.m, lab.settings.venue,
                      unit.horizon)  # fmt: skip


def shared_runs(lab: ce.Lab, rule: units.Strategy,
                root: units.Strategy) -> dict[str, Run]:  # fmt: skip  # pragma: no cover
    """The rule, its 90-day relative, the root and the nulls, on the span they share.

    Args:
        lab: The lab of the 90-day relative, whose market starts on :data:`SHARED`.
        rule: The 30-day rule.
        root: The family's root.

    Returns:
        Each run by its name.

    Raises:
        SystemExit: A run's days differ from the rule's.
    """
    m, venue = lab.m, lab.settings.venue
    bare, nofee = ce.own_fees_off(ce.unspread(m)), ce.free(venue)  # no spread and no fee
    tickers = list(rule.tickers)
    book = ce.variant(root, window=int(rule.parameters["vol_window"]), target=None)
    runs = {"rule-net": lab.rule(rule, m, venue), "rule-gross": lab.rule(rule, bare, nofee),
            "variance-net": lab.rule(lab.unit, m, venue), "root-net": lab.rule(root, m, venue),
            "book-gross": lab.rule(book, bare, nofee),
            "equal-net": lab.policy(one_over_n(tickers, m), m, venue, rule.horizon),
            "btc-hold": lab.policy(buy_and_hold(["BTC-USD"], m), m, venue, None)}  # fmt: skip
    # The rule held at its 90-day relative's lower exposure, and the root at the rule's.
    runs["rule-at-variance"] = matched(lab, rule, runs["rule-net"],
                                       te.mean_gross(runs["variance-net"]))  # fmt: skip
    runs["root-matched"] = matched(lab, root, runs["root-net"], te.mean_gross(runs["rule-net"]))
    for name, run in runs.items():
        if run.times != runs["rule-net"].times:
            raise SystemExit(f"{name} runs on other days than the rule")
    return runs


def run_lines(runs: Mapping[str, Run]) -> list[dict[str, Any]]:
    """Each run's measures, the regressions in :data:`SPANS` and the tests in :data:`GAPS`.

    Args:
        runs: The runs (:func:`shared_runs`).

    Returns:
        A ``run`` line for each run, a ``spanning`` line for each pair in :data:`SPANS`, and a
        ``sharpe_gap`` line for each pair in :data:`GAPS`.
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
    for name, null in GAPS:
        test = hac_test(te.excess(runs[name]), te.excess(runs[null]))
        out.append({"experiment": "sharpe_gap", "run": name, "against": null,
                    "gap": test.delta * math.sqrt(cm.ANN), "se": test.se * math.sqrt(cm.ANN),
                    "p_value": test.p_value})  # fmt: skip
    return out


def whole_line(whole: Run, btc: Run) -> dict[str, Any]:
    """The rule over its own whole span, and its first quarter, which no relative has.

    Args:
        whole: The rule's net run over its recorded span.
        btc: Bitcoin held, on the same days.

    Returns:
        The line. ``first`` holds the days before :data:`SHARED`, and ``shared`` the rest.
    """
    times = whole.times
    cut = next(i for i, t in enumerate(times) if t[:10] >= SHARED)
    first, rest = slice(0, cut), slice(cut, None)
    return {"experiment": "whole", "start": times[0][:10], "end": times[-1][:10],
            **cm.risk(whole.returns, whole.bills, dd_se=False),
            "first": {"start": times[0][:10], "end": times[cut - 1][:10], "days": cut,
                      **cm.risk(whole.returns[first], whole.bills[first], dd_se=False),
                      "btc_total": math.prod(1 + r for r in btc.returns[first]) - 1,
                      "bills_total": math.prod(1 + r for r in whole.bills[first]) - 1,
                      "mean_gross": math.fsum(ce.exposure(whole)[first]) / cut},
            "shared": cm.risk(whole.returns[rest], whole.bills[rest], dd_se=False)}  # fmt: skip


def start_line(shared: Run, whole: Run) -> dict[str, Any]:
    """Where the rule's run from :data:`SHARED` differs from its run over its whole span.

    Both runs hold the same weights, but the whole run starts a quarter earlier with the same
    capital, and so it trades more money. The harness caps each fill at a share of the bar's
    volume, so the two runs can differ while a coin trades little.

    Args:
        shared: The rule's net run from :data:`SHARED`.
        whole: The rule's net run over its whole span.

    Returns:
        The days after the first on which the two differ by more than ``ce.TOLERANCE``, the
        first and last such day, and the largest difference.
    """
    own = dict(zip(whole.times, whole.returns, strict=True))
    gaps = [(t[:10], abs(r - own[t])) for t, r in zip(shared.times[1:], shared.returns[1:],
                                                       strict=True)]  # fmt: skip
    bad = [g for g in gaps if g[1] > ce.TOLERANCE]
    return {
        "experiment": "start",
        "days": len(bad),
        "first": bad[0][0] if bad else None,
        "last": bad[-1][0] if bad else None,
        "largest": max((g[1] for g in gaps), default=0.0),
    }


def forecast_lines(runs: Mapping[str, Run]) -> list[dict[str, Any]]:
    """How well each trailing window forecasts the book's risk, and the quarters in thirds.

    The rule's own book, before its scale and before costs, is the book whose risk both
    windows forecast. So the comparison changes only the window.

    Args:
        runs: The runs (:func:`shared_runs`).

    Returns:
        A ``forecast`` line for the quarters and for each month-start horizon in
        :data:`AHEADS`, then the ``quarters`` line and a ``third`` line for each third.
    """
    times, book = runs["rule-net"].times, runs["book-gross"].returns
    out: list[dict[str, Any]] = []
    starts = [s for _, s, _ in cm.quarters(times)]
    rows = {w: cm.quarter_rows(times, book, vm.rebalanced(ce.exposure(runs["rule-net"])), w)
            for w in FORECAST}  # fmt: skip
    common = set.intersection(*({r["quarter"] for r in rows[w]} for w in FORECAST))
    for w in FORECAST:
        mine = [r for r in rows[w] if r["quarter"] in common]
        out.append({"experiment": "forecast", "at": "quarter", "window": w,
                    **wm.forecast_score([r["prior_vol"] for r in mine],
                                        [r["next_vol"] for r in mine])})  # fmt: skip
    months = wm.month_starts(times)
    for ahead in AHEADS:
        got = wm.forecast_rows(book, months, FORECAST, ahead)
        for w in FORECAST:
            out.append({"experiment": "forecast", "at": f"month, {ahead} days", "window": w,
                        **wm.forecast_score([r["prior"][w] for r in got],
                                            [r["next"] for r in got])})  # fmt: skip
    var = cm.quarter_rows(times, book, vm.rebalanced(ce.exposure(runs["variance-net"])),
                          FORECAST[0])  # fmt: skip
    merged = vm.merge_exposure(rows[FORECAST[0]], var)
    quarters_line = {"experiment": "quarters", "rows": merged, "starts": len(starts),
                     "rule_changes": wm.scale_changes([r["exposure"] for r in merged]),
                     "variance_changes": wm.scale_changes([r["parent_exposure"]
                                                           for r in merged])}  # fmt: skip
    return [*out, quarters_line, *({"experiment": "third", **t} for t in vm.thirds(merged))]


def sweep_lines(lab: ce.Lab, rule: units.Strategy,
                root: units.Strategy) -> list[dict[str, Any]]:  # fmt: skip  # pragma: no cover
    """Both scales over the windows of :data:`SWEEP`, on the shared span.

    The sweep is a diagnostic, not trials: the verdict reads only the registered window.

    Args:
        lab: The lab of the 90-day relative.
        rule: The 30-day rule, whose variance scale the sweep moves.
        root: The family's root, whose volatility scale the sweep moves.

    Returns:
        A ``sweep`` line for each scale and window.
    """
    out: list[dict[str, Any]] = []
    bar = Progress("the sweep of the windows", 2 * len(SWEEP))  # (#1120)
    for scale, unit in (("variance", rule), ("volatility", root)):
        for window in SWEEP:
            run = lab.rule(with_window(unit, window), lab.m, lab.settings.venue)
            got = cm.risk(run.returns, run.bills, dd_se=False)
            out.append({"experiment": "sweep", "scale": scale, "window": window,
                        "excess_sharpe": got["excess_sharpe"], "a_year": got["a_year"],
                        "volatility": got["volatility"], "max_dd": got["max_dd"],
                        "mean_gross": te.mean_gross(run), "turnover": run.turnover})  # fmt: skip
            bar.step()
    return out


def window_lines(runs: Mapping[str, Run]) -> list[dict[str, Any]]:
    """The results of the runs in :data:`WINDOWS` by crypto cycle and by half.

    Args:
        runs: The runs (:func:`shared_runs`).

    Returns:
        A line for each window. The halves also give the Sharpe ratios over bills and the
        drawdowns.
    """
    times = runs["rule-net"].times
    out = []
    for kind, spans in (("cycle", ce.CYCLES), ("half", ce.HALVES)):
        for label, start, end in spans:
            row: dict[str, Any] = {"experiment": kind, "window": label}
            for name in WINDOWS:
                run = runs[name]
                inside = [(r, b) for t, r, b in zip(times, run.returns, run.bills, strict=True)
                          if start <= t[:10] <= end]  # fmt: skip
                got = cm.risk([r for r, _ in inside], [b for _, b in inside], dd_se=False)
                row[name] = {k: got[k] for k in ("total", "excess_sharpe", "max_dd")}
            row["bills"] = cm.window_return(times, runs["rule-net"].bills, start, end)
            out.append(row)
    return out


def paper_trade_line(lines: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """How long a paper trade must run to see the Sharpe ratio, and the gaps to the relatives.

    Args:
        lines: The run, the half and the Sharpe-gap lines.

    Returns:
        The line. Each ``years_gap`` entry is the length that a one-sided 5% test with 80%
        power needs, if the true gap has the size measured here.
    """
    rule = next(x for x in lines if x.get("name") == "rule-net")
    later = next(x for x in lines if x["experiment"] == "half" and x["window"] == "2021-2026")
    sample = rule["periods"] / cm.ANN
    years_gap = {}
    for x in lines:
        if x["experiment"] == "sharpe_gap" and x["run"] == "rule-net":
            # The error falls with the root of the years, so a one-year error is se × √sample.
            one_year = abs(x["gap"]) / (x["se"] * math.sqrt(sample))
            years_gap[x["against"]] = cm.paper_trade_years(one_year) if one_year > 0 else math.inf
    whole, half = rule["excess_sharpe"], later["rule-net"]["excess_sharpe"]
    return {"experiment": "paper_trade", "sharpe": whole, "years": cm.paper_trade_years(whole),
            "sharpe_later": half, "years_later": cm.paper_trade_years(half),
            "years_gap": years_gap}  # fmt: skip


def curve_line(runs: Mapping[str, Run]) -> dict[str, Any]:
    """The weekly wealth and drawdown of the runs in :data:`CURVES`, and both scales' exposure.

    Args:
        runs: The runs (:func:`shared_runs`).

    Returns:
        The line.
    """
    times = runs["rule-net"].times
    exposure = {k: [[t[:10], round(e, 4)] for t, e in
                    zip(times[::7], ce.exposure(runs[k])[::7], strict=True)]
                for k in ("rule-net", "variance-net")}  # fmt: skip
    return {"experiment": "curves", "exposure": exposure,
            **{k: cm.weekly(times, runs[k].returns) for k in CURVES}}  # fmt: skip


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results to the paper's folder."""
    record = te.recorded(UNIT)
    own = ce.lab(record, UNIT)
    print("running the rule over its whole span", file=sys.stderr, flush=True)  # (#1120)
    whole = own.rule(own.unit, own.m, own.settings.venue)
    btc = own.policy(buy_and_hold(["BTC-USD"], own.m), own.m, own.settings.venue, None)
    worst = te.check_record(whole, record, UNIT)
    lab = ce.lab(te.recorded(VARIANCE), VARIANCE)
    root = lab.registry.strategies[ROOT_UNIT]
    print("running the rule, its relatives and the nulls", file=sys.stderr, flush=True)
    runs = shared_runs(lab, own.unit, root)
    for name, unit in (("variance-net", VARIANCE), ("root-net", ROOT_UNIT)):
        worst = max(worst, te.check_record(runs[name], te.recorded(unit), unit))
    lines = [
        *run_lines(runs),
        whole_line(whole, btc),
        start_line(runs["rule-net"], whole),
        {
            **te.record_line(record),
            "split": SPLIT,
            "replication_error": worst,
            "after": record["out of sample"]["after"],
        },
        {
            "experiment": "costs",  # over the bills, as each Sharpe ratio in the paper is
            **cm.cost_share(te.excess(runs["rule-gross"]), te.excess(runs["rule-net"])),
        },
        *forecast_lines(runs),
        *window_lines(runs),
        *sweep_lines(lab, own.unit, root),
    ]
    lines += [paper_trade_line(lines), curve_line(runs)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ce.ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
