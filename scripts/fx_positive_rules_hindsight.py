"""The measures of hindsight in the paper on the weekly currency portfolio (#4242).

They ask how much of the portfolio's Sharpe ratio comes from choosing its families by their
results. They cover every subset, a bootstrap with no edge, and a yearly choice from past
returns only. ``scripts/fx_positive_rules_study.py`` calls them.
"""

from __future__ import annotations

import itertools
import math
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fx_positive_rules_lab as fx  # noqa: E402
import fx_positive_rules_measures as fm  # noqa: E402
from bonds_events_credit_study import _summary  # noqa: E402

DRAWS, SEED, BLOCK = 4000, 0, 63  # the null's bootstrap, with blocks of a quarter


def subset_rows(found: Mapping[tuple[str, ...], Any]) -> list[dict]:
    """The estimated ratio of every subset of the families, each with gold value.

    Args:
        found: The runs by task.
    """
    times, excess, size = fm.pool(found)
    ppy, rows = fm.years(times), []
    for k in range(len(fx.FAMILIES) + 1):
        got = {m: fm.ratio(fm.mixed(excess, size, fm.flags((*m, fx.VALUE))), ppy)
               for m in itertools.combinations(fx.FAMILIES, k)}  # fmt: skip
        values = np.array(sorted(got.values()))
        own = got.get(fx.FAMILIES[:k], 0.0)
        rows.append({"kind": "subsets", "families": k, "count": len(values),
                     "mean": float(values.mean()), "low": float(np.quantile(values, 0.05)),
                     "median": float(np.median(values)), "high": float(np.quantile(values, 0.95)),
                     "best": float(values[-1]), "chosen": own,
                     "above": int((values > own + fx.NONE).sum())})  # fmt: skip
    return rows


def null_rows(  # long-function: one bootstrap, then its two rows
    found: Mapping[tuple[str, ...], Any], draws: int = DRAWS
) -> list[dict]:
    """What the choice of families earns from noise.

    Each member's mean over its days in the market is set to zero. Blocks of days are drawn
    for every member at once, so that the correlations stay. The rule then takes each family
    with a mean above zero in the draw, and mixes them with gold value. The same draws give
    the mix of the three families of the portfolio, which no result chose.

    Args:
        found: The runs by task.
        draws: The bootstrap samples.
    """
    times, excess, size = fm.pool(found)
    ppy, n = fm.years(times), len(times)
    on = np.abs(excess) > fx.NONE
    centred = np.where(on, excess - excess.sum(axis=0) / on.sum(axis=0), 0.0)
    fixed = fm.flags((*fx.FAMILIES[: fx.CHOSEN], fx.VALUE))
    rng = np.random.default_rng(SEED)
    got = np.empty((draws, 3))
    for d in range(draws):
        starts = rng.integers(0, n, size=math.ceil(n / BLOCK))
        idx = ((starts[:, None] + np.arange(BLOCK)) % n).ravel()[:n]
        x, w = centred[idx], size[idx]
        chosen = (x.sum(axis=0) > 0).astype(float)
        chosen[-1] = 1.0  # gold value came with the draw, and no result chose it
        got[d, :2] = [fm.ratio(fm.mixed(x, w, held), ppy) for held in (chosen, fixed)]
        got[d, 2] = chosen[:-1].sum()
    rows = []
    marks = (("the choice", 0, fx.RULE), ("no choice", 1, fx.CHOSEN))
    for name, column, top in marks:
        mine = fm.ratio(fm.mixed(excess, size, fm.flags((*fx.FAMILIES[:top], fx.VALUE))), ppy)
        three = fm.ratio(fm.mixed(excess, size, fixed), ppy)
        values = got[:, column]
        edges = np.arange(-1.0, 1.6, 0.1)  # the first and last bins also hold what is beyond
        counts = np.histogram(np.clip(values, edges[0], edges[-1]), edges)[0]
        rows.append({"kind": "null", "rule": name, "draws": draws, "mean": float(values.mean()),
                     "sd": float(values.std(ddof=1)), "high": float(np.quantile(values, 0.95)),
                     "families": float(got[:, 2].mean()) if column == 0 else float(fx.CHOSEN),
                     "rule's ratio": mine, "rule's p": tail(values, mine),
                     "portfolio's ratio": three, "portfolio's p": tail(values, three),
                     "edges": [round(float(e), 1) for e in edges],
                     "share": (counts / draws).tolist()})  # fmt: skip
    return rows


def tail(values: np.ndarray, at: float) -> float:
    """The one-sided bootstrap p-value of a ratio.

    Args:
        values: The ratios of the draws.
        at: The ratio.
    """
    return float((1 + (values >= at).sum()) / (len(values) + 1))


def yearly_rows(found: Mapping[tuple[str, ...], Any]) -> list[dict]:
    """The estimated ratio of the yearly choice, beside mixes with a fixed set of members.

    Args:
        found: The runs by task.
    """
    times, excess, size = fm.pool(found)
    choice = fx.yearly(times, excess)
    held = {"yearly choice": choice, "portfolio": fm.flags((*fx.FAMILIES[: fx.CHOSEN], fx.VALUE)),
            "rule": fm.flags((*fx.FAMILIES[: fx.RULE], fx.VALUE)), "all ten": np.ones(len(fx.POOL)),
            "gold value alone": fm.flags((fx.VALUE,))}  # fmt: skip
    start = next(t for t, row in zip(times, choice, strict=True) if row[:-1].any())[:10]
    rows = []
    firsts = {"from the first choice": start, "late": fx.LATE, "2010": "2010-01-01"}
    for span, first in firsts.items():
        inside = np.array([t[:10] >= first for t in times])
        ppy = fm.years([t for t, i in zip(times, inside, strict=True) if i])
        base = fm.mixed(excess, size, held["all ten"])[inside]
        for name, flag in held.items():
            x = fm.mixed(excess, size, flag)[inside]
            p = 1.0 if name == "all ten" else fm.studentised(x, base, fm.DAILY_BLOCK)
            rows.append({"kind": "yearly", "span": span, "first": first, "mix": name,
                         "sharpe": fm.ratio(x, ppy), "p against all ten": p})  # fmt: skip
    got = found["yearly",]
    for span in ("full", "late"):
        rows.append({"kind": "yearly run", "span": span, **got["judged"],
                     **_summary(*fm.cut(got["run"], span))})  # fmt: skip
    for y in range(int(start[:4]), int(times[-1][:4]) + 1):
        i = next(i for i, t in enumerate(times) if t[:4] == str(y))
        rows.append({"kind": "chosen", "year": y,
                     "families": [m for m, f in zip(fx.POOL, choice[i], strict=True)
                                  if f and m != fx.VALUE]})  # fmt: skip
    return rows
