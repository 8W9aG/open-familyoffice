"""Closing line value in a second sport: NFL games (#913), after the football study (#33).

The football study (``clv_experiments``) found that a bet's closing line value (CLV) predicts
its profit one for one. This script asks the same of NFL games, from aussportsbetting.com's
``nfl.xlsx``. The file gives each game's opening and closing odds in three markets: the money
line, the line (a points handicap) and the total. It names one bookmaker at a time: Pinnacle
to February 2018, bet365 from September 2018 to February 2025, and betr from September 2025.

A bet takes a side's opening price. Its CLV is ln(open × q), where q is that side's chance in
the same bookmaker's closing odds with the margin removed. A line or total bet counts only on a
half point, which can't push. Its points must also be the same at open and at close. A
money-line bet on a tied game is void, so tied games are left out of that market.

The file stays out of the repo. Only derived results go into
``papers/closing-line-value-nfl/results.jsonl``. Run it with
``uv run --with openpyxl==3.1.5 python scripts/clv_nfl.py <nfl.xlsx>``.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Callable, Iterable, Sequence
from datetime import date, datetime
from pathlib import Path

import numpy as np
from clv_experiments import BIN_EDGES, BOOTSTRAP, _boot_mean, _spearman, fair, shin, slope

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "closing-line-value-nfl" / "results.jsonl"
SEED = 913  # the seed of the random bettors and the intervals, the issue's number
RANDOM_BETTORS = 20  # random bettors per season
LEAST_IN_BIN = 100  # the fewest bets a calibration bin needs
NULL_REPEATS = 100  # the noise data sets of the within-rule null
# Each market's two sides: the price columns' stem, and the points columns' stem or None.
MARKETS = {
    "moneyline": (("Home Odds", "Away Odds"), None),
    "line": (("Home Line Odds", "Away Line Odds"), ("Home Line", "Away Line")),
    "total": (("Total Score Over", "Total Score Under"), ("Total Score", "Total Score")),
}
SIDES = {"moneyline": ("home", "away"), "line": ("home", "away"), "total": ("over", "under")}
# The bookmaker whose odds the file gives, by the first day of its period (the file's notes)
BOOKS = ((date(2025, 3, 1), "betr"), (date(2018, 3, 1), "bet365"), (date.min, "pinnacle"))


def games(rows: Iterable[Sequence]) -> list[dict]:
    """The games of the file's Data sheet, each as a dict of its columns.

    Args:
        rows: The sheet's rows, the header first.

    Returns:
        One dict per game with a date and both scores, in the file's order.
    """
    it = iter(rows)
    head = [str(h) for h in next(it)]
    out = []
    for row in it:
        game = dict(zip(head, row, strict=False))
        scored = game.get("Home Score") is not None and game.get("Away Score") is not None
        if isinstance(game.get("Date"), datetime) and scored:
            game["Date"] = game["Date"].date()
            out.append(game)
    return out


def season(day: date) -> int:
    """The NFL season a game belongs to: its year, or the year before for January to July.

    Args:
        day: The game's date.

    Returns:
        The season's first year.
    """
    return day.year if day.month >= 8 else day.year - 1


def book(day: date) -> str:
    """The bookmaker whose odds the file gives for a game's date.

    Args:
        day: The game's date.

    Returns:
        "pinnacle", "bet365" or "betr".
    """
    return next(name for first, name in BOOKS if day >= first)


def _won(market: str, game: dict, points: float | None) -> tuple[bool, bool] | None:
    """Whether each side of a market won, or None when the bet is void.

    Args:
        market: The market's name.
        game: The game.
        points: The home side's handicap, or the total, for a line or total bet.

    Returns:
        The first side's and the second side's results.
    """
    home, away = game["Home Score"], game["Away Score"]
    if market == "moneyline":
        return None if home == away else (home > away, away > home)
    if market == "line":
        return home + points > away, home + points < away  # a half point can't push
    return home + away > points, home + away < points


def _points(market: str, game: dict) -> float | None | bool:
    """The points of a line or total bet that didn't move, or False when it can't count.

    Args:
        market: The market's name.
        game: The game.

    Returns:
        The points, None for the money line, or False for a move or a whole number.
    """
    stems = MARKETS[market][1]
    if stems is None:
        return None
    opened, closed = game.get(f"{stems[0]} Open"), game.get(f"{stems[0]} Close")
    if opened is None or opened != closed or float(opened) % 1 != 0.5:
        return False
    return float(opened)


def bets(game: dict, method: str = "fair") -> list[dict]:
    """The bets on one game: each side of each market at its opening price.

    Args:
        game: A game of :func:`games`.
        method: "fair" or "shin", the way the margin leaves the closing odds.

    Returns:
        One dict per side whose market has both sides' opening and closing prices, and
        points that count (:func:`_points`).
    """
    out = []
    for market, (stems, _) in MARKETS.items():
        opened = [game.get(f"{s} Open") for s in stems]
        closed = [game.get(f"{s} Close") for s in stems]
        points = _points(market, game)
        if None in opened or None in closed or points is False:
            continue
        won = _won(market, game, points)
        if won is None:
            continue
        q = (shin if method == "shin" else fair)([float(c) for c in closed])
        for i, side in enumerate(SIDES[market]):
            price = float(opened[i])
            out.append({"market": market, "side": side, "odds": price,
                        "other": float(opened[1 - i]), "clv": math.log(price * q[i]),
                        "profit": price * won[i] - 1, "date": game["Date"].isoformat(),
                        "season": season(game["Date"]), "book": book(game["Date"])})  # fmt: skip
    return out


def _side(market: str, side: str, test: Callable[[dict], bool] = lambda _b: True) -> Callable:
    """A rule that backs one side of one market when ``test`` passes.

    Args:
        market: The market.
        side: The side.
        test: Whether a bet on that side is one the rule backs.

    Returns:
        The rule: it takes a game's bets and returns the ones it places.
    """
    return lambda bs: [b for b in bs if b["market"] == market and b["side"] == side and test(b)]


def rules(rng: np.random.Generator) -> dict[str, Callable]:
    """The betting rules, each fixed before the data were read, and the random bettors.

    Args:
        rng: The random generator, for the random bettors.

    Returns:
        Each rule by its name.
    """

    def money(test: Callable[[dict], bool]) -> Callable:
        """A rule that backs each money-line side that passes ``test``.

        Args:
            test: Whether a money-line bet is one the rule backs.

        Returns:
            The rule.
        """
        return lambda bs: [b for b in bs if b["market"] == "moneyline" and test(b)]

    out = {"favourite": money(lambda b: b["odds"] < b["other"]),
           "underdog": money(lambda b: b["odds"] > b["other"]),
           "longshot": money(lambda b: b["odds"] > 3.0),
           "home": _side("moneyline", "home"), "away": _side("moneyline", "away"),
           "home-underdog": _side("moneyline", "home", lambda b: b["odds"] > b["other"]),
           "away-favourite": _side("moneyline", "away", lambda b: b["odds"] < b["other"]),
           "line-home": _side("line", "home"), "line-away": _side("line", "away"),
           "over": _side("total", "over"), "under": _side("total", "under")}  # fmt: skip

    def random_bettor(bs: list[dict]) -> list[dict]:
        """A tenth of the money-line bets, at random.

        Args:
            bs: A game's bets.

        Returns:
            The bets placed.
        """
        return [b for b in bs if b["market"] == "moneyline" and rng.random() < 0.1]

    return out | {f"random_{k:02d}": random_bettor for k in range(RANDOM_BETTORS)}


def cells(all_bets: list[list[dict]], every: dict[str, Callable]) -> dict[tuple, dict]:
    """Each rule's bets, summed by season, keyed as ``clv_experiments.rule_totals`` reads them.

    Args:
        all_bets: Each game's bets.
        every: The rules.

    Returns:
        By (rule, "NFL", season): the count of bets, and the sums of CLV and of profit.
    """
    out: dict[tuple, dict] = {}
    for placed in all_bets:
        for name, rule in every.items():
            for b in rule(placed):
                cell = out.setdefault((name, "NFL", b["season"]), {"n": 0, "clv": 0.0,
                                                                   "profit": 0.0})  # fmt: skip
                cell["n"] += 1
                cell["clv"] += b["clv"]
                cell["profit"] += b["profit"]
    return out


def persistence(table: dict[tuple, dict], least: int, rng: np.random.Generator,
                within: bool = False) -> dict:  # fmt: skip
    """Whether a rule's CLV or return in one season ranks its return in the next.

    There is one league, so the interval resamples seasons, not leagues as the football study
    did. The random bettors are left out, as there.

    Args:
        table: The output of :func:`cells`.
        least: The fewest bets a rule needs in each of the two seasons.
        rng: The random generator, for the intervals.
        within: Whether to take out each rule's own mean first, so that only a rule's good
            and bad seasons are compared.

    Returns:
        Rank correlations of next season's return with this season's CLV and return, with
        intervals over seasons. Only the count of pairs when there are under 2.
    """
    rows = [(c["clv"] / c["n"], c["profit"] / c["n"], nxt["profit"] / nxt["n"], rule, year)
            for (rule, _, year), c in table.items()
            if not rule.startswith("random") and c["n"] >= least
            and (nxt := table.get((rule, "NFL", year + 1))) and nxt["n"] >= least]  # fmt: skip
    head = {"experiment": "bettors", "least_bets": least, "within_rule": within,
            "pairs": len(rows)}  # fmt: skip
    if len(rows) < 2:  # no correlation to measure
        return head
    clv, roi, ahead = (np.array([r[k] for r in rows]) for k in range(3))
    names, years = np.array([r[3] for r in rows]), np.array([r[4] for r in rows])
    if within:
        for name in set(names):
            for a in (clv, roi, ahead):
                a[names == name] -= a[names == name].mean()
    seasons = sorted(set(years))
    index = {y: np.flatnonzero(years == y) for y in seasons}
    boots = [np.concatenate([index[seasons[k]] for k in rng.integers(0, len(seasons),
             len(seasons))]) for _ in range(BOOTSTRAP)]  # fmt: skip

    def ci(a: np.ndarray) -> list[float]:
        """A 95% interval for the rank correlation of ``a`` with next season's return.

        Args:
            a: This season's measure, one value per pair.

        Returns:
            The low and high ends.
        """
        return [round(float(np.quantile([_spearman(a[i], ahead[i]) for i in boots], q)), 3)
                for q in (0.025, 0.975)]  # fmt: skip

    return head | {"seasons": len(seasons),
            "rho_clv": round(_spearman(clv, ahead), 3), "rho_clv_ci": ci(clv),
            "rho_return": round(_spearman(roi, ahead), 3), "rho_return_ci": ci(roi)}  # fmt: skip


def within_null(table: dict[tuple, dict], least: int, rng: np.random.Generator,
                repeats: int = NULL_REPEATS) -> dict:  # fmt: skip
    """The within-rule correlation of return with next season's return when neither predicts.

    Take out each rule's mean over a few seasons. Then a season's return and the next
    season's return correlate below 0, even when they are independent. This measures that
    bias, with the data's own rules, seasons and counts.

    Args:
        table: The output of :func:`cells`.
        least: The fewest bets a rule needs in each of the two seasons.
        rng: The random generator.
        repeats: The noise data sets.

    Returns:
        The mean and the 2.5% and 97.5% quantiles of the within-rule correlation, or only
        the count of repeats when too few pairs give one.
    """
    rhos = []
    for _ in range(repeats):
        noisy = {key: dict(c, profit=c["n"] * rng.normal()) for key, c in table.items()}
        found = persistence(noisy, least, rng, within=True)
        if "rho_return" in found:  # fewer than 2 pairs have no correlation
            rhos.append(found["rho_return"])
    head = {"experiment": "within-null", "least_bets": least, "repeats": len(rhos)}
    if not rhos:
        return head
    ends = np.quantile(rhos, [0.025, 0.975])
    return head | {"rho_return": round(float(np.mean(rhos)), 3),
                   "rho_return_range": [round(float(v), 3) for v in ends]}  # fmt: skip


def table_of(rows: list[dict]) -> dict[str, np.ndarray]:
    """The bets as columns.

    Args:
        rows: The bets.

    Returns:
        Each field of a bet as an array.
    """
    keys = ("market", "side", "clv", "profit", "date", "season", "book")
    return {k: np.array([r[k] for r in rows]) for k in keys}


def calibration(table: dict[str, np.ndarray], rng: np.random.Generator) -> list[dict]:
    """Realised profit against the profit the closing line expects, by market and bin of CLV.

    Args:
        table: The bets as columns (:func:`table_of`).
        rng: The random generator, for the intervals.

    Returns:
        One line per market and bin with at least :data:`LEAST_IN_BIN` bets.
    """
    out = []
    edges = (-np.inf, *BIN_EDGES, np.inf)
    for market in MARKETS:
        mask = table["market"] == market
        clv, profit, day = table["clv"][mask], table["profit"][mask], table["date"][mask]
        for low, high in zip(edges[:-1], edges[1:], strict=True):
            inside = (clv >= low) & (clv < high)
            if inside.sum() < LEAST_IN_BIN:
                continue
            out.append({"experiment": "calibration", "market": market,
                        "bin": [None if math.isinf(low) else low,
                                None if math.isinf(high) else high],
                        "bets": int(inside.sum()),
                        "expected": round(float(np.mean(np.exp(clv[inside]) - 1)), 4),
                        "realised": round(float(profit[inside].mean()), 4),
                        "ci": _boot_mean(profit[inside], day[inside], rng)})  # fmt: skip
    return out


def noise(table: dict[str, np.ndarray]) -> list[dict]:
    """How noisy each measure is, per bet, in each market, as the football study measured it.

    Args:
        table: The bets as columns.

    Returns:
        One line per market: the standard deviations, and the bets profit needs for each
        bet that CLV needs, at the same precision.
    """
    out = []
    for market in MARKETS:
        mask = table["market"] == market
        sd_clv, sd_profit = float(table["clv"][mask].std()), float(table["profit"][mask].std())
        out.append({"experiment": "noise", "market": market, "bets": int(mask.sum()),
                    "sd_clv": round(sd_clv, 4), "sd_profit": round(sd_profit, 4),
                    "ratio_squared": round((sd_profit / sd_clv) ** 2, 1)})  # fmt: skip
    return out


def slopes(table: dict[str, np.ndarray], shin_table: dict[str, np.ndarray],
           rng: np.random.Generator) -> list[dict]:  # fmt: skip
    """Each market's slope of profit on e^CLV − 1, overall, by bookmaker and by season.

    Args:
        table: The bets as columns, with the margin removed in proportion.
        shin_table: The same bets, with the margin removed by Shin's method.
        rng: The random generator, for the intervals.

    Returns:
        One line per market and subset.
    """
    out = []
    for market in MARKETS:
        mask = table["market"] == market
        subsets = [("all", mask)] + [(name, mask & (table["book"] == name))
                                     for _, name in reversed(BOOKS)]  # fmt: skip
        if market == "moneyline":
            subsets += [(str(y), mask & (table["season"] == y))
                        for y in sorted(set(table["season"][mask]))]  # fmt: skip
        for subset, sub in subsets:
            if sub.sum() >= LEAST_IN_BIN:
                out.append({"experiment": "slope", "market": market, "subset": subset}
                           | slope(table, sub, rng))  # fmt: skip
        out.append({"experiment": "slope", "market": market, "subset": "shin"}
                   | slope(shin_table, shin_table["market"] == market, rng))  # fmt: skip
    return out


def run(found: list[dict]) -> list[dict]:
    """Every experiment on the games, as the lines of the results file.

    Args:
        found: The games (:func:`games`).

    Returns:
        The lines: the data's counts, then calibration, slopes, noise and the bettor test.
    """
    from clv_experiments import rule_totals

    rng = np.random.default_rng(SEED)
    each = [bets(g) for g in found]
    rows = [b for placed in each for b in placed]
    table = table_of(rows)
    shin_table = table_of([b for g in found for b in bets(g, "shin")])
    lines = [{"experiment": "data", "games": len(found), "bets": len(rows),
              "games_with_bets": sum(1 for placed in each if placed),
              "seasons": sorted({int(s) for s in table["season"]}),
              "markets": {m: int((table["market"] == m).sum()) for m in MARKETS},
              "books": {b: int((table["book"] == b).sum()) for _, b in BOOKS}}]  # fmt: skip
    lines += calibration(table, rng)
    lines += slopes(table, shin_table, rng)
    lines += noise(table)
    seasons = cells(each, rules(rng))
    lines += [persistence(seasons, least, rng, within)
              for within in (False, True) for least in (30, 100)]  # fmt: skip
    lines += [within_null(seasons, least, rng) for least in (30, 100)]
    lines += rule_totals(seasons, rng)
    return lines


def main() -> None:
    """Read the file named on the command line, run every experiment, and write the results."""
    import openpyxl  # only this command reads Excel: ``uv run --with openpyxl``

    sheet = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)["Data"]
    lines = run(games(sheet.iter_rows(values_only=True)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(line) + "\n" for line in lines))


if __name__ == "__main__":
    main()
