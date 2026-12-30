"""The data that makes the equity chart interactive: hover, zoom and pan (#2758).

The equity chart stays a static SVG, so it reads with no script. The site's script
``equity_zoom.js`` reads the data that :func:`data` gives from the chart's ``<figure>``. It
then shows the date and the values under the pointer, and it zooms and pans the plot. The
chart puts its marks in three groups, which the script finds by their class:

- :data:`PLOT`: the trade bands, the lines and the trade marks. The script moves and scales
  this group with one transform.
- :data:`TIME`: the time axis. The script hides it while zoomed and writes its own ticks.
- :data:`YGRID`: the two y grid lines and their labels. The script writes new labels.
"""

from __future__ import annotations

import math
import shutil
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from labinacan.figures.svg import Figure, Panel

PLOT, TIME, YGRID = "eq-plot", "eq-time", "eq-ygrid"  # the classes of the chart's groups
CAP = 2000  # the most points the data keeps: a chart with more is sampled
PLACES = 5  # the decimal places of each log10 value
START = "Start"  # the label of point 0, the growth of 1 before the first period
SCRIPT = Path(__file__).with_name("equity_zoom.js")  # the script, in the package
SERVED = "assets/equity-zoom.js"  # where the site serves the script, from its root
CSS = f".{PLOT} path{{vector-effect:non-scaling-stroke}}"  # strokes keep their width in a zoom


@contextmanager
def group(fig: Figure, name: str) -> Iterator[None]:
    """Put the marks drawn in the block in a group, which the script finds by its class.

    Args:
        fig: The figure.
        name: The group's class: :data:`PLOT`, :data:`TIME` or :data:`YGRID`.

    Yields:
        Nothing: the block draws the group's marks.
    """
    fig.marks.append(f'<g class="{name}">')
    yield
    fig.marks.append("</g>")


def picks(points: int, cap: int = CAP) -> list[int]:
    """The points that the data keeps: every one, or ``cap`` spread evenly, first and last in.

    Args:
        points: The chart's number of points.
        cap: The most points to keep, at least 2.

    Returns:
        The kept points' indices, in order.

    Examples:
        >>> picks(4), picks(9, 3)
        ([0, 1, 2, 3], [0, 4, 8])
    """
    if points <= cap:
        return list(range(points))
    last = points - 1
    return sorted({round(k * last / (cap - 1)) for k in range(cap)})


def labels(times: Sequence[str]) -> list[str]:
    """Each period's date as the hover shows it: with the time when a day has more periods.

    Args:
        times: Each period's end time, as ISO 8601.

    Returns:
        "2020-01-02", or "2020-01-02 14:00" for intraday periods.

    Examples:
        >>> labels(["2020-01-02T00:00:00+00:00", "2020-01-03T00:00:00+00:00"])
        ['2020-01-02', '2020-01-03']
        >>> labels(["2020-01-02T14:00:00+00:00", "2020-01-02T15:00:00+00:00"])
        ['2020-01-02 14:00', '2020-01-02 15:00']
    """
    parsed = [datetime.fromisoformat(t) for t in times]
    days = {t.date() for t in parsed}
    if len(days) == len(parsed):
        return [t.strftime("%Y-%m-%d") for t in parsed]
    return [t.strftime("%Y-%m-%d %H:%M") for t in parsed]


def _log(w: float) -> float:
    """The log10 of a growth of 1, as the chart plots it.

    Args:
        w: The growth of 1.

    Returns:
        Its log10, with a floor for a growth of 0 or less, rounded to :data:`PLACES`.
    """
    return round(math.log10(max(w, 1e-12)), PLACES)


def data(panel: Panel, times: Sequence[str], ours: Sequence[float], theirs: Sequence[float],
         grown: Mapping[str, Sequence[float]]) -> dict[str, Any]:  # fmt: skip
    """The chart's data for the script.

    Args:
        panel: The chart's panel, on the period index and log10 of the growth of 1.
        times: Each period's end time, as ISO 8601, one fewer than ``ours``, or empty.
        ours: The unit's growth of 1, from 1 before the first period.
        theirs: Buy-and-hold's, on the same points.
        grown: Each member's, on the same points, or none.

    Returns:
        ``box``: the panel's left, top, width and height. ``x`` and ``y``: its ranges.
        ``i``: each kept point's index. ``t``: its date (:func:`labels`), or "Start" for
        point 0. ``u`` and ``b``: the log10 of the unit's and buy-and-hold's growth of 1.
        ``lo`` and ``hi``: the lowest and the highest log10 of every line, from the kept
        point before to the kept point after, so that a zoom fits every line.
    """
    kept = picks(len(ours))
    dates = [START, *labels(times)] if times else [str(i) for i in range(len(ours))]
    lines = [ours, theirs, *grown.values()]
    lows = [min(_log(line[i]) for line in lines) for i in range(len(ours))]
    highs = [max(_log(line[i]) for line in lines) for i in range(len(ours))]
    lo, hi = [], []
    for k in range(len(kept)):
        # The extremes reach the kept points on each side, so a zoom fits every line.
        first, last = kept[max(k - 1, 0)], kept[min(k + 1, len(kept) - 1)]
        lo.append(min(lows[first : last + 1]))
        hi.append(max(highs[first : last + 1]))
    return {
        "box": [panel.left, panel.top, panel.width, panel.height],
        "x": list(panel.x_range),
        "y": [round(v, PLACES) for v in panel.y_range],
        "i": kept,
        "t": [dates[i] for i in kept],
        "u": [_log(ours[i]) for i in kept],
        "b": [_log(theirs[i]) for i in kept],
        "lo": lo,
        "hi": hi,
    }


def write(output_dir: str | Path, script: Path = SCRIPT, served: str = SERVED) -> None:
    """Copy a chart's script to the site.

    Args:
        output_dir: The site's folder.
        script: The script, in the package.
        served: Where the site serves it, from its root.
    """
    target = Path(output_dir) / served
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(script, target)


def section(render: Any) -> None:
    """The site's section that copies the script, with labinacan's renderer.

    Args:
        render: labinacan's renderer, with the site's folder as ``output_dir``.
    """
    write(render.output_dir)
