"""The figures of the after-tax ranking paper, from its recorded results (#34).

``scripts/paper_figures.py`` registers each one, so its test draws them again and fails if
a file differs from the results.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from figure_motion import reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from inference_figures import whisker  # noqa: E402

TAX = Path(__file__).resolve().parents[1] / "papers" / "after-tax-ranking"
CYCLE = "8s"  # the animated figure's loop
# The regimes that tax, each with its colour class and name. The UAE's keep rate is 1.
REGIMES = (("uk", "c1", "UK"), ("us", "c2", "USA"), ("au", "c3", "Australia"),
           ("nz", "neutral", "New Zealand"))  # fmt: skip
SHORT = {"buy and hold": "buy & hold", "13-month hold": "13 months",
         "monthly rotation": "monthly", "weekly round trips": "weekly",
         "futures": "futures", "spread bet": "spread bet", "sports bets": "bets",
         "prediction contracts": "prediction"}  # fmt: skip


def keep_rates(lines: list[dict]) -> str:
    """Figure 1, animated: each strategy's keep rate under each regime, one regime at a time.

    Args:
        lines: The study's results.

    Returns:
        The SVG.
    """
    rows = [r for r in lines if r.get("variant") == "default" and "strategy" in r]
    bets = next(r for r in rows if r["strategy"] == "sports bets")
    fig = Figure(
        [
            f"A betting edge keeps {bets['us']['keep']:.0%} after US tax, and all of it elsewhere"
        ],  # fmt: skip
        [
            f"Keep rate (after-tax over pretax result, ten years) of eight strategies with the "
            f"same expected pretax result, {rows[0]['replicates']} replicates,",
            "with 95% intervals. The grey line is 1, the UAE, which taxes none of them",
        ],  # fmt: skip
        "Dot chart. For eight strategies, from buy and hold to prediction-market contracts, the "
        "share of their pretax result kept after tax under the UK, US, Australian and New "
        "Zealand rules, with 95% intervals. The UAE keeps all of it.",
    )
    panel = Panel(fig, (70, fig.body_top + 20, 660, 240), (0, len(rows)), (0, 1.05))
    panel.grid_y([0, 0.2, 0.4, 0.6, 0.8, 1.0], 1)
    panel.horizontal(1.0, "dip")
    starts = [100 * 0.75 * k / len(REGIMES) for k in range(len(REGIMES))]
    for k, (code, cls, _) in enumerate(REGIMES):
        fig.marks.append(f'<g class="r{k}">')
        for i, row in enumerate(rows):
            x = panel.x(i + 0.5) + (k - 1.5) * 9
            whisker(panel, x, *(max(v, 0.0) for v in row[code]["keep_ci"]))
            fig.dot(x, panel.y(max(row[code]["keep"], 0.0)), 3.5, f"f{cls}")
        fig.marks.append("</g>")
    for i, row in enumerate(rows):
        fig.text(panel.x(i + 0.5), panel.y(0) + 16, SHORT[row["strategy"]], "small", "middle")
    fig.motion = "".join(reveal(f"r{k}", at, CYCLE) for k, at in enumerate(starts))
    fig.legend(panel.top + panel.height + 50, [(f"f{c}", name) for _, c, name in REGIMES])
    fig.bottom = panel.top + panel.height + 30
    return fig.render()


def rank_agreement(lines: list[dict]) -> str:
    """Figure 2: how far each pair of regimes agrees on the strategies' order.

    Args:
        lines: The study's results.

    Returns:
        The SVG.
    """
    taus = {r["variant"]: r["kendall"] for r in lines if "kendall" in r}
    pairs = list(taus["default"])
    worst = min(taus["default"].items(), key=lambda kv: kv[1])
    fig = Figure(
        [f"The UK and the US order the strategies in opposed ways: τ = {worst[1]:.2f}"],
        [
            "Kendall's τ between two regimes' orders of the eight strategies, counting a pair "
            "as tied when their intervals overlap.",
            "The bar is the default taxpayer at 100,000. The dots are the other four variants",
        ],  # fmt: skip
        "Bar chart. For each pair of the UK, US, Australian and New Zealand regimes, Kendall's "
        "rank correlation between their orders of the strategies, for the default taxpayer, "
        "with dots for a smaller and a larger capital and lower and higher rates.",
    )
    panel = Panel(fig, (70, fig.body_top + 20, 660, 220), (0, len(pairs)), (-1, 1))
    panel.grid_y([-1, -0.5, 0, 0.5, 1], 1)
    for i, pair in enumerate(pairs):
        x = panel.x(i + 0.5)
        value = taus["default"][pair]
        fig.bar(x - 14, panel.y(0), 28, panel.y(value) - panel.y(0), "fc1")
        for variant, values in taus.items():
            if variant != "default":
                fig.dot(x, panel.y(values[pair]), 3, "fneutral")
        a, b = pair.split("-")
        fig.text(x, panel.y(-1) + 16, f"{a.upper()}–{b.upper()}", "small", "middle")
    fig.legend(panel.top + panel.height + 50, [("fc1", "default"), ("fneutral", "other variants")])
    fig.bottom = panel.top + panel.height + 30
    return fig.render()
