"""The measures of the half put-writing portfolio's paper (#4195).

``scripts/half_put_write_study.py`` calls them on the runs of ``scripts/half_put_write_lab.py``.
Each one gives rows of ``results.jsonl``.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import half_put_write_lab as hp  # noqa: E402
from bonds_events_credit_study import _aggregate, _boot_sr_diff, _summary  # noqa: E402
from commodities_three_sleeves_study import (  # noqa: E402
    DAILY_BLOCK,
    MONTHLY_BLOCK,
    MONTHLY_PPY,
    PAPER_TRADE_CONST,
    _mask,
)

from open_familyoffice.evaluation import factors  # noqa: E402
from open_familyoffice.evaluation.stats import metrics  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402

Slim = dict[str, Any]  # a run's times, returns, bills and costs (half_put_write_study.slim)
Runs = Mapping[tuple[str, str], Slim]  # by book and level of the futures' spreads

OWN = "portfolio"
HALF = "half put-writing"
PARENT = "parent"
CLAIM = "claim"  # the span that the thesis fixed
SPANS = {
    "full": ("1997-01-01", "2027-01-01"),
    CLAIM: ("2007-02-06", "2027-01-01"),
    "2007-2009": ("2007-02-06", "2010-01-01"),
    "2010-2019": ("2010-01-01", "2020-01-01"),
    "2020-2026": ("2020-01-01", "2027-01-01"),
}
CRASHES = {"2007-2009": ("2007-10-10", "2009-03-09"), "2020": ("2020-02-20", "2020-03-23"),
           "2022": ("2022-01-01", "2022-12-31")}  # fmt: skip
LINE = (hp.PARENT, hp.UNIT)  # the two trials of the portfolio's line


def cut(run: Slim, span: tuple[str, str], freq: str = "daily") -> tuple[np.ndarray, np.ndarray,
                                                                       float]:  # fmt: skip
    """A run's returns and bills on a span, and its periods a year.

    Args:
        run: The run.
        span: The span's first day, and the day after its last.
        freq: ``daily`` or ``monthly``.

    Returns:
        The returns, the bills and the periods a year.
    """
    m = _mask([t[:10] for t in run["times"]], *span)
    times = [t for t, inside in zip(run["times"], m, strict=True) if inside]
    returns, bills = run["returns"][m], run["bills"][m]
    if freq == "monthly":
        _, got = _aggregate(times, {"r": returns, "b": bills}, lambda t: t[:7])
        return got["r"], got["b"], MONTHLY_PPY
    days = (datetime.fromisoformat(times[-1]) - datetime.fromisoformat(times[0])).days + 1
    return returns, bills, len(times) / (days / 365.25)


def sharpe(run: Slim, span: tuple[str, str]) -> float:
    """A run's daily Sharpe ratio over bills on a span, a year.

    Args:
        run: The run.
        span: The span.

    Returns:
        The ratio.
    """
    returns, bills, ppy = cut(run, span)
    return float(_summary(returns, bills, ppy)["sharpe"])


def spread_rows(m: Any, raw: Mapping[str, Mapping[str, float]]) -> list[dict]:
    """Each future's estimated spread beside one price step, both in basis points.

    Args:
        m: The market.
        raw: Each future's closes as its provider gives them.

    Returns:
        One ``spread`` row a future.
    """
    rows = []
    for ticker, step in hp.STEP.items():
        own = m.spreads[ticker]
        steps = hp.step_spreads(raw[ticker], step, own, 1)
        start, rolls = SPANS[CLAIM][0], [str(t)[:10] for t in m.roll_bars[ticker]]
        on = [abs(x / step - round(x / step)) < 0.02 for x in raw[ticker].values()]
        rows.append({"kind": "spread", "ticker": ticker,
                     "estimate_bp": 1e4 * statistics.fmean(own.values()),
                     "step_bp": 1e4 * statistics.fmean(steps.values()),
                     "on_grid": statistics.fmean(on), "rolls": len(rolls),
                     "claim_rolls": sum(t >= start for t in rolls),
                     "months": len(own)})  # fmt: skip
    return rows


def span_rows(runs: Runs) -> list[dict]:
    """The summary of each run, by span and frequency.

    Args:
        runs: The runs.

    Returns:
        One ``span`` row for each book, level, span and frequency.
    """
    rows = []
    for (name, level), run in runs.items():
        for label, span in SPANS.items():
            for freq in ("daily", "monthly"):
                if name.startswith("curve") and (label, freq) != (CLAIM, "daily"):
                    continue
                returns, bills, ppy = cut(run, span, freq)
                rows.append({"kind": "span", "book": name, "level": level, "span": label,
                             "freq": freq, "periods": len(returns),
                             **_summary(returns, bills, ppy)})  # fmt: skip
    return rows


def level_rows(runs: Runs, found: Mapping[Any, Any]) -> list[dict]:
    """The thesis's claims and the verdict's evidence at each level of the futures' spreads.

    The put rule holds no future, so its numbers are the same at every level.

    Args:
        runs: The runs.
        found: Every task's result, with the gap tests of the portfolio.

    Returns:
        One ``level`` row a level.
    """
    span, rows = SPANS[CLAIM], []
    put = runs[hp.PUT, hp.RECORDED]
    for level in hp.LEVELS:
        run, parent = runs[OWN, level], runs[PARENT, level]
        returns, bills, ppy = cut(run, span)
        put_returns, _, _ = cut(put, span)
        rest = ("all 20", SPANS["full"][0], 0, False)
        tests = found["gap", OWN, level, *rest]["tests"]
        hardest = max(tests, key=lambda t: (t["p"], -t["gap"]))
        rows.append({
            "kind": "level", "level": level,
            "sharpe": sharpe(run, span), "parent": sharpe(parent, span),
            "put": sharpe(put, span), "commodities": sharpe(runs[hp.COMMODITY, level], span),
            "costs": float(cut(run | {"returns": run["drags"]}, span)[0].mean() * ppy),
            "parent costs": float(cut(parent | {"returns": parent["drags"]}, span)[0].mean() * ppy),
            "max_drawdown": _summary(returns, bills, ppy)["max_drawdown"],
            "put max_drawdown": _summary(put_returns, bills, ppy)["max_drawdown"],
            "dsr": metrics.psr((run["returns"] - run["bills"]).tolist()),
            "gap": hardest["gap"], "p": hardest["p"],
        })  # fmt: skip
    return rows


def cost_rows(runs: Runs, free: Mapping[tuple[str, str, str], Slim]) -> list[dict]:
    """What the books pay a year on the claim's span, split into fills and rolls.

    Args:
        runs: The runs.
        free: The runs with free rolls, by book, level and the future whose rolls are free
            (``all`` for every roll, ``futures`` for those of the futures only). The rest of the
            rolls' cost is the options index's.

    Returns:
        One ``cost`` row a book and level, and one ``roll`` row a future and level.
    """

    def paid(run: Slim) -> float:
        """A run's trading costs, as a share of the capital a year.

        Args:
            run: The run.
        """
        drags, _, ppy = cut(run | {"returns": run["drags"]}, SPANS[CLAIM])
        return float(drags.mean() * ppy)

    rows = []
    for (name, level, ticker), run in free.items():
        base = runs[name, level]
        total, less = paid(base), paid(run)
        if ticker == "all":
            days = [d for d in base["traded"] if d >= SPANS[CLAIM][0]]
            years = len(cut(base, SPANS[CLAIM])[0]) / cut(base, SPANS[CLAIM])[2]
            row = {"kind": "cost", "book": name, "level": level, "total": total}
            futures = total - paid(free[name, level, "futures"])
            row |= {"fills": less, "rolls": total - less, "futures_rolls": futures,
                    "index_rolls": total - less - futures, "trades": len(days) / years}  # fmt: skip
            rows.append(row)
        elif ticker != "futures":
            rows.append({"kind": "roll", "level": level, "ticker": ticker, "cost": total - less})
    return rows


def hurdle_rows(runs: Runs) -> list[dict]:
    """The Sharpe ratio that each member needs before it helps the rest of the portfolio.

    A small position raises a book's ratio only if the asset's own ratio is high enough. The bar
    is the asset's correlation with the book, times the book's ratio.

    Args:
        runs: The runs.

    Returns:
        One ``hurdle`` row for each member, level and span.
    """
    rests = {hp.PUT: "without put-writing", hp.COMMODITY: "without commodities",
             hp.BONDS: "without bonds"}  # fmt: skip
    rows = []
    for level in (hp.RECORDED, hp.STEPS3):
        for label in SPANS:
            if label == "full":  # the bonds and the put rule start later
                continue
            for member, rest in rests.items():
                own, bills, _ = cut(runs[member, level], SPANS[label])
                other, _, _ = cut(runs[rest, level], SPANS[label])
                corr = float(np.corrcoef(own - bills, other - bills)[0, 1])
                ratio, base = (sharpe(runs[k, level], SPANS[label]) for k in (member, rest))
                rows.append({"kind": "hurdle", "level": level, "span": label, "member": member,
                             "ratio": ratio, "corr": corr, "rest": base, "hurdle": corr * base,
                             "with": sharpe(runs[OWN, level], SPANS[label])})  # fmt: skip
    return rows


def versus_tasks(runs: Runs) -> list[tuple[Any, ...]]:
    """The pairs of books to compare on the claim's span.

    Args:
        runs: The runs.

    Returns:
        One task a pair, level and frequency, with both books' returns as tuples.
    """
    rivals = (HALF, hp.PUT, PARENT, "no buffer", "without bonds", "without commodities",
              "without put-writing")  # fmt: skip
    out: list[tuple[Any, ...]] = []
    for level in (hp.RECORDED, hp.STEPS3):
        for freq in ("daily", "monthly"):
            for rival in rivals:
                a, bills, ppy = cut(runs[OWN, level], SPANS[CLAIM], freq)
                b, _, _ = cut(runs[rival, level], SPANS[CLAIM], freq)
                out.append((OWN, rival, level, freq, tuple(a), tuple(b), tuple(bills), ppy))
    for freq in ("daily", "monthly"):  # the same book with and without the estimate
        a, bills, ppy = cut(runs[OWN, hp.STEPS3], SPANS[CLAIM], freq)
        b, _, _ = cut(runs[OWN, hp.RECORDED], SPANS[CLAIM], freq)
        out.append((OWN, OWN, hp.STEPS3, freq, tuple(a), tuple(b), tuple(bills), ppy))
    return out


def versus(task: tuple[Any, ...]) -> tuple[tuple[Any, ...], list[dict]]:
    """Compare two books' Sharpe ratios, with a paired block bootstrap (#4022).

    Args:
        task: One of :func:`versus_tasks`.

    Returns:
        The task's name, and one ``versus`` row.
    """
    name, rival, level, freq, a, b, bills, ppy = task
    block = DAILY_BLOCK if freq == "daily" else MONTHLY_BLOCK
    boot = _boot_sr_diff(np.array(a), np.array(b), np.array(bills), ppy, block)
    row = {"kind": "versus", "book": name, "rival": rival, "level": level, "freq": freq, **boot}
    return task[:4], [row]


def crash_rows(runs: Runs) -> list[dict]:
    """The books' returns in the stock market's falls and in 2022.

    Args:
        runs: The runs.

    Returns:
        One ``crash`` row a window, book and level.
    """
    rows = []
    for (name, level), run in runs.items():
        if name.startswith("curve") or level not in (hp.RECORDED, hp.STEPS3):
            continue
        for label, (lo, hi) in CRASHES.items():
            inside = np.array([lo <= t[:10] <= hi for t in run["times"]])
            rows.append({"kind": "crash", "window": label, "book": name, "level": level,
                         "return": float(np.prod(1 + run["returns"][inside]) - 1)})  # fmt: skip
    return rows


def searched(strategies: Mapping[str, Any]) -> list[str]:
    """Every trial of the members' families, so also those after the member.

    Args:
        strategies: The registry's strategies, by id.

    Returns:
        The strategies' ids, in order.
    """
    roots = {strategies[s].family or s for s in hp.MEMBERS}
    return sorted(k for k, s in strategies.items() if (s.family or k) in roots)


def recorded_ratio(folder: Path, unit: str) -> float:
    """A committed record's Sharpe ratio over bills, a period.

    Args:
        folder: The folder of the records.
        unit: The unit.

    Returns:
        The ratio.
    """
    rec = json.loads((folder / f"{unit}.json").read_text(encoding="utf-8"))
    ex = np.array([r[1] for r in rec["series"]]) - np.array(rec["bills"])
    return float(ex.mean() / ex.std(ddof=1))


def trial_rows(runs: Runs, families: Sequence[str]) -> list[dict]:
    """The deflated Sharpe ratio under wider counts of the trials.

    Args:
        runs: The runs.
        families: The trials of the members' families, from :func:`searched`.

    Returns:
        One ``trials`` row for each count and level.
    """
    root = hp.ROOT / "backtests"
    line = [recorded_ratio(root / "portfolios", u) for u in LINE]
    wide = line + [recorded_ratio(root, u) for u in families]
    rows = []
    for level in (hp.RECORDED, hp.STEPS3):
        run = runs[OWN, level]
        ex = (run["returns"] - run["bills"]).tolist()
        rows.append({"kind": "trials", "level": level, "counted": "the record's", "trials": 1,
                     "dsr": metrics.psr(ex)})  # fmt: skip
        for said, ratios in (("the line's", line), ("the members' families too", wide)):
            v = statistics.variance(ratios)
            rows.append({"kind": "trials", "level": level, "counted": said, "trials": len(ratios),
                         "best_by_luck": metrics.expected_max(len(ratios), v) * math.sqrt(252),
                         "dsr": metrics.dsr(ex, len(ratios), v)})  # fmt: skip
    return rows


def factor_rows(runs: Runs, at: str) -> list[dict]:  # pragma: no cover (the local store)
    """The loadings of the main books on the US stock factors, on the claim's span.

    Args:
        runs: The runs.
        at: The time of the record.

    Returns:
        One ``factors`` row a book and level.
    """
    store = Store(CACHE / "shared")
    records = {s: store.records(s) for s in factors.SOURCES}
    rows = []
    for name, level in ((OWN, hp.RECORDED), (OWN, hp.STEPS3), (HALF, hp.RECORDED),
                        (hp.PUT, hp.RECORDED)):  # fmt: skip
        run = runs[name, level]
        keep = [i for i, t in enumerate(run["times"]) if t[:10] >= SPANS[CLAIM][0]]
        stamps = [datetime.fromisoformat(run["times"][i]) for i in (keep[0] - 1, *keep)]
        y = [float(run["returns"][i] - run["bills"][i]) for i in keep]
        found = factors.fits(stamps, y, records, datetime.fromisoformat(at))
        fits = {k: {"value": v.value, "se": v.se} for k, v in found.items()}
        rows.append({"kind": "factors", "book": name, "level": level, "fits": fits})
    return rows


def length_rows(rows: list[dict]) -> list[dict]:
    """The years of paper trading that a one-sided 5% test with 80% power needs.

    Args:
        rows: The rows so far.

    Returns:
        One ``length`` row for the portfolio at each level, and one for its lead over half
        put-writing.
    """
    out = []
    for level in (hp.RECORDED, hp.STEPS3):
        own = next(r for r in rows if r["kind"] == "span" and r["book"] == OWN
                   and (r["level"], r["span"], r["freq"]) == (level, CLAIM, "monthly"))  # fmt: skip
        out.append({"kind": "length", "of": OWN, "level": level, "ratio": own["sharpe"],
                    "years": PAPER_TRADE_CONST / own["sharpe"] ** 2})  # fmt: skip
        gap = next(r for r in rows if r["kind"] == "versus" and r["rival"] == HALF
                   and (r["level"], r["freq"]) == (level, "monthly"))  # fmt: skip
        se = (gap["ci_hi"] - gap["ci_lo"]) / (2 * 1.96) * math.sqrt(own["periods"] / MONTHLY_PPY)
        out.append({"kind": "length", "of": HALF, "level": level, "ratio": gap["sr_diff"],
                    "years": PAPER_TRADE_CONST * (se / gap["sr_diff"]) ** 2})  # fmt: skip
    return out


def path_rows(runs: Runs, held: Runs) -> list[dict]:
    """Month-end growth of 1 from the claim's first day, for the figures.

    Args:
        runs: The runs.
        held: The benchmarks.

    Returns:
        One ``path`` row a month.
    """
    lines = {"portfolio": runs[OWN, hp.RECORDED], "portfolio, 3 steps": runs[OWN, hp.STEPS3],
             "half": runs[HALF, hp.RECORDED], "put": runs[hp.PUT, hp.RECORDED],
             "parent": runs[PARENT, hp.RECORDED], "basket": held["all 20", hp.RECORDED],
             "basket, 3 steps": held["all 20", hp.STEPS3]}  # fmt: skip
    base = lines["portfolio"]
    m = _mask([t[:10] for t in base["times"]], *SPANS[CLAIM])
    times = [t for t, inside in zip(base["times"], m, strict=True) if inside]
    series = {k: r["returns"][m] for k, r in lines.items()} | {"bills": base["bills"][m]}
    months, got = _aggregate(times, series, lambda t: t[:7])
    wealth = {k: np.cumprod(1 + v) for k, v in got.items()}
    paths = [{k: round(float(w[i]), 5) for k, w in wealth.items()} for i in range(len(months))]
    return [{"kind": "path", "month": m, **row} for m, row in zip(months, paths, strict=True)]
