"""The figures of the paper on ``futures-monthly-earning-families-hrp`` (#3206).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/futures-monthly-earning-families-hrp/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from flb_margin_free_equal_figures import _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "futures-monthly-earning-families-hrp"
CYCLE = "10s"  # the animated figure's loop
STAGES = (0.0, 33.0, 66.0)  # when each stage of Figure 1 shows, in percent of the loop
GAP = 12.0  # the least distance between two end labels of Figure 1, in pixels
SLOTS = "time-series-momentum-futures-slots"
ES = "es-gold-platinum"
PL = "platinum-cheap-against-gold"
VM = "volatility-managed-softs-metals"
# Each sleeve's line class, fill class, fill strength and short label.
SLEEVES = {SLOTS: ("sc2", "fc2", 0.85, "Trend slots"), ES: ("sc3", "fc3", 0.85, "ES gate"),
           PL: ("sneutral", "fneutral", 0.85, "PL gate"),
           VM: ("sneutral", "fneutral", 0.35, "Volatility-managed")}  # fmt: skip


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the book and the bills, then the slots sleeve, then the others.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    w = _line(lines, "wealth")
    cols, rows = w["columns"], w["rows"]
    end = {c: rows[-1][i + 1] for i, c in enumerate(cols)}
    runs = {r: _line(lines, "common", run=r) for r in ("portfolio", *SLEEVES)}
    others = (ES, PL, VM)
    fig = Figure(
        [f"From 2006 the book grew {end['portfolio'] - 1:.0%}, with a largest fall of "
         f"{-runs['portfolio']['max drawdown']:.0%}.",
         f"The trend slots sleeve alone grew {end[SLOTS] - 1:.0%}, with a fall of "
         f"{-runs[SLOTS]['max drawdown']:.0%}"],
        ["Wealth from 1, at each month's end from 4 January 2006: the HRP book, each sleeve",
         "alone on the book's dates, and three-month bills"],
        f"Lines from 2006 to 2026. Bills end at {end['bills']:.2f}. The book ends at "
        f"{end['portfolio']:.2f} and the trend slots sleeve at {end[SLOTS]:.2f}, with largest "
        f"falls of {-runs['portfolio']['max drawdown']:.0%} and "
        f"{-runs[SLOTS]['max drawdown']:.0%}. The other three sleeves end at "
        + ", ".join(f"{end[n]:.2f} ({SLEEVES[n][3]}, fall {-runs[n]['max drawdown']:.0%})"
                    for n in others)
        + ". The figure first shows the book and bills, then adds the trend slots sleeve, "
        "then the other three.",
    )  # fmt: skip
    values = [v for r in rows for v in r[1:]]
    high = math.ceil(max(values))
    panel = Panel(fig, (68, fig.body_top + 40, 500, 240), (_year(rows[0][0]), 2027.0),
                  (0.0, high))  # fmt: skip
    panel.grid_y(list(range(high + 1)), 0)
    panel.head("Wealth, from 1")
    for year in range(2006, 2027, 5):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    fig.motion = _stages(fig, panel, cols, rows)
    fig.legend(panel.top + panel.height + 44,
               [("fc1", "HRP book"), ("fc2", "Trend slots"), ("fc3", "ES gate"),
                ("fneutral", "PL gate, volatility-managed"), ("fwash", "Bills")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _stages(fig: Figure, panel: Panel, cols: list[str], rows: list[list[Any]]) -> str:
    """Draw Figure 1's three stages, each in a group that the motion reveals in turn.

    Args:
        fig: The figure.
        panel: The wealth panel.
        cols: The wealth line's columns.
        rows: Its monthly rows.

    Returns:
        The motion's CSS.
    """
    styles = [reveal(f"s{i}", at, CYCLE) for i, at in enumerate(STAGES)]
    right = panel.x(2027.0) + 6
    xs = [_year(r[0]) for r in rows]
    groups = (
        (("bills", "swash", "Bills"), ("portfolio", "sc1", "Book")),
        ((SLOTS, "sc2", "Slots"),),
        tuple((n, SLEEVES[n][0], SLEEVES[n][3].split("-")[0]) for n in (ES, PL, VM)),
    )
    ends = _spread({name: panel.y(rows[-1][cols.index(name) + 1]) for g in groups
                    for name, *_ in g}, GAP)  # fmt: skip
    for i, group in enumerate(groups):
        fig.marks.append(f'<g class="s{i}">')
        for name, cls, label in group:
            k = cols.index(name) + 1
            panel.curve(xs, [r[k] for r in rows], f"line {cls}")
            fig.text(right, ends[name] + 4, label, "small")
        fig.marks.append("</g>")
    labels = ("1 of 3: the book and bills", "2 of 3: the trend slots sleeve alone",
              "3 of 3: the other three sleeves alone")  # fmt: skip
    for (cls, css), label in zip(counter("n", list(STAGES), CYCLE), labels, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, panel.top - 24, label, "small")
        fig.marks.append("</g>")
    return "".join(styles)


def _spread(ys: dict[str, float], gap: float) -> dict[str, float]:
    """Move labels apart, top to bottom, so that each is at least ``gap`` below the last.

    Args:
        ys: Each label's wanted height, in pixels from the top.
        gap: The least distance between two labels.

    Returns:
        Each label's height.
    """
    out: dict[str, float] = {}
    last = -math.inf
    for name in sorted(ys, key=ys.__getitem__):
        last = max(ys[name], last + gap)
        out[name] = last
    return out


def path(lines: list[dict[str, Any]]) -> str:
    """Figure 2: HRP's monthly weights, rebuilt from the sleeves' returns, stacked.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    p = _line(lines, "path")
    rebuilt = _line(lines, "rebuilt")
    cols, rows = p["columns"], p["rows"]
    mean = rebuilt["mean_weights_common"]
    fig = Figure(
        [f"HRP gave the trend slots sleeve {mean[SLOTS]:.0%} of the capital on average from "
         "2006.",
         f"The two gold-platinum sleeves had {mean[ES] + mean[PL]:.0%} between them"],
        ["Each sleeve's weight at each month's start, fitted on the last 252 daily returns of",
         "the sleeves that held a position; the record keeps only the mean weights"],
        "Stacked areas from 2006 to 2026 that sum to 1, or to 0 when no sleeve is held. "
        + "; ".join(f"{SLEEVES[n][3]}: a mean weight of {mean[n]:.2f}" for n in cols)
        + ". The record's own mean weights over the full run are "
        + ", ".join(f"{rebuilt['recorded_mean_weights'][n]:.2f}" for n in cols)
        + ", in the same order, against "
        + ", ".join(f"{rebuilt['mean_weights_full'][n]:.2f}" for n in cols)
        + " for this rebuild.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 500, 220), (_year(rows[0][0]), 2027.0), (0.0, 1.0))
    panel.grid_y([k / 4 for k in range(5)], 2)
    panel.head("Weight")
    for year in range(2006, 2027, 5):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    xs = [_year(r[0]) for r in rows] + [2027.0]
    base = [0.0] * len(rows)
    for n in (SLOTS, ES, PL, VM):
        k = cols.index(n) + 1
        top = [b + r[k] for b, r in zip(base, rows, strict=True)]
        upper = [(panel.x(x), panel.y(y)) for i, y in enumerate(top) for x in (xs[i], xs[i + 1])]
        lower = [(panel.x(x), panel.y(y)) for i, y in enumerate(base)
                 for x in (xs[i], xs[i + 1])][::-1]  # fmt: skip
        fig.shaded(upper + lower, SLEEVES[n][1], SLEEVES[n][2])
        base = top
    fig.legend(panel.top + panel.height + 44,
               [("fc2", "Trend slots"), ("fc3", "ES gate"), ("fneutral", "PL gate"),
                ("fwash", "Volatility-managed")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def curve(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the Sharpe ratio of a fixed mix against the trend slots sleeve's weight.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _line(lines, "curve")["rows"]
    named = {r["mix"]: r for r in _line(lines, "mixes")["rows"]}
    alone = named["slots alone"]["sharpe"]
    top = max(rows, key=lambda r: r[1])
    book = named["recorded"]
    fig = Figure(
        [f"Along this line, no mix beats the trend slots sleeve's {alone:.2f} by more than "
         f"{top[1] - alone:.3f}.",
         f"The HRP book's {book['sharpe']:.2f} is below the sleeve alone"],
        ["The Sharpe ratio over bills from 2006 of fixed weights, set on each date, against",
         "the trend slots sleeve's weight; the other three sleeves share the rest equally"],
        f"A curve that rises from {rows[0][1]:.2f} at a slots weight of 0 to a peak of "
        f"{top[1]:.3f} at {top[0]:.2f}, then ends at {rows[-1][1]:.3f} at 1. Marked points: "
        + "; ".join(f"{k} at weight {r['weights'][SLOTS]:.2f}, Sharpe ratio {r['sharpe']:.2f}"
                    for k, r in named.items() if r["weights"] and k != "hindsight best")
        + f". A line marks the recorded HRP book at {book['sharpe']:.2f}.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 500, 250), (0.0, 1.0), (0.3, 0.7))
    panel.grid_x([k / 5 for k in range(6)], 1)
    panel.grid_y([0.3 + k / 10 for k in range(5)], 1)
    panel.head("Sharpe ratio over bills, a year")
    panel.horizontal(book["sharpe"], "line sc1")
    fig.text(panel.x(0.02), panel.y(book["sharpe"]) - 6,
             f"The recorded HRP book, monthly weights: {book['sharpe']:.2f}", "small")  # fmt: skip
    panel.curve([r[0] for r in rows], [r[1] for r in rows], "line sneutral")
    marks = (("equal", "fneutral", "Equal"), ("inverse volatility", "fc3", "Inverse volatility"),
             ("hrp", "fc1", "HRP, one fit"), ("slots alone", "fc2", "Slots alone"))  # fmt: skip
    for key, cls, _ in marks:
        r = named[key]
        fig.dot(panel.x(r["weights"][SLOTS]), panel.y(r["sharpe"]), 6, cls)
    panel.x_title("Weight of the trend slots sleeve")
    fig.legend(panel.top + panel.height + 52, [(c, label) for _, c, label in marks])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "path.svg": path,
    PAPER / "media" / "curve.svg": curve,
}
