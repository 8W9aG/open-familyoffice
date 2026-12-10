"""The figures of the paper on ``crypto-vol-managed-variance`` (#2501), from its results.

``scripts/cryptovol_variance_experiments.py`` writes the results. ``scripts/paper_figures.py``
registers each figure, so its test draws them again and fails if a file differs from the
results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import CYCLE, HOLD, _wealth_panels, _year_pieces  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-vol-managed-variance"
# Each series of the wealth figure: its key in the results, its colour and its label.
SERIES = (("rule-net", "c1", "Variance"), ("parent-matched", "c2", "Volatility at 47%"),
          ("parent-net", "neutral", "Volatility"))  # fmt: skip
SCALES = (("variance", "c1", "variance scale"), ("volatility", "c2", "volatility scale"))


def _one(lines: list[dict[str, Any]], experiment: str) -> dict[str, Any]:
    """The one line of an experiment.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == experiment)


def _runs(lines: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Each run's measures, by its name.

    Args:
        lines: The paper's results.

    Returns:
        The runs.
    """
    return {x["name"]: x for x in lines if x["experiment"] == "run"}


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: wealth and drawdown of the two scales at the same risk, by year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves, runs = _one(lines, "curves"), _runs(lines)
    rule, same = runs["rule-net"], runs["parent-matched"]
    fig = Figure(
        [f"At the same risk, the volatility scale ends with {same['total'] + 1:.0f}× and falls "
         f"{same['max_dd']:.0%} at worst;",
         f"the variance scale ends with {rule['total'] + 1:.0f}× and falls {rule['max_dd']:.0%}"],
        ["Wealth of 1 (log scale, top) and the fall from its last peak (bottom), net of costs.",
         f"Both scales at a mean exposure of {rule['mean_gross']:.0%}, and the volatility scale "
         "in full; 2016 to 2026, weekly"],
        "Two stacked line charts over 2016 to 2026, built up one year at a time. The top shows "
        "the wealth of the variance scale, of the volatility scale at the same mean exposure, "
        "and of the volatility scale in full, on a log scale. The bottom shows each one's "
        "drawdown. The variance scale falls less in 2018 and 2022, and more from late 2025.",
    )  # fmt: skip
    top, low = _wealth_panels(fig, curves, SERIES)
    years = list(range(int(curves["rule-net"][0][0][:4]), int(curves["rule-net"][-1][0][:4]) + 1))
    starts = [HOLD * i / len(years) for i in range(len(years))]
    styles = [reveal(f"y{i}", at, CYCLE) for i, at in enumerate(starts)]
    _year_pieces(fig, curves, top, low, years, SERIES)
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(top.left + 8, top.top + 34, f"to the end of {year}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(low.top + low.height + 42, [(f"f{c}", lbl) for _, c, lbl in SERIES])
    fig.bottom = low.top + low.height + 52
    return fig.render()


def sweep(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 2: the Sharpe ratio and the drawdown of both scales against their realised risk.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    pts = [x for x in lines if x["experiment"] == "sweep"]
    same = _one(lines, "same_risk")
    var, vol, risk = same["variance_scale"], same["volatility_scale"], same["rule_volatility"]
    fig = Figure(
        [f"At the variance rule's {risk:.1%} volatility, the volatility scale "
         f"has a Sharpe ratio of {vol['excess_sharpe']:.2f},",
         f"not {var['excess_sharpe']:.2f}, and a drawdown of {vol['max_dd']:.0%}, not "
         f"{var['max_dd']:.0%}"],
        ["Each scale at targets of 20% to 80% volatility (squared for the variance scale), net "
         "of costs.",
         "Left: Sharpe ratio over bills. Right: maximum drawdown. Ringed: the registered rules; "
         "a diagnostic, not trials"],
        "Two line charts against the realised volatility of each run, from about 12% to 69%. "
        "Each has one line for the variance scale and one for the volatility scale, with a dot "
        "at each target. The volatility scale's line lies above in the Sharpe ratio and below "
        "in the drawdown over most of the range.",
    )  # fmt: skip
    hi = math.ceil(max(p["volatility"] for p in pts) * 10) / 10
    left, right = columns(fig, 2, 68, fig.body_top + 28, 220, (0.0, hi), (0.9, 1.2))
    left.grid_y([0.9, 1.0, 1.1, 1.2], 1)
    left.grid_x([v / 10 for v in range(0, int(hi * 10) + 1, 2)], 1)
    left.head("Sharpe ratio over bills")
    left.x_title("realised volatility")
    right_p = Panel(fig, (right.left, right.top, right.width, right.height), (0.0, hi),
                    (0.0, 1.0))  # fmt: skip
    right_p.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    right_p.grid_x([v / 10 for v in range(0, int(hi * 10) + 1, 2)], 1)
    right_p.head("Maximum drawdown")
    right_p.x_title("realised volatility")
    for scale, cls, _ in SCALES:
        mine = sorted((p for p in pts if p["scale"] == scale), key=lambda p: p["volatility"])
        for panel, key in ((left, "excess_sharpe"), (right_p, "max_dd")):
            fig.path([(panel.x(p["volatility"]), panel.y(p[key])) for p in mine], f"line s{cls}")
            for p in mine:
                if p["target_vol"] == 0.4:  # the registered target of each scale
                    fig.dot(panel.x(p["volatility"]), panel.y(p[key]), 7.5, f"open s{cls}")
                fig.dot(panel.x(p["volatility"]), panel.y(p[key]), 3.5, f"f{cls}")
    # The volatility scale read at the variance rule's own risk.
    for panel, key in ((left, "excess_sharpe"), (right_p, "max_dd")):
        panel.vertical(risk, "dip")
        fig.dot(panel.x(risk), panel.y(vol[key]), 4.5, "fc2")
    fig.legend(left.top + left.height + 46, [(f"f{c}", lbl) for _, c, lbl in SCALES])
    fig.bottom += 40
    return fig.render()


def thirds(lines: list[dict[str, Any]]) -> str:
    """Figure 3: each scale's exposure and share of risk in each third of the quarters.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in lines if x["experiment"] == "third"]
    calm, wild = rows[0], rows[-1]
    fig = Figure(
        [f"The variance scale put {calm['risk_share']:.0%} of its risk in the calmest third of "
         f"quarters, against {calm['parent_risk_share']:.0%},",
         f"but that third paid {calm['pay']:.2f} per unit of risk, against {wild['pay']:.2f} in "
         "the most volatile third"],
        ["The quarters in thirds by the book's trailing 90-day volatility. Left: each scale's "
         "mean exposure",
         "after the rebalance. Right: each scale's share of its summed quarterly variance"],
        "Two grouped bar charts over the three thirds of the quarters, from calm to volatile. "
        "In each third, one bar is the variance scale and one the volatility scale. The "
        "variance scale's exposure and its share of risk fall faster from calm to volatile.",
    )  # fmt: skip
    left, right = columns(fig, 2, 68, fig.body_top + 28, 220, (-0.5, 2.5), (0.0, 1.0))
    for panel, head, keys in (
        (left, "Mean exposure", ("exposure", "parent_exposure")),
        (right, "Share of risk", ("risk_share", "parent_risk_share")),
    ):
        panel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
        panel.head(head)
        for i, row in enumerate(rows):
            for k, (key, (_, cls, _)) in enumerate(zip(keys, SCALES, strict=True)):
                x = panel.x(i) - 22 + 24 * k
                fig.bar(x, panel.y(row[key]), 20, panel.y(0) - panel.y(row[key]), f"f{cls}")
                fig.text(x + 10, panel.y(row[key]) - 4, f"{row[key]:.0%}", "small", "middle")
            label = ("calm", "middle", "volatile")[i]
            fig.text(panel.x(i), panel.top + panel.height + 14, label, "small", "middle")
            fig.text(panel.x(i), panel.top + panel.height + 27, f"{row['prior_vol']:.0%} vol.",
                     "small", "middle")  # fmt: skip
    fig.legend(left.top + left.height + 50, [(f"f{c}", lbl) for _, c, lbl in SCALES])
    fig.bottom += 44
    return fig.render()
