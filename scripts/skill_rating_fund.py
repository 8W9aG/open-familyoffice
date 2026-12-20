"""The 13F part of the paper on OpenSkill ratings of trader skill (#3709).

The setup is that of ``papers/fund-copy``: the same events, filers, eligibility and monthly
fifths. Each event is one filer's net opened or closed position in one stock, when its report
became public. Its outcome is its signed return over the equal-weighted universe of the 140
stocks, 63 bars later.

**The game.** Each outcome is one game of the filer against the universe, at the price 0.5.
The game is rated on the bar on which the outcome ends. The filer wins when its signed
excess return is above zero. The shrunk mean reads the same signed excess returns. An
event's scores read only the outcomes that ended by its bar, as the t-statistic does.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import insider_copy_measures as cm  # noqa: E402
import skill_rating_measures as sm  # noqa: E402
from labinacan.progress import Progress  # noqa: E402

FAIR = 0.5  # the price of a game against the universe
SCORES = ("t", "openskill", "shrunk")  # the scores that rank the filers
NAMES = {"t": "t-statistic", "openskill": "OpenSkill", "shrunk": "shrunk mean"}


def scored(rows: Sequence[Mapping[str, Any]], dates: Mapping[str, Sequence[str]], hold: int,
           key: str, least: int, share: float) -> list[dict[str, Any]]:  # fmt: skip
    """Each event's row with its filer's OpenSkill and shrunk scores, and their picks.

    Args:
        rows: The events' rows, with ``ticker``, ``bar``, ``date``, ``filer``, ``net``, ``n``,
            ``t`` and the excess outcome under ``key``, in time order.
        dates: Each stock's dates.
        hold: The bars of an outcome.
        key: The field of the excess outcome over ``hold`` bars.
        least: The fewest outcomes of an eligible filer.
        share: The share of the eligible filers that a pick chooses.

    Returns:
        The rows, each with ``openskill``, ``shrunk`` and the picks ``chosen openskill`` and
        ``chosen shrunk``: whether the filer was in the top ``share`` of the eligible filers by
        that score, with a score above the prior, when the event became public.
    """
    ends = sorted((dates[r["ticker"]][r["bar"] + hold], i) for i, r in enumerate(rows)
                  if r[key] is not None)  # fmt: skip
    rated, shrunk = sm.Rated(), sm.Shrunk()
    count: dict[int, int] = {}
    out: list[dict[str, Any]] = []
    k = 0
    picks: dict[str, set[int]] = {}
    day = ""
    progress = Progress("events scored", len(rows))
    for r in rows:
        progress.step()
        if r["date"] != day:
            day = r["date"]
            while k < len(ends) and ends[k][0] <= day:
                end, i = ends[k]
                e = rows[i]
                value = e["net"] * e[key]
                when = datetime.fromisoformat(end).timestamp()
                shrunk.add(e["filer"], value, when)
                count[e["filer"]] = count.get(e["filer"], 0) + 1
                if value != 0.0:
                    rated.play(e["filer"], FAIR, value > 0.0)
                k += 1
            picks = chosen(rated, shrunk, count, day, least, share)
        when = datetime.fromisoformat(day).timestamp()
        out.append({**r, "openskill": rated.score(r["filer"]),
                    "shrunk": shrunk.score(r["filer"], when),
                    "chosen openskill": r["filer"] in picks["openskill"],
                    "chosen shrunk": r["filer"] in picks["shrunk"]})  # fmt: skip
    return out


def chosen(rated: sm.Rated, shrunk: sm.Shrunk, count: Mapping[int, int], day: str, least: int,
           share: float) -> dict[str, set[int]]:  # fmt: skip
    """The filers that each new score chooses on one day.

    As the t-statistic's pick does, each takes the top ``share`` of the eligible filers. It
    keeps those whose score is above the prior's: a mu above the prior mean, or a shrunk mean
    above zero.

    Args:
        rated: The ratings so far.
        shrunk: The shrunk means so far.
        count: Each filer's ended outcomes.
        day: The day, YYYY-MM-DD.
        least: The fewest outcomes of an eligible filer.
        share: The share chosen.

    Returns:
        The chosen filers of ``openskill`` and of ``shrunk``.
    """
    eligible = sorted(f for f, n in count.items() if n >= least)
    top = math.ceil(share * len(eligible))
    when = datetime.fromisoformat(day).timestamp()
    by_rating = sorted(eligible, key=lambda f: -rated.score(f))[:top]
    by_mean = sorted(eligible, key=lambda f: -shrunk.score(f, when))[:top]
    return {"openskill": {f for f in by_rating if rated.of(f)[0] > sm.MODEL.mu},
            "shrunk": {f for f in by_mean if shrunk.score(f, when) > 0.0}}  # fmt: skip


def monthly_spreads(rows: Sequence[Mapping[str, Any]], key: str, score: str) -> dict[str, float]:
    """Each month's top-fifth-less-bottom-fifth spread of ``key``, ranked by ``score``.

    This is the spread of :func:`insider_copy_measures.persistence`, kept by month.

    Args:
        rows: The eligible events' rows.
        key: The outcome's field. An outcome of None is left out.
        score: The field of the score.

    Returns:
        The spread of each month with at least five events.
    """
    months: dict[str, list[Mapping[str, Any]]] = {}
    for row in rows:
        if row[key] is not None:
            months.setdefault(row["month"], []).append(row)
    out = {}
    for month in sorted(months):
        found = sorted(months[month], key=lambda r: r[score])
        if len(found) < cm.QUINTILES:
            continue
        groups: dict[int, list[float]] = {q: [] for q in range(1, cm.QUINTILES + 1)}
        for i, row in enumerate(found):
            groups[cm.quintile(i, len(found))].append(row[key])
        top = sum(groups[cm.QUINTILES]) / len(groups[cm.QUINTILES])
        out[month] = top - sum(groups[1]) / len(groups[1])
    return out


def lines(rows: Sequence[Mapping[str, Any]], dates: Mapping[str, Sequence[str]],
          p: Mapping[str, Any], keys: Sequence[str]) -> list[dict[str, Any]]:  # fmt: skip
    """The 13F lines of the results.

    Args:
        rows: The events' rows of ``fund_copy_study.rows_of``, in time order.
        dates: Each stock's dates.
        p: The skilled member's parameters: ``hold``, ``least`` and ``share``.
        keys: The excess outcomes' fields, by holding, for the follower.

    Returns:
        Each score's quintiles and spread, the paired spread differences, and the follower's
        return after each pick's opened positions.
    """
    hold, least, share = int(p["hold"]), int(p["least"]), float(p["share"])
    key = f"x{hold}"
    found = scored(rows, dates, hold, key, least, share)
    eligible = [r | {"signed": None if r[key] is None else r["net"] * r[key]}
                for r in found if r["n"] >= least]  # fmt: skip
    out: list[dict[str, Any]] = []
    for outcome, field, chosen_rows in (("signed excess", "signed", eligible),
                                        ("opened, excess", key,
                                         [r for r in eligible if r["net"] > 0])):  # fmt: skip
        spread = {}
        for score in SCORES:
            spread[score] = monthly_spreads(chosen_rows, field, score)
            res = cm.persistence([r | {"t": r[score]} for r in chosen_rows], field)
            out.append({"part": "fund", "experiment": "persistence", "ranking": NAMES[score],
                        "outcome": f"{outcome}, {hold} bars", **res})  # fmt: skip
        for score in ("openskill", "shrunk"):
            months = [m for m in spread[score] if m in spread["t"]]
            diff = [spread[score][m] - spread["t"][m] for m in months]
            out.append({"part": "fund", "experiment": "paired", "ranking": NAMES[score],
                        "against": NAMES["t"], "outcome": f"{outcome}, {hold} bars",
                        **cm.newey_west(diff)})  # fmt: skip
    opened = [r for r in found if r["net"] > 0]
    for score in ("openskill", "shrunk"):
        picked = [r for r in opened if r[f"chosen {score}"]]
        out.append({"part": "fund", "experiment": "follow", "group": NAMES[score],
                    "opened": len(picked), **cm.follow(picked, keys)})  # fmt: skip
    out.append({"part": "fund", "experiment": "sample", "events": len(found),
                "eligible events": len(eligible),
                "games": sum(r[key] is not None for r in found),
                "filers": len({r["filer"] for r in found})})  # fmt: skip
    return out
