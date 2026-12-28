"""Compute the recorded results for the paper on election forecasts and markets (#4622).

It asks whether a transparent model beats Kalshi's prices for the 2026 Senate and governor
races, and how many cycles could tell. The model is in the style of Nate Silver's. The inputs
are in the local cache that ``scripts/election_forecast_data.py`` describes, and ``--pull``
reads what is missing. It writes ``papers/election-forecasts-against-markets/results.jsonl``:

    uv run python scripts/election_forecast_study.py [--pull]
    uv run python scripts/paper_figures.py election-forecasts-against-markets
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))

import election_forecast_data as data  # noqa: E402
import election_forecast_model as em  # noqa: E402

from open_familyoffice.fees.rules import kalshi  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "election-forecasts-against-markets" / "results.jsonl"
LEADS = (1, 7, 30)  # days before election day
PRIMARY = 1
CLOSE = (0.10, 0.90)  # a race is close when the market's chance is between these
GAP = 0.05  # dollars: the least gap between the model and the ask that the rule trades
LOT = 100  # contracts an order, so that the fee's rounding to a cent is small
DRAWS = 20_000
SEED = 4622
# How far the truth lies from the price towards the model, in the power study. The forecaster
# there states the truth, so its edge is the largest that the gap allows.
SHARES = (0.25, 0.5, 1.0)
POWER, SIZE = 0.80, 0.05
WORKERS = 6
CLIP = 0.001


def slope(chances: Sequence[float], won: Sequence[int]) -> float:
    """The calibration slope: 1 is calibrated, and above 1 is underconfident.

    It is the b of a logistic fit of the result on b × logit(chance), with no intercept.

    Args:
        chances: The chances.
        won: The results.
    """
    x, y = logit(np.clip(chances, CLIP, 1 - CLIP)), np.array(won)
    found = minimize(lambda b: float(np.logaddexp(0, np.where(y == 1, -1, 1) * b[0] * x).sum()),
                     [1.0], method="Nelder-Mead")  # fmt: skip
    return float(found.x[0])


def archive(
    rows: Sequence[Mapping[str, str]], lead: int
) -> dict[tuple[int, str, str], tuple[float, int]]:
    """FiveThirtyEight's chance that a Republican wins each race, and whether one did.

    A cycle's main version is used: "deluxe" from 2018, "polls-plus" in 2016, else the only one.
    A race with two Republicans adds their chances.

    Args:
        rows: The rows of an archived forecast file.
        lead: The days before the election. The newest forecast by then is read.
    """
    found: dict[tuple[int, str, str], dict[str, list[tuple[float, int]]]] = {}
    for row in rows:
        if row["party"] != "R" or row["forecast_type"] not in ("", "deluxe", "polls-plus"):
            continue
        ends = datetime.fromisoformat(row["election_date"])
        if (ends - datetime.fromisoformat(row["forecast_date"])).days < lead:
            continue
        office = "senate" if row["office"] == "Senate" else "governor"
        state = data.STATES.get(row["state"].replace(" ", "_"), row["state"])
        special = "-S" if row["special"] in ("1", "true") else ""
        days = found.setdefault((int(row["year"]), office, state + special), {})
        days.setdefault(row["forecast_date"], []).append(
            (float(row["probwin"]), int(row["probwin_outcome"]))
        )
    newest = {k: days[max(days)] for k, days in found.items()}
    return {k: (min(1.0, sum(p for p, _ in v)), max(w for _, w in v)) for k, v in newest.items()}


def left_out(job: tuple[int, int]) -> list[dict[str, Any]]:  # pragma: no cover (local cache)
    """The model's forecasts of one past cycle, fitted on the other cycles.

    Args:
        job: The lead in days, and the cycle.
    """
    lead, cycle = job
    races = em.past_races(data.rows("raw_polls.csv"), lead)
    fit = em.train([r for r in races if r.cycle != cycle])
    return [{"lead": lead, "cycle": cycle, "office": r.office, "state": r.state,
             "model": em.chance(fit, r), "won": r.won,
             "error": em.forecast(fit, r)[0] - float(r.actual or 0)}
            for r in races if r.cycle == cycle]  # fmt: skip


def quote(candles: Sequence[Mapping[str, Any]], at: datetime) -> tuple[float, float] | None:
    """A market's bid and ask at the end of the last hour that had both by ``at``.

    Args:
        candles: The hourly candles, in time order.
        at: The decision time.

    Returns:
        The bid and the ask in dollars, or None when no hour had both.
    """
    for candle in reversed(candles):
        if candle["end_period_ts"] > at.timestamp():
            continue
        bid, ask = ((candle.get(s) or {}) for s in ("yes_bid", "yes_ask"))
        low, high = (q.get("close_dollars", q.get("close")) for q in (bid, ask))
        if low is not None and high is not None and 0 < float(low) < float(high) < 1:
            return float(low), float(high)
    return None


def bought(row: Mapping[str, Any], gap: float = GAP) -> dict[str, Any] | None:
    """The rule's trade on one race, held to settlement, or None when the gap is too small.

    It buys the Republican's "yes" at the ask, or its "no" at one less the bid.

    Args:
        row: The race, with ``bid``, ``ask``, ``model`` and ``won``.
        gap: The least gap between the model's chance and the price, in dollars.
    """
    sides = ((row["model"] - row["ask"], row["ask"], row["won"]),
             (row["bid"] - row["model"], 1 - row["bid"], 1 - row["won"]))  # fmt: skip
    edge, price, paid = max(sides)
    if edge < gap:
        return None
    cost = price + kalshi(price, LOT, maker=False) / LOT
    return {"cost": cost, "paid": paid, "yes": int(sides[0][0] == edge)}


def shared_wins(chances: np.ndarray, rho: float, rng: np.random.Generator, draws: int = DRAWS
                ) -> np.ndarray:  # fmt: skip
    """Simulated results of a cycle whose races share one national error.

    Args:
        chances: Each race's true chance.
        rho: The part of a race's error variance that every race shares.
        rng: The random generator.
        draws: The cycles to draw.

    Returns:
        A row a cycle and a column a race, 1 where the Republican won.
    """
    nation = rng.standard_normal((draws, 1))
    own = rng.standard_normal((draws, len(chances)))
    z = math.sqrt(rho) * nation + math.sqrt(1 - rho) * own
    return (z < norm.ppf(np.clip(chances, CLIP, 1 - CLIP))).astype(float)


def gaps(model: np.ndarray, market: np.ndarray, won: np.ndarray) -> np.ndarray:
    """The mean Brier score of the model less the market's, for each simulated cycle.

    Args:
        model: The model's chances.
        market: The market's chances.
        won: The results, a row a cycle.
    """
    return ((model - won) ** 2 - (market - won) ** 2).mean(axis=1)


def cycles_needed(mean: float, sd: float, null: float = 0.0, null_sd: float | None = None) -> float:
    """The cycles that a one-sided z-test needs to tell a cycle's mean from a null's.

    Args:
        mean: The expected value a cycle, below the null's when the forecaster has an edge.
        sd: Its standard deviation over cycles.
        null: The expected value when the null hypothesis holds.
        null_sd: The standard deviation then, or None when it is the same.
    """
    if mean >= null:
        return math.inf
    wide = norm.ppf(1 - SIZE) * (sd if null_sd is None else null_sd)
    return float(((wide + norm.ppf(POWER) * sd) / (null - mean)) ** 2)


def compare(rows: Sequence[Mapping[str, Any]], rho: float) -> dict[str, Any]:
    """The model against the market on one set of races, with two sampling distributions.

    One interval resamples states, so it holds the national error fixed at what happened. The
    other two simulate cycles in which the market, or the model, states the true chances.

    Args:
        rows: The races.
        rho: The shared part of the error variance.
    """
    rng = np.random.default_rng(SEED)
    model, market = (np.array([r[k] for r in rows]) for k in ("model", "market"))
    won = np.array([r["won"] for r in rows], dtype=float)
    seen = (model - won) ** 2 - (market - won) ** 2
    states = sorted({r["state"] for r in rows})
    places = np.array([states.index(r["state"]) for r in rows])
    total, count = np.bincount(places, weights=seen), np.bincount(places)
    picks = rng.integers(0, len(states), (DRAWS, len(states)))
    boot = total[picks].sum(axis=1) / count[picks].sum(axis=1)
    gap = float(seen.mean())
    out: dict[str, Any] = {
        "n": len(rows), "states": len(states), "gap": gap,
        "low": float(np.quantile(boot, 0.025)), "high": float(np.quantile(boot, 0.975)),
        **{f"{name}_{k}": v for name, p in (("model", model), ("market", market))
           for k, v in em.scores(list(p), [int(w) for w in won]).items() if k != "n"},
        "expected": {name: float(p.sum()) for name, p in (("model", model), ("market", market))},
        "wins": int(won.sum()),
        "slope": {name: slope(list(p), [int(w) for w in won])
                  for name, p in (("model", model), ("market", market))}}  # fmt: skip
    for name, truth in (("market", market), ("model", model)):
        sim = gaps(model, market, shared_wins(truth, rho, rng))
        out[f"if_{name}"] = {"mean": float(sim.mean()), "sd": float(sim.std()),
                             "below": float((sim <= gap).mean()),
                             "low": float(np.quantile(sim, 0.025)),
                             "high": float(np.quantile(sim, 0.975))}  # fmt: skip
    return out


def traded(rows: Sequence[Mapping[str, Any]], rho: float) -> dict[str, Any]:
    """The rule's return on the money it stakes, and what the market's own chances give.

    Args:
        rows: The races.
        rho: The shared part of the error variance.
    """
    trades = [(r, t) for r in rows if (t := bought(r))]
    if not trades:
        return {"trades": 0}
    cost = np.array([t["cost"] for _, t in trades])
    paid = np.array([t["paid"] for _, t in trades], dtype=float)
    yes = np.array([t["yes"] for _, t in trades])
    rng = np.random.default_rng(SEED)
    won = shared_wins(np.array([r["market"] for r, _ in trades]), rho, rng)
    sim = (np.where(yes == 1, won, 1 - won).sum(axis=1) - cost.sum()) / cost.sum()
    got = float((paid.sum() - cost.sum()) / cost.sum())
    return {"trades": len(trades), "yes": int(yes.sum()), "won": int(paid.sum()),
            "cost": float(cost.sum()), "return": got,
            "if_market": {"mean": float(sim.mean()), "sd": float(sim.std()),
                          "above": float((sim >= got).mean())}}  # fmt: skip


def bins(chances: Sequence[float], won: Sequence[int]) -> list[dict[str, float]]:
    """The calibration table: the races, the mean chance and the share won in each band.

    Args:
        chances: The chances.
        won: The results.
    """
    p, y = np.array(chances), np.array(won, dtype=float)
    edges = (0.0, 0.05, 0.2, 0.4, 0.6, 0.8, 0.95, 1.0)
    out = []
    for low, high in zip(edges, edges[1:], strict=False):
        held = (p >= low) & ((p < high) | (high == 1.0))
        if held.any():
            out.append({"low": low, "high": high, "n": int(held.sum()),
                        "chance": float(p[held].mean()), "won": float(y[held].mean())})  # fmt: skip
    return out


def rounded(value: Any) -> Any:
    """A result with each number at 5 decimal places.

    Args:
        value: A number, or a list or mapping of them.
    """
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return round(value, 5) if isinstance(value, float) else value


def live(lead: int, fit: em.Fit) -> list[dict[str, Any]]:  # pragma: no cover (local cache)
    """The 2026 races at one lead, with the model's chance and Kalshi's quote.

    Args:
        lead: The days before election day.
        fit: The model, fitted on cycles before 2026.
    """
    at = data.ELECTION - timedelta(days=lead)
    clock = at.replace(tzinfo=None)
    lean = data.lean_2024(json.loads((data.CACHE / "president-2024.json").read_text()))
    polls = {o: em.live_polls(data.rows(f"nyt-{o}.csv"), clock) for o in ("senate", "governor")}
    national = em.average(em.live_polls(data.rows("nyt-house.csv"), clock)["US"])[0]
    markets = data.races(json.loads((data.CACHE / "markets.json").read_text()))
    out = []
    for (office, state), record in sorted(markets.items()):
        candles = json.loads((data.CACHE / "candles" / f"{record['ticker']}.json").read_text())
        held = quote(candles, at)
        own = polls[office].get(state)
        row = {"lead": lead, "office": office, "state": state,
               "won": int(record["result"] == "yes"), "polls": len(own or ())}  # fmt: skip
        if held is None or not own:
            out.append(row | {"kept": False, "quoted": held is not None})
            continue
        mean, count = em.average(own)
        race = em.Race(2026, office, state, count, mean, lean[state], national, None, row["won"])
        out.append(row | {"kept": True, "average": mean, "effective": count,
                          "margin": em.forecast(fit, race)[0], "model": em.chance(fit, race),
                          "bid": held[0], "ask": held[1], "market": sum(held) / 2})  # fmt: skip
    return out


def house(lead: int) -> list[dict[str, Any]]:  # pragma: no cover (local cache)
    """Kalshi's chance for the Republican in each quoted House race of 2026.

    Args:
        lead: The days before election day.
    """
    out = []
    for record in json.loads((data.CACHE / "markets.json").read_text()):
        name = record["ticker"]
        if not (data.settled(record) and name.startswith("KXHOUSERACE-") and name.endswith("-R")):
            continue
        candles = json.loads((data.CACHE / "candles" / f"{name}.json").read_text())
        held = quote(candles, data.ELECTION - timedelta(days=lead))
        if held:
            out.append({"market": sum(held) / 2, "spread": held[1] - held[0],
                        "won": int(record["result"] == "yes")})  # fmt: skip
    return out


def history(
    mine: Sequence[Mapping[str, Any]], silver: Mapping[tuple[int, str, str], tuple[float, int]]
) -> list[dict[str, Any]]:
    """The scores of the left-out forecasts at one lead, beside FiveThirtyEight's.

    Args:
        mine: The model's forecasts of past races.
        silver: FiveThirtyEight's chances and the winners, from :func:`archive`.

    Returns:
        One row for the model on every race, then one a cycle and one over all cycles for the
        races that both forecast.

    Raises:
        ValueError: The two files disagree on who won a race.
    """
    chances, won = [r["model"] for r in mine], [r["won"] for r in mine]
    out = [{"kind": "left-out", "slope": slope(chances, won), **em.scores(chances, won)}]
    by: dict[int | str, list[tuple[float, float, int]]] = defaultdict(list)
    for r in mine:
        key = (r["cycle"], r["office"], r["state"])
        if key not in silver:
            continue
        chance, result = silver[key]
        if result != r["won"]:
            raise ValueError(f"the two files disagree on who won {key}")
        for group in (r["cycle"], "all"):
            by[group].append((chance, r["model"], result))
    for cycle, rows in by.items():
        theirs, ours, results = (list(c) for c in zip(*rows, strict=True))
        out.append({"kind": "silver", "cycle": cycle, "n": len(rows),
                    "silver": em.scores(theirs, results), "model": em.scores(ours, results),
                    "slope": slope(theirs, results) if cycle == "all" else None})  # fmt: skip
    return out


def profits(
    rows: Sequence[Mapping[str, Any]], truth: np.ndarray, won: np.ndarray
) -> tuple[int, np.ndarray]:
    """The rule's trades and its profit in each simulated cycle, when it knows the truth.

    Args:
        rows: The races, with their quotes.
        truth: Each race's true chance, which the rule reads as its model.
        won: The simulated results, a row a cycle.

    Returns:
        The number of trades, and the dollars a cycle for one contract a trade.
    """
    total, count = np.zeros(len(won)), 0
    for k, row in enumerate(rows):
        trade = bought({**row, "model": float(truth[k])})
        if trade:
            count += 1
            total += (won[:, k] if trade["yes"] else 1 - won[:, k]) - trade["cost"]
    return count, total


def power(rows: Sequence[Mapping[str, Any]], rho: float) -> list[dict[str, Any]]:
    """The cycles that would show an edge, for each part of the gap that is true.

    Three tests are counted. "better" asks whether the forecaster's Brier score is lower than
    the market's. "reject" asks whether the market states the true chances. "profit" asks
    whether the trading rule earns more than nothing after its costs.

    Args:
        rows: The races, with the two chances and the quotes.
        rho: The shared part of the error variance. Each edge is also tried with none.
    """
    rng = np.random.default_rng(SEED)
    model, market = (np.array([r[k] for r in rows]) for k in ("model", "market"))
    near, far = (logit(np.clip(p, CLIP, 1 - CLIP)) for p in (market, model))
    out = []
    for share in SHARES:
        truth = expit((1 - share) * near + share * far)
        for part in (0.0, rho):
            won = shared_wins(truth, part, rng)
            sim = gaps(truth, market, won)
            null = gaps(truth, market, shared_wins(market, part, rng))
            trades, money = profits(rows, truth, won)
            mean, sd = float(sim.mean()), float(sim.std())
            out.append({"kind": "power", "share": share, "rho": part, "mean": mean, "sd": sd,
                        "better": cycles_needed(mean, sd),
                        "reject": cycles_needed(mean, sd, float(null.mean()), float(null.std())),
                        "trades": trades,
                        "profit": cycles_needed(-float(money.mean()), float(money.std()))
                        if trades else None})  # fmt: skip
    return out


def versus(races: Sequence[Mapping[str, Any]], rho: float) -> list[dict[str, Any]]:
    """The comparison, the trades and the power study on one lead's races.

    Args:
        races: The races of 2026, with those left out.
        rho: The shared part of the error variance.
    """
    kept = [r for r in races if r["kept"]]
    tight = [r for r in kept if CLOSE[0] <= r["market"] <= CLOSE[1]]
    out: list[dict[str, Any]] = [{"kind": "race", **r} for r in races]
    for name, rows in (("all", kept), ("close", tight)):
        out.append({"kind": "compare", "set": name, **compare(rows, rho)})
        out.append({"kind": "trade", "set": name, **traded(rows, rho)})
    return out + power(kept, rho)


def main(argv: Sequence[str] | None = None) -> None:  # pragma: no cover (local cache)
    """Pull if asked, run the experiments, and write ``results.jsonl``.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pull", action="store_true", help="read what the cache lacks")
    if parser.parse_args(argv).pull:
        data.pull()
    past = data.rows("raw_polls.csv")
    files = [*data.rows("us_senate_elections.csv"), *data.rows("governors_elections.csv")]
    jobs = [(lead, c) for lead in LEADS for c in range(2002, 2023, 2)]
    with ProcessPoolExecutor(WORKERS) as pool:
        old = [r for rows in pool.map(left_out, jobs) for r in rows]
    lines: list[dict[str, Any]] = []
    for lead in LEADS:
        mine = [r for r in old if r["lead"] == lead]
        lines += [{"lead": lead, **r} for r in history(mine, archive(files, lead))]
    for cycle in range(2002, 2023, 2):
        errors = [r["error"] for r in old if (r["lead"], r["cycle"]) == (PRIMARY, cycle)]
        lines.append(
            {"kind": "bias", "cycle": cycle, "n": len(errors), "error": float(np.mean(errors))}
        )
    for lead in LEADS:
        fit = em.train(em.past_races(past, lead))
        rho = min(0.95, fit.shared**2 / (fit.base**2 + fit.sparse**2 / (3 + fit.prior_polls)))
        lines.append({"kind": "fit", "lead": lead, "rho": rho, **asdict(fit)})
        lines += [{"lead": lead, **r} for r in versus(live(lead, fit), rho)]
        seats = house(lead)
        chances, won = [s["market"] for s in seats], [s["won"] for s in seats]
        spread = float(np.median([s["spread"] for s in seats]))
        lines.append({"kind": "house", "lead": lead, "spread": spread, "slope": slope(chances, won),
                      **em.scores(chances, won), "bins": bins(chances, won)})  # fmt: skip
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(rounded(line)) + "\n" for line in lines))
    print(f"{len(lines)} results -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":  # pragma: no cover
    main()
