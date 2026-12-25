"""The results of the paper on ``hyg-ief-relative-momentum`` (#2877), from its recorded backtest.

The study reads ``backtests/hyg-ief-relative-momentum.json``, and HYG's and IEF's adjusted
closes from the shared local pull cache. The closes only tell which fund the rule held on
each day: the returns that the paper reports come from the record. The study runs no
backtest, so it adds no trial to the family, which has one trial. It writes
``papers/hyg-ief-relative-momentum/results.jsonl``, one JSON object a line, each with a
``kind``:

- ``record``: the verdict, the deflated Sharpe ratio, the split at the source's date, the
  factor loadings and the other numbers that the harness recorded.
- ``holdings``: how well the inferred holdings match the record, and the switches.
- ``full``: the rule net of costs, the benchmark, HYG and IEF, from the rule's first choice
  to the end. The benchmark holds HYG and IEF in equal shares, reset each month.
- ``period``: the same series over each period of ``PERIODS``.
- ``year``: each calendar year's return of each series, and the rule's share of days in HYG.
- ``leave out``: the rule's Sharpe ratio less the benchmark's, with the benchmark's returns
  on the days of some years. That is, as if the rule had held both funds then.
- ``signal``: the gap each month between the fund that the rule chose and the other, with
  its hit rate and t-statistic, by period.
- ``regime``: the months grouped by the sign of each fund's return, with the rule's mean
  gap over the benchmark in each group.
- ``bootstrap``: a block-bootstrap interval on the rule's Sharpe ratio less the benchmark's.
- ``timing``: the rule's Sharpe ratio against random months in HYG, in the rule's count.
- ``drawdown``: the largest fall of the rule and of the benchmark, from the peak to the trough.
- ``paper trade``: the years that a paper trade needs to confirm each Sharpe ratio found.
- ``path``: the growth of 1 at each month end, with the fund held, for the figures.

Run it after the record changes, then ``scripts/paper_figures.py``:

    uv run python scripts/hyg_ief_study.py
"""

from __future__ import annotations

import json
import math
import re
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hyg_ief_checks import (  # noqa: E402
    bootstrap,
    leave_out_lines,
    regime_lines,
    signal_line,
    timing,
)
from hyg_lending_study import annual_sharpe, load, paper_years, summary, worst_falls  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "hyg-ief-relative-momentum"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
PAPER = ROOT / "papers" / UNIT
FUNDS = ("HYG", "IEF")
WINDOW = 126  # the rule's lookback, in daily returns.
SHORTEST = 5  # a shorter run of days in one fund is noise: both funds moved alike.
MATCH = 1e-4  # a day matches its fund when the rule's return is this near the fund's.
SPLIT = date(2009, 12, 31)  # the sample end of Moskowitz, Ooi and Pedersen (2012).
# The periods, each as its name, its first year and its last year. The first period starts
# at the rule's first choice, not at HYG's listing.
PERIODS = (("2007-2009", 2007, 2009), ("2010-2019", 2010, 2019), ("2020-2026", 2020, 2026),
           ("2010-2026", 2010, 2026))  # fmt: skip


def returns(closes: dict[str, float], days: list[str]) -> np.ndarray:
    """A fund's daily returns on the record's days, from its adjusted closes.

    Args:
        closes: The adjusted close of each day, keyed ``YYYY-MM-DD``.
        days: The record's days, as ``YYYY-MM-DD``.

    Returns:
        Each day's return over the close before it, or NaN before the fund's second close.
    """
    known = sorted(closes)
    before = dict(zip(known[1:], known, strict=False))
    return np.array([closes[d] / closes[before[d]] - 1 if d in before else math.nan
                     for d in days])  # fmt: skip


def runs(labels: np.ndarray) -> list[tuple[int, int]]:
    """The runs of equal labels.

    Args:
        labels: One label a day.

    Returns:
        The index of each run's first and last day, in time order.
    """
    edges = [0, *(np.flatnonzero(labels[1:] != labels[:-1]) + 1).tolist(), len(labels)]
    return [(a, b - 1) for a, b in zip(edges, edges[1:], strict=False)]


def first_choice(days: list[date], hyg: np.ndarray) -> int:
    """The first day of the first month in which the rule can choose HYG.

    The rule needs ``WINDOW`` of HYG's daily returns to score it, and it acts at the
    start of a month.

    Args:
        days: The days.
        hyg: HYG's daily returns, NaN before it lists.

    Returns:
        The day's index.
    """
    ready = int(np.flatnonzero(~np.isnan(hyg))[WINDOW - 1])
    return next(i for i in range(ready + 1, len(days)) if days[i].month != days[i - 1].month)


def holdings(rule: np.ndarray, hyg: np.ndarray, ief: np.ndarray) -> np.ndarray:
    """The fund that the rule held on each day: 1 for HYG and 0 for IEF.

    The rule holds one fund with the whole book, so on most days its return equals one
    fund's. A day goes to the nearer fund. A run shorter than ``SHORTEST`` days takes the
    run before it, because the rule acts monthly. Such a run is a day on which both funds
    moved alike.

    Args:
        rule: The rule's daily returns.
        hyg: HYG's daily returns, NaN before it lists.
        ief: IEF's daily returns.

    Returns:
        One flag a day.
    """
    near = np.abs(rule - np.nan_to_num(hyg, nan=np.inf)) < np.abs(rule - ief)
    held = near.astype(int)
    merged = True
    while merged:
        merged = False
        for first, last in runs(held):
            if first > 0 and last + 1 - first < SHORTEST:
                held[first : last + 1] = held[first - 1]
                merged = True
                break
    return held


def month_rows(days: list[date], held: np.ndarray, series: dict[str, np.ndarray]) -> list[dict]:
    """Each calendar month: the fund held at its end, and each series' return.

    Args:
        days: The days.
        held: The fund held on each day, from :func:`holdings`.
        series: The daily returns, by name.

    Returns:
        One dict a month, in time order.
    """
    out: dict[str, list[int]] = {}
    for i, day in enumerate(days):
        out.setdefault(day.strftime("%Y-%m"), []).append(i)
    return [{"month": name, "hyg held": int(held[idx[-1]])}
            | {k: float(np.prod(1 + v[idx]) - 1) for k, v in series.items()}
            for name, idx in out.items()]  # fmt: skip


def drawdown_line(name: str, values: np.ndarray, days: list[date]) -> dict:
    """A series' largest fall, from its peak to its trough.

    Args:
        name: The series.
        values: Its daily returns.
        days: The days.

    Returns:
        The ``drawdown`` line.
    """
    start, trough = worst_falls(values, 1)[0]
    return {"kind": "drawdown", "series": name, "peak": days[start - 1].isoformat(),
            "trough": days[trough].isoformat(),
            "depth": float(1 - np.prod(1 + values[start : trough + 1]))}  # fmt: skip


def after_tax(checks: list[dict]) -> float:
    """The rule's mean daily excess over the benchmark after costs and UK tax.

    The harness gives this number only in the reason of its check.

    Args:
        checks: The record's checks.

    Returns:
        The excess a period.
    """
    reason = next(c["reason"] for c in checks if c["name"] == "excess after costs and tax")
    found = re.search(r"is (-?[0-9.]+) a period", reason)
    if found is None:
        raise ValueError(f"no excess in the check's reason: {reason}")
    return float(found.group(1))


def record_line(record: dict, days: list[date]) -> dict:
    """The numbers that the harness recorded, with the verdict and the checks that warn.

    Args:
        record: The rule's recorded backtest.
        days: Its days.

    Returns:
        The ``record`` line.
    """
    metrics, factors = record["metrics"], record["factors"]["FF5 + momentum"]
    # The paper quotes these from the record, so the study copies them, not recomputes them.
    return {"kind": "record", "run": record["run"], "start": days[0].isoformat(),
            "end": days[-1].isoformat(), "periods": record["periods"],
            "verdict": record["verdict"], "dsr": metrics["dsr"], "trials": 1,
            "sharpe": record["strategy, net"]["sharpe"],
            "benchmark sharpe": record["buy and hold"]["sharpe"],
            "a year": record["strategy, net"]["a year"],
            "benchmark a year": record["buy and hold"]["a year"],
            "volatility": record["strategy, net"]["volatility"],
            "benchmark volatility": record["buy and hold"]["volatility"],
            "max drawdown": record["strategy, net"]["max drawdown"],
            "benchmark max drawdown": record["buy and hold"]["max drawdown"],
            "costs share": metrics["costs"], "turnover": metrics["turnover"],
            "exposure": metrics["mean gross exposure"],
            "beta, market": metrics["beta, market"],
            "excess before tax": metrics["in-market excess over benchmark"],
            "excess after tax": after_tax(record["checks"]),
            "null p": metrics["exposure null p-value"],
            "alpha": factors["alpha"], "loadings": factors["loadings"], "r2": factors["r2"],
            "split": record["out of sample"]["split"],
            "before": record["out of sample"]["before"],
            "after": record["out of sample"]["after"],
            "checks failed": sorted({c["name"] for c in record["checks"] if not c["passed"]}),
            "suspect ticks": sum(c["name"] == "bad tick" for c in record["checks"])}  # fmt: skip


def holdings_line(rule: np.ndarray, hyg: np.ndarray, ief: np.ndarray, held: np.ndarray,
                  days: list[date]) -> dict:  # fmt: skip
    """How well the inferred holdings match the record, and the switches.

    Args:
        rule: The rule's daily returns.
        hyg: HYG's daily returns.
        ief: IEF's daily returns.
        held: The fund held on each day.
        days: The days.

    Returns:
        The ``holdings`` line. ``matched`` is the share of days on which the rule's return
        is within ``MATCH`` of the held fund's, of the days that are neither the first day
        of a month nor the day of a switch. On those days the rule trades: it pays a cost,
        and on a switch it earns part of each fund's return.
    """
    fund = np.where(held == 1, hyg, ief)
    starts = [a for a, _ in runs(held)[1:]]
    switches = [days[a].isoformat() for a in starts]
    trading = np.array([i == 0 or d.month != days[i - 1].month for i, d in enumerate(days)])
    trading[starts] = True
    near = np.abs(rule - fund) < MATCH
    first = int(np.argmax(held))
    return {"kind": "holdings", "matched": float(near[~trading].mean()),
            "matched, every day": float(near.mean()),
            "first hyg": days[first].isoformat(), "switches": len(switches),
            "switches 2022": sum(s.startswith("2022") for s in switches),
            "hyg share": float(held[first:].mean())}  # fmt: skip


def paths(series: dict[str, np.ndarray], held: np.ndarray, days: list[date]) -> list[dict]:
    """The growth of 1 in each series at each month end, with the fund held.

    Args:
        series: The daily returns, by name.
        held: The fund held on each day.
        days: The days.

    Returns:
        One line a month, in time order.
    """
    growth = {k: np.cumprod(1 + v) for k, v in series.items()}
    return [{"kind": "path", "month": day.strftime("%Y-%m"), "hyg held": int(held[i])}
            | {k: float(g[i]) for k, g in growth.items()}
            for i, day in enumerate(days)
            if i == len(days) - 1 or days[i + 1].month != day.month]  # fmt: skip


def _period_lines(series: dict[str, np.ndarray], bills: np.ndarray,
                  days: list[date]) -> list[dict]:  # fmt: skip
    """Each series over the whole span, over each period of ``PERIODS``, and in each year.

    Args:
        series: The daily returns, by name.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The ``full``, ``period`` and ``year`` lines.
    """
    years = np.array([d.year for d in days])
    lines = [{"kind": "full", "series": k} | summary(v, bills, days) for k, v in series.items()]
    for name, low, high in PERIODS:
        part = (years >= low) & (years <= high)
        sub = [days[i] for i in np.flatnonzero(part)]
        lines += [{"kind": "period", "period": name, "series": k}
                  | summary(v[part], bills[part], sub) for k, v in series.items()]  # fmt: skip
    return lines


def _year_lines(series: dict[str, np.ndarray], held: np.ndarray, days: list[date]) -> list[dict]:
    """Each calendar year's return of each series, and the rule's share of days in HYG.

    Args:
        series: The daily returns, by name.
        held: The fund held on each day.
        days: The days.

    Returns:
        One ``year`` line a year.
    """
    years = np.array([d.year for d in days])
    return [{"kind": "year", "year": year, "hyg share": float(held[years == year].mean())}
            | {k: float(np.prod(1 + v[years == year]) - 1) for k, v in series.items()}
            for year in sorted(set(years.tolist()))]  # fmt: skip


def _test_lines(series: dict[str, np.ndarray], held: np.ndarray, bills: np.ndarray,
                days: list[date]) -> list[dict]:  # fmt: skip
    """The leave-out test, the signal, the regimes, the bootstrap and the random-timing null.

    Args:
        series: The daily returns, by name.
        held: The fund held on each day.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The lines, in the order of ``results.jsonl``.
    """
    years = np.array([d.year for d in days])
    lines = leave_out_lines(series["rule"], series["benchmark"], bills, years)
    months = month_rows(days, held, series)
    lines.append(signal_line(months, "all"))
    for name, low, high in PERIODS:
        lines.append(signal_line([m for m in months if low <= int(m["month"][:4]) <= high], name))
    lines += regime_lines(months)
    later = years > SPLIT.year
    over = {k: series[k] - bills for k in ("rule", "benchmark")}
    lines += [bootstrap(over["rule"], over["benchmark"], "all"),
              bootstrap(over["rule"][later], over["benchmark"][later], "2010-2026")]  # fmt: skip
    names = [d.strftime("%Y-%m") for d in days]
    after = [n for n, x in zip(names, later, strict=True) if x]
    return lines + [timing(names, held, series["hyg"], series["ief"], bills, "all"),
                    timing(after, held[later], series["hyg"][later], series["ief"][later],
                           bills[later], "2010-2026")]  # fmt: skip


def _risk_lines(series: dict[str, np.ndarray], bills: np.ndarray, days: list[date]) -> list[dict]:
    """The largest falls, and the paper trade's length at each Sharpe ratio found.

    Args:
        series: The daily returns, by name.
        bills: The daily bill returns.
        days: The days.

    Returns:
        The ``drawdown`` and ``paper trade`` lines.
    """
    lines = [drawdown_line(k, series[k], days) for k in ("rule", "benchmark")]
    later = np.array([d > SPLIT for d in days])
    gaps = {"rule over bills": series["rule"] - bills,
            "rule less benchmark": series["rule"] - series["benchmark"]}  # fmt: skip
    for of, gap in gaps.items():
        for name, part in (("all", slice(None)), ("2010-2026", later)):
            sharpe = annual_sharpe(list(gap[part]))
            lines.append({"kind": "paper trade", "period": name, "of": of, "sharpe": sharpe,
                          "years": paper_years(sharpe) if sharpe > 0 else None})  # fmt: skip
    return lines


def results(record: dict, hyg: np.ndarray, ief: np.ndarray) -> list[dict]:
    """Every result of the paper, in the order of ``results.jsonl``.

    Args:
        record: The rule's recorded backtest.
        hyg: HYG's daily returns on the record's days, NaN before it lists.
        ief: IEF's daily returns on the record's days.

    Returns:
        The lines.
    """
    every = [date.fromisoformat(row[0][:10]) for row in record["series"]]
    rule_all = np.array([row[1] for row in record["series"]])
    held_all = holdings(rule_all, hyg, ief)
    lines = [record_line(record, every), holdings_line(rule_all, hyg, ief, held_all, every)]
    # Until HYG has a six-month return the rule can only hold IEF, so the comparison starts
    # at the rule's first choice.
    start = first_choice(every, hyg)
    days, held = every[start:], held_all[start:]
    bills = np.array(record["bills"])[start:]
    series = {"rule": rule_all[start:],
              "benchmark": np.array([row[2] for row in record["series"]])[start:],
              "hyg": hyg[start:], "ief": ief[start:]}  # fmt: skip
    lines += _period_lines(series, bills, days) + _year_lines(series, held, days)
    lines += _test_lines(series, held, bills, days) + _risk_lines(series, bills, days)
    return lines + paths(series | {"bills": bills}, held, days)


def stored(fund: str) -> dict[str, float]:  # pragma: no cover (the local cache)
    """A fund's adjusted closes from the shared local pull cache, keyed ``YYYY-MM-DD``.

    Args:
        fund: The ticker.
    """
    from open_familyoffice.store.pullcache import CACHE, SHARED

    path = Path(CACHE) / SHARED / "observations" / "yahoo-finance" / f"{fund}.jsonl"
    lines = (json.loads(x) for x in path.read_text().splitlines())
    return {x["time"][:10]: x["values"]["Adj Close"] for x in lines}


def main() -> None:  # pragma: no cover (the local cache)
    """Write the paper's results."""
    record = load(RECORD)
    days = [row[0][:10] for row in record["series"]]
    hyg, ief = (returns(stored(f), days) for f in FUNDS)
    lines = results(record, hyg, ief)
    check = next(x for x in lines if x["kind"] == "holdings")
    if check["matched"] < 0.98:
        raise SystemExit(f"the cache's closes match the record on {check['matched']:.1%} of days")
    PAPER.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(line, sort_keys=False) + "\n" for line in lines)
    (PAPER / "results.jsonl").write_text(text)
    for line in lines:
        if line["kind"] != "path":
            print(json.dumps({k: v for k, v in line.items() if k != "bins"}))
    print(f"{len(lines)} lines")


if __name__ == "__main__":
    main()
