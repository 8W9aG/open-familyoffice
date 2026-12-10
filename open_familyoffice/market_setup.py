"""Make a strategy's market ready for its backtest: what :func:`harness.market` doesn't hold.

:func:`harness.strategy_market` reads the closes with :func:`harness.market`, then
:func:`prepared` adds the rest. A strategy's own backtest (:func:`harness.evaluate`) and its
sleeve in a mixed portfolio (:func:`price_sleeves.sleeve`, #1709) trade on that one market.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice import cash, fee_venues, futures, fxcarry, paydates
from open_familyoffice.dividend_tax import net_dividends
from open_familyoffice.feed import Feed
from open_familyoffice.ready import first_ready
from open_familyoffice.units import Registry, Strategy
from open_familyoffice.withholding import source_of

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.harness import Market, Records


def prepared(m: Market, registry: Registry, records: Records, strategy: Strategy, at: datetime,
             regime: str, feed: Feed) -> Market:  # fmt: skip
    """The market from the strategy's first ready bar, with its costs, cash and carry.

    Args:
        m: The tickers' closes, dividends and spreads, from :func:`harness.market`.
        registry: The registry.
        records: Each of the strategy's series' stored lines.
        strategy: The strategy.
        at: When the evaluation is made. Only what was known by then is used.
        regime: The tax regime's code, for the dividends' withholding.
        feed: What the strategy may see at a time, to find its first ready bar.

    Returns:
        The market from the first bar where the rule can hold a position (#1353), with its
        dividends net of tax, the bill rate, the dividends' pay lags, futures' contracts,
        currency pairs' carry (#1081) and each ticker's own venue (#1347).
    """
    tickers = list(strategy.tickers)
    # Trim pre-signal, pre-listing and warm-up bars where the rule cannot hold a position (#1353).
    if start := first_ready(m.times, m.closes, registry, strategy, records, feed):
        m = replace(m, times=m.times[start:])
    sources = {t: source_of(registry.tickers[t]) for t in tickers}
    pays = {t: s for t in tickers for s in registry.tickers[t].sources
            if s.dataset == paydates.DATASET}  # fmt: skip
    m = replace(m, dividends=net_dividends(m.dividends, sources, regime),
                cash=cash.bill_returns(records.get(cash.RISK_FREE, ()), m.times),
                pay_lags={t: paydates.lags(records.get(s, ()), at) for t, s in pays.items()},
                dividend_sources=sources)  # fmt: skip
    m = futures.priced(m, {t: registry.tickers[t].contract for t in tickers})
    m = fxcarry.carried(m, registry, records)  # each pair earns its rates' gap (#1081)
    return fee_venues.venued(m, registry)  # a spot crypto pair pays its exchange's fees (#1347)
