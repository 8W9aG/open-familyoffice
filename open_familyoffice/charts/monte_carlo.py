"""Monte Carlo wealth fan chart, max-drawdown histogram, and disk cache (#1350).

Draws the two static SVG charts for the tearsheet using labinacan's figure helpers.
Shares the x-axis time ticks of :mod:`open_familyoffice.charts.time_axis`.
Caches results on disk by SHA-256 of both return series so rebuilds stay fast.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
from labinacan.figures.svg import Figure, Panel
from markupsafe import Markup

from open_familyoffice.charts.time_axis import LABEL_OFFSET, draw_time_axis, span_prefix
from open_familyoffice.evaluation.stats.bootstrap import REPS, RUIN, MonteCarlo, monte_carlo
from open_familyoffice.site.labels import label, text
from open_familyoffice.site.tearsheet import MIN_RETURNS

CACHE_VERSION = 1  # bump when bootstrap output schema or block rule changes
FAN_CSS = (
    ".thin{stroke-width:1.25}.dashed{stroke-dasharray:5 3}.fband{fill:var(--c1);fill-opacity:.28}"
)
HIST_CSS = ".fbar{fill:var(--c2);fill-opacity:.38}.dashed{stroke-dasharray:5 3}"
HIST_TICKS = 5  # x-axis tick marks on the max-drawdown histogram
LOG_FLOOR = 1e-12  # minimum wealth before log10, matching tearsheet.equity
_ACTIVE_CACHE: list[Path | None] = [None]  # active disk cache for site builds (#1350)


@dataclass(frozen=True)
class Stat:
    """One summary tile under the Monte Carlo charts.

    Attributes:
        label: Metric label from :mod:`open_familyoffice.site.labels`.
        value: Formatted primary number.
        note: Secondary range and simulation metadata (paths, block length, seed).
    """

    label: str
    value: str
    note: str


@dataclass(frozen=True)
class MonteCarloView:
    """Everything the tearsheet template renders for the Monte Carlo section (#1350).

    Attributes:
        fan: Static SVG fan chart of bootstrapped wealth paths.
        histogram: Static SVG histogram of resampled maximum drawdowns.
        tiles: Summary numbers, each carrying paths, block length, and seed.
        reps: Number of resampled paths.
        block: Circular block length chosen by Politis and White's rule.
        seed: Random seed used to draw the paths.
    """

    fan: Markup
    histogram: Markup
    tiles: tuple[Stat, ...]
    reps: int
    block: int
    seed: int


FOLDER = "monte-carlo"  # the project cache folder's subfolder of the bands


def default_cache() -> Path:
    """Return the persistent Monte Carlo cache folder inside the project cache directory.

    Returns:
        ``$XDG_CACHE_HOME/open-familyoffice/monte-carlo`` or
        ``~/.cache/open-familyoffice/monte-carlo``.
    """
    base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    return base / "open-familyoffice" / FOLDER


@contextmanager
def disk_cache(path: Path | None = None) -> Iterator[Path]:
    """Activate disk caching of Monte Carlo results for the duration of a build.

    Args:
        path: Cache folder to use, or None for :func:`default_cache`.

    Yields:
        The active cache folder path.
    """
    chosen = default_cache() if path is None else path
    previous = _ACTIVE_CACHE[0]
    _ACTIVE_CACHE[0] = chosen
    try:
        yield chosen
    finally:
        _ACTIVE_CACHE[0] = previous


def _cache_key(
    returns: Sequence[float],
    benchmark: Sequence[float],
    reps: int,
    seed: int,
    ruin: float,
) -> str:
    """Compute a content-addressed SHA-256 key for a Monte Carlo run.

    Args:
        returns: Strategy period returns.
        benchmark: Benchmark period returns.
        reps: Number of bootstrapped paths.
        seed: Random seed.
        ruin: Ruin drawdown threshold.

    Returns:
        Hex SHA-256 digest covering algorithm version, settings, and both series.
    """
    h = hashlib.sha256()
    header = f"v{CACHE_VERSION}:{reps}:{seed}:{ruin!r}:{len(returns)}:".encode()
    h.update(header)
    h.update(np.asarray(returns, dtype=np.float64).tobytes())
    h.update(np.asarray(benchmark, dtype=np.float64).tobytes())
    return h.hexdigest()


def _from_dict(data: dict[str, Any]) -> MonteCarlo:
    """Reconstruct a :class:`MonteCarlo` instance from a cached JSON dictionary.

    Args:
        data: Decoded JSON object written by :func:`cached_monte_carlo`.

    Returns:
        The deserialised :class:`MonteCarlo` dataclass.
    """
    return MonteCarlo(
        # Convert JSON lists back to immutable tuples matching MonteCarlo's field types.
        xs=tuple(int(v) for v in data["xs"]),
        p05=tuple(float(v) for v in data["p05"]),
        p25=tuple(float(v) for v in data["p25"]),
        p50=tuple(float(v) for v in data["p50"]),
        p75=tuple(float(v) for v in data["p75"]),
        p95=tuple(float(v) for v in data["p95"]),
        bench_p50=tuple(float(v) for v in data["bench_p50"]),
        actual=tuple(float(v) for v in data["actual"]),
        actual_final=float(data["actual_final"]),
        actual_drawdown=float(data["actual_drawdown"]),
        final_percentile=float(data["final_percentile"]),
        drawdown_percentile=float(data["drawdown_percentile"]),
        below_start=float(data["below_start"]),
        below_benchmark=float(data["below_benchmark"]),
        median_drawdown=float(data["median_drawdown"]),
        worst_drawdown=float(data["worst_drawdown"]),
        ruin=float(data["ruin"]),
        ruin_level=float(data["ruin_level"]),
        dd_edges=tuple(float(v) for v in data["dd_edges"]),
        dd_counts=tuple(int(v) for v in data["dd_counts"]),
        reps=int(data["reps"]),
        block=int(data["block"]),
        seed=int(data["seed"]),
    )


def cached_monte_carlo(
    returns: Sequence[float],
    benchmark: Sequence[float],
    *,
    cache_dir: Path | None = None,
    reps: int = REPS,
    seed: int = 0,
    ruin: float = RUIN,
) -> MonteCarlo:
    """Compute or load a :class:`MonteCarlo` result from ``cache_dir``.

    Args:
        returns: Strategy period returns.
        benchmark: Benchmark period returns on the same periods.
        cache_dir: Folder for JSON cache files, or None to skip disk caching.
        reps: Number of bootstrapped paths.
        seed: Random seed.
        ruin: Maximum drawdown fraction counted as ruin.

    Returns:
        The :class:`MonteCarlo` summary, loaded from cache on a hit or computed on a miss.
    """
    if cache_dir is None:
        return monte_carlo(returns, benchmark, reps=reps, seed=seed, ruin=ruin)
    path = cache_dir / f"{_cache_key(returns, benchmark, reps, seed, ruin)}.json"
    if path.is_file():
        return _from_dict(json.loads(path.read_text(encoding="utf-8")))
    result = monte_carlo(returns, benchmark, reps=reps, seed=seed, ruin=ruin)
    cache_dir.mkdir(parents=True, exist_ok=True)
    # Write through a temp file so concurrent builds never read a partial JSON cache file.
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(asdict(result), separators=(",", ":")), encoding="utf-8")
    tmp.replace(path)
    return result


def ordinal(value: float) -> str:
    """Format a percentile number as an English ordinal, such as ``"81st"``.

    Args:
        value: Percentile in ``[0, 100]``.

    Returns:
        Rounded integer with ``st``, ``nd``, ``rd``, or ``th``.
    """
    n = round(value)
    if 11 <= n % 100 <= 13:
        return f"{n}th"
    suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def _log_series(values: Sequence[float]) -> list[float]:
    """Convert wealth values to base-10 log scale, floored at :data:`LOG_FLOOR`.

    Args:
        values: Wealth multiples.

    Returns:
        Base-10 log of each value after flooring at :data:`LOG_FLOOR`.
    """
    return [math.log10(max(w, LOG_FLOOR)) for w in values]


def _band_polygon(
    panel: Panel,
    xs: Sequence[int],
    lower: Sequence[float],
    upper: Sequence[float],
) -> list[tuple[float, float]]:
    """Build pixel polygon vertices between ``lower`` and ``upper`` log-wealth curves.

    Args:
        panel: Target chart panel.
        xs: X-axis period indices.
        lower: Lower band y values in log10 wealth.
        upper: Upper band y values in log10 wealth.

    Returns:
        Closed-order pixel coordinates tracing ``upper`` forward and ``lower`` backward.
    """
    # xs and every band tuple share length by MonteCarlo construction.
    top = [(panel.x(x), panel.y(y)) for x, y in zip(xs, upper, strict=True)]  # pragma: no mutate
    bot = [
        (panel.x(x), panel.y(y))
        for x, y in zip(reversed(xs), reversed(lower), strict=True)  # pragma: no mutate
    ]
    return top + bot


def _fan_alt(mc: MonteCarlo, times: Sequence[str]) -> str:
    """Build accessible alt text for the Monte Carlo wealth fan chart.

    Args:
        mc: Bootstrapped wealth bands and summary statistics.
        times: Each period's end time, as ISO 8601, or empty.

    Returns:
        Plain-English description stating the bands and the backtest's percentile.
    """
    return (
        f"{span_prefix(times)}Monte Carlo wealth fan chart over {mc.reps:,} resampled paths "
        f"(block {mc.block}, seed {mc.seed}). Final wealth 5-95% band: {mc.p05[-1]:.2f} to "
        f"{mc.p95[-1]:.2f}; 25-75% band: {mc.p25[-1]:.2f} to {mc.p75[-1]:.2f}; median "
        f"{mc.p50[-1]:.2f}. The backtest's final wealth ({mc.actual_final:.2f}) sits at the "
        f"{ordinal(mc.final_percentile)} percentile of {mc.reps:,} resampled paths."
    )


def fan_chart(mc: MonteCarlo, times: Sequence[str] = ()) -> Markup:
    """Draw the Monte Carlo wealth fan chart on a log10 scale, as static SVG (#1350).

    Shares the x-axis panel box and year/month ticks of :mod:`charts.time_axis`.

    Args:
        mc: Bootstrapped wealth bands and summary statistics.
        times: Each period's end time, as ISO 8601, or empty for no x-axis ticks.

    Returns:
        The SVG document as :class:`markupsafe.Markup`.
    """
    curves = [
        _log_series(s) for s in (mc.p05, mc.p25, mc.p50, mc.p75, mc.p95, mc.bench_p50, mc.actual)
    ]
    lp05, lp25, lp50, lp75, lp95, lbench, lactual = curves
    all_y = [y for curve in curves for y in curve]
    low, high = min(all_y), max(all_y)
    span = high - low or 0.01  # pragma: no mutate, equivalent: a flat band sits mid-panel
    subtitle = f"Growth of 1, log scale · {mc.reps:,} paths, block {mc.block}, seed {mc.seed}"
    fig = Figure(["Bootstrapped wealth paths"], [subtitle], _fan_alt(mc, times))
    entries = [
        ("ink", "Actual backtest"),
        ("fc1", "Resampled median"),
        ("fband", "25-75% and 5-95% bands"),
        ("fneutral", "Buy-and-hold median"),
    ]
    panel = Panel(
        fig,
        (60, fig.body_top + 24, 660, 220),
        (0, mc.xs[-1]),
        (low - span * 0.05, high + span * 0.05),
    )
    panel.grid_y([low, high], places=2)
    draw_time_axis(panel, times)
    # Draw wide band, narrow band, benchmark, median, then realised path on top.
    fig.shaded(_band_polygon(panel, mc.xs, lp05, lp95), "fc1", 0.14)
    fig.shaded(_band_polygon(panel, mc.xs, lp25, lp75), "fc1", 0.28)
    panel.curve(mc.xs, lbench, "line sneutral thin")
    panel.curve(mc.xs, lp50, "line sc1 dashed")
    panel.curve(mc.xs, lactual, "curve")
    fig.legend(fig.body_top + 12, entries)
    fig.motion += FAN_CSS
    return Markup(fig.render())  # noqa: S704 (Figure escapes every text it draws)


def _draw_pct_axis(panel: Panel, x_max: float) -> None:
    """Draw percentage grid hairlines and x-axis labels under ``panel``.

    Args:
        panel: Target histogram panel whose x-axis is percentage drawdown.
        x_max: Upper bound of the x-axis, in percent.
    """
    places = 1 if x_max < 5.0 else 0
    for i in range(HIST_TICKS):
        tick = x_max * i / (HIST_TICKS - 1)
        px = panel.x(tick)
        panel.figure.line(px, panel.top, px, panel.top + panel.height, "grid")
        panel.figure.text(
            px, panel.top + panel.height + LABEL_OFFSET, f"{tick:.{places}f}%", "small", "middle"
        )
    panel.x_title("Maximum drawdown")


def drawdown_histogram(mc: MonteCarlo) -> Markup:
    """Draw the max-drawdown histogram with backtest and 95th-percentile markers (#1350).

    Args:
        mc: Bootstrapped max-drawdown histogram and summary statistics.

    Returns:
        The SVG document as :class:`markupsafe.Markup`.
    """
    x_max = max(mc.dd_edges[-1], mc.actual_drawdown, mc.worst_drawdown, 0.01) * 100.0 * 1.05
    max_count = max(mc.dd_counts)
    alt = (
        f"Histogram of maximum drawdown over {mc.reps:,} resampled paths (block {mc.block}, "
        f"seed {mc.seed}). Median max drawdown is {mc.median_drawdown:.1%}, and the 95th "
        f"percentile is {mc.worst_drawdown:.1%}. The backtest's max drawdown "
        f"({mc.actual_drawdown:.1%}) sits at the {ordinal(mc.drawdown_percentile)} percentile "
        f"of {mc.reps:,} resampled paths."
    )
    subtitle = (
        f"Paths by worst peak-to-trough fall · {mc.reps:,} paths, block {mc.block}, seed {mc.seed}"
    )
    fig = Figure(["Max drawdown across resampled paths"], [subtitle], alt)
    entries = [
        ("fbar", "Resampled paths"),
        ("ink", f"Backtest ({mc.actual_drawdown:.1%})"),
        ("fc2", f"95th percentile ({mc.worst_drawdown:.1%})"),
    ]
    panel = Panel(fig, (60, fig.body_top + 24, 660, 150), (0.0, x_max), (0.0, max_count * 1.1))
    panel.grid_y([0.0, float(max_count)], places=0)
    _draw_pct_axis(panel, x_max)
    # Draw histogram bars first, then 95th-percentile and backtest vertical markers over them.
    base_y = panel.y(0.0)
    for i, count in enumerate(mc.dd_counts):
        if count > 0:
            x0, x1 = panel.x(mc.dd_edges[i] * 100.0), panel.x(mc.dd_edges[i + 1] * 100.0)
            fig.bar(x0, panel.y(count), max(x1 - x0 - 1.0, 1.0), base_y - panel.y(count), "fbar")
    panel.vertical(mc.worst_drawdown * 100.0, "line sc2 dashed")
    panel.vertical(mc.actual_drawdown * 100.0, "curve")
    fig.legend(fig.body_top + 12, entries)
    fig.motion += HIST_CSS
    return Markup(fig.render())  # noqa: S704 (Figure escapes every text it draws)


def tiles(mc: MonteCarlo) -> tuple[Stat, ...]:
    """Build the five summary tiles for the Monte Carlo section (#1350).

    Every tile carries the number of paths, block length, and seed in its note.

    Args:
        mc: Bootstrapped summary statistics.

    Returns:
        Five :class:`Stat` tiles formatted through :mod:`open_familyoffice.site.labels`.
    """
    meta = f"{mc.reps:,} paths, block {mc.block}, seed {mc.seed}"
    low, high = text("mc final wealth", mc.p05[-1]), text("mc final wealth", mc.p95[-1])
    worst = text("mc max drawdown", mc.worst_drawdown)
    return (
        Stat(
            label("mc final wealth"),
            text("mc final wealth", mc.p50[-1]),
            f"5-95%: {low} to {high} · {meta}",
        ),
        Stat(label("mc below start"), text("mc below start", mc.below_start), meta),
        Stat(label("mc below benchmark"), text("mc below benchmark", mc.below_benchmark), meta),
        Stat(
            label("mc max drawdown"),
            text("mc max drawdown", mc.median_drawdown),
            f"95th pct: {worst} · {meta}",
        ),
        Stat(label("mc ruin"), text("mc ruin", mc.ruin), meta),
    )


def _active_series(record: Any, kept: Any) -> Sequence[Sequence[Any]] | None:
    """Return the active backtest's series (Volume record first, else repo backtest).

    Args:
        record: The store's latest ``Evaluation``, or None.
        kept: The recorded backtest (``backtests.Recorded``), or None.

    Returns:
        The series rows when at least :data:`MIN_RETURNS` exist, else None.
    """
    if record is not None and len(record.series) >= MIN_RETURNS:
        return list(record.series)
    if kept is not None and len(kept.series) >= MIN_RETURNS:
        return list(kept.series)
    return None


def section(
    record: Any,
    kept: Any,
    cache_dir: Path | None = None,
) -> MonteCarloView | None:
    """Build the tearsheet's Monte Carlo section from the active backtest record (#1350).

    Args:
        record: The store's latest ``Evaluation``, or None.
        kept: The recorded backtest (``backtests.Recorded``), or None.
        cache_dir: Optional disk cache directory for computed Monte Carlo bands.

    Returns:
        The rendered :class:`MonteCarloView`, or None when neither record has enough returns.
    """
    series = _active_series(record, kept)
    if series is None:
        return None
    times = [str(row[0]) for row in series]
    returns = [float(row[1]) for row in series]
    benchmark = [float(row[2]) for row in series]
    folder = _ACTIVE_CACHE[0] if cache_dir is None else cache_dir
    mc = cached_monte_carlo(returns, benchmark, cache_dir=folder)
    return MonteCarloView(
        fan_chart(mc, times), drawdown_histogram(mc), tiles(mc), mc.reps, mc.block, mc.seed
    )
