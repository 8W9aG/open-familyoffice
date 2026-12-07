"""Markdown and HTML formatting for a ticker's quantitative profile (#1706)."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import Any

from markupsafe import Markup

from open_familyoffice.evaluation import Estimate
from open_familyoffice.research.profile import compute
from open_familyoffice.research.profile_types import (
    Autocorr,
    BenchmarkStat,
    BucketStat,
    BuildContext,
    ConditionStat,
    GraphEdgeStat,
    Profile,
)
from open_familyoffice.research.reports import Report, render, render_markdown


def _pct(value: float | None, digits: int = 2) -> str:
    """Format a decimal fraction as a percentage string, or an em-dash if None.

    Args:
        value: Fraction such as ``0.1234``.
        digits: Decimal places.

    Returns:
        Formatted string such as ``12.34%`` or ``—``.
    """
    return "—" if value is None else f"{value * 100:.{digits}f}%"


def _num(value: float | None, digits: int = 3) -> str:
    """Format a plain float to ``digits`` decimal places, or an em-dash if None.

    Args:
        value: Float or None.
        digits: Decimal places.

    Returns:
        Formatted number or ``—``.
    """
    return "—" if value is None else f"{value:.{digits}f}"


def _est(est: Estimate | None, digits: int = 2) -> str:
    """Format an :class:`Estimate` as ``value ± se``, or ``—`` if None.

    Args:
        est: The estimate.
        digits: Decimal places.

    Returns:
        Formatted string.
    """
    if est is None:
        return "—"
    if est.se is None:
        return f"{est.value:.{digits}f}"
    return f"{est.value:.{digits}f} ± {est.se:.{digits}f}"


def _unit_val(value: float | None, is_return: bool, digits: int = 3) -> str:
    """Format a period move as percentage (returns) or raw units (level changes).

    Args:
        value: Value to format.
        is_return: True for percentage returns, False for level changes.
        digits: Decimal places.

    Returns:
        Formatted string.
    """
    return _pct(value, digits) if is_return else _num(value, digits)


def _overview_lines(p: Profile) -> list[str]:
    """Render the history, performance, drawdown and distribution bullets.

    Args:
        p: The ticker profile.

    Returns:
        Markdown lines.
    """
    is_ret = p.series_kind == "returns"
    g = p.gaps
    gap_note = (
        f"median spacing {g.median_days:.1f}d, {g.gap_count} gap(s) > "
        f"{g.threshold_days:.0f}d (longest {g.max_gap_days:.0f}d, "
        f"{g.max_gap_start} to {g.max_gap_end})"
        if g.median_days is not None and g.max_gap_days is not None
        else "single bar"
    )
    lines = [
        f"### Profile numbers: `{p.ticker}`",
        "",
        f"- **History:** {p.start} to {p.end} ({p.bars} bars, {p.periods} {p.series_kind}; "
        f"{gap_note}).",
    ]
    # Returns format as percentages with DTB3 Sharpe. Untradable series report raw level changes.
    if is_ret:
        bill_note = "over DTB3" if p.used_bills else "raw (DTB3 absent)"
        lines.append(
            f"- **Return and risk:** annual return {_pct(p.annual_return)}, "
            f"annual volatility {_pct(p.annual_volatility)}, "
            f"Sharpe ({bill_note}) {_est(p.sharpe_over_bills)}."
        )
    else:
        lines.append(
            f"- **Changes:** mean change {_num(p.mean_period, 4)}, "
            f"period std {_num(p.annual_volatility, 4)} (untradable series)."
        )
    if p.drawdown is not None:
        d = p.drawdown
        loss = _pct(d.max_loss) if is_ret else _num(d.max_loss, 4)
        rec = f"recovered in {d.recovery_days}d" if d.recovery_days is not None else "unrecovered"
        lines.append(f"- **Largest loss:** {loss} ({d.peak_date} to {d.trough_date}, {rec}).")
    lines.append(
        f"- **Distribution:** skew {_num(p.skew, 2)}, kurtosis {_num(p.kurtosis, 2)} (normal = 3), "
        f"Hill tail α lower {_est(p.tail_lower)}, upper {_est(p.tail_upper)}."
    )
    return lines


def _autocorr_lines(rows: tuple[Autocorr, ...]) -> list[str]:
    """Render the autocorrelation table.

    Args:
        rows: Autocorrelation rows.

    Returns:
        Markdown lines.
    """
    if not rows:
        return []
    lines = [
        "",
        "#### Autocorrelation",
        "",
        f"Bartlett IID SE: {rows[0].se:.3f}.",
        "",
        "| Lag | Raw | Absolute |",
        "| ---: | ---: | ---: |",
    ]
    for r in rows:
        lines.append(f"| {r.lag} | {_num(r.returns, 3)} | {_num(r.absolute, 3)} |")
    return lines


def _bucket_table(title: str, rows: tuple[BucketStat, ...], is_ret: bool) -> list[str]:
    """Render a day-of-week or month-of-year mean table.

    Args:
        title: Subsection heading.
        rows: Calendar bucket rows.
        is_ret: True for percentage returns, False for level changes.

    Returns:
        Markdown lines.
    """
    if not rows:
        return []
    lines = [
        "",
        f"#### {title}",
        "",
        "| Period | n | Mean | SE |",
        "| --- | ---: | ---: | ---: |",
    ]
    for b in rows:
        lines.append(
            f"| {b.label} | {b.count} | {_unit_val(b.mean, is_ret)} | {_unit_val(b.se, is_ret)} |"
        )
    return lines


def _condition_lines(rows: tuple[ConditionStat, ...], is_ret: bool) -> list[str]:
    """Render the market-condition table.

    Args:
        rows: Market-condition rows.
        is_ret: True for percentage returns, False for level changes.

    Returns:
        Markdown lines.
    """
    lines = ["", "#### Market conditions (VIXCLS, T10Y2Y)", ""]
    if not rows:
        return [*lines, "No market-condition data in this store."]
    lines += [
        "| Condition | Share | n | Mean | SE | Period std |",
        "| ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for c in rows:
        lines.append(
            f"| {c.condition} | {_pct(c.share, 1)} | {c.count} | "
            f"{_unit_val(c.mean, is_ret)} | {_unit_val(c.se, is_ret)} | "
            f"{_unit_val(c.volatility, is_ret)} |"
        )
    return lines


def _benchmark_lines(rows: tuple[BenchmarkStat, ...]) -> list[str]:
    """Render the cross-asset correlation and beta table.

    Args:
        rows: Benchmark rows.

    Returns:
        Markdown lines.
    """
    lines = ["", "#### Correlations and betas", ""]
    if not rows:
        return [*lines, "No benchmark data in this store."]
    lines += [
        "| Benchmark | n | Corr | Beta (NW) |",
        "| --- | ---: | ---: | ---: |",
    ]
    for b in rows:
        lines.append(f"| {b.ticker} | {b.periods} | {b.correlation:.3f} | {_est(b.beta)} |")
    return lines


def _edge_lines(rows: tuple[GraphEdgeStat, ...]) -> list[str]:
    """Render the dependency-graph edges section.

    Args:
        rows: Dependency-graph edges.

    Returns:
        Markdown lines.
    """
    lines = ["", "#### Dependency graph edges", ""]
    if not rows:
        return [*lines, "No usable edge in the latest build."]
    for e in rows:
        verb = "Helps predict" if e.direction == "out" else "Helped to predict by"
        sign = "+" if e.sign > 0 else "−"
        lines.append(
            f"- {verb} `{e.other}`: {e.method}, lag {e.lag}, sign {sign}, "
            f"q {e.q:.2g}, {e.frequency}"
        )
    return lines


def markdown(p: Profile) -> str:
    """Format a :class:`Profile` as a self-contained Markdown block.

    Args:
        p: The computed profile.

    Returns:
        Markdown text ending with a newline.
    """
    is_ret = p.series_kind == "returns"
    lines = [
        *_overview_lines(p),
        *_autocorr_lines(p.autocorr),
        *_bucket_table("Day of week", p.by_weekday, is_ret),
        *_bucket_table("Month of year", p.by_month, is_ret),
        *_condition_lines(p.conditions, is_ret),
        *_benchmark_lines(p.benchmarks),
        *_edge_lines(p.edges),
    ]
    return "\n".join(lines) + "\n"


def render_html(p: Profile) -> Markup:
    """Render a :class:`Profile` as safe HTML for a ticker's site page.

    Args:
        p: The computed profile.

    Returns:
        Escaped HTML as :class:`~markupsafe.Markup`.
    """
    return render_markdown(markdown(p))


def ticker_extras(
    kind: str,
    unit: Any,
    reports: Mapping[str, Report],
    ctx: BuildContext | None,
    as_of: datetime,
) -> dict[str, Any]:
    """Template context for a ticker's research report and quantitative profile (#1706).

    Args:
        kind: Unit kind.
        unit: The unit being rendered.
        reports: Loaded ticker research reports.
        ctx: Shared profile :class:`BuildContext`, or None when the build has no store.
        as_of: Build reference timestamp.

    Returns:
        ``{"report": ..., "profile_html": ...}`` for tickers, or empty dict for other kinds.
    """
    if kind != "tickers":
        return {}
    rep = reports.get(unit.id)
    prof = compute(unit, ctx) if ctx is not None else None
    return {
        "report": render(rep, as_of) if rep is not None else None,
        "profile_html": render_html(prof) if prof is not None else None,
    }
