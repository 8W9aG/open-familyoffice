"""The stored lines of ``equity`` that a wider total gave by mistake, left out of each read (#5138).

A 10-K's statement of equity gives the total with noncontrolling interests for older year-ends too.
Before #5138, ``xbrl.facts`` read that total as a restatement of the company's own equity. The
median one is about 1% away, and one in six is more than 10% away. APA's equity of March 2022 went
from -18 million to 852 million. ``xbrl.facts`` now reads the total only where the company's own
equity is missing (``xbrl_fields.STAND_INS``). A store that an earlier pull filled still holds the
false lines, and a pull never removes a stored line. So ``Store.records`` leaves these lines out
too. Then every store gives the same run.

A stored line doesn't say which concept gave it, so no rule can find the false ones. The list
:data:`FILE` names them. ``scripts/equity_totals.py`` made it from each company's companyfacts file
of 2027-01-01, for the companies of the registry. A company that joins the registry later is pulled
by the new rule, so it needs no entry.
"""

from __future__ import annotations

import functools
import json
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.filings.early_facts import DATASET, _filed
from open_familyoffice.store.records import KNOWN
from open_familyoffice.units import REGISTRY

if TYPE_CHECKING:
    from open_familyoffice.units import Source

FIELD = ".equity"  # the end of the symbol of each series that the list is about
# By CIK, then by filing date: the period ends whose line is false.
FILE = REGISTRY / "corrections" / "equity-totals.json"


@functools.cache
def listed() -> dict[str, frozenset[tuple[str, str]]]:
    """The false lines of :data:`FILE`, by CIK.

    Returns:
        Each company's ``(filing date, period end)`` pairs, both YYYY-MM-DD.
    """
    found = json.loads(FILE.read_text(encoding="utf-8"))  # pragma: no mutate, equivalent: ASCII
    return {
        cik: frozenset((filed, end) for filed, ends in filings.items() for end in ends)
        for cik, filings in found.items()
    }


def without(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a series, with none that :func:`listed` names.

    Args:
        source: The series. Its symbol is ``<CIK>.equity``, and the CIK can have a window.
        lines: Its lines, in the order the tick wrote them.

    Returns:
        The other lines, in the same order. A line with no :data:`KNOWN` has no filing date, so
        it stays. A series of another dataset, field or company gives ``lines`` itself.
    """
    if source.dataset != DATASET or not source.symbol.endswith(FIELD):
        return lines
    false = listed().get(source.symbol.removesuffix(FIELD).partition("@")[0])
    if false is None:
        return lines
    return [
        line
        for line in lines
        if (known := line["values"].get(KNOWN)) is None
        or (_filed(known), line["time"][:10]) not in false
    ]
