"""The Monte Carlo path chart: the realised curve, then the resampled paths from its end (#4992).

The left half shows the backtest's wealth. The right half shows resampled paths of the same
length, from the point where the backtest ends. Both halves have one time scale. A path is green
above that point and coral below it.

The SVG is the finished frame, so it reads with no script. :func:`draw` also gives data, which
the page puts on the chart's ``<figure>``. The site's script ``path_sweep.js`` reads them, and
draws the right half from left to right once. The script finds these marks by their class:

- :data:`SWEEP`: the paths and the lines over them, which the script uncovers.
- :data:`PATHS`: the paths, in :data:`SWEEP`. The script reads the height of each one.
- :data:`FINAL`: the marks that belong to the end, which the script hides until then.
- :data:`READOUT`: the text with the elapsed time and the median.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

from labinacan.figures.svg import Figure, Panel
from markupsafe import Markup

from open_familyoffice.charts import zoom
from open_familyoffice.charts.time_axis import LABEL_OFFSET, draw_time_axis, span_prefix
from open_familyoffice.evaluation.stats.bootstrap import MonteCarlo
from open_familyoffice.site.labels import text

SWEEP, PATHS, FINAL, READOUT = "mc-sweep", "mc-paths", "mc-final", "mc-readout"
SCRIPT = Path(__file__).with_name("path_sweep.js")  # the script, in the package
SERVED = "assets/path-sweep.js"  # where the site serves the script, from its root
LEFT, HALF, HEIGHT = 60.0, 330.0, 240.0  # the left edge, and each half's width and height
FLOOR = 1e-4  # the least wealth drawn, so that a ruined path doesn't flatten the others
MOST_TICKS = 4  # the most labels of elapsed time
# The units of elapsed time: the least span in days that uses it, its days, and its names.
UNITS = ((730.0, 365.25, "y", "years"), (60.0, 30.4375, "mo", "months"), (0.0, 1.0, "d", "days"))
LEGEND = [
    ("ink", "Backtest, then median path"),
    ("fc3", "Above the start"),
    ("fc2", "Below it"),
    ("fneutral", "5-95% of paths"),
    ("fc1", "Buy-and-hold median"),
]
CSS = (
    f".{PATHS} path{{fill:none;stroke-opacity:.3}}"
    ".mc-up{stop-color:var(--c3)}.mc-down{stop-color:var(--c2)}"
    ".mc-halo{fill:none;stroke:var(--surface);stroke-width:7;stroke-linejoin:round}"
    ".mc-median{fill:none;stroke:var(--ink);stroke-width:3;stroke-linejoin:round}"
    ".mc-edge{stroke-width:1.25;stroke-dasharray:4 3}.mc-dots{stroke-dasharray:1 4}"
    f".mc-pill{{fill:var(--surface);stroke:var(--axis)}}.{READOUT}{{font-variant-numeric:tabular-nums}}"
)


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


def _logs(values: Sequence[float], start: float = 0.0) -> list[float]:
    """The base-10 log of each wealth, from a starting point.

    Args:
        values: Wealth multiples. One below :data:`FLOOR` counts as :data:`FLOOR`.
        start: The log of the wealth that the multiples start from.

    Returns:
        ``start`` plus the log of each value.
    """
    return [start + math.log10(max(w, FLOOR)) for w in values]


def _scale(times: Sequence[str], periods: int) -> tuple[float, str, str]:
    """The unit of elapsed time that suits a horizon.

    Args:
        times: Each period's end time, as ISO 8601, or empty.
        periods: The horizon's number of periods.

    Returns:
        The units in one period, and the unit's short and long names. With no times, the
        unit is the period itself.
    """
    if len(times) < 2:
        return 1.0, " periods", "periods"
    first, last = datetime.fromisoformat(times[0]), datetime.fromisoformat(times[-1])
    days = (last - first).total_seconds() / 86400 / (len(times) - 1)
    _, size, short, long = next(u for u in UNITS if days * periods >= u[0])
    return days / size, short, long


def elapsed_ticks(total: float) -> list[int]:
    """Round amounts of elapsed time, at most :data:`MOST_TICKS`, for the right half's axis.

    Args:
        total: The horizon, in the axis's unit.

    Returns:
        The multiples of the least step of 1, 2 or 5 times a power of ten that fit.

    Examples:
        >>> elapsed_ticks(26.0), elapsed_ticks(3.5), elapsed_ticks(0.5)
        ([10, 20], [1, 2, 3], [])
    """
    step, factors = 1, (2.0, 2.5, 2.0)  # 1, 2, 5, 10, 20, 50 and so on
    turn = 0
    while total / step >= MOST_TICKS + 1:
        step = round(step * factors[turn % 3])
        turn += 1
    return list(range(step, math.floor(total) + 1, step))


def _path(xs: Sequence[int], ys: Sequence[int]) -> str:
    """One path's SVG data, in whole pixels and relative steps, which keep the page small.

    Args:
        xs: The pixel of each point across.
        ys: The pixel of each point down.

    Returns:
        ``M`` and the first point, then ``l`` and each step from the point before.
    """
    steps = [
        f"{xs[i] - xs[i - 1]}{'' if ys[i] < ys[i - 1] else ' '}{ys[i] - ys[i - 1]}"
        for i in range(1, len(xs))
    ]
    return f"M{xs[0]} {ys[0]}l{' '.join(steps)}"


def _readouts(mc: MonteCarlo, unit: tuple[float, str, str]) -> list[str]:
    """The chart's readout at each step of the paths.

    Args:
        mc: The bootstrap's result.
        unit: The unit of elapsed time (:func:`_scale`).

    Returns:
        Texts such as "+5.2 years · median 1.25× (+25.0%)".
    """
    size, _, name = unit
    places = 0 if name == "periods" else 1
    return [
        f"+{mc.xs[i] * size:,.{places}f} {name} · median "
        f"{text('mc final wealth', mc.p50[i])} ({mc.p50[i] - 1.0:+,.1%})"
        for i in mc.steps
    ]


def _alt(mc: MonteCarlo, times: Sequence[str]) -> str:
    """The chart's text for a reader who can't see it.

    Args:
        mc: The bootstrap's result.
        times: Each period's end time, as ISO 8601, or empty.

    Returns:
        What the two halves show, the bands, and the backtest's percentile.
    """
    return (
        f"{span_prefix(times)}The backtest's wealth, then {len(mc.paths)} of {mc.reps:,} Monte "
        f"Carlo paths from its end, each as long as the backtest (block {mc.block}, seed "
        f"{mc.seed}). As a multiple of the wealth at the start of the paths, the final wealth's "
        f"5-95% band is {mc.p05[-1]:.2f} to {mc.p95[-1]:.2f}, its 25-75% band {mc.p25[-1]:.2f} "
        f"to {mc.p75[-1]:.2f}, and its median {mc.p50[-1]:.2f}. {mc.below_start:.1%} of paths "
        f"end below the start. The backtest's own final wealth ({mc.actual_final:.2f}) sits at "
        f"the {ordinal(mc.final_percentile)} percentile of the paths."
    )


def _pill(fig: Figure, x: float, y: float, content: str) -> None:
    """Draw a short text in a rounded box.

    Args:
        fig: The figure.
        x: The box's left edge.
        y: The box's top edge.
        content: The text.
    """
    width = 16 + 6.2 * len(content)
    fig.marks.append(
        f'<rect class="mc-pill" x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="20" rx="10"/>'
    )
    fig.text(x + width / 2, y + 14, content, "ink", "middle")


def _paths(fig: Figure, panel: Panel, mc: MonteCarlo, start: float) -> None:
    """Draw the resampled paths, with the gradient that colours them by side of the start.

    Args:
        fig: The figure.
        panel: The right half's panel.
        mc: The bootstrap's result.
        start: The log of the wealth that the paths start from.
    """
    side = (panel.y(start) - panel.top) / panel.height
    name = f"mc-side-{side * 1e4:.0f}"  # two charts share a name only when they share the height
    fig.marks.append(
        f'<defs><linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="0" x2="0" '
        f'y1="{panel.top:.0f}" y2="{panel.top + panel.height:.0f}">'
        f'<stop class="mc-up" offset="{side:.4f}"/><stop class="mc-down" offset="{side:.4f}"/>'
        "</linearGradient></defs>"
    )
    across = [round(panel.x(mc.xs[i])) for i in mc.steps]
    fig.marks.append(f'<g class="{PATHS}" stroke="url(#{name})">')
    fig.marks.extend(
        f'<path d="{_path(across, [round(panel.y(v)) for v in _logs(path, start)])}"/>'
        for path in mc.paths
    )
    fig.marks.append("</g>")


def _panels(fig: Figure, mc: MonteCarlo, own: Sequence[float]) -> tuple[Panel, Panel]:
    """The two halves, with one y range that holds every line of both, and the right one's tint.

    Args:
        fig: The figure.
        mc: The bootstrap's result.
        own: The log of the backtest's wealth.

    Returns:
        The backtest's panel and the paths' panel.
    """
    drawn = [*mc.paths, mc.p05, mc.p95, mc.bench_p50]
    every = [*own, *(v for line in drawn for v in _logs(line, own[-1]))]
    low, high = min(every), max(every)
    room = (high - low or 0.01) * 0.05  # pragma: no mutate, equivalent: flat wealth sits mid-panel
    top, span = fig.body_top + 24, (0, mc.xs[-1])
    left, right = (
        Panel(fig, (x, top, HALF, HEIGHT), span, (low - room, high + room))
        for x in (LEFT, LEFT + HALF)
    )
    edge, end, bottom = right.left, right.left + HALF, top + HEIGHT
    fig.shaded([(edge, top), (end, top), (end, bottom), (edge, bottom)], "fneutral", 0.09)
    for panel, labels in ((left, True), (right, False)):
        panel.grid_y([low, high], places=2, labels=labels)
    return left, right


def _elapsed_axis(panel: Panel, unit: tuple[float, str, str]) -> None:
    """Draw the right half's axis: the time since the backtest's end.

    Args:
        panel: The right half's panel.
        unit: The unit of elapsed time (:func:`_scale`).
    """
    size, short, _ = unit
    for tick in elapsed_ticks(panel.x_range[1] * size):
        px, bottom = panel.x(tick / size), panel.top + panel.height
        panel.figure.line(px, panel.top, px, bottom, "grid")
        panel.figure.text(px, bottom + LABEL_OFFSET, f"+{tick:,}{short}", "small", "middle")


def _stepped(mc: MonteCarlo, line: Sequence[float], start: float) -> list[float]:
    """The log of a line at the paths' steps.

    Args:
        mc: The bootstrap's result.
        line: Wealth at each of the bootstrap's points.
        start: The log of the wealth that the paths start from.

    Returns:
        The logs, one for each step.
    """
    return _logs([line[i] for i in mc.steps], start)


def _simulated(fig: Figure, panel: Panel, mc: MonteCarlo, start: float) -> None:
    """Draw the right half: the paths, the lines over them, and the paths' start.

    Args:
        fig: The figure.
        panel: The right half's panel.
        mc: The bootstrap's result.
        start: The log of the wealth that the paths start from.
    """
    at = [mc.xs[i] for i in mc.steps]
    with zoom.group(fig, SWEEP):
        _paths(fig, panel, mc, start)
        for line, cls in (
            (mc.p05, "line sneutral mc-edge"),
            (mc.p95, "line sneutral mc-edge"),
            (mc.bench_p50, "line sc1"),
            (mc.p50, "mc-halo"),
            (mc.p50, "mc-median"),
        ):
            panel.curve(at, _stepped(mc, line, start), cls)
    panel.horizontal(start, "line sneutral mc-dots")
    panel.vertical(0, "line sneutral mc-edge")
    fig.dot(panel.left, panel.y(start), 5, "ink ring")


def _final(fig: Figure, panel: Panel, mc: MonteCarlo, base: float, end: float) -> None:
    """Draw the marks that belong to the end: the median's dot and label, and the callout.

    Args:
        fig: The figure.
        panel: The right half's panel.
        mc: The bootstrap's result.
        base: The pixel of the paths' start.
        end: The pixel of the median's end.
    """
    right, bottom = panel.left + panel.width, panel.top + panel.height
    with zoom.group(fig, FINAL):
        fig.dot(right, end, 5, "ink ring")
        # The label sits above the median's end, or below it at the top of the panel.
        _pill(fig, right - 62, end - 30 if end - panel.top > 34 else end + 10, "median")
        # The callout sits in the half of the panel that is farther from the paths' start.
        high = base < panel.top + panel.height / 2
        share = text("mc below start", mc.below_start)
        _pill(
            fig,
            panel.left + 8,
            bottom - 28 if high else panel.top + 8,
            f"{share} of paths end below the start",
        )


def draw(mc: MonteCarlo, times: Sequence[str] = ()) -> tuple[Markup, dict[str, Any]]:
    """Draw the backtest's wealth and the resampled paths from its end, on a log scale.

    Args:
        mc: The bootstrap's result.
        times: Each period's end time, as ISO 8601, or empty for no dates.

    Returns:
        The SVG of the finished frame, and the script's data. ``box`` is the right half's
        left, top, width and height, and ``base`` the pixel of the paths' start. ``x`` and
        ``y`` are the median's pixels at each step, and ``text`` the readout there.
    """
    shown = f"{len(mc.paths)} of {mc.reps:,} paths shown, block {mc.block}, seed {mc.seed}"
    subtitle = [f"Growth of 1, log scale · {shown}"]
    fig = Figure(["Bootstrapped wealth paths"], subtitle, _alt(mc, times))
    own, unit = _logs(mc.actual), _scale(times, mc.xs[-1])
    left, right = _panels(fig, mc, own)
    draw_time_axis(left, times)
    _elapsed_axis(right, unit)
    left.curve(mc.xs, own, "curve")
    _simulated(fig, right, mc, own[-1])
    base, middle = right.y(own[-1]), [right.y(v) for v in _stepped(mc, mc.p50, own[-1])]
    _final(fig, right, mc, base, middle[-1])
    said = _readouts(mc, unit)
    fig.text(right.left + HALF, 30, said[-1], f"head {READOUT}", "end")
    fig.legend(fig.body_top + 12, LEGEND)
    fig.motion += CSS
    data = {
        "box": [right.left, right.top, HALF, HEIGHT],
        "base": round(base, 1),
        "x": [round(right.x(mc.xs[i]), 1) for i in mc.steps],
        "y": [round(y, 1) for y in middle],
        "text": said,
    }
    return Markup(fig.render()), data  # noqa: S704 (Figure escapes every text it draws)


def section(render: Any) -> None:
    """The site's section that copies the script, with labinacan's renderer.

    Args:
        render: labinacan's renderer, with the site's folder as ``output_dir``.
    """
    zoom.write(render.output_dir, SCRIPT, SERVED)
