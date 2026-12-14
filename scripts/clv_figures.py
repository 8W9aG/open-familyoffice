"""The closing-line-value paper's figures, from its recorded results (#33).

``scripts/paper_figures.py`` registers each one, so its test draws them again and fails if
a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402

CLV = Path(__file__).resolve().parents[1] / "papers" / "closing-line-value"
CYCLE = "9s"  # the animated figure's loop
# Each taken price's colour class and name, the same in every figure.
SOURCES = (("PS", "c1", "Pinnacle's price"), ("B365", "c2", "Bet365's price"),
           ("best", "c3", "best listed price"))  # fmt: skip


def calibration(lines: list[dict]) -> str:
    """Figure 1, animated: realised return against the return the closing line expects.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    slopes = {c["source"]: c for c in lines if c["experiment"] == "slope" and c["subset"] == "all"}
    data = next(c for c in lines if c["experiment"] == "data")
    fig = Figure(
        [f"Bets earn what the closing line says: slope {slopes['PS']['slope']:.2f}, "
         f"95% interval {slopes['PS']['slope_ci'][0]:.2f} to {slopes['PS']['slope_ci'][1]:.2f}"],
        [f"Mean return of {data['bets']:,} bets at three prices on {data['with_closing']:,} "
         "football matches, 2012–2025,",
         "against the mean e^CLV − 1 that Pinnacle's closing odds expect, by bin, 95% intervals"],
        "A scatter plot. For each bin of closing line value and each of three taken prices, the "
        "realised mean return against the return the closing line expects, near the diagonal.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 70, fig.body_top + 20, 300, (-0.3, 0.35), (-0.33, 0.42))
    panel.grid_y([-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3, 0.4], 1)
    panel.grid_x([-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3], 1)
    panel.x_title("expected return, e^CLV − 1")
    panel.curve([-0.3, 0.35], [-0.3, 0.35], "dip")  # the line of a perfect forecast
    starts = [0.0, 30.0, 60.0]
    styles = [reveal(f"s{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (source, cls, _) in enumerate(SOURCES):
        fig.marks.append(f'<g class="s{k}">')
        offset = (k - 1) * 0.004  # keeps the three sources' marks apart
        for cell in (c for c in lines if c["experiment"] == "calibration"
                     and c["source"] == source):  # fmt: skip
            x = cell["expected"] + offset
            fig.line(panel.x(x), panel.y(cell["ci"][0]), panel.x(x), panel.y(cell["ci"][1]),
                     f"line s{cls}")  # fmt: skip
            fig.dot(panel.x(x), panel.y(cell["realised"]), 3.5, f"f{cls}")
        fig.marks.append("</g>")
    below = panel.top + panel.height
    for (cls, css), (_, _, name) in zip(counter("n", starts, CYCLE), SOURCES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 50, f"adding: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 76, [(f"f{c}", n) for _, c, n in SOURCES])
    fig.bottom += 70
    return fig.render()


def bettors(lines: list[dict]) -> str:
    """Figure 2: how well this season's CLV and return rank next season's return.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["experiment"] == "bettors"]
    fig = Figure(
        ["Across kinds of rule, CLV ranks next season's return better than past return does.",
         "Within one kind of rule in one league, neither does"],
        ["Rank correlation with next season's return, per rule and league, 95% intervals over",
         "leagues. Left: all rules. Right: within each kind of rule in each league"],
        "Two bar groups. For rules with at least 50 and at least 200 bets, the rank "
        "correlation of next season's return with this season's CLV and with this season's "
        "return, across all rules and within each kind of rule in each league.",
    )  # fmt: skip
    panels = columns(fig, 2, 70, fig.body_top + 30, 220, (-0.5, 1.5), (-0.15, 0.4))
    for i, (panel, within) in enumerate(zip(panels, (False, True), strict=True)):
        panel.grid_y([-0.1, 0, 0.1, 0.2, 0.3, 0.4], 1, labels=i == 0)
        panel.horizontal(0, "dip")
        panel.head("all rules" if not within else "within kind and league")
        for x, least in enumerate((50, 200)):
            cell = next(c for c in cells if c["within_family"] == within
                        and c["least_bets"] == least)  # fmt: skip
            fig.text(panel.x(x), panel.top + panel.height + 15, f"≥ {least} bets", "small",
                     "middle")  # fmt: skip
            for dx, key, cls in ((-0.18, "clv", "c1"), (0.18, "return", "c2")):
                value, (low, high) = cell[f"rho_{key}"], cell[f"rho_{key}_ci"]
                top = panel.y(max(value, 0))
                fig.bar(panel.x(x + dx) - 14, top, 28, abs(panel.y(0) - panel.y(value)),
                        f"f{cls}")  # fmt: skip
                fig.line(panel.x(x + dx), panel.y(low), panel.x(x + dx), panel.y(high),
                         "line sneutral")  # fmt: skip
    fig.legend(panels[0].top + panels[0].height + 50,
               [("fc1", "this season's CLV"), ("fc2", "this season's return")])  # fmt: skip
    fig.bottom += 40
    return fig.render()


def slopes(lines: list[dict]) -> str:
    """Figure 3: the slope of profit on e^CLV − 1 in each market and against each close (#793).

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    main = {c["source"]: c for c in lines if c["experiment"] == "slope" and c["subset"] == "all"}
    markets = {(c["market"], c["source"]): c for c in lines if c["experiment"] == "market"
               and c["part"] == "slope"}  # fmt: skip
    closes = {(c["close"], c["source"]): c for c in lines if c["experiment"] == "reference"
              and c["part"] == "slope"}  # fmt: skip
    groups = [("home/draw/away", lambda s: main[s]), ("over/under 2.5", lambda s: markets["ou", s]),
              ("Asian handicap", lambda s: markets["ah", s]),
              ("2024/25, Pinnacle", lambda s: closes["PS", s]),
              ("2024/25, Betfair", lambda s: closes["BFE", s])]  # fmt: skip
    ou = markets["ou", "PS"]
    fig = Figure(
        [f"CLV predicts over/under profit too, with a slope of {ou['slope']:.2f}, above 1.",
         "The Asian handicap and 2024/25 slopes are less precise, and each interval holds 1"],
        ["The slope of a bet's profit on its e^CLV − 1, at three prices, with 95% intervals over",
         "match dates. A slope of 1 is an unbiased close. 2024/25 compares two closes"],
        "Dots with interval lines. For each market and closing price, the slope of profit on "
        "the return the close expects, at Pinnacle's, Bet365's and the best listed price.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 70, fig.body_top + 20, 260, (-0.5, len(groups) - 0.5), (0, 1.6))
    panel.grid_y([0, 0.4, 0.8, 1.2, 1.6], 1)
    panel.horizontal(1, "dip")  # an unbiased close
    for x, (name, cell) in enumerate(groups):
        fig.text(panel.x(x), panel.top + panel.height + 15, name, "small", "middle")
        for k, (source, cls, _) in enumerate(SOURCES):
            c = cell(source)
            at = panel.x(x + (k - 1) * 0.2)
            fig.line(at, panel.y(c["slope_ci"][0]), at, panel.y(min(c["slope_ci"][1], 1.6)),
                     f"line s{cls}")  # fmt: skip
            fig.dot(at, panel.y(c["slope"]), 3.5, f"f{cls}")
    fig.legend(panel.top + panel.height + 45, [(f"f{c}", n) for _, c, n in SOURCES])
    fig.bottom += 30
    return fig.render()


def stale(lines: list[dict]) -> str:
    """Figure 4: the shortfall at large CLV, by the gap to the second-best price (#793).

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["experiment"] == "stale"]
    by_gap = [c for c in cells if c["gap"] is not None]
    second = next(c for c in cells if c["gap"] is None)
    alone = by_gap[-1]
    fig = Figure(
        [f"Where the best price stands alone, it returns {alone['shortfall'] * 100:.1f} points "
         "less than its CLV implies,", "against about 2 points elsewhere"],
        ["Bets with a CLV above 0.05, by the gap ln(best / second best), and at the second-best",
         "price. Expected e^CLV − 1 (grey) and realised return (blue), 95% intervals"],
        "Bars by bin of the gap between the best and the second-best price. In each bin, the "
        "expected and the realised return of best-price bets with a CLV above 0.05, and the "
        "same for the second-best price.",
    )  # fmt: skip
    groups = [*by_gap, second]
    (panel,) = columns(fig, 1, 70, fig.body_top + 20, 240, (-0.5, len(groups) - 0.5), (0, 0.2))
    panel.grid_y([0, 0.05, 0.1, 0.15, 0.2], 2)
    for x, c in enumerate(groups):
        low, high = c["gap"] or (None, None)
        name = ("second best" if c["gap"] is None else f"gap ≥ {low:.2f}" if high is None
                else f"{low:.2f} to {high:.2f}")  # fmt: skip
        fig.text(panel.x(x), panel.top + panel.height + 15, name, "small", "middle")
        fig.text(panel.x(x), panel.top + panel.height + 29, f"{c['bets']:,} bets", "small",
                 "middle")  # fmt: skip
        for dx, value, cls in ((-0.17, c["expected"], "fneutral"), (0.17, c["realised"], "fc1")):
            fig.bar(panel.x(x + dx) - 14, panel.y(value), 28, panel.y(0) - panel.y(value), cls)
        fig.line(panel.x(x + 0.17), panel.y(c["ci"][0]), panel.x(x + 0.17), panel.y(c["ci"][1]),
                 "line sneutral")  # fmt: skip
    fig.legend(panel.top + panel.height + 55, [("fneutral", "expected, e^CLV − 1"),
                                                ("fc1", "realised return")])  # fmt: skip
    fig.bottom += 40
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {CLV / "media" / f"{d.__name__}.svg": d for d in (calibration, bettors, slopes, stale)}
