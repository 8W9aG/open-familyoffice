"""The figures of the paper on whether the CDX high yield index leads credit funds (#4598).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/cdx-lead-credit-funds/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "cdx-lead-credit-funds"
CYCLE = "10s"  # the animated figure's loop
UNTIL = 80.0  # the share of the loop, in percent, by which the last lag shows
FUNDS = {"HYG": "c1", "JNK": "c2", "SPY": "c3"}  # each fund's colour, the same in every figure
CALM = "without April 2025"
SPANS = {"hour": "the next hour", "day": "the next session"}

Row = dict[str, Any]


def _rows(lines: list[Row], experiment: str, **fields: Any) -> list[Row]:
    """The result lines of one experiment that have the given fields.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.
        fields: The values that a line must have.

    Returns:
        The lines.
    """
    return [x for x in lines if x["experiment"] == experiment
            and all(x.get(k) == v for k, v in fields.items())]  # fmt: skip


def slopes(lines: list[Row]) -> str:
    """Figure 1: each main test's slope and interval, beside the slope that pays the cost.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    tests = _rows(lines, "main")
    hyg, spy = tests[0], tests[2]
    fig = Figure(
        ["An hour ahead, the bond funds' slopes are too small to pay for a trade;",
         "a day ahead, the sample is too short to tell"],
        ["The fund's return after a rise of CDX by one standard deviation, in basis points, with",
         "its 95% interval; the short bar is the slope at which a trade pays its cost"],
        "Two panels of slopes with 95% intervals. In the next hour: "
        + "; ".join(f"{t['fund']} {t['slope']:.2f}, from {t['low']:.2f} to {t['high']:.2f}"
                    for t in tests[:3])
        + f". A trade pays its cost at {hyg['rule']['even']:.2f}, above the whole interval of HYG "
        f"and JNK, and inside that of SPY, which reaches {spy['high']:.2f}. In the next session: "
        + "; ".join(f"{t['fund']} {t['slope']:.1f}, from {t['low']:.1f} to {t['high']:.1f}"
                    for t in tests[3:]) + ". All three intervals hold zero and the cost.",
    )  # fmt: skip
    for k, (horizon, name, ticks) in enumerate((
            ("hour", "The next hour", [-2, 0, 2, 4]),
            ("day", "The next session", [-40, -20, 0, 20]))):  # fmt: skip
        panel = Panel(fig, (56 + 350 * k, fig.body_top + 28, 290, 230), (0, 3),
                      (ticks[0], ticks[-1]))  # fmt: skip
        panel.grid_y(ticks, 0)
        panel.head(f"{name}, basis points")
        panel.horizontal(0, "line sneutral")
        for i, t in enumerate(_rows(lines, "main", horizon=horizon)):
            x, colour = panel.x(i + 0.5), FUNDS[t["fund"]]
            fig.line(x, panel.y(t["low"]), x, panel.y(t["high"]), f"range s{colour}")
            fig.dot(x, panel.y(t["slope"]), 5, f"f{colour}")
            even = panel.y(t["rule"]["even"])
            fig.line(x - 22, even, x + 22, even, "curve")
            fig.text(x, panel.top + panel.height + 16, t["fund"], "small", "middle")
    base = panel.top + panel.height
    fig.legend(base + 44, [(f"f{c}", f) for f, c in FUNDS.items()])
    fig.line(210, base + 40, 240, base + 40, "curve")
    fig.text(248, base + 44, "Pays the cost of a trade")
    fig.bottom = base + 52
    return fig.render()


def lags(lines: list[Row]) -> str:
    """Figure 3, animated: the correlation at each lag, revealed from the fund's lead to CDX's.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    fig = Figure(
        ["The two markets move together within five minutes, and most of HYG's",
         "small lead appears in a control where nothing leads"],
        ["Correlation of five-minute moves outside April 2025, by the minutes from CDX's move to",
         "HYG's; the control is HYG against itself, read only at the times of CDX's trades"],
        _lags_alt(lines),
    )  # fmt: skip
    styles = []
    for k, (lead, name, ticks, colour) in enumerate((
            ("index", "CDX and HYG", [0.0, 0.1, 0.2], "c1"),
            ("control", "Control: HYG and itself", [0.0, 0.2, 0.4, 0.6, 0.8],
             "neutral"))):  # fmt: skip
        rows = _rows(lines, "lags", fund="HYG", lead=lead, sample=CALM)[0]["rows"]
        panel = Panel(fig, (56 + 350 * k, fig.body_top + 28, 290, 230), (-65, 65),
                      (-0.05 * (1 + 2 * k), ticks[-1] * 1.1))  # fmt: skip
        panel.grid_y(ticks, 1)
        panel.head(name)
        panel.horizontal(0, "line sneutral")
        for i, r in enumerate(rows):
            cls = f"l{i}"
            if k == 0:
                styles.append(reveal(cls, UNTIL * i / (len(rows) - 1), CYCLE))
            fig.marks.append(f'<g class="{cls}">')
            fig.bar(panel.x(r["lag"]) - 4, panel.y(0), 8, panel.y(r["r"]) - panel.y(0),
                    f"f{colour}")  # fmt: skip
            fig.marks.append("</g>")
        for tick in (-60, -30, 0, 30, 60):
            fig.text(panel.x(tick), panel.top + panel.height + 16, f"{tick:+d}" if tick else "0",
                     "small", "middle")  # fmt: skip
        fig.text(panel.left, panel.top + panel.height + 33, "HYG moves first", "small")
        fig.text(panel.left + panel.width, panel.top + panel.height + 33, "CDX moves first",
                 "small", "end")  # fmt: skip
    fig.motion = "".join(styles)
    fig.bottom = panel.top + panel.height + 40
    return fig.render()


def _lags_alt(lines: list[Row]) -> str:
    """Figure 3's text for a reader.

    Args:
        lines: The paper's results.

    Returns:
        The text.
    """
    parts = []
    for lead, name in (("index", "CDX and HYG"), ("control", "the control")):
        r = {x["lag"]: x["r"] for x in
             _rows(lines, "lags", fund="HYG", lead=lead, sample=CALM)[0]["rows"]}  # fmt: skip
        parts.append(f"for {name}, {r[0]:.2f} at the same time, {r[-5]:.2f} with HYG five minutes "
                     f"first and {r[5]:.2f} with HYG five minutes later")  # fmt: skip
    return ("Two bar charts of correlation by lag, from HYG an hour first to CDX an hour first. "
            "Only the bars at zero and at HYG five minutes first stand out: "
            + "; ".join(parts) + ".")  # fmt: skip


def power(lines: list[Row]) -> str:
    """Figure 2: the chance that each main test finds a true slope, by its size.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = {(x["horizon"], x["fund"]): x for x in _rows(lines, "power")}
    fig = Figure(
        ["The hourly tests would find a lead in HYG or JNK that pays for a trade;",
         "the daily tests would almost never find one"],
        ["The chance that a test passes at the strictest Holm level, by the true slope as a",
         "multiple of the slope that pays the cost, from each test's own standard error"],
        "Two panels of power curves. At the slope that pays the cost, the power is "
        + ", ".join(f"{p['own_at_even']:.2f} for {f}, {SPANS[h]}"
                    for (h, f), p in found.items()) + ".",
    )  # fmt: skip
    for k, (horizon, name, high) in enumerate((("hour", "The next hour", 3),
                                               ("day", "The next session", 12))):  # fmt: skip
        panel = Panel(fig, (56 + 350 * k, fig.body_top + 28, 290, 230), (0, high), (0, 1))
        panel.grid_y([0.0, 0.2, 0.4, 0.6, 0.8, 1.0], 1)
        panel.grid_x([0, 1, 2, 3] if high == 3 else [0, 1, 4, 8, 12], 0)
        panel.head(f"{name}: power")
        panel.vertical(1, "curve")
        for fund, colour in FUNDS.items():
            p = found[horizon, fund]
            pts = [(b / p["even"], own) for b, _, own in p["curve"] if b / p["even"] <= high]
            panel.curve([x for x, _ in pts], [y for _, y in pts], f"line s{colour}")
        panel.x_title("True slope, in multiples of the slope that pays the cost")
    base = panel.top + panel.height
    fig.legend(base + 56, [(f"f{c}", f) for f, c in FUNDS.items()])
    fig.bottom = base + 64
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (slopes, lags, power)}
