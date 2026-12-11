"""The net income vintages that came from a proxy statement, left out of each read (#2695).

A proxy statement's pay-versus-performance table tags net income for five years. Before #2695,
``xbrl.facts`` read those facts as restatements. Some are in thousands or millions, such as
Schwab's 8,852,000 for 2025 in place of 8,852,000,000. Others round the 10-K's value, or give an
adjusted figure. ``xbrl.facts`` now leaves out a proxy's facts (``xbrl.PROXY_FORMS``). A store
that an earlier pull filled still holds them, and a pull never rewrites a stored value. So
``Store.records`` leaves these lines out too. Then every store gives the same run.

The evidence is each company's companyfacts file, read on 2026-12-11. For each CIK in the
backtest stores, a scan compared ``xbrl.series`` before and after the change. Only these
companies' ``net_income`` changed, and each by the facts of one filing: its DEF 14A or PRE 14A.
No other ``NetIncomeLoss`` or ``ProfitLoss`` fact of these companies has the same filing date.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta
from typing import TYPE_CHECKING, Any

from open_familyoffice.records import KNOWN

if TYPE_CHECKING:
    from open_familyoffice.units import Source

DATASET = "sec-xbrl"  # the dataset of every proxy vintage
FIELD = "net_income"  # the only field that a proxy changed
# Each company's proxy, by CIK: the date of its filing.
PROXIES: dict[str, str] = {
    "16732": "2026-10-07",  # Campbell's.
    "18230": "2026-04-30",  # Caterpillar.
    "19617": "2026-04-06",  # JPMorgan Chase.
    "63908": "2026-04-07",  # McDonald's.
    "80424": "2026-08-28",  # Procter & Gamble.
    "93410": "2026-04-07",  # Chevron.
    "97745": "2026-04-07",  # Thermo Fisher Scientific.
    "109198": "2026-04-30",  # TJX.
    "310158": "2026-04-08",  # Merck.
    "316709": "2026-04-06",  # Charles Schwab: in thousands.
    "354950": "2026-04-07",  # Home Depot.
    "731766": "2026-04-21",  # UnitedHealth.
    "732712": "2026-04-06",  # Verizon.
    "773840": "2026-04-10",  # Honeywell.
    "831259": "2026-04-23",  # Freeport-McMoRan: adjusted.
    "875045": "2026-04-28",  # Biogen.
    "899051": "2026-04-10",  # Allstate.
    "1048911": "2026-08-17",  # FedEx: in millions.
    "1065280": "2026-04-16",  # Netflix.
    "1075531": "2026-04-10",  # Booking Holdings (PRE 14A).
    "1090012": "2026-05-28",  # Devon Energy.
    "1099219": "2026-04-29",  # MetLife: adjusted.
    "1166691": "2026-04-24",  # Comcast.
    "1318605": "2026-10-19",  # Tesla.
    "1327567": "2026-10-27",  # Palo Alto Networks.
    "1341439": "2026-09-25",  # Oracle.
    "1467858": "2026-04-20",  # General Motors.
    "1571996": "2026-05-04",  # Dell Technologies (PRE 14A).
    "1596532": "2026-04-16",  # Arista Networks: in millions.
    "1613103": "2026-08-17",  # Medtronic: in millions.
    "1666700": "2026-04-10",  # DuPont.
    "1841666": "2026-04-09",  # APA.
    "2012383": "2026-04-10",  # BlackRock.
}


def _known(filed: str) -> float:
    """When the fetcher makes a filing's values public: 00:00 UTC on the next day.

    This is ``fetchers.fred_known``, which the fetcher gives each value.

    Args:
        filed: The filing date, YYYY-MM-DD.

    Returns:
        The time, in seconds since 1970.
    """
    day = date.fromisoformat(filed) + timedelta(days=1)
    return datetime.combine(day, time(), UTC).timestamp()


_KNOWN = {cik: _known(filed) for cik, filed in PROXIES.items()}


def without(source: Source, lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The lines of a series, with no vintage from a proxy in :data:`PROXIES`.

    Args:
        source: The series. Its symbol is ``<CIK>.<field>``, and the CIK can have a window.
        lines: Its lines, in the order the tick wrote them.

    Returns:
        The other lines, in the same order. A series of another field, dataset or company
        gives ``lines`` itself.
    """
    head, _, field = source.symbol.rpartition(".")
    known = _KNOWN.get(head.partition("@")[0])
    if source.dataset != DATASET or field != FIELD or known is None:
        return lines
    return [line for line in lines if line["values"].get(KNOWN) != known]
