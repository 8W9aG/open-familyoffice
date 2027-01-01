"""The share counts that a store holds from before the fetcher dropped them (#2532).

``xbrl.facts`` leaves out a share count below its ``xbrl.share_floor``: a count that a filer
tagged in thousands or millions, or a placeholder. A store that an earlier pull filled still
holds such a count, and a pull never rewrites a stored value. So ``Store.records`` leaves
these lines out too. Then every store gives the same run.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from open_familyoffice.data.filings import xbrl

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "sec-xbrl"  # the dataset of the share counts


def without(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a series, with no share count below its ``xbrl.share_floor``.

    Args:
        source: The series. Its symbol is ``<CIK>.<field>``, and the CIK can have a window.
        lines: Its lines, in the order the tick wrote them.

    Returns:
        The other lines, in the same order. A series that is not a share count gives
        ``lines`` itself.
    """
    head, _, field = source.symbol.rpartition(".")
    if source.dataset != DATASET or field not in xbrl.SHARE_COUNTS:
        return lines
    least = xbrl.share_floor(head.partition("@")[0], field)
    return [line for line in lines if line["values"]["value"] >= least]
