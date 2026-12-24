"""The figures of the paper on ``sports-weekly-afl-credit-dollar-hrp`` (#3997).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/sports-weekly-afl-credit-dollar-hrp/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from flb_margin_free_equal_figures import _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "sports-weekly-afl-credit-dollar-hrp"
CYCLE = "10s"  # the animated figure's loop
STAGES = (0.0, 27.0, 54.0)  # when each stage of Figure 2 shows, in percent of the loop
CREDIT, DOLLAR = "vwehx-lending-standards", "fx-dollar-funding-band"
LUCK, RATING = "afl-conversion-luck", "afl-weekly-rating-value"
# Each sleeve's fill class, fill strength and label, from the bottom of the stack to its top.
SLEEVES = {CREDIT: ("fc1", 0.85, "Credit"), DOLLAR: ("fneutral", 0.55, "Dollar"),
           LUCK: ("fc2", 0.9, "AFL luck"), RATING: ("fc3", 0.85, "AFL rating")}  # fmt: skip
LEGEND = [(cls, label) for cls, _, label in SLEEVES.values()]
# Figure 2's labels in each stage: the sleeve, and the date and weight at which its name stands.
NAMES = (((CREDIT, "2022-06-01", 0.45),),
         ((DOLLAR, "2023-08-15", 0.25), (LUCK, "2023-04-10", 0.65), (RATING, "2023-10-10", 0.86)),
         ((CREDIT, "2024-02-14", 0.45),))  # fmt: skip
CAPTIONS = ("1 of 3: credit waits in bills, and its weight climbs",
            "2 of 3: its window is empty, so its weight is 0",
            "3 of 3: credit holds the fund again, and takes nearly all")  # fmt: skip
# Figure 1's rows, from the top.
RUNS = [(CREDIT, "Credit alone"), ("hrp", "All four sleeves"),
        (f"without {RATING}", "Without AFL rating"), (f"without {LUCK}", "Without AFL luck"),
        (f"without {DOLLAR}", "Without the dollar"),
        (f"without {CREDIT}", "Without credit")]  # fmt: skip
END = 2027.0  # the right end of the long time axis


def stack(fig: Figure, panel: Panel, cols: list[str], rows: list[list[Any]], end: float) -> None:
    """Draw the sleeves' weights as stacked steps, each held until the next row's date.

    Args:
        fig: The figure.
        panel: The panel, with years on its x axis and weights on its y axis.
        cols: The sleeves, in the order of the rows' values.
        rows: Each row's date and weights.
        end: Where the last row's step ends, in years.
    """
    xs = [*(_year(r[0]) for r in rows), end]
    base = [0.0] * len(rows)
    for name, (cls, strength, _) in SLEEVES.items():
        k = cols.index(name) + 1
        top = [b + r[k] for b, r in zip(base, rows, strict=True)]
        upper = [(panel.x(x), panel.y(y)) for i, y in enumerate(top) for x in (xs[i], xs[i + 1])]
        lower = [(panel.x(x), panel.y(y)) for i, y in enumerate(base)
                 for x in (xs[i], xs[i + 1])][::-1]  # fmt: skip
        fig.shaded(upper + lower, cls, strength)
        base = top


def _stages(
    fig: Figure, panel: Panel, z: dict[str, Any], spell_at: tuple[str, str], end: float
) -> list[str]:
    """Draw Figure 2's three stages, each with its caption, and return the CSS that times them.

    Args:
        fig: The figure.
        panel: The panel.
        z: The weekly weights: ``columns`` and ``rows``.
        spell_at: The first week of the spell, and the first week after it.
        end: Where the last week ends, in years.

    Returns:
        The CSS rules.
    """
    rows = z["rows"]
    cut = [0, *(next(i for i, r in enumerate(rows) if r[0] >= day) for day in spell_at), len(rows)]
    styles = []
    for i, at in enumerate(STAGES):
        styles.append(reveal(f"s{i}", at, CYCLE))
        stop = _year(rows[cut[i + 1]][0]) if cut[i + 1] < len(rows) else end
        fig.marks.append(f'<g class="s{i}">')
        stack(fig, panel, z["columns"], rows[cut[i] : cut[i + 1]], stop)
        for name, day, at_weight in NAMES[i]:
            x, y = panel.x(_year(day)), panel.y(at_weight) + 4
            fig.text(x, y, SLEEVES[name][2], "head", "middle")
        fig.marks.append("</g>")
    for (cls, css), label in zip(counter("n", list(STAGES), CYCLE), CAPTIONS, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, panel.top - 28, label, "small")
        fig.marks.append("</g>")
    return styles


def spell(lines: list[dict[str, Any]]) -> str:
    """Figure 2, animated: the weekly weights before, in and after the credit sleeve's spell at 0.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    z = _line(lines, "zoom")
    rows = z["rows"]
    s = _line(lines, "spells")["rows"][-1]
    mean = s["mean_weights"]
    fig = Figure(
        ["HRP gave the idle credit sleeve nearly all of the bankroll, then nothing.",
         f"For {s['weeks']} weeks the AFL rules held {mean[LUCK] + mean[RATING]:.0%} of it"],
        ["Each sleeve's weight at each week's start, October 2021 to March 2024; the credit",
         "sleeve held bills from January 2022 to the start of 2024"],
        f"Stacked weekly weights that sum to 1. The credit sleeve holds {rows[0][4]:.0%} in "
        f"October 2021 and climbs to {s['before']:.1%} by the end of January 2023. It has 0 from "
        f"{s['from']} to {s['to']}, when the dollar sleeve holds {mean[DOLLAR]:.0%} on average, "
        f"the AFL luck sleeve {mean[LUCK]:.0%} and the AFL rating sleeve {mean[RATING]:.0%}. "
        f"In the next week the credit sleeve has {s['after']:.0%}. The figure shows the weeks "
        "before the spell, then the spell, then the weeks after it.",
    )  # fmt: skip
    end = _year("2024-04-01")
    panel = Panel(fig, (68, fig.body_top + 48, 540, 230), (_year(rows[0][0]), end), (0.0, 1.0))
    panel.grid_y([k / 4 for k in range(5)], 2)
    panel.head("Weight")
    for day, label in (("2022-01-01", "Jan 2022"), ("2022-07-01", "Jul 2022"),
                       ("2023-01-01", "Jan 2023"), ("2023-07-01", "Jul 2023"),
                       ("2024-01-01", "Jan 2024")):  # fmt: skip
        fig.text(panel.x(_year(day)), panel.top + panel.height + 16, label, "small", "middle")
    styles = _stages(fig, panel, z, (s["from"], s["to"]), end)
    fig.motion = "".join(styles)
    fig.legend(panel.top + panel.height + 44, LEGEND)
    fig.bottom = panel.top + panel.height + 52
    return fig.render()


def path(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the weights over the whole run, with the quarters in which credit held bills.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    p, spells = _line(lines, "path"), _line(lines, "spells")
    mean = _line(lines, "shares")["full"]["weight"]
    fig = Figure(
        [f"Credit held {mean[CREDIT]:.0%} of the bankroll on average, and nothing in three "
         "spells.",
         "Each spell came near the end of a long wait in bills"],
        ["Each sleeve's weight in the first week of each month, 1990 to 2026; the bars below",
         "mark the quarters in which the credit sleeve held bills"],
        "Stacked weights that sum to 1. They are equal until February 1993. Then credit holds "
        "all until 2004, when the dollar sleeve starts, and most of the bankroll after. Credit has "
        + "no weight " + ", ".join(f"from {r['from']} to {r['to']}" for r in spells["rows"])
        + ". Mean weights: " + ", ".join(f"{SLEEVES[n][2]} {mean[n]:.1%}" for n in SLEEVES)
        + f". Credit held bills in {len(spells['credit_idle'])} quarters.",
    )  # fmt: skip
    start = _year(p["rows"][0][0])
    panel = Panel(fig, (68, fig.body_top + 28, 540, 220), (start, END), (0.0, 1.0))
    panel.grid_y([k / 4 for k in range(5)], 2)
    panel.head("Weight")
    stack(fig, panel, p["columns"], p["rows"], END)
    foot = panel.top + panel.height
    for quarter in spells["credit_idle"]:
        at = int(quarter[:4]) + (int(quarter[-1]) - 1) / 4
        fig.bar(panel.x(at), foot + 5, panel.x(at + 0.25) - panel.x(at), 7, "fneutral")
    for year in range(1995, 2027, 5):
        fig.text(panel.x(year), foot + 28, str(year), "small", "middle")
    fig.legend(foot + 54, [*LEGEND, ("fneutral", "Below: credit in bills")])
    fig.bottom = foot + 62
    return fig.render()


def _ratio(lines: list[dict[str, Any]], run: str, span: str) -> float:
    """A run's monthly Sharpe ratio on one span.

    Args:
        lines: The paper's results.
        run: The run's name.
        span: The span.

    Returns:
        The ratio.
    """
    kind = "span" if run == CREDIT else "rule"
    return float(_line(lines, kind, run=run, span=span)["monthly_sharpe"])


def ratios(lines: list[dict[str, Any]]) -> str:
    """Figure 1: the monthly Sharpe ratio of the book, credit alone, and HRP with one sleeve out.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = {run: (_ratio(lines, run, "full"), _ratio(lines, run, "common")) for run, _ in RUNS}
    fig = Figure(
        [f"Without the credit sleeve, the Sharpe ratio falls from {got['hrp'][0]:.2f} to "
         f"{got[f'without {CREDIT}'][0]:.2f}.",
         f"Credit alone has {got[CREDIT][0]:.2f}. No other sleeve matters as much"],
        ["Sharpe ratio over bills on monthly returns: HRP on the four sleeves, on each set of",
         "three, and credit alone; before the cost of moving money between sleeves"],
        "Six rows, each with the ratio of the whole run and of the span from 22 March 2013. "
        + "; ".join(f"{label}: {got[run][0]:.2f} and {got[run][1]:.2f}" for run, label in RUNS)
        + ".",
    )  # fmt: skip
    panel = Panel(fig, (168, fig.body_top + 16, 420, 34 * len(RUNS)), (0.0, 0.8), (0.0, len(RUNS)))
    panel.grid_x([k / 5 for k in range(5)], 1)
    for k, (run, label) in enumerate(RUNS):
        y = panel.y(len(RUNS) - k - 0.5)
        full, late = got[run]
        fig.text(panel.left - 10, y + 4, label, "", "end")
        fig.line(panel.x(late), y, panel.x(full), y, "line sneutral")
        fig.dot(panel.x(late), y, 5, "open sneutral")
        fig.bar(panel.x(full) - 5, y - 5, 10, 10, "fneutral")
    panel.x_title("Sharpe ratio over bills, a year")
    foot = panel.top + panel.height
    fig.legend(foot + 54, [("fneutral", "Square: 1990 to 2026"),
                           ("open sneutral", "Circle: from March 2013")])  # fmt: skip
    fig.bottom = foot + 62
    return fig.render()


FIGURES = {
    PAPER / "media" / "spell.svg": spell,
    PAPER / "media" / "path.svg": path,
    PAPER / "media" / "ratios.svg": ratios,
}
