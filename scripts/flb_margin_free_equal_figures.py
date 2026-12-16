"""The figures of the paper on ``football-flb-margin-free-equal`` (#3172).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/football-flb-margin-free-equal/results.jsonl``.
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

PAPER = Path(__file__).resolve().parents[1] / "papers" / "football-flb-margin-free-equal"
CYCLE = "10s"  # the animated figure's loop
STAGES = (0.0, 25.0, 50.0, 75.0)  # when each stage of Figure 1 shows, in percent of the loop
PORTUGAL = "football-flb-calibration-portugal"
ENGLAND = "football-flb-calibration-margin-free-england"
SOUTH = "football-flb-calibration-margin-free"
# Each series' class and short label, in the order of Figure 1's stages after the mix.
SLEEVES = ((PORTUGAL, "sc2", "fc2", "Portugal"), (ENGLAND, "sc3", "fc3", "England"),
           (SOUTH, "sneutral", "fneutral", "Italy, Spain, Greece"))  # fmt: skip


def _line(lines: list[dict[str, Any]], experiment: str, **match: Any) -> dict[str, Any]:
    """The first line of an experiment whose fields match.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.
        **match: Fields that the line must have, with their values.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == experiment
                and all(x.get(k) == v for k, v in match.items()))  # fmt: skip


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the mix and the bills, then each sleeve alone.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    w = _line(lines, "wealth")
    cols, rows = w["columns"], w["rows"]
    end = {c: rows[-1][i + 1] for i, c in enumerate(cols)}
    runs = {r: _line(lines, "run", run=r) for r in ("portfolio", *(s for s, *_ in SLEEVES))}
    fig = Figure(
        [f"A third in each sleeve grew the bankroll {end['portfolio'] - 1:.0%}, with a largest "
         f"fall of {-runs['portfolio']['max drawdown']:.0%}.",
         f"The Portuguese sleeve alone grew it {end[PORTUGAL] - 1:.0%}, with a largest fall of "
         f"{-runs[PORTUGAL]['max drawdown']:.0%}"],
        ["Wealth from 1, at each month's end from March 2002: the equal-weight mix, each",
         "sleeve alone on the mix's calendar, and three-month bills"],
        f"Five lines from 2002 to 2026. Bills end at {end['bills']:.2f}. The mix ends at "
        f"{end['portfolio']:.2f}, with a largest fall of "
        f"{-runs['portfolio']['max drawdown']:.0%}. The Portuguese sleeve ends at "
        f"{end[PORTUGAL]:.2f}, the English sleeve at {end[ENGLAND]:.2f}, and the sleeve of "
        f"Italy, Spain and Greece at {end[SOUTH]:.2f}, with largest falls of "
        f"{-runs[PORTUGAL]['max drawdown']:.0%}, {-runs[ENGLAND]['max drawdown']:.0%} and "
        f"{-runs[SOUTH]['max drawdown']:.0%}. The figure adds the sleeves one at a time.",
    )  # fmt: skip
    values = [v for r in rows for v in r[1:]]
    high = math.ceil(max(values) * 2) / 2
    low = math.floor(min(values) * 5) / 5
    panel = Panel(fig, (68, fig.body_top + 40, 520, 230), (_year(rows[0][0]), 2026.5),
                  (low, high))  # fmt: skip
    panel.grid_y([k / 2 for k in range(math.ceil(low * 2), int(high * 2) + 1)], 1)
    panel.head("Wealth, from 1")
    for year in range(2005, 2027, 5):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    fig.motion = _stages(fig, panel, cols, rows)
    fig.legend(panel.top + panel.height + 44,
               [("fc1", "Equal-weight mix"), *((f, label) for _, _, f, label in SLEEVES),
                ("fwash", "Bills")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def _stages(fig: Figure, panel: Panel, cols: list[str], rows: list[list[Any]]) -> str:
    """Draw Figure 1's four stages, each in a group that the motion reveals in turn.

    Args:
        fig: The figure.
        panel: The wealth panel.
        cols: The wealth line's columns.
        rows: Its monthly rows.

    Returns:
        The motion's CSS.
    """
    styles = [reveal(f"s{i}", at, CYCLE) for i, at in enumerate(STAGES)]
    right = panel.x(2026.5) + 6
    xs = [_year(r[0]) for r in rows]
    groups = (("portfolio", "sc1", "Mix"), *((s, c, label) for s, c, _, label in SLEEVES))
    for i, (name, cls, label) in enumerate(groups):
        k = cols.index(name) + 1
        fig.marks.append(f'<g class="s{i}">')
        if name == "portfolio":
            b = cols.index("bills") + 1
            panel.curve(xs, [r[b] for r in rows], "line swash")
            fig.text(right, panel.y(rows[-1][b]) + 12, "Bills", "small")
        panel.curve(xs, [r[k] for r in rows], f"line {cls}")
        fig.text(right, panel.y(rows[-1][k]) + 4, label.split(",")[0], "small")
        fig.marks.append("</g>")
    labels = ("1 of 4: the mix", "2 of 4: Portugal alone", "3 of 4: England alone",
              "4 of 4: Italy, Spain and Greece alone")  # fmt: skip
    for (cls, css), label in zip(counter("n", list(STAGES), CYCLE), labels, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, panel.top - 24, label, "small")
        fig.marks.append("</g>")
    return "".join(styles)


def weights(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the Sharpe ratio of a fixed mix against the Portuguese sleeve's weight.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curve = _line(lines, "curve")["rows"]
    mixes = _line(lines, "mixes")
    named = {r["mix"]: r for r in mixes["rows"]}
    alone = named["Portugal alone"]["sharpe"]
    top = max(curve, key=lambda r: r[1])
    fig = Figure(
        [f"Equal weights give a Sharpe ratio of {named['equal']['sharpe']:.2f}, below the "
         f"Portuguese sleeve's {alone:.2f}.",
         f"The best fixed weight beats that sleeve by only {top[1] - alone:.2f}"],
        ["The Sharpe ratio over bills of fixed weights, set on each date, against the weight",
         "of the Portuguese sleeve; the other two sleeves share the rest equally"],
        "A curve that rises from "
        f"{curve[0][1]:.2f} at a Portuguese weight of 0 to a peak of {top[1]:.2f} at "
        f"{top[0]:.2f}, then falls to {curve[-1][1]:.2f} at 1. Marked points: "
        + "; ".join(f"{k} at weight {r['weights'][PORTUGAL]:.2f}, Sharpe ratio "
                    f"{r['sharpe']:.2f}" for k, r in named.items())
        + f". A dashed line at {mixes['bound']:.2f} is the bound for uncorrelated sleeves.",
    )  # fmt: skip
    hi = math.ceil(mixes["bound"] * 10) / 10
    panel = Panel(fig, (68, fig.body_top + 28, 500, 250), (0.0, 1.0), (0.0, hi))
    panel.grid_x([k / 5 for k in range(6)], 1)
    panel.grid_y([k / 5 for k in range(int(hi * 5) + 1)], 1)
    panel.head("Sharpe ratio over bills, a year")
    panel.horizontal(mixes["bound"], "line swash")
    fig.text(panel.x(0.02), panel.y(mixes["bound"]) - 6,
             "Bound for uncorrelated sleeves, √(ΣS²)", "small")  # fmt: skip
    panel.curve([r[0] for r in curve], [r[1] for r in curve], "line sneutral")
    marks = (("equal", "fc1", "Equal (the portfolio)"),
             ("inverse volatility", "fneutral", "Inverse volatility"),
             ("hindsight best", "open sneutral", "Best in hindsight"),
             ("Portugal alone", "fc2", "Portugal alone"))  # fmt: skip
    for key, cls, _ in marks:
        r = named[key]
        fig.dot(panel.x(r["weights"][PORTUGAL]), panel.y(r["sharpe"]), 6, cls)
    panel.x_title("Weight of the Portuguese sleeve")
    fig.legend(panel.top + panel.height + 52, [(c, label) for _, c, label in marks])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def shares(lines: list[dict[str, Any]]) -> str:
    """Figure 3: each sleeve's share of the mix's risk and of its return.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    s = _line(lines, "shares")
    total = sum(s["return"].values())
    rows = [(label, s["risk"][name], s["return"][name] / total) for name, *_, label in SLEEVES]
    fig = Figure(
        [f"Italy, Spain and Greece carry {rows[2][1]:.0%} of the mix's risk and earn "
         f"{rows[2][2]:.0%} of its return.",
         f"Portugal carries {rows[0][1]:.0%} of the risk and earns {rows[0][2]:.0%}"],
        ["Each sleeve's share of the variance of the equal-weight mix's excess return, and",
         "its share of the mix's mean return, over the whole record"],
        "Paired bars for three sleeves. "
        + "; ".join(f"{label}: {risk:.0%} of the risk, {ret:.0%} of the return"
                    for label, risk, ret in rows)
        + ".",
    )  # fmt: skip
    step = 56
    panel = Panel(fig, (170, fig.body_top + 24, 440, step * len(rows)), (0.0, 0.7),
                  (len(rows), 0))  # fmt: skip
    panel.grid_x([k / 10 for k in range(8)], 1)
    for i, (label, risk, ret) in enumerate(rows):
        y = panel.y(i + 0.5)
        fig.bar(panel.x(0.0), y - 18, panel.x(risk) - panel.x(0.0), 16, "fneutral")
        fig.bar(panel.x(0.0), y + 2, panel.x(ret) - panel.x(0.0), 16, "fc1")
        fig.text(panel.x(risk) + 6, y - 5, f"{risk:.0%}", "small")
        fig.text(panel.x(ret) + 6, y + 15, f"{ret:.0%}", "small")
        fig.text(panel.left - 10, y + 4, label, "small", "end")
    panel.x_title("Share of the mix")
    fig.legend(panel.top + panel.height + 52, [("fneutral", "Share of the risk"),
                                               ("fc1", "Share of the return")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


FIGURES = {
    PAPER / "media" / "wealth.svg": wealth,
    PAPER / "media" / "weights.svg": weights,
    PAPER / "media" / "shares.svg": shares,
}
