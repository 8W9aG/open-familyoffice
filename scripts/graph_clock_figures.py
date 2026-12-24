"""The figures of the paper on the graph's edges that the closes' hours make (#3882).

``scripts/graph_clock.py`` writes the results. ``scripts/paper_figures.py`` registers each figure
here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402
from graph_clock import kind  # noqa: E402
from graph_oot_figures import _line, _pct  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-clock"
CYCLE = "8s"  # the animated figure's loop
YAHOO = "yahoo-finance/"
GROUPS = (("overlap", "source closes later"), ("clean", "source doesn't"),
          ("control", "not a discovery"))  # fmt: skip
DAY = 17  # the last hour of a day session: an exchange settles its futures inside it
WINDOWS = (("fit", "on the build's own dates"), ("after", "after the build, 2020 to 2026"))
STOCK_NAME = "US stocks, funds"  # one label for every measured fund
CLASSES = {"future": "fc1", "currency": "fc2", "coin": "fc3", "index": "fneutral",
           "stock": "ink"}  # fmt: skip


def close(line: dict) -> tuple[str, int]:
    """A measured series' kind and the hour of its daily close.

    Args:
        line: The series' line of the results, with its best hours first.

    Returns:
        The kind, as :func:`graph_clock.kind` gives it, and the hour. A future's hour is the best
        one in the day session, because the night session has no settlement.
    """
    what = "index" if line["symbol"].startswith("^") else kind(YAHOO + line["symbol"])
    return what, next(h["hour"] for h in line["hours"] if what != "future" or h["hour"] <= DAY)


def hours(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 1: each measured series at the New York hour of its daily close.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    at: dict[int, list[tuple[str, str]]] = {}
    for x in lines:
        if x["experiment"] == "close":
            what, hour = close(x)
            name = STOCK_NAME if what == "stock" else x["symbol"]
            row = at.setdefault(hour, [])
            if (what, name) not in row:
                row.append((what, name))
    first, last = min(at), max(at)
    copper = close(_line(lines, "close", symbol="HG=F"))[1]
    fig = Figure(
        [f"Copper's daily close is taken at {copper}:00 in New York, and a stock's at 16:00.",
         f"The daily bars of one date end up to {last - first} hours apart"],
        ["Each series at the hour whose hour-to-hour returns agree best with its daily returns, "
         "from hourly bars of",
         "2024 to 2026. A close between two hours is drawn at the better of the two"],
        f"A chart with the New York hour from {first}:00 to {last}:00 across. Above each hour is "
        "a stack of the series that close then: most futures from 12:00 to 15:00, stocks and the "
        "stock index futures at 16:00, and currencies and coins at 19:00 to 20:00.",
    )  # fmt: skip
    left, right = 50.0, 700.0
    step, row_height = (right - left) / (last - first), 17
    base = fig.body_top + 40 + row_height * max(len(v) for v in at.values())
    fig.line(left - 30, base, right + 20, base, "grid")
    for hour in range(first, last + 1):
        x = left + step * (hour - first)
        fig.text(x, base + 18, f"{hour}:00", "small", "middle")
        for k, (what, name) in enumerate(sorted(at.get(hour, []))):
            y = base - 10 - row_height * k
            fig.dot(x - 26, y, 3.5, CLASSES[what])
            fig.text(x - 19, y + 4, name, "small")
    fig.legend(fig.body_top + 4, [(c, n) for n, c in CLASSES.items()])
    fig.bottom = base + 20
    return fig.render()


def refits(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 2, animated: the edges that a refit keeps, before and after the extra day.

    The refit as built appears first in both panels, and then the refit with the extra day.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = {(w, g, s): _line(lines, "refit", window=w, group=g, shift=s)["rate"]
           for w, _ in WINDOWS for g, _ in GROUPS for s in (0, 1)}  # fmt: skip
    fig = Figure(
        [f"Edges whose source closes later replicate {_pct(got['after', 'overlap', 0])} of the "
         f"time, against {_pct(got['after', 'clean', 0])} of the others.",
         f"With the source one more day back, {_pct(got['after', 'overlap', 1])} do"],
        ["The share of edges with the build's sign and p < 0.05. Solid: as built. Pale: with the "
         "source moved one more",
         "day back, which removes the overlap"],
        "Two panels, on the build's own dates and after the build, each with three pairs of bars: "
        "edges whose source closes later than its target, edges whose source does not, and edges "
        "that were not discoveries. The first group's solid bars are high in both panels, and its "
        "pale bars are near zero.",
    )  # fmt: skip
    panels = columns(fig, 2, 50, fig.body_top + 30, 250, (0.0, 3.0), (0.0, 1.1), gap=50)
    fig.motion = reveal("built", 10.0, CYCLE) + reveal("moved", 45.0, CYCLE)
    for panel, (window, name) in zip(panels, WINDOWS, strict=True):
        panel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
        panel.head(name)
        width = (panel.x(1) - panel.x(0)) * 0.36
        for k, (group, label) in enumerate(GROUPS):
            left = panel.x(k + 0.14)
            for shift, (cls, fill) in enumerate((("built", "fc1"), ("moved", "soft fc1"))):
                value = got[window, group, shift]
                fig.marks.append(f'<g class="{cls}">')
                fig.bar(left + shift * width, panel.y(0), width - 2,
                        panel.y(value) - panel.y(0), fill)  # fmt: skip
                fig.text(left + shift * width + width / 2 - 1, panel.y(value) - 4, _pct(value),
                         "small", "middle")  # fmt: skip
                fig.marks.append("</g>")
            fig.text(panel.x(k + 0.5), panel.y(0) + 15, label, "small", "middle")
    fig.bottom += 10
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (hours, refits)}
