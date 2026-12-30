"""The home page's hill climb: the best net Sharpe ratio so far, over time (#4978).

:func:`chart` draws one panel for the strategies and one for the portfolios, on the same scales.
Each unit is a dot at the date it was added, at the net Sharpe ratio that the ranking table
shows. The records keep only the newest result, so a dot shows the unit's present record.

A line steps up at each new best. Only the verdicts in :data:`COUNTED` move it, but every other
unit still has its dot, also above the line. So the line doesn't hide the units that failed. A
portfolio whose fixed pool sizes read its members' whole record (:mod:`site.hindsight`, #4439)
has an open ring, and never moves the line. Its past-only revision has its own dot, and can.
"""

from __future__ import annotations

import html
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

from labinacan.figures.svg import Figure, Panel, number
from markupsafe import Markup

from open_familyoffice.charts.time_axis import LABEL_OFFSET
from open_familyoffice.evaluation.evaluation import PROMOTED
from open_familyoffice.site import hindsight, unit_index

CANDIDATE = "candidate"
COUNTED = (CANDIDATE, PROMOTED)  # the verdicts that can set a new best
FLOOR = -1.0  # the bottom of the axis: a lower Sharpe ratio sits on the edge
LEFT, WIDTH, HEIGHT = 60, 660, 150  # each panel's box, in SVG pixels
GAP = 56  # from one panel to the next: its dates, then the next one's name
DATES = 6  # the date labels under each panel
# Each group of dots: its class, and its name in the legend. Later ones are drawn on top.
GROUPS = {"other": ("hc-other", "Rejected or reference"), CANDIDATE: ("hc-candidate", "Candidate"),
          PROMOTED: ("hc-paper", "Paper trade"),
          "sized": ("hc-sized", "Sizes use hindsight")}  # fmt: skip
CSS = (
    ".hc-dots{fill:none;stroke-linecap:round;stroke-width:4}"
    "path.hc-other{stroke:var(--neutral);stroke-opacity:.45}circle.hc-other{fill:var(--neutral)}"
    "path.hc-candidate{stroke:var(--c2);stroke-opacity:.7}circle.hc-candidate{fill:var(--c2)}"
    "path.hc-paper{stroke:var(--c3);stroke-width:7}circle.hc-paper{fill:var(--c3)}"
    ".hc-sized{fill:var(--surface);stroke:var(--neutral);stroke-width:2}"
    "a:focus-visible circle{stroke:var(--ink)}"
)


@dataclass(frozen=True)
class HillClimb:
    """The chart and the numbers that the text beside it needs.

    Attributes:
        svg: The chart, with a link and a tooltip on each new best.
        bests: Each kind's rows that set a new best, oldest first.
        drawn: How many units each kind's panel shows.
        above: How many units of each kind are above the end of its line, and don't count.
        outside: How many units, of both kinds, are past an end of the axis, and sit on its edge.
    """

    svg: Markup
    bests: Mapping[str, list[unit_index.Row]]
    drawn: Mapping[str, int]
    above: Mapping[str, int]
    outside: int


def group(row: unit_index.Row) -> str:
    """The group of dots that a unit belongs to.

    Args:
        row: The unit's row.

    Returns:
        A key of :data:`GROUPS`.

    >>> from types import SimpleNamespace
    >>> group(SimpleNamespace(unit=SimpleNamespace(pool=None), verdict="reference"))
    'other'
    """
    if hindsight.sized(row.unit):
        return "sized"
    return row.verdict if row.verdict in COUNTED else "other"


def _sharpe(row: unit_index.Row) -> float:
    """A drawn row's net Sharpe ratio, which :func:`chart` has checked is there.

    Args:
        row: The row.

    Returns:
        The ratio.
    """
    return float(row.sharpe)  # type: ignore[arg-type]


def bests(rows: Sequence[unit_index.Row]) -> list[unit_index.Row]:
    """The units that set a new best when they were added.

    Args:
        rows: One kind's rows, each with a date and a Sharpe ratio.

    Returns:
        The rows, oldest first. Of the units added at one time, only the highest can be here.

    >>> bests([])
    []
    """
    out: list[unit_index.Row] = []
    counted = [r for r in rows if group(r) in COUNTED]
    for r in sorted(counted, key=lambda r: (str(r.added), -_sharpe(r), r.unit.id)):
        if not out or _sharpe(r) > _sharpe(out[-1]):
            out.append(r)
    return out


def _day(row: unit_index.Row) -> float:
    """The time a unit was added, in days since 1970.

    Args:
        row: A row with a date.

    Returns:
        The days.
    """
    return datetime.fromisoformat(str(row.added)).timestamp() / 86400


def _dates(panel: Panel) -> None:
    """Draw evenly spaced dates under a panel.

    Args:
        panel: The panel, whose x-axis is in days since 1970.
    """
    first, last = panel.x_range
    for i in range(DATES):
        day = first + (last - first) * i / (DATES - 1)
        when = datetime.fromisoformat("1970-01-01") + timedelta(days=day)
        x = panel.x(day)
        panel.figure.line(x, panel.top, x, panel.top + panel.height, "grid")
        panel.figure.text(x, panel.top + panel.height + LABEL_OFFSET,
                          unit_index.shown(when.isoformat()), "small", "middle")  # fmt: skip


def _new_best(panel: Panel, kind: str, row: unit_index.Row, y: float) -> None:
    """Draw one new best: a dot that links to the unit's page, with a tooltip.

    Args:
        panel: The kind's panel.
        kind: "strategies" or "portfolios", the folder of the unit's page.
        row: The unit's row.
        y: Its height on the axis.
    """
    dsr = "" if row.dsr is None else f", DSR {row.dsr:.2f}"
    tip = html.escape(
        f"{row.unit.name}: Sharpe {row.sharpe:+.2f}{dsr}, {row.verdict}, "
        f"added {unit_index.shown(row.added)}"
    )
    panel.figure.marks.append(
        f'<a href="{kind}/{row.unit.id}.html" aria-label="{tip}"><title>{tip}</title>'
        f'<circle class="ring {GROUPS[group(row)][0]}" cx="{panel.x(_day(row)):.1f}" '
        f'cy="{panel.y(y):.1f}" r="6"/></a>'
    )


def _draw(
    panel: Panel, kind: str, rows: Sequence[unit_index.Row], found: Sequence[unit_index.Row]
) -> None:
    """Draw one kind's dots, its line and its new bests.

    Args:
        panel: The kind's panel.
        kind: "strategies" or "portfolios".
        rows: The kind's rows, each with a date and a Sharpe ratio.
        found: Those that set a new best (:func:`bests`).
    """
    low, high = panel.y_range

    def y(row: unit_index.Row) -> float:
        """A row's height on the axis: past an end, it sits on the edge.

        Args:
            row: The row.

        Returns:
            The height.
        """
        return min(max(_sharpe(row), low), high)

    for name, (cls, _) in GROUPS.items():
        spots = [(panel.x(_day(r)), panel.y(y(r))) for r in rows if group(r) == name]
        if name == "sized":
            for px, py in spots:
                panel.figure.dot(px, py, 4, cls)
        elif spots:  # one path for a group: a circle each would add 100 KB to the page
            steps = "".join(f"M{px:.1f} {py:.1f}h.01" for px, py in spots)
            panel.figure.marks.append(f'<path class="hc-dots {cls}" d="{steps}"/>')
    if found:
        ends = [*(_day(r) for r in found[1:]), panel.x_range[1]]
        corners = [(x, y(r)) for r, end in zip(found, ends, strict=True) for x in (_day(r), end)]
        panel.curve([x for x, _ in corners], [h for _, h in corners], "curve")
    for r in found:
        _new_best(panel, kind, r, y(r))


def chart(rows: Mapping[str, Sequence[unit_index.Row]]) -> HillClimb | None:
    """Draw the hill climb of the strategies and of the portfolios.

    Args:
        rows: Each kind's index rows, by the kind. A row with no date or no Sharpe ratio isn't
            drawn.

    Returns:
        The chart, or None when no two units have a different date, such as in a build with no
        git history.

    >>> chart({"strategies": [], "portfolios": []}) is None
    True
    """
    shown = {kind: [r for r in rows[kind] if r.added and r.sharpe is not None]
             for kind in unit_index.KINDS}  # fmt: skip
    every = [r for kind in shown.values() for r in kind]
    days = {_day(r) for r in every}
    if len(days) < 2:
        return None
    # Only a unit that counts can raise the axis, so one rejected outlier can't flatten the rest.
    high = max([1, *(math.ceil(_sharpe(r)) for r in every if group(r) in COUNTED)])
    found = {kind: bests(shown[kind]) for kind in shown}
    ends = [f"The {kind} end at {number(_sharpe(found[kind][-1]))}." for kind in shown
            if found[kind]]  # fmt: skip
    alt = " ".join(["The best net Sharpe ratio so far, by the date each unit was added.", *ends])
    fig = Figure(["The best net Sharpe ratio so far"],
                 ["Each dot is one unit, at the date it was added. The line is the best so far."],
                 alt)  # fmt: skip
    fig.legend(fig.body_top + 12, list(GROUPS.values()))
    top = fig.body_top + 46
    for kind in shown:
        panel = Panel(fig, (LEFT, top, WIDTH, HEIGHT), (min(days), max(days)), (FLOOR, high))
        panel.head(kind.capitalize())
        panel.grid_y(range(round(FLOOR), high + 1), places=0)
        _dates(panel)
        _draw(panel, kind, shown[kind], found[kind])
        top += HEIGHT + GAP
    fig.motion += CSS
    # An image's children are hidden from a screen reader, and this one has links.
    svg = fig.render().replace('role="img"', 'role="group"', 1)
    above = {kind: sum(_sharpe(r) > _sharpe(found[kind][-1]) for r in shown[kind])
             if found[kind] else 0 for kind in shown}  # fmt: skip
    return HillClimb(Markup(svg), found, {kind: len(shown[kind]) for kind in shown}, above,  # noqa: S704 (every text is escaped)
                     sum(not FLOOR <= _sharpe(r) <= high for r in every))  # fmt: skip
