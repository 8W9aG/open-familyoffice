"""The figures of the paper on GDELT news counts, volatility and volume (#1987).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/news-count-volatility/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "news-count-volatility"
CYCLE = "9s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last year shows
Z = 1.96  # a 95% interval's half width, in standard errors
TRIALS = (
    ("volatility-qlike", "Count to volatility (QLIKE)", "c1"),
    ("volatility-mse", "Count to volatility (MSE)", "c1"),
    ("volume-mse", "Count to volume (MSE)", "c1"),
    ("reverse-mse", "Trading to count (MSE)", "c2"),
)  # fmt: skip
LOW, HIGH = -0.5, 2.5  # the animated figure's range of the running gain, in percent
FIRST = 20  # the first test day that the animated figure draws: before it, few days
LINES = (("volatility-qlike", "c1", "Count to volatility (QLIKE)"),
         ("reverse-mse", "c2", "Trading to count (MSE)"))  # fmt: skip


def _test(lines: list[dict[str, Any]], trial: str) -> dict[str, Any]:
    """A trial's test record.

    Args:
        lines: The paper's results.
        trial: The trial's name.

    Returns:
        The record.
    """
    return next(x for x in lines if x["kind"] == "test" and x["trial"] == trial)


def gain(test: dict[str, Any]) -> tuple[float, float]:
    """A trial's gain, in percent of the baseline's mean daily loss, and its 95% half width.

    Args:
        test: The trial's test record.

    Returns:
        The gain and the half width of its interval, both in percent.
    """
    return -100 * test["mean"] / test["base"], 100 * Z * test["se"] / test["base"]


def trials(lines: list[dict[str, Any]]) -> str:
    """Figure 1: each trial's out-of-sample gain from the added features, with its interval.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = {t: gain(_test(lines, t)) for t, _, _ in TRIALS}
    forward = [got[t][0] for t, _, _ in TRIALS[:3]]
    rev = got["reverse-mse"][0]
    fig = Figure(
        [f"The news count cuts next-day forecast losses by only {min(forward):.2f}% to "
         f"{max(forward):.2f}%;",
         f"past volatility and volume cut the next day's count's loss by {rev:.2f}%"],
        ["The mean daily loss of the baseline less that of the model with the added "
         "features, in percent",
         "of the baseline's loss, out of sample from 2024 to 2026, with its 95% interval"],
        f"Four rows of a dot and a whisker. The three forward trials, from the count to "
        f"volatility and volume, sit between {min(forward):.2f}% and {max(forward):.2f}%, "
        f"and each whisker nearly touches zero. The reverse trial, from volatility and volume "
        f"to the count, sits at {rev:.2f}%, far from zero.",
    )  # fmt: skip
    low, high = -0.4, 1.6
    panel = Panel(fig, (220, fig.body_top + 28, 470, 34 * len(TRIALS)), (low, high),
                  (len(TRIALS), 0))  # fmt: skip
    panel.grid_x([-0.4, 0.0, 0.4, 0.8, 1.2, 1.6], 1)
    panel.vertical(0.0, "line sneutral")
    panel.head("Gain, % of the baseline's loss")
    for row, (trial, name, cls) in enumerate(TRIALS):
        mean, half = got[trial]
        y = panel.y(row + 0.5)
        fig.text(panel.left - 10, y + 4, name, "head", "end")
        fig.line(panel.x(max(low, mean - half)), y, panel.x(min(high, mean + half)), y,
                 f"line s{cls}")  # fmt: skip
        fig.dot(panel.x(mean), y, 4.5, f"f{cls}")
    fig.legend(panel.top + panel.height + 30, [("fc1", "Forward: the count added"),
                                               ("fc2", "Reverse: trading added")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 38
    return fig.render()


def running(lines: list[dict[str, Any]], trial: str) -> list[tuple[str, float]]:
    """A trial's running gain: the loss saved so far over the baseline's loss so far.

    Args:
        lines: The paper's results.
        trial: The trial's name.

    Returns:
        Each day and the running gain, in percent, in order.
    """
    daily = next(x for x in lines if x["kind"] == "daily" and x["trial"] == trial)
    saved = base = 0.0
    out = []
    for day, d, b in zip(daily["days"], daily["difference"], daily["base"], strict=True):
        saved -= d
        base += b
        out.append((day, 100 * saved / base))
    return out


def _year(fig: Figure, panel: Panel, paths: dict[str, list[tuple[str, float]]],
          days: list[str], year: tuple[int, str], start: float) -> str:  # fmt: skip
    """Draw one year's part of each line, in a group that shows from ``start`` in the loop.

    Args:
        fig: The figure.
        panel: The panel.
        paths: Each trial's running gain (:func:`running`).
        days: Every day that a line has, in order.
        year: The year's place in the loop, and the year.
        start: The share of the loop, in percent, at which the year shows.

    Returns:
        The CSS of the year's group.
    """
    i, name = year
    at = {d: k for k, d in enumerate(days)}

    fig.marks.append(f'<g class="y{i}">')
    for trial, cls, _ in LINES:
        rows = paths[trial]
        # Each year's part starts at the last day of the year before, so the line joins.
        part = [(at[d], g) for k, (d, g) in enumerate(rows)
                if d[:4] == name or (k + 1 < len(rows) and rows[k + 1][0][:4] == name)]  # fmt: skip
        fig.path([(panel.x(x), panel.y(max(LOW, min(HIGH, g)))) for x, g in part],
                 f"line s{cls}")  # fmt: skip
    first = next(k for k, d in enumerate(days) if d[:4] == name)
    last = max(k for k, d in enumerate(days) if d[:4] == name)
    fig.text(panel.x((first + last) / 2), panel.top + panel.height + 16, name, "small",
             "middle")  # fmt: skip
    fig.marks.append("</g>")
    return reveal(f"y{i}", start, CYCLE)


def buildup(lines: list[dict[str, Any]]) -> str:
    """Figure 2, animated: the running gain of the primary trial and the reverse, by year.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    paths = {t: running(lines, t)[FIRST - 1 :] for t, _, _ in LINES}
    days = sorted({d for p in paths.values() for d, _ in p})
    years = sorted({d[:4] for d in days})
    end = {t: p[-1][1] for t, p in paths.items()}
    fig = Figure(
        [f"Day after day, past trading predicts the news count ({end['reverse-mse']:.2f}% "
         f"gain) better",
         f"than the count predicts volatility ({end['volatility-qlike']:.2f}% gain)"],
        ["The running gain of each model with the added features: the loss it saved so far, "
         "in percent",
         f"of the baseline's loss so far, out of sample from the {FIRST}th test day, one year "
         "at a time"],
        f"Two lines over {len(days)} trading days from {days[0][:4]} to {days[-1][:4]}. The "
        f"reverse line, from trading to the count, ends at {end['reverse-mse']:.2f}%. The "
        f"forward line, from the count to volatility, stays near zero and ends at "
        f"{end['volatility-qlike']:.2f}%. The figure adds one year at a time.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (0, len(days) - 1), (LOW, HIGH))
    panel.grid_y([-0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5], 1)
    panel.horizontal(0.0, "line sneutral")
    panel.head("Running gain, %")
    starts = [HOLD * i / len(years) for i in range(len(years))]
    styles = [_year(fig, panel, paths, days, (i, year), starts[i]) for i, year in enumerate(years)]
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + panel.width - 8, panel.top + 14, f"Through {year}", "head", "end")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    panel.x_title("Trading days of the test, in order")
    fig.legend(panel.top + panel.height + 52, [(f"f{cls}", name) for _, cls, name in LINES])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def coefficients(lines: list[dict[str, Any]]) -> str:
    """Figure 3: the count's coefficient at each refit, in the volatility and volume models.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    series = {}
    for trial in ("volatility-qlike", "volume-mse"):
        fits = next(x for x in lines if x["kind"] == "fits" and x["trial"] == trial)
        series[trial] = [c[-1] for c in fits["coefficients"]]  # the count is the last feature
    n = len(series["volatility-qlike"])
    vol, volume = series["volatility-qlike"], series["volume-mse"]
    fig = Figure(
        [f"The count's coefficient is positive at every one of the {n} refits, but small:",
         f"{min(vol):.3f} to {max(vol):.3f} for ln variance, {min(volume):.4f} to "
         f"{max(volume):.3f} for ln volume"],
        ["The coefficient of the abnormal count in each augmented model, at each refit of "
         "the walk-forward,",
         "every 21 trading days from January 2024; each fit reads all the rows before it"],
        f"Two lines over {n} refits. The volatility model's coefficient rises from "
        f"{vol[0]:.3f} to {vol[-1]:.3f}. The volume model's rises from {volume[0]:.4f} to "
        f"{volume[-1]:.3f}. Both stay above zero.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 590, 200), (1, n), (0.0, 0.05))
    panel.grid_y([0.0, 0.01, 0.02, 0.03, 0.04, 0.05], 2)
    panel.grid_x([1, 10, 20, 30, n], 0)
    panel.head("Coefficient of the abnormal count")
    ks = list(range(1, n + 1))
    for values, cls in ((vol, "c1"), (volume, "c3")):
        panel.curve(ks, values, f"line s{cls}")
        for k, v in zip(ks, values, strict=True):
            fig.dot(panel.x(k), panel.y(v), 2.5, f"f{cls}")
    panel.x_title("Refit")
    fig.legend(panel.top + panel.height + 52, [("fc1", "ln variance model"),
                                               ("fc3", "ln volume model")])  # fmt: skip
    fig.bottom = panel.top + panel.height + 60
    return fig.render()
