"""The figures of the paper on ``buy-write-pre-fomc-high-vix`` (#4213).

``scripts/buy_write_fomc_study.py`` writes ``results.jsonl``. ``scripts/unit_paper_figures.py``
registers each figure here, so ``tests/test_paper_figures.py`` redraws them and fails if stale.
"""

from __future__ import annotations

import sys
from itertools import accumulate
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from past_risk_figures import _rows  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "buy-write-pre-fomc-high-vix"
CYCLE = "10s"  # the loop of Figure 2
STOPS = (1998, 2002, 2006, 2010, 2014, 2018, 2022, 2027)  # the year at which each stage ends
HIGH, LOW = "c1", "c2"  # the colours of the high-VIX and the low-VIX days
START = 2002.23  # the record's first day, as a year


def _year(day: str) -> float:
    """A day as a year with a fraction.

    Args:
        day: The day, ``YYYY-MM-DD``.
    """
    return int(day[:4]) + (int(day[5:7]) - 1) / 12 + int(day[8:]) / 372


def groups(lines: list[dict]) -> str:  # long-function: one chart, mostly its words
    """Figure 1: the mean of the high-VIX and the low-VIX statement days, by span.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    wanted = (("BXMD", "unseen", "30-delta, 1994 to March 2002 (unseen)"),
              ("BXMD", "record", "30-delta, March 2002 to 2026"),
              ("BXM", "record", "the rule's index, March 2002 to 2026"))  # fmt: skip
    rows = [(said, _rows(lines, "split", asset=a, span=s, days="statement")[0])
            for a, s, said in wanted]  # fmt: skip
    first, last = rows[0][1], rows[-1][1]
    fig = Figure(
        [
            f"High-VIX statement days beat low-VIX ones by {last['gap']:.0f} basis points in the "
            "test, but by",
            f"only {first['gap']:.0f} in the eight years before it, which the rule never saw",
        ],
        [
            "Mean excess over bills on days with a scheduled FOMC statement, before costs, in "
            "basis points.",
            "Bars are two standard errors each way. Diamonds are high-VIX days and circles are "
            "low-VIX days.",
        ],
        "Pairs of means with error bars: "
        + "; ".join(f"{said}: {r['high']['mean']:.0f} on high-VIX days and {r['low']['mean']:.0f} "
                    "on low-VIX days" for said, r in rows) + ".",
    )  # fmt: skip
    panel = Panel(fig, (270, fig.body_top + 10, 410, 58 * len(rows)), (-20, 65), (0, 1))
    panel.grid_x([-20, 0, 20, 40, 60], 0)
    panel.vertical(0, "dip")
    panel.x_title("mean excess over bills, basis points")
    for i, (said, row) in enumerate(rows):
        y = panel.top + 58 * i + 30
        name, _, span = said.partition(", ")
        fig.text(panel.left - 14, y - 4, name, "", "end")
        fig.text(panel.left - 14, y + 13, span, "small", "end")
        for key, shift, colour in (("high", -10, HIGH), ("low", 10, LOW)):
            got = row[key]
            ends = [panel.x(got["mean"] + k * got["se"]) for k in (-2, 2)]
            fig.line(ends[0], y + shift, ends[1], y + shift, f"line s{colour}")
            x = panel.x(got["mean"])
            if key == "high":
                at = y + shift
                fig.path([(x - 6, at), (x, at - 6), (x + 6, at), (x, at + 6)], f"f{colour}",
                         close=True)  # fmt: skip
            else:
                fig.dot(x, y + shift, 5, f"f{colour}")
    below = panel.top + panel.height
    fig.legend(below + 60, [(f"f{HIGH}", "VIX above its 20-day mean (diamond)"),
                            (f"f{LOW}", "VIX at or below it (circle)")], 120)  # fmt: skip
    fig.bottom = below + 48
    return fig.render()


def paths(lines: list[dict]) -> str:  # long-function: one chart, revealed in stages
    """Figure 2, animated: the summed gain of the high-VIX and the low-VIX days, year by year.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    events = _rows(lines, "event")
    curves = {}
    for flag in (True, False):
        rows = [r for r in events if r["high"] is flag]
        total = accumulate(r["bxmd"] / 100 for r in rows)
        curves[flag] = [(1994.0, 0.0), *zip((_year(r["day"]) for r in rows), total, strict=True)]
    ends = {k: c[-1][1] for k, c in curves.items()}

    def at(flag: bool, year: float) -> float:
        """A group's summed gain at a time.

        Args:
            flag: Whether the group is the high-VIX one.
            year: The time.
        """
        return [v for y, v in curves[flag] if y <= year][-1]

    fig = Figure(
        [
            f"To the end of 2007 the two groups had earned nearly the same in total "
            f"({at(True, 2008):.0f}% and {at(False, 2008):.0f}%):",
            "the lead of the high-VIX days comes from a few jumps from 2008 on",
        ],
        [
            "Summed excess over bills on scheduled FOMC statement days, in percent, before costs. "
            "The index sells a 30-delta call,",
            "because its history starts before 1994. High-VIX days are fewer, "
            f"{sum(r['high'] for r in events)} of {len(events)}. The "
            "vertical line is the record's first day.",
        ],
        f"Two step lines from 1994 to 2026. High-VIX days end at {ends[True]:.0f}% and low-VIX "
        f"days at {ends[False]:.0f}%. At the start of the record they stand at "
        f"{at(True, START):.0f}% and {at(False, START):.0f}%.",
    )
    panel = Panel(fig, (56, fig.body_top + 14, 600, 240), (1994, 2027), (-4, 41))
    panel.grid_x([1995, 2000, 2005, 2010, 2015, 2020, 2025], 0)
    panel.grid_y([0, 10, 20, 30, 40], 0)
    panel.vertical(START, "dip")
    fig.text(panel.x(START) + 5, panel.top + 12, "the record starts", "small")
    starts = [80.0 * k / len(STOPS) for k in range(len(STOPS))]
    styles, before = [], 1994.0
    for k, stop in enumerate(STOPS):
        styles.append(reveal(f"bw{k}", starts[k], CYCLE))
        fig.marks.append(f'<g class="bw{k}">')
        for flag, colour in ((True, HIGH), (False, LOW)):
            points = [(before, at(flag, before))]
            for y, v in curves[flag]:
                if before < y <= stop:
                    points += [(y, points[-1][1]), (y, v)]
            points.append((min(stop, 2026.98), points[-1][1]))
            panel.curve(*zip(*points, strict=True), f"line s{colour}")
        fig.marks.append("</g>")
        before = float(stop)
    below = panel.top + panel.height
    for (cls, css), stop in zip(counter("bwn", starts, CYCLE), STOPS, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(56, below + 44, f"to the end of {stop - 1}: high-VIX days {at(True, stop):.1f}%, "
                 f"low-VIX days {at(False, stop):.1f}%", "head")  # fmt: skip
        fig.marks.append("</g>")
    for flag, said in ((True, "high"), (False, "low")):
        fig.text(panel.left + panel.width + 6, panel.y(ends[flag]) + 4, said, "small")
    fig.legend(below + 70, [(f"f{HIGH}", "VIX above its 20-day mean"),
                            (f"f{LOW}", "VIX at or below it")], 56)  # fmt: skip
    fig.motion = "".join(styles)
    fig.bottom = below + 58
    return fig.render()


def clock(lines: list[dict]) -> str:  # long-function: one chart, mostly its words
    """Figure 3: the gap by the window of the mean, for each age of the VIX.

    Args:
        lines: The rows of ``results.jsonl``.

    Returns:
        The SVG.
    """
    rows = _rows(lines, "clock")
    windows = sorted({r["window"] for r in rows})
    own = next(r for r in rows if (r["lag"], r["window"]) == (2, 20))
    larger = sum(r["t"] > own["t"] for r in rows)
    fresh = next(r for r in rows if (r["lag"], r["window"]) == (0, 20))
    fig = Figure(
        [
            f"The rule's setting gives a gap of {own['gap']:.0f} basis points, near the top of "
            f"the {len(rows)} settings;",
            f"the eve's own VIX, which a trader would see, gives {fresh['gap']:.0f}",
        ],
        [
            "Mean of the high-VIX statement days less that of the low-VIX ones, before costs, "
            "2002 to 2026. Each dot is one age",
            "of the VIX close, from the eve's to four trading days older. The ring is the rule. "
            "The rule was set before the test.",
        ],
        f"Dots of the gap at {len(windows)} windows from {windows[0]} to {windows[-1]} days. The "
        f"rule's gap is {own['gap']:.1f}. {larger} of the {len(rows)} settings have a larger "
        "t-statistic. At 5 days the gaps are near zero.",
    )
    panel = Panel(fig, (64, fig.body_top + 24, 610, 220), (-0.5, len(windows) - 0.5), (-6, 34))
    panel.head("gap, basis points")
    panel.grid_y([0, 10, 20, 30], 0)
    panel.horizontal(0, "dip")
    for i, window in enumerate(windows):
        fig.text(panel.x(i), panel.top + panel.height + 15, str(window), "small", "middle")
        for row in (r for r in rows if r["window"] == window):
            x, y = panel.x(i + (row["lag"] - 2) * 0.13), panel.y(row["gap"])
            colour = {0: "c3", 2: "ink"}.get(row["lag"], "neutral")
            if row is own:
                fig.dot(x, y, 9, "ink")
                fig.dot(x, y, 7, "bg2")
            fig.dot(x, y, 4.5, "ink" if colour == "ink" else f"f{colour}")
    panel.x_title("trading days in the VIX's mean (left to right in each group: 0 to 4 days old)")
    below = panel.top + panel.height
    fig.legend(below + 60, [("fc3", "the eve's close"),
                            ("ink", "two days older, as the rule reads it"),
                            ("fneutral", "one, three or four days older")], 64)  # fmt: skip
    fig.bottom = below + 48
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (groups, paths, clock)}
