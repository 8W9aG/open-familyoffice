"""Lines and trade bands whose size in the SVG doesn't grow with the number of periods (#5002).

An hourly record has about 75,000 periods, and a tearsheet's panel is 660 pixels wide. A line
through every period then takes 0.8 MB, and almost none of its points can show. :func:`curve`
divides the panel into columns and keeps each column's lowest and highest point, in the order
that they came. So the line covers the same pixels, and a drawdown of one period stays.
:func:`bands` joins the trades that start in one column, and keeps the time that they held.
"""

from __future__ import annotations

from collections.abc import Sequence

from labinacan.figures.svg import Panel

FINEST = 4  # the most columns a pixel, so that a zoom of a chart with few lines has detail
FULL = 16  # the most lines times columns a pixel, while a chart has more than one a pixel
TENTHS = 10  # the lines keep each y to 0.1 px, as labinacan's Figure.path does

Band = tuple[int, int, bool]  # a trade's first and last period, and whether it gained


def density(lines: int) -> int:
    """The columns a pixel for a chart's lines: fewer when it has more lines.

    Args:
        lines: The chart's number of lines.

    Returns:
        1, 2 or :data:`FINEST`.

    Examples:
        >>> density(2), density(8), density(9)
        (4, 2, 1)
    """
    return next((k for k in (FINEST, 2) if lines * k <= FULL), 1)


def column(index: int, last: int, columns: int) -> int:
    """The column that a point of the x axis falls in.

    Args:
        index: The point's index.
        last: The index of the axis's last point, which is at the panel's right edge.
        columns: The panel's number of columns.

    Returns:
        The column, from 0. The last point is in the last column.

    Examples:
        >>> column(0, 10, 5), column(4, 10, 5), column(10, 10, 5)
        (0, 2, 4)
    """
    return min(index * columns // last, columns - 1)


def _step(tenths: int) -> str:
    """A length in tenths of a pixel, as short as SVG allows.

    Args:
        tenths: The length, not 0.

    Returns:
        Its text, such as "-.3" or "12".
    """
    return f"{tenths / TENTHS:g}".replace("0.", ".") if abs(tenths) < TENTHS else (
        f"{tenths / TENTHS:.1f}".removesuffix(".0"))  # fmt: skip


def _extremes(ys: Sequence[float], columns: int) -> list[list[float]]:
    """Each column's lowest and highest value, in the order that they came.

    Args:
        ys: The line's values, more than ``columns`` of them, so that no column is empty.
        columns: The panel's number of columns.

    Returns:
        Two values for each column.
    """
    held: list[list[int]] = [[] for _ in range(columns)]
    for i in range(len(ys)):
        held[column(i, len(ys) - 1, columns)].append(i)
    found = []
    for points in held:
        low, high = min(points, key=ys.__getitem__), max(points, key=ys.__getitem__)
        found.append([ys[i] for i in sorted((low, high))])
    return found


def curve(panel: Panel, ys: Sequence[float], style: str, per_pixel: int = FINEST) -> None:
    """Add a line through values at x = 0, 1, 2 and so on, over the panel's whole width.

    A line with no more points than columns is :meth:`Panel.curve`'s. A longer one starts and
    ends at its exact first and last values. Between them it has two points for each column, at
    the column's middle.

    Args:
        panel: The panel, whose x range is the values' indices.
        ys: The values, on the panel's y scale.
        style: The line's class in the SVG.
        per_pixel: The columns a pixel (:func:`density`).
    """
    columns = round(panel.width) * per_pixel
    if len(ys) <= columns:
        panel.curve(range(len(ys)), ys, style)
        return
    at = round(panel.y(ys[0]) * TENTHS)
    # Half a column in, then a column a step: each column's points are at its middle.
    steps = [f'<path class="{style}" d="M{panel.left + 0.5 / per_pixel:g} {at / TENTHS:.1f}']
    across = f"{1 / per_pixel:g}".removeprefix("0")
    for k, pair in enumerate(_extremes(ys, columns)):
        for j, value in enumerate(pair):
            y = round(panel.y(value) * TENTHS)
            if j == 0 and k > 0:
                # A minus sign separates two numbers by itself, so only a fall needs a space.
                down = f" {_step(y - at)}".replace(" -", "-")
                steps.append(f"l{across}{down}" if y != at else f"h{across}")
            elif y != at:
                steps.append(f"v{_step(y - at)}")
            at = y
    steps.append(f'L{panel.left + panel.width:g} {panel.y(ys[-1]):.1f}"/>')
    panel.figure.marks.append("".join(steps))


def bands(trades: Sequence[Band], periods: int, columns: int) -> list[Band]:
    """The trades to shade, at most two for each column: its gains joined, and its losses.

    A joined band starts where its first trade does, and it is as wide as its trades together.
    So the shaded share of the chart stays the share of time in a position. A band from the
    first start to the last end would shade the flat periods too.

    Args:
        trades: The trades, in time order.
        periods: The chart's number of periods.
        columns: The panel's number of columns.

    Returns:
        Every trade when there are no more than columns, else the joined bands in the order of
        their columns.
    """
    if len(trades) <= columns:
        return list(trades)
    joined: dict[tuple[int, bool], Band] = {}
    for first, last, gained in trades:
        key = (column(first, periods, columns), gained)
        if key in joined:
            start, end, _ = joined[key]
            joined[key] = (start, end + last - first + 1, gained)
        else:
            joined[key] = (first, last, gained)
    return list(joined.values())
