"""The figures of the paper on the edges that the draw can suggest (#4088), from its results.

``scripts/graph_draw_edges.py`` writes the results. ``scripts/paper_figures.py`` registers each
figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402
from graph_oot_figures import _line, _pct  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-draw"
CYCLE = "8s"  # the animated figure's loop
BUILDS = (("2013-01-01", "build of 2013, tested to 2019"),
          ("2020-01-01", "build of 2020, tested to 2026"))  # fmt: skip
PARTS = (("pairs", "every pair"), ("nav", "onto the fund"), ("pairs_no_nav", "without it"))
# Each row of figure 2: its label, the frequency and the extra periods of the refit.
ROWS = (("daily, as built", "daily", 0), ("daily, one more day", "daily", 1),
        ("monthly, as built", "monthly", 0), ("monthly, one more month", "monthly", 1))  # fmt: skip
TESTS = {("daily", 0), ("monthly", 1)}  # the refits that the rule reads


def _get(lines: list[dict], experiment: str, build: str, frequency: str, shift: int) -> dict:
    """One line on the edges up to the draw's cut, with no overlap of the closing hours.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.
        build: The build's date.
        frequency: The edges' frequency.
        shift: The extra periods.

    Returns:
        The line.
    """
    return _line(lines, experiment, build=build, frequency=frequency, shift=shift,
                 strength="strong", hours="clean" if frequency == "daily" else "")  # fmt: skip


def fund(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: the daily edges' replication, with one mutual fund and without it.

    Every pair appears first, then the pairs onto the fund, then the pairs without it.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = {(b, p): _get(lines, p, b, "daily", 0) for b, _ in BUILDS for p, _ in PARTS}
    early = BUILDS[0][0]
    whole, rest = got[early, "pairs"], got[early, "pairs_no_nav"]
    fig = Figure(
        [f"After the 2013 build, {_pct(whole['rate'])} of the strongest daily edges replicate.",
         f"Without the edges onto one mutual fund, {_pct(rest['rate'])} do, as in the control"],
        ["The share of daily edges with q up to 0.001 that keep the build's sign with p < 0.05. "
         "Solid: the edges.",
         "Pale: a control of the same sources and lags that were not discoveries"],
        "Two panels, for the builds of 2013 and 2020, each with three pairs of bars: every pair, "
        "the pairs onto one mutual fund, and the pairs without it. After 2013 the fund's solid bar "
        "is above 80%, and the bar without it is level with its pale control. After 2020 every bar "
        "is below 15%.",
    )  # fmt: skip
    panels = columns(fig, 2, 50, fig.body_top + 30, 250, (0.0, 3.0), (0.0, 1.0), gap=50)
    fig.motion = "".join(reveal(f"p{k}", 5.0 + 25.0 * k, CYCLE) for k in range(len(PARTS)))
    for panel, (build, name) in zip(panels, BUILDS, strict=True):
        panel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
        panel.head(name)
        width = (panel.x(1) - panel.x(0)) * 0.36
        for k, (part, label) in enumerate(PARTS):
            row, left = got[build, part], panel.x(k + 0.14)
            fig.marks.append(f'<g class="p{k}">')
            for j, (key, fill) in enumerate((("rate", "fc1"), ("control_rate", "soft fc1"))):
                top = panel.y(row[key])
                fig.bar(left + j * width, top, width - 2, panel.y(0) - top, fill)
                fig.text(left + j * width + width / 2 - 1, top - 4, _pct(row[key]), "small",
                         "middle")  # fmt: skip
            fig.text(panel.x(k + 0.5), panel.y(0) + 15, label, "small", "middle")
            fig.text(panel.x(k + 0.5), panel.y(0) + 29, f"n = {row['n']}", "small", "middle")
            fig.marks.append("</g>")
    fig.bottom += 20
    return fig.render()


def lifts(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 2: the lift over the control of the edges that the draw would list.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    fig = Figure(
        ["No frequency's listed edges clearly beat their control after either build"],
        ["The share of the listed edges that replicate, less the control's, in points. The line is "
         "the 95% interval",
         "from draws of whole sources. Bold names: the refits that the rule reads"],
        "Two panels, for the builds of 2013 and 2020, each with four rows: daily and monthly "
        "edges, as built and with the source one more period back. A dot marks each difference and "
        "a line its interval. Every line crosses zero.",
    )  # fmt: skip
    top, height, width = fig.body_top + 30, 44.0 * len(ROWS), 250.0
    for k, (build, name) in enumerate(BUILDS):
        panel = Panel(fig, (200 + k * (width + 30), top, width, height), (-20.0, 45.0),
                      (0.0, float(len(ROWS))))  # fmt: skip
        panel.grid_x([-20, 0, 20, 40], 0)
        panel.head(name)
        panel.vertical(0.0, "dip")
        for i, (label, frequency, shift) in enumerate(ROWS):
            row = _get(lines, "listed", build, frequency, shift)
            y = panel.y(len(ROWS) - i - 0.5)
            fig.line(panel.x(100 * row["low"]), y, panel.x(100 * row["high"]), y, "range sc1")
            fig.dot(panel.x(100 * row["lift"]), y, 5, "fc1")
            fig.text(panel.x(100 * row["lift"]), y - 9, f"{100 * row['lift']:+.1f}", "small",
                     "middle")  # fmt: skip
            if k == 0:
                bold = "head" if (frequency, shift) in TESTS else ""
                fig.text(20, y + 4, label, bold)
        panel.x_title("points above the control")
    fig.bottom = top + height + 36
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (fund, lifts)}
