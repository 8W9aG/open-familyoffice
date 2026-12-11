"""The figures of the paper on the graph's edges after their build (#2437), from its results.

``scripts/graph_out_of_time.py`` writes the results. ``scripts/paper_figures.py`` registers each
figure here, so its test draws them again and fails if a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "graph-edges-out-of-time"
CYCLE = "9s"  # the animated figure's loop
METHODS = (("granger", "c1", "Granger"), ("pcmci", "c2", "PCMCI"))  # key, colour, name
GROUPS = (("control", "not a discovery"), ("discovery", "discovery, not usable"),
          ("usable", "usable"))  # fmt: skip
# The kinds of usable edge, by the datasets at each end, with their names in the figure.
KINDS = (("yahoo-finance -> fred", "market to FRED"),
         ("fred -> fred", "FRED to FRED"),
         ("fred -> yahoo-finance", "FRED to market"),
         ("yahoo-finance -> yahoo-finance", "market to market"))  # fmt: skip


def _line(lines: list[dict], experiment: str, **keys: object) -> dict:
    """The one line of an experiment whose fields match ``keys``.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.
        keys: The fields to match.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == experiment
                and all(x.get(k) == v for k, v in keys.items()))  # fmt: skip


def _pct(rate: float) -> str:
    """A rate as a whole percentage.

    Args:
        rate: The rate, from 0 to 1.

    Returns:
        Such as "41%".
    """
    return f"{100 * rate:.0f}%"


def groups(lines: list[dict]) -> str:  # long-function: one animated figure, its text first
    """Figure 1, animated: the share of edges that keep their sign and replicate, by group.

    The control appears first, then the discoveries, then the usable edges, in both panels.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rep = {(m, g): _line(lines, "replication", method=m, group=g) for m, _, _ in METHODS
           for g, _ in GROUPS}  # fmt: skip
    use, ctl = rep["granger", "usable"], rep["granger", "control"]
    fig = Figure(
        [f"After the build, {_pct(use['replicated_rate'])} of usable Granger edges replicate, "
         f"against {_pct(ctl['replicated_rate'])} of edges",
         "that were not discoveries. Most still fail to replicate"],
        ["Edges of a build as of 2020-01-01, refitted on 2020 to 2026. Pale: same sign as the "
         "build. Solid: same sign",
         "and p < 0.05. The grey line is a coin's 50% for the sign"],
        "Two panels, Granger and PCMCI, each with three pairs of bars: not a discovery, "
        "discovery but not usable, and usable. In each panel the bars rise from the first group "
        "to the last. The pale bars of the sign stay between about 50% and 80%. The solid bars "
        "of replication stay below about 45%.",
    )  # fmt: skip
    panels = columns(fig, 2, 50, fig.body_top + 30, 260, (0.0, 3.0), (0.0, 1.0), gap=50)
    styles = []
    for panel, (method, cls, name) in zip(panels, METHODS, strict=True):
        panel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
        panel.head(name)
        panel.horizontal(0.5, "dip")
        for k, (group, label) in enumerate(GROUPS):
            row = rep[method, group]
            styles.append(reveal(f"g{method}{k}", 15.0 + 25.0 * k, CYCLE))
            fig.marks.append(f'<g class="g{method}{k}">')
            left = panel.x(k + 0.18)
            width = (panel.x(1) - panel.x(0)) * 0.3
            for j, (key, opacity) in enumerate((("same_sign_rate", "soft "),
                                                ("replicated_rate", ""))):  # fmt: skip
                value = row[key]
                fig.bar(left + j * width, panel.y(0), width - 2, panel.y(value) - panel.y(0),
                        f"{opacity}f{cls}")  # fmt: skip
                fig.text(left + j * width + width / 2 - 1, panel.y(value) - 4, _pct(value),
                         "small", "middle")  # fmt: skip
            fig.text(panel.x(k + 0.5), panel.y(0) + 15, label, "small", "middle")
            fig.text(panel.x(k + 0.5), panel.y(0) + 29, f"n = {row['n']:,}", "small", "middle")
            fig.marks.append("</g>")
    fig.bottom += 20
    fig.motion = "".join(styles)
    return fig.render()


def bins(lines: list[dict]) -> str:
    """Figure 2: the share of edges that replicate after the build, by the build's q-value.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = {m: [x for x in lines if x["experiment"] == "q_bin" and x["method"] == m]
            for m, _, _ in METHODS}  # fmt: skip
    first = rows["granger"][0]
    fig = Figure(
        [f"The smaller an edge's q-value in the build, the likelier it replicates: "
         f"{_pct(first['replicated_rate'])} of Granger",
         f"edges with q at most {first['high']} replicate after it"],
        ["The share of edges with the same sign and p < 0.05 from 2020 to 2026, by the bin of "
         "the build's q-value"],
        "Lines for Granger and PCMCI over five bins of q, from at most 0.001 to above 0.5. "
        "Both fall from left to right.",
    )  # fmt: skip
    labels = [f"q ≤ {r['high']}" if r["low"] == 0.0 else f"{r['low']} < q ≤ {r['high']}"
              for r in rows["granger"]]  # fmt: skip
    (panel,) = columns(fig, 1, 50, fig.body_top + 34, 240, (-0.5, len(labels) - 0.5),
                       (0.0, 0.8), right=90)  # fmt: skip
    panel.grid_y([0.0, 0.2, 0.4, 0.6, 0.8], 1)
    panel.head("share that replicates")
    for k, label in enumerate(labels):
        fig.text(panel.x(k), panel.y(0) + 15, label, "small", "middle")
    for method, cls, name in METHODS:
        got = [(k, r["replicated_rate"]) for k, r in enumerate(rows[method])
               if r["replicated_rate"] is not None]  # fmt: skip
        if not got:
            continue
        panel.curve([k for k, _ in got], [v for _, v in got], f"line s{cls}")
        for k, v in got:
            fig.dot(panel.x(k), panel.y(v), 4, f"f{cls}")
        fig.text(panel.x(got[0][0]) + 8, panel.y(got[0][1]) - 6, name, "small")
    fig.legend(fig.body_top + 4, [(f"f{c}", n) for _, c, n in METHODS])
    return fig.render()


def kinds(lines: list[dict]) -> str:
    """Figure 3: usable Granger edges by the datasets at their ends, and onto tradable tickers.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [(label, _line(lines, "usable_kind", method="granger", kind=key))
            for key, label in KINDS]  # fmt: skip
    rows.append(("onto a tradable ticker", _line(lines, "usable_tradable", method="granger")))
    best, trade = rows[0][1], rows[-1][1]
    fig = Figure(
        [f"Usable edges into FRED's series replicate ({_pct(best['replicated_rate'])}); "
         f"usable edges onto tradable tickers",
         f"mostly do not ({_pct(trade['replicated_rate'])}), and keep a median "
         f"{_pct(trade['median_size_ratio'])} of their size"],
        ["Usable Granger edges of the build as of 2020-01-01. Left: the share that replicates "
         "from 2020 to 2026.",
         "Right: the median of the refit's size over the build's"],
        "Two panels of horizontal bars for five groups of usable edges: market to FRED, FRED "
        "to FRED, FRED to market, market to market, and onto a tradable ticker. Market to FRED "
        "has the longest bars in both panels. Market to market and onto a tradable ticker have "
        "short bars in both.",
    )  # fmt: skip
    top, step = fig.body_top + 30, 34
    height = step * len(rows)
    for left, key, head, cap in ((200, "replicated_rate", "share that replicates", 1.0),
                                 (500, "median_size_ratio", "size after over size before",
                                  1.2)):  # fmt: skip
        right = left + 230
        fig.text(left, top - 8, head, "head")
        for tick in (0.0, 0.5, 1.0):
            x = left + (right - left) * tick / cap
            fig.line(x, top, x, top + height, "grid")
            fig.text(x, top + height + 15, f"{tick:.1f}", "small", "middle")
        for k, (label, row) in enumerate(rows):
            y = top + k * step + 6
            value = row[key] or 0.0
            cls = "fneutral" if label == "onto a tradable ticker" else "fc1"
            fig.bar(left, y, (right - left) * min(value, cap) / cap, step - 14, cls)
            fig.text(left + (right - left) * min(value, cap) / cap + 5, y + 14, f"{value:.2f}",
                     "small")  # fmt: skip
            if left == 200:
                fig.text(left - 8, y + 14, f"{label} ({row['n']:,})", "", "end")
    fig.bottom = top + height
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (groups, bins, kinds)}
