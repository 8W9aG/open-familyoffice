"""The figures of the paper on PCMCI and Granger edges at five build dates (#2726).

``scripts/graph_out_of_time.py`` writes the results, once for each build, window and way of
refitting. ``scripts/paper_figures.py`` registers each figure here, so its test draws them again
and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402
from graph_oot_figures import _line, _pct  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-build-dates"
CYCLE = "10s"  # the animated figure's loop
TICK = 0.05  # the step between the grid lines of the rates' figure
FULL = "2026-12-08T08:47:59+00:00"  # the end of every full window: #2598's reading
WINDOWS = (("5y", "five years after the build"), ("full", "to December 2026"))  # key, name
# Each method's test: the build's method, its refit, the colour class and the name.
TESTS = (("granger", "bivariate", "1", "Granger edges, one regression"),
         ("pcmci", "pcmci", "2", "PCMCI edges, PCMCI"))  # fmt: skip


def builds(lines: list[dict]) -> list[str]:
    """The build dates of the results, oldest first.

    Args:
        lines: The paper's results.

    Returns:
        The dates, such as "2007-01-01".
    """
    return sorted({x["build"] for x in lines})


def until(build: str, window: str) -> str:
    """The end of a build's window, as each results line names it.

    Args:
        build: The build's date.
        window: "5y" for five years after the build, or "full".

    Returns:
        The time, ISO 8601.
    """
    if window == "full":
        return FULL
    return f"{int(build[:4]) + 5}{build[4:]}T00:00:00+00:00"


def rate(lines: list[dict], build: str, window: str, method: str, refit: str,
         group: str) -> float:  # fmt: skip
    """The replication rate of one group of daily edges.

    Args:
        lines: The paper's results.
        build: The build's date.
        window: "5y" or "full".
        method: The method of the build's edges.
        refit: "bivariate" or "pcmci".
        group: "usable", "discovery" or "control".

    Returns:
        The share of the group's daily edges that replicate.
    """
    return _line(lines, "frequency_group", build=build, until=until(build, window),
                 refit=refit, method=method, frequency="daily",
                 group=group)["replicated_rate"]  # fmt: skip


def lift(lines: list[dict], build: str, window: str, method: str, refit: str) -> float:
    """The daily usable edges' replication rate over the daily control's, for one test.

    Args:
        lines: The paper's results.
        build: The build's date.
        window: "5y" or "full".
        method: The method of the build's edges.
        refit: "bivariate" or "pcmci".

    Returns:
        The ratio.
    """
    return (rate(lines, build, window, method, refit, "usable")
            / rate(lines, build, window, method, refit, "control"))  # fmt: skip


def tradable(lines: list[dict], build: str, window: str, method: str, refit: str) -> float:
    """The replication rate of the usable edges onto a tradable ticker, for one test.

    Args:
        lines: The paper's results.
        build: The build's date.
        window: "5y" or "full".
        method: The method of the build's edges.
        refit: "bivariate" or "pcmci".

    Returns:
        The share that replicates.
    """
    return _line(lines, "usable_tradable", build=build, until=until(build, window),
                 refit=refit, method=method)["replicated_rate"]  # fmt: skip


def wins(lines: list[dict], window: str) -> int:
    """At how many build dates PCMCI's daily lift beats Granger's, on one window.

    Args:
        lines: The paper's results.
        window: "5y" or "full".

    Returns:
        The count.
    """
    return sum(lift(lines, b, window, "pcmci", "pcmci")
               > lift(lines, b, window, "granger", "bivariate") for b in builds(lines))  # fmt: skip


def lifts(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: the daily lift of each method by build date, on each window.

    The dates appear in turn, oldest first, so that each date is read against the one before.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    dates = builds(lines)
    years = [int(b[:4]) for b in dates]
    got = {(b, w, m): lift(lines, b, w, m, r)
           for b in dates for w, _ in WINDOWS for m, r, _, _ in TESTS}  # fmt: skip
    five, full = wins(lines, "5y"), wins(lines, "full")
    fig = Figure(
        [f"PCMCI's usable edges beat Granger's at {five} of {len(dates)} build dates on a "
         "five-year window,",
         f"and at {full} of {len(dates)} on the window to December 2026"],
        ["Daily edges. The share of usable edges that replicate after the build, over the "
         "share of the control's edges,",
         "under the method's own test. The grey line marks a ratio of 1, no better than the "
         "control"],
        f"Two line charts, one for each window, with the build year from {years[0]} to "
        f"{years[-1]} across. Each has two lines: the ratio for Granger edges refitted with one "
        "regression, and the ratio for PCMCI edges refitted with PCMCI. The points appear one "
        "build date at a time.",
    )  # fmt: skip
    cap = max(4.0, float(int(max(got.values())) + 1))
    panels = columns(fig, 2, 50, fig.body_top + 30, 240, (years[0] - 1, years[-1] + 1),
                     (0.0, cap), gap=50)  # fmt: skip
    styles = []
    for panel, (window, name) in zip(panels, WINDOWS, strict=True):
        panel.grid_y([float(k) for k in range(int(cap) + 1)], 0)
        panel.grid_x([float(y) for y in years], 0)
        panel.head(name)
        panel.horizontal(1.0, "dip")
        for k, (build, year) in enumerate(zip(dates, years, strict=True)):
            styles.append(reveal(f"d{window}{k}", 10.0 + 80.0 * k / len(dates), CYCLE))
            fig.marks.append(f'<g class="d{window}{k}">')
            for method, _refit, cls, _ in TESTS:
                value = got[build, window, method]
                if k:  # the segment from the date before, so the line grows with the dates
                    before = got[dates[k - 1], window, method]
                    fig.line(panel.x(years[k - 1]), panel.y(before), panel.x(year),
                             panel.y(value), f"line sc{cls}")  # fmt: skip
                other = next(got[build, window, m] for m, _, _, _ in TESTS if m != method)
                below = 16 if value < other else -7  # the lower label goes under its dot
                fig.dot(panel.x(year), panel.y(value), 3.5, f"fc{cls}")
                fig.text(panel.x(year), panel.y(value) + below, f"{value:.1f}", "small",
                         "middle")  # fmt: skip
            fig.marks.append("</g>")
    fig.legend(fig.body_top + 4, [(f"fc{c}", n) for _, _, c, n in TESTS])
    fig.bottom += 20
    fig.motion = "".join(styles)
    return fig.render()


def tradables(lines: list[dict]) -> str:  # long-function: one two-panel figure, its text first
    """Figure 2: the usable edges onto a tradable ticker, against the control, on five years.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    dates = builds(lines)
    got = {(b, m): (tradable(lines, b, "5y", m, r),
                    _line(lines, "replication", build=b, until=until(b, "5y"), refit=r,
                          method=m, group="control")["replicated_rate"])
           for b in dates for m, r, _, _ in TESTS}  # fmt: skip
    span = {m: (min(got[b, m][0] for b in dates), max(got[b, m][0] for b in dates))
            for m, _, _, _ in TESTS}  # fmt: skip
    fig = Figure(
        [f"Granger's usable edges onto a tradable ticker replicate in {_pct(span['granger'][0])} "
         f"to {_pct(span['granger'][1])}",
         f"of cases after each build, and PCMCI's in {_pct(span['pcmci'][0])} to "
         f"{_pct(span['pcmci'][1])}"],
        ["The share of usable edges onto a tradable ticker that replicate in the five years "
         "after the build (coloured bar),",
         "beside the share of the method's control (grey bar), under the method's own test"],
        "Two panels, one for each method, each with a pair of bars for each build date: the "
        "usable edges onto a tradable ticker and the control.",
    )  # fmt: skip
    top = max(v for pair in got.values() for v in pair)
    steps = int(top / TICK) + 1  # whole ticks of 5 points, above the highest bar
    cap = TICK * steps
    ticks = [TICK * k for k in range(steps + 1)]
    panels = columns(fig, 2, 50, fig.body_top + 30, 220, (0.0, float(len(dates))), (0.0, cap),
                     gap=50)  # fmt: skip
    for panel, (method, _refit, cls, name) in zip(panels, TESTS, strict=True):
        panel.grid_y(ticks, labels=False)
        for tick in ticks:
            fig.text(panel.left - 7, panel.y(tick) + 4, _pct(tick), "small", "end")
        panel.head(name)
        width = (panel.x(1) - panel.x(0)) * 0.36
        for k, build in enumerate(dates):
            left = panel.x(k + 0.14)
            fills = (f"fc{cls}", "fneutral")  # the usable edges' bar, then the control's
            for j, (value, fill) in enumerate(zip(got[build, method], fills, strict=True)):
                fig.bar(left + j * width, panel.y(0), width - 2, panel.y(value) - panel.y(0),
                        fill)  # fmt: skip
                fig.text(left + j * width + width / 2 - 1, panel.y(value) - 4, _pct(value),
                         "small", "middle")  # fmt: skip
            fig.text(panel.x(k + 0.5), panel.y(0) + 15, build[:4], "small", "middle")
    fig.legend(fig.body_top + 4, [("fc1", "usable, tradable (Granger)"),
                                  ("fc2", "usable, tradable (PCMCI)"),
                                  ("fneutral", "control")])  # fmt: skip
    fig.bottom += 10
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (lifts, tradables)}
