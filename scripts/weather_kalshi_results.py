"""The results of the paper on GFS forecasts and Kalshi's daily-high markets (#3119).

``weather_kalshi_study.py`` makes one row a market and decision time, and :func:`results`
turns the rows into the lines of ``results.jsonl``. This module reads no file and no
network, so the tests can check it.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import weather_kalshi_measures as wm  # noqa: E402

from open_familyoffice.costs.costs import VENUES  # noqa: E402

# city: (Kalshi series, ACIS station, latitude, longitude, standard offset from UTC in hours)
CITIES: dict[str, tuple[str, str, float, float, int]] = {
    "New York": ("KXHIGHNY", "NYC", 40.7789, -73.9692, -5),
    "Chicago": ("KXHIGHCHI", "MDW", 41.7861, -87.7522, -6),
    "Miami": ("KXHIGHMIA", "MIA", 25.7881, -80.3169, -5),
    "Austin": ("KXHIGHAUS", "AUS", 30.1831, -97.6799, -6),
}
# decision: (days before the day forecast, local standard hour, Open-Meteo's lead in days)
DECISIONS: dict[str, tuple[int, int, int]] = {"day before": (1, 12, 2), "day of": (0, 10, 1)}
GAPS = (0.05, 0.10, 0.15)  # the taker rule's least edge, in dollars: each is a trial
FEE: Callable[[float, float, bool], float] = VENUES["kalshi"].fee


def _round(value: Any) -> Any:
    """A number rounded for the results file, or the value unchanged.

    Args:
        value: Any value.
    """
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {k: _round(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_round(v) for v in value]
    return value


def settle_check(table: list[dict]) -> dict:
    """How often the ACIS high falls in a market's range exactly when the market paid.

    Args:
        table: One row a market and decision time.
    """
    checked = [r for r in table if r["decision"] == "day of" and r["observed"] is not None]
    agree = [wm.pays(r["span"], r["observed"]) == bool(r["paid"]) for r in checked]
    pairs = list(zip(agree, checked, strict=True))
    years = {
        str(y): float(np.mean([a for a, r in pairs if r["day"].year == y]))
        for y in wm.years(checked)
    }
    mean = float(np.mean(agree)) if agree else None
    return {"kind": "settle check", "markets": len(checked), "agree": mean, "by year": years}


def sample(table: list[dict], city: str, name: str) -> dict | None:
    """The sample of one city and decision time, with the forecast's errors.

    Args:
        table: One row a market and decision time.
        city: A key of :data:`CITIES`.
        name: A key of :data:`DECISIONS`.

    Returns:
        The line, or None when the city has no row at that time.
    """
    mine = [r for r in table if r["city"] == city and r["decision"] == name]
    if not mine:
        return None
    days = {r["day"]: r for r in mine}
    errs = [r["observed"] - r["forecast"] for r in days.values() if r["observed"] is not None]
    quoted = [r for r in mine if wm.two_sided(r["bid"], r["ask"])]
    spread = float(np.mean([r["ask"] - r["bid"] for r in quoted])) if quoted else None
    enough = len(errs) > 1
    return {
        "kind": "sample", "city": city, "decision": name, "lead": DECISIONS[name][2],
        "first": min(days).isoformat(), "last": max(days).isoformat(), "days": len(days),
        "markets": len(mine), "quoted": len(quoted), "spread": spread,
        "bias": float(np.mean(errs)) if enough else None,
        "sd": float(np.std(errs, ddof=1)) if enough else None,
        "mae": float(np.mean(np.abs(errs))) if enough else None,
    }  # fmt: skip


def scores(name: str, quoted: list[dict]) -> list[dict]:
    """The scores, the calibration and the regression of the price and the forecast.

    Args:
        name: The decision time.
        quoted: Its rows with a two-sided quote.
    """
    price = [wm.mid(r["bid"], r["ask"]) for r in quoted]
    model = [r["chance"] for r in quoted]
    blend = [(p + q) / 2 for p, q in zip(price, model, strict=True)]
    paid = [r["paid"] for r in quoted]
    days = [(r["city"], r["day"]) for r in quoted]
    lines: list[dict] = []
    for source, chances in (("price", price), ("forecast", model), ("blend", blend)):
        lines.append(
            {
                "kind": "score",
                "decision": name,
                "source": source,
                "n": len(paid),
                "brier": wm.brier(chances, paid),
                "log": wm.log_score(chances, paid),
            }
        )
        lines.append({"kind": "calibration", "decision": name, "source": source,
                      "bands": wm.calibration(chances, paid)})  # fmt: skip
    for city in CITIES:
        mine = [k for k, r in enumerate(quoted) if r["city"] == city]
        if mine:
            won = [paid[k] for k in mine]
            lines.append({"kind": "score by city", "decision": name, "city": city, "n": len(mine),
                          "price": wm.brier([price[k] for k in mine], won),
                          "forecast": wm.brier([model[k] for k in mine], won)})  # fmt: skip
    fit = wm.logistic([wm.logit(price), wm.logit(model)], paid, days)
    lines.append(
        {
            "kind": "regression",
            "decision": name,
            "n": len(paid),
            "clusters": len(set(days)),
            "terms": ["intercept", "price", "forecast"],
            **fit,
        }
    )
    return lines  # fmt: skip


def trades(quoted: list[dict], gap: float) -> list[dict]:
    """The taker rule's trades at one gap, each with its profit at the quote's midpoint.

    Args:
        quoted: The rows with a two-sided quote.
        gap: The least edge, in dollars.
    """
    found = []
    for r in quoted:
        trade = wm.take(r["chance"], r["bid"], r["ask"], r["paid"], gap, FEE)
        if trade:
            middle = wm.mid(r["bid"], r["ask"])
            at_mid = r["paid"] - middle if trade["side"] == "yes" else middle - r["paid"]
            found.append({**trade, "city": r["city"], "day": r["day"], "at mid": at_mid})
    return found


def _split(found: list[dict], part: Callable[[dict], Any]) -> dict[str, dict]:
    """The clustered mean profit of the trades in each part, such as each year.

    Args:
        found: The trades.
        part: The part of a trade.
    """
    parts = sorted({part(t) for t in found}, key=str)
    return {
        str(p): wm.clustered_mean(
            [t["profit"] for t in found if part(t) == p],
            [(t["city"], t["day"]) for t in found if part(t) == p],
        )
        for p in parts
    }


def taker(name: str, gap: float, found: list[dict]) -> dict:
    """The taker rule's line at one decision time and gap.

    Args:
        name: The decision time.
        gap: The least edge, in dollars.
        found: Its trades (:func:`trades`), at least one.
    """
    keys = [(t["city"], t["day"]) for t in found]
    return {
        "kind": "taker", "decision": name, "gap": gap,
        **wm.clustered_mean([t["profit"] for t in found], keys),
        "price": float(np.mean([t["price"] for t in found])),
        "fee": float(np.mean([t["fee"] for t in found])),
        "won": float(np.mean([t["profit"] + t["price"] + t["fee"] for t in found])),
        "yes": sum(t["side"] == "yes" for t in found),
        "before fee": wm.clustered_mean([t["profit"] + t["fee"] for t in found], keys),
        "at mid": wm.clustered_mean([t["at mid"] for t in found], keys),
        "by year": _split(found, lambda t: t["day"].year),
        "by city": _split(found, lambda t: t["city"]),
    }  # fmt: skip


def results(table: list[dict]) -> list[dict]:
    """Every result of the paper, from the rows of ``weather_kalshi_study.rows``.

    Args:
        table: One row a market and decision time.

    Returns:
        The lines of ``results.jsonl``, each with a ``kind``.
    """
    lines: list[dict | None] = [settle_check(table)]
    lines += [sample(table, city, name) for city in CITIES for name in DECISIONS]
    for name in DECISIONS:
        quoted = [r for r in table if r["decision"] == name and wm.two_sided(r["bid"], r["ask"])]
        if not quoted:
            continue
        lines += scores(name, quoted)
        for gap in GAPS:
            found = trades(quoted, gap)
            if found:
                lines.append(taker(name, gap, found))
    trial = {"kind": "trials", "rules": len(GAPS) * len(DECISIONS), "gaps": list(GAPS)}
    lines.append({**trial, "decisions": list(DECISIONS)})
    return [_round(line) for line in lines if line is not None]
