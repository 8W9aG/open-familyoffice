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
- ``full``: the rule net of costs, the benchmark (HYG and IEF in equal shares, reset each
  month), HYG and IEF, over the span from the rule's first choice to the end.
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
import random
import re
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hyg_lending_study import (  # noqa: E402
    BLOCK,
    PERIODS_A_YEAR,
    REPLICATES,
    SEED,
    annual_sharpe,
    load,
    paper_years,
    summary,
    worst_falls,
)

from open_familyoffice.bootstrap import circular_batch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "hyg-ief-relative-momentum"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
PAPER = ROOT / "papers" / UNIT
FUNDS = ("HYG", "IEF")
WINDOW = 126  # the rule's lookback, in daily returns
SHORTEST = 5  # a run of days in one fund shorter than this is noise on a day when both move alike
MATCH = 1e-4  # a day matches its fund when the rule's return is this near the fund's
DRAWS = 10000  # the random-timing null's draws
BIN = 0.05  # the width of the random-timing histogram's bins, in annual Sharpe ratio
SPLIT = date(2009, 12, 31)  # the sample end of Moskowitz, Ooi and Pedersen (2012)
# The periods, each as its name, its first year and its last year. The first period starts
# at the rule's first choice, not at HYG's listing.
PERIODS = (("2007-2009", 2007, 2009), ("2010-2019", 2010, 2019), ("2020-2026", 2020, 2026),
           ("2010-2026", 2010, 2026))  # fmt: skip
# The years that the leave-out test gives the benchmark's returns, by name.
LEAVE_OUT = {"none": (), "2008": (2008,), "2007-2009": (2007, 2008, 2009), "2020": (2020,),
             "2022": (2022,), "2008 and 2022": (2008, 2022)}  # fmt: skip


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
    run before it, because the rule acts monthly: such a run is a day on which both funds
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


def signal_line(months: list[dict], period: str) -> dict:
    """The gap each month between the fund the rule chose and the other.

    The rule chooses at the start of a month, and the month's end shows the choice. The gap
    is the chosen fund's return less the other's, so it is twice the gap of the choice over
    an equal split.

    Args:
        months: The months, from :func:`month_rows`.
        period: The name of the span that ``months`` cover.

    Returns:
        The ``signal`` line: the months, the hit rate, the mean gap and its t-statistic.
    """
    gaps = np.array([(m["hyg"] - m["ief"]) * (1 if m["hyg held"] else -1) for m in months])
    sd = float(gaps.std(ddof=1))
    return {"kind": "signal", "period": period, "months": len(gaps),
            "hyg months": sum(m["hyg held"] for m in months),
            "hit rate": float((gaps > 0).mean()), "mean gap": float(gaps.mean()),
            "t": float(gaps.mean() / sd * math.sqrt(len(gaps)))}  # fmt: skip


def regime_lines(months: list[dict]) -> list[dict]:
    """The months grouped by the sign of each fund's return, with the rule's gap in each.

    The groups are ex post: they say where the gains and losses came from, not what the
    rule could know.

    Args:
        months: The months, from :func:`month_rows`.

    Returns:
        One ``regime`` line a group, with the months, the share in HYG, and the mean
        monthly return of the rule less the benchmark's.
    """
    names = {(False, True): "credit stress: HYG down, IEF up",
             (False, False): "both down", (True, True): "both up",
             (True, False): "rates up: HYG up, IEF down"}  # fmt: skip
    out = []
    for key, name in names.items():
        part = [m for m in months if (m["hyg"] >= 0, m["ief"] >= 0) == key]
        gap = [m["rule"] - m["benchmark"] for m in part]
        out.append({"kind": "regime", "regime": name, "months": len(part),
                    "hyg share": float(np.mean([m["hyg held"] for m in part])),
                    "mean gap": float(np.mean(gap)), "summed gap": float(np.sum(gap))})  # fmt: skip
    return out


def leave_out_lines(rule: np.ndarray, bench: np.ndarray, bills: np.ndarray,
                    years: np.ndarray) -> list[dict]:  # fmt: skip
    """The rule's Sharpe ratio less the benchmark's, with some years given the benchmark's returns.

    Args:
        rule: The rule's daily returns.
        bench: The benchmark's daily returns.
        bills: The daily bill returns.
        years: Each day's year.

    Returns:
        One ``leave out`` line a group of ``LEAVE_OUT``.
    """
    base = annual_sharpe(list(bench - bills))
    out = []
    for name, chosen in LEAVE_OUT.items():
        mixed = np.where(np.isin(years, chosen), bench, rule)
        sharpe = annual_sharpe(list(mixed - bills))
        out.append({"kind": "leave out", "years": name, "sharpe": sharpe,
                    "difference": sharpe - base})  # fmt: skip
    return out


def bootstrap(rule: np.ndarray, bench: np.ndarray, period: str) -> dict:
    """A circular-block-bootstrap interval on the rule's Sharpe ratio less the benchmark's.

    Args:
        rule: The rule's daily returns over bills.
        bench: The benchmark's daily returns over bills, on the same days.
        period: The name of the span.

    Returns:
        The difference, its 2.5% and 97.5% points, and the share of replicates in which
        the rule's Sharpe ratio is not the larger.
    """
    # Both series take the same rows, so each replicate keeps the days paired.
    rows = circular_batch(len(rule), BLOCK, REPLICATES, random.Random(SEED))

    def ratios(values: np.ndarray) -> np.ndarray:
        """The annual Sharpe ratio of each replicate.

        Args:
            values: The daily returns over bills.
        """
        sample = values[rows]
        return sample.mean(axis=1) / sample.std(axis=1, ddof=1) * math.sqrt(PERIODS_A_YEAR)

    diff = ratios(rule) - ratios(bench)
    return {"kind": "bootstrap", "period": period, "block": BLOCK, "replicates": REPLICATES,
            "seed": SEED, "difference": annual_sharpe(list(rule)) - annual_sharpe(list(bench)),
            "low": float(np.quantile(diff, 0.025)), "high": float(np.quantile(diff, 0.975)),
            "below zero": float((diff <= 0).mean())}  # fmt: skip


def timing(months: list[str], held: np.ndarray, hyg: np.ndarray, ief: np.ndarray,
           bills: np.ndarray, period: str) -> dict:  # fmt: skip
    """The rule's Sharpe ratio against random months in HYG, in the rule's count.

    Each draw holds HYG in as many whole months as the rule did, chosen at random, and IEF
    in the others, with no costs. The rule's own months, with no costs, give the value that
    the draws are set against.

    Args:
        months: Each day's month, as ``YYYY-MM``.
        held: The fund held on each day.
        hyg: HYG's daily returns.
        ief: IEF's daily returns.
        bills: The daily bill returns.
        period: The name of the span.

    Returns:
        The rule's Sharpe ratio with its months and no costs, the draws' mean, standard
        deviation and 95th percentile, the share of draws at or above the rule, and the
        draws' histogram as the lower edge of each bin of width ``BIN`` with its count.
    """
    names = sorted(set(months))
    index = {n: k for k, n in enumerate(names)}
    of_day = np.array([index[m] for m in months])
    last = {m: i for i, m in enumerate(months)}
    actual = np.array([held[last[n]] for n in names], dtype=float)

    def ratio(flags: np.ndarray) -> float:
        """The annual Sharpe ratio over bills of one path of months, before costs.

        Args:
            flags: 1 for each month in HYG and 0 for each in IEF.
        """
        f = flags[of_day]
        return annual_sharpe(list(f * hyg + (1 - f) * ief - bills))

    own = ratio(actual)
    rng = np.random.default_rng(SEED)
    draws = np.array([ratio(rng.permutation(actual)) for _ in range(DRAWS)])
    return {"kind": "timing", "period": period, "draws": DRAWS, "seed": SEED,
            "months": len(names), "hyg months": int(actual.sum()), "rule, no costs": own,
            "mean": float(draws.mean()), "sd": float(draws.std(ddof=1)),
            "p95": float(np.quantile(draws, 0.95)),
            "at or above": float((draws >= own).mean()), "bin": BIN,
            "bins": [[round(float(k) * BIN, 2), int(n)] for k, n in
                     zip(*np.unique(np.floor(draws / BIN), return_counts=True), strict=True)]}  # fmt: skip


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
    years = np.array([d.year for d in days])
    lines += [{"kind": "full", "series": k} | summary(v, bills, days) for k, v in series.items()]
    for name, low, high in PERIODS:
        part = (years >= low) & (years <= high)
        idx = np.flatnonzero(part)
        sub = [days[i] for i in idx]
        lines += [{"kind": "period", "period": name, "series": k}
                  | summary(v[part], bills[part], sub) for k, v in series.items()]  # fmt: skip
    for year in sorted(set(years.tolist())):
        part = years == year
        lines.append({"kind": "year", "year": year, "hyg share": float(held[part].mean())}
                     | {k: float(np.prod(1 + v[part]) - 1) for k, v in series.items()})  # fmt: skip
    lines += leave_out_lines(series["rule"], series["benchmark"], bills, years)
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
    lines += [timing(names, held, series["hyg"], series["ief"], bills, "all"),
              timing([n for n, x in zip(names, later, strict=True) if x], held[later],
                     series["hyg"][later], series["ief"][later], bills[later], "2010-2026")]  # fmt: skip
    lines += [drawdown_line(k, series[k], days) for k in ("rule", "benchmark")]
    gaps = {"rule over bills": series["rule"] - bills,
            "rule less benchmark": series["rule"] - series["benchmark"]}  # fmt: skip
    for of, gap in gaps.items():
        for name, part in (("all", slice(None)), ("2010-2026", later)):
            sharpe = annual_sharpe(list(gap[part]))
            lines.append({"kind": "paper trade", "period": name, "of": of, "sharpe": sharpe,
                          "years": paper_years(sharpe) if sharpe > 0 else None})  # fmt: skip
    return lines + paths(series | {"bills": bills}, held, days)


def stored(fund: str) -> dict[str, float]:  # pragma: no cover (the local cache)
    """A fund's adjusted closes from the shared local pull cache, keyed ``YYYY-MM-DD``.

    Args:
        fund: The ticker.
    """
    from open_familyoffice.pullcache import CACHE, SHARED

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
