"""The series that a rule reads from a ticker's own sources: its filings, memberships and views.

Moved from ``strategies`` (#1255), which re-exports each name, so ``strategies.filed`` and
``strategies.XBRL`` still work.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import timedelta

from open_familyoffice.costs import fxcarry
from open_familyoffice.data.filings import earnings as pead
from open_familyoffice.data.filings import (
    filings,
    narrative,
    rights_offerings,
    stale_facts,
    xbrl,
)
from open_familyoffice.data.macro import (
    cot,
    gdelt,
    wikipedia,
)
from open_familyoffice.data.markets import cups
from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.data.markets.options import listing_fees
from open_familyoffice.evaluation import conditions
from open_familyoffice.grammar import fund_reads, listings, own_series
from open_familyoffice.rules import dcf, greenwald, piotroski
from open_familyoffice.rules.feed import Lazy
from open_familyoffice.rules.spec import (
    EARNINGS,
    earnings_fields,
    events,
    filed_fields,
    indexes,
    insider_fields,
    text_fields,
    uses,
)
from open_familyoffice.schedule import bar_horizon
from open_familyoffice.storage import symbol_windows
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Registry, Source, Strategy

XBRL = "sec-xbrl"  # a ticker's source here has its CIK, and a rule reads it by field (#828)
EDGAR = "sec-edgar"  # a ticker's source here has its CIK, for 8-K Item 2.02 releases (#915)
INDEX = "index-history"  # a ticker's source here is its index symbol, read by index (#865)
INSIDERS = "sec-insiders"  # a ticker's source here has its CIK, daily Form 4 sums (#908)
OWNERS = "sec-insider-owners"  # each insider's Form 4 trades, by the sec-insiders CIK (#3385)
FILERS = "sec-13f-filers"  # each 13F filer's opened and closed positions, by CUSIP (#3391)
SIZES = "sec-13f-filer-sizes"  # the same, with increases, cuts, amendments and weights (#3411)
TEXT = filings.DATASET  # a ticker's source here, or else its sec-xbrl one, has its CIK (#1255)
NARRATIVE = narrative.DATASET  # a ticker's dated 10-K/8-K DCF inputs (#800)
DAILY_ONLY = (INSIDERS, OWNERS, FILERS, SIZES, wikipedia.DATASET, TEXT, NARRATIVE, cot.DATASET)
# 15-minute bars kept as hourly, read so at any horizon. pull-gdelt pulls them, not the tick.
HOURLY_ONLY = (gdelt.DATASET,)


def _own(registry: Registry, ticker: str, dataset: str) -> str | None:
    """A ticker's symbol in a dataset, or None when it has no source there.

    Args:
        registry: The registry.
        ticker: The ticker's id.
        dataset: The dataset, such as ``sec-xbrl``, where the symbol is its CIK.

    Returns:
        The symbol.
    """
    return next((s.symbol for s in registry.tickers[ticker].sources if s.dataset == dataset),
                None)  # fmt: skip


def _parts(registry: Registry, ticker: str, dataset: str) -> list[str]:
    """Each symbol of a ticker in a dataset, the earliest window first (#2531).

    A company that a new holding company took over has a CIK for each, each with its window
    of dates (:func:`symbol_windows.symbols`).

    Args:
        registry: The registry.
        ticker: The ticker's id.
        dataset: The dataset, such as ``sec-xbrl``, where each symbol is a CIK.

    Returns:
        The symbols, or none when the ticker has no source there.
    """
    return symbol_windows.symbols(registry.tickers[ticker], dataset)


def _text_parts(registry: Registry, ticker: str) -> list[str]:
    """Each CIK of a ticker's filing text: its ``sec-text`` sources, else its ``sec-xbrl`` ones.

    Args:
        registry: The registry.
        ticker: The ticker's id.

    Returns:
        The CIKs, the earliest window first, or none when the ticker has no CIK.
    """
    return _parts(registry, ticker, TEXT) or _parts(registry, ticker, XBRL)


def _series_of(series: Mapping[Source, list[Bar]], dataset: str, symbols: list[str]) -> list[Bar]:
    """The bars of all the symbols' series in a dataset, joined in time order (#2531, #4333).

    Args:
        series: The series that a run has read.
        dataset: The dataset, such as ``sec-xbrl``.
        symbols: The symbols, the earliest window first (:func:`_parts`).

    Returns:
        The bars, in time order, or none when no symbol has a series. One series is
        returned itself, so the earnings cache still finds it by identity.
    """
    return symbol_windows.joined(
        [bars for s in symbols if (bars := series.get(Source(dataset, s)))]
    )


def _vintages_of(series: Mapping[Source, list[Bar]], dataset: str, symbols: list[str]) -> list[Bar]:
    """Every vintage of all the symbols' series in a dataset, for a reader of the past (#5189).

    Args:
        series: The series that a run has read.
        dataset: The dataset, such as ``sec-xbrl``.
        symbols: The symbols, the earliest window first (:func:`_parts`).

    Returns:
        The vintages (``feed.Lazy.vintages``), one symbol after the other. A map of plain
        lists, as a study builds, holds one vintage of each bar, so it gives its bars.
    """
    if isinstance(series, Lazy):
        return [b for s in symbols for b in series.vintages(Source(dataset, s))]
    return _series_of(series, dataset, symbols)


def _narrative_sources(strategy: Strategy, ciks: list[str]) -> list[Source]:
    """Build ``sec-narrative`` series sources for each CIK when ``narrative`` is used (#800).

    Args:
        strategy: The strategy.
        ciks: Each ticker's ``sec-xbrl`` CIKs. A narrative series is named by the CIK without
            its window.

    Returns:
        Narrative series sources, or empty when the rule does not use ``narrative``.
    """
    if not uses(strategy.rule, "narrative"):
        return []
    model_id = strategy.model.id if strategy.model is not None else narrative.DEFAULT_MODEL
    prompt_ver = (
        strategy.model.prompt_version if strategy.model is not None else narrative.DEFAULT_PROMPT
    )
    return [Source(NARRATIVE, narrative.symbol_for(symbol_windows.window(cik)[0], model_id,
                                                   prompt_ver)) for cik in ciks]  # fmt: skip


def _ticker_series(registry: Registry, strategy: Strategy) -> list[Source]:
    """Non-filing series that a rule reads, such as ``views``, ``nav``, ``carry`` and ``cot``.

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The series, in operator order.
    """
    found: list[Source] = []
    if uses(strategy.rule, "views"):
        found = [
            Source(wikipedia.DATASET, title)
            for t in strategy.tickers
            if (title := registry.tickers[t].wikipedia)
        ]
    if uses(strategy.rule, "emotion"):  # each ticker's news emotion counts (#1986)
        found += [Source(gdelt.DATASET, t) for t in strategy.tickers]
    if uses(strategy.rule, "overnight_news"):  # the news counts, and the batches served (#2092)
        found += [Source(gdelt.DATASET, t) for t in (*strategy.tickers, gdelt.ALL)
                  if Source(gdelt.DATASET, t) not in found]  # fmt: skip
    if uses(strategy.rule, "cup"):  # each ticker's national team's cup matches (#1912)
        teams = [n for t in strategy.tickers if (n := registry.tickers[t].team)]
        found += [Source(cups.DATASET, cups.slug(n)) for n in teams]
    if uses(strategy.rule, "nav"):  # each fund's net asset value (#4585)
        found += [Source(fund_reads.DATASET, fund_reads.symbol(t)) for t in strategy.tickers]
    if uses(strategy.rule, "offering"):  # every issuer's rights offerings (#4813)
        found.append(Source(EDGAR, rights_offerings.SYMBOL))
    if uses(strategy.rule, "listing"):  # each new stock's fee to borrow (#4865)
        found += [Source(listing_fees.DATASET, symbol) for t in strategy.tickers
                  for symbol in listings.sources(registry, t)]  # fmt: skip
    if uses(strategy.rule, "carry"):
        found += fxcarry.sources(registry, strategy.tickers)
    if reports := sorted(cot.reports_in(strategy.rule)):
        found += cot.sources(strategy.tickers, reports)
    if uses(strategy.rule, own_series.REAL):  # each pair's real effective exchange rate (#5079)
        found += own_series.sources(registry, strategy.tickers)
    if uses(strategy.rule, "regime") or uses(strategy.rule, "calm"):  # the factors (#1532)
        found += [s for s in conditions.FACTORS if s not in strategy.datasets]
    return found


def _xbrl_symbols(registry: Registry, ticker: str, field: str) -> list[str]:
    """The ``sec-xbrl`` symbols for one ticker and field, with its class (#4565, #2723).

    Args:
        registry: The registry.
        ticker: The ticker's id.
        field: One of ``xbrl.NAMES``.

    Returns:
        One symbol per CIK window, by its ``share_class`` and ``share_count`` (:func:`xbrl.symbol`).
    """
    info = registry.tickers[ticker]
    return [
        xbrl.symbol(cik, field, info.share_class, info.share_count)
        for cik in _parts(registry, ticker, XBRL)
    ]


def _xbrl_sources(
    registry: Registry, tickers: Sequence[str], fields: Sequence[str]
) -> list[Source]:
    """Build ``sec-xbrl`` sources for each ticker's CIKs and fields, as :func:`_xbrl_symbols`.

    Args:
        registry: The registry.
        tickers: Ticker ids.
        fields: ``sec-xbrl`` field names.

    Returns:
        The ``sec-xbrl`` sources in ticker, CIK, field order.
    """
    return [
        Source(XBRL, xbrl.symbol(cik, field, info.share_class, info.share_count))
        for t, info in ((t, registry.tickers[t]) for t in tickers)
        for cik in _parts(registry, t, XBRL)
        for field in fields
    ]


def filed(registry: Registry, strategy: Strategy) -> list[Source]:
    """The series that a rule reads from its tickers' own sources: filings and memberships.

    These are each ``sec-xbrl`` field of each ticker (#828), with the company's assets, which
    show whether a field is stale (:func:`stale_facts.current`). They are also each index
    membership (#865),
    and each ticker's ``sec-insiders`` series (#908). With ``copied``, they are also each
    ticker's ``sec-insider-owners`` series (#3385). With ``followed``, they are also each
    ticker's ``sec-13f-filers`` series (#3391), or its ``sec-13f-filer-sizes`` series with
    ``events`` or ``weight`` (#3411). With ``views``, they are also the page
    views of each ticker's Wikipedia article (#1334). With ``emotion``, they are also each
    ticker's ``gdelt`` series (#1986), as with ``overnight_news``, which also reads the batches
    that GDELT served (#2092). With ``cup``, they are also the
    ``international-results`` series of each ticker's team (#1912). With ``carry``, they are
    also the two short rates of each currency pair (:func:`fxcarry.sources`, #1415). With
    ``cot``, they are each ticker's CFTC Commitments of Traders reports (:func:`cot.sources`).
    With ``real_exchange_rate``, they are each pair's series of that name (#5079).
    With ``regime`` or ``calm``, they are also :data:`conditions.FACTORS` that the strategy
    doesn't list in its datasets (#1532).

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The series, by ticker and then field.
    """
    named_fields = filed_fields(strategy.rule)
    fields = sorted(
        named_fields
        | ({stale_facts.CLOCK} if named_fields else set())
        | (set(greenwald.XBRL_FIELDS) if uses(strategy.rule, "greenwald") else set())
        | (set(dcf.XBRL_FIELDS) if uses(strategy.rule, "narrative") else set())
        | (set(piotroski.XBRL_FIELDS) if uses(strategy.rule, "piotroski") else set())
    )  # a strategy with no rule has none
    ciks = [c for t in strategy.tickers for c in _parts(registry, t, XBRL)]
    found = _xbrl_sources(registry, strategy.tickers, fields)
    named = sorted(indexes(strategy.rule))
    symbols = [s for t in strategy.tickers if (s := _own(registry, t, INDEX))]
    found += [Source(INDEX, f"{index}.{s}") for s in symbols for index in named]
    if text_fields(strategy.rule):  # each ticker's filing-text measures (#1255)
        tciks = [c for t in strategy.tickers for c in _text_parts(registry, t)]
        found += [Source(TEXT, cik) for cik in tciks]
    iciks = [c for t in strategy.tickers for c in _parts(registry, t, INSIDERS)]
    if insider_fields(strategy.rule):
        found += [Source(INSIDERS, cik) for cik in iciks]
    if uses(strategy.rule, "copied"):  # each insider's trades, by the same CIKs (#3385)
        found += [Source(OWNERS, cik) for cik in iciks]
    if uses(strategy.rule, "followed"):  # each 13F filer's positions, by CUSIP (#3391, #3411)
        from open_familyoffice.grammar.filer_reads import datasets

        found += [Source(d, c) for d in sorted(datasets(strategy.rule))
                  for t in strategy.tickers for c in _parts(registry, t, d)]  # fmt: skip
    found += _ticker_series(registry, strategy)
    found += _narrative_sources(strategy, ciks)
    if earnings_fields(strategy.rule) or EARNINGS in events(strategy.rule):
        eciks = [c for t in strategy.tickers for c in _parts(registry, t, EDGAR)]
        found += [Source(EDGAR, cik) for cik in eciks]
        seen = set(found)
        for src in _xbrl_sources(registry, strategy.tickers, (pead.EPS_FIELD,)):
            if src not in seen:
                found.append(src)
                seen.add(src)
    return found


def _ticker_delays(registry: Registry,
                  held: Sequence[Strategy]) -> dict[str, timedelta | None]:  # fmt: skip
    """Each held ticker's back-fill delay, at the bars that its strategy reads it (#1229).

    An hourly strategy reads hourly bars (``schedule.bar_horizon``), and an hourly Yahoo bar
    is public at its close (``fetchers.backfill``). The other strategies read daily bars.

    Args:
        registry: The registry.
        held: The strategies.

    Returns:
        The delay of each ticker's first source, by ticker. None where its dataset has none.
    """
    out = {}
    for s in held:
        delays = backfill(bar_horizon(s.horizon))
        for t in s.tickers:
            out[t] = delays.get(registry.tickers[t].price(bar_horizon(s.horizon)).dataset)
    return out
