"""The tickers' index: a section for each market, and a page for each market (#1364).

``tickers/index.html`` has a section for each market with tickers, in the order of
:data:`MARKET_PAGES`, with its :data:`~unit_index.SHOWN` newest tickers. A market with more
links to its own page, ``tickers/<slug>.html``, which lists all of them, newest first. The
dates, the order and the number shown are the strategies' index's (:mod:`unit_index`).

A market's page also lists the strategies that hold one of its tickers, by net Sharpe ratio
(#3715). No one can trade an economic series, so that page lists the strategies that read one.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.costs.pairs import FX
from open_familyoffice.research import reports as ticker_reports
from open_familyoffice.research.reports import FRESH, MISSING, STALE, Coverage, Report
from open_familyoffice.research.ticker_units import by_sharpe, touches
from open_familyoffice.site import labels
from open_familyoffice.site.unit_index import INDEX, SHOWN, Row, added, metric_text, newest, shown
from open_familyoffice.units import (
    ART,
    ECONOMIC,
    FUTURES,
    FUTURES_OPTIONS,
    MEMECOINS,
    NFT,
    OPTIONS,
    REAL_ESTATE,
    UNREPORTED,
    UNTRADED,
)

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
    REAL_ESTATE: ("real-estate", "Real estate",
                  "Funds that hold listed property firms (REITs), and the prices of homes. No "
                  "strategy can hold a home."),
    "crypto": ("crypto", "Crypto", "Coins and tokens, priced in a currency."),
    OPTIONS: ("options", "Options", "Options on a ticker that is not a future."),
    FUTURES_OPTIONS: ("futures-options", "Futures options", "Options on a futures contract."),
    "sports betting": ("sports-betting", "Sports betting",
                       "Leagues whose matches' outcomes the bookmakers' odds price."),
    "prediction markets": ("prediction-markets", "Prediction markets",
                           "The outcomes of events, priced by a market's contracts."),
    # Not "art": the stock ART has that page.
    ART: ("artworks", "Art", "Shares in one painting each, from their offering to its sale. No "
                             "strategy can hold them."),
    NFT: ("nft", "NFT collections", "Collections of tokens on Ethereum, from their sales on its "
                                    "marketplaces. No strategy can hold them."),
    MEMECOINS: ("memecoins", "Memecoins", "Launchpads where anyone can make a token, and what "
                                          "became of the tokens. No strategy can hold them."),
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
        strategies: The strategies on it (:func:`strategies_on`), by net Sharpe ratio (#3715).
    """

    market: str
    slug: str
    heading: str
    about: str
    rows: tuple[TickerRow, ...]
    strategies: tuple[Row, ...] = ()

    @property
    def tradable(self) -> bool:
        """Whether strategies can hold its tickers. They can only read the others."""
        return self.market not in UNTRADED

    @property
    def reported(self) -> bool:
        """Whether its tickers get research reports. See :data:`units.UNREPORTED`."""
        return self.market not in UNREPORTED

    @property
    def noun(self) -> str:
        """The heading as the counts line writes it: in lower case, but for an acronym."""
        return " ".join(w if w.isupper() else w.lower() for w in self.heading.split())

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
        now: Reference timestamp for staleness. Defaults to current UTC time.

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


def strategies_on(market: str, tickers: list[Any], strategies: list[Row]) -> tuple[Row, ...]:
    """The strategies on a market's page, by net Sharpe ratio (#3715).

    Args:
        market: The market, as in ``units.MARKETS``.
        tickers: The market's tickers.
        strategies: Every strategy's index row.

    Returns:
        The rows of the strategies that hold at least one of the tickers, in the order of
        :func:`~research.ticker_units.by_sharpe`. For a market in ``units.UNTRADED``, the rows of
        the strategies that read at least one of them.
    """
    if market in UNTRADED:
        on = [r for r in strategies if any(touches(r.unit, t) for t in tickers)]
    else:
        ids = {t.id for t in tickers}
        on = [r for r in strategies if not ids.isdisjoint(r.unit.tickers)]
    return tuple(by_sharpe(on))


def pages(
    units: list[Any], found: dict[str, dict[str, Any]], strategies: list[Row]
) -> dict[str, dict[str, Any]]:
    """The tickers' index and a page for each market, with the context their template reads.

    The markets come in the order of ``units.MARKET_PAGES``. A market with no tickers has no
    section and no page (#1364).

    Args:
        units: The tickers.
        found: Their facts (:func:`facts`).
        strategies: Every strategy's index row (:func:`unit_index.facts`).

    Returns:
        Each page's path under ``tickers/`` and its context: "view" (:data:`INDEX` or the
        market's slug), "markets" (each :class:`Market` with tickers), "market" (the page's
        :class:`Market`, or None on the index). Also "best" (:data:`SHOWN`, the strategies
        shown first), and the formats that the tables read.

    Raises:
        ValueError: A ticker's id is the name of one of the pages. The check ignores case,
            because some file systems do, such as macOS's.
    """
    names = {INDEX} | {slug for slug, _, _ in MARKET_PAGES.values()}
    clash = sorted(u.id for u in units if u.id.lower() in names)
    if clash:
        raise ValueError(f"a ticker can't be called {', '.join(clash)}: that page lists them")
    rows = [found[u.id]["row"] for u in units]
    markets = []
    for market, (slug, heading, about) in MARKET_PAGES.items():
        own = newest([r for r in rows if r.unit.market == market])
        if own:
            on = strategies_on(market, [r.unit for r in own], strategies)
            markets.append(Market(market, slug, heading, about, tuple(own), on))
    # No research draw picks a painting, so a painting with no report isn't missing one (#1710).
    states = [r.report_state for r in rows if r.unit.market not in UNREPORTED]
    report_coverage = Coverage(states.count(FRESH), states.count(STALE), states.count(MISSING))
    common = {"markets": markets, "report_coverage": report_coverage, "best": SHOWN,
              "shown": shown, "metric_label": labels.label, "metric_text": metric_text}  # fmt: skip
    out = {f"{INDEX}.html": {"view": INDEX, "market": None, **common}}
    for m in markets:
        out[f"{m.slug}.html"] = {"view": m.slug, "market": m, **common}
    return out
