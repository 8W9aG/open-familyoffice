"""The figures of the paper on OpenSkill ratings of trader skill (#3709).

``scripts/paper_figures.py`` registers each figure, so ``tests/test_paper_figures.py`` checks
that every SVG matches ``papers/openskill-trader-skill/results.jsonl``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import wallet_every_figures  # noqa: E402
from figure_svg import Figure, Panel  # noqa: E402
from wallet_copy_figures import _line  # noqa: E402
from wallet_wide_figures import build_up, scale  # noqa: E402

PAPER = Path(__file__).resolve().parents[1] / "papers" / "openskill-trader-skill"
# The rankings of Figure 1, their colour classes and their labels.
RANKINGS = (
    ("t-statistic, same wallets", "c1", "t-statistic"),
    ("OpenSkill, same wallets", "c2", "OpenSkill, mu - 3 sigma"),
    ("shrunk mean, same wallets", "c3", "Shrunk mean"),
)
# The scores of Figure 2, their colour classes and their labels.
SCORES = (
    ("OpenSkill, plain win or loss", "c4", "OpenSkill:|plain win or loss"),
    ("OpenSkill, price as opponent", "c2", "OpenSkill, price:|mu - 3 sigma"),
    ("OpenSkill mu, price as opponent", "c5", "OpenSkill, price:|mu"),
    ("t-statistic", "c1", "t-statistic"),
    ("shrunk mean", "c3", "Shrunk mean"),
)
# The forecasts of Figure 3, in order, with their labels.
FORECASTS = (
    ("closing odds", "Closing odds"),
    ("Elo", "Elo"),
    ("pi-ratings", "Pi-ratings"),
    ("OpenSkill", "OpenSkill"),
    ("OpenSkill, own chances", "OpenSkill, own chances"),
)
FUND = (("t-statistic", "c1"), ("OpenSkill", "c2"), ("shrunk mean", "c3"))


def _part(lines: list[dict[str, Any]], part: str) -> list[dict[str, Any]]:
    """The lines of one part.

    Args:
        lines: The paper's results.
        part: The part.

    Returns:
        Its lines.
    """
    return [x for x in lines if x.get("part") == part]


def deciles(lines: list[dict[str, Any]]) -> str:
    """Figure 1, animated: each decile's next 30 days under each score, one at a time.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    mine = _part(lines, "polymarket")
    by = {r: _line(mine, "deciles", ranking=r)["rows"] for r, _, _ in RANKINGS}
    t, rated, shrunk = (by[r][-1] for r, _, _ in RANKINGS)
    fig = Figure(
        [f"For the same wallets, OpenSkill's top-less-bottom spread is {rated['mean'] * 100:+.1f}"
         f" points (t = {rated['t']:.1f}),",
         f"against {t['mean'] * 100:+.1f} points (t = {t['t']:.1f}) for the t-statistic"],
        ["Mean return per dollar in the daily Bitcoin markets that settled in the 30 days after",
         "each cut-off, by decile of each score at the cut-off, before fees"],
        "Ten groups of three bars, one group per decile of the score at the cut-off. The bars "
        "build up one score at a time. Ranked by the t-statistic, the top decile less the "
        f"bottom is {t['mean'] * 100:+.1f} points, with a t-statistic of {t['t']:.1f}. Ranked by "
        f"OpenSkill, it is {rated['mean'] * 100:+.1f} points (t = {rated['t']:.1f}). Ranked by "
        f"the shrunk mean, it is {shrunk['mean'] * 100:+.1f} points (t = {shrunk['t']:.1f}).",
    )  # fmt: skip
    groups = [g for rows in by.values() for g in rows[:-1]]
    low, high = scale([g["mean"] for g in groups], 0.05)
    panel = Panel(fig, (68, fig.body_top + 44, 590, 220), (0.5, 10.5), (low, high))
    panel.grid_y([round(low + 0.05 * k, 2) for k in range(round((high - low) * 20) + 1)], 2)
    panel.head("Mean return per dollar, next 30 days")
    panel.horizontal(0.0, "axis")
    fig.motion = build_up(fig, panel, by, RANKINGS)
    for d in range(1, 11):
        fig.text(panel.x(d), panel.top + panel.height + 16, str(d), "small", "middle")
    panel.x_title("Decile of the score at the cut-off: 1 is the lowest, 10 the highest")
    fig.legend(panel.top + panel.height + 52, [(f"f{c}", label) for _, c, label in RANKINGS])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def no_skill(lines: list[dict[str, Any]]) -> str:
    """Figure 2: each price group's share of the top decile of traders with no skill.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in _part(lines, "simulation") if x["experiment"] == "no skill"]
    prices = sorted({r["price"] for r in rows})
    share = {(r["score"], r["price"]): r["share of top"] for r in rows}
    fair = rows[0]["fair share"]
    plain = share[(SCORES[0][0], prices[-1])]
    fig = Figure(
        [f"With no skill, a plain win or loss puts {plain:.0%} of the top decile on buyers at "
         f"{prices[-1]:.1f};",
         "no score here gives each price its fair share"],
        [f"{rows[0]['traders']:,} simulated traders at each price, each with "
         f"{rows[0]['games']} games at a fair price, ranked",
         f"together by each score. With no bias, each price has {fair:.0%} of the top decile"],
        "Five groups of three bars, one group per score, one bar per price. "
        + " ".join(f"{label.replace(':|', ', ').replace('|', ' ')}: "
                   + ", ".join(f"{share[(s, p)]:.0%} at {p:.1f}" for p in prices)
                   + "." for s, _, label in SCORES),
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (0.5, len(SCORES) + 0.5), (0.0, 1.0))
    panel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    panel.head("Share of the top decile")
    panel.horizontal(fair, "axis")
    colours = ("c1", "c2", "c3")
    for i, (score, _, _) in enumerate(SCORES):
        for j, p in enumerate(prices):
            x = panel.x(i + 1) + (j - 1) * 22
            fig.bar(x - 9, panel.y(0.0), 18, panel.y(share[(score, p)]) - panel.y(0.0),
                    f"f{colours[j]}")  # fmt: skip
    for i, (_, _, label) in enumerate(SCORES):
        words = label.split("|")
        for k, part in enumerate(words):
            fig.text(panel.x(i + 1), panel.top + panel.height + 16 + 12 * k, part, "small",
                     "middle")  # fmt: skip
    fig.legend(
        panel.top + panel.height + 52,
        [(f"f{c}", f"Bought at {p:.1f}") for c, p in zip(colours, prices, strict=True)],
    )
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


def football(lines: list[dict[str, Any]]) -> str:
    """Figure 3: each forecast's log loss over the same matches.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    mine = _part(lines, "football")
    loss = {f: _line(mine, "log loss", forecast=f)["mean"] for f, _ in FORECASTS}
    matches = _line(mine, "log loss", forecast="closing odds")["matches"]
    blend = _line(mine, "blend paired", forecast="odds and OpenSkill")
    fig = Figure(
        [f"Every rating forecasts worse than the closing odds ({loss['closing odds']:.3f}), "
         f"and OpenSkill ({loss['OpenSkill']:.3f})",
         f"is behind Elo ({loss['Elo']:.3f}) and the pi-ratings ({loss['pi-ratings']:.3f})"],
        [f"Mean log loss over {matches:,} matches in five divisions, 2012 to 2026, lower is "
         "better.",
         f"Added to the odds, OpenSkill changes the log loss by {blend['mean']:+.5f} "
         f"(t = {blend['t']:.1f})"],
        "Five horizontal bars of mean log loss. "
        + " ".join(f"{label}: {loss[f]:.3f}." for f, label in FORECASTS),
    )  # fmt: skip
    low, high = 1.02, 1.07
    panel = Panel(fig, (190, fig.body_top + 28, 440, 180), (low, high), (len(FORECASTS) + 0.5, 0.5))
    panel.grid_x([1.02, 1.03, 1.04, 1.05, 1.06, 1.07], 2)
    panel.head("Mean log loss")
    for i, (f, label) in enumerate(FORECASTS, start=1):
        cls = "fc1" if f == "closing odds" else "fc2" if f.startswith("OpenSkill") else "fc3"
        y = panel.y(i)
        fig.bar(panel.x(low), y - 11, panel.x(loss[f]) - panel.x(low), 22, cls)
        fig.text(panel.left - 8, y + 4, label, "small", "end")
        fig.text(panel.x(loss[f]) + 6, y + 4, f"{loss[f]:.3f}", "small")
    panel.x_title("Mean log loss per match, from 1.02")
    fig.bottom = panel.top + panel.height + 40
    return fig.render()


def fund(lines: list[dict[str, Any]]) -> str:
    """Figure 4: each fifth's signed excess return under each score of the 13F filers.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    mine = [x for x in _part(lines, "fund") if x["experiment"] == "persistence"
            and x["outcome"].startswith("signed")]  # fmt: skip
    by = {x["ranking"]: x for x in mine}
    t, rated = by["t-statistic"]["spread"], by["OpenSkill"]["spread"]
    fig = Figure(
        [f"Among 13F filers, OpenSkill's top fifth less its bottom fifth is "
         f"{rated['mean'] * 100:+.2f} points (t = {rated['t']:.1f}),",
         f"against {t['mean'] * 100:+.2f} points (t = {t['t']:.1f}) for the t-statistic"],
        ["Mean signed return over the equal-weighted universe in the 63 bars after each opened",
         "or closed position, by fifth of the filer's score when the position became public"],
        "Five groups of three bars, one group per fifth. "
        + " ".join(f"{name}: " + ", ".join(f"{q['mean'] * 100:+.2f}%" for q in
                                           by[name]["quintiles"]) + "."
                   for name, _ in FUND),
    )  # fmt: skip
    values = [q["mean"] * 100 for name, _ in FUND for q in by[name]["quintiles"]]
    low, high = scale(values, 0.1)
    panel = Panel(fig, (68, fig.body_top + 28, 590, 200), (0.5, 5.5), (low, high))
    steps = round((high - low) / 0.1)
    panel.grid_y([round(low + 0.1 * k, 1) for k in range(steps + 1)], 1)
    panel.head("Mean signed excess return over 63 bars, in percent")
    panel.horizontal(0.0, "axis")
    for i, (name, colour) in enumerate(FUND):
        for q in by[name]["quintiles"]:
            x = panel.x(q["quintile"]) + (i - 1) * 22
            fig.bar(x - 9, panel.y(0.0), 18, panel.y(q["mean"] * 100) - panel.y(0.0),
                    f"f{colour}")  # fmt: skip
    for q in range(1, 6):
        fig.text(panel.x(q), panel.top + panel.height + 16, str(q), "small", "middle")
    panel.x_title("Fifth of the filer's score: 1 is the lowest, 5 the highest")
    fig.legend(panel.top + panel.height + 52, [(f"f{c}", n) for n, c in FUND])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


# The scores of Figure 5 (#3761), their colour classes and their labels.
NEUTRAL = (
    ("OpenSkill, price as opponent", "c2", "mu - 3 sigma"),
    ("neutral (mu - mu0) / sigma", "c5", "(mu - mu0) / sigma"),
    ("neutral, ranked within price bands", "c1", "(mu - mu0) / sigma,|within price bands"),
    ("excess wins over their error", "c4", "Excess wins over|their error"),
)


def neutral_no_skill(lines: list[dict[str, Any]]) -> str:
    """Figure 5: the no-skill shares of the scores of the second design (#3761).

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    rows = [x for x in _part(lines, "neutral simulation")
            if x["experiment"] == "no skill" and x["games"] == 25]  # fmt: skip
    prices = sorted({r["price"] for r in rows})
    share = {(r["score"], r["price"]): r["share of top"] for r in rows}
    fair, se = rows[0]["fair share"], rows[0]["se"]
    z = share[(NEUTRAL[1][0], 0.5)]
    fig = Figure(
        ["Ranked within bands of price, the neutral score gives each price its fair share;",
         f"alone, it puts {z:.0%} of the top decile on buyers at 0.5"],
        [f"{rows[0]['traders']:,} simulated traders with no skill at each price, each with "
         f"{rows[0]['games']} games at a fair",
         f"price. The fair share is {fair:.0%}, with a standard error of {se * 100:.1f} points"],
        "Four groups of three bars, one group per score, one bar per price. "
        + " ".join(f"{label.replace('|', ' ')}: "
                   + ", ".join(f"{share[(s, p)]:.0%} at {p:.1f}" for p in prices)
                   + "." for s, _, label in NEUTRAL),
    )  # fmt: skip
    panel = Panel(fig, (68, fig.body_top + 28, 590, 220), (0.5, len(NEUTRAL) + 0.5), (0.0, 1.0))
    panel.grid_y([0.0, 0.25, 0.5, 0.75, 1.0], 2)
    panel.head("Share of the top decile")
    panel.horizontal(fair, "axis")
    colours = ("c1", "c2", "c3")
    for i, (score, _, _) in enumerate(NEUTRAL):
        for j, p in enumerate(prices):
            x = panel.x(i + 1) + (j - 1) * 22
            fig.bar(x - 9, panel.y(0.0), 18, panel.y(share[(score, p)]) - panel.y(0.0),
                    f"f{colours[j]}")  # fmt: skip
        for k, part in enumerate(NEUTRAL[i][2].split("|")):
            fig.text(panel.x(i + 1), panel.top + panel.height + 16 + 12 * k, part, "small",
                     "middle")  # fmt: skip
    fig.legend(
        panel.top + panel.height + 52,
        [(f"f{c}", f"Bought at {p:.1f}") for c, p in zip(colours, prices, strict=True)],
    )
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


# The sources of Figure 6's slopes: (label, colour class).
SLOPES = (("Simulated, independent games", "c3"), ("Simulated, rho 0.8 in events of 4", "c2"),
          ("Polymarket, daily Bitcoin markets", "c1"))  # fmt: skip


def calibration(lines: list[dict[str, Any]]) -> str:
    """Figure 6: the calibration slope of each rating variant, simulated and on Polymarket.

    Args:
        lines: The paper's results.

    Returns:
        The SVG.
    """
    sim = [x for x in _part(lines, "neutral simulation") if x["experiment"] == "calibration"]
    real = [x for x in _part(lines, "neutral") if x["experiment"] == "calibration"]
    variants = [x["ranking"] for x in real]
    got = {(SLOPES[0][0], x["variant"]): x for x in sim if x["rho"] == 0.0}
    got |= {(SLOPES[1][0], x["variant"]): x for x in sim if x["rho"] > 0.0}
    got |= {(SLOPES[2][0], x["ranking"]): x for x in real}
    one, fitted = (got[(SLOPES[2][0], v)] for v in (variants[1], variants[3]))
    fig = Figure(
        [f"On Polymarket, grouping leaves the slope at {one['slope']:.2f}; a narrower prior "
         f"raises it to {fitted['slope']:.2f},",
         "still far below the 1 of a calibrated rating"],
        ["The slope of each game's excess win over the price on the rating's predicted edge, "
         "with a",
         "95% interval clustered by event (simulated) or by settlement time (Polymarket)"],
        "Five rows, one per rating variant, each with three slopes. "
        + " ".join(f"{v}: " + ", ".join(f"{got[(src, v)]['slope']:.2f} {src.lower()}"
                                        for src, _ in SLOPES) + "." for v in variants),
    )  # fmt: skip
    panel = Panel(fig, (250, fig.body_top + 28, 400, 260), (0.0, 2.4), (len(variants) + 0.5, 0.5))
    panel.grid_x([0.0, 0.5, 1.0, 1.5, 2.0], 1)
    panel.head("Calibration slope")
    panel.vertical(1.0, "axis")
    for i, v in enumerate(variants, start=1):
        name, _, rest = v.partition(": ")
        fig.text(panel.left - 8, panel.y(i) - 2, name, "ink", "end")
        fig.text(panel.left - 8, panel.y(i) + 11, rest, "small", "end")
        for j, (src, colour) in enumerate(SLOPES):
            x = got[(src, v)]
            y = panel.y(i) + (j - 1) * 12
            lo, hi = x["slope"] - 1.96 * x["se"], x["slope"] + 1.96 * x["se"]
            fig.line(panel.x(max(lo, 0.0)), y, panel.x(min(hi, 2.4)), y, f"range s{colour}")
            fig.dot(panel.x(x["slope"]), y, 4, f"f{colour}")
    panel.x_title("Slope: 1 is calibrated, below 1 means the rating's edges are too large")
    fig.legend(panel.top + panel.height + 52, [(f"f{c}", src) for src, c in SLOPES])
    fig.bottom = panel.top + panel.height + 60
    return fig.render()


# This paper's figures, and the three wallet papers', so that paper_figures.py imports one module.
FIGURES = {
    **wallet_every_figures.FIGURES,
    **{
        PAPER / "media" / f"{f.__name__}.svg": f
        for f in (deciles, no_skill, football, fund, neutral_no_skill, calibration)
    },
}
