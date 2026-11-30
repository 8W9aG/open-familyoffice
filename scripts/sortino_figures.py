"""The Sortino ratio paper's figures, from its recorded results (#29).

``scripts/paper_figures.py`` registers each one, so its test draws them again and fails if
a file differs from the results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402

SORTINO = Path(__file__).resolve().parents[1] / "papers" / "sortino-inference"
CYCLE = "8s"  # the animated figure's loop
# Each interval's colour class and name, the same in every figure.
METHODS = (("delta", "c1", "delta, i.i.d."), ("hac", "c3", "delta, HAC"),
           ("percentile", "neutral", "bootstrap percentile"),
           ("boot_t", "c2", "bootstrap-t"))  # fmt: skip
PROCESS_NAMES = {"normal": "Normal", "t5": "Student t(5)", "garch": "GARCH(1,1)",
                 "ar1": "AR(1), ρ = 0.2"}  # fmt: skip
DAILY_YEARS = (1, 3, 10)
FEW = 10  # the count of returns below the target that Figure 2 marks


def _cells(lines: list[dict], experiment: str, **settings: object) -> list[dict]:
    """The lines of one experiment whose settings match.

    Args:
        lines: The paper's results.
        experiment: The experiment.
        **settings: The settings that must match, such as ``process="normal"``.

    Returns:
        The lines, in the file's order.
    """
    return [c for c in lines if c["experiment"] == experiment
            and all(c[k] == v for k, v in settings.items())]  # fmt: skip


def _coverage_lines(panel: Panel, cells: list[dict]) -> None:
    """Each interval's coverage against the sample's length, one group per length.

    Each length's dots and the segments that reach them share the class ``y<k>``, so the
    animation shows them together.

    Args:
        panel: The panel.
        cells: The process's cells, shortest sample first.
    """
    fig = panel.figure
    for method, cls, _ in METHODS:
        for k, cell in enumerate(cells):
            fig.marks.append(f'<g class="y{k}">')
            if k:  # the segment from the shorter sample, shown with this one
                fig.line(panel.x(k - 1), panel.y(max(cells[k - 1][method], 0.8)), panel.x(k),
                         panel.y(max(cell[method], 0.8)), f"line s{cls}")  # fmt: skip
            fig.dot(panel.x(k), panel.y(max(cell[method], 0.8)), 3.5, f"f{cls}")
            fig.marks.append("</g>")


def coverage(lines: list[dict]) -> str:
    """Figure 1, animated: each interval's coverage, by process, as the years of data grow.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _cells(lines, "coverage", freq=252, ratio=1.0)
    worst = min(rows, key=lambda c: c["delta"])
    fig = Figure(
        [f"The i.i.d. interval covers as little as {worst['delta']:.1%} of the time, "
         f"under {PROCESS_NAMES[worst['process']]}"],
        ["Share of 1,000 replicates whose 95% interval covers the true annual Sortino ratio",
         "of 1, against 1, 3 and 10 years of daily returns, by return process"],
        "Line charts, animated through 1, 3 and 10 years. For four return processes, the "
        "coverage of four 95% intervals for a Sortino ratio of 1: the i.i.d. delta method, the "
        "HAC delta method, the bootstrap percentile and the bootstrap-t.",
    )  # fmt: skip
    panels = columns(fig, 4, 60, fig.body_top + 30, 200, (-0.3, 2.3), (0.80, 1.0))
    starts = [100 * 0.8 * i / len(DAILY_YEARS) for i in range(len(DAILY_YEARS))]
    styles = [reveal(f"y{k}", at, CYCLE) for k, at in enumerate(starts)]
    for i, (panel, process) in enumerate(zip(panels, PROCESS_NAMES, strict=True)):
        panel.grid_y([0.80, 0.85, 0.90, 0.95, 1.0], 2, labels=i == 0)
        for k, years in enumerate(DAILY_YEARS):  # the ticks name the years, not positions
            panel.vertical(k, "grid")
            fig.text(panel.x(k), panel.top + panel.height + 15, f"{years}y", "small", "middle")
        panel.head(PROCESS_NAMES[process])
        panel.horizontal(0.95, "dip")
        _coverage_lines(panel, sorted(_cells(rows, "coverage", process=process),
                                      key=lambda c: c["n"]))  # fmt: skip
    for (cls, css), years in zip(counter("n", starts, CYCLE), DAILY_YEARS, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panels[0].left, panels[0].top + panels[0].height + 34,
                 f"{years} year{'s' if years > 1 else ''} of daily returns", "head")  # fmt: skip
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(panels[0].top + panels[0].height + 62, [(f"f{c}", n) for _, c, n in METHODS])
    fig.bottom += 50
    return fig.render()


def downside(lines: list[dict]) -> str:
    """Figure 2: coverage on short monthly samples, against the returns below the target.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    shown = [m for m in METHODS if m[0] in ("delta", "boot_t")]
    few = [c for c in _cells(lines, "downside") if c["downside"] < FEW]
    low = min(min(c["delta"], c["boot_t"]) for c in few)
    fig = Figure(
        [f"With under {FEW} returns below the target, coverage falls as low as {low:.1%}"],
        ["Coverage of 1,000 replicates of monthly returns, 12 to 240 months, annual Sortino",
         "ratios 0.5 to 3, against the mean count of returns at or below the target, log scale"],
        "Scatter plots, one for Normal and one for Student t(5) monthly returns. Each dot is "
        "one setting: its mean count of returns below the target against the coverage of the "
        "i.i.d. delta interval and of the bootstrap-t interval.",
    )  # fmt: skip
    log = math.log10
    panels = columns(fig, 2, 60, fig.body_top + 30, 220, (log(3), log(130)), (0.78, 1.0))
    for i, (panel, process) in enumerate(zip(panels, ("normal", "t5"), strict=True)):
        panel.grid_y([0.80, 0.85, 0.90, 0.95, 1.0], 2, labels=i == 0)
        for count in (4, 10, 20, 50, 100):
            panel.vertical(log(count), "grid")
            fig.text(panel.x(log(count)), panel.top + panel.height + 15, str(count), "small",
                     "middle")  # fmt: skip
        panel.vertical(log(FEW), "dip")
        panel.horizontal(0.95, "dip")
        panel.head(PROCESS_NAMES[process])
        panel.x_title("mean returns at or below the target")
        for cell in _cells(lines, "downside", process=process):
            for method, cls, _ in shown:
                fig.dot(panel.x(log(cell["downside"])), panel.y(max(cell[method], 0.78)), 3.5,
                        f"f{cls}")  # fmt: skip
    fig.legend(panels[0].top + panels[0].height + 58, [(f"f{c}", n) for _, c, n in shown])
    fig.bottom += 40
    return fig.render()


def deflated(lines: list[dict]) -> str:
    """Figure 3: how often each rule promotes the best of N trials with no edge, 10 years.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rules = (("naive", "neutral", "undeflated Sortino"), ("deflated", "c1", "deflated Sortino"),
             ("dsr", "c2", "deflated Sharpe (DSR)"))  # fmt: skip
    rows = _cells(lines, "deflated", n=2520, ratio=0.0)
    top = max(c["deflated"] for c in rows)
    fig = Figure(
        [f"Deflated, the best of N edgeless trials passes at most {top:.1%} of the time"],
        ["Share of 1,000 replicates in which the best of N trials scores at least 0.95,",
         "over 10 years of daily returns, by return process and trial correlation"],
        "Line charts, one for each of four settings. For 2, 10, 50 and 200 trials with no edge, "
        "the share promoted by the undeflated Sortino ratio, the deflated Sortino ratio and "
        "the deflated Sharpe ratio.",
    )  # fmt: skip
    settings = (("normal", 0.0, "Normal"), ("normal", 0.5, "Normal, correlation 0.5"),
                ("t5", 0.0, "Student t(5)"), ("garch", 0.0, "GARCH(1,1)"))  # fmt: skip
    log = math.log10
    panels = columns(fig, 4, 60, fig.body_top + 30, 200, (log(1.5), log(270)), (0, 1.0))
    for i, (panel, (process, corr, name)) in enumerate(zip(panels, settings, strict=True)):
        panel.grid_y([0, 0.25, 0.5, 0.75, 1.0], 2, labels=i == 0)
        for trials in (2, 10, 50, 200):
            panel.vertical(log(trials), "grid")
            fig.text(panel.x(log(trials)), panel.top + panel.height + 15, str(trials), "small",
                     "middle")  # fmt: skip
        panel.horizontal(0.05, "dip")
        panel.head(name)
        panel.x_title("trials N")
        cells = sorted(_cells(rows, "deflated", process=process, corr=corr),
                       key=lambda c: c["trials"])  # fmt: skip
        for rule, cls, _ in rules:
            panel.curve([log(c["trials"]) for c in cells], [c[rule] for c in cells],
                        f"line s{cls}")  # fmt: skip
            for c in cells:
                fig.dot(panel.x(log(c["trials"])), panel.y(c[rule]), 3, f"f{cls}")
    fig.legend(panels[0].top + panels[0].height + 58, [(f"f{c}", n) for _, c, n in rules])
    fig.bottom += 40
    return fig.render()


def maxnull(lines: list[dict]) -> str:  # long-function: four panels of settings
    """Figure 4: the four rules' size with edgeless trials, and power with one edge, 10 years.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rules = (("deflated", "c1", "deflated Sortino"), ("dsr", "c2", "deflated Sharpe (DSR)"),
             ("max_sortino", "c3", "null maximum, Sortino"),
             ("max_sharpe", "neutral", "null maximum, Sharpe"))  # fmt: skip
    old = {(c["process"], c["corr"], c["trials"], c["ratio"]): c
           for c in _cells(lines, "deflated", n=2520)}  # fmt: skip
    # Each cell beside the same trials' deflated rules. Only a cell with an edge has finds.
    rows = [c | {k: v for k, v in old[c["process"], c["corr"], c["trials"], c["ratio"]].items()
                 if k in ("deflated", "dsr", "deflated_found", "dsr_found")}
            for c in _cells(lines, "maxnull", n=2520)]  # fmt: skip
    top = max(c["max_sortino"] for c in rows if not c["ratio"])
    fig = Figure(
        [f"A null-maximum threshold stays near its level, at most {top:.1%}, and finds more edges"],
        ["Share of 1,000 replicates in which each rule promotes the best of N trials, over",
         "10 years of daily returns: with no edge (size), and with one edge (power)"],
        "Line charts, one for each of four settings. For 10 and 50 trials, the share promoted "
        "by the deflated Sortino ratio, the DSR, and a threshold from the null distribution of "
        "the maximum, for the Sortino and the Sharpe ratio.",
    )  # fmt: skip
    settings = (("normal", 0.0, 0.0, "Normal, no edge"), ("normal", 0.5, 0.0,
                "correlation 0.5, no edge"), ("garch", 0.0, 0.0, "GARCH(1,1), no edge"),
                ("normal", 0.0, 2.0, "one edge, Sortino 2"))  # fmt: skip
    log = math.log10
    panels = columns(fig, 4, 60, fig.body_top + 30, 200, (log(7), log(70)), (0, 1.0))
    for i, (panel, (process, corr, ratio, name)) in enumerate(zip(panels, settings, strict=True)):
        panel.grid_y([0, 0.25, 0.5, 0.75, 1.0], 2, labels=i == 0)
        for trials in (10, 50):
            panel.vertical(log(trials), "grid")
            fig.text(panel.x(log(trials)), panel.top + panel.height + 15, str(trials), "small",
                     "middle")  # fmt: skip
        panel.horizontal(0.05, "dip")
        panel.head(name)
        panel.x_title("trials N")
        cells = sorted(_cells(rows, "maxnull", process=process, corr=corr, ratio=ratio),
                       key=lambda c: c["trials"])  # fmt: skip
        for rule, cls, _ in rules:
            key = f"{rule}_found" if ratio else rule  # power counts only the edge's promotion
            panel.curve([log(c["trials"]) for c in cells], [c[key] for c in cells],
                        f"line s{cls}")  # fmt: skip
            for c in cells:
                fig.dot(panel.x(log(c["trials"])), panel.y(c[key]), 3, f"f{cls}")
    fig.legend(panels[0].top + panels[0].height + 58, [(f"f{c}", n) for _, c, n in rules])
    fig.bottom += 40
    return fig.render()


def real(lines: list[dict]) -> str:
    """Figure 5: each interval's coverage on bootstrap samples of six real return series.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _cells(lines, "real")
    names = list(dict.fromkeys(c["process"] for c in rows))
    worst = min(rows, key=lambda c: c["delta"])
    fig = Figure(
        [f"On real returns the i.i.d. interval covers as little as {worst['delta']:.1%}, "
         f"on {worst['process']}"],
        ["Share of 1,000 bootstrap samples of each series whose 95% interval covers the",
         "series' own Sortino ratio, by sample: 3 and 10 years, daily and monthly"],
        "Dot charts, one for each of four sample kinds. For six series, the coverage of four 95% "
        "intervals: the i.i.d. delta method, the HAC delta method, the bootstrap percentile "
        "and the bootstrap-t.",
    )  # fmt: skip
    kinds = ((252, 3, "daily, 3 years"), (252, 10, "daily, 10 years"),
             (12, 3, "monthly, 3 years"), (12, 10, "monthly, 10 years"))  # fmt: skip
    low = min(0.80, min(c[m] for c in rows for m, _, _ in METHODS) - 0.01)
    panels = columns(fig, 4, 60, fig.body_top + 30, 200, (-0.6, len(names) - 0.4), (low, 1.0))
    for i, (panel, (freq, years, name)) in enumerate(zip(panels, kinds, strict=True)):
        panel.grid_y([round(low, 2), 0.90, 0.95, 1.0], 2, labels=i == 0)
        panel.horizontal(0.95, "dip")
        panel.head(name)
        for k, symbol in enumerate(names):
            fig.text(panel.x(k), panel.top + panel.height + 15, symbol.split("-")[0], "small",
                     "middle")  # fmt: skip
            (cell,) = _cells(rows, "real", process=symbol, freq=freq, n=years * freq)
            for j, (method, cls, _) in enumerate(METHODS):
                fig.dot(panel.x(k + (j - 1.5) * 0.15), panel.y(cell[method]), 3, f"f{cls}")
    fig.legend(panels[0].top + panels[0].height + 50, [(f"f{c}", n) for _, c, n in METHODS])
    fig.bottom += 40
    return fig.render()
