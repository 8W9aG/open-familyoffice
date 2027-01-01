"""The market that a run trades on (:class:`Market`), and its setup for a strategy's backtest.

:func:`harness.strategy_market` reads the closes with :func:`harness.market`, then
:func:`prepared` adds the rest. A strategy's own backtest (:func:`harness.evaluate`) and its
sleeve in a mixed portfolio (:func:`price_sleeves.sleeve`, #1709) trade on that one market.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import date, datetime
from functools import cached_property
from typing import TYPE_CHECKING

from open_familyoffice.costs import a_shares, cash, currency, futures, fxcarry, offer_fees
from open_familyoffice.costs.dividend_tax import kept_shares, net_dividends
from open_familyoffice.data.markets import paydates
from open_familyoffice.fees import venues as fee_venues
from open_familyoffice.overnight import opens
from open_familyoffice.rules.feed import Feed
from open_familyoffice.rules.ready import first_ready
from open_familyoffice.storage.futures_rolls import own_rolls
from open_familyoffice.units import Registry, Strategy
from open_familyoffice.withholding import source_of

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Records


@dataclass(frozen=True)
class Market:
    """The prices that a run trades at, on the share basis of the run's end.

    Attributes:
        times: The times when every ticker has a close, in order.
        closes: Each ticker's close at each of those times.
        dividends: Each ticker's dividends that went ex in each period, by its end time.
        spreads: Each ticker's estimated proportional spread, by month ("YYYY-MM").
        volumes: Each ticker's traded volume at each time it has one (#219).
        cash: The bill return of each period with a known rate, by its end (#461).
        pay_lags: Each ticker's days from ex-date to pay date, by ex-date, where known (#432).
        dividend_sources: Where each ticker's dividends come from (``withholding.source_of``).
        multipliers: Each futures ticker's multiplier, so a fill is charged in contracts (#391).
        rolls: Each futures ticker's estimated roll days, each charged as two fills.
        roll_events: Each futures ticker's contract-level roll events, by bar time (#898).
        roll_bars: Each futures ticker's roll bars from its stated rule, in order, each
            charged as two fills in the period that holds it (``futures_rolls.own_rolls``,
            #2836).
        highs: Each ticker's bar high at each time it has one (#439).
        lows: Each ticker's bar low at each time it has one (#439).
        carry: Each currency pair's carry a period, long, by the period's end, where both its
            rates were known (#1081). Every pair has an entry, and none takes capital.
        fees: Each ticker that pays its own venue's fees, with that venue (#1347).
        fill: One of ``opens.FILLS``: with ``open``, each "close" is the day's open (#2092).
        bar_spreads: Each ticker's proportional spread at each bar with its own quote, which a
            fill pays in place of the month's (``quotes.own_spreads``, #3296).
        replications: The cost of a monthly roll of each options index, as a share of the
            position's value (``rolls.replicated``, #3925).
        borrow: The yearly fee to borrow each ticker that has its own (#4585).
        loans: When each ticker's shares are hard to borrow, and the fee then (``offer_fees``).
        kept: The share of a dividend that a holder keeps, for each ticker with tax withheld. A
            short pays the whole dividend (``dividend_tax.for_side``, #5170).
        halts: The sides that can't trade at each time, for each A share (``a_shares``, #1547).
    """

    times: list[datetime]
    closes: dict[str, dict[datetime, float]]
    dividends: dict[str, dict[datetime, float]]
    spreads: dict[str, dict[str, float]]
    volumes: dict[str, dict[datetime, float]] = field(default_factory=dict)
    cash: dict[datetime, float] = field(default_factory=dict)
    pay_lags: dict[str, dict[date, float]] = field(default_factory=dict)
    dividend_sources: dict[str, str] = field(default_factory=dict)
    multipliers: dict[str, float] = field(default_factory=dict)
    rolls: dict[str, set[date]] = field(default_factory=dict)
    roll_events: dict[str, dict[datetime, futures.Roll]] = field(default_factory=dict)
    roll_bars: dict[str, list[datetime]] = field(default_factory=dict)
    highs: dict[str, dict[datetime, float]] = field(default_factory=dict)
    lows: dict[str, dict[datetime, float]] = field(default_factory=dict)
    carry: dict[str, dict[datetime, float]] = field(default_factory=dict)
    fees: dict[str, str] = field(default_factory=dict)
    fill: str = opens.AT_CLOSE
    bar_spreads: dict[str, dict[datetime, float]] = field(default_factory=dict)
    replications: dict[str, float] = field(default_factory=dict)
    borrow: dict[str, float] = field(default_factory=dict)
    loans: dict[str, list[offer_fees.Loan]] = field(default_factory=dict)
    kept: dict[str, float] = field(default_factory=dict)
    halts: dict[str, a_shares.Halts] = field(default_factory=dict)

    def spread(self, ticker: str, at: datetime) -> float:
        """The spread that a fill pays, as a share of the price.

        Args:
            ticker: The ticker.
            at: The time of the bar that the order fills at.

        Returns:
            The bar's own spread, else the month's, else 0.
        """
        own = self.bar_spreads.get(ticker, {}).get(at)
        return self.spreads[ticker].get(at.strftime("%Y-%m"), 0.0) if own is None else own

    @cached_property
    def reported(self) -> dict[str, datetime]:
        """Each ticker's first time with a volume above 0, from when it reports volume (#2646).

        A bar of 0 from that time on means that nothing traded in it. Before that time, a 0
        means that the source reports no volume. A ticker with no volume above 0, such as a spot
        currency pair, has no entry. Each time is the earliest, so the map reads no future bar.
        """
        return {t: min(k for k, v in vs.items() if v > 0)
                for t, vs in self.volumes.items() if any(v > 0 for v in vs.values())}  # fmt: skip


def withheld(m: Market, sources: dict[str, str], regime: str) -> Market:
    """The market with its dividends net of the tax withheld, and the share that a holder keeps.

    Args:
        m: The market, with gross dividends.
        sources: The country each ticker's dividends come from (``withholding.source_of``).
        regime: The holder's regime.

    Returns:
        The market. A short reads ``kept`` to pay the whole dividend (#5170).
    """
    return replace(m, dividends=net_dividends(m.dividends, sources, regime),
                   kept=kept_shares(sources, regime))  # fmt: skip


def prepared(m: Market, registry: Registry, records: Records, strategy: Strategy, at: datetime,
             regime: str, feed: Feed,
             base: str = currency.BASE) -> Market:  # fmt: skip
    """The market from the strategy's first ready bar, with its costs, cash and carry.

    Args:
        m: The tickers' closes, dividends and spreads, from :func:`harness.market`.
        registry: The registry.
        records: Each of the strategy's series' stored lines.
        strategy: The strategy.
        at: When the evaluation is made. Only what was known by then is used.
        regime: The tax regime's code, for the dividends' withholding.
        feed: What the strategy may see at a time, to find its first ready bar.
        base: The currency of the run's capital (#1547).

    Returns:
        The market from the first bar where the rule can hold a position (#1353), with its
        dividends net of tax, the bill rate, the dividends' pay lags, futures' contracts,
        currency pairs' carry (#1081) and each ticker's own venue (#1347). Its prices are in
        ``base``, and its A shares have the sides that can't trade (#1547).
    """
    tickers = list(strategy.tickers)
    # Trim pre-signal, pre-listing and warm-up bars where the rule cannot hold a position (#1353).
    if start := first_ready(m.times, m.closes, registry, strategy, records, feed):
        m = replace(m, times=m.times[start:])
    sources = {t: source_of(registry.tickers[t]) for t in tickers}
    pays = {t: s for t in tickers for s in registry.tickers[t].sources
            if s.dataset == paydates.DATASET}  # fmt: skip
    m = replace(withheld(m, sources, regime),
                cash=cash.bill_returns(records.get(cash.RISK_FREE, ()), m.times),
                pay_lags={t: paydates.lags(records.get(s, ()), at) for t, s in pays.items()},
                dividend_sources=sources)  # fmt: skip
    m = futures.priced(
        m, {t: registry.tickers[t].contract for t in tickers}, own_rolls(registry, records, tickers)
    )  # a stated rule's rolls (#2836)
    m = a_shares.abroad(m, registry, records, at, base)  # its currency too (#1547)
    m = fxcarry.carried(m, registry, records)  # each pair earns its rates' gap (#1081)
    m = replace(m, loans=offer_fees.loans(registry, records, [strategy], at))  # (#4813)
    return fee_venues.venued(m, registry)  # a spot crypto pair pays its exchange's fees (#1347)
