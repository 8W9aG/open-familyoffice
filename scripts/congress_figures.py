"""The Congress purchases paper's figures, from its recorded results (#976).

``scripts/paper_figures.py`` registers each one, so its test draws them again and fails if
a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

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


def _whisker(fig: Figure, panel, x: float, mean: float, se: float, colour: str) -> None:
    """Draw a point estimate and its 95% normal confidence interval.

    Args:
        fig: The figure being drawn.
        panel: The panel holding the coordinates.
        x: Horizontal position in panel coordinates.
        mean: Point estimate as a decimal return.
        se: Standard error of ``mean``.
        colour: Colour class stem (e.g., ``"c1"``).
    """
    lo, hi = 100 * (mean - 1.96 * se), 100 * (mean + 1.96 * se)
    fig.line(panel.x(x), panel.y(lo), panel.x(x), panel.y(hi), f"line s{colour}")
    fig.dot(panel.x(x), panel.y(100 * mean), 3.5, f"f{colour}")


def decay(lines: list[dict]) -> str:
    """Figure 3: 60-day purchase returns from trade to filing, and across filing-delay buckets.

    Args:
        lines: The paper's results (including ``decay-*`` rows).

    Returns:
        The SVG.
    """
    fracs = sorted((r for r in lines if r["kind"] == "decay-fraction" and r["hold"] == 60),
                   key=lambda r: r["fraction"])  # fmt: skip
    buckets = next(r["buckets"] for r in lines
                   if r["kind"] == "decay-buckets" and r["hold"] == 60)  # fmt: skip
    late = next(b for b in buckets if b["label"] == "46-400")
    t0_eq = 100 * fracs[0]["weights"]["equal"]["mean"]
    fig = Figure(
        [f"No edge at the trade date ({t0_eq:+.2f}% equal); late filings trail SPY "
         f"({100 * late['mean']:+.2f}%)"],
        ["Left: 60-day net return over SPY from trade date (not tradable) through filing entry.",
         "Right: equal-weighted 60-day post-filing return by calendar-day filing delay; 95% CIs"],
        "Two-panel chart for 60-day net returns over SPY. Left shows equal- and amount-weighted "
        "purchase means from trade date to filing entry. Right shows post-filing means across "
        "five delay buckets, dropping sharply past 45 days.",
    )  # fmt: skip
    left, right = columns(fig, 2, 68, fig.body_top + 28, 240, (-0.5, 4.5), (-2.6, 2.6))
    for i, panel in enumerate((left, right)):
        panel.grid_y([-2, -1, 0, 1, 2], 0, labels=i == 0)
        panel.horizontal(0, "dip")
    left.head("trade to filing (% over SPY)")
    right.head("by filing delay (% over SPY)")
    frac_labels = ["trade", "25%", "50%", "75%", "filing"]
    for i, (r, label) in enumerate(zip(fracs, frac_labels, strict=True)):
        fig.text(left.x(i), left.top + left.height + 15, label, "small", "middle")
        _whisker(fig, left, i - 0.12, r["weights"]["equal"]["mean"],
                 r["weights"]["equal"]["se"], "c1")  # fmt: skip
        _whisker(fig, left, i + 0.12, r["weights"]["amount"]["mean"],
                 r["weights"]["amount"]["se"], "c2")  # fmt: skip
    for i, b in enumerate(buckets):
        fig.text(right.x(i), right.top + right.height + 15, b["label"], "small", "middle")
        _whisker(fig, right, i, b["mean"], b["se"], "c1")
    left.x_title("entry point (trade = not tradable)")
    right.x_title("filing delay (calendar days)")
    fig.legend(left.top + left.height + 54,
               [("fc1", "equal weight, 95% CI"), ("fc2", "amount weight, 95% CI")])  # fmt: skip
    fig.bottom += 40
    return fig.render()


def _hwhisker(fig: Figure, panel: Panel, y: float, val: float, se: float, colour: str) -> None:
    """Draw a horizontal point estimate and its 95% normal confidence interval.

    Args:
        fig: The figure being drawn.
        panel: The panel holding the coordinates.
        y: Vertical position in panel coordinates.
        val: Point estimate in panel x-units.
        se: Standard error in panel x-units.
        colour: Colour class stem (e.g., ``"c1"``).
    """
    lo, hi = val - 1.96 * se, val + 1.96 * se
    fig.line(panel.x(lo), panel.y(y), panel.x(hi), panel.y(y), f"line s{colour}")
    fig.dot(panel.x(val), panel.y(y), 3.3, f"f{colour}")


def _draw_factor_panels(fig: Figure, rows: list[dict], eq60: dict, amt60: dict) -> float:
    """Populate the alpha and style-loading panels of Figure 4 and return their bottom y.

    Args:
        fig: Target figure.
        rows: Ordered ``factor-trial`` rows.
        eq60: Style loadings for 60-day equal-weighted purchases.
        amt60: Style loadings for 60-day amount-weighted purchases.

    Returns:
        Bottom pixel coordinate of the panels.
    """
    style = ("SMB", "HML", "RMW", "CMA", "Mom")
    top = fig.body_top + 28
    left = Panel(fig, (88, top, 285, 250), (-8.5, 10.5), (-0.6, len(rows) - 0.4))
    right = Panel(fig, (445, top, 285, 250), (-0.25, 0.35), (-0.6, len(style) - 0.4))
    left.grid_x([-6, -3, 0, 3, 6, 9], 0)
    right.grid_x([-0.2, -0.1, 0.0, 0.1, 0.2, 0.3], 1)
    fig.line(left.x(0), left.top, left.x(0), left.top + left.height, "dip")
    fig.line(right.x(0), right.top, right.x(0), right.top + right.height, "dip")
    left.head("annualised net alpha (% a year)")
    right.head("60-day purchase loadings")
    # Plot trials top to bottom so row order matches Table 8.
    for idx, r in enumerate(rows):
        y = len(rows) - 1 - idx
        fig.text(left.left - 8, left.y(y) + 4, f"{r['hold']}d {r['weight']}", "small", "end")
        ba, da = r["buys"]["alpha_annual"], r["difference"]["alpha_annual"]
        _hwhisker(fig, left, y + 0.16, 100 * ba["value"], 100 * ba["se"], "c1")
        _hwhisker(fig, left, y - 0.16, 100 * da["value"], 100 * da["se"], "c3")
    for idx, name in enumerate(style):
        y = len(style) - 1 - idx
        fig.text(right.left - 8, right.y(y) + 4, name, "small", "end")
        _hwhisker(fig, right, y + 0.14, eq60[name]["value"], eq60[name]["se"], "c1")
        _hwhisker(fig, right, y - 0.14, amt60[name]["value"], amt60[name]["se"], "c2")
    left.x_title("annualised alpha (%, Newey–West 95% CI)")
    right.x_title("factor loading (Newey–West 95% CI)")
    return left.top + left.height


def factors(lines: list[dict]) -> str:
    """Figure 4: FF5 + momentum annualised alphas and style factor loadings (#1765).

    Args:
        lines: The paper's results (including ``factor-trial`` rows).

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r["kind"] == "factor-trial"]
    rejected = sum(r["holm"] for r in rows)
    eq60 = next(r["buys"]["loadings"] for r in rows if r["hold"] == 60 and r["weight"] == "equal")
    amt60 = next(r["buys"]["loadings"] for r in rows if r["hold"] == 60 and r["weight"] == "amount")
    top_r2 = max(r["buys"]["r2"] for r in rows)
    fig = Figure(
        [f"No trial earns FF5 + momentum alpha: {rejected} of {len(rows)} rejected "
         f"(R² up to {100 * top_r2:.0f}%)"],
        ["Left: annualised net FF5 + momentum alpha for purchases and purchases minus sales.",
         "Right: style loadings of 60-day purchases "
         "(Mkt-RF is 0.96 equal, 1.02 amount); 95% HAC CIs"],
        "Two-panel horizontal interval chart. Left shows annualised net FF5 plus momentum alphas "
        "for purchases and purchases minus sales across nine trials, all crossing zero. Right "
        "shows SMB, HML, RMW, CMA and Mom loadings for 60-day equal- and amount-weighted "
        "purchases.",
    )  # fmt: skip
    below = _draw_factor_panels(fig, rows, eq60, amt60)
    fig.legend(
        below + 54,
        [("fc1", "purchases / 60d equal"), ("fc3", "purchases minus sales"),
         ("fc2", "60d amount")],
    )  # fmt: skip
    fig.bottom += 42
    return fig.render()


FIGURES = {PAPER / "media" / f"{f.__name__}.svg": f for f in (path, trials, decay, factors)}
