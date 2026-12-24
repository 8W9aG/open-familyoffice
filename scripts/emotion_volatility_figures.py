"""The figures of the paper on news emotion and next-day volatility (#2266).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/news-emotion-volatility/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import emotion_volatility_study as evs  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from news_count_figures import _test, gain, running  # noqa: E402

from open_familyoffice.data.macro.emotions import EMOTIONS  # noqa: E402

PAPER = evs.OUT.parent
CYCLE = "9s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last year shows
FIRST = 20  # the first test day that the animated figure draws: before it, few days
STOCK = (-0.25, 0.25)  # the range of the per-stock panel's gain, in percent
MARKET = (-6.0, 10.0)  # the range of the market panel's gain, in percent
RUN = (-4.0, 8.0)  # the range of the animated figure's running gain, in percent
WINDOW_CLASS = {"overnight": "c3", "close": "c1"}  # one colour for each news window
MARKET_CLASS = "c2"  # the colour of the two market trials
MARKETS = ((evs.SPY_TRIAL, "Market fear to SPY variance"), (evs.VIX_TRIAL, "Market fear to ln VIX"))
LINES = ((evs.SPY_TRIAL, "c2", "Market fear to SPY variance (QLIKE)"),)  # the animated lines


def _rows(panel: Panel, fig: Figure, rows: list[tuple[str, str, float, float]],
          bounds: tuple[float, float]) -> None:  # fmt: skip
    """Draw one dot and whisker for each trial.

    Args:
        panel: The panel.
        fig: The figure.
        rows: Each trial's label, colour class, gain and half width, in percent.
        bounds: The panel's range of the gain, in percent. A whisker is cut at it.
    """
    low, high = bounds
    for row, (name, cls, mean, half) in enumerate(rows):
        y = panel.y(row + 0.5)
        fig.text(panel.left - 10, y + 4, name, "head", "end")
        fig.line(panel.x(max(low, mean - half)), y, panel.x(min(high, mean + half)), y,
                 f"line s{cls}")  # fmt: skip
        fig.dot(panel.x(mean), y, 4.5, f"f{cls}")


def trials(lines: list[dict[str, Any]]) -> str:
    """Figure 1: each of the 16 trials' out-of-sample gain, with its 95% interval.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    stock = [(f"{e.capitalize()}, {w}", WINDOW_CLASS[w], *gain(_test(lines, evs.stock_trial(e, w))))
             for w in evs.WINDOWS for e in EMOTIONS]  # fmt: skip
    market = [(name, MARKET_CLASS, *gain(_test(lines, t))) for t, name in MARKETS]
    verdict = next(x for x in lines if x["kind"] == "verdict")
    best = min((_test(lines, t) for t in evs.NAMES), key=lambda r: r["p_one_sided"])
    gains = [g for _, _, g, _ in stock]
    fig = Figure(
        [f"No emotion passes Holm's correction: {len(verdict['passed'])} of {len(evs.NAMES)} "
         "trials,",
         f"per-stock gains of {min(gains):.3f}% to {max(gains):.3f}%, smallest p = "
         f"{best['p_one_sided']:.3f}"],
        ["The mean daily loss of the baseline (HAR and news count) less that of the model "
         "with the emotion,",
         "in percent of the baseline's loss, out of sample from 2024 to 2026, with its 95% "
         "interval"],
        f"Two panels of dots and whiskers. The top panel has the 14 per-stock trials, seven "
        f"emotions in each of two news windows. Their gains run from {min(gains):.3f}% to "
        f"{max(gains):.3f}%, and every whisker crosses zero or ends near it. The bottom panel "
        f"has the two market trials. Market fear against SPY gains {market[0][2]:.1f}%, with a "
        f"wide interval, and against the VIX {market[1][2]:.2f}%.",
    )  # fmt: skip
    top = Panel(fig, (245, fig.body_top + 28, 465, 22 * len(stock)), STOCK, (len(stock), 0))
    top.grid_x([-0.2, -0.1, 0.0, 0.1, 0.2], 1)
    top.vertical(0.0, "line sneutral")
    top.head("Per-stock trials: gain, % of the baseline's loss")
    _rows(top, fig, stock, STOCK)
    lower = top.top + top.height + 56
    bottom = Panel(fig, (245, lower, 465, 22 * len(market)), MARKET, (len(market), 0))
    bottom.grid_x([-6.0, -3.0, 0.0, 3.0, 6.0, 9.0], 0)
    bottom.vertical(0.0, "line sneutral")
    bottom.head("Market trials: gain, % of the baseline's loss")
    _rows(bottom, fig, market, MARKET)
    fig.legend(bottom.top + bottom.height + 30,
               [("fc3", "Overnight window"), ("fc1", "Close-to-close window"),
                ("fc2", "Market fear")])  # fmt: skip
    fig.bottom = bottom.top + bottom.height + 38
    return fig.render()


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
    low, high = RUN
    fig.marks.append(f'<g class="y{i}">')
    for trial, cls, _ in LINES:
        rows = paths[trial]
        # Each year's part starts at the last day of the year before, so the line joins.
        part = [(at[d], g) for k, (d, g) in enumerate(rows)
                if d[:4] == name or (k + 1 < len(rows) and rows[k + 1][0][:4] == name)]  # fmt: skip
        fig.path([(panel.x(x), panel.y(max(low, min(high, g)))) for x, g in part],
                 f"line s{cls}")  # fmt: skip
    first = next(k for k, d in enumerate(days) if d[:4] == name)
    last = max(k for k, d in enumerate(days) if d[:4] == name)
    fig.text(panel.x((first + last) / 2), panel.top + panel.height + 16, name, "small",
             "middle")  # fmt: skip
    fig.marks.append("</g>")
    return reveal(f"y{i}", start, CYCLE)


def best_day(lines: list[dict[str, Any]], trial: str) -> tuple[str, float]:
    """The test day that saved a trial the most loss, and its share of all the loss saved.

    Args:
        lines: The paper's results.
        trial: The trial's name.

    Returns:
        The day, and its share of the total loss saved, in percent.
    """
    daily = next(x for x in lines if x["kind"] == "daily" and x["trial"] == trial)
    worst, day = min(zip(daily["difference"], daily["days"], strict=True))
    return day, 100 * worst / sum(daily["difference"])


def buildup(lines: list[dict[str, Any]]) -> str:
    """Figure 2, animated: the running gain of market fear on SPY, one year at a time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    paths = {t: running(lines, t)[FIRST - 1 :] for t, _, _ in LINES}
    days = sorted({d for p in paths.values() for d, _ in p})
    years = sorted({d[:4] for d in days})
    spy = paths[evs.SPY_TRIAL]
    peak = max(g for _, g in spy)
    end = spy[-1][1]
    day, share = best_day(lines, evs.SPY_TRIAL)
    fig = Figure(
        [f"Market fear's gain on SPY ends at {end:.1f}%, and comes in a few jumps:",
         f"one day, {day}, gives {share:.0f}% of the loss it saved"],
        ["The running gain of the model with the market's fear jump: the loss it saved so "
         "far, in percent",
         f"of the baseline's loss so far, out of sample from the {FIRST}th test day, one year "
         "at a time"],
        f"One line over {len(days)} trading days from {days[0][:4]} to {days[-1][:4]}. It "
        f"moves in a few steps, peaks at {peak:.1f}% and ends at {end:.1f}%. The largest step "
        f"is on {day}. The figure adds one year at a time.",
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (0, len(days) - 1), RUN)
    panel.grid_y([-4.0, -2.0, 0.0, 2.0, 4.0, 6.0, 8.0], 0)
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
