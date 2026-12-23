"""The figures of the paper on the causal matrix profile (#3782), from its results.

``scripts/matrix_profile_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402
from regime_random_figures import _quantile  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "matrix-profile-novelty"
CYCLE = "10s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last frame starts
ROW = 7.5  # pixels for each strategy in Figure 2
NAMES = {"M": "market novelty", "O": "own novelty", "V": "VIX level", "S": "own volatility"}

Lines = list[dict[str, Any]]


def _summary(lines: Lines) -> dict[str, Any]:
    """The summary across strategies.

    Args:
        lines: The paper's results.

    Returns:
        Its ``summary``.
    """
    return next(x for x in lines if "summary" in x)["summary"]


def closures(lines: Lines) -> str:  # long-function: one figure, its text first
    """Figure 1, animated: how often each market gate is closed, year by year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in lines if "year" in x]
    first, last = rows[0]["year"], rows[-1]["year"]
    late = [r for r in rows if r["year"] > 2009]
    share = {k: 100 * sum(r[k] * r["days"] for r in late) / sum(r["days"] for r in late)
             for k in "MV"}  # fmt: skip
    fig = Figure(
        ["The novelty gate closes when a market state is new, and seldom since 2009",
         f"From 2010 it is closed on {share['M']:.1f}% of days, and the VIX gate on "
         f"{share['V']:.1f}%"],
        ["The share of each year's days on which a gate is closed. A gate closes when its "
         "measure is above the",
         "90th percentile of its own past. The years appear in order"],
        f"Two bar charts by year, {first} to {last}. Most of the closed days of the novelty "
        "gate, on top, are in few years. The VIX gate, below, is closed in more of them.",
    )  # fmt: skip
    top, starts = fig.body_top + 30, [HOLD * i / len(rows) for i in range(len(rows))]
    panels = [Panel(fig, (60, top + 170 * i, 640, 120), (first - 0.6, last + 0.6), (0, 50))
              for i in range(2)]  # fmt: skip
    for panel, k in zip(panels, "MV", strict=True):
        panel.grid_y([0, 25, 50], 0)
        panel.head(f"Gate {k}, on the {NAMES[k]}: days closed, %")
        for year in range(math.ceil(first / 5) * 5, last + 1, 5):
            fig.text(panel.x(year), panel.top + panel.height + 15, str(year), "small", "middle")
    css = []
    for i, (r, at) in enumerate(zip(rows, starts, strict=True)):
        css.append(reveal(f"y{i}", at, CYCLE))
        fig.marks.append(f'<g class="y{i}">')
        for panel, k, cls in zip(panels, "MV", ("fc1", "fc2"), strict=True):
            y = panel.y(100 * r[k])
            left, right = panel.x(r["year"] - 0.4), panel.x(r["year"] + 0.4)
            fig.bar(left, y, right - left, panel.top + panel.height - y, cls)
        fig.marks.append("</g>")
    for (cls, rule), r in zip(counter("n", starts, CYCLE), rows, strict=True):
        css.append(rule)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panels[0].left + panels[0].width, top - 8, f"to {r['year']}", "head", "end")
        fig.marks.append("</g>")
    fig.motion = "".join(css)
    fig.bottom = panels[1].top + panels[1].height + 28
    return fig.render()


def gates(lines: Lines) -> str:  # long-function: one figure, its text first
    """Figure 2: each novelty gate's Sharpe ratio less that of its shifts in time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    s = _summary(lines)
    rows = sorted((x for x in lines if "gates" in x), key=lambda r: r["gates"]["M"]["gap"] or 0.0)
    beat = {k: s[k]["beat random"] for k in "MO"}
    fig = Figure(
        [f"Against its own shifts in time, the market gate wins in {beat['M']} of {len(rows)} "
         "strategies",
         f"and the strategy's own gate in {beat['O']}"],
        ["Each row is one strategy. The zero line is the median Sharpe ratio of the gate's "
         "shifts in time.",
         "Bar: their 5th to 95th percentile. Dot: the novelty gate. Ring: its control, a gate "
         "on the level"],
        f"Two panels of {len(rows)} rows. The mean of the dots is "
        f"{s['M']['gap']['mean']:+.3f} for the market gate and {s['O']['gap']['mean']:+.3f} for "
        "the strategy's own. Most dots lie inside their bars.",
    )  # fmt: skip
    span, top, height = (-0.5, 0.5), fig.body_top + 30, ROW * len(rows)
    panels = columns(fig, 2, 30, top, height, span, (0, len(rows)), gap=50, right=20)
    for panel, k, c in zip(panels, "MO", "VS", strict=True):
        panel.head(f"{k}: {NAMES[k]}, with {NAMES[c]} as control")
        panel.grid_x([-0.5, -0.25, 0.0, 0.25, 0.5], 2)
        panel.vertical(0.0, "line sneutral")
        for i, r in enumerate(rows):
            g, y = r["gates"][k], panel.top + (i + 0.5) * ROW
            ratios = [a for a, _ in g["random"]]
            if not ratios:
                continue
            middle = _quantile(ratios, 0.5)
            ends = [_quantile(ratios, q) - middle for q in (0.05, 0.95)]
            fig.line(panel.x(max(ends[0], span[0])), y, panel.x(min(ends[1], span[1])), y,
                     "line sneutral")  # fmt: skip
            for gate, cls in ((c, "open sc2"), (k, "fc1")):
                at = r["gates"][gate]["sharpe"] - middle
                fig.dot(panel.x(min(max(at, span[0]), span[1])), y, 2.2, cls)
        panel.x_title("Sharpe ratio less the shifts' median")
    fig.legend(top + height + 46, [("fc1", "novelty gate"), ("fneutral", "shifts in time"),
                                   ("fc2", "level gate (ring)")])  # fmt: skip
    fig.bottom = top + height + 56
    return fig.render()


def analogs(lines: Lines) -> str:  # long-function: one figure, its text first
    """Figure 3: the analog forecast's CRPS skill, against two baselines.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [
        x
        for x in lines
        if x.get("score") == "crps" and x["horizon"] == 1 and x["forecast"] == "analog"
    ]
    names = list(dict.fromkeys(r["analog"] for r in rows))
    found = {(r["analog"], r["against"]): r for r in rows}
    past, scaled = found["panel", "past"], found["panel", "scaled"]
    fig = Figure(
        [f"Analogs beat all past returns by {100 * past['skill']:.1f}% at one day",
         f"but not past returns rescaled to today's volatility ({100 * scaled['skill']:+.1f}%)"],
        ["The share by which the analog forecast lowers a baseline's CRPS, one day ahead, with "
         "95% intervals.",
         "Right of zero, the analogs are better"],
        f"Two panels with a row for each of {len(names) - 1} tickers and one for the panel. On "
        "the left most intervals are above zero. On the right most dots are near or below it.",
    )  # fmt: skip
    ends = [100 * r[e] for r in rows if r["against"] != "random" for e in ("low", "high")]
    span = (math.floor(min(ends)), math.ceil(max(ends)))
    top, height = fig.body_top + 30, 18.0 * len(names)
    panels = columns(fig, 2, 90, top, height, span, (0, len(names)), gap=30, right=20)
    titles = {"past": "Against all past returns", "scaled": "Against rescaled past returns"}
    for panel, base in zip(panels, titles, strict=True):
        panel.head(titles[base])
        panel.grid_x([x for x in range(span[0], span[1] + 1) if x % 2 == 0], 0)
        panel.vertical(0.0, "line sneutral")
        for i, name in enumerate(names):
            r, y = found[name, base], panel.top + (i + 0.5) * 18
            cls = "c3" if name == "panel" else "c1"
            fig.line(panel.x(100 * r["low"]), y, panel.x(100 * r["high"]), y, f"line s{cls}")
            fig.dot(panel.x(100 * r["skill"]), y, 4.5 if name == "panel" else 3, f"f{cls}")
            if base == "past":
                fig.text(panel.left - 8, y + 4, name, "small", "end")
        panel.x_title("CRPS skill, %")
    fig.bottom = top + height + 44
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (closures, gates, analogs)}
