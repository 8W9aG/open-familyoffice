"""The measures of the paper on ``futures-dual-ma-trend-financial-slots`` (#4179).

``scripts/financial_slots_study.py`` runs the harness and calls these functions on its daily
returns. A *flag* is True on a day when the rule's signal is on for a contract. A *move* is a
contract's return on a day, adjusted at each roll and before costs. A future posts no cash, so
a book's excess over bills before costs is the sum of its weights times the moves.
"""

from __future__ import annotations

import math
import random
import sys
from collections.abc import Mapping, Sequence
from datetime import date
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hyg_lending_study import BLOCK, REPLICATES, SEED, annual_sharpe, worst_falls  # noqa: E402

from open_familyoffice.evaluation.stats.bootstrap import circular_batch  # noqa: E402

YEAR = 252  # trading days a year, as the harness annualises
DRAWS = 10_000  # the random shifts of the timing test
CHUNK = 500  # how many books or replicates are held in memory at once
SHARPE_BIN = 0.05  # the width of the histograms' bins, in annual Sharpe ratio
FALL_BIN = 0.01  # the width of the drawdowns' bins, as a share of the peak


def drawdowns(returns: np.ndarray) -> np.ndarray:
    """The maximum drawdown of each path, as a positive share of its peak.

    Args:
        returns: The daily returns, one path a row.

    Returns:
        One drawdown a row.
    """
    wealth = np.cumprod(1 + returns, axis=1)
    peak = np.maximum(np.maximum.accumulate(wealth, axis=1), 1.0)  # each path starts at 1
    return (1 - wealth / peak).max(axis=1)


def sharpes(excess: np.ndarray) -> np.ndarray:
    """The annual Sharpe ratio of each row of daily returns over bills.

    Args:
        excess: The daily returns over bills, one path a row.
    """
    return excess.mean(axis=1) / excess.std(axis=1, ddof=1) * math.sqrt(YEAR)


def histogram(values: np.ndarray, width: float = SHARPE_BIN) -> list[list[float]]:
    """The values' histogram, as the lower edge of each bin with its count.

    Args:
        values: The values.
        width: The width of a bin.
    """
    edges, counts = np.unique(np.floor(values / width), return_counts=True)
    return [[round(float(k) * width, 4), int(n)] for k, n in zip(edges, counts, strict=True)]


def upper_p(draws: np.ndarray, own: float) -> float:
    """The one-sided p-value of a value among random draws: how often a draw is as large.

    Args:
        draws: The statistic of each draw.
        own: The rule's own statistic.
    """
    return float((1 + (draws >= own - 1e-12).sum()) / (len(draws) + 1))


def gap(flags: np.ndarray, moves: np.ndarray) -> dict[str, float]:
    """A contract's mean move on the days held less that on the other days.

    Args:
        flags: The contract's flags.
        moves: Its daily moves.

    Returns:
        The share of days held, both means and their gap in basis points a day, Welch's
        t-statistic, and the gap in units of an annual Sharpe ratio (``scaled``).
    """
    on, off = moves[flags], moves[~flags]
    error = math.sqrt(on.var(ddof=1) / len(on) + off.var(ddof=1) / len(off))
    diff = float(on.mean() - off.mean())
    return {"days on": float(flags.mean()), "on": 1e4 * float(on.mean()),
            "off": 1e4 * float(off.mean()), "gap": 1e4 * diff, "t": diff / error,
            "scaled": diff / float(moves.std(ddof=1)) * math.sqrt(YEAR)}  # fmt: skip


def past_mean(moves: np.ndarray) -> np.ndarray:
    """The days on which each contract's mean move so far is above zero.

    It is the long side of the benchmark of Huang et al. (2020), which needs no trend. The
    first day has no past, and counts as on.

    Args:
        moves: The daily moves, one contract a column.
    """
    before = np.cumsum(moves, axis=0)[:-1]
    return np.vstack([np.ones((1, moves.shape[1]), dtype=bool), before > 0])


def parts(flags: np.ndarray, moves: np.ndarray, slot: float) -> dict[str, float]:
    """The book's excess return a year before costs, split into exposure, tilt and timing.

    Exposure is every contract always held, at the rule's mean share of days on. Tilt is what
    each contract's own share of days on adds. Timing is the rest: which days were on.

    Args:
        flags: The flags, one contract a column.
        moves: The daily moves, one contract a column.
        slot: The weight of a contract that is held.
    """
    held, share = slot * moves.mean(axis=0) * YEAR, flags.mean(axis=0)
    whole = float(slot * (flags * moves).sum(axis=1).mean() * YEAR)
    exposure, fixed = float(share.mean() * held.sum()), float(share @ held)
    return {"held": float(held.sum()), "rule": whole, "exposure": exposure,
            "tilt": fixed - exposure, "timing": whole - fixed}  # fmt: skip


def shifted_gaps(flags: np.ndarray, moves: np.ndarray) -> np.ndarray:
    """The scaled gap of each contract with its flags moved by each number of days.

    The flags move in a circle, so a shift keeps the days held and the lengths of the spells.
    Row ``s`` moves every contract's flags later by the same ``s`` days, so it keeps the
    links between the contracts too. Row 0 is the rule.

    Args:
        flags: The flags, one contract a column.
        moves: The daily moves, one contract a column.

    Returns:
        One row a shift and one column a contract, as ``gap`` gives ``scaled``.
    """
    n = len(flags)
    held = flags.sum(axis=0)
    spectrum = np.conj(np.fft.rfft(flags.astype(float), axis=0)) * np.fft.rfft(moves, axis=0)
    on = np.fft.irfft(spectrum, n, axis=0)  # the sum of the moves on the days held, by shift
    diff = on / held - (moves.sum(axis=0) - on) / (n - held)
    return diff / moves.std(axis=0, ddof=1) * math.sqrt(YEAR)


def group_line(name: str, columns: Sequence[int], gaps: np.ndarray,
               less: Sequence[int] = ()) -> dict:  # fmt: skip
    """The mean scaled gap of a group of contracts, against the same shifts of all of them.

    Args:
        name: The group's name.
        columns: Its contracts' columns.
        gaps: The scaled gaps by shift, from :func:`shifted_gaps`.
        less: The columns of a group whose mean is taken off, or none.

    Returns:
        The ``group`` line.
    """
    mean = gaps[:, list(columns)].mean(axis=1)
    if less:
        mean = mean - gaps[:, list(less)].mean(axis=1)
    return {"kind": "group", "group": name, "contracts": len(columns), "gap": float(mean[0]),
            "positive": int((gaps[0, list(columns)] > 0).sum()),
            "shift sd": float(mean[1:].std(ddof=1)),
            "p": upper_p(mean[1:], float(mean[0]))}  # fmt: skip


def raw_gap(closes: Sequence[tuple[str, float]], first: str, last: str, fast: int,
            slow: int) -> dict[str, float]:  # fmt: skip
    """The signal's gap on closes that are not adjusted at the rolls, as ``gap`` gives it.

    Args:
        closes: The contract's (time, close) pairs, oldest first.
        first: The end of the first period to count, ISO 8601.
        last: The end of the last one.
        fast: The fast mean's window, in bars.
        slow: The slow mean's window, in bars.
    """
    prices = np.array([c for _, c in closes])
    total = np.concatenate([[0.0], np.cumsum(prices)])
    ends = np.arange(slow, len(prices))  # the bars after a full slow window; each ends a period
    on = (total[ends] - total[ends - fast]) / fast > (total[ends] - total[ends - slow]) / slow
    moves = prices[ends] / prices[ends - 1] - 1
    keep = np.array([first <= closes[i][0] <= last for i in ends])
    return gap(on[keep], moves[keep])


def shift_test(flags: np.ndarray, moves: np.ndarray, bills: np.ndarray, slot: float, *,
               together: bool, draws: int = DRAWS) -> dict:  # fmt: skip
    """The rule's timing against random shifts of its flags, before costs.

    Args:
        flags: The flags, one contract a column.
        moves: The daily moves, one contract a column.
        bills: The daily bill returns.
        slot: The weight of a contract that is held.
        together: True to move all contracts by one shift, False for a shift each.
        draws: The number of random shifts.

    Returns:
        The ``shift`` line: for the mean return over bills a year, the Sharpe ratio and the
        maximum drawdown, the rule's value, the draws' mean and the p-value. The p-value of
        the drawdown is the share of draws whose drawdown is as small.
    """
    n, k = flags.shape
    rng = np.random.default_rng(SEED)
    offsets = rng.integers(1, n, size=(draws, 1 if together else k))
    offsets = np.broadcast_to(offsets, (draws, k))
    pay = slot * moves
    twice = np.vstack([flags, flags]).astype(float)  # a shift is a slice of two copies
    paths = np.empty((CHUNK, n))
    found: list[np.ndarray] = []
    for first in range(0, draws, CHUNK):
        part = offsets[first : first + CHUNK]
        for row, shifts in enumerate(part):
            paths[row] = sum(twice[n - s : 2 * n - s, j] * pay[:, j] for j, s in enumerate(shifts))
        some = paths[: len(part)]
        found.append(np.column_stack([some.mean(axis=1) * YEAR, sharpes(some),
                                      drawdowns(some + bills)]))  # fmt: skip
    table = np.vstack(found)
    own = (flags * pay).sum(axis=1)[None, :]
    mean, ratio, fall = (float(own.mean() * YEAR), float(sharpes(own)[0]),
                         float(drawdowns(own + bills)[0]))  # fmt: skip
    return {"kind": "shift", "together": together, "draws": draws, "seed": SEED,
            "excess": {"rule": mean, "mean": float(table[:, 0].mean()),
                       "p": upper_p(table[:, 0], mean)},
            "sharpe": {"rule": ratio, "mean": float(table[:, 1].mean()),
                       "p95": float(np.quantile(table[:, 1], 0.95)),
                       "p": upper_p(table[:, 1], ratio)},
            "drawdown": {"rule": fall, "mean": float(table[:, 2].mean()),
                         "p5": float(np.quantile(table[:, 2], 0.05)),
                         "p": upper_p(-table[:, 2], -fall)},
            "bin": SHARPE_BIN, "bins": histogram(table[:, 1]),
            "fall bin": FALL_BIN, "fall bins": histogram(table[:, 2], FALL_BIN)}  # fmt: skip


def sets_of(  # long-function: one result line, from arrays that its parts share
    size: int, excess: np.ndarray, held: np.ndarray, bills: np.ndarray, chosen: Sequence[int]
) -> dict:
    """Every set of ``size`` contracts: the rule's book, and the same contracts always held.

    A book is the sum of its contracts' slots, so its returns over bills are the sum of the
    contracts' own.

    Args:
        size: The number of contracts in a set.
        excess: The rule's daily return over bills in each contract's slot, net of costs, one
            contract a column.
        held: The same with the contract always held.
        bills: The daily bill returns.
        chosen: The columns of the unit's own contracts.

    Returns:
        The ``sets`` line: the distribution of the Sharpe ratio and of its difference from
        holding, the shares of sets that beat bills and holding, and where the chosen set is.
    """
    picks = np.array(list(combinations(range(excess.shape[1]), size)))
    member = np.zeros((len(picks), excess.shape[1]))
    np.put_along_axis(member, picks, 1.0, axis=1)

    def ratios(values: np.ndarray) -> np.ndarray:
        """Each set's annual Sharpe ratio, from the means and covariances of its slots.

        Args:
            values: The daily returns over bills, one contract a column.
        """
        variance = np.einsum("ij,jk,ik->i", member, np.cov(values, rowvar=False), member)
        return member @ values.mean(axis=0) / np.sqrt(variance) * math.sqrt(YEAR)

    def falls(values: np.ndarray, scale: np.ndarray | None = None) -> np.ndarray:
        """Each set's maximum drawdown.

        Args:
            values: The daily returns over bills, one contract a column.
            scale: The part of each set's book that is invested, or None for all of it.
        """
        weights = member if scale is None else member * scale[:, None]
        parts = [drawdowns(weights[i : i + CHUNK] @ values.T + bills)
                 for i in range(0, len(picks), CHUNK)]  # fmt: skip
        return np.concatenate(parts)

    rule, hold = ratios(excess), ratios(held)
    lead, deep = rule - hold, falls(excess)
    shallower = falls(held) - deep
    # Each set's held book at its rule's volatility, so the depth is not only the exposure.
    calm = np.sqrt([np.einsum("ij,jk,ik->i", member, np.cov(v, rowvar=False), member)
                    for v in (excess, held)])  # fmt: skip
    matched = falls(held, calm[0] / calm[1]) - deep
    own = int(np.flatnonzero((picks == sorted(chosen)).all(axis=1))[0])
    return {"kind": "sets", "size": size, "sets": len(picks),
            "sharpe": quantiles(rule) | {"chosen": float(rule[own]),
                                         "at or above": float((rule >= rule[own]).mean())},
            "held": quantiles(hold) | {"chosen": float(hold[own]),
                                       "at or above": float((hold >= hold[own]).mean())},
            "lead": quantiles(lead) | {"chosen": float(lead[own]),
                                       "positive": float((lead > 0).mean()),
                                       "at or above": float((lead >= lead[own]).mean())},
            "shallower": quantiles(shallower) | {"chosen": float(shallower[own]),
                                                 "positive": float((shallower > 0).mean())},
            "shallower, matched": quantiles(matched) | {"chosen": float(matched[own]),
                                                        "positive": float((matched > 0).mean())},
            "beat bills": float((rule > 0).mean()),
            "correlation": float(np.corrcoef(rule, hold)[0, 1]),
            "bin": SHARPE_BIN, "bins": histogram(rule), "held bins": histogram(hold),
            "lead bins": histogram(lead)}  # fmt: skip


def quantiles(values: np.ndarray) -> dict[str, float]:
    """The 5%, 50% and 95% points of some values.

    Args:
        values: The values.
    """
    low, mid, high = np.quantile(values, [0.05, 0.5, 0.95])
    return {"p5": float(low), "median": float(mid), "p95": float(high)}


def paired_bootstrap(rule: np.ndarray, other: np.ndarray, bills: np.ndarray,
                     block: int = BLOCK, replicates: int = REPLICATES) -> dict:  # fmt: skip
    """Intervals on the rule's Sharpe ratio and drawdown less another book's.

    Args:
        rule: The rule's daily returns.
        other: The other book's, on the same days.
        bills: The daily bill returns.
        block: The length of the circular blocks, in days.
        replicates: The number of replicates. Each draws the same days for both books.

    Returns:
        For ``sharpe`` and ``drawdown``: the difference, its 2.5% and 97.5% points, and the
        share of replicates in which the rule is no better.
    """
    rows = circular_batch(len(rule), block, replicates, random.Random(SEED))
    ratio, fall = [], []
    for first in range(0, replicates, CHUNK):
        part = rows[first : first + CHUNK]
        ratio.append(sharpes((rule - bills)[part]) - sharpes((other - bills)[part]))
        fall.append(drawdowns(rule[part]) - drawdowns(other[part]))
    diff, deeper = np.concatenate(ratio), np.concatenate(fall)
    both = drawdowns(np.vstack([rule, other]))

    def spread(own: float, draws: np.ndarray, worse: np.ndarray) -> dict[str, float]:
        """One statistic's difference with its interval.

        Args:
            own: The difference on the record.
            draws: The difference of each replicate.
            worse: Whether the rule is no better in each replicate.
        """
        return {"difference": own, "low": float(np.quantile(draws, 0.025)),
                "high": float(np.quantile(draws, 0.975)),
                "no better": float(worse.mean())}  # fmt: skip

    own = annual_sharpe(list(rule - bills)) - annual_sharpe(list(other - bills))
    return {"block": block, "replicates": replicates, "seed": SEED,
            "sharpe": spread(own, diff, diff <= 0),
            "drawdown": spread(float(both[0] - both[1]), deeper, deeper >= 0)}  # fmt: skip


def fall_lines(series: Mapping[str, np.ndarray], days: Sequence[date], of: str,
               count: int = 5) -> list[dict]:  # fmt: skip
    """One book's largest falls, with what each book returned from the peak to the trough.

    Args:
        series: The daily returns, by book.
        days: The days.
        of: The book whose falls to take.
        count: How many falls.

    Returns:
        One ``fall`` line a fall, in time order.
    """
    out = []
    for start, trough in worst_falls(series[of], count):
        out.append({"kind": "fall", "of": of, "peak": days[max(start - 1, 0)].isoformat(),
                    "trough": days[trough].isoformat()}
                   | {k: float(np.prod(1 + v[start : trough + 1]) - 1)
                      for k, v in series.items()})  # fmt: skip
    return out
