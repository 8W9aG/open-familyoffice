"""The figures of the paper on regime-switching portfolios (#3126), from its results.

``scripts/regime_switching_study.py report`` writes the results. ``scripts/paper_figures.py``
registers each figure here, so its test draws them again and fails if a file differs.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "regime-switching-portfolios"
CYCLE = "9s"  # the animated figure's loop
HOLD = 75.0  # the share of the loop, in percent, when the last row shows; the rest holds it
PAIR_NAMES = {"equities-gold": "SPY or gold", "momentum-credit": "momentum or credit"}
CONDITION_NAMES = {"vix": "VIX z-score above 1", "trend": "SPY below its 200-day mean",
                   "markov": "Markov condition 2 or 3", "vix blend": "blend on the VIX z-score",
                   "trend blend": "blend on SPY's 200-day gap",
                   "markov blend": "blend on not the calmest"}  # fmt: skip
MIXES = (("equal", "open sc2", "equal weights"), ("matched", "open sc3", "matched weights"),
         ("inverse volatility", "open sneutral", "inverse volatility"))  # fmt: skip
SHORT_PAIRS = {"equities-gold": "SPY or gold", "momentum-credit": "momentum or credit"}
SHORT_CONDITIONS = {"vix": "VIX", "trend": "SPY trend", "markov": "Markov"}
ROW = 34.0  # pixels for each regime portfolio in Figures 1 and 2


def _of(lines: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    """The rows of one kind.

    Args:
        lines: The paper's results.
        kind: The kind.

    Returns:
        The rows, in the file's order.
    """
    return [x for x in lines if x["kind"] == kind]


def _ordered(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The rows of the regime portfolios, the six switches first and then the six blends.

    Args:
        rows: Rows with a condition, in the file's order.

    Returns:
        The rows, each group in the file's order.
    """
    return sorted(rows, key=lambda r: r["condition"].endswith(" blend"))


def _label(row: dict[str, Any]) -> str:
    """A regime portfolio's name in the figures.

    Args:
        row: A row with a pair and a condition.

    Returns:
        The name.
    """
    return f"{PAIR_NAMES[row['pair']]}: {CONDITION_NAMES[row['condition']]}"


def _static(lines: list[dict[str, Any]], pair: str, condition: str) -> dict[str, float]:
    """The Sharpe ratio of each static mix of a regime portfolio's pair.

    Args:
        lines: The paper's results.
        pair: The pair.
        condition: The condition, which names the matched mix.

    Returns:
        Each mix's ratio, by the names of :data:`MIXES`.
    """
    runs = {r["variant"]: r["sharpe"] for r in _of(lines, "run") if r["pair"] == pair}
    return {"equal": runs["equal"], "matched": runs[f"{condition} matched"],
            "inverse volatility": runs["inverse volatility"]}  # fmt: skip


def shifts(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 1, animated: each regime portfolio against its random shifts and static mixes.

    The rows appear one at a time, so a reader sees each switch's place in its own null.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _ordered(_of(lines, "random"))
    below = sum(r["sharpe"] < _static(lines, r["pair"], r["condition"])["equal"] for r in rows)
    above = sum(r["sharpe"] > r["hi"] for r in rows)
    fig = Figure(
        [f"{below} of {len(rows)} regime portfolios trail the equal mix of the same two sleeves,",
         f"and {above} of {len(rows)} beat the 95th percentile of their own switches moved in "
         "time"],
        ["Net Sharpe ratio over bills, 1993-2026. Bar: 5th to 95th percentile of 100 random "
         "shifts of the",
         "portfolio's own switches; tick: their median; dot: the regime portfolio; rings: two "
         "static mixes"],
        f"{len(rows)} rows, one for each regime portfolio: six switches, then six blends. In "
        f"{below} rows the dot is left of the ring of the equal mix. In {len(rows) - above} "
        "rows it is inside the bar of its random shifts. In the two rows of the SPY trend on "
        "the momentum and credit pair, the dot is right of the bar and of every ring.",
    )  # fmt: skip
    values = [
        v
        for r in rows
        for v in (
            r["sharpe"],
            r["lo"],
            r["hi"],
            *_static(lines, r["pair"], r["condition"]).values(),
        )
    ]
    # The axis also holds inverse volatility, so Figures 1 and 2 keep one scale of ratios.
    span = (math.floor(min(values) * 10) / 10, math.ceil(max(values) * 10) / 10)
    top = fig.body_top + 22
    panel = Panel(fig, (300, top, 430, ROW * len(rows)), span, (0, len(rows)))
    ticks = [round(span[0] + 0.1 * i, 1) for i in range(round((span[1] - span[0]) * 10) + 1)]
    panel.grid_x(ticks, 1)
    starts = [HOLD * i / len(rows) for i in range(len(rows))]
    fig.motion = "".join(reveal(f"r{i}", at, CYCLE) for i, at in enumerate(starts))
    for i, r in enumerate(rows):
        y = panel.top + (i + 0.5) * ROW
        fig.marks.append(f'<g class="r{i}">')
        fig.text(panel.left - 10, y + 4, _label(r), "small", "end")
        fig.line(panel.x(r["lo"]), y, panel.x(r["hi"]), y, "line sneutral")
        fig.line(panel.x(r["median"]), y - 5, panel.x(r["median"]), y + 5, "line sneutral")
        for name, cls, _text in MIXES[:2]:  # inverse volatility is in Figure 2 alone
            fig.dot(panel.x(_static(lines, r["pair"], r["condition"])[name]), y, 4, cls)
        fig.dot(panel.x(r["sharpe"]), y, 4.5, "fc1")
        fig.marks.append("</g>")
    panel.x_title("Sharpe ratio over bills, a year")
    legend_y = panel.top + panel.height + 52
    fig.legend(
        legend_y,
        [
            ("fc1", "regime portfolio"),
            ("fneutral", "random shifts"),
            ("fc2", "equal weights"),
            ("fc3", "matched weights"),
        ],
    )
    fig.bottom = legend_y + 6
    return fig.render()


def gaps(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 2: the gap between each regime portfolio's Sharpe ratio and each static mix's.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    names = {name for name, _cls, _text in MIXES}  # a blend's gap to its switch is in Table 4
    rows = [r for r in _of(lines, "versus") if r["mix"] in names]
    order = [(r["pair"], r["condition"]) for r in _ordered(_of(lines, "random"))]
    covers = sum(r["lo"] <= 0 <= r["hi"] for r in rows)
    negative = sum(r["gap"] < 0 for r in rows)
    fig = Figure(
        [f"{negative} of {len(rows)} gaps to a static mix are below zero,",
         f"but {covers} of the {len(rows)} intervals include zero"],
        ["Regime portfolio's Sharpe ratio minus the static mix's, with 95% intervals from a "
         "paired circular",
         "block bootstrap (63-day blocks, 2,000 draws). Each row has three marks, one for "
         "each mix"],
        f"{len(order)} groups of three intervals: six switches, then six blends. Most marks "
        "are left of zero; the three marks of the SPY trend on the momentum and credit pair "
        "are right of it, for the switch and for the blend.",
    )  # fmt: skip
    lo = math.floor(min(r["lo"] for r in rows) * 10) / 10
    hi = math.ceil(max(r["hi"] for r in rows) * 10) / 10
    top = fig.body_top + 22
    panel = Panel(fig, (300, top, 430, ROW * len(order)), (lo, hi), (0, len(order)))
    panel.grid_x([round(lo + 0.1 * i, 1) for i in range(round((hi - lo) * 10) + 1)], 1)
    panel.vertical(0.0, "axis")
    for i, (pair, condition) in enumerate(order):
        y0 = panel.top + (i + 0.5) * ROW
        fig.text(panel.left - 10, y0 + 4, _label({"pair": pair, "condition": condition}),
                 "small", "end")  # fmt: skip
        for j, (name, cls, _text) in enumerate(MIXES):
            r = next(x for x in rows if (x["pair"], x["condition"], x["mix"])
                     == (pair, condition, name))  # fmt: skip
            y = y0 + (j - 1) * 8
            stroke = cls.split()[1]
            fig.line(panel.x(r["lo"]), y, panel.x(r["hi"]), y, f"line {stroke}")
            fig.dot(panel.x(r["gap"]), y, 3.2, stroke.replace("s", "f", 1))
    panel.x_title("Gap in Sharpe ratio over bills, a year")
    legend_y = panel.top + panel.height + 52
    fig.legend(legend_y, [(cls.split()[1].replace("s", "f", 1), text)
                          for _name, cls, text in MIXES])  # fmt: skip
    fig.bottom = legend_y + 6
    return fig.render()


def states(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 3: each sleeve's return over the bills in each state of each condition.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _of(lines, "states")
    more = sum(r["defence on"] > r["offence on"] for r in rows)
    fig = Figure(
        [f"In stress, the defensive sleeve earns more than the offensive one in {more} of "
         f"{len(rows)} cases,", "yet the switch trails the equal mix in all but one"],
        ["Each sleeve alone: mean return over bills a year, in percent, over the days that "
         "each condition",
         "calls stress (dark bar) and calm (light bar). Blue: offensive sleeve; orange: "
         "defensive"],
        f"Six groups, one for each pair and condition, each with four bars. In {more} groups "
        "the defensive sleeve's stress bar is above the offensive sleeve's. Under the VIX on "
        "the momentum and credit pair, the offensive sleeve's stress bar is the tallest.",
    )  # fmt: skip
    values = [100 * r[f"{s} {n}"] for r in rows for s in ("offence", "defence")
              for n in ("on", "off")]  # fmt: skip
    lo, hi = min(0.0, math.floor(min(values) / 5) * 5), math.ceil(max(values) / 5) * 5
    top = fig.body_top + 30
    panel = Panel(fig, (60, top, 670, 220), (0, len(rows)), (lo, hi))
    panel.grid_y([float(v) for v in range(int(lo), int(hi) + 1, 5)], 0)
    panel.horizontal(0.0, "axis")
    width = panel.width / len(rows)
    for i, r in enumerate(rows):
        left = panel.left + i * width + 10
        for j, (sleeve, state) in enumerate(
            (("offence", "on"), ("offence", "off"), ("defence", "on"), ("defence", "off"))
        ):
            v = 100 * r[f"{sleeve} {state}"]
            cls = ("fc1" if sleeve == "offence" else "fc2") + (" soft" if state == "off" else "")
            x = left + j * (width - 20) / 4 + (6 if sleeve == "defence" else 0)
            fig.bar(x, panel.y(0.0), (width - 32) / 4, panel.y(v) - panel.y(0.0), cls)
        fig.text(left + (width - 20) / 2, panel.top + panel.height + 16,
                 SHORT_PAIRS[r["pair"]], "small", "middle")  # fmt: skip
        fig.text(left + (width - 20) / 2, panel.top + panel.height + 30,
                 SHORT_CONDITIONS[r["condition"]], "small", "middle")  # fmt: skip
    legend_y = panel.top + panel.height + 58
    fig.legend(
        legend_y,
        [
            ("fc1", "offensive, stress"),
            ("fc1 soft", "offensive, calm"),
            ("fc2", "defensive, stress"),
            ("fc2 soft", "defensive, calm"),
        ],
    )
    fig.bottom = legend_y + 6
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (shifts, gaps, states)}
