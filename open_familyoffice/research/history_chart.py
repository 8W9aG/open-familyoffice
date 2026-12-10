"""The chart at the top of section 4 of a ticker's research report (#2433).

Section 4 of a report says how the ticker behaves. The chart shows the whole history that
the quantitative profile reads, so the reader sees the series before the text about it. A
tradable ticker shows the growth of 1 in total return, on a log scale. A series that is
not tradable, such as a rate or a spread, shows its level.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from labinacan.figures.svg import Figure, Panel
from markupsafe import Markup

from open_familyoffice.charts.time_axis import draw_time_axis, span_prefix

POINTS = 660  # the most points to draw: about one for each pixel of the panel's width


def thin(history: Sequence[tuple[str, float]], limit: int = POINTS) -> list[tuple[str, float]]:
    """Keep at most about ``limit`` points, evenly spaced, and always the last one.

    Args:
        history: (date, value) in time order.
        limit: The most points to keep, before the last point.

    Returns:
        The kept points, in time order.

    Examples:
        >>> thin([("a", 1.0), ("b", 2.0), ("c", 3.0), ("d", 4.0), ("e", 5.0)], 2)
        [('a', 1.0), ('d', 4.0), ('e', 5.0)]
        >>> thin([("a", 1.0), ("b", 2.0)], 2)
        [('a', 1.0), ('b', 2.0)]
    """
    step = math.ceil(len(history) / limit)
    kept = list(history[::step])
    if kept[-1] != history[-1]:
        kept.append(history[-1])
    return kept


def chart(name: str, history: Sequence[tuple[str, float]], series_kind: str) -> Markup | None:
    """The ticker's whole history, as SVG.

    Args:
        name: The ticker's name, for the title.
        history: (ISO 8601 date, value) in time order, as :class:`Profile` ``history`` has it.
        series_kind: ``"returns"`` draws the growth of 1 on a log scale. ``"changes"``
            draws the level on a linear scale.

    Returns:
        The SVG, or None with fewer than two points.
    """
    if len(history) < 2:
        return None
    points = thin(history)
    times = [t for t, _ in points]
    values = [v for _, v in points]
    first, last = times[0], times[-1]
    if series_kind == "returns":
        title = f"{name}: the growth of 1 in total return, {first} to {last}"
        subtitle = "Growth of 1, log scale"
        ys = [math.log10(max(v, 1e-12)) for v in values]
        text = f"It ends at {values[-1]:,.2f}."
    else:
        title = f"{name}: the level, {first} to {last}"
        subtitle = "Level"
        ys = values
        text = (f"It starts at {values[0]:,.4g} and ends at {values[-1]:,.4g}, with a low of "
                f"{min(values):,.4g} and a high of {max(values):,.4g}.")  # fmt: skip
    alt = f"{span_prefix(times)}{title}. {text}"
    fig = Figure([title], [subtitle], alt)
    low, high = min(ys), max(ys)
    span = high - low or 0.01  # pragma: no mutate, equivalent: a flat line sits mid-panel
    panel = Panel(fig, (60, fig.body_top + 24, 660, 220), (0, len(ys) - 1),
                  (low - span * 0.05, high + span * 0.05))  # fmt: skip
    panel.grid_y([low, high], labels=False)
    # Label the lowest and the highest value as the value itself, not as its logarithm.
    for y, value in ((low, min(values)), (high, max(values))):
        fig.text(panel.left - 7, panel.y(y) + 4, f"{value:,.4g}", "small", "end")
    draw_time_axis(panel, times[1:])
    panel.curve(list(range(len(ys))), ys, "line sc1")
    return Markup(fig.render())  # noqa: S704 (Figure escapes every text it draws)
