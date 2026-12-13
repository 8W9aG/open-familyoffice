"""The figures of the paper on ``futures-risk-parity-commodities-vol-target`` (#2929).

``scripts/risk_parity_vol_target_study.py`` writes the results. ``scripts/paper_figures.py``
registers each figure here, so its test draws them again and fails if a file differs from the
results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, columns  # noqa: E402
from risk_parity_vol_target_rolls import UNIT  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / UNIT
CYCLE = "9s"  # the animated figure's loop
# Each series: its key in the results, its line's class, its legend's class and its name.
SERIES = (("rule", "line sc1", "fc1", "the rule, net"),
          ("buy and hold", "line sc2", "fc2", "buy and hold of the six futures"))  # fmt: skip
# The years at which Figure 1's animation adds the next part of the lines.
STEPS = (2001, 2011, 2020, 2027)
NAMES = ("2001-2010", "2011-2019", "2020-2026")  # each step's period
# Each harness run's label under its bars in Figure 2, by its name in the results.
RUNS = {"stored": "as recorded", "raw": "all raw", "raw metals": "metals raw",
        "raw bonds and indices": "others raw", "metals a bar early": "metals −1 bar",
        "metals a bar late": "metals +1 bar", "metals at expiry": "metals at expiry"}  # fmt: skip
# Each trial's label under its bar in Figure 3, by its strategy.
TRIALS = {UNIT: "the rule", "futures-risk-parity-broad-commodities": "broad commodities",
          "futures-risk-parity-commodities": "twin", "futures-risk-parity-slow-weights": "slow",
          "futures-risk-parity-trend-filter": "trend filter",
          "futures-risk-parity-unlevered": "unlevered",
          "futures-risk-parity-vol-target": "no commodities"}  # fmt: skip
PERIODS_A_YEAR = 252  # trading days a year, to give a daily excess as a return a year


def _year(month: str) -> float:
    """The middle of a month, as a year with a fraction, such as 2008.79 for 2008-10.

    Args:
        month: The month, as ``YYYY-MM``.
    """
    return int(month[:4]) + (int(month[5:]) - 0.5) / 12


def _steps(fig: Figure, x: float, y: float, starts: list[float]) -> list[str]:
    """Name the period that each step of Figure 1's animation adds.

    Args:
        fig: The figure.
        x: The left of the label.
        y: Its baseline.
        starts: The share of the cycle, in percent, at which each step starts.

    Returns:
        The CSS of each label.
    """
    styles = []
    for (cls, css), name in zip(counter("gc", starts, CYCLE), NAMES, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(x, y, f"adding: {name}", "head")
        fig.marks.append("</g>")
    return styles


def growth(lines: list[dict]) -> str:  # long-function: one figure, its text first
    """Figure 1, animated: the growth of 1, built up one period at a time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    months = [r for r in lines if r["kind"] == "path"]
    xs = [_year(m["month"]) for m in months]
    end = months[-1]
    mark = {m["month"]: m for m in months}
    split, late = mark["2010-12"], mark["2019-12"]
    fig = Figure(
        [f"The rule grew 1 to {end['rule']:.2f} against buy and hold's "
         f"{end['buy and hold']:.2f}; it pulled ahead to 2019,",
         "and from 2020 buy and hold closed part of the gap"],
        ["The growth of 1 from September 2001 at each month end, net of costs and before "
         "tax. Buy and hold holds the",
         "six futures in equal parts. The rule weights them by inverse volatility, scaled to "
         "10% volatility, up to 2× gross"],
        f"Two lines from late 2001 to late 2026. At the end of 2010 the rule is at "
        f"{split['rule']:.2f} and buy and hold at {split['buy and hold']:.2f}. At the end of "
        f"2019 they are at {late['rule']:.2f} and {late['buy and hold']:.2f}. In 2022 the "
        f"rule falls further than buy and hold, and it ends at {end['rule']:.2f} against "
        f"{end['buy and hold']:.2f}.",
    )  # fmt: skip
    first, last = xs[0] - 0.25, xs[-1] + 0.25
    top = max(max(m[k] for m in months) for k, _, _, _ in SERIES)
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 280, (first, last), (0, top * 1.08),
                       right=150)  # fmt: skip
    panel.grid_y([1, 3, 5, 7, 9], 0)
    panel.grid_x([2002, 2006, 2010, 2014, 2018, 2022, 2026], 0)
    panel.head("growth of 1")
    panel.horizontal(1.0, "dip")
    panel.vertical(2011.0, "dip")
    fig.text(panel.x(2011.0) + 4, panel.top + 12, "split at the source's sample end", "small")
    starts = [100 * k / (len(STEPS) - 1) * 0.8 for k in range(len(STEPS) - 1)]
    styles = [reveal(f"g{k}", at, CYCLE) for k, at in enumerate(starts)]
    for k, (low, high) in enumerate(zip(STEPS, STEPS[1:], strict=False)):
        # Each part starts at the last month of the part before, so the lines have no gap.
        idx = [i for i, x in enumerate(xs) if low <= x < high]
        idx = ([idx[0] - 1] if idx[0] else []) + idx
        fig.marks.append(f'<g class="g{k}">')
        for key, cls, _, _ in SERIES:
            panel.curve([xs[i] for i in idx], [months[i][key] for i in idx], cls)
            if high == STEPS[-1]:
                fig.text(panel.x(last) + 6, panel.y(end[key]) + 4, f"{key} {end[key]:.2f}",
                         "small")  # fmt: skip
        fig.marks.append("</g>")
    below = panel.top + panel.height
    styles += _steps(fig, panel.left, below + 40, starts)
    fig.motion = "".join(styles)
    fig.legend(below + 66, [(c, n) for _, _, c, n in SERIES])
    fig.bottom += 60
    return fig.render()


def runs(lines: list[dict]) -> str:
    """Figure 2: the Sharpe ratio of the rule and of buy and hold under each roll rule.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = {r["run"]: r for r in lines if r["kind"] == "run"}
    raw = rows["raw"]
    fig = Figure(
        ["Without the adjustment of the bond and index futures, the verdict falls",
         "to candidate; the metals' roll calendar moves the Sharpe ratio by a few",
         "hundredths and keeps the verdict"],
        ["The Sharpe ratio over bills, net of costs, of the rule and of buy and hold, in "
         "harness runs on the same stored",
         "data with each variant of the roll rules. Under each pair: the run and its "
         "verdict (PT: paper trade, C: candidate).",
         "Others: ES, NQ, ZN and ZB"],
        f"Seven pairs of bars. As recorded, the rule's Sharpe ratio is "
        f"{rows['stored']['sharpe']:.2f} against {rows['stored']['benchmark sharpe']:.2f}. "
        f"With no future adjusted it is {raw['sharpe']:.2f} against "
        f"{raw['benchmark sharpe']:.2f}, and the verdict is candidate. With the bonds and "
        "indices raw the verdict is candidate too. The four metals runs are all paper trade.",
    )  # fmt: skip
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 220, (-0.5, len(RUNS) - 0.5), (0, 0.9))
    panel.grid_y([0.0, 0.2, 0.4, 0.6, 0.8], 1)
    panel.head("Sharpe ratio over bills, a year")
    width = (panel.x(0.36) - panel.x(0)) * 1.0
    bottom = panel.top + panel.height
    for k, (name, label) in enumerate(RUNS.items()):
        r = rows[name]
        for shift, key, cls in ((-0.19, "sharpe", "fc1"), (0.19, "benchmark sharpe", "fc2")):
            centre = panel.x(k + shift)
            fig.bar(centre - width / 2, panel.y(r[key]), width, bottom - panel.y(r[key]), cls)
            fig.text(centre, panel.y(r[key]) - 4, f"{r[key]:.2f}", "small", "middle")
        verdict = "PT" if r["verdict"] == "paper trade" else "C"
        fig.text(panel.x(k), bottom + 15, label, "small", "middle")
        fig.text(panel.x(k), bottom + 29, verdict, "small", "middle")
    fig.legend(bottom + 52, [("fc1", "the rule"), ("fc2", "buy and hold")])
    fig.bottom += 40
    return fig.render()


def family(lines: list[dict]) -> str:
    """Figure 3: each trial's mean excess over buy and hold after tax, with its gross exposure.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r["kind"] == "family"]
    twin = next(r for r in rows if r["strategy"] == "futures-risk-parity-commodities")
    me = next(r for r in rows if r["strategy"] == UNIT)
    gaps = [100 * PERIODS_A_YEAR * r["excess after tax"] for r in rows]
    fig = Figure(
        [f"Of the family's {len(rows)} trials, only the rule has a mean excess over buy",
         f"and hold above zero, at {me['exposure']:.2f}× gross; its unlevered twin has the "
         "same",
         "Sharpe ratio and an excess below zero"],
        ["Each trial's mean daily excess over its buy and hold, after costs and UK tax, "
         "times 252, in percent. Under each",
         "bar: the trial's Sharpe ratio over bills and its mean gross exposure"],
        f"{len(rows)} bars. The rule's bar is the only one above zero, at about "
        f"{100 * PERIODS_A_YEAR * me['excess after tax']:+.1f}%. Its twin, which holds the "
        f"same six futures at {twin['exposure']:.2f}× gross, is at about "
        f"{100 * PERIODS_A_YEAR * twin['excess after tax']:+.1f}% with a Sharpe ratio of "
        f"{twin['sharpe']:.2f}. The other trials are lower still.",
    )  # fmt: skip
    low, high = min(gaps) - 1.0, max(gaps) + 1.0
    (panel,) = columns(fig, 1, 60, fig.body_top + 24, 200, (-0.5, len(rows) - 0.5), (low, high))
    panel.grid_y([-6, -4, -2, 0, 2], 0)
    panel.horizontal(0, "dip")
    panel.head("excess a year, %")
    width = panel.x(0.6) - panel.x(0)
    bottom = panel.top + panel.height
    for k, (r, gap) in enumerate(zip(rows, gaps, strict=True)):
        cls = "fc1" if r["strategy"] == UNIT else "fneutral"
        fig.bar(panel.x(k) - width / 2, panel.y(max(gap, 0)), width,
                abs(panel.y(gap) - panel.y(0)), cls)  # fmt: skip
        fig.text(panel.x(k), panel.y(gap) + (11 if gap < 0 else -4), f"{gap:+.1f}", "small",
                 "middle")  # fmt: skip
        fig.text(panel.x(k), bottom + 15, TRIALS[r["strategy"]], "small", "middle")
        fig.text(panel.x(k), bottom + 29, f"SR {r['sharpe']:.2f}, {r['exposure']:.2f}×", "small",
                 "middle")  # fmt: skip
    fig.legend(bottom + 52, [("fc1", "the rule"), ("fneutral", "the other trials")])
    fig.bottom += 40
    return fig.render()


FIGURES = {PAPER / "media" / f"{d.__name__}.svg": d for d in (growth, runs, family)}
