"""Convert a run's prices to one currency, at each trading date's rate (#1547).

A ticker's bars are in its own currency. The harness holds one amount of capital, in
:data:`BASE` by default. So a share quoted in another currency is worth its price times the
rate, and its return includes the rate's move. :func:`converted` puts the market's prices and
dividends in the run's currency. A rule still reads the ticker's own bars, in its own currency.

The rate of a date is the Federal Reserve's noon rate in New York (:data:`RATES`). A date with
no rate, such as a US holiday, takes the last one before it. The Fed publishes a week's
rates on the next Monday. So the last days of a run can have a rate a week old. The rate only
values the holding, and no rule sees it.

Only an asset that is bought with cash is converted (:data:`FUNDED`). A currency pair and a
future post no capital here, and a bet is in its bookmaker's currency.
"""

from __future__ import annotations

import bisect
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice.data.markets.align import trading_date
from open_familyoffice.fields import RegistryError

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Market
    from open_familyoffice.units import Registry, Source, Strategy, Ticker

BASE = "USD"  # the currency of a run's capital, unless its settings name another


@dataclass(frozen=True)
class Rate:
    """Where a currency's rate comes from.

    Attributes:
        ticker: The ticker of the Federal Reserve's rate.
        per_dollar: From a value of that series, the units of the currency to one US dollar.
    """

    ticker: str
    per_dollar: Callable[[float], float]


# Each other currency's rate. The Fed quotes the yuan to one dollar, and the dollars to one pound
# or one euro. London quotes some shares in pence, which its exchange calls GBX (#4569, #4599).
RATES = {
    "CNY": Rate("DEXCHUS", lambda yuan: yuan),
    "EUR": Rate("DEXUSEU", lambda dollars: 1 / dollars),
    "GBP": Rate("DEXUSUK", lambda dollars: 1 / dollars),
    "GBX": Rate("DEXUSUK", lambda dollars: 100 / dollars),
}
CAPITAL = ("CNY", "EUR", "GBP")  # the currencies that a run's capital can have, beside BASE
# The markets whose assets cost cash.
FUNDED = ("equities", "bonds", "commodities", "real estate", "crypto")


def foreign(ticker: Ticker) -> bool:
    """Whether a ticker is an asset bought with cash that is quoted in another currency.

    Args:
        ticker: The ticker.

    Returns:
        True for a tradable ticker of :data:`FUNDED` whose currency isn't :data:`BASE`.
    """
    return ticker.tradable and ticker.market in FUNDED and ticker.currency != BASE


def sources(registry: Registry, tickers: Iterable[str]) -> list[Source]:
    """The rate series that the conversion of some tickers needs, each once.

    Args:
        registry: The registry.
        tickers: Ticker ids.

    Returns:
        The first source of each currency's rate ticker, in the tickers' order.
    """
    named = [registry.tickers[t] for t in tickers]
    found = [registry.tickers[RATES[t.currency].ticker].sources[0] for t in named if foreign(t)]
    return list(dict.fromkeys(found))


def check(registry: Registry, strategy: Strategy) -> None:
    """Check that each currency of a strategy's tickers can be converted, and that none is live.

    The paper ledger keeps each ticker's price in its own currency, so it would leave the
    rate's move out of the return.

    Args:
        registry: The registry.
        strategy: The strategy.

    Raises:
        RegistryError: A currency has no rate in :data:`RATES`, or a live strategy holds a
            ticker in another currency.
    """
    held = [t for t in strategy.tickers if foreign(registry.tickers[t])]
    if missing := [t for t in held if registry.tickers[t].currency not in RATES]:
        raise RegistryError(f"strategies/{strategy.id}: no rate converts the currency of "
                            f"{', '.join(missing)}: add it to costs.currency.RATES")  # fmt: skip
    if held and strategy.status == "live":
        raise RegistryError(f"strategies/{strategy.id}: it can't be live: the paper ledger "
                            f"doesn't convert the currency of {', '.join(held)}")  # fmt: skip


def _per_dollar(registry: Registry, records: Mapping[Source, Sequence[dict[str, Any]]],
                currency: str, at: datetime) -> tuple[list[date], list[float]]:  # fmt: skip
    """A currency's units to one US dollar, by date, as known at a time.

    Args:
        registry: The registry.
        records: Each series' stored lines.
        currency: A currency of :data:`RATES`.
        at: When the evaluation is made.

    Returns:
        The dates, in order, and the rate of each.

    Raises:
        ValueError: The records have no rate of the currency.
    """
    from open_familyoffice.store.records import known_lines  # the store reads units

    rate = RATES[currency]
    source = registry.tickers[rate.ticker].sources[0]
    known = sorted(known_lines(list(records.get(source, ())), at).items())
    if not known:
        raise ValueError(f"no {currency} rate: {source.dataset}/{source.symbol} has no bars")
    return ([datetime.fromisoformat(t).date() for t, _ in known],
            [rate.per_dollar(float(line["values"]["value"])) for _, line in known])  # fmt: skip


def _units(rates: Mapping[str, tuple[list[date], list[float]]], currency: str, day: date) -> float:
    """The units of a currency to one US dollar on a date.

    Args:
        rates: Each currency's dates and rates (:func:`_per_dollar`).
        currency: The currency.
        day: The date.

    Returns:
        The rate of the last date with one, up to ``day``.

    Raises:
        ValueError: ``day`` is before the first rate.
    """
    if currency == BASE:
        return 1.0
    days, values = rates[currency]
    i = bisect.bisect_right(days, day)
    if i == 0:
        raise ValueError(f"no {currency} rate on {day}: the first is on {days[0]}")
    return values[i - 1]


def converted(m: Market, registry: Registry, records: Mapping[Source, Sequence[dict[str, Any]]],
              at: datetime, base: str = BASE) -> Market:  # fmt: skip
    """The market with each funded ticker's prices and dividends in one currency.

    It also puts the volume of each ticker that it converts on the run's times. Beside a US
    ticker, a date's time is New York's stamp (``align.by_day``). The ticker's own volume is at
    its exchange's stamp. The cap on a fill's share of the volume reads the run's time.

    Args:
        m: The market, with each ticker's prices in its own currency.
        registry: The registry.
        records: Each series' stored lines, with the rates of :func:`sources`.
        at: When the evaluation is made. Only the rates known by then are used.
        base: The run's currency: :data:`BASE`, or one of :data:`RATES`.

    Returns:
        The same market when each funded ticker is quoted in ``base``. A price from before its
        currency's first rate stops the run (:func:`_units`).
    """
    moved = {t: i.currency for t in m.closes
             if (i := registry.tickers[t]).market in FUNDED and i.currency != base}  # fmt: skip
    if not moved:
        return m
    rates = {c: _per_dollar(registry, records, c, at)
             for c in sorted({base, *moved.values()} - {BASE})}  # fmt: skip

    def put(series: Mapping[str, dict[datetime, float]]) -> dict[str, dict[datetime, float]]:
        """Some prices of each ticker, in the run's currency.

        Args:
            series: Each ticker's prices or dividends, by time.

        Returns:
            The prices, with those of a ticker in ``base`` as they were.
        """
        out = dict(series)
        for ticker in moved.keys() & series.keys():
            out[ticker] = {
                t: v * _units(rates, base, day) / _units(rates, moved[ticker], day)
                for t, v in series[ticker].items() for day in (trading_date(t),)}  # fmt: skip
        return out

    at_time = {trading_date(t): t for t in m.times}
    volumes = {**m.volumes, **{
        ticker: {t if t in m.closes[ticker] else at_time.get(trading_date(t), t): v
                 for t, v in m.volumes[ticker].items()}
        for ticker in moved.keys() & m.volumes.keys()}}  # fmt: skip
    return replace(m, closes=put(m.closes), dividends=put(m.dividends), highs=put(m.highs),
                   lows=put(m.lows), volumes=volumes)  # fmt: skip
