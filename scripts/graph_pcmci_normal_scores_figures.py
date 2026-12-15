"""The figures of the paper on graph PCMCI on normal scores (#2990).

``scripts/graph_out_of_time.py`` writes the results for each build date, window and score
variant. ``scripts/paper_figures.py`` registers each figure here, so its test draws them again
and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel, columns  # noqa: E402
from graph_oot_figures import _line, _pct  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-pcmci-normal-scores"
CYCLE = "10s"  # the animated figure's loop
FULL = "2026-12-14T00:00:00+00:00"  # the end of every full window: this study's reading
WINDOWS = (("5y", "five years after the build"), ("full", "to December 2026"))  # key, name
# Each series: key, method, refit, scores value in results (None when omitted), colour, label.
SERIES = (
    ("none", "pcmci", "pcmci", None, "neutral", "PCMCI as built"),
    ("granger", "granger", "bivariate", None, "c1", "Granger"),
    ("normal", "pcmci", "pcmci", "normal", "c2", "PCMCI, normal scores"),
    ("winsorized", "pcmci", "pcmci", "winsorized", "c3", "PCMCI, Winsorized"),
)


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


def _pick(lines: list[dict], experiment: str, scores: str | None, **where: object) -> dict:
    """The unique line matching ``experiment``, ``scores`` (or absent when None) and ``where``.

    Args:
        lines: The paper's results.
        experiment: The experiment name.
        scores: Expected ``scores`` field, or None when the line has no ``scores`` key.
        **where: More exact field matches.

    Returns:
        The matching line.
    """
    sub = [x for x in lines if x.get("scores") == scores]
    return _line(sub, experiment, **where)


def lift(lines: list[dict], build: str, window: str, method: str, refit: str,
         scores: str | None) -> float:  # fmt: skip
    """The daily usable links' replication rate over the daily control's, for one series.

    Args:
        lines: The paper's results.
        build: The build's date.
        window: "5y" or "full".
        method: "granger" or "pcmci".
        refit: "bivariate" or "pcmci".
        scores: None, "normal" or "winsorized".

    Returns:
        The ratio.
    """
    u = until(build, window)
    use = _pick(lines, "frequency_group", scores, build=build, until=u, refit=refit,
                method=method, frequency="daily", group="usable")["replicated_rate"]  # fmt: skip
    ctrl = _pick(lines, "frequency_group", scores, build=build, until=u, refit=refit,
                 method=method, frequency="daily", group="control")["replicated_rate"]  # fmt: skip
    return use / ctrl


def tradable(lines: list[dict], build: str, method: str, refit: str,
             scores: str | None) -> tuple[float, float]:  # fmt: skip
    """The five-year replication rate and control ratio of usable links onto tradable tickers.

    Args:
        lines: The paper's results.
        build: The build's date.
        method: "granger" or "pcmci".
        refit: "bivariate" or "pcmci".
        scores: None, "normal" or "winsorized".

    Returns:
        ``(replicated_rate, ratio_to_control)``.
    """
    u = until(build, "5y")
    rate = _pick(lines, "usable_tradable", scores, build=build, until=u, refit=refit,
                 method=method)["replicated_rate"]  # fmt: skip
    ctrl = _pick(lines, "replication", scores, build=build, until=u, refit=refit,
                 method=method, group="control")["replicated_rate"]  # fmt: skip
    return rate, rate / ctrl


def lifts(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: the daily usable-link lift of each variant by build date and window.

    The variants appear in turn: PCMCI as built, Granger, PCMCI on normal scores, and PCMCI on
    Winsorized normal scores.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    dates = builds(lines)
    years = [int(b[:4]) for b in dates]
    got = {(b, w, key): lift(lines, b, w, method, refit, scores)
           for b in dates for w, _ in WINDOWS
           for key, method, refit, scores, _, _ in SERIES}  # fmt: skip
    wins_5y = sum(got[b, "5y", "normal"] > got[b, "5y", "none"] for b in dates)
    wins_gr = sum(got[b, "5y", "normal"] > got[b, "5y", "granger"] for b in dates)
    fig = Figure(
        [f"PCMCI on normal scores beats PCMCI as built at {wins_5y} of {len(dates)} build dates,",
         f"and beats Granger at {wins_gr} of {len(dates)} on a five-year window"],
        ["Daily usable links: share that replicate after the build over the daily control's "
         "share, under each method's own test.",
         "The grey line marks a lift of 1. The four series appear in turn"],
        f"Two line charts, for the five-year window and the window to December 2026, with build "
        f"years {years[0]} to {years[-1]} across. Four lines compare PCMCI as built, Granger, "
        "PCMCI on normal scores and PCMCI on Winsorized normal scores.",
    )  # fmt: skip
    cap = float(int(max(got.values()) / 2) * 2 + 2)
    step = 2 if cap <= 12 else 4
    panels = columns(fig, 2, 50, fig.body_top + 34, 240, (years[0] - 1, years[-1] + 1),
                     (0.0, cap), gap=50)  # fmt: skip
    styles = [reveal(f"s{k}", 10.0 + 70.0 * k / len(SERIES), CYCLE) for k in range(len(SERIES))]
    for panel, (window, name) in zip(panels, WINDOWS, strict=True):
        panel.grid_y([float(v) for v in range(0, int(cap) + 1, step)], 0)
        panel.grid_x([float(y) for y in years], 0)
        panel.head(name)
        panel.horizontal(1.0, "dip")
        for k, (key, _, _, _, cls, _) in enumerate(SERIES):
            fig.marks.append(f'<g class="s{k}">')
            pts = [(panel.x(y), panel.y(got[b, window, key]))
                   for b, y in zip(dates, years, strict=True)]  # fmt: skip
            fig.path(pts, f"line s{cls}")
            for b, (x, y) in zip(dates, pts, strict=True):
                fig.dot(x, y, 3.2, f"f{cls}")
                if key in ("none", "normal"):
                    dy = 15 if key == "none" else -7
                    fig.text(x, y + dy, f"{got[b, window, key]:.1f}", "small", "middle")
            fig.marks.append("</g>")
    fig.legend(fig.body_top + 6, [(f"f{c}", n) for _, _, _, _, c, n in SERIES])
    fig.bottom += 20
    fig.motion = "".join(styles)
    return fig.render()


def tradables(lines: list[dict]) -> str:  # long-function: one two-panel figure, its text first
    """Figure 2: usable links onto tradable tickers on the five-year window, rate and lift.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    dates = builds(lines)
    got = {(b, key): tradable(lines, b, method, refit, scores)
           for b in dates for key, method, refit, scores, _, _ in SERIES}  # fmt: skip
    norm_wins = sum(got[b, "normal"][0] > got[b, "winsorized"][0] for b in dates)
    fig = Figure(
        [f"On tradable tickers, plain normal scores beat Winsorized scores at {norm_wins} of "
         f"{len(dates)} dates,",
         "and beat PCMCI as built at every date"],
        ["Usable links onto tradable tickers on the five-year window: replication rate (left) "
         "and ratio to each method's",
         "own control (right)"],
        "Two grouped bar charts across the five build dates. Left: share of usable links onto "
        "tradable tickers that replicate. Right: ratio of that share to each method's control.",
    )  # fmt: skip
    rate_top = 0.05 * (int(max(v[0] for v in got.values()) / 0.05) + 1)
    lift_top = float(int(max(v[1] for v in got.values()) / 2) * 2 + 2)
    left, right_box = columns(fig, 2, 52, fig.body_top + 34, 220, (0.0, float(len(dates))),
                              (0.0, rate_top), gap=52)  # fmt: skip
    right = Panel(fig, (right_box.left, right_box.top, right_box.width, right_box.height),
                  (0.0, float(len(dates))), (0.0, lift_top))  # fmt: skip
    rate_ticks = [0.10 * k for k in range(int(rate_top / 0.10) + 1)]
    left.grid_y(rate_ticks, labels=False)
    for tick in rate_ticks:
        fig.text(left.left - 7, left.y(tick) + 4, _pct(tick), "small", "end")
    left.head("replication rate")
    lift_ticks = [float(k) for k in range(0, int(lift_top) + 1, 2)]
    right.grid_y(lift_ticks, 0)
    right.horizontal(1.0, "dip")
    right.head("lift over control")
    width = (left.x(1) - left.x(0)) * 0.19
    for panel, idx in ((left, 0), (right, 1)):
        for k, b in enumerate(dates):
            x0 = panel.x(k + 0.12)
            for j, (key, _, _, _, cls, _) in enumerate(SERIES):
                val = got[b, key][idx]
                fig.bar(x0 + j * width, panel.y(0), width - 1.5, panel.y(val) - panel.y(0),
                        f"f{cls}")  # fmt: skip
            fig.text(panel.x(k + 0.5), panel.y(0) + 15, b[:4], "small", "middle")
    fig.legend(fig.body_top + 6, [(f"f{c}", n) for _, _, _, _, c, n in SERIES])
    fig.bottom += 15
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (lifts, tradables)}
