"""A portfolio's members on its tearsheet: their colours, the legend's rows and their table (#1351).

The equity chart (:func:`tearsheet.equity`) draws each strategy of a portfolio alone,
on the portfolio's times. The table under the chart gives each strategy's numbers, then the
portfolio's. A reader then sees which strategy carried the portfolio. The reader also sees
whether the mix beats its best member.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from markupsafe import Markup

from open_familyoffice.costs import cash
from open_familyoffice.evaluation.exposure_benchmark import NULL_P, NULL_PCT
from open_familyoffice.evaluation.in_market import (
    IN_BENCH_RETURN,
    IN_BENCH_SHARPE,
    IN_EXCESS,
    IN_PERIODS,
    IN_PSR,
    IN_RETURN,
    IN_SHARPE,
    IN_SHARPE_DIFF,
    POOL_CHECK,
    SECTION,
)
from open_familyoffice.evaluation.stats.metrics import annual, max_drawdown
from open_familyoffice.site.labels import periods_a_year

# The members' line colours, light then dark: slots 2 to 7 of the dataviz skill's reference
# categorical order. The skill validates that order on adjacent pairs in both modes. Slot 1,
# blue, is the portfolio's own line (``c1``), so no member takes it (#1351).
MEMBER_COLOURS = (
    ("#f47230", "#e76624"),  # orange
    ("#00b894", "#00a888"),  # aqua
    ("#f2a600", "#d28e05"),  # yellow
    ("#ee7fac", "#e24d8b"),  # magenta
    ("#008a17", "#0aac23"),  # green
    ("#6a4ce2", "#9887ef"),  # violet
)
VARIES = "varies"  # the weight's text when the portfolio's rule sets it again at each rebalance
GREY = "swash"  # the line class of a member drawn without a colour of its own
# Each member's colour as CSS classes: "sm<n>" for a line and "fm<n>" for a dot or swatch.
MEMBER_CSS = "".join(
    [
        ":root{" + "".join(f"--m{i}:{light};" for i, (light, _) in enumerate(MEMBER_COLOURS)) + "}",
        "@media (prefers-color-scheme: dark){:root{"
        + "".join(f"--m{i}:{dark};" for i, (_, dark) in enumerate(MEMBER_COLOURS))
        + "}}",
        *(
            f".sm{i}{{stroke:var(--m{i})}}.fm{i}{{fill:var(--m{i})}}"
            for i in range(len(MEMBER_COLOURS))
        ),
        ".member{stroke-width:1.25}.strong{stroke-width:2.5}",
    ]
)


@dataclass(frozen=True)
class Member:
    """One row of a portfolio's member table (#1351): a strategy, or the portfolio itself.

    Attributes:
        id: The strategy's id, or None for the portfolio's own row.
        colour: The line's CSS class (``sm<n>``, :data:`GREY`), or ``sc1`` for the portfolio.
        weight: The weight, as text: the mean over the run when the portfolio's rule sets
            it again at each rebalance, or :data:`VARIES` when the record has no mean (#1519).
        a_year: The compounded return a year, as text.
        sharpe: The Sharpe ratio a year, over the bills when the record has them, as text.
        drawdown: The maximum drawdown, as text.
        correlation: The mean correlation with the other members, as text.
        contribution: Its share of the portfolio's mean return a year, with the weight in
            force in each period, as text, or "—" when the weight varies and the record
            keeps no share. For the portfolio, its own mean return a year, which the
            members' contributions add up to, close to.
    """

    id: str | None
    colour: str
    weight: str
    a_year: str
    sharpe: str
    drawdown: str
    correlation: str
    contribution: str

    @property
    def swatch(self) -> str:
        """The fill class of the row's swatch: ``fm<n>``, ``fwash`` or ``fc1``."""
        return "f" + self.colour[1:]


@dataclass(frozen=True)
class Members:
    """A portfolio's member table (#1351).

    Attributes:
        rows: One row for each strategy in the portfolio's order, then the portfolio's.
        mean: True when the portfolio's rule sets the weights again at each rebalance, so
            each weight shown is its mean over the run (#1519).
    """

    rows: tuple[Member, ...]
    mean: bool = False

    @property
    def varies(self) -> bool:
        """True when a weight changes over the run and the record keeps no mean of it."""
        return any(m.weight == VARIES for m in self.rows)

    @property
    def css(self) -> Markup:
        """The rules that give each swatch its colour, in light and dark modes."""
        return Markup(f"<style>{MEMBER_CSS}</style>")  # noqa: S704 (constant rules, no input)


def colours(ends: Mapping[str, float]) -> dict[str, str]:
    """Each member's line class: its own colour, or grey when the portfolio has too many.

    A colour follows the strategy, in the portfolio's order, so a rerun doesn't repaint
    it. With more members than :data:`MEMBER_COLOURS`, a reader can't tell the lines apart.
    So only the best and the worst by end wealth keep a colour, and the rest are grey.

    Args:
        ends: Each member's end wealth, the growth of 1, in the portfolio's order.

    Returns:
        Each member's line class, by its id.
    """
    if len(ends) <= len(MEMBER_COLOURS):
        return {sid: f"sm{i}" for i, sid in enumerate(ends)}
    best, worst = max(ends, key=ends.__getitem__), min(ends, key=ends.__getitem__)
    return {sid: "sm0" if sid == best else "sm1" if sid == worst else GREY for sid in ends}


def legend_rows(
    entries: Sequence[tuple[str, str]], width: float = 720
) -> list[list[tuple[str, str]]]:
    """The legend's entries in rows that fit the figure's width, as ``Figure.legend`` spaces them.

    Args:
        entries: Each dot's class and its label, in order.
        width: The room for one row, in pixels.

    Returns:
        The rows, each a list of entries, at least one entry in each.
    """
    rows: list[list[tuple[str, str]]] = [[]]
    used = 0.0
    for cls, label in entries:
        size = 26 + 6.6 * len(label)  # Figure.legend's step for one entry
        if rows[-1] and used + size > width:
            rows.append([])
            used = 0.0
        rows[-1].append((cls, label))
        used += size
    return rows


def _member(sid: str | None, colour: str, weight: float | None, returns: Sequence[float],
            bills: Sequence[float], per_year: float, others: Sequence[Sequence[float]],
            contribution: float | None) -> Member:  # fmt: skip
    """One row of the member table, from one series' returns.

    Args:
        sid: The strategy's id, or None for the portfolio.
        colour: The row's line class.
        weight: Its weight in the portfolio, or None when the weight varies.
        returns: Its returns.
        bills: Each period's bill return, or none.
        per_year: The periods a year.
        others: The other members' returns, for the mean correlation, or none.
        contribution: Its contribution to the portfolio's return a year, or None.

    Returns:
        The row, as text. A series with no spread has no Sharpe ratio and no correlation.
    """
    growth = math.prod(1 + r for r in returns)
    a_year = growth ** (per_year / len(returns)) - 1 if growth > 0 else -1.0
    flat = max(returns) == min(returns)
    scale = annual(cash.excess(returns, bills), per_year)  # Lo's η(q) (#2745)
    ratio = "—" if flat else f"{cash.excess_sharpe(returns, bills).value * scale:.2f}"
    spread = [o for o in others if max(o) != min(o)]
    together = "—" if flat or not spread else (
        f"{statistics.fmean(statistics.correlation(returns, o) for o in spread):.2f}")  # fmt: skip
    return Member(sid, colour, VARIES if weight is None else f"{weight:.1%}", f"{a_year:.1%}",
                  ratio, f"{max_drawdown(returns):.1%}", together,
                  "—" if contribution is None else f"{contribution:.1%}")  # fmt: skip


def table(times: Sequence[str], returns: Sequence[float], bills: Sequence[float],
          members: Mapping[str, Sequence[float]], weights: Mapping[str, float | None],
          means: Mapping[str, float] | None = None,
          shares: Mapping[str, float] | None = None) -> Members | None:  # fmt: skip
    """A portfolio's member table: each strategy alone, then the portfolio (#1351).

    A reader sees which strategy carried the portfolio, and whether the mix beats its best
    member. A contribution is the member's share of the mean return a period, a year. It
    is the record's share when the record keeps one (``portfolios.contributions``). Else it
    is the fixed weight times the member's mean return. The portfolio's is its own mean
    return a year, which the contributions add up to, close to: costs and netting differ.

    Args:
        times: Each period's end, as ISO 8601.
        returns: The portfolio's returns.
        bills: Each period's bill return, or none.
        members: Each strategy's returns alone, on the same periods, in the portfolio's order.
        weights: Each strategy's weight, by its id. None is a weight that the portfolio's
            rule sets again at each rebalance.
        means: Each strategy's mean weight over the run, from the record, by its id (#1519).
            The row of a weight that is None shows it. A record before #1519 has none,
            and the row shows :data:`VARIES`.
        shares: Each strategy's contribution to the mean return a period, from the record,
            by its id (#1519). Without it, a weight that is None gives no contribution.

    Returns:
        The table, or None with no members, with a span too short to give a year, or when
        the record's members aren't the portfolio's strategies now: a record from before
        a change of holdings, which the page marks as out of date.
    """
    per_year = periods_a_year(len(times), times[0], times[-1])
    if not members or per_year is None or set(members) != set(weights):
        return None
    means, shares = means or {}, shares or {}
    lines = colours({sid: math.prod(1 + r for r in rs) for sid, rs in members.items()})
    rows = []
    for sid, rs in members.items():
        w = weights[sid]
        if sid in shares:
            part: float | None = shares[sid] * per_year
        else:
            part = None if w is None else w * statistics.fmean(rs) * per_year
        others = [o for k, o in members.items() if k != sid]
        shown = means.get(sid) if w is None else w
        rows.append(_member(sid, lines[sid], shown, rs, bills, per_year, others, part))
    rows.append(_member(None, "sc1", 1.0, returns, bills, per_year, (),
                        statistics.fmean(returns) * per_year))  # fmt: skip
    return Members(tuple(rows), mean=any(weights[sid] is None for sid in members))


def _pair(metrics: Mapping[str, Any], name: str) -> list[float | None] | None:
    """Read one metric as ``[value, se]`` rounded to 6 significant figures, or None if absent.

    Args:
        metrics: Mapping of metric names to ``Estimate`` objects or ``{"value", "se"}`` dicts.
        name: Metric name to read.

    Returns:
        ``[value, se]`` or None when ``name`` is absent.
    """
    if name not in metrics:
        return None
    found = metrics[name]
    val, se = (
        (found["value"], found.get("se")) if isinstance(found, Mapping) else (found.value, found.se)
    )
    return [float(f"{float(val):.6g}"), None if se is None else float(f"{float(se):.6g}")]


def in_market_recorded(metrics: Mapping[str, Any], checks: Sequence[Any] = ()) -> dict[str, Any]:
    """In-market figures, null stats, and pool-candidate verdict for backtest JSON (#1535).

    Args:
        metrics: Evaluation metrics mapping.
        checks: Evaluation checks (``Check`` objects or dicts).

    Returns:
        Compact dict preserving standard errors, or empty when no in-market data exist.
    """
    periods_pair = _pair(metrics, IN_PERIODS)
    if periods_pair is None:
        return {}
    # Extract paired in-market estimates with their standard errors and the pool-candidate check.
    out: dict[str, Any] = {"periods": int(periods_pair[0] or 0)}
    for key, name in (
        ("return", IN_RETURN),
        ("benchmark_return", IN_BENCH_RETURN),
        ("excess", IN_EXCESS),
        ("sharpe", IN_SHARPE),
        ("benchmark_sharpe", IN_BENCH_SHARPE),
        ("sharpe_diff", IN_SHARPE_DIFF),
    ):
        if (val := _pair(metrics, name)) is not None:
            out[key] = val
    for key, name in (("psr", IN_PSR), ("null_percentile", NULL_PCT), ("null_p_value", NULL_P)):
        if (val := _pair(metrics, name)) is not None:
            out[key] = val[0]
    for c in checks:
        cname = c["name"] if isinstance(c, Mapping) else c.name
        if cname == POOL_CHECK:
            passed = bool(c["passed"] if isinstance(c, Mapping) else c.passed)
            reason = str(c["reason"] if isinstance(c, Mapping) else c.reason)
            out["pool_candidate"] = {"passed": passed, "reason": reason}
            break
    return out


def in_market_kept(metrics: Mapping[str, Any], checks: Sequence[Any] = ()) -> dict[str, Any]:
    """The in-market section under :data:`SECTION`, or empty when absent (#1535).

    Args:
        metrics: Evaluation metrics as dicts or ``Estimate`` objects.
        checks: Evaluation checks.

    Returns:
        ``{"in_market": ...}`` or empty dict.
    """
    data = in_market_recorded(metrics, checks)
    return {SECTION: data} if data else {}


def in_market_of(record: Any, saved: Any) -> dict[str, Any]:
    """Read the in-market summary from the record that counts (#1535).

    Args:
        record: The store's latest ``Evaluation``, or None.
        saved: The repo's ``Recorded`` backtest, or None.

    Returns:
        In-market summary dict, or empty dict when neither record carries it.
    """
    if record is not None:
        return in_market_recorded(record.metrics, record.checks)
    return dict(saved.record.get(SECTION, {})) if saved is not None else {}


def _fmt_pair(pair: Sequence[float | None] | None, form: str) -> str:
    """Format a ``[value, se]`` pair, or an em dash when absent.

    Args:
        pair: ``[value, se]`` sequence, or None.
        form: Python format specifier for the value.

    Returns:
        Formatted string such as ``"+0.25% ± 0.08%"`` or ``"—"``.
    """
    if pair is None or pair[0] is None:
        return "—"
    shown = form.format(pair[0])
    if pair[1] is None:
        return shown
    return f"{shown} ± {form.replace(':+', ':').format(pair[1])}"


def in_market_view(data: Mapping[str, Any], against: str = "Buy and hold") -> dict[str, Any] | None:
    """Format the in-market section for a strategy's or portfolio's page (#1535).

    Always pairs the in-market Sharpe ratio with its standard error and the number of
    in-market periods so low-sample estimates are not overstated.

    Args:
        data: In-market summary dict from :func:`in_market_of` or :func:`in_market_recorded`.
        against: Display name of the benchmark.

    Returns:
        Template context dict with ``periods``, ``against``, ``rows``, ``null``, ``psr``,
        ``pool_candidate``, and ``line``. Returns None when ``data`` is empty.
    """
    if not data or not data.get("periods"):
        return None
    n = int(data["periods"])
    # Always pair in-market figures with standard errors and period counts.
    rows = [
        {"label": "Return over bills (a period)",
         "strategy": _fmt_pair(data.get("return"), "{:+.3%}"),
         "benchmark": _fmt_pair(data.get("benchmark_return"), "{:+.3%}"),
         "diff": _fmt_pair(data.get("excess"), "{:+.3%}")},
        {"label": f"Sharpe ratio over bills (n = {n:,})",
         "strategy": _fmt_pair(data.get("sharpe"), "{:+.2f}"),
         "benchmark": _fmt_pair(data.get("benchmark_sharpe"), "{:+.2f}"),
         "diff": _fmt_pair(data.get("sharpe_diff"), "{:+.2f}")},
    ]  # fmt: skip
    null_info = (
        {"percentile": f"{float(data['null_percentile']):.1%}",
         "p_value": f"{float(data['null_p_value']):.3f}"}
        if "null_percentile" in data and "null_p_value" in data else None
    )  # fmt: skip
    parts = [f"In the market on {n:,} period(s)."]
    if null_info is not None:
        parts.append(f"Exposure-matched null: {null_info['percentile']} percentile "
                     f"(p = {null_info['p_value']}).")  # fmt: skip
    pool = data.get("pool_candidate")
    if isinstance(pool, Mapping):
        parts.append("Pool candidate." if pool.get("passed") else "Not a pool candidate.")
    return {
        "periods": f"{n:,}", "against": against, "rows": rows, "null": null_info,
        "psr": f"{float(data['psr']):.3f}" if "psr" in data else None,
        "pool_candidate": dict(pool) if isinstance(pool, Mapping) else None,
        "line": " ".join(parts),
    }  # fmt: skip


def in_market(record: Any, saved: Any, against: str) -> dict[str, Any] | None:
    """Give the in-market section of a strategy's or portfolio's page (#1535).

    Args:
        record: The store's latest ``Evaluation``, or None.
        saved: The repo's ``Recorded`` backtest, or None.
        against: The display name of the benchmark.

    Returns:
        :func:`in_market_view` of :func:`in_market_of`, or None when no record has the section.
    """
    return in_market_view(in_market_of(record, saved), against)


LONG = 120  # a reason longer than this many characters sits behind a summary


@dataclass(frozen=True)
class Shown:
    """One check as the page shows it."""

    name: str
    passed: bool
    reason: str  # with a capital, and without the warning's words
    issue: str | None  # the issue of a warning, such as "#231"

    @property
    def long(self) -> bool:
        """Whether the reason is long enough to sit behind a summary."""
        return len(self.reason) > LONG

    @property
    def short(self) -> str:
        """The reason's first :data:`LONG` characters, cut at a word, for the summary."""
        return self.reason[:LONG].rsplit(" ", 1)[0] + " …"


@dataclass(frozen=True)
class WarningGroup:
    """Repeated warnings of one check name, collapsed behind a summary (#3117)."""

    name: str
    items: tuple[Shown, ...]
    issue: str | None

    @property
    def count(self) -> int:
        """Total number of items in this group."""
        return len(self.items)

    @property
    def flagged(self) -> int:
        """Number of items that did not pass."""
        return sum(not item.passed for item in self.items)

    @property
    def clear(self) -> int:
        """Number of items that passed."""
        return self.count - self.flagged

    @property
    def passed(self) -> bool:
        """Whether every item in this group passed."""
        return self.flagged == 0

    @property
    def summary(self) -> str:
        """Count of warnings and clear checks in this group."""
        if self.clear == 0:
            return f"{self.flagged:,} warnings"
        if self.flagged == 0:
            return f"{self.clear:,} clear"
        noun = "warning" if self.flagged == 1 else "warnings"
        return f"{self.flagged:,} {noun}, {self.clear:,} clear ({self.count:,} total)"


def group_warnings(warnings: Sequence[Shown]) -> tuple[list[Shown], list[WarningGroup]]:
    """Split warnings into unique rows and collapsible groups (#3117).

    Args:
        warnings: Warning checks in the record's order.

    Returns:
        Unique warnings that appear once, then one :class:`WarningGroup` for each
        repeated check name in order of first appearance.
    """
    buckets: dict[str, list[Shown]] = {}
    for item in warnings:
        buckets.setdefault(item.name, []).append(item)
    unique: list[Shown] = []
    groups: list[WarningGroup] = []
    for name, items in buckets.items():
        if len(items) == 1:
            unique.append(items[0])
            continue
        issues = {item.issue for item in items}
        shared = next(iter(issues)) if len(issues) == 1 else None
        groups.append(WarningGroup(name, tuple(items), shared))
    return unique, groups
