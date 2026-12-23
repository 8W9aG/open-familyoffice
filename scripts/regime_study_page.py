"""The page of the regime study of #1532: its method, its tables and each variant.

``regime_study.report`` writes it below :data:`regime_study.MARKER`, and keeps the written
findings above it.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from regime_study import (
    ALPHA,
    MARKER,
    MOST_LEVERAGE,
    OUTSIDE_END,
    OUTSIDE_START,
    REGIME_VARIANTS,
    STATES,
    TARGET,
    VARIANTS,
    WINDOW,
)
from regime_study_stats import interval


def _fmt(x: Any, pattern: str = "{:+.2f}") -> str:
    """A number for the page, or a dash.

    Args:
        x: The number, or None.
        pattern: The format.

    Returns:
        The text.
    """
    return pattern.format(x) if isinstance(x, int | float) and math.isfinite(x) else "–"


def _intro() -> list[str]:
    """The page's default text above :data:`MARKER`, for its first run.

    Returns:
        The lines.
    """
    return ["# Regimes for strategies: gate or size by the market's condition (#1532)", ""]


def _method() -> list[str]:
    """How the tables were made.

    Returns:
        The lines.
    """
    return [
        "## How the tables were made", "",
        "Run by `scripts/regime_study.py`, net of costs and before UK tax, on the backtest's "
        "own path. Each variant is a trial of its strategy's family. The Sharpe ratio is over "
        "bills, a year, on the periods that all of a strategy's variants share. These start at the "
        "first regime fit, so A and D are measured on the same span as B, C and E.", "",
        f"The variants, fixed on #1532 before the run: A as it is. B held where "
        f"`regime(markov) <= {STATES}`. C scaled by `calm(markov)`. D with a volatility target "
        f"of {TARGET:.0%} over {WINDOW} bars, up to a gross of {MOST_LEVERAGE:g} where the "
        f"margin allows. E is D scaled by `calm(markov)`. G puts the regime gate in place of a "
        f"gate on an outside series.", "",
        f"A variant beats D when three things are true. Its Sharpe difference from D is above "
        f"0. A moving-block bootstrap of the paired periods gives p < {ALPHA:.4f} (0.05 over "
        f"the 3 variants). The difference is above 0 in more than half the decades. The point "
        f"rule counts any difference above 0. The 90% intervals across strategies resample "
        f"strategies.",
        "",
    ]  # fmt: skip


def _across(ok: Sequence[Mapping[str, Any]]) -> list[str]:
    """The table of each difference across strategies, with the warm-up row.

    Args:
        ok: The rows with a comparison.

    Returns:
        The lines.
    """
    lines = ["## Across strategies", "",
             "| Difference | Strategies | Mean | 90% interval | Median | Wins | p < "
             f"{ALPHA:.4f} | Mean without the first year |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]  # fmt: skip
    for k in ("B-D", "C-D", "E-D", "G-D", "G-A"):
        have = [r for r in ok if math.isfinite(r.get(k, math.nan))]
        if not have:
            continue
        vals = [r[k] for r in have]
        warm = [r[f"{k} warm"] for r in have if math.isfinite(r.get(f"{k} warm", math.nan))]
        lo, hi = interval(vals)
        tested = sum(v > 0 and r[f"{k} p"] < ALPHA for v, r in zip(vals, have, strict=True))
        lines.append(f"| {k} | {len(vals)} | {_fmt(statistics.fmean(vals))} | "
                     f"{_fmt(lo)} to {_fmt(hi)} | {_fmt(statistics.median(vals))} | "
                     f"{sum(v > 0 for v in vals)} of {len(vals)} | "
                     f"{tested} | "
                     f"{_fmt(statistics.fmean(warm) if warm else None)} |")  # fmt: skip
    return [*lines, ""]


def _decades(ok: Sequence[Mapping[str, Any]]) -> list[str]:
    """The mean of each regime difference from D in each decade.

    Args:
        ok: The rows with a comparison.

    Returns:
        The lines.
    """
    lines = ["## By decade", "", "| Difference | Decade | Strategies | Mean | Wins |",
             "| --- | --- | --- | --- | --- |"]  # fmt: skip
    for k in (f"{v}-D" for v in REGIME_VARIANTS):
        by: dict[str, list[float]] = {}
        for r in ok:
            for dec, v in r.get(f"{k} by decade", {}).items():
                by.setdefault(dec, []).append(v)
        for dec, vals in sorted(by.items()):
            lines.append(f"| {k} | {dec} | {len(vals)} | {_fmt(statistics.fmean(vals))} | "
                         f"{sum(v > 0 for v in vals)} of {len(vals)} |")  # fmt: skip
    return [*lines, ""]


def _strategies(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """Each strategy's Sharpe ratios, its p-values against D and its decision.

    Args:
        rows: Each strategy's row.

    Returns:
        The lines.
    """
    lines = ["## Each strategy", "",
             "Each cell is the Sharpe ratio. Under B, C and E, p is the paired test against D. "
             "A dash is a variant with no run (named in the results file).", "",
             "| Strategy | Span | A | B | C | D | E | G | Decision | Point rule |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]  # fmt: skip
    for r in rows:
        if "error" in r:
            lines.append(f"| `{r['strategy']}` | {r['error']} | | | | | | | | |")
            continue
        v = r["variants"]
        cells = [_fmt(v[k]["sharpe"]) if k in v else "–" for k in VARIANTS]
        for i, k in enumerate(VARIANTS):
            if k in REGIME_VARIANTS and k in v:
                cells[i] += f" (p {_fmt(r.get(f'{k}-D p'), '{:.3f}')})"
        span = f"{r['start'][:4]}–{r['end'][:4]}"
        ends = f"{r['decision']} | {r['point decision']}"
        lines.append(f"| `{r['strategy']}` | {span} | " + " | ".join(cells) + f" | {ends} |")
    return [*lines, ""]


def _details(rows: Sequence[Mapping[str, Any]]) -> list[str]:
    """Each variant's verdict, largest loss, turnover, mean gross and DSR, from its record.

    Args:
        rows: Each strategy's row.

    Returns:
        The lines.
    """
    lines = ["## Each variant", "",
             "| Strategy | Variant | Verdict | Sharpe | Largest loss | Turnover | Mean gross | "
             "DSR |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]  # fmt: skip
    for r in rows:
        for k, v in r.get("variants", {}).items():
            cells = [v["verdict"], _fmt(v["sharpe"]), _fmt(v["drawdown"], "{:.1%}"),
                     _fmt(v["turnover"], "{:.3g}"), _fmt(v["gross"], "{:.2f}"),
                     _fmt(v["dsr"], "{:.3f}")]  # fmt: skip
            lines.append(f"| `{r['strategy']}` | {k} | " + " | ".join(map(str, cells)) + " |")
    return [*lines]


def page(rows: Sequence[Mapping[str, Any]], kept: str = "") -> str:
    """The analysis page: the kept text, then the generated tables.

    Args:
        rows: Each strategy's row from :func:`compare`, with its decision.
        kept: The page's text above :data:`MARKER`, or "" for the default.

    Returns:
        The Markdown.
    """
    ok = [r for r in rows if "error" not in r]
    head = kept.rstrip("\n").split("\n") if kept else _intro()
    body = [*_method(), *_across(ok), *_decades(ok), *_strategies(rows), *_details(rows)]
    return "\n".join([*head, "", MARKER, "", *body]) + "\n"


def _lower(lines: Sequence[str]) -> list[str]:
    """The lines, with each ``##`` heading one level lower.

    Args:
        lines: The lines.

    Returns:
        The lines.
    """
    return [f"#{line}" if line.startswith("## ") else line for line in lines]


def _conditions(splits: Sequence[Mapping[str, Any]]) -> list[str]:
    """Each strategy's recorded returns in each condition (``regime_conditions.split``).

    Args:
        splits: Each strategy's split (``regime_conditions.by_condition``).

    Returns:
        The lines.
    """
    lines = ["### By condition, for a strategy with code and no rule", "",
             "Condition 0 is the calmest. A day takes the condition of the factor rows visible "
             "at its start. A day held has a return that differs from the bill rate. The share "
             "is of the strategy's total excess return over bills. A dash is a condition with "
             "no day.", "",
             "| Strategy | Span | Condition | Days | Days held | Mean excess a day | Sharpe | "
             "Share of excess |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]  # fmt: skip
    for s in splits:
        span = f"{s['start'][:10]} to {s['end'][:10]}"
        for c in s["conditions"]:
            name = "none" if c["condition"] is None else str(c["condition"])
            cells = [name, str(c["periods"]), str(c["held"]),
                     _fmt(c["mean excess"], "{:+.4%}"), _fmt(c["sharpe"]),
                     _fmt(c["share"], "{:.0%}")]  # fmt: skip
            lines.append(f"| `{s['strategy']}` | {span} | " + " | ".join(cells) + " |")
    return [*lines, ""]


def outside(rows: Sequence[Mapping[str, Any]], splits: Sequence[Mapping[str, Any]]) -> str:
    """The section on the strategies outside the study's set (#2345), between its markers.

    Args:
        rows: Each run strategy's row from :func:`regime_study.compare`, with its decision.
        splits: Each split strategy's returns by condition.

    Returns:
        The Markdown, from :data:`OUTSIDE_START` to :data:`OUTSIDE_END`.
    """
    ok = [r for r in rows if "error" not in r]
    body = [
        "## Strategies outside the study's set (#2345)", "",
        "These strategies ran later, with the same variants, settings and test as the set "
        "above. They are not in the tables of the 49 strategies, whose sample was fixed before "
        "the run.", "",
        *_lower(_decades(ok)), *_lower(_strategies(rows)), *_lower(_details(rows)), "",
        *_conditions(splits),
    ]  # fmt: skip
    return "\n".join([OUTSIDE_START, "", *body, OUTSIDE_END]) + "\n"
