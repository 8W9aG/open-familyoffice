"""Interpreter rule-input adapter for ``piotroski(field[, bm_quantile])`` (#811)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any, cast

from open_familyoffice.data.filings import xbrl
from open_familyoffice.data.markets.fetchers import BACKFILL
from open_familyoffice.rules import piotroski
from open_familyoffice.rules.feed import Lazy
from open_familyoffice.rules.spec import PIOTROSKI_FIELDS as FIELDS
from open_familyoffice.rules.spec import Parameters, SpecError
from open_familyoffice.storage.symbol_windows import joined, symbols
from open_familyoffice.store.records import known_times
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Registry, Source

if TYPE_CHECKING:
    from open_familyoffice.rules.interpreter_context import Context
    from open_familyoffice.strategies import Data

CUTOFF_FIELDS = ("bm_cutoff", "cheap")


def check_params(args: Mapping[str, Any], parameters: Parameters, where: str) -> None:
    """Validate ``piotroski`` node parameters for :mod:`open_familyoffice.rules.spec`.

    Args:
        args: Node fields (``field`` and optional ``bm_quantile``).
        parameters: Strategy parameters mapping.
        where: Node path for error messages.

    Raises:
        SpecError: ``bm_quantile`` is missing for a cutoff field, or lies outside ``(0, 1)``.
    """
    if args["field"] in CUTOFF_FIELDS and "bm_quantile" not in args:
        raise SpecError(f"{where}.piotroski: {args['field']} requires bm_quantile")
    if "bm_quantile" in args:
        q = float(parameters[args["bm_quantile"]])
        if not math.isfinite(q) or not 0.0 < q < 1.0:
            raise SpecError(
                f"{where}.piotroski.bm_quantile: {args['bm_quantile']} must be in (0, 1)"
            )


def _prior_year_cutoff(ctx: Context, bm_quantile: float) -> float | None:
    """Compute and cache the prior year's cross-sectional BM quantile across ``ctx.tickers``.

    Args:
        ctx: Interpreter reading context at the current rebalance.
        bm_quantile: Quantile in ``(0, 1)`` (0.80 for top quintile).

    Returns:
        Prior-year BM cutoff, or None when no ticker had positive BM a year earlier.
    """
    key = ("piotroski_cutoff", str(bm_quantile))  # pragma: no mutate, equivalent: cache key
    if key in ctx.arrays:
        return ctx.arrays[key]  # type: ignore[no-any-return]
    now = ctx.now
    if now is None:
        stamps = [piotroski.bar_ts(b) for t in ctx.tickers for b in ctx.data.ticker(t)[-1:]]
        if not stamps:
            ctx.arrays[key] = None
            return None
        now = datetime.fromtimestamp(max(stamps), UTC)
    prior = now - timedelta(days=piotroski.PRIOR_YEAR_DAYS)
    # A company can restate a period later, so read each one's value of that time (#5155). The
    # share counts stay on the basis of today's closes, as the year-ago close does (#2311).
    data = cast("Data", ctx.data)
    then = replace(data, series=cast(Lazy, data.series).before(prior))
    bms: list[float] = []
    for ticker in ctx.tickers:
        bm = piotroski.book_to_market_as_of(
            then.filed(ticker, "equity"),
            then.filed(ticker, "shares_outstanding"),
            then.filed(ticker, "shares_diluted"),
            ctx.data.ticker(ticker),
            prior,
        )
        if bm is not None:
            bms.append(bm)
    cutoff = piotroski.quantile(bms, bm_quantile)
    ctx.arrays[key] = cutoff
    return cutoff


def field_value(result: piotroski.Score, field: str, cutoff: float | None = None) -> float | None:
    """Extract one rule field from a :class:`piotroski.Score`.

    Args:
        result: Evaluated Piotroski score for one ticker.
        field: One of :data:`FIELDS`.
        cutoff: Prior-year book-to-market cutoff, required for ``bm_cutoff`` and ``cheap``.

    Returns:
        Numeric value, or None when that field is unavailable.

    Raises:
        ValueError: ``field`` is not in :data:`FIELDS`.
    """
    if field == "score":
        return float(result.score)
    if field == "bm":
        return result.book_to_market
    if field == "market_cap":
        return result.market_cap
    if field == "bm_cutoff":
        return cutoff
    if field == "cheap":
        if result.book_to_market is None or cutoff is None:
            return None
        return float(result.book_to_market > 0.0 and result.book_to_market >= cutoff)
    raise ValueError(f"unknown piotroski field {field!r}: one of {', '.join(FIELDS)}")


def read(ctx: Context, args: Mapping[str, Any]) -> list[float]:
    """Read one ``piotroski`` rule input on ``ctx``'s current ticker (#811).

    Args:
        ctx: Interpreter reading context at the current rebalance.
        args: Node fields: ``field`` and optional ``bm_quantile``.

    Returns:
        One-element list holding the field's value, or empty when unavailable.
    """
    field = args["field"]
    cutoff = (
        _prior_year_cutoff(ctx, ctx.number(args["bm_quantile"])) if field in CUTOFF_FIELDS else None
    )
    if field == "bm_cutoff":
        return [] if cutoff is None else [cutoff]
    key = ("piotroski_score", ctx.ticker)  # pragma: no mutate, equivalent: cache key
    if key not in ctx.arrays:
        by_field = {fld: ctx.data.filed(ctx.ticker, fld) for fld in piotroski.XBRL_FIELDS}
        ctx.arrays[key] = piotroski.evaluate(
            by_field, ticker=ctx.ticker, price_bars=ctx.data.ticker(ctx.ticker)
        )
    result: piotroski.Score | None = ctx.arrays[key]
    if result is None:
        return []
    val = field_value(result, field, cutoff)
    return [] if val is None else [val]


RecordCache = dict[Source, list[tuple[float, dict[str, Any]]]]


def bars_as_of(
    store: Store,
    source: Source,
    at: datetime,
    cache: RecordCache | None = None,
) -> list[Bar]:
    """Read ``source`` as known at ``at``, applying ``fetchers.BACKFILL`` delays.

    Args:
        store: Local observation store.
        source: Dataset and symbol to read.
        at: Point-in-time cutoff (timezone-aware).
        cache: Optional cache of precomputed ``known_times`` keyed by :class:`Source`.

    Returns:
        Sorted list of :class:`Bar` objects visible at ``at``.
    """
    if cache is not None and source in cache:  # pragma: no mutate, equivalent: cache hit
        timed = cache[source]
    else:
        timed = known_times(store.records(source), BACKFILL.get(source.dataset))
        if cache is not None:
            cache[source] = timed
    cutoff = at.timestamp()
    latest: dict[str, tuple[float, dict[str, float]]] = {}
    for seen_ts, line in timed:
        if seen_ts <= cutoff:
            t = line["time"]
            if t not in latest or seen_ts >= latest[t][0]:
                latest[t] = (seen_ts, line["values"])
    return [Bar(t, latest[t][1]) for t in sorted(latest)]


def screen(
    store: Store,
    registry: Registry,
    tickers: Sequence[str],
    at: datetime,
    *,
    bm_quantile: float = piotroski.DEFAULT_BM_QUANTILE,
    cache: RecordCache | None = None,
) -> tuple[list[piotroski.Score], float | None]:
    """Run Piotroski's F-score screen across ``tickers`` using only data known at ``at``.

    Args:
        store: Local observation store holding ``sec-xbrl`` and price series.
        registry: Loaded registry mapping tickers to their ``sec-xbrl`` CIK and price source.
        tickers: Ticker ids to evaluate.
        at: Point-in-time cutoff (timezone-aware).
        bm_quantile: Prior-year book-to-market quantile defining the cheap universe (0.80).
        cache: Optional raw-record cache shared across historical rebalance dates.

    Returns:
        ``(rows, prior_bm_cutoff)`` sorted by ticker with ``cheap`` and ``size_tercile`` set.
    """
    prior = at - timedelta(days=piotroski.PRIOR_YEAR_DAYS)
    prior_bms: list[float] = []
    rows: list[piotroski.Score] = []
    # Read each ticker's filings and prices with backfill delays for historical cutoffs.
    for ticker in sorted(tickers):
        if ticker not in registry.tickers:
            continue
        info = registry.tickers[ticker]
        ciks = symbols(info, "sec-xbrl")  # a CIK for each dated window (#2531)
        if not ciks:
            continue
        by_field, then = (
            {f: joined([bars_as_of(store, Source("sec-xbrl", xbrl.symbol(
                cik, f, info.share_class, info.share_count)),
                                   when, cache) for cik in ciks])  # pragma: no mutate
             for f in fields}
            for when, fields in ((at, piotroski.XBRL_FIELDS), (prior, piotroski.BOOK_FIELDS))
        )  # fmt: skip
        p_src = info.sources[0] if info.sources else None  # pragma: no mutate, units needs one
        price_bars = bars_as_of(store, p_src, at, cache) if p_src else []  # pragma: no mutate
        bm_prev = piotroski.book_to_market_as_of(
            then["equity"], then["shares_outstanding"], then["shares_diluted"],
            price_bars, prior,
        )  # fmt: skip
        if bm_prev is not None:
            prior_bms.append(bm_prev)
        result = piotroski.evaluate(by_field, ticker=ticker, price_bars=price_bars)
        if result is not None:
            rows.append(result)
    cutoff = piotroski.quantile(prior_bms, bm_quantile)
    marked = [
        replace(r, cheap=(None if r.book_to_market is None or cutoff is None
                          else r.book_to_market > 0.0 and r.book_to_market >= cutoff))
        for r in rows
    ]  # fmt: skip
    return piotroski.assign_size_terciles(marked), cutoff
