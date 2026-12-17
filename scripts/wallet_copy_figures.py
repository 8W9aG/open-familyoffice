"""The figures of the paper on the wallet-copy family (#3041).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/polymarket-wallet-copy/results.jsonl``.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cryptovol_figures import _year  # noqa: E402
from figure_motion import counter, reveal  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "polymarket-wallet-copy"
CYCLE = "8s"  # the animated figure's loop
HOLD = 80.0  # the share of the loop, in percent, when the last delay shows
SPLIT = "2026-04-28"  # the end of Reichenbach and Walther's sample
# Each member's key, its colour, its marker and its label.
MEMBERS = (
    ("polymarket-btc-daily-wallet-copy-top", "1", "Top 20 by skill"),
    ("polymarket-btc-daily-wallet-copy-consensus", "2", "Three skilled agree"),
    ("polymarket-btc-daily-wallet-copy-random", "3", "20 by hash (control)"),
)
# Each latency group, its colour class, whether its dots are open, and its label.
GROUPS = (
    ("top 20 by skill", "c1", False, "Top 20 by skill"),
    ("20 by hash", "c3", True, "20 by hash"),
    ("every eligible wallet", "neutral", False, "Every eligible wallet"),
)


def _line(lines: list[dict[str, Any]], experiment: str, **match: Any) -> dict[str, Any]:
    """The first line of an experiment whose fields match.

    Args:
        lines: The paper's results.
        experiment: The experiment's name.
        **match: Fields that the line must have, with their values.

    Returns:
        The line.
    """
    return next(x for x in lines if x["experiment"] == experiment
                and all(x.get(k) == v for k, v in match.items()))  # fmt: skip


def _labels(fig: Figure, x: float, items: list[tuple[float, str]], gap: float = 13.0) -> None:
    """Write labels at the right of a panel, moved apart so that no two overlap.

    Args:
        fig: The figure.
        x: The labels' left pixel.
        items: Each label's wanted y pixel and its text.
        gap: The least distance between two labels, in pixels.
    """
    last = -math.inf
    for y, text in sorted(items):
        last = max(y, last + gap)
        fig.text(x, last + 4, text, "small")


def wealth(lines: list[dict[str, Any]]) -> str:
    """Figure 1: each member's wealth against the bills'.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    curves = {m: _line(lines, "curve", member=m)["rows"] for m, _, _ in MEMBERS}
    ends = {m: rows[-1][1] for m, rows in curves.items()}
    bills = curves[MEMBERS[0][0]]
    top, cons, rand = (ends[m] - 1 for m, _, _ in MEMBERS)
    fig = Figure(
        ["No member beat cash by enough to pass: following the top 20 wallets",
         f"lost {-top:.0%}, the control lost {-rand:.0%}, and the consensus rule made {cons:+.0%}"],
        ["Wealth of each member's bankroll and of bills, from 1 at 16 March 2025, after fees",
         "and tax; the grey vertical line marks the end of Reichenbach and Walther's sample"],
        f"Three lines of wealth from March 2025 to December 2026, and a line of bills that "
        f"ends at {bills[-1][2]:.2f}. Following the top 20 wallets ends at "
        f"{ends[MEMBERS[0][0]]:.2f}, the consensus of three skilled wallets at "
        f"{ends[MEMBERS[1][0]]:.2f}, and the control of 20 wallets by hash at "
        f"{ends[MEMBERS[2][0]]:.2f}.",
    )  # fmt: skip
    low = math.floor(min(w for rows in curves.values() for _, w, _ in rows) * 5) / 5
    high = math.ceil(max(w for rows in curves.values() for _, w, _ in rows) * 5) / 5
    x0, x1 = _year(bills[0][0]), _year(bills[-1][0])
    panel = Panel(fig, (68, fig.body_top + 28, 520, 240), (x0, x1), (low, high))
    panel.grid_y([round(low + 0.2 * k, 1) for k in range(round((high - low) * 5) + 1)], 1)
    panel.head("Wealth, from 1")
    for year in (2026,):
        fig.text(panel.x(year), panel.top + panel.height + 16, str(year), "small", "middle")
    panel.vertical(_year(SPLIT), "dip")
    panel.curve([_year(d) for d, _, _ in bills], [b for _, _, b in bills], "line sneutral")
    for member, colour, _ in MEMBERS:
        rows = curves[member]
        panel.curve([_year(d) for d, _, _ in rows], [w for _, w, _ in rows], f"line sc{colour}")
    _labels(fig, panel.left + panel.width + 6, [(panel.y(bills[-1][2]), "Bills")]
            + [(panel.y(ends[m]), label) for m, _, label in MEMBERS])  # fmt: skip
    fig.legend(panel.top + panel.height + 40, [(f"fc{c}", label) for _, c, label in MEMBERS])
    fig.bottom = panel.top + panel.height + 48
    return fig.render()


def persistence(lines: list[dict[str, Any]]) -> str:
    """Figure 2: the next 30 days' mean return of each decile of skill at the cut-off.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = _line(lines, "deciles")["rows"]
    groups, spread = rows[:-1], rows[-1]
    fig = Figure(
        ["Skill persists in rank, not in profit: the top decile of wallets lost",
         f"{-groups[-1]['mean']:.1%} a market in the next 30 days, the bottom decile "
         f"{-groups[0]['mean']:.1%}"],
        [f"Mean return per dollar in markets that settled in the 30 days after each of "
         f"{spread['n']} cut-offs,",
         "by decile of skill at the cut-off, before fees; each bar spans 2 standard errors"],
        f"Ten bars, one per decile of skill at the cut-off, all below zero. The bottom decile "
        f"is at {groups[0]['mean']:+.1%} and the top decile at {groups[-1]['mean']:+.1%}. The "
        f"top decile less the bottom is {spread['mean']:+.1%}, with a t-statistic of "
        f"{spread['t']:.1f}.",
    )  # fmt: skip
    low = math.floor(min(g["mean"] - 2 * g["se"] for g in groups) * 20) / 20
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (0.5, 10.5), (low, 0.05))
    panel.grid_y([round(low + 0.05 * k, 2) for k in range(round((0.05 - low) * 20) + 1)], 2)
    panel.head("Mean return per dollar, next 30 days")
    panel.horizontal(0.0, "axis")
    for g in groups:
        x = panel.x(g["decile"])
        fig.bar(x - 18, panel.y(0.0), 36, panel.y(g["mean"]) - panel.y(0.0), "fc1")
        fig.line(x, panel.y(g["mean"] - 2 * g["se"]), x, panel.y(g["mean"] + 2 * g["se"]),
                 "range sneutral")  # fmt: skip
        fig.text(x, panel.top + panel.height + 16, str(g["decile"]), "small", "middle")
    panel.x_title("Decile of skill at the cut-off: 1 is the lowest t-statistic, 10 the highest")
    fig.bottom = panel.top + panel.height + 40
    return fig.render()


def _build_up(fig: Figure, panel: Panel, by: dict[tuple[str, str], dict[str, Any]],
              delays: list[str]) -> str:  # fmt: skip
    """Draw each group's marks at each delay, one delay at a time, with a counter.

    Args:
        fig: The figure.
        panel: The panel.
        by: Each (group, delay)'s line of the results.
        delays: The delays, in order.

    Returns:
        The motion's CSS.
    """
    starts = [HOLD * i / (len(delays) - 1) for i in range(len(delays))]
    styles = [reveal(f"d{i}", at, CYCLE) for i, at in enumerate(starts)]
    for i, d in enumerate(delays):
        fig.text(panel.x(i), panel.top + panel.height + 16, d, "small", "middle")
        fig.marks.append(f'<g class="d{i}">')
        for k, (group, colour, hollow, _) in enumerate(GROUPS):
            x, row = panel.x(i + (k - 1) * 0.08), by[(group, d)]
            fig.line(x, panel.y(row["mean"] - 2 * row["se"]), x,
                     panel.y(row["mean"] + 2 * row["se"]), f"range s{colour}")  # fmt: skip
            if i:
                prev = by[(group, delays[i - 1])]
                fig.line(panel.x(i - 1 + (k - 1) * 0.08), panel.y(prev["mean"]), x,
                         panel.y(row["mean"]), f"line s{colour}")  # fmt: skip
            fig.dot(x, panel.y(row["mean"]), 5, f"open s{colour}" if hollow else f"f{colour} ring")
        fig.marks.append("</g>")
    for (cls, css), d in zip(counter("n", starts, CYCLE), delays, strict=True):
        styles.append(css)
        fig.marks.append(f'<g class="{cls}">')
        fig.text(panel.left + panel.width, panel.top - 8, f"Delay: {d}", "head", "end")
        fig.marks.append("</g>")
    return "".join(styles)


def latency(lines: list[dict[str, Any]]) -> str:
    """Figure 3, animated: a follower's return at each delay, built up one delay at a time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    found = [x for x in lines if x["experiment"] == "latency"]
    delays = list(dict.fromkeys(x["delay"] for x in found))
    by = {(x["group"], x["delay"]): x for x in found}
    top = [by[("top 20 by skill", d)] for d in delays]
    fig = Figure(
        [f"Copying the top 20 wallets pays {top[1]['mean']:+.1%} a dollar at the next trade, "
         f"but {top[-1]['mean']:+.1%}",
         "an hour later, after the taker fee; the other wallets lose at every delay"],
        ["Mean return per dollar of a follower who buys the leader's side, by delay, with",
         "each market's trades averaged first; each bar spans 2 standard errors"],
        "Three lines over four delays: the leader's own price, the next trade, 1 minute and "
        f"1 hour. Following the top 20 wallets by skill goes from {top[0]['mean']:+.1%} to "
        f"{top[-1]['mean']:+.1%}. Following 20 wallets by hash stays near "
        f"{by[('20 by hash', delays[0])]['mean']:+.0%}, and following every eligible wallet "
        f"near {by[('every eligible wallet', delays[0])]['mean']:+.0%}. The lines build up one "
        f"delay at a time.",
    )  # fmt: skip
    marks = [by[(g, d)] for g, *_ in GROUPS for d in delays]
    low = math.floor(min(x["mean"] - 2 * x["se"] for x in marks) * 20) / 20
    high = math.ceil(max(x["mean"] + 2 * x["se"] for x in marks) * 20) / 20
    panel = Panel(fig, (68, fig.body_top + 44, 500, 220), (-0.4, len(delays) - 0.6), (low, high))
    panel.grid_y([round(low + 0.05 * k, 2) for k in range(round((high - low) * 20) + 1)], 2)
    panel.head("Mean return per dollar, after the fee")
    panel.horizontal(0.0, "axis")
    fig.motion = _build_up(fig, panel, by, delays)
    _labels(
        fig,
        panel.left + panel.width + 10,
        [(panel.y(by[(g, delays[-1])]["mean"]), label) for g, _, _, label in GROUPS],
    )
    panel.x_title("The follower's delay after the leader's trade")
    entries = [(f"open s{c}" if h else f"f{c}", label) for _, c, h, label in GROUPS]
    fig.legend(panel.top + panel.height + 56, entries)
    fig.bottom = panel.top + panel.height + 64
    return fig.render()


FIGURES = {PAPER / "media" / f"{f.__name__}.svg": f for f in (wealth, persistence, latency)}
