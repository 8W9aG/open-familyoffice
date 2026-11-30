"""The NFL closing-line-value paper's figures, from its recorded results (#913).

``scripts/paper_figures.py`` registers each one, so its test draws them again and fails if
a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402

NFL = Path(__file__).resolve().parents[1] / "papers" / "closing-line-value-nfl"
CYCLE = "9s"  # the animated figure's loop
# Each market's colour class and name, the same in every figure.
MARKETS = (("moneyline", "c1", "money line"), ("line", "c2", "line, unmoved half points"),
           ("total", "c3", "total, unmoved half points"))  # fmt: skip
BOOKS = (("pinnacle", "Pinn."), ("bet365", "b365"), ("betr", "betr"))  # short, to fit


def calibration(lines: list[dict]) -> str:
    """Figure 1, animated: realised return against the return the closing line expects.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    money = next(c for c in lines if c["experiment"] == "slope" and c["market"] == "moneyline"
                 and c["subset"] == "all")  # fmt: skip
    data = next(c for c in lines if c["experiment"] == "data")
    fig = Figure(
        [f"NFL bets earn what the closing line says: money-line slope {money['slope']:.2f},",
         f"95% interval {money['slope_ci'][0]:.2f} to {money['slope_ci'][1]:.2f}"],
        [f"Mean return of {data['bets']:,} opening-price bets on {data['games_with_bets']:,} "
         "NFL games, 2014–2026, against",
         "the mean e^CLV − 1 that the same bookmaker's close expects, by bin, 95% intervals"],
        "A scatter plot. For each bin of closing line value in each market, the realised mean "
        "return against the return the closing line expects, near the diagonal.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 70, fig.body_top + 20, 300, (-0.32, 0.42), (-0.42, 0.48))
    panel.grid_y([-0.4, -0.2, 0, 0.2, 0.4], 1)
    panel.grid_x([-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3, 0.4], 1)
    panel.x_title("expected return, e^CLV − 1")
    panel.curve([-0.32, 0.42], [-0.32, 0.42], "dip")  # the line of a perfect forecast
    starts = [0.0, 30.0, 60.0]
    styles = [reveal(f"s{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (market, cls, _) in enumerate(MARKETS):
        fig.marks.append(f'<g class="s{k}">')
        offset = (k - 1) * 0.004  # keeps the markets' marks apart
        for cell in (c for c in lines if c["experiment"] == "calibration"
                     and c["market"] == market):  # fmt: skip
            x = cell["expected"] + offset
            fig.line(panel.x(x), panel.y(cell["ci"][0]), panel.x(x), panel.y(cell["ci"][1]),
                     f"line s{cls}")  # fmt: skip
            fig.dot(panel.x(x), panel.y(cell["realised"]), 3.5, f"f{cls}")
        fig.marks.append("</g>")
    below = panel.top + panel.height
    for (cls, css), (_, _, name) in zip(counter("n", starts, CYCLE), MARKETS, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 50, f"adding: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 76, [(f"f{c}", n) for _, c, n in MARKETS])
    fig.bottom += 70
    return fig.render()


def slopes(lines: list[dict]) -> str:
    """Figure 2: the money line's slope overall, by bookmaker, with Shin's method and by season.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    money = {c["subset"]: c for c in lines if c["experiment"] == "slope"
             and c["market"] == "moneyline"}  # fmt: skip
    seasons = sorted(s for s in money if s.isdigit())
    groups = ([("all", "all"), ("Shin", "shin")] + [(name, key) for key, name in BOOKS]
              + [(f"{s[2:]}", s) for s in seasons])  # fmt: skip
    low, high = -2.0, 3.5  # the axis; an interval past it is cut at the edge
    both = sum(money[s]["slope_ci"][0] <= 0 and money[s]["slope_ci"][1] >= 1 for s in seasons)
    fig = Figure(
        ["Over all seasons the money line's slope is near 1. One season is too few games:",
         f"{both} of {len(seasons)} seasons' intervals hold both 0 and 1"],
        ["The slope of a bet's profit on its e^CLV − 1, with 95% intervals over game dates.",
         "A slope of 1 is an unbiased close. Seasons by their first year; 26 is partial"],
        "Dots with interval lines. The money line's slope of profit on the return the close "
        "expects: overall, with Shin's method, for each bookmaker and for each season.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 70, fig.body_top + 20, 260, (-0.5, len(groups) - 0.5),
                       (low, high))  # fmt: skip
    panel.grid_y([-2, -1, 0, 1, 2, 3], 1)
    panel.horizontal(1, "dip")  # an unbiased close
    panel.horizontal(0, "dip")
    for x, (name, key) in enumerate(groups):
        c = money[key]
        fig.text(panel.x(x), panel.top + panel.height + 15, name, "small", "middle")
        cls = "c1" if key.isdigit() else "c2"
        fig.line(panel.x(x), panel.y(max(c["slope_ci"][0], low)), panel.x(x),
                 panel.y(min(c["slope_ci"][1], high)), f"line s{cls}")  # fmt: skip
        fig.dot(panel.x(x), panel.y(c["slope"]), 3.5, f"f{cls}")
    fig.legend(panel.top + panel.height + 45,
               [("fc2", "pooled: all, Shin's method, each bookmaker"),
                ("fc1", "one season")])  # fmt: skip
    fig.bottom += 30
    return fig.render()


def bettors(lines: list[dict]) -> str:
    """Figure 3: how well this season's CLV and return rank next season's return.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["experiment"] == "bettors"]
    lo, hi = next(c["rho_return_range"] for c in lines if c["experiment"] == "within-null"
                  and c["least_bets"] == 100)  # fmt: skip
    fig = Figure(
        ["Neither a rule's CLV nor its return ranks next season's return with any precision.",
         f"Within a rule, past return is below 0, at the edge of the null's {lo:.2f} to {hi:.2f}"],
        ["Rank correlation with next season's return, per rule and season, 95% intervals over",
         "seasons. Left: all rules. Right: each rule's own mean taken out"],
        "Two bar groups. For rules with at least 30 and at least 100 bets a season, the rank "
        "correlation of next season's return with this season's CLV and with this season's "
        "return, across rules and within each rule.",
    )  # fmt: skip
    panels = columns(fig, 2, 70, fig.body_top + 30, 220, (-0.5, 1.5), (-0.65, 0.5))
    for i, (panel, within) in enumerate(zip(panels, (False, True), strict=True)):
        panel.grid_y([-0.6, -0.4, -0.2, 0, 0.2, 0.4], 1, labels=i == 0)
        panel.horizontal(0, "dip")
        panel.head("all rules" if not within else "within each rule")
        for x, least in enumerate((30, 100)):
            cell = next(c for c in cells if c["within_rule"] == within
                        and c["least_bets"] == least)  # fmt: skip
            fig.text(panel.x(x), panel.top + panel.height + 15, f"≥ {least} bets", "small",
                     "middle")  # fmt: skip
            for dx, key, cls in ((-0.18, "clv", "c1"), (0.18, "return", "c2")):
                value, (lo, hi) = cell[f"rho_{key}"], cell[f"rho_{key}_ci"]
                top = panel.y(max(value, 0))
                fig.bar(panel.x(x + dx) - 14, top, 28, abs(panel.y(0) - panel.y(value)),
                        f"f{cls}")  # fmt: skip
                fig.line(panel.x(x + dx), panel.y(lo), panel.x(x + dx), panel.y(hi),
                         "line sneutral")  # fmt: skip
    fig.legend(panels[0].top + panels[0].height + 50,
               [("fc1", "this season's CLV"), ("fc2", "this season's return")])  # fmt: skip
    fig.bottom += 40
    return fig.render()
