"""The results of the paper on ``futures-risk-parity-commodities-vol-target`` (#2929).

The study reads the records in ``backtests/`` of the rule and of its family's other trials.
It also reads the strategy's local store, which ``backtest.py`` fills. It
runs the harness again, unchanged, under each variant of the futures' roll rules
(``scripts/risk_parity_vol_target_rolls.py``). The run on the stored lines must give the record
row for row. No run changes a parameter, so the study adds no trial to the family, which has
seven. It writes ``papers/futures-risk-parity-commodities-vol-target/results.jsonl``, one JSON
object a line, each with a ``kind``:

- ``record``: the verdict, the deflated Sharpe ratio, the split at the source's date, the
  factor loadings and the other numbers that the harness recorded.
- ``full``: three series over the whole record. They are the rule net of costs, buy and hold
  of the six futures, and buy and hold scaled to the rule's volatility.
- ``period``: the same over each period of ``PERIODS``.
- ``year``: each calendar year's return of the rule and of buy and hold.
- ``excess``: the rule's mean daily excess over buy and hold and over the scaled buy and hold.
- ``bootstrap``: a block-bootstrap interval on the rule's Sharpe ratio less buy and hold's.
- ``family``: each trial of the family, from its own record.
- ``run``: each harness run under a variant of the roll rules.
- ``gap``: each future's roll gaps on the raw series, by year.
- ``drawdown``: the largest fall of the rule and of buy and hold, from the peak to the trough.
- ``paper trade``: the years that a paper trade needs to confirm each Sharpe ratio found.
- ``path``: the growth of 1 at each month end, for the figures.

Run it after the record changes, then ``scripts/paper_figures.py``:

    uv run python scripts/risk_parity_vol_target_study.py
"""

from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hyg_ief_checks import bootstrap  # noqa: E402
from hyg_ief_study import after_tax, drawdown_line, record_line  # noqa: E402
from hyg_lending_study import PERIODS_A_YEAR, annual_sharpe, load, paper_years, summary  # noqa: E402
from risk_parity_vol_target_rolls import UNIT  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "backtests" / f"{UNIT}.json"
PAPER = ROOT / "papers" / UNIT
SPLIT = 2010  # the sample end of Asness, Frazzini and Pedersen (2012), where the harness splits
# The periods, each as its name, its first year and its last year.
PERIODS = (("2001-2010", 2001, 2010), ("2011-2019", 2011, 2019), ("2020-2026", 2020, 2026))
# The spans that the bootstrap and the paper-trade lengths read, each as its name and years.
SPANS = (("all", 2001, 2026), ("2001-2010", 2001, SPLIT), ("2011-2026", SPLIT + 1, 2026))


def scaled(bench: np.ndarray, bills: np.ndarray, rule: np.ndarray) -> np.ndarray:
    """Buy and hold over bills, scaled to the rule's volatility over bills, plus bills.

    Futures post no capital, so a holder can scale them with no financing. The scale is
    fixed over the whole record, so this series knows the rule's volatility in advance. It
    is a yardstick, not a strategy.

    Args:
        bench: Buy and hold's daily returns.
        bills: The daily bill returns.
        rule: The rule's daily returns.

    Returns:
        The scaled daily returns. Their Sharpe ratio over bills is buy and hold's.
    """
    k = np.std(rule - bills, ddof=1) / np.std(bench - bills, ddof=1)
    return bills + k * (bench - bills)


def part(days: list[date], low: int, high: int) -> np.ndarray:
    """A flag a day: True in the years from ``low`` to ``high``.

    Args:
        days: The days.
        low: The first year.
        high: The last year.
    """
    years = np.array([d.year for d in days])
    return (years >= low) & (years <= high)


def period_lines(series: dict[str, np.ndarray], bills: np.ndarray, days: list[date]) -> list[dict]:
    """Each series over the whole record and over each period of ``PERIODS``.

    Args:
        series: The daily returns, by name.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The ``full`` and ``period`` lines.
    """
    lines = [{"kind": "full", "series": k} | summary(v, bills, days) for k, v in series.items()]
    for name, low, high in PERIODS:
        flags = part(days, low, high)
        sub = [days[i] for i in np.flatnonzero(flags)]
        lines += [{"kind": "period", "period": name, "series": k}
                  | summary(v[flags], bills[flags], sub) for k, v in series.items()]  # fmt: skip
    return lines


def year_lines(series: dict[str, np.ndarray], days: list[date]) -> list[dict]:
    """Each calendar year's return of each series.

    Args:
        series: The daily returns, by name.
        days: The days.

    Returns:
        One ``year`` line a year.
    """
    years = np.array([d.year for d in days])
    return [{"kind": "year", "year": year, "days": int((years == year).sum())}
            | {k: float(np.prod(1 + v[years == year]) - 1) for k, v in series.items()}
            for year in sorted(set(years.tolist()))]  # fmt: skip


def excess_lines(series: dict[str, np.ndarray], days: list[date]) -> list[dict]:
    """The rule's mean daily excess over each yardstick, before tax, in each span.

    Args:
        series: The daily returns of ``rule``, ``buy and hold`` and ``scaled``.
        days: The days.

    Returns:
        One ``excess`` line a span and yardstick, with the mean, its t-statistic, and the
        excess as a return a year (the mean times 252).
    """
    out = []
    for name, low, high in SPANS:
        flags = part(days, low, high)
        for against in ("buy and hold", "scaled"):
            gap = (series["rule"] - series[against])[flags]
            mean, error = float(gap.mean()), float(gap.std(ddof=1) / math.sqrt(len(gap)))
            out.append({"kind": "excess", "span": name, "against": against, "mean": mean,
                        "t": mean / error, "a year": mean * PERIODS_A_YEAR})  # fmt: skip
    return out


def test_lines(series: dict[str, np.ndarray], bills: np.ndarray, days: list[date]) -> list[dict]:
    """The bootstrap, the drawdowns and the paper-trade lengths.

    Args:
        series: The daily returns of ``rule``, ``buy and hold`` and ``scaled``.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The ``bootstrap``, ``drawdown`` and ``paper trade`` lines.
    """
    rule, bench = series["rule"] - bills, series["buy and hold"] - bills
    lines = []
    for name, low, high in SPANS:
        flags = part(days, low, high)
        lines.append(bootstrap(rule[flags], bench[flags], name))
    lines += [drawdown_line(k, series[k], days) for k in ("rule", "buy and hold")]
    gaps = {"rule over bills": rule,
            "rule less buy and hold": series["rule"] - series["buy and hold"],
            "rule less scaled": series["rule"] - series["scaled"]}  # fmt: skip
    for of, gap in gaps.items():
        for name, low, high in SPANS:
            sharpe = annual_sharpe(list(gap[part(days, low, high)]))
            lines.append({"kind": "paper trade", "period": name, "of": of, "sharpe": sharpe,
                          "years": paper_years(sharpe) if sharpe > 0 else None})  # fmt: skip
    return lines


def family_line(name: str, record: dict) -> dict:
    """One trial of the family, from its own record.

    Args:
        name: The trial's strategy.
        record: Its record.

    Returns:
        The ``family`` line, with the checks of the verdict that it failed.
    """
    verdict_checks = ("deflated Sharpe ratio", "StepM", "excess after costs and tax")
    return {"kind": "family", "strategy": name, "verdict": record["verdict"],
            "dsr": record["metrics"]["dsr"], "sharpe": record["strategy, net"]["sharpe"],
            "benchmark sharpe": record["buy and hold"]["sharpe"],
            "a year": record["strategy, net"]["a year"],
            "max drawdown": record["strategy, net"]["max drawdown"],
            "exposure": record["metrics"]["mean gross exposure"],
            "excess after tax": after_tax(record["checks"]),
            "failed": [c["name"] for c in record["checks"]
                       if c["name"] in verdict_checks and not c["passed"]],
            "before": record["out of sample"]["before"]["sharpe"],
            "after": record["out of sample"]["after"]["sharpe"],
            "benchmark after": record["out of sample"]["after"]["benchmark sharpe"]}  # fmt: skip


def run_line(name: str, run: dict) -> dict:
    """One harness run: its verdict and measures.

    Args:
        name: The run's variant of the roll rules.
        run: Its record.

    Returns:
        The ``run`` line.
    """
    return {"kind": "run", "run": name, "verdict": run["verdict"],
            "sharpe": run["strategy, net"]["sharpe"],
            "benchmark sharpe": run["buy and hold"]["sharpe"],
            "a year": run["strategy, net"]["a year"],
            "benchmark a year": run["buy and hold"]["a year"],
            "max drawdown": run["strategy, net"]["max drawdown"],
            "dsr": run["metrics"]["dsr"], "excess after tax": after_tax(run["checks"]),
            "after": run["out of sample"]["after"]["sharpe"],
            "benchmark after": run["out of sample"]["after"]["benchmark sharpe"]}  # fmt: skip


def paths(series: dict[str, np.ndarray], days: list[date]) -> list[dict]:
    """The growth of 1 in each series at each month end.

    Args:
        series: The daily returns, by name.
        days: The days.

    Returns:
        One line a month, in time order.
    """
    growth = {k: np.cumprod(1 + v) for k, v in series.items()}
    return [{"kind": "path", "month": day.strftime("%Y-%m")}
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
    bills = np.array(record["bills"])
    rule = np.array([row[1] for row in record["series"]])
    bench = np.array([row[2] for row in record["series"]])
    series = {"rule": rule, "buy and hold": bench, "scaled": scaled(bench, bills, rule)}
    trials = int(next(c for c in record["checks"] if c["name"] == "deflated Sharpe ratio")
                 ["reason"].split("over ")[1].split(" ")[0])  # fmt: skip
    speed = next(c for c in record["checks"] if c["name"] == "trading speed")["reason"]
    extra = {"trials": trials, "factor periods": record["factors"]["FF5 + momentum"]["periods"],
             "ljung-box p": record["metrics"]["ljung-box p"],
             "costs of the sharpe": float(speed.split("take ")[1].split("%")[0]) / 100}  # fmt: skip
    lines = [record_line(record, days) | extra]
    lines += period_lines(series, bills, days) + year_lines(series, days)
    lines += excess_lines(series, days) + test_lines(series, bills, days)
    return lines + paths({k: series[k] for k in ("rule", "buy and hold")}, days)


def study() -> list[dict]:  # pragma: no cover (harness)
    """Every result, with the family and the harness runs placed before the ``path`` lines."""
    from risk_parity_vol_target_rolls import harness_runs

    from open_familyoffice import units
    from open_familyoffice.backtests import members

    record = load(RECORD)
    registry = units.load()
    names = [UNIT] + sorted(m.id for m in members(registry.strategies, registry.strategies[UNIT]))
    runs, gaps = harness_runs(record)
    lines = results(record)
    cut = next(i for i, x in enumerate(lines) if x["kind"] == "path")
    extra = [family_line(n, load(ROOT / "backtests" / f"{n}.json")) for n in names]
    extra += [run_line(name, run) for name, run in runs.items()] + gaps
    return lines[:cut] + extra + lines[cut:]


def main() -> None:  # pragma: no cover (harness)
    """Write the paper's results."""
    lines = study()
    PAPER.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(line, sort_keys=False) + "\n" for line in lines)
    (PAPER / "results.jsonl").write_text(text)
    for line in lines:
        if line["kind"] != "path":
            print(json.dumps(line))
    print(f"{len(lines)} lines")


if __name__ == "__main__":
    main()
