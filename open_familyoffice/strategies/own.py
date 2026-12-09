"""The series that a rule reads from a ticker's own sources: its filings, memberships and views.

Moved from ``strategies`` (#1255), which re-exports each name, so ``strategies.filed`` and
``strategies.XBRL`` still work.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import timedelta

from open_familyoffice import (
    conditions,
    cot,
    cups,
    dcf,
    filings,
    fxcarry,
    gdelt,
    greenwald,
    narrative,
    piotroski,
    wikipedia,
)
from open_familyoffice import earnings as pead
from open_familyoffice.fetchers import backfill
from open_familyoffice.schedule import bar_horizon
from open_familyoffice.spec import (
    EARNINGS,
    earnings_fields,
    events,
    filed_fields,
    indexes,
    insider_fields,
    text_fields,
    uses,
)
from open_familyoffice.units import Registry, Source, Strategy

XBRL = "sec-xbrl"  # a ticker's source here has its CIK, and a rule reads it by field (#828)
EDGAR = "sec-edgar"  # a ticker's source here has its CIK, for 8-K Item 2.02 releases (#915)
INDEX = "index-history"  # a ticker's source here is its index symbol, read by index (#865)
INSIDERS = "sec-insiders"  # a ticker's source here has its CIK, daily Form 4 sums (#908)
TEXT = filings.DATASET  # a ticker's source here, or else its sec-xbrl one, has its CIK (#1255)
NARRATIVE = narrative.DATASET  # a ticker's dated 10-K/8-K DCF inputs (#800)
DAILY_ONLY = (INSIDERS, wikipedia.DATASET, TEXT, NARRATIVE, cot.DATASET)  # daily bars only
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


def _narrative_sources(strategy: Strategy, ciks: list[str]) -> list[Source]:
    """Build ``sec-narrative`` series sources for each CIK when ``narrative`` is used (#800).

    Args:
        strategy: The strategy.
        ciks: Each ticker's ``sec-xbrl`` CIK.

    Returns:
        Narrative series sources, or empty when the rule does not use ``narrative``.
    """
    if not uses(strategy.rule, "narrative"):
        return []
    model_id = strategy.model.id if strategy.model is not None else narrative.DEFAULT_MODEL
    prompt_ver = (
        strategy.model.prompt_version if strategy.model is not None else narrative.DEFAULT_PROMPT
    )
    return [Source(NARRATIVE, narrative.symbol_for(cik, model_id, prompt_ver)) for cik in ciks]


def _ticker_series(registry: Registry, strategy: Strategy) -> list[Source]:
    """Non-filing series read by ``views``, ``emotion``, ``cup``, ``carry``, ``cot`` and regimes.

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
    if uses(strategy.rule, "carry"):
        found += fxcarry.sources(registry, strategy.tickers)
    if reports := sorted(cot.reports_in(strategy.rule)):
        found += cot.sources(strategy.tickers, reports)
    if uses(strategy.rule, "regime") or uses(strategy.rule, "calm"):  # the factors (#1532)
        found += [s for s in conditions.FACTORS if s not in strategy.datasets]
    return found


def filed(registry: Registry, strategy: Strategy) -> list[Source]:
    """The series that a rule reads from its tickers' own sources: filings and memberships.

    These are each ``sec-xbrl`` field of each ticker (#828), each index membership (#865),
    and each ticker's ``sec-insiders`` series (#908). With ``views``, they are also the page
    views of each ticker's Wikipedia article (#1334). With ``emotion``, they are also each
    ticker's ``gdelt`` series (#1986), as with ``overnight_news``, which also reads the batches
    that GDELT served (#2092). With ``cup``, they are also the
    ``international-results`` series of each ticker's team (#1912). With ``carry``, they are
    also the two short rates of each currency pair (:func:`fxcarry.sources`, #1415). With
    ``cot``, they are each ticker's CFTC Commitments of Traders reports (:func:`cot.sources`).
    With ``regime`` or ``calm``, they are also :data:`conditions.FACTORS` that the strategy
    doesn't list in its datasets (#1532).

    Args:
        registry: The registry.
        strategy: The strategy.

    Returns:
        The series, by ticker and then field.
    """
    fields = sorted(
        filed_fields(strategy.rule)
        | (set(greenwald.XBRL_FIELDS) if uses(strategy.rule, "greenwald") else set())
        | (set(dcf.XBRL_FIELDS) if uses(strategy.rule, "narrative") else set())
        | (set(piotroski.XBRL_FIELDS) if uses(strategy.rule, "piotroski") else set())
    )  # a strategy with no rule has none
    ciks = [c for t in strategy.tickers if (c := _own(registry, t, XBRL))]
    found = [Source(XBRL, f"{cik}.{field}") for cik in ciks for field in fields]
    named = sorted(indexes(strategy.rule))
    symbols = [s for t in strategy.tickers if (s := _own(registry, t, INDEX))]
    found += [Source(INDEX, f"{index}.{s}") for s in symbols for index in named]
    if text_fields(strategy.rule):  # each ticker's filing-text measures (#1255)
        tciks = [c for t in strategy.tickers
                 if (c := _own(registry, t, TEXT) or _own(registry, t, XBRL))]  # fmt: skip
        found += [Source(TEXT, cik) for cik in tciks]
    if insider_fields(strategy.rule):
        iciks = [c for t in strategy.tickers if (c := _own(registry, t, INSIDERS))]
        found += [Source(INSIDERS, cik) for cik in iciks]
    found += _ticker_series(registry, strategy)
    found += _narrative_sources(strategy, ciks)
    if earnings_fields(strategy.rule) or EARNINGS in events(strategy.rule):
        eciks = [c for t in strategy.tickers if (c := _own(registry, t, EDGAR))]
        found += [Source(EDGAR, cik) for cik in eciks]
        seen = set(found)
        for cik in ciks:
            src = Source(XBRL, f"{cik}.{pead.EPS_FIELD}")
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
