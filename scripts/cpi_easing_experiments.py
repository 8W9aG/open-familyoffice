"""Run the experiments of the paper on the strategy ``vwehx-cpi-easing`` (#2685).

The strategy holds the same fund as ``vwehx-lending-standards``, so this script runs the
same experiments with ``scripts/lending_experiments.py``'s functions. It adds what the
signal of inflation needs: the episodes in which the rule holds bills, and each year's
return. It reads the bars that ``scripts/backtest.py vwehx-cpi-easing`` pulled into its
local store. The net run must match ``backtests/vwehx-cpi-easing.json`` on each day. The
results go to ``papers/vwehx-cpi-easing/results.jsonl``:

    uv run python scripts/backtest.py vwehx-cpi-easing
    uv run python scripts/cpi_easing_experiments.py
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cryptovol_model as cm  # noqa: E402
import lending_experiments as le  # noqa: E402

from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "vwehx-cpi-easing"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
OUT = ROOT / "papers" / UNIT / "results.jsonl"
FUND = "VWEHX"
TRIALS = 1  # the trials of the unit's family when its backtest was recorded
SPLIT = "2019-12-31"  # the last day that the dependency graph's build of 2020-01-01 saw
CRISIS = ("2007-07-01", "2009-12-31")  # the financial crisis
SURGE = ("2021-01-01", "2022-12-31")  # the inflation of 2021 and 2022
# The falls of high yield, each from its first to its last day. The first is the fall of
# 1980 to 1982. The others are the credit cycles of ``vwehx-lending-standards``.
CYCLES = (
    ("1980-1982", "1980-04-02", "1982-12-31"),
    ("1989-1991", "1989-01-01", "1991-12-31"),
    ("1998-2002", "1998-01-01", "2002-12-31"),
    ("2007-2009", "2007-01-01", "2009-12-31"),
    ("2020", "2020-01-01", "2020-12-31"),
    ("2022-2023", "2022-01-01", "2023-12-31"),
)
# The spans: the 1980s, the rest of the build's span, the build's whole span, and after it.
SPANS = (("1980-1989", "1980-04-02", "1989-12-31"), ("1990-2019", "1990-01-01", SPLIT),
         ("1980-2019", "1980-04-02", SPLIT), ("2020-2026", "2020-01-01", "2026-12-31"),
         ("1990-2026", "1990-01-01", "2026-12-31"))  # fmt: skip
# ⌊4(T/100)^(2/9)⌋ at T = 11,767 gives 11; 21 and 63 are a month and a quarter of days.
LAGS = (11, 21, 63)
EVERY = 10  # the trading days between the points of Figure 1, which keeps its SVG small
LEFT_OUT = (("without the crisis", *CRISIS), ("without 2021-2022", *SURGE))


def as_read(obs: Sequence[dict[str, Any]], day: str) -> list[float]:
    """The CPI's monthly values in order, each as it was public at the end of a day.

    Args:
        obs: The CPI's observations, each with its month (``time``), the time it became
            public (``values.known``, in seconds since 1970) and its ``values.value``.
        day: The day, as "YYYY-MM-DD".

    Returns:
        The latest public value of each month that was public by the end of the day.
    """
    cutoff = datetime.fromisoformat(day).replace(tzinfo=UTC).timestamp() + 86_400
    latest: dict[str, tuple[float, float]] = {}
    for o in obs:
        known, value = o["values"]["known"], o["values"]["value"]
        if known < cutoff and (o["time"] not in latest or known >= latest[o["time"]][0]):
            latest[o["time"]] = (known, value)
    return [latest[month][1] for month in sorted(latest)]


def signal_rows(obs: Sequence[dict[str, Any]], rows: Sequence[dict[str, Any]],
                decided: Sequence[str]) -> list[dict[str, Any]]:  # fmt: skip
    """The CPI's rises that the rule read at each decision, beside the state it took.

    Args:
        obs: The CPI's observations (:func:`as_read`).
        rows: The quarters' rows, in order, one for each decision that holds days.
        decided: The day of each decision, in the same order as ``rows``.

    Returns:
        One row for each quarter: its first day, the rise over the last three and the last
        twelve monthly values, whether the rule's condition holds, and the state taken.
    """
    out = []
    for row, day in zip(rows, decided, strict=False):
        values = as_read(obs, day)
        three, twelve = values[-1] / values[-4] - 1, values[-1] / values[-13] - 1
        out.append({"start": row["start"], "decided": day, "three": three, "twelve": twelve,
                    "easing": three < twelve / 4, "held": row["held"]})  # fmt: skip
    return out


def signal_line(signals: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The rule's inputs at each decision, and how often they give the state it took.

    Args:
        signals: The rows (:func:`signal_rows`).

    Returns:
        The line.
    """
    agree = sum(s["easing"] is s["held"] for s in signals)
    return {"experiment": "signals", "rows": list(signals), "agree": agree,
            "quarters": len(signals)}  # fmt: skip


def episodes(rows: Sequence[dict[str, Any]], last: str) -> list[dict[str, Any]]:
    """The runs of consecutive quarters in which the rule holds bills.

    Args:
        rows: The quarters' rows (``lending_model.segment_rows``), in order.
        last: The last day of the run, which ends a run of bills at the end.

    Returns:
        One line for each run: its first day, the next quarter's first day, the number of
        quarters, and the fund's and the bills' compound returns over the run.
    """
    out: list[dict[str, Any]] = []
    run: list[dict[str, Any]] = []
    for i, row in enumerate([*rows, None]):
        if row is not None and not row["held"]:
            run.append(row)
            continue
        if run:
            end = row["start"] if row is not None else last
            fund = math.prod(1 + r["fund"] for r in run) - 1
            bills = math.prod(1 + r["bills"] for r in run) - 1
            out.append({"start": run[0]["start"], "end": end, "quarters": len(run),
                        "fund": fund, "bills": bills, "excess": fund - bills,
                        "index": i - len(run)})  # fmt: skip
            run = []
    return out


def episode_line(rows: Sequence[dict[str, Any]], last: str) -> dict[str, Any]:
    """The rule's episodes in bills, and how many of them last a year or more.

    Args:
        rows: The quarters' rows, in order.
        last: The last day of the run.

    Returns:
        The line.
    """
    eps = episodes(rows, last)
    long = [e for e in eps if e["quarters"] >= 4]
    return {"experiment": "episodes", "episodes": eps, "count": len(eps),
            "long": len(long), "long_losing": sum(e["excess"] < 0 for e in long),
            "single": sum(e["quarters"] == 1 for e in eps)}  # fmt: skip


def year_lines(runs: dict[str, Run]) -> list[dict[str, Any]]:
    """Each calendar year's compound return of the rule, net, and of the fund held.

    Args:
        runs: The runs (``lending_experiments.all_runs``).

    Returns:
        One line for each calendar year that the run touches.
    """
    times = runs["rule-net"].times
    years = sorted({t[:4] for t in times})
    out = []
    for year in years:
        row: dict[str, Any] = {"experiment": "year", "year": int(year)}
        for name in ("rule-net", "hold"):
            got = cm.window_return(times, runs[name].returns, f"{year}-01-01", f"{year}-12-31")
            row[name] = got["total"]
        out.append(row)
    return out


def record_line(recorded: dict[str, Any]) -> dict[str, Any]:
    """The recorded backtest's verdict, checks, split, metrics and factor fit.

    Args:
        recorded: The recorded backtest.

    Returns:
        The line. The bad-tick warnings are counted, not listed.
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
            "checks": [{k: c[k] for k in ("name", "passed", "reason")} for c in checks],
            "bad_ticks": len(recorded["checks"]) - len(checks)}  # fmt: skip


def lag_lines(runs: dict[str, Run], bills: Sequence[float], ann: float) -> list[dict[str, Any]]:
    """The regression of the rule on the fund, again at more Newey–West lags.

    The paper's regression uses the lending paper's 10 lags. The fund's flat runs and its
    autocorrelation may need more, so these lines give the same fit at :data:`LAGS`.

    Args:
        runs: The runs.
        bills: The daily bill returns.
        ann: The periods in a year.

    Returns:
        One line for each count of lags.
    """
    rule = [r - b for r, b in zip(runs["rule-net"].returns, bills, strict=True)]
    fund = [r - b for r, b in zip(runs["hold"].returns, bills, strict=True)]
    return [{"experiment": "spanning_lags", "lags": lags,
             **cm.spanning(rule, fund, lags=lags, ann=ann)} for lags in LAGS]  # fmt: skip


def paper_trade_line(lines: Sequence[dict[str, Any]], ann: float) -> dict[str, Any]:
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
    lab_ = le.lab(recorded, UNIT)
    print("running the rule, the fund and the nulls", file=sys.stderr, flush=True)  # (#1120)
    runs, decided = le.all_runs(lab_, recorded, FUND)
    bills = list(runs["rule-net"].bills)
    ann = le.years_per(list(runs["rule-net"].times))
    timing = le.timing_lines(runs, decided, ann)
    last = runs["rule-net"].times[-1][:10]
    store = CACHE / UNIT / "observations" / "fred" / "CPIAUCSL.jsonl"
    obs = [json.loads(x) for x in store.read_text().splitlines()]
    signals = signal_rows(obs, timing[0]["rows"], decided)
    lines = [*le.run_lines(runs, bills, ann), record_line(recorded), le.cost_line(runs, ann),
             *timing, episode_line(timing[0]["rows"], last), signal_line(signals),
             *le.window_lines(runs, ann, CYCLES, SPANS, LEFT_OUT), *year_lines(runs)]  # fmt: skip
    lines += lag_lines(runs, bills, ann)
    lines.append(paper_trade_line(lines, ann))
    lines.append(le.curve_line(runs, decided, EVERY))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}", file=sys.stderr)


if __name__ == "__main__":  # pragma: no cover (the script, which needs the local store)
    main()
