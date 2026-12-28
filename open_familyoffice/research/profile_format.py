"""Markdown and HTML formatting for a ticker's quantitative profile (#1706)."""

from __future__ import annotations

import functools
import json
from collections import Counter
from collections.abc import Mapping
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import Any

from markupsafe import Markup

from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.research import history_chart, ticker_units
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
from open_familyoffice.schedule import DAILY
from open_familyoffice.units import PUBLISH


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


UNIT_KINDS = ("strategies", "portfolios", "tickers", "datasets")  # the units a report links
RAW = PUBLISH[0]  # "raw": a dataset whose raw values the site may show (#340)
# FRED's own data may be shown, but it also carries ICE's bond indices. ICE's notice on each series
# forbids any reproduction without its written permission (#1716). Their ids start like this.
ICE = "BAML"
VERDICT_ORDER = ("paper trade", "candidate", "rejected", "reference")  # best first


def unit_page(registry: Any, uid: str, here: str) -> str | None:
    """The link to a unit's page from a ticker's page, for a report's links (#2433).

    Args:
        registry: The registry.
        uid: The text in backticks, which may be a unit's id.
        here: The id of the page's own ticker, which gets no link to itself.

    Returns:
        The link to the page of the strategy, portfolio, ticker or dataset with that id, in
        the order of :data:`UNIT_KINDS`. None when no unit has it, or when it is ``here``.
    """
    if uid == here:
        return None
    for kind in UNIT_KINDS:
        if uid in getattr(registry, kind):
            return f"../{kind}/{uid}.html"
    return None


def ticker_verdicts(registry: Any, ticker: Any, folder: Path) -> list[tuple[str, str | None]]:
    """Each strategy that trades or reads a ticker, with its recorded verdict (#2433).

    :func:`ticker_units.touches` says which strategies trade or read it.

    Args:
        registry: The registry.
        ticker: The ticker.
        folder: The folder of the recorded backtests, ``<strategy>.json``.

    Returns:
        (strategy, verdict) in the order of their ids. The verdict is None with no record.
    """
    found = []
    for sid in sorted(registry.strategies):
        unit = registry.strategies[sid]
        if ticker_units.touches(unit, ticker):
            path = folder / f"{sid}.json"
            found.append((sid, _verdict(path, *_stamp(path))))
    return found


def _stamp(path: Path) -> tuple[int, int]:
    """A file's change time and size, so a file that changes is read again (#3353).

    Args:
        path: The file.

    Returns:
        Its ``st_mtime_ns`` and ``st_size``, or (-1, -1) when there is no file.
    """
    try:
        found = path.stat()
    except FileNotFoundError:
        return -1, -1
    return found.st_mtime_ns, found.st_size


@functools.lru_cache(maxsize=4096)
def _verdict(path: Path, mtime: int, size: int) -> str | None:
    """A recorded backtest's verdict, read once for each of the many tickers it touches (#3353).

    Each ticker's page asks for the verdicts of the strategies that trade it. A record holds
    its whole series, so reading it again for each ticker took most of a build's minute.

    Args:
        path: The record, ``<strategy>.json``.
        mtime: Its change time (:func:`_stamp`), only for the cache's key.
        size: Its size, only for the cache's key.

    Returns:
        The verdict, or None with no record or no verdict in it.
    """
    del mtime, size  # they only make the key
    record = json.loads(path.read_bytes()) if path.exists() else {}  # UTF-8 JSON
    return record.get("verdict")


def ticker_extras(
    kind: str,
    unit: Any,
    reports: Mapping[str, Report],
    ctx: BuildContext | None,
    as_of: datetime,
    card: tuple[Any, Path] | None = None,
    rows: Mapping[str, list[Any]] | None = None,
) -> dict[str, Any]:
    """Template context for a ticker's research report and quantitative profile (#1706).

    Args:
        kind: Unit kind.
        unit: The unit being rendered.
        reports: Loaded ticker research reports.
        ctx: Shared profile :class:`BuildContext`, or None when the build has no store.
        as_of: Build reference timestamp.
        card: For the report's summary card and links (#2433): the registry, and the
            folder of the recorded backtests. None gives no verdicts and no links to units.
        rows: The strategies' and the portfolios' index rows, by kind, which the page ranks
            by Sharpe ratio (:func:`ticker_units.on_ticker`, #3121). None gives no tables.

    Returns:
        ``{"report": ..., "profile_html": ..., "span": ..., "verdicts": ...,
        "verdict_counts": ...}`` and :func:`ticker_units.on_ticker`'s tables for tickers, or
        an empty dict for other kinds. ``span`` is
        the profile's first and last bar and its number of bars, or None with no profile.
    """
    if kind != "tickers":
        return {}
    rep = reports.get(unit.id)
    prof = compute(unit, ctx) if ctx is not None else None
    verdicts = ticker_verdicts(card[0], unit, card[1]) if card is not None else []
    units = partial(unit_page, card[0], here=unit.id) if card is not None else None
    figure = None
    if prof is not None and shows_history(card, unit, prof.series_kind):
        figure = history_chart.chart(unit.name, prof.history, prof.series_kind)
    return {
        "report": render(rep, as_of, units, figure) if rep is not None else None,
        "profile_html": render_html(prof) if prof is not None else None,
        "span": (prof.start, prof.end, prof.bars) if prof is not None else None,
        "verdicts": verdicts,
        "verdict_counts": verdict_counts(verdicts),
        **(ticker_units.on_ticker(unit, rows) if rows is not None else {}),
    }


def shows_history(card: tuple[Any, Path] | None, unit: Any, series_kind: str) -> bool:
    """Whether a ticker's page may show the chart of its history (#2433).

    The growth of 1 in total return is a derived result, as the tearsheets' buy-and-hold line
    is. A level is the series' raw values, so the page shows it only when the dataset's
    ``publish`` is ``raw`` (#340). It never shows the level of an index of ICE's (:data:`ICE`).

    Args:
        card: The registry and the backtests' folder, as :func:`ticker_extras` has it, or None.
        unit: The ticker.
        series_kind: ``"returns"`` or ``"changes"``.

    Returns:
        True for ``"returns"``. For ``"changes"``, True when the registry says that the
        dataset of the ticker's daily price publishes raw values, and the series isn't ICE's.
    """
    if series_kind == "returns":
        return True
    if card is None:
        return False
    price = unit.price(DAILY)
    return bool(card[0].datasets[price.dataset].publish == RAW and not price.symbol.startswith(ICE))


def verdict_counts(verdicts: list[tuple[str, str | None]]) -> list[tuple[str | None, int]]:
    """How many strategies have each verdict, best first, for the summary card (#2433).

    Args:
        verdicts: (strategy, verdict) pairs, as :func:`ticker_verdicts` gives them.

    Returns:
        (verdict, count) for each verdict present: "paper trade", "candidate", "rejected",
        then any other verdict by name, then None for no record.

    Examples:
        >>> verdict_counts([("a", "rejected"), ("b", None), ("c", "candidate"), ("d", "rejected")])
        [('candidate', 1), ('rejected', 2), (None, 1)]
    """
    counts = Counter(v for _, v in verdicts)
    known = [v for v in VERDICT_ORDER if v in counts]
    other = sorted(v for v in counts if v is not None and v not in VERDICT_ORDER)
    return [(v, counts[v]) for v in (*known, *other, *([None] if None in counts else []))]
