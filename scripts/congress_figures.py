"""The Congress purchases paper's figures, from its recorded results (#976).

``scripts/paper_figures.py`` registers each one, so its test draws them again and fails if
a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "congress-trades"
CYCLE = "8s"  # the animated figure's loop
SIDES = (("buy", "c1", "purchases"), ("sell", "c2", "sales"))  # each side's colour and name


def path(lines: list[dict]) -> str:
    """Figure 1, animated: the mean cumulative abnormal return after the filing, by side.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    paths = {r["side"]: [100 * v for v in r["mean"]] for r in lines if r["kind"] == "path"}
    days = len(paths["buy"]) - 1
    first, last = next(r["filed"] for r in lines if r["kind"] == "sample")
    low = min(min(v) for v in paths.values())
    high = max(max(v) for v in paths.values())
    fig = Figure(
        [f"After the filing, Congress's purchases trail SPY: {paths['buy'][-1]:+.2f}% at "
         f"{days} days, sales {paths['sell'][-1]:+.2f}%"],
        ["The equally weighted mean return over SPY, before costs, from the close of the "
         "first trading day after",
         "each report's filing. Only trades with prices for all of the days count, "
         f"{first[:4]} to {last[:4]}"],
        "Two lines over 120 trading days after the filing, for purchases and for sales. Both "
        "stay within about half a percentage point of zero, below it at the end.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 70, fig.body_top + 20, 260, (0, days),
                       (min(low, -0.6) - 0.1, max(high, 0.3) + 0.1))  # fmt: skip
    panel.grid_y([-0.6, -0.4, -0.2, 0.0, 0.2], 1)
    panel.grid_x([0, 20, 40, 60, 80, 100, 120], 0)
    panel.x_title("trading days after entry")
    panel.head("% over SPY, before costs")
    panel.horizontal(0, "dip")
    starts = [0.0, 45.0]
    styles = [reveal(f"s{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (name, cls, _) in enumerate(SIDES):
        fig.marks.append(f'<g class="s{k}">')
        panel.curve(range(days + 1), paths[name], f"line s{cls}")
        fig.marks.append("</g>")
    below = panel.top + panel.height
    for (cls, css), (_, _, name) in zip(counter("n", starts, CYCLE), SIDES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left, below + 50, f"adding: {name}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 76, [(f"f{c}", n) for _, c, n in SIDES])
    fig.bottom += 70
    return fig.render()


def trials(lines: list[dict]) -> str:
    """Figure 2: each trial's mean against the random-ticker null.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r["kind"] == "trial"]
    rejected = sum(r["holm"] for r in rows)
    fig = Figure(
        [f"No trial beats the market or random picks: {rejected} of {len(rows)} rejected "
         "under Holm's correction"],
        ["Each trial's mean net return over SPY for purchases, with a 95% interval clustered "
         "by filing week,",
         "against the mean of 1,000 draws of random tickers on the same days, ± 2 standard "
         "deviations, cut at the axis"],
        "Nine pairs of marks, one per trial of hold and weight. Each purchase mean's interval "
        "crosses zero, and each sits within or below the random draws' range.",
    )  # fmt: skip
    low, high = -4.5, 5.5  # the axis; a range past it is cut at the edge
    (panel,) = columns(fig, 1, 70, fig.body_top + 20, 260, (-0.5, len(rows) - 0.5),
                       (low, high))  # fmt: skip
    panel.grid_y([-4, -2, 0, 2, 4], 0)
    panel.horizontal(0, "dip")
    for x, r in enumerate(rows):
        b, n = r["buys"], r["null"]
        name = f"{r['hold']}d {r['weight']}"
        fig.text(panel.x(x), panel.top + panel.height + 15, name, "small", "middle")
        lo = max(100 * (n["mean"] - 2 * n["sd"]), low)
        hi = min(100 * (n["mean"] + 2 * n["sd"]), high)
        fig.line(panel.x(x + 0.15), panel.y(lo), panel.x(x + 0.15), panel.y(hi), "line sc3")
        fig.dot(panel.x(x + 0.15), panel.y(100 * n["mean"]), 3.0, "fc3")
        lo, hi = 100 * (b["mean"] - 1.96 * b["se"]), 100 * (b["mean"] + 1.96 * b["se"])
        fig.line(panel.x(x - 0.15), panel.y(lo), panel.x(x - 0.15), panel.y(hi), "line sc1")
        fig.dot(panel.x(x - 0.15), panel.y(100 * b["mean"]), 3.5, "fc1")
    panel.head("% over SPY, after costs")
    fig.legend(panel.top + panel.height + 45,
               [("fc1", "purchases, 95% interval"), ("fc3", "random tickers, ± 2 sd")])  # fmt: skip
    fig.bottom += 30
    return fig.render()
