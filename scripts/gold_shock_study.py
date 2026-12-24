"""The results of the paper on ``gold-real-yield-shock-exit`` (#2659), from its recorded backtest.

The study reads only ``backtests/gold-real-yield-shock-exit.json`` and, for the family's
other trials, the records that ``FAMILY`` names. It runs no backtest, so it adds no trial
to the family. It writes ``papers/gold-real-yield-shock-exit/results.jsonl``, one JSON object
a line, each with a ``kind``:

- ``record``: the verdict, the deflated Sharpe ratio, the split at the source's date, the
  factor loadings and the other numbers that the harness recorded.
- ``tax``: the rule's mean daily gap over GLD before tax, and after tax as the record gives it.
- ``full``: the rule net of costs, GLD bought and held, and the exposure-matched null, over
  the whole record.
- ``family``: each trial of the family, from its record.
- ``spell``: each run of days on which the rule's return differs from GLD's. It gives each
  series over the run, and the run's share of the rule's summed gap over GLD.
- ``leave out``: the rule's Sharpe ratio less GLD's, with GLD's returns on the days of some
  spells. That is, as if the rule had stayed in gold then.
- ``bootstrap``: a block-bootstrap interval on the rule's Sharpe ratio less GLD's.
- ``timing``: the rule's spells against spells of the same lengths placed at random.
- ``drawdown``: the largest fall of the rule and of GLD, from the peak to the trough.
- ``exits``: how often the rule leaves gold, and the chance that a paper trade sees no exit.
- ``paper trade``: the years that a paper trade needs to confirm each Sharpe ratio found.
- ``path``: the growth of 1 at each month end, for the figures.

Run it after the record changes, then ``scripts/paper_figures.py``:

    uv run python scripts/gold_shock_study.py
"""

from __future__ import annotations

import json
import math
import random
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
    family_line,
    load,
    paper_years,
    paths,
    summary,
    worst_falls,
)

from open_familyoffice.evaluation.stats.bootstrap import circular_batch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNIT = "gold-real-yield-shock-exit"
RECORD = ROOT / "backtests" / f"{UNIT}.json"
# The family's trials, in order.
FAMILY = ("gold-real-yield", "gold-real-yield-12m", UNIT)
PAPER = ROOT / "papers" / UNIT
TOLERANCE = 1e-9  # a day is out of gold when the rule's return differs from GLD's by more
DRAWS = 10000  # the random-timing null's draws
BIN = 0.02  # the width of the random-timing histogram's bins, in annual Sharpe ratio
HORIZONS = (1, 2, 3, 5)  # the paper trade's lengths, in years, for the chance of no exit
# The groups of spells that the leave-out test puts back in gold, by the years they start in.
GROUPS = {
    "2008": ("2008",),
    "2013": ("2013",),
    "2022": ("2022",),
    "2008 and 2013": ("2008", "2013"),
    "2013 and 2022": ("2013", "2022"),  # the episodes that the thesis named before the test
}


def spells(rule: np.ndarray, gld: np.ndarray) -> list[tuple[int, int]]:
    """The runs of days on which the rule's return differs from GLD's.

    The rule holds GLD or bills with the whole book. So it differs from GLD only when it is
    out of gold, or on a day that it trades.

    Args:
        rule: The rule's daily returns.
        gld: GLD's daily returns.

    Returns:
        The index of each run's first and last day, in time order.
    """
    out: list[tuple[int, int]] = []
    for i in np.flatnonzero(np.abs(rule - gld) > TOLERANCE):
        if out and out[-1][1] == i - 1:
            out[-1] = (out[-1][0], int(i))
        else:
            out.append((int(i), int(i)))
    return out


def spell_lines(series: dict[str, np.ndarray], bills: np.ndarray, days: list[date],
                runs: list[tuple[int, int]]) -> list[dict]:  # fmt: skip
    """Each spell out of gold, with each series over it.

    Args:
        series: The daily returns of ``rule`` and ``gld``.
        bills: The daily bill returns.
        days: The days.
        runs: The spells, from :func:`spells`.

    Returns:
        One ``spell`` line a spell. ``gap`` is the sum of the rule's daily return less GLD's
        over the spell, and ``share`` is that sum over the sum on every day of the record.
    """
    rule, gld = series["rule"], series["gld"]
    total = float((rule - gld).sum())
    out = []
    for first, last in runs:
        part = slice(first, last + 1)
        gap = float((rule[part] - gld[part]).sum())
        out.append({"kind": "spell", "start": days[first].isoformat(),
                    "end": days[last].isoformat(), "days": last + 1 - first,
                    "rule": float(np.prod(1 + rule[part]) - 1),
                    "gld": float(np.prod(1 + gld[part]) - 1),
                    "bills": float(np.prod(1 + bills[part]) - 1), "gap": gap,
                    "share": gap / total})  # fmt: skip
    return out


def leave_out_lines(rule: np.ndarray, gld: np.ndarray, bills: np.ndarray, days: list[date],
                    runs: list[tuple[int, int]]) -> list[dict]:  # fmt: skip
    """The rule's Sharpe ratio less GLD's, with some spells put back in gold.

    Args:
        rule: The rule's daily returns.
        gld: GLD's daily returns.
        bills: The daily bill returns.
        days: The days.
        runs: The spells, from :func:`spells`.

    Returns:
        One ``leave out`` line with no spell left out, one for each spell, then one for each
        group in ``GROUPS``.
    """
    base = annual_sharpe(list(gld - bills))

    def line(name: str, chosen: list[tuple[int, int]]) -> dict:
        """The line for one set of spells put back in gold.

        Args:
            name: The set's name.
            chosen: The spells.
        """
        path = rule.copy()
        for first, last in chosen:
            path[first : last + 1] = gld[first : last + 1]
        return {"kind": "leave out", "spells": name, "count": len(chosen),
                "difference": annual_sharpe(list(path - bills)) - base,
                "mean gap": float((path - gld).mean())}  # fmt: skip

    out = [line("none", [])]
    out += [line(days[first].isoformat(), [(first, last)]) for first, last in runs]
    for name, years in GROUPS.items():
        out.append(line(name, [r for r in runs if days[r[0]].isoformat()[:4] in years]))
    return out


def bootstrap(rule: np.ndarray, gld: np.ndarray, bills: np.ndarray) -> dict:
    """A circular-block-bootstrap interval on the rule's Sharpe ratio less GLD's.

    Args:
        rule: The rule's daily returns.
        gld: GLD's daily returns.
        bills: The daily bill returns.

    Returns:
        The difference, its 2.5% and 97.5% points, and the share of replicates in which the
        rule's Sharpe ratio is not the larger.
    """
    # Both series take the same rows, so each replicate keeps the days paired.
    rows = circular_batch(len(rule), BLOCK, REPLICATES, random.Random(SEED))
    scale = math.sqrt(PERIODS_A_YEAR)

    def ratios(values: np.ndarray) -> np.ndarray:
        """The annual Sharpe ratio of each replicate.

        Args:
            values: The daily returns over bills.
        """
        sample = values[rows]
        return sample.mean(axis=1) / sample.std(axis=1, ddof=1) * scale

    diff = ratios(rule - bills) - ratios(gld - bills)
    return {"kind": "bootstrap", "against": "gld", "block": BLOCK, "replicates": REPLICATES,
            "seed": SEED,
            "difference": annual_sharpe(list(rule - bills)) - annual_sharpe(list(gld - bills)),
            "low": float(np.quantile(diff, 0.025)), "high": float(np.quantile(diff, 0.975)),
            "below zero": float((diff <= 0).mean())}  # fmt: skip


def placement(lengths: list[int], n: int, rng: np.random.Generator) -> np.ndarray:
    """Spells of the given lengths, placed at random in ``n`` days, apart from each other.

    The free days are split at random into the gaps before, between and after the spells.
    So each arrangement in a random order is equally likely.

    Args:
        lengths: The spells' lengths, in days.
        n: The number of days.
        rng: The random generator.

    Returns:
        1 on each day out of gold and 0 on the others.
    """
    order = rng.permutation(len(lengths))
    free = n - sum(lengths) - (len(lengths) - 1)  # one day at least between two spells
    cuts = np.sort(rng.integers(0, free + 1, size=len(lengths)))
    out = np.zeros(n)
    used = 0
    for k, (cut, which) in enumerate(zip(cuts, order, strict=True)):
        start = cut + used + k
        out[start : start + lengths[which]] = 1
        used += lengths[which]
    return out


def timing(gld: np.ndarray, bills: np.ndarray, runs: list[tuple[int, int]]) -> dict:
    """The rule's spells against spells of the same lengths placed at random.

    Each path holds bills on the days of its spells and GLD on the others, with no costs.
    The rule's own spells, with no costs, give the value that the draws are set against.

    Args:
        gld: GLD's daily returns.
        bills: The daily bill returns.
        runs: The rule's spells, from :func:`spells`.

    Returns:
        The rule's Sharpe ratio less GLD's with its spells and no costs, the draws' mean,
        standard deviation and 95th percentile, the share of draws at or above the rule, and
        the draws' histogram as the lower edge of each bin of width ``BIN`` with its count.
    """
    base = annual_sharpe(list(gld - bills))
    gap = bills - gld

    def difference(out: np.ndarray) -> float:
        """The Sharpe ratio less GLD's of one path, before costs.

        Args:
            out: 1 on each day in bills and 0 on each day in GLD.
        """
        excess = gld - bills + gap * out
        return float(excess.mean() / excess.std(ddof=1) * math.sqrt(PERIODS_A_YEAR)) - base

    # The rule's own path, then the draws: each keeps the spells' lengths and moves them.
    own = np.zeros(len(gld))
    for first, last in runs:
        own[first : last + 1] = 1
    actual = difference(own)
    lengths = [last + 1 - first for first, last in runs]
    rng = np.random.default_rng(SEED)
    draws = np.array([difference(placement(lengths, len(gld), rng)) for _ in range(DRAWS)])
    return {
        "kind": "timing",
        "draws": DRAWS,
        "seed": SEED,
        "spells": len(runs),
        "days out": int(own.sum()),
        "rule, no costs": actual,
        "mean": float(draws.mean()),
        "sd": float(draws.std(ddof=1)),
        "p95": float(np.quantile(draws, 0.95)),
        "at or above": float((draws >= actual).mean()),
        "bin": BIN,
        "bins": [
            [round(float(k) * BIN, 2), int(n)]
            for k, n in zip(*np.unique(np.floor(draws / BIN), return_counts=True), strict=True)
        ],
    }


def exits_line(days: list[date], runs: list[tuple[int, int]]) -> dict:
    """How often the rule left gold, and the chance that a paper trade sees no exit.

    The chance treats the exits as a Poisson process at the record's rate. That is an
    assumption: shocks to the real yield come in clusters, such as the three of 2013.

    Args:
        days: The days.
        runs: The spells.

    Returns:
        The ``exits`` line.
    """
    years = ((days[-1] - days[0]).days + 1) / 365.25
    rate = len(runs) / years
    return {"kind": "exits", "spells": len(runs), "years": years, "a year": rate,
            "years with an exit": len({days[f].year for f, _ in runs}),
            "no exit": {str(h): math.exp(-rate * h) for h in HORIZONS}}  # fmt: skip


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
        "beta, market": metrics["beta, market"],
        "capital efficiency": metrics["capital efficiency"],
        "excess after tax": metrics["excess over competitor"],
        "exposure null percentile": metrics["exposure null percentile"],
        "exposure null p": metrics["exposure null p-value"],
        "factors": record["factors"],
        "split": record["out of sample"]["split"],
        "before": record["out of sample"]["before"],
        "after": record["out of sample"]["after"],
        "checks failed": sorted({c["name"] for c in record["checks"] if not c["passed"]}),
        "suspect ticks": sum(c["name"] == "bad tick" for c in record["checks"]),
    }


def study() -> list[dict]:
    """Every result of the paper, in the order of ``results.jsonl``."""
    record = load(RECORD)
    # The record is the only input: the study runs no backtest, so it adds no trial.
    days = [date.fromisoformat(row[0][:10]) for row in record["series"]]
    rule = np.array([row[1] for row in record["series"]])
    gld = np.array([row[2] for row in record["series"]])
    bills = np.array(record["bills"])
    exposure = record["metrics"]["mean gross exposure"]
    series = {"rule": rule, "gld": gld, "matched": exposure * gld + (1 - exposure) * bills}
    runs = spells(rule, gld)
    before_tax = float((rule - gld).mean())
    after_tax = record["metrics"]["excess over competitor"]
    lines = [
        record_line(record, days),
        # The harness takes each tax year's tax off the year's last period (#1170). So the
        # gap before tax less the gap after tax, times the periods, is the rule's extra tax.
        {"kind": "tax", "mean gap before tax": before_tax, "mean gap after tax": after_tax,
         "extra tax, summed share": (before_tax - after_tax) * len(rule),
         "kept": after_tax / before_tax},
    ]  # fmt: skip
    lines += [{"kind": "full", "series": k} | summary(v, bills, days) for k, v in series.items()]
    lines += [{"kind": "family"} | family_line(name) for name in FAMILY]
    lines += spell_lines(series, bills, days, runs)
    lines += leave_out_lines(rule, gld, bills, days, runs)
    lines += [bootstrap(rule, gld, bills), timing(gld, bills, runs)]
    for key in ("rule", "gld"):
        start, trough = worst_falls(series[key], 1)[0]
        fall = series[key][start : trough + 1]
        lines.append({"kind": "drawdown", "series": key, "peak": days[start - 1].isoformat(),
                      "trough": days[trough].isoformat(),
                      "depth": float(1 - np.prod(1 + fall))})  # fmt: skip
    lines.append(exits_line(days, runs))
    sharpes = {"whole record": summary(rule, bills, days)["sharpe"],
               "after the source": record["out of sample"]["after"]["sharpe"]}  # fmt: skip
    lines += [{"kind": "paper trade", "period": k, "sharpe": v, "years": paper_years(v)}
              for k, v in sharpes.items()]  # fmt: skip
    return lines + paths(series, days)


def main() -> None:
    """Write the paper's results."""
    PAPER.mkdir(parents=True, exist_ok=True)
    lines = study()
    text = "".join(json.dumps(line, sort_keys=False) + "\n" for line in lines)
    (PAPER / "results.jsonl").write_text(text)
    for line in lines:
        if line["kind"] != "path":
            print(json.dumps({k: v for k, v in line.items() if k not in ("bins", "factors")}))
    print(f"{len(lines)} lines")


if __name__ == "__main__":
    main()
