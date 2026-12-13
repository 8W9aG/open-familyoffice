"""The results of the paper on ``platinum-cheap-against-gold`` (#2909), from its record and its store.

The study reads ``backtests/platinum-cheap-against-gold.json`` and the strategy's local store
(``backtest.py`` fills it). It runs the harness again, unchanged, on the stored lines and on
two copies with platinum's 2008 hole bridged (``scripts/platinum_gold_gap.py``). The run on
the stored lines must give the record row for row. No run changes a parameter, so the study
adds no trial to the family, which has one trial. It writes
``papers/platinum-cheap-against-gold/results.jsonl``, one JSON object a line, each with a
``kind``:

- ``record``: the verdict, the deflated Sharpe ratio, the split at the source's date, the
  factor loadings and the other numbers that the harness recorded.
- ``full``: the rule net of costs and platinum held, over the whole record.
- ``period``: the same over each period of ``PERIODS``.
- ``year``: each calendar year's return of the rule and of platinum, with the rule's share
  of days in platinum.
- ``leave out``: the rule's Sharpe ratio less platinum's, with platinum's returns given to
  the rule in some years. That is, as if the rule had held platinum then.
- ``signal``: platinum's mean monthly return over bills in the months that the rule held it
  and in the months that it did not, with Welch's t-statistic.
- ``bootstrap``: a block-bootstrap interval on the rule's Sharpe ratio less platinum's.
- ``timing``: the rule's Sharpe ratio against random months in platinum, in the rule's count.
- ``hole``: platinum's 2008 hole, the stale decisions, and the hole's one bar.
- ``bridge``: each harness run, with the rule's 2008 and the months that it held in 2008.
- ``drawdown``: the largest fall of the rule and of platinum, from the peak to the trough.
- ``paper trade``: the years that a paper trade needs to confirm each Sharpe ratio found.
- ``path``: the growth of 1 at each month end, with the month's position, for the figures.

Run it after the record changes, then ``scripts/paper_figures.py``:

    uv run python scripts/platinum_gold_study.py
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hyg_ief_checks import bootstrap, leave_out_lines, timing  # noqa: E402
from hyg_ief_study import drawdown_line, record_line  # noqa: E402
from hyg_lending_study import annual_sharpe, load, paper_years, summary  # noqa: E402
from platinum_gold_gap import GOLD, HOLE, PLATINUM, UNIT, day_of, stale_months  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "backtests" / f"{UNIT}.json"
PAPER = ROOT / "papers" / UNIT
SPLIT = 2019  # the year of publication of Huang and Kilic (2019), where the harness splits
# The periods, each as its name, its first year and its last year.
PERIODS = (("2004-2009", 2004, 2009), ("2010-2019", 2010, 2019), ("2020-2026", 2020, 2026))
EPISODES = (2008, 2025, 2026)  # the years of platinum's two largest swings that the rule avoided
# The years that the leave-out test gives platinum's returns, by name.
LEAVE_OUT = {"none": (), "2008": (2008,), "2021": (2021,), "2025 and 2026": (2025, 2026),
             "2008, 2025 and 2026": EPISODES, "2008, 2021, 2025 and 2026": (2008, 2021, *EPISODES[1:])}  # fmt: skip


def held_flags(trades: Sequence[Sequence[int]], count: int) -> np.ndarray:
    """One flag a day: 1 on the days on which the rule holds platinum.

    Args:
        trades: Each spell in the market, as its first and last row.
        count: The record's days.
    """
    flags = np.zeros(count, dtype=int)
    for first, last in trades:
        flags[first : last + 1] = 1
    return flags


def month_rows(days: list[date], held: np.ndarray, series: dict[str, np.ndarray]) -> list[dict]:
    """Each calendar month: the position at its end, and each series' return.

    Args:
        days: The days.
        held: One flag a day, from :func:`held_flags`.
        series: The daily returns, by name.

    Returns:
        One dict a month, in time order.
    """
    out: dict[str, list[int]] = {}
    for i, day in enumerate(days):
        out.setdefault(day.strftime("%Y-%m"), []).append(i)
    return [{"month": name, "held": int(held[idx[-1]])}
            | {k: float(np.prod(1 + v[idx]) - 1) for k, v in series.items()}
            for name, idx in out.items()]  # fmt: skip


def signal_line(months: list[dict], name: str) -> dict:
    """Platinum's mean monthly return over bills when the rule held it, and when it did not.

    Args:
        months: The months, from :func:`month_rows`.
        name: The name of the months chosen.

    Returns:
        The ``signal`` line: the count and mean of each group, the difference, and Welch's
        t-statistic of the difference.
    """
    over = np.array([m["platinum"] - m["bills"] for m in months])
    flags = np.array([m["held"] for m in months], dtype=bool)
    held, out = over[flags], over[~flags]
    error = math.sqrt(held.var(ddof=1) / len(held) + out.var(ddof=1) / len(out))
    return {"kind": "signal", "months": name, "held": len(held), "out": len(out),
            "mean held": float(held.mean()), "mean out": float(out.mean()),
            "difference": float(held.mean() - out.mean()),
            "t": float((held.mean() - out.mean()) / error)}  # fmt: skip


def period_lines(series: dict[str, np.ndarray], bills: np.ndarray, days: list[date]) -> list[dict]:
    """Each series over the whole record and over each period of ``PERIODS``.

    Args:
        series: The daily returns, by name.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The ``full`` and ``period`` lines.
    """
    years = np.array([d.year for d in days])
    lines = [{"kind": "full", "series": k} | summary(v, bills, days) for k, v in series.items()]
    for name, low, high in PERIODS:
        part = (years >= low) & (years <= high)
        sub = [days[i] for i in np.flatnonzero(part)]
        lines += [{"kind": "period", "period": name, "series": k}
                  | summary(v[part], bills[part], sub) for k, v in series.items()]  # fmt: skip
    return lines


def year_lines(series: dict[str, np.ndarray], held: np.ndarray, days: list[date]) -> list[dict]:
    """Each calendar year's return of each series, and the rule's share of days in platinum.

    Args:
        series: The daily returns, by name.
        held: One flag a day.
        days: The days.

    Returns:
        One ``year`` line a year.
    """
    years = np.array([d.year for d in days])
    return [{"kind": "year", "year": year, "held share": float(held[years == year].mean()),
             "days": int((years == year).sum())}
            | {k: float(np.prod(1 + v[years == year]) - 1) for k, v in series.items()}
            for year in sorted(set(years.tolist()))]  # fmt: skip


def test_lines(series: dict[str, np.ndarray], held: np.ndarray, bills: np.ndarray,
               days: list[date]) -> list[dict]:  # fmt: skip
    """The leave-out test, the signal, the bootstrap and the random-timing null.

    Each test runs on the whole record, and without the years of ``EPISODES``.

    Args:
        series: The daily returns, by name.
        held: One flag a day.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The lines, in the order of ``results.jsonl``.
    """
    rule, platinum = series["rule"], series["platinum"]
    years = np.array([d.year for d in days])
    lines = leave_out_lines(rule, platinum, bills, years, LEAVE_OUT)
    months = month_rows(days, held, series | {"bills": bills})
    lines += [signal_line(months, "all"),
              signal_line([m for m in months if int(m["month"][:4]) not in EPISODES],
                          "without 2008, 2025 and 2026")]  # fmt: skip
    rest = ~np.isin(years, EPISODES)
    later = years > SPLIT
    lines += [bootstrap(rule - bills, platinum - bills, "all"),
              bootstrap((rule - bills)[rest], (platinum - bills)[rest],
                        "without 2008, 2025 and 2026"),
              bootstrap((rule - bills)[later], (platinum - bills)[later], "2020-2026")]  # fmt: skip
    names = np.array([d.strftime("%Y-%m") for d in days])
    for name, part in (("all", np.ones(len(days), dtype=bool)),
                       ("without 2008, 2025 and 2026", rest)):  # fmt: skip
        line = timing(list(names[part]), held[part], platinum[part], bills[part], bills[part], name)
        line["held months"] = line.pop("hyg months")  # the helper names its asset HYG
        lines.append(line)
    return lines


def risk_lines(series: dict[str, np.ndarray], bills: np.ndarray, days: list[date]) -> list[dict]:
    """The largest falls, and the paper trade's length at each Sharpe ratio found.

    Args:
        series: The daily returns, by name.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The ``drawdown`` and ``paper trade`` lines.
    """
    lines = [drawdown_line(k, series[k], days) for k in ("rule", "platinum")]
    years = np.array([d.year for d in days])
    parts = {"all": np.ones(len(days), dtype=bool), "2020-2026": years > SPLIT,
             "without 2008, 2025 and 2026": ~np.isin(years, EPISODES)}  # fmt: skip
    gaps = {"rule over bills": series["rule"] - bills,
            "rule less platinum": series["rule"] - series["platinum"]}  # fmt: skip
    for of, gap in gaps.items():
        for name, part in parts.items():
            sharpe = annual_sharpe(list(gap[part]))
            lines.append({"kind": "paper trade", "period": name, "of": of, "sharpe": sharpe,
                          "years": paper_years(sharpe) if sharpe > 0 else None})  # fmt: skip
    return lines


def hole_line(record: dict, platinum: list[date], gold: list[date]) -> dict:
    """Platinum's 2008 hole: its days, its one bar, and the decisions that read stale prices.

    Args:
        record: The rule's recorded backtest.
        platinum: Platinum's stored days, in order.
        gold: Gold's stored days, in order.

    Returns:
        The ``hole`` line. ``bar`` is platinum's return on the hole's last day, as recorded.
        ``months without platinum`` are the months from 2004 to 2009 in which gold has a bar
        and platinum has none.
        ``2008 without the bar`` gives each series' 2008 with that day's return set to zero.
    """
    days = [day_of({"time": row[0]}) for row in record["series"]]
    firsts = [d for i, d in enumerate(days) if i == 0 or d.month != days[i - 1].month]
    stale = stale_months(platinum, gold, firsts)
    k = days.index(HOLE[1])
    rule = np.array([row[1] for row in record["series"]])
    plat = np.array([row[2] for row in record["series"]])
    in_2008 = np.array([d.year == 2008 for d in days])
    without = {"rule": rule.copy(), "platinum": plat.copy()}
    for values in without.values():
        values[k] = 0.0
    years = sorted({d.year for d in platinum if 2004 <= d.year <= 2009})
    return {"kind": "hole", "first": HOLE[0].isoformat(), "last": HOLE[1].isoformat(),
            "gold days inside": sum(HOLE[0] < d < HOLE[1] for d in gold),
            "bar": float(plat[k]), "rule on the bar": float(rule[k]),
            "2008": {"rule": float(np.prod(1 + rule[in_2008]) - 1),
                     "platinum": float(np.prod(1 + plat[in_2008]) - 1)},
            "2008 without the bar": {key: float(np.prod(1 + v[in_2008]) - 1)
                                     for key, v in without.items()},
            "platinum days a year": {y: sum(d.year == y for d in platinum) for y in years},
            "gold days a year": {y: sum(d.year == y for d in gold) for y in years},
            "months without platinum": sorted({d.strftime("%Y-%m") for d in gold
                                               if 2004 <= d.year <= 2009}
                                              - {d.strftime("%Y-%m") for d in platinum}),
            "stale decisions": stale}  # fmt: skip


def bridge_line(name: str, run: dict) -> dict:
    """One harness run: its verdict and measures, and the rule's 2008.

    Args:
        name: The run, ``stored``, ``bridged`` or ``front``.
        run: Its record.

    Returns:
        The ``bridge`` line, with each spell held in 2008 as its first and last day.
    """
    days = [row[0][:10] for row in run["series"]]
    rule = np.array([row[1] for row in run["series"]])
    plat = np.array([row[2] for row in run["series"]])
    in_2008 = np.array([d.startswith("2008") for d in days])
    spells = [[days[a], days[b]] for a, b in run["trades"] if "2008" in (days[a][:4], days[b][:4])]
    return {"kind": "bridge", "run": name, "verdict": run["verdict"],
            "sharpe": run["strategy, net"]["sharpe"],
            "benchmark sharpe": run["buy and hold"]["sharpe"],
            "a year": run["strategy, net"]["a year"], "dsr": run["metrics"]["dsr"],
            "after": run["out of sample"]["after"]["sharpe"],
            "2008 rule": float(np.prod(1 + rule[in_2008]) - 1),
            "2008 platinum": float(np.prod(1 + plat[in_2008]) - 1),
            "2008 spells": spells}  # fmt: skip


def paths(series: dict[str, np.ndarray], held: np.ndarray, days: list[date]) -> list[dict]:
    """The growth of 1 in each series at each month end, with the position at that end.

    Args:
        series: The daily returns, by name.
        held: One flag a day.
        days: The days.

    Returns:
        One line a month, in time order.
    """
    growth = {k: np.cumprod(1 + v) for k, v in series.items()}
    return [{"kind": "path", "month": day.strftime("%Y-%m"), "held": int(held[i])}
            | {k: float(g[i]) for k, g in growth.items()}
            for i, day in enumerate(days)
            if i == len(days) - 1 or days[i + 1].month != day.month]  # fmt: skip


def results(record: dict) -> list[dict]:
    """The paper's results from the record alone, in the order of ``results.jsonl``.

    Args:
        record: The rule's recorded backtest.

    Returns:
        The lines, from ``record`` to ``paper trade``, then the ``path`` lines.
    """
    days = [date.fromisoformat(row[0][:10]) for row in record["series"]]
    held = held_flags(record["trades"], len(days))
    bills = np.array(record["bills"])
    series = {"rule": np.array([row[1] for row in record["series"]]),
              "platinum": np.array([row[2] for row in record["series"]])}  # fmt: skip
    lines = [record_line(record, days)]
    lines += period_lines(series, bills, days) + year_lines(series, held, days)
    lines += test_lines(series, held, bills, days) + risk_lines(series, bills, days)
    return lines + paths(series, held, days)


def study() -> list[dict]:  # pragma: no cover (harness)
    """Every result, with the hole and the harness runs placed before the ``path`` lines."""
    from platinum_gold_gap import harness_runs

    record = load(RECORD)
    runs, stored = harness_runs(record)
    lines = results(record)
    cut = next(i for i, x in enumerate(lines) if x["kind"] == "path")
    days = {s: [day_of(x) for x in stored[s]] for s in (PLATINUM, GOLD)}
    extra = [hole_line(record, days[PLATINUM], days[GOLD])]
    extra += [bridge_line(name, run) for name, run in runs.items()]
    return lines[:cut] + extra + lines[cut:]


def main() -> None:  # pragma: no cover (harness)
    """Write the paper's results."""
    lines = study()
    PAPER.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(line, sort_keys=False) + "\n" for line in lines)
    (PAPER / "results.jsonl").write_text(text)
    for line in lines:
        if line["kind"] != "path":
            print(json.dumps({k: v for k, v in line.items() if k != "bins"}))
    print(f"{len(lines)} lines")


if __name__ == "__main__":
    main()
