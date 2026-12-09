"""The figures of the paper on ``crypto-vol-managed-trend-12m`` (#2446), from its results.

``scripts/cryptovol_trend_experiments.py crypto-vol-managed-trend-12m`` writes the results.
The paper on ``crypto-vol-managed-trend`` asks the same questions of a 90-day condition.
So ``cryptovol_trend_figures`` draws the figures whose text comes from the results. This
module draws the one whose scales and text are particular to the 12-month rule.
``scripts/paper_figures.py`` registers each figure, so its test draws them again and fails if
a file differs from the results.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_trend_figures import CYCLE, HOLD, _gap_marks, _one  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "crypto-vol-managed-trend-12m"


def gap(lines: list[dict[str, Any]]) -> str:  # long-function: one figure, its text first
    """Figure 1, animated: the gap in log wealth to the parent, quarter by quarter.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    got = _one(lines, "gaps")
    rows, before = got["rows"], got["sides"]["before"]
    bills = got["states"]["none"]
    worst = min(rows, key=lambda r: r["log_gap"])
    sums = [0.0]
    for r in rows:
        sums.append(sums[-1] + r["log_gap"])
    fig = Figure(
        [f"The 12-month condition lost {-got['total']:.2f} of log wealth against its parent: "
         f"{-before['total']:.2f} before 2018,",
         f"and {-bills['log_gap']:.2f} net in the {bills['n']} quarters that it spent wholly in "
         "bills"],
        ["Top: each quarter's log return of the rule less its parent's, net of costs; up is a "
         "loss avoided,",
         f"down is a gain missed. Bottom: their running sum, from {rows[0]['quarter']} to "
         "December 2026"],
        f"Bars for {len(rows)} quarters and a line of their running sum, built up one year at a "
        f"time. The largest bar points down, in {worst['quarter'][:4]} quarter "
        f"{worst['quarter'][-1]}. The running sum reaches {min(sums):.2f} at its lowest and ends "
        f"at {got['total']:.2f}.",
    )  # fmt: skip
    span = (0.0, float(len(rows)))
    low = math.floor(min(r["log_gap"] for r in rows) * 2) / 2
    high = math.ceil(max(r["log_gap"] for r in rows) * 2) / 2
    bars = Panel(fig, (60, fig.body_top + 24, 620, 190), span, (low, high))
    bars.grid_y([k / 2 for k in range(int(low * 2), int(high * 2) + 1)], 1)
    bars.head("Gap in the quarter, log wealth")
    floor = math.floor(min(sums)) - 0.5
    path = Panel(fig, (60, bars.top + bars.height + 40, 620, 120), span, (floor, 0.5))
    path.grid_y([float(k) for k in range(math.ceil(floor), 1)], 0)
    path.head("Running sum")
    years = sorted({r["quarter"][:4] for r in rows})
    for year in years:
        at = [i for i, r in enumerate(rows) if r["quarter"][:4] == year]
        fig.text(path.x((at[0] + at[-1] + 1) / 2), path.top + path.height + 16, year[2:],
                 "small", "middle")  # fmt: skip
    starts = [HOLD * k / len(years) for k in range(len(years))]
    styles = [reveal(f"g{k}", at, CYCLE) for k, at in enumerate(starts)]
    _gap_marks(fig, bars, path, rows)
    for (cls, css), year in zip(counter("n", starts, CYCLE), years, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(path.left + path.width - 6, path.top + 16, f"to the end of {year}", "head", "end")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(path.top + path.height + 42,
               [("fc1", "loss avoided (up)"), ("fc2", "gain missed (down)")])  # fmt: skip
    fig.bottom = path.top + path.height + 52
    return fig.render()
