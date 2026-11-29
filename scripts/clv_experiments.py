"""Does closing line value predict betting profit? The experiments of RQ6 (#33).

A bet's closing line value (CLV) is ln(taken odds / fair closing odds). Pinnacle's closing odds,
with the bookmaker's margin taken out, give the fair closing odds. If the closing line is an
unbiased forecast, a bet's expected profit is e^CLV − 1.

The data are football-data.co.uk's season files (``open_familyoffice.football``): 22 divisions
from 2012/13 to 2024/25. They come from a local cache that stays out of the repo. Only derived
results go into ``papers/closing-line-value/results.jsonl``:

- ``calibration``: realised profit against e^CLV − 1, by bin of CLV, for each taken price.
- ``slope``: the regression of profit on e^CLV − 1, with errors clustered by match date.
- ``bettors``: simple betting rules per league, scored in one season and the next. Does
  their CLV predict next season's return better than their return does?
- ``noise``: how many bets each measure needs to tell an edge from none.

Run it with ``uv run python scripts/clv_experiments.py <cache dir>``. The cache holds the
files as ``<division>_<season>.csv``, such as ``E0_2324.csv``.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

from open_familyoffice import football

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "closing-line-value" / "results.jsonl"
OUTCOMES = ("H", "D", "A")
SOURCES = ("PS", "B365", "best")  # the taken price: Pinnacle's, Bet365's, or the best listed
SEED = 33  # the random bettors' seed, the issue's number
RANDOM_BETTORS = 20  # random bettors per league and season
BIN_EDGES = (-0.20, -0.10, -0.05, -0.02, 0.0, 0.02, 0.05, 0.10, 0.20)  # CLV bins, in log units
BOOTSTRAP = 1000  # resamples for the intervals
# Columns that are not one bookmaker's price: the market's mean and maximum, and Betfair's
# exchange, whose prices are before its commission.
NOT_BOOKMAKERS = ("Avg", "Max", "BF", "BFE")


def fair(odds: list[float]) -> list[float]:
    """Probabilities from one market's odds, with the margin taken out in proportion.

    Args:
        odds: The decimal odds of every outcome.

    Returns:
        The probabilities, which sum to 1.
    """
    implied = [1 / o for o in odds]
    total = sum(implied)
    return [p / total for p in implied]


def shin(odds: list[float]) -> list[float]:
    """Probabilities from one market's odds by Shin's (1993) method, as Štrumbelj (2014) gives it.

    Each pᵢ = (√(z² + 4(1 − z)πᵢ²/Σπ) − z) / (2(1 − z)), with πᵢ = 1/oddsᵢ. The insider share
    z is the value in [0, 1) that makes the pᵢ sum to 1. Bisection finds it.

    Args:
        odds: The decimal odds of every outcome.

    Returns:
        The probabilities, which sum to 1.
    """
    pi = [1 / o for o in odds]
    total = sum(pi)

    def probs(z: float) -> list[float]:
        """The probabilities for one insider share.

        Args:
            z: The insider share.

        Returns:
            The probabilities, which sum to 1 only at the right z.
        """
        return [(math.sqrt(z**2 + 4 * (1 - z) * q**2 / total) - z) / (2 * (1 - z)) for q in pi]

    low, high = 0.0, 0.99
    for _ in range(60):  # the sum falls as z rises, so bisect on it
        mid = (low + high) / 2
        low, high = (mid, high) if sum(probs(mid)) > 1 else (low, mid)
    p = probs((low + high) / 2)
    return [x / sum(p) for x in p]


def bets(match: dict, method: str = "fair") -> list[dict]:
    """The bets on one match: each outcome at each taken price, with its CLV and profit.

    Args:
        match: A row of ``football.rows``.
        method: "fair" or "shin", the way the margin leaves Pinnacle's closing odds.

    Returns:
        One dict per outcome and source that has a price, or none if the match lacks
        Pinnacle's closing odds or a result.
    """
    odds = match["odds"]
    close = [odds.get(f"PS.closing.{o}") for o in OUTCOMES]
    if None in close or match.get("home_goals") is None:
        return []
    q = (shin if method == "shin" else fair)(close)
    hg, ag = match["home_goals"], match["away_goals"]
    won = {"H": hg > ag, "D": hg == ag, "A": hg < ag}
    pre_ps = [odds.get(f"PS.pre.{o}") for o in OUTCOMES]
    q_pre = fair(pre_ps) if None not in pre_ps else [None] * 3
    out = []
    for i, o in enumerate(OUTCOMES):
        listed = [v for k, v in odds.items() if k.endswith(f".pre.{o}")
                  and k.split(".")[0] not in NOT_BOOKMAKERS]  # fmt: skip
        taken = {"PS": odds.get(f"PS.pre.{o}"), "B365": odds.get(f"B365.pre.{o}"),
                 "best": max(listed) if listed else None}  # fmt: skip
        for source, price in taken.items():
            if price:
                out.append({"source": source, "outcome": o, "odds": price,
                            "clv": math.log(price * q[i]), "profit": price * won[o] - 1,
                            "q_pre": q_pre[i], "ps_pre": pre_ps[i],
                            "date": match["date"]})  # fmt: skip
    return out


def load(cache: Path) -> list[dict]:
    """Every match in the cache, with its division, season and date.

    Args:
        cache: The folder of ``<division>_<season>.csv`` files.

    Returns:
        The match rows, in file order.
    """
    rows = []
    for path in sorted(cache.glob("*_*.csv")):
        division, season = path.stem.split("_")
        rows += football.rows(path.read_text(encoding="utf-8", errors="replace"), division, season)
    return rows


def _boot_mean(values: np.ndarray, groups: np.ndarray, rng: np.random.Generator) -> list[float]:
    """A 95% interval for a mean, resampling whole groups (match dates).

    Args:
        values: The values.
        groups: Each value's group.
        rng: The random generator.

    Returns:
        The low and high ends, rounded to 4 places.
    """
    keys, inverse = np.unique(groups, return_inverse=True)
    sums = np.bincount(inverse, weights=values, minlength=keys.size)
    counts = np.bincount(inverse, minlength=keys.size)
    draws = rng.integers(0, keys.size, (BOOTSTRAP, keys.size))
    means = sums[draws].sum(axis=1) / counts[draws].sum(axis=1)
    return [round(float(np.quantile(means, 0.025)), 4), round(float(np.quantile(means, 0.975)), 4)]


def calibration(table: dict[str, np.ndarray], rng: np.random.Generator) -> list[dict]:
    """Realised profit against the profit the closing line expects, by bin of CLV.

    Args:
        table: Columns "source", "clv", "profit" and "date", one row per bet.
        rng: The random generator, for the intervals.

    Returns:
        One line per source and bin.
    """
    out = []
    for source in SOURCES:
        mask = table["source"] == source
        clv, profit, date = table["clv"][mask], table["profit"][mask], table["date"][mask]
        edges = (-np.inf, *BIN_EDGES, np.inf)
        for low, high in zip(edges[:-1], edges[1:], strict=True):
            inside = (clv >= low) & (clv < high)
            if inside.sum() < 100:  # a bin too thin to estimate
                continue
            out.append({"experiment": "calibration", "source": source,
                        "bin": [None if math.isinf(low) else low,
                                None if math.isinf(high) else high],
                        "bets": int(inside.sum()),
                        "expected": round(float(np.mean(np.exp(clv[inside]) - 1)), 4),
                        "realised": round(float(profit[inside].mean()), 4),
                        "ci": _boot_mean(profit[inside], date[inside], rng)})  # fmt: skip
    return out


def slope(table: dict[str, np.ndarray], mask: np.ndarray, rng: np.random.Generator) -> dict:
    """The regression of profit on e^CLV − 1, with a bootstrap over match dates.

    An unbiased closing line gives an intercept of 0 and a slope of 1.

    Args:
        table: Columns "clv", "profit" and "date", one row per bet.
        mask: The bets to use.
        rng: The random generator.

    Returns:
        The intercept and slope with their 95% intervals, and the count of bets.
    """
    x, y, g = np.exp(table["clv"][mask]) - 1, table["profit"][mask], table["date"][mask]
    keys, inverse = np.unique(g, return_inverse=True)
    # Each date's sums of x, y, xy and xx let one resample of dates refit at once.
    parts = [np.bincount(inverse, weights=w, minlength=keys.size)
             for w in (np.ones_like(x), x, y, x * y, x * x)]  # fmt: skip
    fits = []
    for draw in [np.arange(keys.size)] + [rng.integers(0, keys.size, keys.size)
                                           for _ in range(BOOTSTRAP)]:  # fmt: skip
        n, sx, sy, sxy, sxx = (p[draw].sum() for p in parts)
        b = (sxy - sx * sy / n) / (sxx - sx * sx / n)
        fits.append((sy / n - b * sx / n, b))
    fits_a = np.array(fits[1:])
    return {"bets": int(mask.sum()), "intercept": round(fits[0][0], 4),
            "intercept_ci": [round(float(v), 4) for v in np.quantile(fits_a[:, 0], [0.025, 0.975])],
            "slope": round(fits[0][1], 4),
            "slope_ci": [round(float(v), 4)
                         for v in np.quantile(fits_a[:, 1], [0.025, 0.975])]}  # fmt: skip


def _value_rule(m: float) -> callable:
    """The value rule with margin ``m``.

    Args:
        m: The margin by which the best price must beat Pinnacle's fair price.

    Returns:
        The rule.
    """
    return lambda bs: [b for b in bs if b["source"] == "best" and b["q_pre"]
                       and b["odds"] * b["q_pre"] > 1 + m]  # fmt: skip


def _b365_rule(test: callable) -> callable:
    """A rule that takes Bet365's price on the outcomes that pass ``test``.

    Args:
        test: Whether a bet is one the rule backs.

    Returns:
        The rule.
    """
    return lambda bs: [b for b in bs if b["source"] == "B365" and b["ps_pre"] and test(b)]


def rules(rng: np.random.Generator) -> dict[str, callable]:
    """The betting rules: each takes a match's bets and returns the ones it places.

    Value rules take the best listed price when it beats Pinnacle's own pre-match fair odds
    by a margin. Kaunitz et al. (2017) use the mean of many bookmakers' odds instead. The
    others take Bet365's price.

    Args:
        rng: The random generator, for the random bettors.

    Returns:
        Each rule by its name.
    """
    out = {f"value_{m:.2f}": _value_rule(m) for m in (0.0, 0.02, 0.05, 0.10)}
    out |= {"favourite_b365": _b365_rule(lambda b: b["ps_pre"] < 1.6),
            "longshot_b365": _b365_rule(lambda b: b["ps_pre"] > 5),
            "home_b365": _b365_rule(lambda b: b["outcome"] == "H"),
            "draw_b365": _b365_rule(lambda b: b["outcome"] == "D"),
            "away_b365": _b365_rule(lambda b: b["outcome"] == "A")}  # fmt: skip

    def random_bettor(bs: list[dict]) -> list[dict]:
        """A tenth of Bet365's prices, at random.

        Args:
            bs: A match's bets.

        Returns:
            The bets placed.
        """
        return [b for b in bs if b["source"] == "B365" and rng.random() < 0.1]

    out |= {f"random_{k:02d}": random_bettor for k in range(RANDOM_BETTORS)}
    return out


def bettor_seasons(matches: list[dict], rng: np.random.Generator) -> dict[tuple, dict]:
    """Each rule's bets, summed by league and season.

    Args:
        matches: The match rows.
        rng: The random generator.

    Returns:
        By (rule, division, season): the count of bets, the sum of CLV and of profit.
    """
    every = rules(rng)
    out: dict[tuple, dict] = {}
    for match in matches:
        placed = bets(match)
        for name, rule in every.items():
            for b in rule(placed):
                cell = out.setdefault((name, match["division"], match["season"]),
                                      {"n": 0, "clv": 0.0, "profit": 0.0})  # fmt: skip
                cell["n"] += 1
                cell["clv"] += b["clv"]
                cell["profit"] += b["profit"]
    return out


def _spearman(a: np.ndarray, b: np.ndarray) -> float:
    """Spearman's rank correlation.

    Args:
        a: One series.
        b: The other.

    Returns:
        The correlation.
    """
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


def persistence(
    cells: dict[tuple, dict], least: int, rng: np.random.Generator, within: bool = False
) -> dict:
    """Whether a rule's CLV or return in one season predicts its return in the next.

    The random bettors are the null, so they are left out here: many identical random rules
    in one league would count one league many times. The interval resamples whole leagues,
    because the rules in a league share its matches.

    Args:
        cells: The output of :func:`bettor_seasons`.
        least: The fewest bets a rule needs in each of the two seasons.
        rng: The random generator, for the intervals.
        within: Whether to take out each rule family's mean in each league first, so that
            neither the family (value, favourite and so on) nor the league drives the result.

    Returns:
        Rank correlations of next season's return with this season's CLV and return, with
        intervals over leagues, and the shares of signs called right.
    """
    rows = []
    for (rule, division, season), cell in cells.items():
        after = f"{int(season[2:]):02d}{(int(season[2:]) + 1) % 100:02d}"
        nxt = cells.get((rule, division, after))
        if (not rule.startswith("random") and cell["n"] >= least and nxt
                and nxt["n"] >= least):  # fmt: skip
            rows.append((cell["clv"] / cell["n"], cell["profit"] / cell["n"],
                         nxt["profit"] / nxt["n"], rule.split("_")[0], division))  # fmt: skip
    clv, roi, ahead = (np.array([r[k] for r in rows]) for k in range(3))
    group = np.array([f"{r[3]}:{r[4]}" for r in rows])
    league = np.array([r[4] for r in rows])
    if within:  # take out each family's mean in each league
        for g in set(group):
            for a in (clv, roi, ahead):
                a[group == g] -= a[group == g].mean()
    leagues = sorted(set(league))
    index = {lg: np.flatnonzero(league == lg) for lg in leagues}
    boots = [np.concatenate([index[leagues[k]] for k in rng.integers(0, len(leagues),
             len(leagues))]) for _ in range(BOOTSTRAP)]  # fmt: skip

    def ci(a: np.ndarray) -> list[float]:
        """A 95% interval for the rank correlation of ``a`` with next season's return.

        Args:
            a: This season's measure, one value per pair.

        Returns:
            The low and high ends.
        """
        return [round(float(np.quantile([_spearman(a[i], ahead[i]) for i in boots], q)), 3)
                for q in (0.025, 0.975)]  # fmt: skip

    return {"least_bets": least, "within_family": within, "pairs": len(rows),
            "leagues": len(leagues),
            "rho_clv": round(_spearman(clv, ahead), 3), "rho_clv_ci": ci(clv),
            "rho_return": round(_spearman(roi, ahead), 3), "rho_return_ci": ci(roi),
            "sign_clv": round(float(np.mean(np.sign(clv) == np.sign(ahead))), 3),
            "sign_return": round(float(np.mean(np.sign(roi) == np.sign(ahead))), 3)}  # fmt: skip


def noise(table: dict[str, np.ndarray]) -> list[dict]:
    """How noisy each measure is, per bet, for each taken price.

    The bets an estimate needs to tell a mean of m from 0 at two standard errors scale with
    (2 sd / m)². The ratio of the two standard deviations, squared, is how many times more
    bets the profit needs than the CLV.

    Args:
        table: Columns "source", "clv" and "profit", one row per bet.

    Returns:
        One line per source.
    """
    out = []
    for source in SOURCES:
        mask = table["source"] == source
        sd_clv, sd_profit = float(table["clv"][mask].std()), float(table["profit"][mask].std())
        out.append({"experiment": "noise", "source": source, "bets": int(mask.sum()),
                    "sd_clv": round(sd_clv, 4), "sd_profit": round(sd_profit, 4),
                    "ratio_squared": round((sd_profit / sd_clv) ** 2, 1)})  # fmt: skip
    return out


def rule_totals(cells: dict[tuple, dict], rng: np.random.Generator) -> list[dict]:
    """Each named rule's mean CLV and return over every league and season.

    The random bettors are pooled into one line. The interval on the return resamples
    league-seasons.

    Args:
        cells: The output of :func:`bettor_seasons`.
        rng: The random generator.

    Returns:
        One line per rule.
    """
    out = []
    names = sorted({"random" if r.startswith("random") else r for r, _, _ in cells})
    for name in names:
        parts = [c for (r, _, _), c in cells.items() if (r.startswith("random") if name ==
                 "random" else r == name)]  # fmt: skip
        n = np.array([c["n"] for c in parts])
        clv, profit = np.array([c["clv"] for c in parts]), np.array([c["profit"] for c in parts])
        draws = rng.integers(0, len(parts), (BOOTSTRAP, len(parts)))
        boot = profit[draws].sum(axis=1) / n[draws].sum(axis=1)
        out.append({"experiment": "rules", "rule": name, "bets": int(n.sum()),
                    "clv": round(float(clv.sum() / n.sum()), 4),
                    "return": round(float(profit.sum() / n.sum()), 4),
                    "return_ci": [round(float(v), 4)
                                  for v in np.quantile(boot, [0.025, 0.975])]})  # fmt: skip
    return out


def main() -> None:
    """Run every experiment on the cached files and write the results."""
    cache = Path(sys.argv[1])
    rng = np.random.default_rng(SEED)
    matches = load(cache)
    rows = [dict(b, date=m["date"], division=m["division"], season=m["season"])
            for m in matches for b in bets(m)]  # fmt: skip
    table = {k: np.array([r[k] for r in rows]) for k in ("source", "clv", "profit", "date",
                                                        "division", "season")}  # fmt: skip
    lines = [{"experiment": "data", "matches": len(matches),
              "with_closing": sum(1 for m in matches if bets(m)), "bets": len(rows)}]  # fmt: skip
    lines += calibration(table, rng)
    for source in SOURCES:
        mask = table["source"] == source
        lines.append({"experiment": "slope", "source": source, "subset": "all"}
                     | slope(table, mask, rng))  # fmt: skip
        for season in sorted(set(table["season"])):
            sub = mask & (table["season"] == season)
            lines.append({"experiment": "slope", "source": source, "subset": season}
                         | slope(table, sub, rng))  # fmt: skip
    shin_rows = [b for m in matches for b in bets(m, "shin") if b["source"] == "PS"]
    shin_table = {"clv": np.array([b["clv"] for b in shin_rows]),
                  "profit": np.array([b["profit"] for b in shin_rows]),
                  "date": np.array([b["date"] for b in shin_rows])}  # fmt: skip
    lines.append({"experiment": "slope", "source": "PS", "subset": "shin"}
                 | slope(shin_table, np.ones(len(shin_rows), bool), rng))  # fmt: skip
    lines += noise(table)
    cells = bettor_seasons(matches, rng)
    lines += [{"experiment": "bettors"} | persistence(cells, least, rng, within)
              for within in (False, True) for least in (50, 200)]  # fmt: skip
    lines += rule_totals(cells, rng)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line) + "\n" for line in lines))


if __name__ == "__main__":
    main()
