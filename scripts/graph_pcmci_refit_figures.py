"""The figures of the paper on a PCMCI refit of the graph's PCMCI edges (#2598), from its results.

``scripts/graph_out_of_time.py`` writes the results, once for each build and way of refitting.
``scripts/paper_figures.py`` registers each figure here, so its test draws them again and fails
if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402
from graph_oot_figures import _line, _pct  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-pcmci-refit"
CYCLE = "9s"  # the animated figure's loop
BUILDS = ("2020-01-01", "2007-01-01")  # the builds, in the order of the panels
REFITS = (("bivariate", "c1", "one regression"), ("pcmci", "c2", "PCMCI"))  # key, colour, name
# The groups of PCMCI edges, with their names in the figure: the last is a subset of usable.
GROUPS = (("control", "control"), ("discovery", "other discovery"), ("usable", "usable"),
          ("tradable", "usable, tradable"))  # fmt: skip


def _row(lines: list[dict], build: str, refit: str, group: str) -> dict:
    """The replication line of one group of PCMCI edges, for one build and one refit.

    Args:
        lines: The paper's results.
        build: The build's date.
        refit: "bivariate" or "pcmci".
        group: A group of :data:`GROUPS`.

    Returns:
        The line.
    """
    if group == "tradable":
        return _line(lines, "usable_tradable", method="pcmci", build=build, refit=refit)
    return _line(lines, "replication", method="pcmci", build=build, refit=refit, group=group)


def groups(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: the share of PCMCI edges that replicate, by group and refit.

    Each panel is one build. The groups appear in turn, from the control to the usable edges
    onto a tradable ticker. Each group has the bivariate refit's bar and the PCMCI refit's bar.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    use = {r: _row(lines, BUILDS[0], r, "usable") for r, _, _ in REFITS}
    ctl = {r: _row(lines, BUILDS[0], r, "control") for r, _, _ in REFITS}
    fig = Figure(
        [f"Refitted with PCMCI itself, {_pct(use['pcmci']['replicated_rate'])} of usable PCMCI "
         f"edges of 2020 replicate, against",
         f"{_pct(ctl['pcmci']['replicated_rate'])} of edges that were not discoveries"],
        ["PCMCI edges of builds as of 2020-01-01 and 2007-01-01, refitted on the data after "
         "each build. The share",
         "with the build's sign and p < 0.05, refitted with one regression per edge or with "
         "PCMCI"],
        "Two panels, one for each build, each with four pairs of bars: the control, the "
        "discoveries that are not usable, the usable edges, and the usable edges onto a "
        "tradable ticker. In each pair, "
        "the first bar is the refit with one regression and the second the refit with PCMCI.",
    )  # fmt: skip
    top = max(_row(lines, b, f, g)["replicated_rate"] or 0.0
              for b in BUILDS for g, _ in GROUPS for f, _, _ in REFITS)  # fmt: skip
    cap = max(0.4, round(top + 0.1, 1))
    ticks = [round(cap * k / 4, 2) for k in range(5)]
    panels = columns(fig, 2, 50, fig.body_top + 30, 260, (0.0, 4.0), (0.0, cap), gap=50)
    styles = []
    for panel, build in zip(panels, BUILDS, strict=True):
        panel.grid_y(ticks, 2)
        panel.head(f"build as of {build}")
        for k, (group, label) in enumerate(GROUPS):
            styles.append(reveal(f"g{build[:4]}{k}", 15.0 + 20.0 * k, CYCLE))
            fig.marks.append(f'<g class="g{build[:4]}{k}">')
            left = panel.x(k + 0.18)
            width = (panel.x(1) - panel.x(0)) * 0.3
            for j, (refit, cls, _) in enumerate(REFITS):
                value = _row(lines, build, refit, group)["replicated_rate"] or 0.0
                fig.bar(left + j * width, panel.y(0), width - 2, panel.y(value) - panel.y(0),
                        f"f{cls}")  # fmt: skip
                fig.text(left + j * width + width / 2 - 1, panel.y(value) - 4, _pct(value),
                         "small", "middle")  # fmt: skip
            n = _row(lines, build, "pcmci", group)["n"]
            fig.text(panel.x(k + 0.5), panel.y(0) + 15, label, "small", "middle")
            fig.text(panel.x(k + 0.5), panel.y(0) + 29, f"n = {n:,}", "small", "middle")
            fig.marks.append("</g>")
    fig.legend(fig.body_top + 4, [(f"f{c}", f"refit with {n}") for _, c, n in REFITS])
    fig.bottom += 20
    fig.motion = "".join(styles)
    return fig.render()


# The tests whose lift the second figure compares: build method, refit, colour and name.
TESTS = (("granger", "bivariate", "c1", "Granger links, one regression"),
         ("pcmci", "bivariate", "c3", "PCMCI links, one regression"),
         ("pcmci", "pcmci", "c2", "PCMCI links, PCMCI"))  # fmt: skip


def lift(lines: list[dict], build: str, method: str, refit: str) -> float:
    """The daily usable edges' replication rate over the daily control's, for one test.

    Args:
        lines: The paper's results.
        build: The build's date.
        method: The method of the build's edges.
        refit: "bivariate" or "pcmci".

    Returns:
        The ratio.
    """
    rate = {g: _line(lines, "frequency_group", build=build, refit=refit, method=method,
                     frequency="daily", group=g)["replicated_rate"]
            for g in ("usable", "control")}  # fmt: skip
    return rate["usable"] / rate["control"]


def lifts(lines: list[dict]) -> str:
    """Figure 2: how many times the control's rate the daily usable edges replicate.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = {(b, m, r): lift(lines, b, m, r) for b in BUILDS for m, r, _, _ in TESTS}
    new, old = got[BUILDS[0], "pcmci", "pcmci"], got[BUILDS[1], "pcmci", "pcmci"]
    fig = Figure(
        [f"Tested with PCMCI, usable PCMCI edges replicate {new:.1f} times as often as",
         f"the control after the 2020 build, but only {old:.1f} times after the 2007 build"],
        ["Daily edges. The share of usable edges that replicate after the build, over the "
         "share of the control's edges,",
         "under the same refit. A ratio of 1 means no better than the control"],
        "Horizontal bars in two groups, one for each build. Each group has three bars: Granger "
        "edges refitted with one regression, PCMCI edges refitted with one regression, and "
        "PCMCI edges refitted with PCMCI. All bars are above 1.",
    )  # fmt: skip
    cap = max(6.0, float(int(max(got.values())) + 1))
    left, right, top, step = 250, 600, fig.body_top + 30, 26
    for tick in range(int(cap) + 1):
        x = left + (right - left) * tick / cap
        fig.line(x, top, x, top + step * 8 - 10, "grid")
        fig.text(x, top + step * 8 + 5, f"{tick}", "small", "middle")
    y = top
    for build in BUILDS:
        fig.text(left - 8, y + 12, f"build as of {build}", "head", "end")
        y += step
        for method, refit, cls, name in TESTS:
            value = got[build, method, refit]
            fig.bar(left, y, (right - left) * value / cap, step - 8, f"f{cls}")
            fig.text(left + (right - left) * value / cap + 5, y + 13, f"{value:.1f}×", "small")
            fig.text(left - 8, y + 13, name, "small", "end")
            y += step
    one = left + (right - left) / cap
    fig.line(one, top, one, top + step * 8 - 10, "dip")
    fig.bottom = top + step * 8 + 10
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (groups, lifts)}
