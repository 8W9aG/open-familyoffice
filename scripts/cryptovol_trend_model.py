"""The pure measures of the paper on the strategy ``crypto-vol-managed-trend`` (#2228).

``scripts/cryptovol_trend_experiments.py`` runs the harness and gives these functions its
daily returns, closes and gate. Each function reads plain lists, so the tests can check it on
small series. The measures that the parent's paper also uses are in ``cryptovol_model``.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from typing import Any

import numpy as np
from cryptovol_model import ANN, quarters, rank_correlation

from open_familyoffice.evaluation.stats.independence import sharpe_variance
from open_familyoffice.evaluation.stats.metrics import dsr

Policy = Callable[[datetime, dict[str, float]], dict[str, float]]
State = tuple[str, ...]  # the coins that the gate leaves open at a quarter's start
TINY = 1e-9  # a log gap under this is rounding, when the rule and its parent hold the same


def coin_rows(times: Sequence[str], closes: Mapping[str, Sequence[float | None]],
              window: int) -> list[dict[str, Any]]:  # fmt: skip
    """One row for each coin and quarter: its trailing return and volatility, then its return.

    The trailing figures read the closes up to the quarter's first time, as the rule does. The
    next return runs from that close to the close at the next quarter's first time. For the
    last quarter, it runs to the last close.

    Args:
        times: The market's times, in order.
        closes: Each coin's close at each time, or None before it trades.
        window: The trailing window, in daily bars.

    Returns:
        The rows, by quarter and then by coin. A coin without a full window has no row.
    """
    out = []
    for label, start, stop in quarters(times):
        for coin, series in closes.items():
            past = series[max(0, start - window) : start + 1]
            if len(past) <= window or any(c is None for c in past):
                continue
            end = min(stop, len(times) - 1)
            if end <= start:
                continue
            steps = [b / a - 1 for a, b in zip(past[:-1], past[1:], strict=True)]
            out.append({"quarter": label, "coin": coin, "prior_return": past[-1] / past[0] - 1,
                        "prior_vol": statistics.stdev(steps) * math.sqrt(ANN),
                        "next_return": series[end] / past[-1] - 1})  # fmt: skip
    return out


def first_full(starts: Sequence[str], days: Mapping[str, Sequence[str]], window: int) -> int:
    """The first quarter in which every coin has a full trailing window, as :func:`coin_rows` asks.

    Args:
        starts: Each quarter's first time, in order.
        days: Each coin's days with a close.
        window: The trailing window, in daily bars.

    Returns:
        The quarter's index, or the number of quarters if no quarter has every window.
    """
    for i, start in enumerate(starts):
        if all(sum(d <= start for d in series) > window for series in days.values()):
            return i
    return len(starts)


def by_sign(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The coin-quarters after a rise and after a fall, and how the past predicts the next.

    Args:
        rows: The coin-quarters (:func:`coin_rows`), with at least two on each side.

    Returns:
        For ``open`` (a trailing return above 0) and ``closed``: the number, the mean, the
        median and the mean log of the next return, and the share that rose. Also the largest
        next return, the two means without it, and the mean trailing volatility. Then the rank
        correlation of the trailing return with the next return and with that volatility.
    """
    out: dict[str, Any] = {}
    for side, above in (("open", True), ("closed", False)):
        group = [r for r in rows if (r["prior_return"] > 0) is above]
        nxt = [r["next_return"] for r in group]
        rest = sorted(nxt)[:-1]  # without the largest, which can carry the mean
        out[side] = {
            "n": len(group),
            "mean": statistics.fmean(nxt),
            "median": statistics.median(nxt),
            "mean_log": statistics.fmean(math.log1p(x) for x in nxt),
            "rose": sum(x > 0 for x in nxt) / len(nxt),
            "largest": max(nxt),
            "trimmed_mean": statistics.fmean(rest),
            "trimmed_mean_log": statistics.fmean(math.log1p(x) for x in rest),
            "prior_vol": statistics.fmean(r["prior_vol"] for r in group),
        }
    prior = [r["prior_return"] for r in rows]
    out["rank_next_return"] = rank_correlation(prior, [r["next_return"] for r in rows])
    out["rank_prior_vol"] = rank_correlation(prior, [r["prior_vol"] for r in rows])
    return out


def asymmetry(closes: Sequence[float], past: int, ahead: int) -> dict[str, float]:
    """Whether a coin's volatility rises more after a daily gain than after a daily loss.

    The regression is log σ(next) = a + b·log σ(past) + u·max(z, 0) + d·max(−z, 0). Here z is
    the day's return over the daily volatility of the ``past`` days before it. σ(next) is the
    volatility of the ``ahead`` days after it. Equities have d above u.

    Args:
        closes: The coin's daily closes.
        past: The days of the volatility before the shock.
        ahead: The days of the volatility after it, and the Newey–West lags.

    Returns:
        The two slopes, u less d with its standard error and t-statistic, and the days used.
    """
    r = np.diff(np.asarray(closes, float)) / np.asarray(closes[:-1], float)
    days = range(past, len(r) - ahead)
    before = np.array([r[i - past : i].std(ddof=1) for i in days])
    after = np.array([r[i + 1 : i + 1 + ahead].std(ddof=1) for i in days])
    z = r[past : len(r) - ahead] / before
    x = np.column_stack([np.ones_like(z), np.log(before), np.maximum(z, 0), np.maximum(-z, 0)])
    y = np.log(after)
    coef, *_ = np.linalg.lstsq(x, y, rcond=None)
    # Newey–West errors, because the volatilities ahead overlap.
    scores = x * (y - x @ coef)[:, None]
    meat = scores.T @ scores
    for lag in range(1, ahead + 1):
        cross = scores[lag:].T @ scores[:-lag]
        meat += (1 - lag / (ahead + 1)) * (cross + cross.T)
    bread = np.linalg.inv(x.T @ x)
    cov = bread @ meat @ bread * len(y) / (len(y) - x.shape[1])
    gap = float(coef[2] - coef[3])
    se = math.sqrt(cov[2, 2] + cov[3, 3] - 2 * cov[2, 3])
    return {"up": float(coef[2]), "down": float(coef[3]), "gap": gap, "gap_se": se,
            "gap_t": gap / se, "days": len(y)}  # fmt: skip


def quarter_gaps(times: Sequence[str], rule: Sequence[float], parent: Sequence[float],
                 ) -> list[dict[str, Any]]:  # fmt: skip
    """Each quarter's return of the rule and of its parent, and the gap in log wealth.

    Args:
        times: The days' times.
        rule: The rule's daily returns.
        parent: The parent's daily returns on the same days.

    Returns:
        A row for each quarter. The log gaps add up to the log of the ratio of final wealth.
    """
    out = []
    for label, a, b in quarters(times):
        mine = math.prod(1 + x for x in rule[a:b])
        theirs = math.prod(1 + x for x in parent[a:b])
        out.append({"quarter": label, "rule": mine - 1, "parent": theirs - 1,
                    "log_gap": math.log(mine / theirs)})  # fmt: skip
    return out


def gap_split(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The losses avoided, the gains missed, and what each kind of gate state contributed.

    Args:
        rows: The quarters (:func:`quarter_gaps`), each with ``state``: "all", "some" or "none"
            of the coins that trade are open.

    Returns:
        The summed log gaps above and below 0, with their counts, their total, and the sum and
        the count for each state.
    """
    gaps = [r["log_gap"] for r in rows]
    states = {s: [r["log_gap"] for r in rows if r["state"] == s] for s in ("all", "some", "none")}
    return {
        "avoided": math.fsum(g for g in gaps if g > TINY),
        "avoided_n": sum(g > TINY for g in gaps),
        "missed": math.fsum(g for g in gaps if g < -TINY),
        "missed_n": sum(g < -TINY for g in gaps),
        "total": math.fsum(gaps),
        "states": {s: {"n": len(v), "log_gap": math.fsum(v)} for s, v in states.items()},
    }


def shuffled(states: Sequence[State], fixed: int, rng: random.Random) -> list[State]:
    """The gate's states in a random order, so that a random gate closes as often as the real.

    Args:
        states: The open coins at each quarter's start.
        fixed: The first quarters that keep their own state, because a coin has no window yet.
        rng: The random source.

    Returns:
        The states, the same ones in another order after the first ``fixed``.
    """
    rest = list(states[fixed:])
    rng.shuffle(rest)
    return [*states[:fixed], *rest]


def quarter_of(when: datetime) -> str:
    """The calendar quarter of a time.

    Args:
        when: The time.

    Returns:
        "YYYYQn", the label that ``cryptovol_model.quarters`` gives.
    """
    return quarters([when.isoformat()])[0][0]


def gated(weights: Mapping[str, Mapping[State, dict[str, float]]],
          states: Mapping[str, State]) -> Policy:  # fmt: skip
    """The parent's weights for the coins that a given gate leaves open in each quarter.

    Args:
        weights: The targets at each quarter's start, for each set of open coins.
        states: The open coins in each quarter.

    Returns:
        The policy, for a quarterly horizon.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """The targets of the quarter's state.

        Args:
            now: The quarter's first time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        label = quarter_of(now)
        return dict(weights[label][states[label]])

    return policy


def staggered(policy: Policy, month: int) -> Policy:
    """The policy on another quarterly calendar, for a monthly horizon.

    Args:
        policy: The policy.
        month: 0 to act in January, April, July and October, as the rule does, 1 for a month
            later, and 2 for two months later.

    Returns:
        A policy that also acts at its first time, and keeps its drifted weights otherwise.
    """
    started = False

    def shifted(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The policy's targets in its own months, else the drifted weights.

        Args:
            now: The month's first time.
            drifted: The weights drifted to now.

        Returns:
            The targets.
        """
        nonlocal started
        if started and (now.month - 1) % 3 != month:
            return drifted
        started = True
        return policy(now, drifted)

    return shifted


def family_dsr(returns: Sequence[float], parent: Sequence[float], bills: Sequence[float]) -> float:
    """The deflated Sharpe ratio over bills of a run in a family of two, with its parent.

    Args:
        returns: The run's daily returns.
        parent: The parent's daily returns.
        bills: The daily bill returns.

    Returns:
        The harness's DSR: the trials are the run and its parent.
    """
    mine = [r - b for r, b in zip(returns, bills, strict=True)]
    other = [r - b for r, b in zip(parent, bills, strict=True)]
    return dsr(mine, 2, sharpe_variance([mine, other]))


def placebo(rule: Mapping[str, float], draws: Sequence[Mapping[str, float]],
            parent: Mapping[str, float], level: float) -> dict[str, Any]:  # fmt: skip
    """Where the rule stands among the random gates, and how many of them pass the DSR.

    Args:
        rule: The rule's ``excess_sharpe`` and ``max_dd``.
        draws: The same measures of each random gate, with its ``dsr``.
        parent: The parent's measures.
        level: The DSR that the protocol asks for.

    Returns:
        The shares of the draws, and the 5%, 50% and 95% points of their Sharpe ratios and
        drawdowns. The p-value counts the rule itself as one draw.
    """
    sharpe = np.array([d["excess_sharpe"] for d in draws])
    fall = np.array([d["max_dd"] for d in draws])
    n = len(draws)
    better = int((sharpe >= rule["excess_sharpe"]).sum())
    return {
        "draws": n,
        "p_sharpe": (better + 1) / (n + 1),
        "p_drawdown": (int((fall <= rule["max_dd"]).sum()) + 1) / (n + 1),
        "above_parent": float((sharpe > parent["excess_sharpe"]).mean()),
        "pass_dsr": float(np.mean([d["dsr"] >= level for d in draws])),
        "sharpe_points": [float(q) for q in np.quantile(sharpe, (0.05, 0.5, 0.95))],
        "drawdown_points": [float(q) for q in np.quantile(fall, (0.05, 0.5, 0.95))],
    }
