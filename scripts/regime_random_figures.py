"""The figures of the paper on regime gates and random gates (#2597), from its results.

``scripts/regime_random.py`` writes the results. ``scripts/paper_figures.py`` registers each
figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import math
import statistics
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "regime-gates-random"
CYCLE = "8s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last group shows; the rest holds it
NAMES = {"A": "as it is", "B": "regime gate", "C": "scaled by calm", "D": "volatility target",
         "E": "target, scaled by calm"}  # fmt: skip
ROW = 7.5  # pixels for each strategy in Figure 1


def _rows(lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The strategies with a run.

    Args:
        lines: The paper's results.

    Returns:
        The rows, without the summary and the strategies with an error.
    """
    return [x for x in lines if "strategy" in x and "error" not in x]


def _summary(lines: list[dict[str, Any]]) -> dict[str, Any]:
    """The summary line.

    Args:
        lines: The paper's results.

    Returns:
        Its ``summary``.
    """
    return next(x for x in lines if "summary" in x)["summary"]


def _quantile(values: list[float], q: float) -> float:
    """A quantile, by linear interpolation between order statistics.

    Args:
        values: The values, at least one.
        q: The quantile, from 0 to 1.

    Returns:
        The quantile.
    """
    s = sorted(values)
    at = q * (len(s) - 1)
    low = math.floor(at)
    high = min(low + 1, len(s) - 1)
    return s[low] + (s[high] - s[low]) * (at - low)


def gates(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 1: each regime variant against its exposure-matched random gates.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = sorted(_rows(lines), key=lambda r: r["tests"]["B"]["random median"])
    s = _summary(lines)
    below = {k: sum(r["tests"][k]["sharpe"] < r["tests"][k]["random median"] for r in rows)
             for k in ("B", "C", "E")}  # fmt: skip
    fig = Figure(
        ["Random gates that hold as much often beat the regime variants",
         f"B, C and E fall below their median random gate in {below['B']}, {below['C']} and "
         f"{below['E']} of {len(rows)} strategies"],
        ["Each row is one strategy. Bar: the 5th to 95th percentile of the net Sharpe ratio of "
         "its matched random",
         "gates; tick: their median; dot: the regime variant; ring: the volatility target D"],
        f"Three panels, one for each regime variant, with {len(rows)} rows each. In most rows "
        "the dot is left of the tick, and often left of the bar. Mean gaps to the median random "
        f"gate: {s['B']['mean gap']:+.2f}, {s['C']['mean gap']:+.2f} and "
        f"{s['E']['mean gap']:+.2f}.",
    )  # fmt: skip
    values = [v for r in rows for k in ("B", "C", "E")
              for v in (r["tests"][k]["sharpe"], r["variants"]["D"]["sharpe"],
                        *r["tests"][k]["random"])]  # fmt: skip
    span = (math.floor(min(values) * 2) / 2, math.ceil(max(values) * 2) / 2)
    top = fig.body_top + 30
    height = ROW * len(rows)
    panels = columns(fig, 3, 30, top, height, span, (0, len(rows)), gap=22, right=20)
    for panel, k in zip(panels, ("B", "C", "E"), strict=True):
        panel.head(f"{k}: {NAMES[k]}")
        panel.grid_x(list(range(math.ceil(span[0]), math.floor(span[1]) + 1)), 0)
        panel.vertical(0.0, "grid")
        for i, r in enumerate(rows):
            t = r["tests"][k]
            y = panel.top + (i + 0.5) * ROW
            if t["random"]:
                lo, hi = _quantile(t["random"], 0.05), _quantile(t["random"], 0.95)
                fig.line(panel.x(lo), y, panel.x(hi), y, "line sneutral")
                mid = panel.x(t["random median"])
                fig.line(mid, y - 3, mid, y + 3, "line sneutral")
            fig.dot(panel.x(r["variants"]["D"]["sharpe"]), y, 2.2, "open sc2")
            fig.dot(panel.x(t["sharpe"]), y, 2.2, "fc1")
        panel.x_title("Sharpe ratio over bills")
    fig.legend(top + height + 46, [("fc1", "regime variant"), ("fneutral", "random gates"),
                                   ("fc2", "volatility target D")])  # fmt: skip
    fig.bottom = top + height + 56
    return fig.render()


def _condition_means(rows: list[dict[str, Any]], letter: str) -> list[float]:
    """A variant's mean excess return a year, in percent, in each condition.

    The mean is over the strategies with a value. A Sharpe ratio would mislead here: where
    a variant holds bills, its tiny excess returns can give any ratio.

    Args:
        rows: The strategies.
        letter: The variant.

    Returns:
        One mean per condition, NaN where no strategy has a value.
    """
    out = []
    for c in range(4):
        got = [r["variants"][letter]["conditions"][c]["excess"] for r in rows]
        got = [100 * g for g in got if g is not None and math.isfinite(g)]
        out.append(statistics.fmean(got) if got else math.nan)
    return out


def conditions(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 2, animated: each variant's mean excess return a year in each market condition.

    The variants appear one at a time: the strategy as it is, the volatility target, then the
    three regime variants. Each line has its own dash and its name at its end, so no line is
    known by its colour alone.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _rows(lines)
    order = ("A", "D", "B", "C", "E")
    means = {k: _condition_means(rows, k) for k in order}
    best = max(range(4), key=lambda c: means["A"][c])
    worst = min(range(4), key=lambda c: means["A"][c])
    fig = Figure(
        [f"As they are, the strategies earn least in condition {worst} "
         f"({means['A'][worst]:+.0f}% a year)",
         f"and most in condition {best} ({means['A'][best]:+.0f}%)"],
        [f"The mean over {len(rows)} strategies of each variant's net excess return over "
         "bills, a year, in each of the",
         "four conditions of the Markov model, from 0 (calmest) to 3. The variants appear one "
         "at a time"],
        "A line chart with five lines across conditions 0 to 3. "
        + " ".join(f"{NAMES[k].capitalize()} ({k}): "
                   + ", ".join(f"{m:+.1f}%" for m in means[k]) + "." for k in order),
    )  # fmt: skip
    finite = [m for k in order for m in means[k] if math.isfinite(m)]
    low, high = math.floor(min(finite) / 10) * 10, math.ceil(max(finite) / 10) * 10
    panel = Panel(fig, (60, fig.body_top + 30, 480, 260), (-0.2, 3.05), (low, high))
    panel.grid_y(list(range(int(low), int(high) + 1, 10)), 0)
    panel.horizontal(0.0, "line sneutral")
    panel.head("Mean excess return over bills, % a year")
    for c in range(4):
        fig.text(panel.x(c), panel.top + panel.height + 16, f"condition {c}", "small", "middle")
    styles = {
        "A": ("sneutral", ""),
        "D": ("sc2", ""),
        "B": ("sc1", ""),
        "C": ("sc3", ' stroke-dasharray="6 4"'),
        "E": ("sc1", ' stroke-dasharray="2 4"'),
    }
    starts = [HOLD * i / len(order) for i in range(len(order))]
    css = [reveal(f"v{i}", at, CYCLE) for i, at in enumerate(starts)]
    ends = sorted(order, key=lambda k: -means[k][3])
    label_y: dict[str, float] = {}
    for k in ends:  # from the top, each label at least 13 pixels below the one above
        y = panel.y(means[k][3]) + 4
        label_y[k] = max(y, max(label_y.values(), default=-1e9) + 13)
    for i, k in enumerate(order):
        stroke, dash = styles[k]
        fig.marks.append(f'<g class="v{i}">')
        pts = [(panel.x(c), panel.y(m)) for c, m in enumerate(means[k]) if math.isfinite(m)]
        steps = "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        fig.marks.append(f'<path class="line {stroke}"{dash} d="M{steps}"/>')
        for x, y in pts:
            fig.dot(x, y, 2.6, stroke.replace("s", "f", 1))
        fig.text(pts[-1][0] + 10, label_y[k], f"{k}: {NAMES[k]}", "small")
        fig.marks.append("</g>")
    for (cls, rule), k in zip(counter("n", starts, CYCLE), order, strict=True):
        css.append(rule)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + panel.width, panel.top - 8, f"up to {k}", "head", "end")
        fig.marks.append("</g>")
    fig.motion = "".join(css)
    fig.bottom = max(panel.top + panel.height + 40, max(label_y.values()) + 12)
    return fig.render()


def forecast(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 3: the rank correlation of ``calm`` with D's volatility forecast, by strategy.

    The crypto strategies and the others are in two groups, side by side. Each group has its
    name below it, so that colour is not the only thing that tells them apart.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in _rows(lines) if math.isfinite(r["calm vs forecast"])]
    crypto = sorted((r for r in rows if _crypto(r["strategy"])),
                    key=lambda r: r["calm vs forecast"])  # fmt: skip
    others = sorted((r for r in rows if not _crypto(r["strategy"])),
                    key=lambda r: r["calm vs forecast"])  # fmt: skip
    values = [r["calm vs forecast"] for r in rows]

    def med(group: list[dict[str, Any]]) -> float:
        """The median correlation of a group.

        Args:
            group: The strategies.

        Returns:
            The median, or NaN for an empty group.
        """
        return statistics.median(r["calm vs forecast"] for r in group) if group else math.nan

    fig = Figure(
        ["The market's calm barely tracks a strategy's own volatility forecast",
         f"Median rank correlation {statistics.median(values):+.2f}: {med(crypto):+.2f} for "
         f"{len(crypto)} crypto strategies, {med(others):+.2f} for {len(others)} others"],
        ["Each bar is one strategy: the Spearman correlation of calm(markov) with the "
         "volatility forecast",
         "that D's scale implies, over the periods in which A holds something and D's cap "
         "does not bind"],
        f"{len(rows)} bars in two sorted groups, from {min(values):+.2f} to "
        f"{max(values):+.2f}. The {len(crypto)} crypto bars, on the left, lie between "
        f"{crypto[0]['calm vs forecast']:+.2f} and {crypto[-1]['calm vs forecast']:+.2f}. "
        f"Among the {len(others)} others, most bars are negative, which means a higher "
        "forecast volatility when the market is less calm.",
    )  # fmt: skip
    slots = len(crypto) + 2 + len(others)
    panel = Panel(fig, (60, fig.body_top + 40, 640, 200), (0, slots), (-1.0, 0.5))
    panel.grid_y([-1.0, -0.5, 0.0, 0.5], 1)
    panel.head("Rank correlation of calm with D's forecast")
    groups = ((crypto, 0, "fc1", "crypto strategies"),
              (others, len(crypto) + 2, "fc3", "other strategies"))  # fmt: skip
    for group, first, cls, name in groups:
        for i, r in enumerate(group):
            v = r["calm vs forecast"]
            y, zero = panel.y(v), panel.y(0)
            x = panel.x(first + i)
            fig.bar(x + 1, min(y, zero), panel.x(first + i + 1) - x - 2, abs(y - zero), cls)
        middle = panel.x(first + len(group) / 2)
        fig.text(middle, panel.top + panel.height + 16, name, "small", "middle")
    fig.bottom = panel.top + panel.height + 30
    return fig.render()


def _crypto(strategy: str) -> bool:
    """Whether a strategy trades crypto, by its id.

    Args:
        strategy: The id.

    Returns:
        True for an id that names crypto, bitcoin, BTC or ETH.
    """
    return any(word in strategy for word in ("crypto", "bitcoin", "btc", "eth-"))


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (gates, conditions, forecast)}
