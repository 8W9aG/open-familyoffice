"""The heat table of a strategy's or a portfolio's page: each month's return, filled by its size.

It was part of :mod:`tearsheet_view` until #1534 took that module over its line limit.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from open_familyoffice.site.tearsheet import Part

# The heat table's bounds on a month's return, in either direction: each passed is a step.
STEPS = (0.005, 0.02, 0.05)
# Each step's fill in light and dark, from the dataviz skill's blue and red arms. A grey
# midpoint is under the first bound. The text stays in the page's text colours.
RISE = ("bg-[#cce3fd] dark:bg-[#174591]", "bg-[#9dc8f7] dark:bg-[#1b57a9]",
        "bg-[#6aabf1] dark:bg-[#1f63b8]")  # fmt: skip
FALL = ("bg-[#fdd5d5] dark:bg-[#6e2526]", "bg-[#f7a8a8] dark:bg-[#8c2a2b]",
        "bg-[#f17b7b] dark:bg-[#b33536]")  # fmt: skip
FLAT = "bg-[#efefef] dark:bg-[#383838]"
INK = "text-slate-900 dark:text-slate-100"  # the text in a filled cell


@dataclass(frozen=True)
class Cell:
    """One month of the heat table."""

    text: str
    style: str  # the cell's classes


def cell(value: float | None) -> Cell:
    """A month's return as a cell, filled by its size and its sign.

    Args:
        value: The month's compounded return, or None for a month outside the record.

    Returns:
        The cell. A month with no return at all, such as one in cash with no interest,
        shows "·".
    """
    if value is None:
        return Cell("", "")
    if value == 0:
        return Cell("·", "text-slate-500")
    step = sum(abs(value) >= bound for bound in STEPS)
    # A value of 0 has step 0 and never reaches the sign, so a mutant of > to >= is equivalent.
    fill = FLAT if step == 0 else (RISE if value > 0 else FALL)[step - 1]  # pragma: no mutate
    return Cell(f"{value:.1%}", f"{fill} {INK}")


def heat(part: Part | None) -> list[tuple[int, list[Cell], Cell]]:
    """The heat table of a part: each year's months as cells, and the year's total.

    Args:
        part: The part, or None.

    Returns:
        One row per year, or none.
    """
    rows: Sequence[Any] = part.years if part is not None else ()
    return [(year, [cell(v) for v in months], cell(total)) for year, months, total in rows]
