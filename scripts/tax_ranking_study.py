"""Rank the same strategies after tax under five regimes (#34, RQ7).

Eight synthetic strategies have the same expected pretax result, so that tax alone orders
them after tax. Each replicate draws ten years of prices and bets. It runs every strategy
through every regime of :data:`open_familyoffice.costs.tax.REGIMES`, a tax year at a time, with
losses carried forward. A strategy's keep rate is its after-tax result over its pretax
result, summed over the years.

The variants change the taxpayer. The default is each regime's own profile at 100,000 of
capital. The others are 25,000 and 1,000,000 of capital, and lower and higher rates.

Run it with ``uv run python scripts/tax_ranking_study.py``. It writes
``papers/after-tax-ranking/results.jsonl``, one line per cell, with every seed set.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date, timedelta
from itertools import combinations
from pathlib import Path

import numpy as np

from open_familyoffice.costs.matching import (
    BET,
    FUTURE,
    PREDICTION,
    SECURITY,
    SPREAD_BET,
    Payoff,
    Trade,
)
from open_familyoffice.costs.tax import REGIMES, Profile, after_tax

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "after-tax-ranking" / "results.jsonl"
SEED = 34  # the issue's number: every cell's generator starts from it
REPLICATES = 200
YEARS = 10
FIRST = date(2016, 1, 4)  # the first trading day, a Monday
RETURN, VOL = 0.08, 0.15  # each strategy's expected pretax result and volatility, a year
BETS_A_YEAR, ODDS = 400, 2.0  # the bets' count a year and their decimal odds
STRATEGIES = ("buy and hold", "13-month hold", "monthly rotation", "weekly round trips",
              "futures", "spread bet", "sports bets", "prediction contracts")  # fmt: skip
TAXED = ("uk", "us", "au", "nz")  # the regimes that tax: the UAE's keep rate is always 1
# The variants: the capital, and each regime's profile, or None for its default.
VARIANTS = {
    "default": (100_000.0, None),
    "small": (25_000.0, None),
    "large": (1_000_000.0, None),
    "lower rates": (100_000.0, {"uk": Profile(0.20, 0.18), "us": Profile(0.22, 0.15),
                                "au": Profile(0.30), "nz": Profile(0.30)}),
    "higher rates": (100_000.0, {"uk": Profile(0.45, 0.24), "us": Profile(0.37, 0.20),
                                 "au": Profile(0.45), "nz": Profile(0.39)}),
}  # fmt: skip


def weekdays(first: date, years: int) -> list[date]:
    """Every weekday for ``years`` years from ``first``.

    Args:
        first: The first day.
        years: The years.

    Returns:
        The days, in order.
    """
    last = first.replace(year=first.year + years)
    days, day = [], first
    while day < last:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


DAYS = weekdays(FIRST, YEARS)


PER_YEAR = len(DAYS) / YEARS  # the weekdays in a year of the calendar: about 261


def daily_mean(hold: int, cover: int) -> float:
    """The daily mean return that makes a hold expect RETURN a year, pro rata.

    A hold of ``hold`` days must expect RETURN × ``cover`` / PER_YEAR, compounded over its
    days. ``cover`` is the days the hold stands for, one more than ``hold`` when a day is
    spent out of the market before the next buy.

    Args:
        hold: The days a position is held.
        cover: The days of the year the hold stands for.

    Returns:
        The daily mean simple return.
    """
    return (1 + RETURN * cover / PER_YEAR) ** (1 / hold) - 1


def prices(rng: np.random.Generator, daily: float) -> np.ndarray:
    """A price path from 1, with daily simple returns of the given mean and VOL a year.

    Args:
        rng: The generator.
        daily: The mean daily simple return (:func:`daily_mean`).

    Returns:
        One price per day of :data:`DAYS`.
    """
    returns = rng.normal(daily, VOL / math.sqrt(PER_YEAR), len(DAYS))
    return np.cumprod(1 + returns)


def round_trips(asset_prices: dict[str, np.ndarray], legs: list[tuple[str, int, int]],
                capital: float, kind: str) -> list[Trade]:  # fmt: skip
    """Buy ``capital`` of an asset on one day and sell it all on another, for each leg.

    Args:
        asset_prices: Each asset's price path.
        legs: The asset, the index of the buy day and of the sell day.
        capital: The amount bought each time.
        kind: The trades' kind.

    Returns:
        The trades, in time order.
    """
    trades = []
    for asset, buy, sell in legs:
        p = asset_prices[asset]
        units = capital / p[buy]
        trades.append(Trade(asset, DAYS[buy], units, float(p[buy]), 0.0, kind))
        trades.append(Trade(asset, DAYS[sell], -units, float(p[sell]), 0.0, kind))
    return sorted(trades, key=lambda t: (t.day, t.quantity < 0))


def strategy(name: str, rng: np.random.Generator, capital: float) -> tuple[list, list]:
    """One strategy's trades and payoffs over :data:`YEARS` years.

    Every strategy expects a pretax result of RETURN a year on ``capital``, so that ten
    years expect ten times that. Each roll buys ``capital`` again, and a hold compounds only
    within itself, which :func:`daily_mean` allows for.

    Args:
        name: One of :data:`STRATEGIES`.
        rng: The generator.
        capital: The capital.

    Returns:
        The trades and the payoffs.
    """
    n = len(DAYS)
    if name == "buy and hold":  # one buy and one sell, so its one hold is the whole window
        daily = daily_mean(n - 1, n)
        return round_trips({"A": prices(rng, daily)}, [("A", 0, n - 1)], capital, SECURITY), []
    if name in ("sports bets", "prediction contracts"):
        stake = capital * VOL / math.sqrt(BETS_A_YEAR)  # the bets' volatility matches VOL
        edge = capital * RETURN / (BETS_A_YEAR * stake)
        wins = rng.random(BETS_A_YEAR * YEARS) < (1 + edge) / ODDS
        kind = BET if name == "sports bets" else PREDICTION
        days = [DAYS[min(n - 1, i * n // (BETS_A_YEAR * YEARS))] for i in range(len(wins))]
        return [], [Payoff(d, stake * (ODDS - 1) if w else -stake, kind)
                    for d, w in zip(days, wins, strict=True)]  # fmt: skip
    if name == "13-month hold":  # two assets in turn, so a roll is never a wash sale
        step = 13 * 21
        legs = [("AB"[i % 2], s, min(s + step, n - 1)) for i, s in enumerate(range(0, n - 1, step))]
        assets = {a: prices(rng, daily_mean(step, step)) for a in "AB"}
        return round_trips(assets, legs, capital, SECURITY), []
    if name == "monthly rotation":  # three assets in turn: a rebuy comes two months on
        legs = [("ABC"[i % 3], s, min(s + 21, n - 1)) for i, s in enumerate(range(0, n - 1, 21))]
        assets = {a: prices(rng, daily_mean(21, 21)) for a in "ABC"}
        return round_trips(assets, legs, capital, SECURITY), []
    kind = {"weekly round trips": SECURITY, "futures": FUTURE, "spread bet": SPREAD_BET}[name]
    step = 5 if name == "weekly round trips" else 21
    # Each leg sells a day before the next buys, to keep the UK's same-day rule out of it.
    # So a leg holds step − 1 of each step's days, and the drift makes up the lost day.
    legs = [("A", s, min(s + step - 1, n - 1)) for s in range(0, n - 1, step)]
    return round_trips({"A": prices(rng, daily_mean(step - 1, step))}, legs, capital, kind), []


def taxed(code: str, trades: list, payoffs: list,
          profile: Profile | None) -> tuple[float, float, float]:  # fmt: skip
    """The pretax and after-tax results over YEARS of the regime's own tax years.

    The trades and payoffs move so that the first day falls on the first day of the
    regime's tax year. The window then holds exactly YEARS of its tax years.

    Args:
        code: The regime's code.
        trades: The trades.
        payoffs: The payoffs.
        profile: The taxpayer, or None for the regime's default.

    Returns:
        The pretax result and the result after tax, summed over the years, and the losses
        still carried after the last year, which are lost.
    """
    regime = REGIMES[code]
    start = date(FIRST.year, *regime.start)
    shift = start - DAYS[0]
    moved = [replace(t, day=t.day + shift) for t in trades]
    paid = [replace(x, day=x.day + shift) for x in payoffs]
    pretax = after = carried = 0.0
    for k in range(YEARS):
        year = date(start.year + k, *regime.start)
        result = after_tax(regime, moved, paid, year, profile=profile, carried=carried)
        pretax, after, carried = pretax + result.pretax, after + result.after_tax, result.carried
    return pretax, after, carried


def cell(variant: str, name: str) -> dict:
    """One variant and strategy: its keep rate under each regime, over the replicates.

    Args:
        variant: A key of :data:`VARIANTS`.
        name: One of :data:`STRATEGIES`.

    Returns:
        The cell's line of results.
    """
    capital, profiles = VARIANTS[variant]
    # The bets and the prediction contracts share their draws, so they differ only in tax.
    stream = STRATEGIES.index("sports bets" if name == "prediction contracts" else name)
    rng = np.random.default_rng([SEED, list(VARIANTS).index(variant), stream])
    sums: dict[str, list[tuple[float, float]]] = {code: [] for code in REGIMES}
    left: dict[str, list[float]] = {code: [] for code in REGIMES}
    for _ in range(REPLICATES):
        trades, payoffs = strategy(name, rng, capital)
        for code in REGIMES:
            profile = profiles.get(code) if profiles else None
            pre, post, carried = taxed(code, trades, payoffs, profile)
            sums[code].append((pre, post))
            left[code].append(carried)
    out = {"variant": variant, "strategy": name, "capital": capital, "replicates": REPLICATES,
           "pretax_mean": statistics.fmean(p for p, _ in sums["ae"]) / capital / YEARS}  # fmt: skip
    for code, pairs in sums.items():
        pre = statistics.fmean(p for p, _ in pairs)
        post = statistics.fmean(a for _, a in pairs)
        out[code] = {"keep": post / pre, "after_a_year": post / capital / YEARS,
                     "keep_ci": _ratio_ci(pairs),
                     "carried_end": statistics.fmean(left[code]) / capital}  # fmt: skip
    return out


def _ratio_ci(pairs: list[tuple[float, float]]) -> list[float]:
    """A bootstrap 95% interval of the ratio of mean after-tax to mean pretax results.

    Args:
        pairs: Each replicate's pretax and after-tax results.

    Returns:
        The interval's ends.
    """
    rng = np.random.default_rng(SEED)
    pre, post = np.array([p for p, _ in pairs]), np.array([a for _, a in pairs])
    draws = rng.integers(0, len(pairs), (2000, len(pairs)))
    ratios = post[draws].mean(axis=1) / pre[draws].mean(axis=1)
    low, high = np.quantile(ratios, [0.025, 0.975])
    return [round(float(low), 4), round(float(high), 4)]


def order(x: tuple[float, list[float]], y: tuple[float, list[float]]) -> int:
    """Whether one keep rate is above another, below it, or tied with it.

    Args:
        x: A keep rate and its 95% interval.
        y: Another.

    Returns:
        1 or −1, or 0 when the two intervals overlap, so that noise orders no pair.
    """
    (kx, (lx, hx)), (ky, (ly, hy)) = x, y
    if lx <= hy and ly <= hx:
        return 0
    return 1 if kx > ky else -1


def kendall(a: list[tuple[float, list[float]]], b: list[tuple[float, list[float]]]) -> float:
    """Kendall's τ-b between two regimes' orders of the strategies.

    Args:
        a: One regime's keep rates with their intervals, by strategy.
        b: Another's, in the same order.

    Returns:
        τ, from −1 (reversed) to 1 (the same order), or 0 when either order is all ties.
    """
    concordant = discordant = ties_a = ties_b = 0
    for i, j in combinations(range(len(a)), 2):
        da, db = order(a[i], a[j]), order(b[i], b[j])
        if da == 0 and db == 0:
            continue
        if da == 0:
            ties_a += 1
        elif db == 0:
            ties_b += 1
        elif da == db:
            concordant += 1
        else:
            discordant += 1
    n = concordant + discordant
    if not (n + ties_a) or not (n + ties_b):
        return 0.0
    return (concordant - discordant) / math.sqrt((n + ties_a) * (n + ties_b))


def main() -> None:
    """Run every cell, then each variant's rank correlations, and write the results."""
    cells = [(v, s) for v in VARIANTS for s in STRATEGIES]
    with ProcessPoolExecutor(max_workers=8) as pool:
        lines = list(pool.map(cell, *zip(*cells, strict=True)))
    for variant in VARIANTS:
        rows = [line for line in lines if line["variant"] == variant]
        keep = {code: [(r[code]["keep"], r[code]["keep_ci"]) for r in rows] for code in TAXED}
        taus = {f"{a}-{b}": round(kendall(keep[a], keep[b]), 4) for a, b in combinations(TAXED, 2)}
        lines.append({"variant": variant, "kendall": taus})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line, sort_keys=True) + "\n" for line in lines))
    for line in lines:
        print(json.dumps(line, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
