"""The results of the paper on ``hyg-lending-standards`` (#1854), from its recorded backtest.

The study reads only ``backtests/hyg-lending-standards.json`` and, for the family's other
trials, the records that ``FAMILY`` names. It runs no backtest, so it adds no trial
to the family. It writes ``papers/hyg-lending-standards/results.jsonl``, one JSON object a
line, each with a ``kind``:

- ``full``: the rule net of costs, HYG bought and held, and the exposure-matched
  null, over the whole record.
- ``record``: the verdict, the deflated Sharpe ratio, the split at the source's date and
  the other numbers that the harness recorded.
- ``family``: each trial of the family, from its record.
- ``period``: the three series over 2007–2009 and over 2010 to the end.
- ``selloff``: the three largest falls of HYG, from peak to trough, and each series in them.
- ``bootstrap``: a block-bootstrap interval on the rule's Sharpe ratio less HYG's.
- ``timing``: the rule's Sharpe ratio against random quarters with the same count in HYG,
  over the whole record and over 2010 to the end.
- ``switches``: how many times the rule moved between HYG and bills, in all and in
  2011–2019.
- ``quarter``: each calendar quarter, in HYG or not, with each series' return.
- ``drawdown``: the rule's largest fall, from its peak to its trough.
- ``paper trade``: the years that a paper trade needs to confirm each Sharpe ratio found.
- ``path``: the growth of 1 at each month end, for the figures.

Run it after the record changes, then ``scripts/paper_figures.py``:

    uv run python scripts/hyg_lending_study.py
"""

from __future__ import annotations

import itertools
import json
import math
import random
import statistics
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from statistics import NormalDist

import numpy as np

from open_familyoffice.evaluation.stats.bootstrap import circular_batch
from open_familyoffice.evaluation.stats.metrics import max_drawdown, sharpe_ratio

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "backtests" / "hyg-lending-standards.json"
FAMILY: tuple[str, ...] = ("hyg-lending-standards", "vwehx-lending-standards")  # in order
FAMILY += ("vwehx-lending-standards-level", "vwehx-lending-standards-level-or-easing")
FAMILY += ("vwehx-lending-standards-trend",)
PAPER = ROOT / "papers" / "hyg-lending-standards"
PERIODS_A_YEAR = 252  # trading days a year, as the harness annualises the Sharpe ratio
DAYS_A_YEAR = 365.25  # calendar days a year, as the harness gives the return a year
CRISIS_END = date(2009, 12, 31)  # the last day of the first period, 2007–2009
BLOCK = 63  # the bootstrap's block, about one quarter of trading days
REPLICATES = 5000  # the bootstrap's replicates
DRAWS = 10000  # the random-timing null's draws
SEED = 0  # the seed of the bootstrap and the random-timing null
SELLOFFS = 3  # how many of HYG's largest falls to report
LEVEL, POWER = 0.05, 0.80  # the paper trade's one-sided test, as `paper-trading-length` sets it
BIN = 0.05  # the width of the random-timing histogram's bins, in annual Sharpe ratio


def load(path: Path) -> dict:
    """A recorded backtest.

    Args:
        path: The record's file.

    Returns:
        The record.
    """
    return json.loads(path.read_text())


def annual_sharpe(values: Sequence[float]) -> float:
    """The annual Sharpe ratio of excess returns, as the harness gives it.

    Args:
        values: The daily returns over bills.

    Returns:
        The per-period ratio times √252.
    """
    sr = sharpe_ratio(values)
    return math.nan if sr is None else sr * math.sqrt(PERIODS_A_YEAR)


def summary(returns: np.ndarray, bills: np.ndarray, days: list[date]) -> dict:
    """The table's metrics of one series.

    Args:
        returns: The daily returns.
        bills: The daily bill returns, on the same days.
        days: The days.

    Returns:
        The total return, the return a year, the annual volatility, the Sharpe ratio over
        bills, the maximum drawdown and the number of days.
    """
    total = float(np.prod(1 + returns) - 1)
    years = ((days[-1] - days[0]).days + 1) / DAYS_A_YEAR
    return {
        "total": total,
        "a year": (1 + total) ** (1 / years) - 1,
        "volatility": float(np.std(returns, ddof=1) * math.sqrt(PERIODS_A_YEAR)),
        "sharpe": annual_sharpe(list(returns - bills)),
        "max drawdown": max_drawdown(list(returns)),
        "days": len(returns),
    }


def worst_falls(values: np.ndarray, count: int) -> list[tuple[int, int]]:
    """The largest falls from a peak to a trough that don't overlap.

    Args:
        values: The daily returns.
        count: How many falls to give.

    Returns:
        For each fall, the index of its first return after the peak and of its trough, in
        time order.
    """
    wealth = np.cumprod(1 + values)
    falls = []
    peak, start = 1.0, 0
    trough, depth = 0, 0.0
    for i, w in enumerate(wealth):
        if w >= peak:
            if depth > 0:
                falls.append((depth, start, trough))
            peak, start, depth = w, i + 1, 0.0
        elif 1 - w / peak > depth:
            depth, trough = 1 - w / peak, i
    if depth > 0:
        falls.append((depth, start, trough))
    chosen = sorted(falls, reverse=True)[:count]
    return sorted((s, t) for _, s, t in chosen)


def quarter_of(day: date) -> str:
    """The calendar quarter of a day, such as ``2008Q3``.

    Args:
        day: The day.

    Returns:
        The quarter's name.
    """
    return f"{day.year}Q{(day.month - 1) // 3 + 1}"


def quarters(rule: np.ndarray, hyg: np.ndarray, bills: np.ndarray, days: list[date]) -> list[dict]:
    """Each calendar quarter: in HYG or not, and each series' return.

    A day is in HYG when the rule's return is nearer HYG's than the bills'. A quarter is in
    HYG when most of its days are.

    Args:
        rule: The rule's daily returns.
        hyg: HYG's daily returns.
        bills: The daily bill returns.
        days: The days.

    Returns:
        One dict a quarter, in time order.
    """
    held = np.abs(rule - hyg) < np.abs(rule - bills)
    out: dict[str, list[int]] = {}
    for i, day in enumerate(days):
        out.setdefault(quarter_of(day), []).append(i)
    return [
        {
            "kind": "quarter",
            "quarter": name,
            "in": bool(held[idx].mean() > 0.5),
            "days": len(idx),
            "rule": float(np.prod(1 + rule[idx]) - 1),
            "hyg": float(np.prod(1 + hyg[idx]) - 1),
            "bills": float(np.prod(1 + bills[idx]) - 1),
        }
        for name, idx in out.items()
    ]


def bootstrap(excess: dict[str, np.ndarray]) -> dict:
    """A circular-block-bootstrap interval on the rule's Sharpe ratio less HYG's.

    The exposure-matched null's excess returns are HYG's times a constant. So its Sharpe
    ratio is HYG's, and it needs no interval of its own.

    Args:
        excess: The daily returns over bills of ``rule`` and ``hyg``.

    Returns:
        The difference, and its 2.5% and 97.5% points. Also the share of replicates in
        which the rule's Sharpe ratio is not the larger.
    """
    n = len(excess["rule"])
    # Both series take the same rows, so each replicate keeps the days paired.
    rows = circular_batch(n, BLOCK, REPLICATES, random.Random(SEED))
    scale = math.sqrt(PERIODS_A_YEAR)

    def ratios(values: np.ndarray) -> np.ndarray:
        """The annual Sharpe ratio of each replicate.

        Args:
            values: The daily returns over bills.
        """
        sample = values[rows]
        return sample.mean(axis=1) / sample.std(axis=1, ddof=1) * scale

    diff = ratios(excess["rule"]) - ratios(excess["hyg"])
    return {
        "kind": "bootstrap",
        "against": "hyg",
        "block": BLOCK,
        "replicates": REPLICATES,
        "seed": SEED,
        "difference": annual_sharpe(list(excess["rule"])) - annual_sharpe(list(excess["hyg"])),
        "low": float(np.quantile(diff, 0.025)),
        "high": float(np.quantile(diff, 0.975)),
        "below zero": float((diff <= 0).mean()),
    }


def timing(
    rows: list[dict], hyg: np.ndarray, bills: np.ndarray, days: list[date], period: str
) -> dict:
    """The rule's Sharpe ratio against random quarters with the same count in HYG.

    Each draw holds HYG in as many whole quarters as the rule did, chosen at random, and
    bills in the others, with no costs. The rule's own quarters, with no costs, give the
    value that the draws are set against.

    Args:
        rows: The quarters, from :func:`quarters`.
        hyg: HYG's daily returns.
        bills: The daily bill returns.
        days: The days.
        period: The name of the span that ``days`` cover.

    Returns:
        The rule's Sharpe ratio with its quarters and no costs, the draws' mean, standard
        deviation and 95th percentile, the share of draws at or above the rule, and the
        draws' histogram as the lower edge of each bin of width ``BIN`` with its count.
    """
    names = [quarter_of(d) for d in days]
    # Each draw shuffles whole quarters, so a day takes the flag of its quarter.
    index = {r["quarter"]: k for k, r in enumerate(rows)}
    of_day = np.array([index[n] for n in names])
    gap = hyg - bills

    def ratio(held: np.ndarray) -> float:
        """The annual Sharpe ratio over bills of one path of quarters, before costs.

        Args:
            held: 1 for each quarter in HYG and 0 for each in bills.
        """
        excess = gap * held[of_day]
        return float(excess.mean() / excess.std(ddof=1) * math.sqrt(PERIODS_A_YEAR))

    actual = np.array([r["in"] for r in rows], dtype=float)
    own = ratio(actual)
    rng = np.random.default_rng(SEED)
    draws = np.array([ratio(rng.permutation(actual)) for _ in range(DRAWS)])
    return {
        "kind": "timing",
        "period": period,
        "draws": DRAWS,
        "seed": SEED,
        "quarters": len(rows),
        "quarters in": int(actual.sum()),
        "rule, no costs": own,
        "mean": float(draws.mean()),
        "sd": float(draws.std(ddof=1)),
        "p95": float(np.quantile(draws, 0.95)),
        "at or above": float((draws >= own).mean()),
        "bin": BIN,
        "bins": [
            [round(float(k) * BIN, 2), int(n)]
            for k, n in zip(*np.unique(np.floor(draws / BIN), return_counts=True), strict=True)
        ],
    }


def paper_years(sharpe: float) -> float:
    """The years that a paper trade needs to confirm an annual Sharpe ratio.

    This is the first-order length of the ``paper-trading-length`` paper, for independent
    returns. It is (z₁₋α + z_power)² / S² years. That is about 6.2/S² for a one-sided test
    at 5% with 80% power.

    Args:
        sharpe: The live annual Sharpe ratio, S.

    Returns:
        The years.
    """
    z = NormalDist()
    return (z.inv_cdf(1 - LEVEL) + z.inv_cdf(POWER)) ** 2 / sharpe**2


def paths(series: dict[str, np.ndarray], days: list[date]) -> list[dict]:
    """The growth of 1 in each series at each month end.

    Args:
        series: The daily returns, by name.
        days: The days.

    Returns:
        One line a month, in time order.
    """
    growth = {k: np.cumprod(1 + v) for k, v in series.items()}
    out = []
    for i, day in enumerate(days):
        last = i == len(days) - 1 or days[i + 1].month != day.month
        if last:
            out.append({"kind": "path", "month": day.strftime("%Y-%m")}
                       | {k: float(g[i]) for k, g in growth.items()})  # fmt: skip
    return out


def record_line(record: dict, days: list[date]) -> dict:
    """The numbers that the harness recorded, with the verdict and the checks that warn.

    Args:
        record: The rule's recorded backtest.
        days: Its days.

    Returns:
        The ``record`` line.
    """
    metrics = record["metrics"]
    # The paper quotes these from the record, so the study copies them, not recomputes them.
    return {
        "kind": "record",
        "run": record["run"],
        "start": days[0].isoformat(),
        "end": days[-1].isoformat(),
        "periods": record["periods"],
        "verdict": record["verdict"],
        "dsr": metrics["dsr"],
        "trials": len(FAMILY),
        "costs share": metrics["costs"],
        "turnover": metrics["turnover"],
        "exposure": metrics["mean gross exposure"],
        "beta": metrics["beta, benchmark"],
        "capital efficiency": metrics["capital efficiency"],
        "excess over AGG": metrics["excess over competitor"],
        "split": record["out of sample"]["split"],
        "after": record["out of sample"]["after"],
        "checks failed": sorted({c["name"] for c in record["checks"] if not c["passed"]}),
        "suspect ticks": sum(c["name"] == "bad tick" for c in record["checks"]),
    }


def family_line(name: str) -> dict:
    """One trial of the family, from its own record.

    Args:
        name: The trial's strategy.

    Returns:
        The ``family`` line.
    """
    other = load(ROOT / "backtests" / f"{name}.json")
    return {
        "kind": "family",
        "strategy": name,
        "start": other["start"][:10],
        "end": other["end"][:10],
        "verdict": other["verdict"],
        "dsr": other["metrics"]["dsr"],
        "sharpe": other["strategy, net"]["sharpe"],
        "benchmark sharpe": other["buy and hold"]["sharpe"],
        "max drawdown": other["strategy, net"]["max drawdown"],
        "benchmark max drawdown": other["buy and hold"]["max drawdown"],
        "exposure": other["metrics"]["mean gross exposure"],
        "before": other["out of sample"]["before"],
        "after": other["out of sample"]["after"],
    }


def selloff_lines(series: dict[str, np.ndarray], bills: np.ndarray, days: list[date]) -> list[dict]:
    """HYG's largest falls, with each series' return and the rule's share of days in HYG.

    Args:
        series: The daily returns of ``rule``, ``hyg`` and ``matched``.
        bills: The daily bill returns.
        days: The days.

    Returns:
        One ``selloff`` line a fall, in time order.
    """
    rule, hyg = series["rule"], series["hyg"]
    out = []
    for start, trough in worst_falls(hyg, SELLOFFS):
        part = slice(start, trough + 1)
        held = np.abs(rule[part] - hyg[part]) < np.abs(rule[part] - bills[part])
        out.append({"kind": "selloff", "start": days[start].isoformat(),
                    "trough": days[trough].isoformat(), "days": trough + 1 - start,
                    "in share": float(held.mean())}
                   | {k: float(np.prod(1 + v[part]) - 1) for k, v in series.items()})  # fmt: skip
    return out


def risk_lines(rule: np.ndarray, days: list[date], sharpes: dict[str, float]) -> list[dict]:
    """The rule's largest fall, and the paper trade's length at each Sharpe ratio.

    Args:
        rule: The rule's daily returns.
        days: The days.
        sharpes: The rule's Sharpe ratio, by period.

    Returns:
        The ``drawdown`` line, then one ``paper trade`` line a period.
    """
    start, trough = worst_falls(rule, 1)[0]
    lines = [{"kind": "drawdown", "series": "rule", "peak": days[start - 1].isoformat(),
              "trough": days[trough].isoformat(),
              "depth": float(1 - np.prod(1 + rule[start:trough + 1]))}]  # fmt: skip
    return lines + [{"kind": "paper trade", "period": label, "sharpe": value, "level": LEVEL,
                     "power": POWER, "years": paper_years(value)}
                    for label, value in sharpes.items()]  # fmt: skip


def timing_lines(series: dict[str, np.ndarray], bills: np.ndarray, days: list[date],
                 split: int) -> list[dict]:  # fmt: skip
    """The bootstrap, the random-timing nulls, the switches and the quarters.

    Args:
        series: The daily returns of ``rule`` and ``hyg``.
        bills: The daily bill returns.
        days: The days.
        split: The index of the first day after 2009.

    Returns:
        The ``bootstrap``, ``timing``, ``switches`` and ``quarter`` lines.
    """
    rule, hyg = series["rule"], series["hyg"]
    rows = quarters(rule, hyg, bills, days)
    later = [r for r in rows if r["quarter"] > quarter_of(CRISIS_END)]
    moves = [b["quarter"] for a, b in itertools.pairwise(rows) if a["in"] != b["in"]]
    return [
        bootstrap({k: series[k] - bills for k in ("rule", "hyg")}),
        timing(rows, hyg, bills, days, "2007-2026"),
        timing(later, hyg[split:], bills[split:], days[split:], "2010-2026"),
        {"kind": "switches", "total": len(moves),
         "2011-2019": sum("2011" <= m[:4] <= "2019" for m in moves)},
        *rows,
    ]  # fmt: skip


def study() -> list[dict]:
    """Every result of the paper, in the order of ``results.jsonl``."""
    record = load(RECORD)
    # The record is the only input: the study runs no backtest, so it adds no trial.
    days = [date.fromisoformat(row[0][:10]) for row in record["series"]]
    rule = np.array([row[1] for row in record["series"]])
    hyg = np.array([row[2] for row in record["series"]])
    bills = np.array(record["bills"])
    exposure = record["metrics"]["mean gross exposure"]
    series = {"rule": rule, "hyg": hyg, "matched": exposure * hyg + (1 - exposure) * bills}
    lines = [record_line(record, days)]
    lines += [{"kind": "full", "series": k} | summary(v, bills, days) for k, v in series.items()]
    lines += [family_line(name) for name in FAMILY]
    split = next(i for i, d in enumerate(days) if d > CRISIS_END)
    for label, part in (("2007-2009", slice(0, split)), ("2010-2026", slice(split, None))):
        lines += [
            {"kind": "period", "period": label, "series": k}
            | summary(v[part], bills[part], days[part])
            for k, v in series.items()
        ]
    lines += selloff_lines(series, bills, days)
    sharpes = {
        "2007-2026": summary(rule, bills, days)["sharpe"],
        "2010-2026": summary(rule[split:], bills[split:], days[split:])["sharpe"],
    }
    lines += risk_lines(rule, days, sharpes)
    lines += timing_lines(series, bills, days, split)
    return lines + paths(series, days)


def main() -> None:
    """Write the paper's results."""
    PAPER.mkdir(parents=True, exist_ok=True)
    lines = study()
    text = "".join(json.dumps(line, sort_keys=False) + "\n" for line in lines)
    (PAPER / "results.jsonl").write_text(text)
    for line in lines:
        if line["kind"] not in ("quarter", "path"):
            print(json.dumps(line, default=str))
    print(f"{len(lines)} lines; quarters in HYG: "
          f"{statistics.fmean(r['in'] for r in lines if r['kind'] == 'quarter'):.2f}")  # fmt: skip


if __name__ == "__main__":
    main()
