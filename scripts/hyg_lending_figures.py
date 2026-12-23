"""The figures of the paper on ``hyg-lending-standards`` (#1854), from its recorded results.

``scripts/hyg_lending_study.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "hyg-lending-standards"
CYCLE = "9s"  # the animated figure's loop
# Each series: its key in the results, its colour class and its name in the figures.
SERIES = (("hyg", "c2", "HYG bought and held"), ("rule", "c1", "the rule, net"),
          ("matched", "c3", "HYG at the rule's exposure"))  # fmt: skip
ENDS = {"hyg": "HYG", "rule": "the rule", "matched": "matched"}  # each line's end label


def _shade(fig: Figure, panel: Panel, quarters: list[dict]) -> None:
    """Shade each quarter in which the rule held bills.

    Args:
        fig: The figure.
        panel: The panel, with years on its x axis.
        quarters: The ``quarter`` lines of the results.
    """
    top, bottom = panel.top, panel.top + panel.height
    for q in quarters:
        if not q["in"]:
            year, part = int(q["quarter"][:4]), int(q["quarter"][-1])
            left, right = panel.x(year + (part - 1) / 4), panel.x(year + part / 4)
            fig.shaded([(left, top), (right, top), (right, bottom), (left, bottom)],
                       "fneutral", 0.18)  # fmt: skip


def _steps(fig: Figure, x: float, y: float, starts: list[float]) -> list[str]:
    """Name the mark that each step of Figure 1's animation adds.

    Args:
        fig: The figure.
        x: The left of the label.
        y: Its baseline.
        starts: The share of the cycle, in percent, at which each step starts.

    Returns:
        The CSS of each label.
    """
    labels = ["adding: HYG", "adding: quarters in bills", "adding: the rule",
              "adding: HYG at the rule's exposure"]  # fmt: skip
    styles = []
    for (cls, css), label in zip(counter("gc", starts, CYCLE), labels, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, y, label, "head")
        fig.marks.append("</g>")
    return styles


def _axes(panel: Panel) -> None:
    """Draw Figure 1's grid, its head and the line at the start's value of 1.

    Args:
        panel: The panel.
    """
    panel.grid_y([0.5, 1.0, 1.5, 2.0, 2.5], 1)
    panel.grid_x([2008, 2011, 2014, 2017, 2020, 2023, 2026], 0)
    panel.head("growth of 1")
    panel.horizontal(1.0, "dip")


def growth(lines: list[dict]) -> str:
    """Figure 1, animated: the growth of 1, with the quarters out of HYG shaded.

    The marks appear in order: HYG, then the quarters that the rule spent in bills, then
    the rule, then the exposure-matched null. The last frame shows every mark.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    months = [r for r in lines if r["kind"] == "path"]
    quarters = [r for r in lines if r["kind"] == "quarter"]
    years = [int(m["month"][:4]) + (int(m["month"][5:]) - 0.5) / 12 for m in months]
    end = {k: months[-1][k] for k, _, _ in SERIES}
    fig = Figure(
        [f"The rule grew 1 to {end['rule']:.2f} against HYG's {end['hyg']:.2f}, most of the "
         "gap from staying out in 2008"],
        ["The growth of 1 at each month end, net of costs and before UK tax for the rule. "
         "Shaded: the quarters in",
         "which the rule held bills. The third line holds HYG at the rule's mean exposure and "
         "bills for the rest"],
        "Three lines from mid-2007 to late 2026. HYG falls by about a third in 2008, and the "
        "rule, out of HYG, does not. From 2010 the rule and HYG rise at a similar pace; the "
        "rule ends highest and the exposure-matched line lowest.",
    )  # fmt: skip
    first, last = years[0] - 0.25, years[-1] + 0.25
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 280, (first, last), (0.5, 2.8),
                       right=150)  # fmt: skip
    _axes(panel)
    starts = [0.0, 20.0, 40.0, 60.0]
    styles = [reveal(f"g{k}", at, CYCLE) for k, at in enumerate(starts)]
    order = [SERIES[0], None, SERIES[1], SERIES[2]]  # None: the shaded quarters
    for k, item in enumerate(order):
        fig.marks.append(f'<g class="g{k}">')
        if item is None:
            _shade(fig, panel, quarters)
        else:
            key, cls, _ = item
            ys = [m[key] for m in months]
            panel.curve(years, ys, f"line s{cls}")
            fig.text(panel.x(last) + 8, panel.y(ys[-1]) + 4, f"{ENDS[key]} {ys[-1]:.2f}", "small")
        fig.marks.append("</g>")
    below = panel.top + panel.height
    styles += _steps(fig, panel.left, below + 40, starts)
    fig.motion = "".join(styles)
    fig.legend(below + 66, [(f"f{c}", n) for _, c, n in SERIES] + [("fneutral", "in bills")])
    fig.bottom += 60
    return fig.render()


def selloffs(lines: list[dict]) -> str:
    """Figure 2: each series' return in HYG's three largest falls.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r["kind"] == "selloff"]
    worst = min(r["hyg"] for r in rows)
    fig = Figure(
        [f"In each of HYG's three largest falls, the rule held bills: HYG fell up to "
         f"{-100 * worst:.0f}%,",
         "and the rule did not lose"],
        ["The return from HYG's peak to its trough, for HYG, the rule net of costs and before "
         "UK tax, and HYG",
         "at the rule's mean exposure with bills for the rest"],
        "Three groups of bars, one per fall of HYG: 2007 to 2008, early 2020 and 2022. HYG's "
        "bar is the lowest in each, the exposure-matched bar about half as low, and the "
        "rule's bar is near zero.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 240, (-0.5, len(rows) - 0.5),
                       (-40, 5))  # fmt: skip
    panel.grid_y([-40, -30, -20, -10, 0], 0)
    panel.horizontal(0, "dip")
    panel.head("% from HYG's peak to its trough")
    width = 0.22
    for x, r in enumerate(rows):
        label = f"{r['start'][:7]} to {r['trough'][:7]}"
        fig.text(panel.x(x), panel.top + panel.height + 15, label, "small", "middle")
        for k, (key, cls, _) in enumerate(SERIES):
            left = panel.x(x + (k - 1.5) * width)
            value = 100 * r[key]
            fig.bar(left, panel.y(0), panel.x(width) - panel.x(0) - 2,
                    panel.y(value) - panel.y(0), f"f{cls}")  # fmt: skip
            below = value < 0
            fig.text(left + (panel.x(width) - panel.x(0)) / 2,
                     panel.y(value) + (13 if below else -4), f"{value:+.0f}", "small",
                     "middle")  # fmt: skip
    fig.legend(panel.top + panel.height + 45, [(f"f{c}", n) for _, c, n in SERIES])
    fig.bottom += 30
    return fig.render()


def timing(lines: list[dict]) -> str:
    """Figure 3: the rule against random quarters, over the whole record and after 2009.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r["kind"] == "timing"]
    whole, later = rows
    fig = Figure(
        [f"Random quarters match the rule's timing in {100 * whole['at or above']:.1f}% of "
         "draws over 2007–2026,",
         f"but in {100 * later['at or above']:.0f}% of draws from 2010"],
        [f"Sharpe ratios over bills, before costs, of {whole['draws']:,} draws that each hold "
         "HYG in as many quarters as the rule,",
         "chosen at random, and bills in the rest. The line is the rule's own quarters, "
         "before costs"],
        "Two histograms of the random draws' Sharpe ratios. Over 2007 to 2026 the rule's "
        "line is far in the right tail. Over 2010 to 2026 it is near the middle.",
    )  # fmt: skip
    top = max(n for r in rows for _, n in r["bins"])
    panels = columns(fig, 2, 50, fig.body_top + 24, 220, (-0.4, 1.0), (0, top * 1.1))
    for panel, r in zip(panels, rows, strict=True):
        panel.grid_x([-0.4, 0.0, 0.4, 0.8], 1)
        panel.head(f"{r['period'].replace('-', '–')}: {r['quarters in']} of {r['quarters']} "
                   "quarters in HYG")  # fmt: skip
        for low, n in r["bins"]:
            left, right = panel.x(low), panel.x(low + r["bin"])
            fig.bar(left, panel.y(0), right - left - 1, panel.y(n) - panel.y(0), "fneutral")
        x = panel.x(r["rule, no costs"])
        fig.line(x, panel.top, x, panel.top + panel.height, "line sc1")
        fig.text(x + 4, panel.top + 12, f"the rule {r['rule, no costs']:.2f}", "small")
        panel.x_title("Sharpe ratio over bills, a year")
    fig.legend(panels[0].top + panels[0].height + 56,
               [("fneutral", "random quarters"), ("fc1", "the rule's quarters")])  # fmt: skip
    fig.bottom += 40
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (growth, selloffs, timing)}
