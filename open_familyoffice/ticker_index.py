"""The tickers' index: a section for each market, and a page for each market (#1364).

``tickers/index.html`` has a section for each market with tickers, in the order of
:data:`MARKET_PAGES`, with its :data:`~unit_index.SHOWN` newest tickers. A market with more
links to its own page, ``tickers/<slug>.html``, which lists all of them, newest first. The
dates, the order and the number shown are the strategies' index's (:mod:`unit_index`).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.pairs import FX
from open_familyoffice.research import reports as ticker_reports
from open_familyoffice.research.reports import FRESH, MISSING, STALE, Coverage, Report
from open_familyoffice.unit_index import INDEX, SHOWN, added, newest, shown
from open_familyoffice.units import ECONOMIC, FUTURES, FUTURES_OPTIONS, OPTIONS

KIND = "tickers"  # the kind whose index this module writes
# How the tickers index shows each market of units.MARKETS (#1364). Each market has the name
# of its page (tickers/<slug>.html), its heading, and one sentence on what it holds. The order
# is the order of the index's sections. The economic series come last: no one can trade them.
MARKET_PAGES = {
    "equities": ("equities", "Equities",
                 "Stocks and the funds that hold them, listed on an exchange."),
    "bonds": ("bonds", "Bonds", "Government and corporate bonds, and the funds that hold them."),
    FX: ("fx", "FX", "Currency pairs: the price of one currency in another."),
    FUTURES: ("futures", "Futures", "Listed futures contracts, joined across their rolls."),
    "commodities": ("commodities", "Commodities",
                    "Metals, energy and crops, through the funds that hold them."),
    "crypto": ("crypto", "Crypto", "Coins and tokens, priced in a currency."),
    OPTIONS: ("options", "Options", "Options on a ticker that is not a future."),
    FUTURES_OPTIONS: ("futures-options", "Futures options", "Options on a futures contract."),
    "sports betting": ("sports-betting", "Sports betting",
                       "Leagues whose matches' outcomes the bookmakers' odds price."),
    "prediction markets": ("prediction-markets", "Prediction markets",
                           "The outcomes of events, priced by a market's contracts."),
    ECONOMIC: ("economic", "Economic series",
               "Series that describe the economy, such as prices, rates and output. No one can "
               "trade them."),
}  # fmt: skip


@dataclass(frozen=True)
class TickerRow:
    """One ticker's line in the tickers' index (#1364, #1706).

    Attributes:
        unit: The ticker.
        added: The time its YAML first landed, ISO 8601, or None.
        report_quarter: Quarter of the ticker's research report (such as ``2026Q4``), or None.
        report_state: ``"fresh"``, ``"stale"`` or ``"missing"``.
    """

    unit: Any
    added: str | None
    report_quarter: str | None = None
    report_state: str = MISSING


@dataclass(frozen=True)
class Market:
    """One market's section of the tickers' index, and its own page (#1364).

    Attributes:
        market: The market, as in ``units.MARKETS``.
        slug: The name of its page: ``tickers/<slug>.html``.
        heading: Its heading.
        about: One sentence on what it holds.
        rows: Every ticker in it, newest first.
    """

    market: str
    slug: str
    heading: str
    about: str
    rows: tuple[TickerRow, ...]

    @property
    def noun(self) -> str:
        """The heading as the counts line writes it: in lower case, unless it is an acronym."""
        return self.heading if self.heading.isupper() else self.heading.lower()

    @property
    def recent(self) -> tuple[TickerRow, ...]:
        """The :data:`SHOWN` newest tickers, which the index shows."""
        return self.rows[:SHOWN]

    @property
    def more(self) -> bool:
        """Whether the market has more tickers than the index shows."""
        return len(self.rows) > SHOWN

    @property
    def coverage(self) -> Coverage:
        """Counts of fresh, stale and missing research reports in this market."""
        states = [r.report_state for r in self.rows]
        return Coverage(states.count(FRESH), states.count(STALE), states.count(MISSING))


def facts(
    units: list[Any],
    root: Path,
    reports: Mapping[str, Report] | None = None,
    now: datetime | None = None,
) -> dict[str, dict[str, Any]]:
    """Each ticker's index row, with its git addition date and research report status.

    Args:
        units: The tickers.
        root: The registry's folder, whose git history dates each ticker.
        reports: Optional loaded research reports by ticker id.
        now: Reference timestamp for staleness; defaults to current UTC time.

    Returns:
        For each ticker's id: ``row``, its :class:`TickerRow`.
    """
    dates = added(root, KIND)
    when = now if now is not None else datetime.now(UTC)
    found_reports = reports or {}
    out: dict[str, dict[str, Any]] = {}
    for unit in units:
        rep = found_reports.get(unit.id)
        st = ticker_reports.state(unit.id, found_reports, when)
        out[unit.id] = {
            "row": TickerRow(unit, dates.get(unit.id), rep.quarter if rep else None, st)
        }
    return out


def pages(units: list[Any], found: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """The tickers' index and a page for each market, with the context their template reads.

    The markets come in the order of ``units.MARKET_PAGES``. A market with no tickers has no
    section and no page (#1364).

    Args:
        units: The tickers.
        found: Their facts (:func:`facts`).

    Returns:
        Each page's path under ``tickers/`` and its context: "view" (:data:`INDEX` or the
        market's slug), "markets" (each :class:`Market` with tickers), "market" (the page's
        :class:`Market`, or None on the index) and "shown".

    Raises:
        ValueError: A ticker's id is the name of one of the pages. The check ignores case,
            because some file systems do, such as macOS's.
    """
    names = {INDEX} | {slug for slug, _, _ in MARKET_PAGES.values()}
    clash = sorted(u.id for u in units if u.id.lower() in names)
    if clash:
        raise ValueError(f"a ticker can't be called {', '.join(clash)}: that page lists them")
    rows = [found[u.id]["row"] for u in units]
    markets = [Market(market, slug, heading, about,
                      tuple(newest([r for r in rows if r.unit.market == market])))
               for market, (slug, heading, about) in MARKET_PAGES.items()]  # fmt: skip
    markets = [m for m in markets if m.rows]
    states = [r.report_state for r in rows]
    report_coverage = Coverage(states.count(FRESH), states.count(STALE), states.count(MISSING))
    common = {"markets": markets, "shown": shown, "report_coverage": report_coverage}
    out = {f"{INDEX}.html": {"view": INDEX, "market": None, **common}}
    for m in markets:
        out[f"{m.slug}.html"] = {"view": m.slug, "market": m, **common}
    return out
