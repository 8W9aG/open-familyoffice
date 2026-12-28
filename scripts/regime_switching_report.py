"""The results of the regime-switching study (#3126), from its saved runs.

``scripts/regime_switching_study.py run`` saves each run's returns. :func:`write` reads them.
It writes one JSON row a line to the paper's ``results.jsonl``:

- ``run``: each regime portfolio, static mix and sleeve alone. A row has its Sharpe ratio
  over the bills, its return a year, its volatility, its deepest drawdown and its costs.
- ``versus``: each regime portfolio against each static mix, with a block-bootstrap interval
  of the gap between their Sharpe ratios. Each blend is also set against its condition's
  switch, as the mix ``switch`` (#3274).
- ``random``: each regime portfolio against its random shifts.
- ``states``: each sleeve's return over the bills in each state of a condition.
- ``dsr``: the best regime portfolio's deflated Sharpe ratio, with the six switches and the
  six blends as its twelve trials.
- ``check``: the largest gap between a regime portfolio's run and the same run with its own
  states forced. It shows that the forced runs are the same simulation.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
from regime_switching_study import BLEND, CONDITIONS, PAIRS, REGIMES, STATIC

from open_familyoffice.evaluation.stats import metrics

PPY = 252  # the runs' periods are trading days
BLOCK = 63  # the bootstrap's block: a quarter of trading days
BOOT, SEED = 2000, 3126
TRIALS = len(PAIRS) * len(REGIMES)  # every regime portfolio is a trial of the question


def summary(returns: Sequence[float], bills: Sequence[float]) -> dict[str, float]:
    """A run's Sharpe ratio over the bills, return a year, volatility and deepest drawdown.

    Args:
        returns: The daily net returns.
        bills: The daily bill returns.

    Returns:
        The four measures, each a year where it has a unit of time.
    """
    r, ex = np.asarray(returns), np.asarray(returns) - np.asarray(bills)
    wealth = np.cumprod(1.0 + r)
    return {"sharpe": float(ex.mean() / ex.std(ddof=1) * math.sqrt(PPY)),
            "return": float(wealth[-1] ** (PPY / len(r)) - 1.0),
            "volatility": float(r.std(ddof=1) * math.sqrt(PPY)),
            "drawdown": float((wealth / np.maximum.accumulate(wealth) - 1.0).min())}  # fmt: skip


def sharpe(excess: np.ndarray) -> float:
    """The annual Sharpe ratio of excess returns, or 0 when they don't vary.

    Args:
        excess: Daily returns over the bills.

    Returns:
        The ratio.
    """
    sd = float(excess.std(ddof=1))
    return float(excess.mean() / sd * math.sqrt(PPY)) if sd > 0 else 0.0


def gap(a: Sequence[float], b: Sequence[float], bills: Sequence[float]) -> dict[str, float]:
    """The gap between two runs' Sharpe ratios, with a paired circular block bootstrap.

    Args:
        a: The first run's daily returns.
        b: The second run's, on the same days.
        bills: The bills, on the same days.

    Returns:
        The gap, its 95% interval, and the share of draws at or below 0.
    """
    ea, eb = np.asarray(a) - np.asarray(bills), np.asarray(b) - np.asarray(bills)
    n, rng = len(ea), np.random.default_rng(SEED)
    draws = np.empty(BOOT)
    for i in range(BOOT):
        starts = rng.integers(0, n, size=math.ceil(n / BLOCK))
        idx = (starts[:, None] + np.arange(BLOCK)).ravel()[:n] % n
        draws[i] = sharpe(ea[idx]) - sharpe(eb[idx])
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"gap": sharpe(ea) - sharpe(eb), "lo": float(lo), "hi": float(hi),
            "p": float(np.mean(draws <= 0.0))}  # fmt: skip


def period_states(times: Sequence[str], acts: Sequence[str], states: Sequence[bool]) -> np.ndarray:
    """The state in force over each period: the one set at the last act before its end.

    Args:
        times: Each period's end.
        acts: The times that the portfolio acted.
        states: The state set at each act.

    Returns:
        One flag per period; False before the first act.
    """
    idx = np.searchsorted(np.asarray(acts), np.asarray(times), side="left") - 1
    flags = np.asarray(states, dtype=bool)[np.maximum(idx, 0)]
    return np.where(idx >= 0, flags, False)


def _run_rows(runs: Mapping[str, Any], regimes: Sequence[str] = REGIMES) -> list[dict[str, Any]]:
    """The ``run`` rows: each regime portfolio, static mix and sleeve alone.

    Args:
        runs: The saved runs.
        regimes: The regime portfolios that ran.

    Returns:
        The rows.
    """
    rows = []
    for pair in PAIRS:
        names = [*regimes, *(f"{c} matched" for c in regimes), "equal",
                 "inverse volatility", "offence", "defence"]  # fmt: skip
        for name in names:
            r = runs[f"{pair} {name}"]
            states = r["states"]
            rows.append({"kind": "run", "pair": pair, "variant": name,
                         **summary(r["returns"], r["bills"]), "turnover": r["turnover"],
                         "costs": r["costs"] * PPY / len(r["returns"]), "gross": r["gross"],
                         "on": sum(states) / len(states) if states else None,
                         "switches": sum(abs(b - a) for a, b in zip(states, states[1:],
                                                                     strict=False))
                         if states else None})  # fmt: skip
    return rows


def _versus_rows(runs: Mapping[str, Any], regimes: Sequence[str] = REGIMES) -> list[dict[str, Any]]:
    """The ``versus`` rows: each regime portfolio against each static mix of its pair.

    Args:
        runs: The saved runs.
        regimes: The regime portfolios that ran.

    Returns:
        The rows.
    """
    rows = []
    for pair in PAIRS:
        for c in regimes:
            real = runs[f"{pair} {c}"]
            mixes = (*STATIC, "switch") if c.endswith(BLEND) else STATIC
            for mix in mixes:
                other = runs[
                    {
                        "matched": f"{pair} {c} matched",
                        "switch": f"{pair} {c.removesuffix(BLEND)}",
                    }.get(mix, f"{pair} {mix}")
                ]
                rows.append({"kind": "versus", "pair": pair, "condition": c, "mix": mix,
                             **gap(real["returns"], other["returns"], real["bills"])})  # fmt: skip
    return rows


def _random_rows(runs: Mapping[str, Any], regimes: Sequence[str] = REGIMES) -> list[dict[str, Any]]:
    """The ``random`` rows: each regime portfolio's Sharpe ratio against its random shifts.

    Args:
        runs: The saved runs.
        regimes: The regime portfolios that ran.

    Returns:
        The rows, with each shift's ratio for the figures.
    """
    rows = []
    for pair in PAIRS:
        for c in regimes:
            real = runs[f"{pair} {c}"]
            bills = np.asarray(real["bills"])
            own = sharpe(np.asarray(real["returns"]) - bills)
            moved = [v for k, v in runs.items() if k.startswith(f"{pair} {c} shift ")]
            ratios = [sharpe(np.asarray(v["returns"]) - bills) for v in moved]
            above = sum(x >= own for x in ratios)
            rows.append({"kind": "random", "pair": pair, "condition": c, "sharpe": own,
                         "draws": len(ratios), "median": float(np.median(ratios)),
                         "lo": float(np.percentile(ratios, 5)),
                         "hi": float(np.percentile(ratios, 95)),
                         "p": (1 + above) / (1 + len(ratios)),
                         "costs": float(np.mean([v["costs"] for v in moved]))
                         * PPY / len(real["returns"]),
                         "ratios": [round(x, 4) for x in ratios]})  # fmt: skip
    if len(rows) == TRIALS:  # Holm's adjustment is over the twelve regime portfolios (#3274)
        for row, adjusted in zip(rows, holm([r["p"] for r in rows]), strict=True):
            row["holm"] = adjusted
    return rows


def holm(ps: Sequence[float]) -> list[float]:
    """Holm's step-down adjustment of p-values, in their own order.

    Args:
        ps: The p-values.

    Returns:
        Each adjusted p-value, at most 1.

    Examples:
        >>> holm([0.01, 0.04, 0.03])
        [0.03, 0.06, 0.06]
    """
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, top = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        top = max(top, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = round(top, 12)
    return out


def _state_rows(runs: Mapping[str, Any], regimes: Sequence[str] = REGIMES) -> list[dict[str, Any]]:
    """The ``states`` rows: each sleeve's return over the bills in each state, a year.

    Args:
        runs: The saved runs.
        regimes: The regime portfolios that ran.

    Returns:
        One row per regime portfolio, with each sleeve's mean in each state and its share
        of periods.
    """
    rows = []
    for pair in PAIRS:
        alone = {s: runs[f"{pair} {s}"] for s in ("offence", "defence")}
        for c in (r for r in regimes if r in CONDITIONS):
            real = runs[f"{pair} {c}"]
            on = period_states(real["times"], real["acts"], real["states"])
            bills = np.asarray(real["bills"])
            row: dict[str, Any] = {"kind": "states", "pair": pair, "condition": c,
                                   "on": float(on.mean())}  # fmt: skip
            for sleeve, r in alone.items():
                ex = np.asarray(r["returns"]) - bills
                for name, mask in (("on", on), ("off", ~on)):
                    row[f"{sleeve} {name}"] = float(ex[mask].mean() * PPY)
                    row[f"{sleeve} {name} sharpe"] = sharpe(ex[mask])
            rows.append(row)
    return rows


def _dsr_row(runs: Mapping[str, Any]) -> dict[str, Any]:
    """The ``dsr`` row: the best regime portfolio's deflated Sharpe ratio over the 12 trials.

    Args:
        runs: The saved runs.

    Returns:
        The row.
    """
    names = [f"{p} {c}" for p in PAIRS for c in REGIMES]
    excess = {k: np.asarray(runs[k]["returns"]) - np.asarray(runs[k]["bills"]) for k in names}
    daily = {k: float(v.mean() / v.std(ddof=1)) for k, v in excess.items()}
    best = max(daily, key=lambda k: daily[k])
    variance = float(np.var(list(daily.values()), ddof=1))
    return {"kind": "dsr", "best": best, "trials": TRIALS, "sharpe": daily[best] * math.sqrt(PPY),
            "variance": variance, "sr0": metrics.expected_max(TRIALS, variance) * math.sqrt(PPY),
            "dsr": metrics.dsr(excess[best].tolist(), TRIALS, variance)}  # fmt: skip


def _check_row(runs: Mapping[str, Any], regimes: Sequence[str] = REGIMES) -> dict[str, Any]:
    """The ``check`` row: each regime run against the same run with its own states forced.

    Args:
        runs: The saved runs.
        regimes: The regime portfolios that ran.

    Returns:
        The largest absolute gap in a day's return, over the twelve.
    """
    gaps = [max(abs(a - b) for a, b in zip(runs[f"{p} {c}"]["returns"],
                                            runs[f"{p} {c} forced"]["returns"], strict=True))
            for p in PAIRS for c in regimes]  # fmt: skip
    return {"kind": "check", "largest": max(gaps)}


def write(runs: Mapping[str, Any], path: Path, regimes: Sequence[str] = REGIMES) -> None:
    """Write the results file from the saved runs.

    With some of the regime portfolios only, it leaves out the two figures that need all
    twelve: Holm's adjustment and the deflated Sharpe ratio.

    Args:
        runs: The saved runs (``regime_switching_study.run_all``).
        path: The file.
        regimes: The regime portfolios that ran.
    """
    first = runs[f"{next(iter(PAIRS))} {regimes[0]}"]
    head = {"kind": "span", "start": first["times"][0], "end": first["times"][-1],
            "periods": len(first["times"])}  # fmt: skip
    rows = [head, *_run_rows(runs, regimes), *_versus_rows(runs, regimes),
            *_random_rows(runs, regimes), *_state_rows(runs, regimes),
            *([_dsr_row(runs)] if len(regimes) == len(REGIMES) else []),
            _check_row(runs, regimes)]  # fmt: skip
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)
    path.write_text(text, encoding="utf-8")
    print(f"wrote {len(rows)} rows to {path}")
