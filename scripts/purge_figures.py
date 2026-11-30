"""The purge-and-embargo paper's figures, from its recorded results (#31).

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

PURGE = Path(__file__).resolve().parents[1] / "papers" / "purge-embargo"
CYCLE = "8s"  # the animated figure's loop
HALF_LIFE = 126  # the state half-life of the cells that the figures show, in days
# Each learner's key, colour class and name, the same in every figure.
LEARNERS = (("ridge", "c1", "ridge"), ("knn", "c2", "nearest neighbours"),
            ("time", "c3", "time only"))  # fmt: skip
HORIZONS = ("quarterly", "monthly", "weekly", "daily", "hourly")
OVERLAPPING = HORIZONS[:3]  # the horizons whose labels span more than one period


def _cell(lines: list[dict], experiment: str, **settings: object) -> dict:
    """The one line of an experiment whose settings match.

    Args:
        lines: The paper's results.
        experiment: The experiment.
        **settings: The settings that must match, such as ``horizon="monthly"``.

    Returns:
        The line.

    Raises:
        ValueError: No line, or more than one, matches.
    """
    found = [c for c in lines if c["experiment"] == experiment
             and all(c[k] == v for k, v in settings.items())]  # fmt: skip
    if len(found) != 1:
        raise ValueError(f"{len(found)} lines match {experiment} {settings}")
    return found[0]


def leak(cell: dict, learner: str, split: str, purge: int = 0, embargo: int = 0) -> dict:
    """The leak row of one learner and split in a cell.

    Args:
        cell: A line of the results.
        learner: The learner.
        split: ``"shuffled"`` or ``"purged"``.
        purge: The purge, in periods.
        embargo: The embargo, in periods.

    Returns:
        The row, with its leak and its interval.
    """
    return next(r for r in cell["leaks"] if r["learner"] == learner and r["split"] == split
                and r["purge"] == purge and r["embargo"] == embargo)  # fmt: skip


def _range(values: list[float]) -> float:
    """The distance from the least value to the greatest.

    Args:
        values: The values, at least one.

    Returns:
        The range.
    """
    return max(values) - min(values)


def _interval(panel: Panel, x: float, ci: list[float], style: str) -> None:
    """A vertical line over a 95% interval.

    Args:
        panel: The panel.
        x: The data x.
        ci: The interval's low and high ends.
        style: The line's class.
    """
    panel.figure.line(panel.x(x), panel.y(ci[0]), panel.x(x), panel.y(ci[1]), style)


def splits(lines: list[dict]) -> str:
    """Figure 1, animated: the leak of shuffled folds, then of purged folds, by horizon.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [_cell(lines, "leak", horizon=h, half_life=HALF_LIFE) for h in HORIZONS]
    worst = max(leak(c, k, "shuffled")["leak"] for c in cells for k, _, _ in LEARNERS)
    fig = Figure(
        [f"Shuffled folds overstate the score by up to {worst:.2f} IC; purged folds do not"],
        ["Cross-validated rank IC minus the forward test's, 200 replicates, 95% intervals.",
         "Hollow: shuffled k-fold. Filled: purged k-fold, purge and embargo of one horizon"],
        "Dot charts for five label horizons. For three learners, the leak of shuffled "
        "five-fold cross-validation, then of purged five-fold cross-validation with a purge "
        "and an embargo of one horizon.",
    )  # fmt: skip
    panels = columns(fig, 5, 60, fig.body_top + 30, 220, (-0.6, 2.6), (-0.1, 0.85))
    styles = [reveal("after", 45.0, CYCLE)]
    for i, (panel, cell) in enumerate(zip(panels, cells, strict=True)):
        panel.grid_y([0, 0.2, 0.4, 0.6, 0.8], 1, labels=i == 0)
        panel.horizontal(0, "dip")
        panel.head(f"{cell['horizon']}, h = {cell['h']}")
        for x, (key, cls, _) in enumerate(LEARNERS):
            shuffled = leak(cell, key, "shuffled")
            _interval(panel, x - 0.2, shuffled["ci"], f"line s{cls}")
            fig.dot(panel.x(x - 0.2), panel.y(shuffled["leak"]), 3.5, f"open s{cls}")
            fig.marks.append('<g class="after">')
            purged = leak(cell, key, "purged", cell["h"], cell["h"])
            _interval(panel, x + 0.2, purged["ci"], f"line s{cls}")
            fig.dot(panel.x(x + 0.2), panel.y(purged["leak"]), 4, f"f{cls}")
            fig.marks.append("</g>")
    below = panels[0].top + panels[0].height
    for (cls, css), label in zip(counter("n", [0.0, 45.0], CYCLE),
                                 ("shuffled k-fold", "purged k-fold"), strict=True):  # fmt: skip
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panels[0].left, below + 22, label, "head")
        fig.marks.append("</g>")
    fig.motion = "".join(styles)
    fig.legend(below + 50, [(f"f{c}", n) for _, c, n in LEARNERS])
    fig.bottom += 40
    return fig.render()


def embargo(lines: list[dict]) -> str:
    """Figure 2: the purged leak against the embargo, for the overlapping horizons.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = [_cell(lines, "leak", horizon=h, half_life=HALF_LIFE) for h in OVERLAPPING]
    spread = max(_range([r["leak"] for r in c["leaks"] if r["learner"] == k
                         and r["split"] == "purged" and r["purge"] == c["h"]
                         and r["embargo"] >= c["h"] * c["per_day"]])
                 for c in cells for k, _, _ in LEARNERS)  # fmt: skip
    fig = Figure(
        [f"Past one horizon, a longer embargo moves the leak by at most {spread:.3f} IC"],
        ["Leak of purged five-fold cross-validation, purge of one horizon, against the",
         "embargo in days (log scale, 0 at the left), 200 replicates"],
        "Line charts for the quarterly, monthly and weekly horizons. For three learners, the "
        "leak of purged cross-validation as the embargo grows from 0 to 252 days.",
    )  # fmt: skip
    log = math.log10
    panels = columns(fig, 3, 60, fig.body_top + 30, 200, (0, log(253)), (-0.03, 0.06))
    for i, (panel, cell) in enumerate(zip(panels, cells, strict=True)):
        panel.grid_y([-0.02, 0, 0.02, 0.04, 0.06], 2, labels=i == 0)
        for days in (0, 21, 63, 252):
            panel.vertical(log(1 + days), "grid")
            fig.text(panel.x(log(1 + days)), panel.top + panel.height + 15, str(days), "small",
                     "middle")  # fmt: skip
        panel.vertical(log(1 + cell["h"]), "dip")
        panel.horizontal(0, "dip")
        panel.head(f"{cell['horizon']}, h = {cell['h']}")
        panel.x_title("embargo, days")
        for key, cls, _ in LEARNERS:
            rows = sorted((r for r in cell["leaks"] if r["learner"] == key
                           and r["split"] == "purged" and r["purge"] == cell["h"]),
                          key=lambda r: r["embargo"])  # fmt: skip
            xs = [log(1 + r["embargo"] / cell["per_day"]) for r in rows]
            panel.curve(xs, [r["leak"] for r in rows], f"line s{cls}")
            for x, r in zip(xs, rows, strict=True):
                fig.dot(panel.x(x), panel.y(r["leak"]), 3, f"f{cls}")
    fig.legend(panels[0].top + panels[0].height + 58, [(f"f{c}", n) for _, c, n in LEARNERS])
    fig.bottom += 40
    return fig.render()


def folds(lines: list[dict]) -> str:
    """Figure 3: the purged leak against the number of folds, monthly labels.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    cells = sorted([c for c in lines if c["experiment"] == "folds"]
                   + [_cell(lines, "leak", horizon="monthly", half_life=HALF_LIFE)],
                   key=lambda c: c["folds"])  # fmt: skip
    h = cells[0]["h"]
    two = max(leak(cells[0], k, "purged", h, h)["leak"] for k, _, _ in LEARNERS)
    more = max(leak(c, k, "purged", h, h)["leak"] for c in cells[1:] for k, _, _ in LEARNERS)
    fig = Figure(
        [f"Two folds leave a leak of at most {two:.3f} IC; five to 20 folds, up to {more:.3f}"],
        ["Leak of purged k-fold cross-validation, purge and embargo of one horizon (21 days),",
         "monthly labels, 200 replicates, 95% intervals"],
        "A line chart. For three learners, the leak of purged cross-validation with 2, 5, 10 "
        "and 20 folds.",
    )  # fmt: skip
    log = math.log10
    (panel,) = columns(fig, 1, 60, fig.body_top + 20, 200, (log(1.6), log(25)), (-0.02, 0.07))
    panel.grid_y([0, 0.02, 0.04, 0.06], 2)
    panel.horizontal(0, "dip")
    for k in (2, 5, 10, 20):
        panel.vertical(log(k), "grid")
        fig.text(panel.x(log(k)), panel.top + panel.height + 15, str(k), "small", "middle")
    panel.x_title("folds k")
    for key, cls, _ in LEARNERS:
        rows = [leak(c, key, "purged", h, h) for c in cells]
        xs = [log(c["folds"]) for c in cells]
        panel.curve(xs, [r["leak"] for r in rows], f"line s{cls}")
        for x, r in zip(xs, rows, strict=True):
            _interval(panel, x, r["ci"], f"line s{cls}")
            fig.dot(panel.x(x), panel.y(r["leak"]), 3.5, f"f{cls}")
    fig.legend(panel.top + panel.height + 58, [(f"f{c}", n) for _, c, n in LEARNERS])
    fig.bottom += 40
    return fig.render()


def matched(lines: list[dict]) -> str:
    """Figure 4: each split's leak, raw and with the forward part scored in matched blocks.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [c for c in lines if c["experiment"] == "split" and c["horizon"] == "quarterly"
            and c["longest"] == 252]  # fmt: skip
    rows.sort(key=lambda c: c["state_life"])
    names = (("walk", "walk-forward"), ("kfold5", "five-fold"), ("cpcv", "CPCV"),
             ("kfold2", "two-fold"))  # fmt: skip
    top = max(c[k]["leak"] for c in rows for k, _ in names)
    fig = Figure(
        [f"Most of the leak, up to {top:.2f}, is the short test folds' own bias"],
        ["Mean leak over 200 paths with no signal, quarterly labels and a 252-day feature",
         "window, by the state series' half-life: raw, and against matched forward blocks"],
        "Dot charts, one for each of four splits. For state half-lives of 21, 252 and 1008 "
        "days, the leak of the mean fold score over one forward score, and over the forward "
        "part scored in blocks as long as the split's test folds, with 95% intervals.",
    )  # fmt: skip
    lives = [c["state_life"] for c in rows]
    panels = columns(fig, 4, 60, fig.body_top + 30, 200, (-0.5, len(lives) - 0.5), (-0.05, 0.2))
    for i, (panel, (key, name)) in enumerate(zip(panels, names, strict=True)):
        panel.grid_y([-0.05, 0, 0.05, 0.1, 0.15, 0.2], 2, labels=i == 0)
        panel.horizontal(0.0, "dip")
        panel.head(name)
        panel.x_title("state half-life, days")
        for x, cell in enumerate(rows):
            fig.text(panel.x(x), panel.top + panel.height + 15, str(cell["state_life"]), "small",
                     "middle")  # fmt: skip
            _interval(panel, x - 0.12, cell[key]["leak_ci"], "line sc2")
            fig.dot(panel.x(x - 0.12), panel.y(cell[key]["leak"]), 3.5, "fc2")
            _interval(panel, x + 0.12, cell[key]["matched_ci"], "line sc1")
            fig.dot(panel.x(x + 0.12), panel.y(cell[key]["matched"]), 3.5, "fc1")
    fig.legend(panels[0].top + panels[0].height + 58,
               [("fc2", "raw: fold mean less one forward score"),
                ("fc1", "matched: forward scored in blocks of the folds' length")])  # fmt: skip
    fig.bottom += 40
    return fig.render()
