"""Draw the papers' figures from their recorded results (``papers/<slug>/media/*.svg``).

Each figure reads its paper's ``results.jsonl``, so a figure never shows a value that wasn't
measured. ``tests/test_paper_figures.py`` draws each figure again and fails if the file
differs. Run this after each change to a paper's results:

    uv run python scripts/paper_figures.py
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CALIBRATION = ROOT / "papers" / "evaluator-calibration"
CYCLE = "8s"  # the animated figure's loop
POWER_YEARS = (1, 2, 3, 5, 10)  # the years of data in the power experiment, in order


def results(paper: Path) -> list[dict]:
    """A paper's recorded results, one dict per line.

    Args:
        paper: The paper's folder.

    Returns:
        The lines.
    """
    return [json.loads(line) for line in (paper / "results.jsonl").read_text().splitlines()]


def _whisker(panel: Panel, x: float, low: float, high: float) -> None:
    """A vertical line from ``low`` to ``high`` at ``x``: a 95% interval.

    Args:
        panel: The panel.
        x: The pixel position.
        low: The interval's low end.
        high: Its high end.
    """
    panel.figure.line(x, panel.y(low), x, panel.y(high), "dip")


def null_rates(lines: list[dict]) -> str:
    """Figure 1: how often the rule promotes the best of N trials that have no edge.

    Args:
        lines: The calibration's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["experiment"] == "null"]
    worst = max(c["paper_trade"] for c in cells)
    fig = Figure(
        [f"With no edge, the rule paper-trades at most {worst:.1%} of the best trials"],
        [
            "Share of 200 replicates judged candidate (left bar, C) and paper trade (right, P),",
            "with 95% intervals, by trials N and years of data. The grey line is StepM's 10% level",
        ],  # fmt: skip
        "Bar chart. For N of 1, 10 and 50 trials with no edge, over 3 and 10 years, the share "
        "judged candidate and the share judged paper trade, each with a 95% interval.",
    )
    panel = Panel(fig, (70, fig.body_top + 20, 660, 220), (0, 6), (0, 0.5))
    panel.grid_y([0, 0.1, 0.2, 0.3, 0.4, 0.5], 1)
    for i, cell in enumerate(sorted(cells, key=lambda c: (c["years"], c["trials"]))):
        left = panel.x(i) + 18
        for k, (field, cls) in enumerate((("candidate", "fc1"), ("paper_trade", "fc2"))):
            x = left + k * 34
            fig.bar(x, panel.y(0), 30, panel.y(cell[field]) - panel.y(0), cls)
            _whisker(panel, x + 15, *cell[f"{field}_ci"])
            fig.text(x + 15, panel.y(cell[f"{field}_ci"][1]) - 5, "CP"[k], "small", "middle")
        fig.text(left + 32, panel.y(0) + 16, f"N = {cell['trials']}", "small", "middle")
        if cell["trials"] == 1:
            fig.text(left + 32, panel.y(0) + 32, f"{cell['years']} years", "head", "start")
    panel.horizontal(0.10, "dip")
    fig.legend(panel.top + panel.height + 56, [("fc1", "candidate"), ("fc2", "paper trade")])
    fig.bottom += 40
    return fig.render()


def power(lines: list[dict]) -> str:
    """Figure 2, animated: the share of replicates in which the rule finds the real edge.

    The years appear one at a time, so the curves build up as the data grow.

    Args:
        lines: The calibration's results.

    Returns:
        The SVG.
    """
    cells = [c for c in lines if c["experiment"] == "power"]
    irs = sorted({c["ir"] for c in cells})
    top = max(c["found"] for c in cells if c["ir"] == irs[-1] and c["years"] == 10)
    fig = Figure(
        [f"An information ratio of 2 is found {top:.1%} of the time after 10 years"],
        [
            "Share of 200 replicates in which the edge trial is selected and judged paper trade,",
            "for annual information ratios 0.5, 1 and 2, as the years of data grow",
        ],  # fmt: skip
        "Line chart. The share of replicates in which the rule finds the one trial with an edge, "
        "against 1, 2, 3, 5 and 10 years of data, for information ratios 0.5, 1 and 2.",
    )
    panel = Panel(fig, (70, fig.body_top + 20, 620, 240), (0, 10.5), (0, 1))
    panel.grid_y([0, 0.25, 0.5, 0.75, 1.0], 2)
    panel.grid_x(list(POWER_YEARS), 0)
    panel.x_title("years of daily data")
    styles = []
    starts = [100 * 0.8 * i / len(POWER_YEARS) for i in range(len(POWER_YEARS))]
    for ir, cls in zip(irs, ("fc1", "fc2", "fc3"), strict=False):
        points = sorted((c["years"], c["found"]) for c in cells if c["ir"] == ir)
        for k, (years, found) in enumerate(points):
            fig.marks.append(f'<g class="y{k}">')
            if k:  # the segment from the year before, shown with this year
                before = points[k - 1]
                fig.line(panel.x(before[0]), panel.y(before[1]), panel.x(years), panel.y(found),
                         f"line s{cls[1:]}")  # fmt: skip
            fig.dot(panel.x(years), panel.y(found), 4.5, cls)
            fig.marks.append("</g>")
        last = points[-1]
        fig.text(panel.x(last[0]) + 8, panel.y(last[1]) + 4, f"IR {ir:g}", "small")
    for k, at in enumerate(starts):
        styles.append(reveal(f"y{k}", at, CYCLE))
    for (cls, css), years in zip(counter("n", starts, CYCLE), POWER_YEARS, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + 8, panel.top + 16, f"{years} year{'s' if years > 1 else ''}", "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    return fig.render()


FIGURES: dict[Path, Callable[[list[dict]], str]] = {
    CALIBRATION / "media" / "null-rates.svg": null_rates,
    CALIBRATION / "media" / "power.svg": power,
}


def main() -> None:
    """Draw every figure from its paper's results."""
    for path, draw in FIGURES.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(draw(results(path.parents[1])))


if __name__ == "__main__":
    main()
