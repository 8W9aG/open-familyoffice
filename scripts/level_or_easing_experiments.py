"""Run the experiments of the paper on ``vwehx-lending-standards-level-or-easing`` (#2711).

The strategy holds VWEHX when either of two earlier trials of its family holds it. These are
the change rule (``vwehx-lending-standards``) and the level rule
(``vwehx-lending-standards-level``). This script runs the experiments of
``scripts/lending_experiments.py``. It also runs both earlier rules on the same market and
days. Each quarter gets a class from the states of the earlier rules. This rule differs from
the change rule only in the quarters that the level rule alone holds. The net run must match
``backtests/vwehx-lending-standards-level-or-easing.json`` on each day. Each earlier rule must
match its own record. The results go to
``papers/vwehx-lending-standards-level-or-easing/results.jsonl``:

    uv run python scripts/backtest.py vwehx-lending-standards-level-or-easing --family
    uv run python scripts/level_or_easing_experiments.py
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import lending_experiments as le  # noqa: E402
import lending_model as lm  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.evaluation.harness import Run, strategy_policy  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.strategies import records, targets_for  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "vwehx-lending-standards-level-or-easing"
CHANGE = "vwehx-lending-standards"  # the change rule, the family's best member
LEVEL = "vwehx-lending-standards-level"  # the level rule, rejected
# Each earlier rule's run name in the results, by its unit.
SIBLINGS = {CHANGE: "change-net", LEVEL: "level-net"}
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
FUND = "VWEHX"
TRIALS = 4  # the trials of the family hyg-lending-standards when the backtest was recorded
# The runs that the cycles and the spans report: the lending paper's, and both earlier rules.
NAMES = (*le.NAMES, "change-net", "level-net")
CURVES = ("rule-net", "change-net", "hold")  # the runs that the wealth figure draws
EVERY = 5  # the trading days between the points of Figure 1, as in the lending paper
LEFT_OUT = (("without the crisis", *le.CRISIS),)
RATES = ("2022", "2022-01-01", "2022-12-31")  # the rise of rates, when the level rule held
# The classes of a quarter, by which earlier rule holds the fund, in the order of the paper.
CLASSES = ("both", "change", "level", "neither")


def quarter_class(change: bool, level: bool) -> str:
    """The class of a quarter, from the states of the two earlier rules.

    Args:
        change: Whether the change rule holds the fund in the quarter.
        level: Whether the level rule holds the fund in the quarter.

    Returns:
        "both", "change" (the change rule only), "level" (the level rule only) or "neither".
    """
    if change and level:
        return "both"
    if change:
        return "change"
    return "level" if level else "neither"


def classed_rows(rows: Sequence[Mapping[str, Any]], change: Sequence[bool],
                 level: Sequence[bool]) -> list[dict[str, Any]]:  # fmt: skip
    """The quarters' rows, each with its class and whether the rule's state fits the class.

    The rule holds the fund when either earlier rule holds it. So ``fits`` is true when the
    rule holds the fund in every class but "neither", and holds bills in "neither".

    Args:
        rows: The quarters' rows (``lending_model.segment_rows``), in order.
        change: The change rule's state in each quarter.
        level: The level rule's state in each quarter.

    Returns:
        The rows, each with ``class`` and ``fits`` added.
    """
    out = []
    for row, c, v in zip(rows, change, level, strict=True):
        cls = quarter_class(c, v)
        out.append({**row, "class": cls, "fits": row["held"] is (cls != "neither")})
    return out


def class_summary(xs: Sequence[float]) -> dict[str, float]:
    """The fund's excess returns over bills in one class of quarter, summarised.

    Args:
        xs: The fund's excess return over bills in each quarter of the class.

    Returns:
        The number of quarters, the mean, the standard deviation, the t-statistic of the
        mean, the share of quarters above bills, and the compound excess: the product of
        one plus each excess, less one. With fewer than two quarters, the spread and the
        t-statistic are not a number.
    """
    n = len(xs)
    mean = statistics.fmean(xs) if xs else math.nan
    sd = statistics.stdev(xs) if n > 1 else math.nan
    t = mean / (sd / math.sqrt(n)) if n > 1 and sd > 0 else math.nan
    return {"quarters": n, "mean": mean, "sd": sd, "t": t,
            "hit_rate": sum(x > 0 for x in xs) / n if n else math.nan,
            "compound": math.prod(1 + x for x in xs) - 1}  # fmt: skip


def class_line(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The fund's excess return over bills in each class of quarter.

    Args:
        rows: The classed rows (:func:`classed_rows`).

    Returns:
        The line: a summary for each class and for all the quarters, the count of rows whose
        state fits their class, and the rows themselves.
    """
    by = {c: class_summary([r["excess"] for r in rows if r["class"] == c]) for c in CLASSES}
    by["all"] = class_summary([r["excess"] for r in rows])
    return {"experiment": "classes", **by, "fits": sum(bool(r["fits"]) for r in rows),
            "quarters": len(rows), "rows": [dict(r) for r in rows]}  # fmt: skip


def class_window_line(rows: Sequence[Mapping[str, Any]], kind: str,
                      window: tuple[str, str, str]) -> dict[str, Any]:  # fmt: skip
    """The quarters of one class, split into those that start in a window and the others.

    Args:
        rows: The classed rows (:func:`classed_rows`).
        kind: The class.
        window: A label, the first day and the last day.

    Returns:
        The line: a summary (:func:`class_summary`) of the quarters inside the window, and
        one of the quarters outside it.
    """
    label, start, end = window
    mine = [r for r in rows if r["class"] == kind]
    inside = [r["excess"] for r in mine if start <= r["start"] <= end]
    outside = [r["excess"] for r in mine if not start <= r["start"] <= end]
    return {"experiment": "class_window", "class": kind, "window": label,
            "inside": class_summary(inside), "outside": class_summary(outside)}  # fmt: skip


def increment_line(runs: Mapping[str, Run], bills: Sequence[float], ann: float,
                   lags: int = le.SPAN_LAGS) -> dict[str, Any]:  # fmt: skip
    """What the rule adds to the change rule: the daily difference, and a regression.

    The difference of the two net runs comes from the quarters that the level rule alone
    holds, and from the fees. The regression asks
    whether the rule's excess return over bills has an alpha over the change rule's.

    Args:
        runs: The runs, with ``rule-net`` and ``change-net``.
        bills: The daily bill returns.
        ann: The periods in a year.
        lags: The Newey–West lags of the regression.

    Returns:
        The line: the difference's mean a year, its volatility, its ratio of the two
        (an information ratio), the share of days that it is not zero, and the regression.
    """
    rule, change = runs["rule-net"].returns, runs["change-net"].returns
    diff = [a - b for a, b in zip(rule, change, strict=True)]
    mean, sd = statistics.fmean(diff), statistics.pstdev(diff)
    ex = {k: [r - b for r, b in zip(runs[k].returns, bills, strict=True)]
          for k in ("rule-net", "change-net")}  # fmt: skip
    return {"experiment": "increment", "mean_a_year": mean * ann,
            "volatility": sd * math.sqrt(ann), "ir": mean / sd * math.sqrt(ann) if sd else 0.0,
            "active": sum(abs(d) > 1e-12 for d in diff) / len(diff),
            "spanning": cm.spanning(ex["rule-net"], ex["change-net"], lags=lags,
                                    ann=ann)}  # fmt: skip


def year_lines(runs: Mapping[str, Run],
               names: Sequence[str] = ("rule-net", "change-net", "level-net", "hold"),
               ) -> list[dict[str, Any]]:  # fmt: skip
    """Each calendar year's compound return of each run in ``names``.

    Args:
        runs: The runs.
        names: The runs to report.

    Returns:
        One line for each calendar year that the run touches.
    """
    times = runs["rule-net"].times
    out = []
    for year in sorted({t[:4] for t in times}):
        row: dict[str, Any] = {"experiment": "year", "year": int(year)}
        for name in names:
            got = cm.window_return(times, runs[name].returns, f"{year}-01-01", f"{year}-12-31")
            row[name] = got["total"]
        out.append(row)
    return out


def record_line(recorded: Mapping[str, Any],
                siblings: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:  # fmt: skip
    """The recorded backtest's verdict, checks, split, metrics and factor fit.

    Args:
        recorded: The recorded backtest.
        siblings: The earlier rules' recorded backtests, by unit.

    Returns:
        The line. The bad-tick warnings are counted, not listed. Each earlier rule gives its
        verdict, its net and its benchmark's metrics, and its deflated Sharpe ratio.
    """
    oos = recorded["out of sample"]
    checks = [c for c in recorded["checks"] if c["name"] != "bad tick"]
    return {"experiment": "record", "verdict": recorded["verdict"],
            "dsr": recorded["metrics"]["dsr"], "trials": TRIALS, "run": recorded["run"][:10],
            "start": recorded["start"][:10], "end": recorded["end"][:10],
            "periods": recorded["periods"], "fingerprint": recorded["fingerprint"],
            "split": oos["split"], "before": oos["before"], "after": oos["after"],
            "net": recorded["strategy, net"], "hold_net": recorded["buy and hold"],
            "metrics": recorded["metrics"], "factors": recorded.get("factors", {}),
            "in_market": recorded.get("in_market"),
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks),
            "siblings": {u: {"verdict": s["verdict"], "dsr": s["metrics"]["dsr"],
                             "start": s["start"][:10], "end": s["end"][:10],
                             "net": s["strategy, net"], "hold": s["buy and hold"]}
                         for u, s in siblings.items()}}  # fmt: skip


def matches(run: Run, series: Sequence[Sequence[Any]]) -> float:
    """The largest gap between a run's returns and a record's, on the days they share.

    Args:
        run: The run.
        series: The record's rows, each ``[time, the rule's return, the benchmark's]``.

    Returns:
        The largest absolute gap. A run that shares no day with the record gives infinity.
    """
    rec = {row[0]: row[1] for row in series}
    gaps = [abs(r - rec[t]) for t, r in zip(run.times, run.returns, strict=True) if t in rec]
    return max(gaps) if gaps else math.inf


def sibling_runs(lab_: le.Lab,  # pragma: no cover (harness and local store)
                 siblings: Mapping[str, Mapping[str, Any]]) -> dict[str, Run]:  # fmt: skip
    """Run each earlier rule on the unit's market and days, and check it against its record.

    Args:
        lab_: The unit's lab.
        siblings: The earlier rules' recorded backtests, by unit.

    Returns:
        Each earlier rule's net run, by its name in :data:`SIBLINGS`.

    Raises:
        SystemExit: A run differs from its record on a day that both hold.
    """
    registry = units.load()
    data = records(registry, Store(CACHE / UNIT), [lab_.unit])
    out = {}
    for unit_id, name in SIBLINGS.items():
        unit = registry.strategies[unit_id]
        pol = strategy_policy(registry, unit, data, targets_for(unit), lab_.settings.feed)
        run = lab_.run(pol)
        worst = matches(run, siblings[unit_id]["series"])
        if worst > le.TOLERANCE:
            raise SystemExit(f"{unit_id} differs from its recorded backtest by {worst:.2e}")
        out[name] = run
    return out


def paper_trade_line(lines: Sequence[Mapping[str, Any]], ann: float) -> dict[str, Any]:
    """The years of paper trade that the rule's Sharpe ratios need.

    Args:
        lines: The run lines, with the rule's.
        ann: The periods in a year.

    Returns:
        The line.
    """
    rule = next(x for x in lines if x.get("name") == "rule-net")
    sharpe, monthly = rule["excess_sharpe"], rule["monthly_sharpe"]
    return {"experiment": "paper_trade", "sharpe": sharpe, "ann": ann,
            "years": cm.paper_trade_years(sharpe),
            "years_half": cm.paper_trade_years(sharpe / 2), "monthly_sharpe": monthly,
            "years_monthly": cm.paper_trade_years(monthly)}  # fmt: skip


def main() -> None:  # pragma: no cover (harness and local store)
    """Run every experiment and write the results."""
    recorded = json.loads(RECORD.read_text())
    siblings = {u: json.loads((ROOT / "backtests" / f"{u}.json").read_text()) for u in SIBLINGS}
    lab_ = le.lab(recorded, UNIT)
    print("running the rule, the fund and the nulls", file=sys.stderr, flush=True)  # (#1120)
    runs, decided = le.all_runs(lab_, recorded, FUND)
    print("running the change rule and the level rule", file=sys.stderr, flush=True)
    runs.update(sibling_runs(lab_, siblings))
    times, bills = runs["rule-net"].times, list(runs["rule-net"].bills)
    ann = le.years_per(list(times))
    timing = le.timing_lines(runs, decided, ann)
    segs = lm.segments(times, decided)
    states = {k: [bool(runs[k].held[s]) for s, _ in segs] for k in ("change-net", "level-net")}
    rows = classed_rows(timing[0]["rows"], states["change-net"], states["level-net"])
    lines = [*le.run_lines(runs, bills, ann), record_line(recorded, siblings),
             le.cost_line(runs, ann), *timing, class_line(rows),
             class_window_line(rows, "level", RATES),
             increment_line(runs, bills, ann),
             *le.window_lines(runs, ann, le.CYCLES, le.SPANS, LEFT_OUT, NAMES),
             *year_lines(runs)]  # fmt: skip
    lines.append(paper_trade_line(lines, ann))
    lines.append(le.curve_line(runs, decided, EVERY, CURVES))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
