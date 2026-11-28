"""Point-in-time fundamentals from SEC EDGAR's XBRL company facts (#473).

The SEC's company-facts file holds each value that a company has filed in XBRL. Each value
has its concept, its period, its unit and the date of its filing. :func:`facts` reads one
field of it, such as annual revenue. Each value keeps its filing date, so a value that a
later filing restates is a second vintage. The fetcher (``fetchers.sec_xbrl``) makes each
one public from the day after its filing, as for FRED (#295). A backtest then reads only
what was filed by then (``Store.as_of``).

XBRL filing began in about 2009, so a series has at most that much history. Only
US-dollar values are read.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from typing import Any

# Each field has the us-gaap concepts that carry it, in order of preference. Its flag is True
# for a flow over a period, such as revenue, and False for a balance at one date.
FIELDS: dict[str, tuple[tuple[str, ...], bool]] = {
    "revenue": (
        ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"),
        True,
    ),  # fmt: skip
    "current_assets": (("AssetsCurrent",), False),
    "current_liabilities": (("LiabilitiesCurrent",), False),
    "long_term_debt": (("LongTermDebtNoncurrent", "LongTermDebt"), False),
    "equity": (("StockholdersEquity",), False),
    "eps_diluted": (("EarningsPerShareDiluted",), True),
    "dividends_per_share": (("CommonStockDividendsPerShareDeclared",), True),
}
UNITS = ("USD", "USD/shares")  # the units read: dollars, and dollars per share
YEAR = (350, 380)  # the days of a period that counts as a fiscal year, for a flow


def facts(document: Mapping[str, Any], field: str) -> list[tuple[str, str, float]]:
    """One field's values from a company-facts file, each with the date it was filed.

    A flow is kept only for a period of a year (:data:`YEAR`), so quarterly and
    year-to-date values don't mix in. A balance is a value at one date. Where two of a
    field's concepts give a value for the same period end and filing, the first concept in
    :data:`FIELDS` wins. A later filing that repeats a period's value unchanged, as each
    10-K repeats last year's, is left out. So each value after a period's first is a
    restatement.

    Args:
        document: The parsed JSON of ``data.sec.gov/api/xbrl/companyfacts/CIK##########.json``.
        field: A key of :data:`FIELDS`.

    Returns:
        ``(period end, filing date, value)`` for each first value and each restatement,
        both dates YYYY-MM-DD, sorted by period end and then filing date.

    Raises:
        ValueError: The field isn't one of :data:`FIELDS`.
    """
    if field not in FIELDS:
        raise ValueError(f"unknown field {field!r}: one of {', '.join(FIELDS)}")
    concepts, flow = FIELDS[field]
    gaap = document.get("facts", {}).get("us-gaap", {})
    found: dict[tuple[str, str], float] = {}
    for concept in concepts:
        units = gaap.get(concept, {}).get("units", {})
        for unit in UNITS:
            for fact in units.get(unit, []):
                if flow != ("start" in fact):
                    continue  # a flow needs a period, a balance a single date
                if flow:
                    days = (
                        date.fromisoformat(fact["end"]) - date.fromisoformat(fact["start"])
                    ).days
                    if not YEAR[0] <= days <= YEAR[1]:
                        continue
                found.setdefault((fact["end"], fact["filed"]), float(fact["val"]))
    kept: list[tuple[str, str, float]] = []
    for end, filed, value in sorted((end, filed, value) for (end, filed), value in found.items()):
        if not kept or kept[-1][0] != end or kept[-1][2] != value:
            kept.append((end, filed, value))
    return kept
