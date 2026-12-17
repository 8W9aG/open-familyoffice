"""The closing-line-value study's follow-up (#793): other markets, another close, the largest CLV.

The main study (``clv_experiments``) tested home/draw/away bets against Pinnacle's close.
This module adds three parts, from the same season files:

- ``market``: over/under 2.5 goals and the Asian handicap, against Pinnacle's close in each
  market. The files give those closing prices from 2019/20. An Asian handicap bet counts
  only on a half line, such as −0.5 or +1.5, which can't push. Its closing line must also
  equal the line of the taken price.
- ``reference``: home/draw/away against Betfair's exchange close in place of Pinnacle's.
  The files give that close for 2024/25 only.
- ``stale``: the best-price bets with a CLV above 0.05, split by the gap between the best
  price and the second best. A best price far above every other quote may be stale.

Run it with ``uv run python scripts/clv_followup.py <cache dir>``, after the main study.
It keeps the main study's lines in ``results.jsonl`` and replaces its own.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from collections.abc import Callable
from pathlib import Path

import numpy as np
from clv_experiments import (
    NOT_BOOKMAKERS,
    OUT,
    OUTCOMES,
    _boot_mean,
    bets,
    calibration,
    fair,
    load,  # fmt: skip
    persistence,
    rule_totals,
    slope,
)

from open_familyoffice.data.markets.football import _day

EXPERIMENTS = ("market", "reference", "stale", "null")  # this module's lines in the results
GAPS = (0.0, 0.01, 0.03, 0.06, math.inf)  # bins of ln(best / second best)
LARGE = 0.05  # the CLV above which the main study found the shortfall
NULL_REPEATS = 20  # the noise data sets of the within-kind null
SEED = 793  # the seed of the random bettors and the intervals, the issue's number
RANDOM = 20  # random bettors per league and season
# Each market's columns: the outcomes, and each price's column for an outcome.
MARKETS = {
    "ou": {"outcomes": (">2.5", "<2.5"), "PS": "P{o}", "B365": "B365{o}", "best": "Max{o}",
           "close": "PC{o}"},
    "ah": {"outcomes": ("H", "A"), "PS": "PAH{o}", "B365": "B365AH{o}", "best": "MaxAH{o}",
           "close": "PCAH{o}"},
}  # fmt: skip
Bet = dict
Rule = Callable[[list[Bet]], list[Bet]]


def number(text: str | None) -> float | None:
    """A price or a line from a season file, or None for a gap.

    Args:
        text: The cell.

    Returns:
        The number.
    """
    try:
        return float(text) if text and text.strip() else None
    except ValueError:
        return None


def price(text: str | None) -> float | None:
    """A decimal price from a season file, or None for a gap. A price is above 1.

    Args:
        text: The cell.

    Returns:
        The price.
    """
    value = number(text)
    return value if value is not None and value > 1 else None


def won(market: str, outcome: str, row: dict) -> bool:
    """Whether a bet on ``outcome`` won, on a line that can't push.

    Args:
        market: "ou" or "ah".
        outcome: One of the market's outcomes.
        row: The file's row, with the goals and, for "ah", the home side's line.

    Returns:
        True for a win.
    """
    home, away = int(row["FTHG"]), int(row["FTAG"])
    if market == "ou":
        return (home + away > 2.5) == (outcome == ">2.5")
    margin = home - away + float(row["AHh"])  # the home side's goals with its handicap
    return (margin > 0) == (outcome == "H")


def market_bets(market: str, row: dict) -> list[Bet]:
    """The bets on one match in one two-way market, each with its CLV and profit.

    Args:
        market: "ou" or "ah" (:data:`MARKETS`).
        row: The file's row.

    Returns:
        A bet for each outcome and taken price, or none when the match lacks a result, the
        close, or for "ah" a half line equal to the closing line.
    """
    spec = MARKETS[market]
    close = [price(row.get(spec["close"].format(o=o))) for o in spec["outcomes"]]
    if None in close or number(row.get("FTHG")) is None or number(row.get("FTAG")) is None:
        return []
    if market == "ah":
        line = number(row.get("AHh"))
        if line is None or line % 1 != 0.5 or line != number(row.get("AHCh")):
            return []
    q = fair(close)
    pre = [price(row.get(spec["PS"].format(o=o))) for o in spec["outcomes"]]
    q_pre = fair(pre) if None not in pre else [None, None]
    out = []
    for i, o in enumerate(spec["outcomes"]):
        win = won(market, o, row)
        for source in ("PS", "B365", "best"):
            taken = price(row.get(spec[source].format(o=o)))
            if taken:
                out.append({"source": source, "outcome": o, "odds": taken,
                            "clv": math.log(taken * q[i]), "profit": taken * win - 1,
                            "q_pre": q_pre[i], "ps_pre": pre[i]})  # fmt: skip
    return out


def reference_bets(match: dict) -> list[Bet]:
    """Home/draw/away bets, with Betfair's exchange close as the fair close.

    Args:
        match: A row of ``football.rows``.

    Returns:
        A bet for each outcome and taken price, or none when the match lacks Betfair's close
        or a result.
    """
    odds = match["odds"]
    close = [odds.get(f"BFE.closing.{o}") for o in OUTCOMES]
    if None in close or match.get("home_goals") is None:
        return []
    q = fair(close)  # the exchange's prices before commission, so its margin is small
    hg, ag = match["home_goals"], match["away_goals"]
    result = {"H": hg > ag, "D": hg == ag, "A": hg < ag}
    out = []
    for i, o in enumerate(OUTCOMES):
        listed = [v for k, v in odds.items() if k.endswith(f".pre.{o}")
                  and k.split(".")[0] not in NOT_BOOKMAKERS]  # fmt: skip
        taken = {"PS": odds.get(f"PS.pre.{o}"), "B365": odds.get(f"B365.pre.{o}"),
                 "best": max(listed) if listed else None}  # fmt: skip
        for source, price in taken.items():
            if price:
                out.append({"source": source, "outcome": o, "odds": price,
                            "clv": math.log(price * q[i]),
                            "profit": price * result[o] - 1})  # fmt: skip
    return out


def stale_bets(match: dict) -> list[Bet]:
    """Best-price home/draw/away bets against Pinnacle's close, with the gap to the second best.

    Args:
        match: A row of ``football.rows``.

    Returns:
        A bet for each outcome that has Pinnacle's close and two listed prices. The gap is
        ln(best / second best).
    """
    odds = match["odds"]
    close = [odds.get(f"PS.closing.{o}") for o in OUTCOMES]
    if None in close or match.get("home_goals") is None:
        return []
    q = fair(close)
    hg, ag = match["home_goals"], match["away_goals"]
    result = {"H": hg > ag, "D": hg == ag, "A": hg < ag}
    out = []
    for i, o in enumerate(OUTCOMES):
        listed = sorted((v for k, v in odds.items() if k.endswith(f".pre.{o}")
                         and k.split(".")[0] not in NOT_BOOKMAKERS), reverse=True)  # fmt: skip
        if len(listed) >= 2:
            best, second = listed[0], listed[1]
            out.append({"clv": math.log(best * q[i]), "profit": best * result[o] - 1,
                        "gap": math.log(best / second), "clv_second": math.log(second * q[i]),
                        "profit_second": second * result[o] - 1})  # fmt: skip
    return out


def table(bets: list[Bet], keys: tuple[str, ...]) -> dict[str, np.ndarray]:
    """The bets as columns.

    Args:
        bets: The bets.
        keys: The columns to keep.

    Returns:
        Each column as an array.
    """
    return {k: np.array([b[k] for b in bets]) for k in keys}


def rules(outcomes: tuple[str, ...], rng: np.random.Generator) -> dict[str, Rule]:
    """The betting rules of a two-way market, as in the main study.

    Args:
        outcomes: The market's two outcomes.
        rng: The random generator, for the random bettors.

    Returns:
        Each rule by its name. A name's first part is its kind.
    """
    out: dict[str, Rule] = {
        f"value_{m:.2f}": (lambda bs, m=m: [b for b in bs if b["source"] == "best"
                                             and b["q_pre"] and b["odds"] * b["q_pre"] > 1 + m])
        for m in (0.0, 0.02, 0.05, 0.10)}  # fmt: skip
    out["favourite_b365"] = lambda bs: [b for b in bs if b["source"] == "B365" and b["ps_pre"]
                                        and b["ps_pre"] < 1.6]  # fmt: skip
    for o in outcomes:
        out[f"side{o}_b365"] = lambda bs, o=o: [b for b in bs if b["source"] == "B365"
                                                and b["outcome"] == o]  # fmt: skip
    for k in range(RANDOM):
        out[f"random_{k:02d}"] = lambda bs: [b for b in bs if b["source"] == "B365"
                                             and rng.random() < 0.1]  # fmt: skip
    return out


def seasons(matches: list[tuple[str, str, list[Bet]]], every: dict[str, Rule]) -> dict:
    """Each rule's bets, summed by league and season, for the bettor test.

    Args:
        matches: Each match's division, season and bets.
        every: The rules (:func:`rules`).

    Returns:
        By (rule, division, season): the count of bets, the sum of CLV and of profit.
    """
    out: dict[tuple, dict] = {}
    for division, season, placed in matches:
        for name, rule in every.items():
            for b in rule(placed):
                cell = out.setdefault((name, division, season), {"n": 0, "clv": 0.0,
                                                                 "profit": 0.0})  # fmt: skip
                cell["n"] += 1
                cell["clv"] += b["clv"]
                cell["profit"] += b["profit"]
    return out


def bettors(cells: dict, least: int, rng: np.random.Generator, within: bool) -> dict:
    """The main study's bettor test, or no pairs when no rule has the bets in two seasons.

    Args:
        cells: The output of :func:`seasons`.
        least: The fewest bets a rule needs in each of the two seasons.
        rng: The random generator.
        within: Whether to take out each kind of rule's mean in each league first.

    Returns:
        The test's line (``clv_experiments.persistence``).
    """
    try:
        return persistence(cells, least, rng, within)
    except ValueError:  # no pair of seasons: the bootstrap has nothing to join
        return {"least_bets": least, "within_family": within, "pairs": 0}


def files(cache: Path) -> list[tuple[str, str, list[dict]]]:
    """Each season file's rows, with its division and season.

    Args:
        cache: The folder of ``<division>_<season>.csv`` files.

    Returns:
        The division, the season and the rows, in file order.
    """
    out = []
    for path in sorted(cache.glob("*_*.csv")):
        division, season = path.stem.split("_")
        text = path.read_text(encoding="utf-8", errors="replace")
        out.append((division, season, [r for r in csv.DictReader(text.splitlines())
                                       if (r.get("Date") or "").strip()]))  # fmt: skip
    return out


def market(name: str, cache: Path, rng: np.random.Generator) -> list[dict]:
    """The slope, the calibration and the bettor test of one two-way market.

    Args:
        name: "ou" or "ah".
        cache: The folder of season files.
        rng: The random generator.

    Returns:
        The market's lines.
    """
    matches, rows = [], []
    for division, season, lines in files(cache):
        for row in lines:
            placed = market_bets(name, row)
            when = _day(row["Date"]).isoformat()
            rows += [b | {"date": when} for b in placed]
            if placed:
                matches.append((division, season, placed))
    cols = table(rows, ("source", "clv", "profit", "date"))
    tag = {"experiment": "market", "market": name}
    out = [tag | {"part": "data", "matches": len(matches), "bets": len(rows)}]
    out += [tag | {"part": "slope", "source": s} | slope(cols, cols["source"] == s, rng)
            for s in ("PS", "B365", "best")]  # fmt: skip
    out += [line | tag | {"part": "calibration"} for line in calibration(cols, rng)]
    cells = seasons(matches, rules(MARKETS[name]["outcomes"], rng))
    out += [tag | {"part": "bettors"} | bettors(cells, least, rng, within)
            for within in (False, True) for least in (50, 200)]  # fmt: skip
    out += [line | tag | {"part": "rules"} for line in rule_totals(cells, rng)]
    return out


def reference(matches: list[dict], rng: np.random.Generator) -> list[dict]:
    """The slope and the calibration of home/draw/away bets against Betfair's close.

    The matches with Betfair's close are scored against Pinnacle's close too, so that the two
    closes are compared on the same bets.

    Args:
        matches: The rows of ``football.rows``.
        rng: The random generator.

    Returns:
        The lines.
    """
    found = [m for m in matches if reference_bets(m)]
    out = []
    for close, read in (("BFE", reference_bets), ("PS", bets)):  # the same matches, each close
        rows = [b | {"date": m["date"]} for m in found for b in read(m)]
        cols = table(rows, ("source", "clv", "profit", "date"))
        tag = {"experiment": "reference", "close": close}
        out += [tag | {"part": "data", "matches": len(found), "bets": len(rows)}]
        out += [tag | {"part": "slope", "source": s} | slope(cols, cols["source"] == s, rng)
                for s in ("PS", "B365", "best")]  # fmt: skip
        out += [line | tag | {"part": "calibration"} for line in calibration(cols, rng)]
    return out


def stale(matches: list[dict], rng: np.random.Generator) -> list[dict]:
    """The shortfall at large CLV, by the gap between the best price and the second best.

    Args:
        matches: The rows of ``football.rows``.
        rng: The random generator.

    Returns:
        A line for each bin of the gap, and one for the second-best price in place of the
        best.
    """
    rows = [b | {"date": m["date"]} for m in matches for b in stale_bets(m)]
    cols = table(rows, ("clv", "profit", "gap", "clv_second", "profit_second", "date"))
    large = cols["clv"] > LARGE
    out = []
    for low, high in zip(GAPS[:-1], GAPS[1:], strict=True):
        inside = large & (cols["gap"] >= low) & (cols["gap"] < high)
        out.append(_shortfall(cols["clv"], cols["profit"], cols["date"], inside, rng)
                   | {"gap": [low, None if math.isinf(high) else high]})  # fmt: skip
    second = cols["clv_second"] > LARGE
    out.append(_shortfall(cols["clv_second"], cols["profit_second"], cols["date"], second, rng)
               | {"gap": None, "price": "second"})  # fmt: skip
    return [{"experiment": "stale", "price": "best"} | line for line in out]


def _shortfall(clv: np.ndarray, profit: np.ndarray, date: np.ndarray, mask: np.ndarray,
               rng: np.random.Generator) -> dict:  # fmt: skip
    """The return that CLV implies, the realised return and their gap, for some bets.

    Args:
        clv: Each bet's CLV.
        profit: Each bet's profit.
        date: Each bet's match date, for the intervals.
        mask: The bets.
        rng: The random generator.

    Returns:
        The bets, the mean CLV, the expected and realised returns, and the realised return's
        interval.
    """
    expected = float(np.mean(np.exp(clv[mask]) - 1))
    realised = float(profit[mask].mean())
    return {"bets": int(mask.sum()), "clv": round(float(clv[mask].mean()), 4),
            "expected": round(expected, 4), "realised": round(realised, 4),
            "ci": _boot_mean(profit[mask], date[mask], rng),
            "shortfall": round(expected - realised, 4)}  # fmt: skip


def null(seasons: int, rng: np.random.Generator, repeats: int = NULL_REPEATS) -> dict:
    """The within-kind bettor test on pure noise, with ``seasons`` seasons in each league.

    ``persistence`` takes out each kind's mean in each league over all its seasons, next
    season's included. So the test leans below 0 even when nothing predicts anything. This
    measures how far, for the design of the main study (13 seasons) and of the follow-up (6).

    Args:
        seasons: The seasons in each league.
        rng: The random generator.
        repeats: The noise data sets.

    Returns:
        The mean correlations, of CLV and of return, with next season's return.
    """
    found = []
    for _ in range(repeats):
        cells = {(f"{kind}_{k}", f"L{league}", f"{12 + s:02d}{13 + s:02d}"):
                 {"n": 100, "clv": rng.normal(), "profit": rng.normal()}
                 for league in range(22) for kind in ("value", "side", "favourite")
                 for k in range(2) for s in range(seasons)}  # fmt: skip
        line = persistence(cells, 50, rng, True)
        found.append((line["rho_clv"], line["rho_return"]))
    clv, ret = np.mean(found, axis=0)
    return {"experiment": "null", "seasons": seasons, "repeats": repeats,
            "rho_clv": round(float(clv), 3), "rho_return": round(float(ret), 3)}  # fmt: skip


def merge(old: list[dict], new: list[dict]) -> list[dict]:
    """The main study's lines, then this module's new ones.

    Args:
        old: The lines already in the results.
        new: This run's lines.

    Returns:
        The lines to write.
    """
    return [line for line in old if line["experiment"] not in EXPERIMENTS] + new


def main() -> None:  # pragma: no cover (it reads the private cache of season files)
    """Run the three parts on the cached files and add their lines to the results."""
    cache = Path(sys.argv[1])
    rng = np.random.default_rng(SEED)
    matches = load(cache)
    lines = market("ou", cache, rng) + market("ah", cache, rng)
    lines += reference(matches, rng) + stale(matches, rng)
    lines += [null(seasons, rng) for seasons in (6, 13)]
    old = [json.loads(line) for line in OUT.read_text().splitlines()]
    OUT.write_text("".join(json.dumps(line) + "\n" for line in merge(old, lines)))


if __name__ == "__main__":  # pragma: no cover
    main()
