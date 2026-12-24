"""The tests of the paper on ``hyg-ief-relative-momentum`` (#2877): signal, regimes and nulls.

``scripts/hyg_ief_study.py`` calls each test on the record's daily returns. It writes their
lines to the paper's ``results.jsonl``.
"""

from __future__ import annotations

import math
import random
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hyg_lending_study import BLOCK, PERIODS_A_YEAR, REPLICATES, SEED, annual_sharpe  # noqa: E402

from open_familyoffice.evaluation.stats.bootstrap import circular_batch  # noqa: E402

DRAWS = 10000  # the random-timing null's draws
BIN = 0.05  # the width of the random-timing histogram's bins, in annual Sharpe ratio
# The years that the leave-out test gives the benchmark's returns, by name.
LEAVE_OUT = {"none": (), "2008": (2008,), "2007-2009": (2007, 2008, 2009), "2020": (2020,),
             "2022": (2022,), "2008 and 2022": (2008, 2022)}  # fmt: skip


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


def leave_out_lines(rule: np.ndarray, bench: np.ndarray, bills: np.ndarray, years: np.ndarray,
                    groups: Mapping[str, Sequence[int]] = LEAVE_OUT) -> list[dict]:  # fmt: skip
    """The rule's Sharpe ratio less the benchmark's, with some years given the benchmark's returns.

    Args:
        rule: The rule's daily returns.
        bench: The benchmark's daily returns.
        bills: The daily bill returns.
        years: Each day's year.
        groups: The years to give the benchmark's returns, by name.

    Returns:
        One ``leave out`` line a group.
    """
    base = annual_sharpe(list(bench - bills))
    out = []
    for name, chosen in groups.items():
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


def histogram(draws: np.ndarray) -> list[list[float]]:
    """The draws' histogram, as the lower edge of each bin of width ``BIN`` with its count.

    Args:
        draws: The values.
    """
    edges, counts = np.unique(np.floor(draws / BIN), return_counts=True)
    return [[round(float(k) * BIN, 2), int(n)] for k, n in zip(edges, counts, strict=True)]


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
            "bins": histogram(draws)}  # fmt: skip
