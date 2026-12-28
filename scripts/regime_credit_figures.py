"""The figures of the paper on credit in the regime model (#4608), from its results.

``scripts/regime_credit_report.py`` writes the results. ``scripts/paper_figures.py`` registers
each figure, so ``tests/test_paper_figures.py`` checks that every SVG matches them.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "regime-credit-condition"
CYCLE = "10s"  # the animated figure's loop
UNTIL = 80.0  # the share of the loop, in percent, by which the last years show
STEP = 3  # the years that appear at a time
BINS = 0.02  # the width of a bar of placebos, in Sharpe ratio
NAMES = {"B": "B, the gate", "C": "C, the scale"}
LOSSES = {"mean": "The past mean", "S2": "S2: credit, no VIX", "V": "V: VIX and term spread",
          "S1": "S1: V and high yield", "P": "P: V and credit",
          "without credit": "Regression on the VIX",
          "with credit": "The same, and credit"}  # fmt: skip
SPANS = {"1990–1992": (1991.08, 1993.0), "1998–2002": (1998.0, 2003.0),
         "2007–2009": (2007.5, 2010.0), "2020": (2020.0, 2021.0),
         "2022–2023": (2022.0, 2024.0)}  # fmt: skip

Row = dict[str, Any]


def _kind(lines: list[Row], kind: str) -> list[Row]:
    """The result lines of one kind.

    Args:
        lines: The paper's results.
        kind: The kind.

    Returns:
        The lines.
    """
    return [x for x in lines if x["kind"] == kind]


def gaps(lines: list[Row]) -> str:
    """Figure 1: the change of the mean Sharpe ratio with real credit, among the placebos.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _kind(lines, "gap")
    b, c = (r["P-V"] for r in rows)
    fig = Figure(
        ["A real credit spread does not make the regime model's gate or scale",
         "reliably better than the same model without it"],
        ["The mean Sharpe ratio of 16 strategies with credit in the model, less that without.",
         "Bars: 100 placebos, whose credit is shifted in time; dot and line: the real spread, "
         "with its 90% interval"],
        "Two panels, each a histogram of 100 placebo gaps with the real gap above it. "
        + " ".join(f"{NAMES[r['variant']]}: real gap {g['gap']:+.3f}, from {g['low']:+.3f} to "
                   f"{g['high']:+.3f}; placebos from {min(r['placebos']):+.3f} to "
                   f"{max(r['placebos']):+.3f}." for r, g in zip(rows, (b, c), strict=True)),
    )  # fmt: skip
    values = [v for r in rows for v in (*r["placebos"], r["P-V"]["low"], r["P-V"]["high"])]
    low, high = (f(v * 10) / 10 for f, v in ((math.floor, min(values)), (math.ceil, max(values))))
    for k, r in enumerate(rows):
        counts: dict[int, int] = {}
        for v in r["placebos"]:
            at = math.floor(v / BINS)
            counts[at] = counts.get(at, 0) + 1
        most = 5 * math.ceil(max(counts.values()) / 5)
        panel = Panel(fig, (50 + 350 * k, fig.body_top + 70, 300, 200), (low, high), (0, most))
        panel.grid_y(list(range(0, most + 1, 5)), 0)
        ticks = range(round(low * 10), round(high * 10) + 1)
        panel.grid_x([t / 10 for t in ticks], 1)
        fig.text(panel.left, panel.top - 48, f"{NAMES[r['variant']]}: placebos", "head")
        for at, n in counts.items():
            x = panel.x(at * BINS)
            fig.bar(x + 0.5, panel.y(n), panel.x((at + 1) * BINS) - x - 1,
                    panel.y(0) - panel.y(n), "fneutral")  # fmt: skip
        panel.vertical(0, "curve")
        g, y = r["P-V"], panel.top - 20
        fig.line(panel.x(g["low"]), y, panel.x(g["high"]), y, "range sc1")
        fig.dot(panel.x(g["gap"]), y, 5, "fc1")
        panel.x_title("Change of the mean Sharpe ratio")
    base = panel.top + panel.height
    fig.legend(base + 56, [("fc1", "real credit spread"), ("fneutral", "placebos")])
    fig.bottom = base + 64
    return fig.render()


def _quarters(row: Row) -> dict[float, dict[str, float]]:
    """The share of each quarter's days on which each gate is open.

    Args:
        row: The shares by month.

    Returns:
        The shares under V and P, by the quarter's start in years.
    """
    months: dict[float, list[int]] = {}
    for i, month in enumerate(row["months"]):
        months.setdefault(int(month[:4]) + (int(month[5:]) - 1) // 3 / 4, []).append(i)
    return {at: {n: sum(row[n][i] for i in found) / len(found) for n in ("V", "P")}
            for at, found in months.items()}  # fmt: skip


def _bars(fig: Figure, panel: Panel, shares: dict[float, float], first: int,
          colour: str) -> None:  # fmt: skip
    """Draw a gate's quarters, in groups of :data:`STEP` years that appear in turn.

    Args:
        fig: The figure.
        panel: The gate's panel.
        shares: The share of days open, by quarter.
        first: The first year.
        colour: The bars' class.
    """
    for e in range(int((max(shares) - first) // STEP) + 1):
        fig.marks.append(f'<g class="y{e}">')
        for at, share in shares.items():
            if int((at - first) // STEP) == e and share > 0:
                x = panel.x(at)
                fig.bar(x + 0.3, panel.y(share), panel.x(at + 0.25) - x - 0.6,
                        panel.y(0) - panel.y(share), colour)  # fmt: skip
        fig.marks.append("</g>")


def gates(lines: list[Row]) -> str:
    """Figure 2, animated: when each model's gate is open, from 1991 on.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    quarters = _quarters(_kind(lines, "gate by month")[0])
    models = {m["model"]: m for m in _kind(lines, "model")}
    v, p = models["V"], models["P"]
    fig = Figure(
        [f"With credit, the gate moves {p['gate switches']} times in 36 years, "
         f"not {v['gate switches']},",
         f"but the two gates still agree on {100 * p['same gate']:.0f}% of days"],
        ["The share of each quarter's days on which the gate is open, for the model without "
         "credit (V)",
         "and with it (P). The years appear in order. The bands are the five credit cycles"],
        "Two rows of bars by quarter from 1991 to 2026. The gate without credit is open on "
        f"{100 * v['open']:.0f}% of days, and with credit on {100 * p['open']:.0f}%. In the "
        "credit cycles, the shares without and with credit are "
        + ", ".join(f"{100 * v['open by cycle'][c]:.0f}% and {100 * p['open by cycle'][c]:.0f}% "
                    f"in {c}" for c in SPANS) + ".",
    )  # fmt: skip
    first, last = 1991, 2027
    eras = range(math.ceil((last - first) / STEP))
    fig.motion = "".join(reveal(f"y{e}", UNTIL * e / (len(eras) - 1), CYCLE) for e in eras)
    for k, (name, title, colour) in enumerate((("V", "V: without credit", "c2"),
                                               ("P", "P: with credit", "c1"))):  # fmt: skip
        panel = Panel(fig, (50, fig.body_top + 30 + 160 * k, 650, 100), (first, last), (0, 1))
        for start, end in SPANS.values():
            left, right = panel.x(start), panel.x(end)
            fig.shaded([(left, panel.top), (right, panel.top),
                        (right, panel.y(0)), (left, panel.y(0))], "fneutral", 0.2)  # fmt: skip
        panel.grid_y([0.0, 0.5, 1.0], 1)
        panel.head(f"{title}, share of days open")
        _bars(fig, panel, {at: got[name] for at, got in quarters.items()}, first, f"f{colour}")
        for year in range(1995, last, 5):
            fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    fig.bottom = panel.top + panel.height + 26
    return fig.render()


def losses(lines: list[Row]) -> str:
    """Figure 3: each forecast's loss for the variance of SPY.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    row = next(x for x in _kind(lines, "forecast") if x["target"] == "SPY variance")
    loss = row["loss"]
    fig = Figure(
        ["A plain regression on the VIX has about half the loss of any regime model",
         "when it forecasts SPY's variance, and credit adds nothing to it"],
        [f"The mean QLIKE loss over {row['blocks']} blocks of 21 days, where 0 is a perfect "
         "forecast.",
         "The line on P's row is the range of its 100 placebos"],
        "Seven horizontal bars. " + ", ".join(f"{n}: {loss[k]:.3f}" for k, n in LOSSES.items())
        + f". The placebos lie from {min(row['placebos']):.3f} to {max(row['placebos']):.3f}.",
    )  # fmt: skip
    top = math.ceil(max(*loss.values(), *row["placebos"]) * 10) / 10
    panel = Panel(fig, (190, fig.body_top + 14, 500, 34 * len(LOSSES)), (0, top), (len(LOSSES), 0))
    panel.grid_x([t / 5 for t in range(round(top * 5) + 1)], 1)
    for i, (key, name) in enumerate(LOSSES.items()):
        y = panel.y(i + 0.5)
        colour = {"V": "fc2", "P": "fc1"}.get(key, "fneutral")
        fig.bar(panel.x(0), y - 9, panel.x(loss[key]) - panel.x(0), 18, colour)
        fig.text(panel.left - 8, y + 4, name, "small", "end")
        if key == "P":
            ends = [panel.x(f(row["placebos"])) for f in (min, max)]
            fig.line(ends[0], y, ends[1], y, "curve")
        right = panel.x(max(row["placebos"])) if key == "P" else panel.x(loss[key])
        fig.text(right + 6, y + 4, f"{loss[key]:.2f}", "small")
    panel.x_title("QLIKE loss")
    fig.bottom = panel.top + panel.height + 44
    return fig.render()


# This paper's figures, by file: each file is named after the function that draws it.
FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (gaps, gates, losses)}
