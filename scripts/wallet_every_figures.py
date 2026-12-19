"""The figures of the paper that ranks Polymarket wallets on every category (#3539).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/polymarket-wallet-every-category/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wallet_wide_figures as wide  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from wallet_copy_figures import _line  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "polymarket-wallet-every-category"
# The rankings of the same wallets, each with its colour class and label.
SAME = (
    ("bitcoin, same, equal", "c1", "Daily Bitcoin series"),
    ("six, same, equal", "c2", "Six series"),
    ("every, same, equal", "c3", "Every market"),
)
# The rows of the second figure: (the wallets, the ranking without its skill, the label).
ROWS = (
    ("Wallets with 25 daily Bitcoin markets", "bitcoin, same", "Daily Bitcoin series"),
    ("", "six, same", "Six series"),
    ("", "bitcoin positions, same", "Bitcoin, new source"),
    ("", "every, same", "Every market"),
    ("And with 25 markets outside crypto", "every, mixed", "Every market"),
    ("", "crypto, mixed", "Crypto only"),
    ("", "outside crypto, mixed", "Outside crypto only"),
    ("Wallets with 25 markets in the six series", "six, wider", "Six series"),
    ("", "every, wider", "Every market"),
    ("One trader in ten", "every, sample", "Every market"),
)
SKILLS = (("equal", "c1", "Each market counts once"), ("stake", "c3", "Weighted by stake"))
LEADERS = (
    ("six, wider, equal", "c2", "Six series"),
    ("every, wider, equal", "c3", "Every market"),
    ("every, wider, stake", "c1", "Every market, by stake"),
)


def deciles(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: the same wallets' deciles as the ranking sees more markets.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    by = {r: _line(lines, "deciles", ranking=r)["rows"] for r, _, _ in SAME}
    one, six, every = (by[r][-1] for r, _, _ in SAME)
    fig = Figure(
        [f"Ranked on every market, the top decile beats the bottom by {every['mean'] * 100:.1f}"
         f" points (t = {every['t']:.1f}),",
         f"against {six['mean'] * 100:.1f} points on six series and {one['mean'] * 100:.1f} on "
         "the daily Bitcoin series"],
        ["Mean return per dollar in the daily Bitcoin markets that settled in the 30 days after",
         "each cut-off, by decile of skill at the cut-off, for the same wallets, before fees"],
        "Ten groups of three bars, one group per decile of skill at the cut-off. The bars build "
        "up one ranking at a time, from the daily Bitcoin series to six series to every market. "
        + " ".join(f"Ranked on {label.lower()}, the bottom decile returns "
                   f"{by[r][0]['mean']:+.1%} and the top decile {by[r][-2]['mean']:+.1%}."
                   for r, _, label in SAME),
    )  # fmt: skip
    low, high = wide.scale([g["mean"] for rows in by.values() for g in rows[:-1]], 0.05)
    panel = Panel(fig, (68, fig.body_top + 44, 590, 220), (0.5, 10.5), (low, high))
    panel.grid_y([round(low + 0.05 * k, 2) for k in range(round((high - low) * 20) + 1)], 2)
    panel.head("Mean return per dollar, next 30 days")
    panel.horizontal(0.0, "axis")
    fig.motion = wide.build_up(fig, panel, by, SAME)
    for d in range(1, 11):
        fig.text(panel.x(d), panel.top + panel.height + 16, str(d), "small", "middle")
    panel.x_title("Decile of skill at the cut-off: 1 is the lowest t-statistic, 10 the highest")
    fig.legend(panel.top + panel.height + 52, [(f"f{c}", label) for _, c, label in SAME])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def spreads(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the top decile less the bottom one under each ranking and each skill.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    by = {(r, s): _line(lines, "deciles", ranking=f"{r}, {s}")["rows"][-1]
          for _, r, _ in ROWS for s, _, _ in SKILLS}  # fmt: skip
    equal, stake = by[("every, same", "equal")], by[("every, same", "stake")]
    fig = Figure(
        [f"On every market, weighting by stake gives a spread of {stake['mean'] * 100:.1f} "
         "points for the same wallets,",
         f"against {equal['mean'] * 100:.1f} points when each market counts once"],
        ["The top decile's mean return per dollar less the bottom decile's, in points, in the",
         "next 30 days of the daily Bitcoin markets; each line spans 2 standard errors a side"],
        "Pairs of dots with error bars, one pair per ranking, for a skill that counts each "
        "market once and one that weights it by its stake. " + " ".join(
            f"{label} ({r.split(', ')[1]} wallets): {by[(r, 'equal')]['mean'] * 100:+.1f} and "
            f"{by[(r, 'stake')]['mean'] * 100:+.1f} points." for _, r, label in ROWS),
    )  # fmt: skip
    ends = [100 * (x["mean"] + s * 2 * x["se"]) for x in by.values() for s in (-1, 1)]
    low, high = wide.scale(ends, 10)
    heads = sum(1 for head, _, _ in ROWS if head)
    height = 30 * len(ROWS) + 24 * heads
    panel = Panel(fig, (190, fig.body_top + 20, 460, height), (low, high), (height, 0))
    for k in range(round((high - low) / 10) + 1):
        x = panel.x(low + 10 * k)
        fig.line(x, panel.top, x, panel.top + height, "axis" if low + 10 * k == 0 else "grid")
        fig.text(x, panel.top + height + 16, f"{low + 10 * k:+.0f}", "small", "middle")
    y = 0.0
    for head, ranking, label in ROWS:
        if head:
            y += 24
            fig.text(20, panel.top + y - 6, head, "head")
        fig.text(34, panel.top + y + 16, label, "small")
        for k, (skill, colour, _) in enumerate(SKILLS):
            got, at = by[(ranking, skill)], panel.top + y + 8 + 9 * k
            mean, reach = 100 * got["mean"], 200 * got["se"]
            fig.line(panel.x(mean - reach), at, panel.x(mean + reach), at, f"range s{colour}")
            fig.dot(panel.x(mean), at, 4.5, f"f{colour} ring")
        y += 30
    panel.x_title("Top decile less bottom decile, in points")
    fig.legend(panel.top + height + 52, [(f"f{c}", label) for _, c, label in SKILLS])
    fig.bottom = panel.top + height + 60
    return fig.render()


def latency(lines: list[dict[str, Any]]) -> str:
    """Figure 3: a follower of the top 20 wallets at each delay, under each ranking.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = [x for x in lines if x["experiment"] == "latency" and x["group"] == wide.TOP]
    delays = list(dict.fromkeys(x["delay"] for x in found))
    by = {(x["ranking"], x["delay"]): x for x in found}
    six, every, stake = (by[(r, delays[1])] for r, _, _ in LEADERS)
    fig = Figure(
        [f"At the next trade, copying the top 20 wallets of every market pays "
         f"{every['mean']:+.1%} a dollar (t = {every['t']:.1f}),",
         f"{stake['mean']:+.1%} when they are ranked by stake, and {six['mean']:+.1%} for the "
         "top 20 of six series"],
        ["Mean return per dollar of a follower who buys the leader's side in the daily Bitcoin",
         "markets, by delay, after the taker fee; each bar spans 2 standard errors a side"],
        "Three lines over four delays: the leader's own price, the next trade, 1 minute and 1 "
        "hour. " + " ".join(
            f"{label}: {by[(r, delays[0])]['mean']:+.1%} at the leader's price and "
            f"{by[(r, delays[-1])]['mean']:+.1%} after an hour." for r, _, label in LEADERS),
    )  # fmt: skip
    marks = [by[(r, d)] for r, _, _ in LEADERS for d in delays]
    low, high = wide.scale([x["mean"] + s * 2 * x["se"] for x in marks for s in (-1, 1)], 0.05)
    panel = Panel(fig, (68, fig.body_top + 28, 560, 220), (-0.4, len(delays) - 0.6), (low, high))
    panel.grid_y([round(low + 0.05 * k, 2) for k in range(round((high - low) * 20) + 1)], 2)
    panel.head("Mean return per dollar, after the fee")
    panel.horizontal(0.0, "axis")
    for k, (r, colour, _) in enumerate(LEADERS):
        wide.delay_line(fig, panel, [by[(r, d)] for d in delays], k - 1, colour)
    for i, d in enumerate(delays):
        fig.text(panel.x(i), panel.top + panel.height + 16, d, "small", "middle")
    panel.x_title("The follower's delay after the leader's trade")
    fig.legend(panel.top + panel.height + 52, [(f"f{c}", label) for _, c, label in LEADERS])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


# This paper's figures, and the earlier wallet papers', so paper_figures.py imports one module.
FIGURES = {
    **wide.FIGURES,
    **{PAPER / "media" / f"{f.__name__}.svg": f for f in (deciles, spreads, latency)},
}
