"""The checks of the links between the registry's units, which ``units.load`` runs.

Each check reads the units that another unit names. Examples are an option's underlying, a
portfolio's strategies and a ticker's datasets. #1360 moved the checks here from ``units``.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import astuple
from typing import Any

from open_familyoffice import families
from open_familyoffice.costs import a_shares, currency
from open_familyoffice.fields import RegistryError, check_ids
from open_familyoffice.overnight import opens
from open_familyoffice.rules.spec import EVENT_WINDOWS
from open_familyoffice.schedule import bar_horizon
from open_familyoffice.sizing import passive
from open_familyoffice.sizing.rules import check_margin
from open_familyoffice.units import (
    FUTURES,
    FUTURES_OPTIONS,
    HOURLY,
    LIVE,
    OPTIONS,
    PRELIVE,
    RETIRED,
    Chain,
    Portfolio,
    Registry,
    Source,
    Strategy,
    Ticker,
)

# Operators that name a (dataset, symbol) series directly in a rule (#3614).
SERIES_OPS = ("series", *EVENT_WINDOWS)


def tickers(reg: Registry) -> None:
    """Check what each ticker names, such as its rates, and list it on its datasets.

    The checks that this calls raise ``RegistryError`` and stop the load. They do this when a
    ticker names a unit that doesn't exist, or one that doesn't suit it.

    Args:
        reg: The registry, whose datasets get their tickers.
    """
    for t in reg.tickers.values():
        check_ids("tickers", t.id, "dataset", [s.dataset for s in t.sources], reg.datasets)
        if t.chain is not None:
            underlying(reg, t, t.chain)
        check_ids("tickers", t.id, "rate", astuple(t.rates) if t.rates else (), reg.tickers)
        real = t.real_exchange_rate
        check_ids("tickers", t.id, "real exchange rate", [real] if real else [], reg.tickers)
        check_ids("tickers", t.id, "events", [t.events] if t.events else [], reg.tickers)
        for dataset in dict.fromkeys(s.dataset for s in t.sources):
            reg.datasets[dataset].tickers.append(t.id)
        if t.hourly is not None:
            hourly(reg, t, t.hourly)


def strategies(reg: Registry) -> None:
    """Check what each strategy names, and list it on its tickers and datasets.

    Args:
        reg: The registry, whose tickers and datasets get their strategies.

    Raises:
        RegistryError: A strategy names an untradable ticker or an unlisted series. The other
            checks that this calls raise it too.
    """
    registered = {src for t in reg.tickers.values() for src in t.sources}
    for s in reg.strategies.values():
        check_ids("strategies", s.id, "ticker", s.tickers, reg.tickers)
        check_ids("strategies", s.id, "read ticker", s.reads, reg.tickers)
        check_ids("strategies", s.id, "dataset", [d.dataset for d in s.datasets], reg.datasets)
        # Each series it reads is a ticker too, so the registry describes it (#851).
        if loose := [f"{d.dataset} {d.symbol}" for d in s.datasets if d not in registered]:
            raise RegistryError(f"strategies/{s.id}: {', '.join(loose)} is no ticker's source: "
                                "register it in registry/tickers")  # fmt: skip
        if stuck := [t for t in s.tickers if not reg.tickers[t].tradable]:
            raise RegistryError(f"strategies/{s.id}: {', '.join(stuck)} can't be traded")
        benchmark(reg, s)
        families.check(reg.strategies, s)
        passive.check(reg, s)
        check_margin(s, reg.tickers)
        opens.check(reg, s)
        abroad(reg, s)
        rule_series(reg, s, f"strategies/{s.id}")
        for ticker in s.tickers:
            reg.tickers[ticker].strategies.append(s.id)
        for dataset in dict.fromkeys(d.dataset for d in s.datasets):
            reg.datasets[dataset].strategies.append(s.id)


def benchmark(reg: Registry, s: Strategy) -> None:
    """Check that a strategy's named benchmark is ``cash`` or a ticker that trades (#961).

    Args:
        reg: The registry.
        s: The strategy.

    Raises:
        RegistryError: The benchmark can't be traded. An unregistered one raises it too.
    """
    if s.benchmark is None or s.benchmark == "cash":
        return
    check_ids("strategies", s.id, "benchmark", [s.benchmark], reg.tickers)
    if not reg.tickers[s.benchmark].tradable:
        raise RegistryError(f"strategies/{s.id}: benchmark {s.benchmark} can't be traded")


def abroad(reg: Registry, s: Strategy) -> None:
    """Check a strategy's A shares (:func:`a_shares.check`) and its currencies (#1547).

    Args:
        reg: The registry.
        s: The strategy.
    """
    a_shares.check(reg, s)
    currency.check(reg, s)


def portfolios(reg: Registry) -> None:
    """Check each portfolio's strategies and status, and list it on what it holds.

    Args:
        reg: The registry, whose strategies and tickers get their portfolios.
    """
    for p in reg.portfolios.values():
        check_ids("portfolios", p.id, "strategy", [h.strategy for h in p.holdings],
                  reg.strategies)  # fmt: skip
        for h in p.holdings:
            reg.strategies[h.strategy].portfolios.append(p.id)
            for ticker in reg.strategies[h.strategy].tickers:
                if ticker not in p.tickers:
                    p.tickers.append(ticker)
                if p.id not in reg.tickers[ticker].portfolios:
                    reg.tickers[ticker].portfolios.append(p.id)
        lifecycle(reg, p)


def underlying(registry: Registry, ticker: Ticker, chain: Chain) -> None:
    """Check that an option's chain is on a ticker of the right market.

    Args:
        registry: The registry.
        ticker: An option or a futures option.
        chain: Its chain.

    Raises:
        RegistryError: The underlying isn't a ticker, or is in the wrong market.
    """
    check_ids("tickers", ticker.id, "underlying", [chain.underlying], registry.tickers)
    under = registry.tickers[chain.underlying].market
    where = f"tickers/{ticker.id}: underlying {chain.underlying!r}"
    if ticker.market == FUTURES_OPTIONS and under != FUTURES:
        raise RegistryError(f"{where} is in {under}: a futures option is on a future")
    if ticker.market == OPTIONS and under == FUTURES:
        raise RegistryError(f"{where} is a future: an option on it is in futures options")
    if under in (OPTIONS, FUTURES_OPTIONS):
        raise RegistryError(f"{where} is an option: a chain is on a ticker that isn't one")


def lifecycle(registry: Registry, portfolio: Portfolio) -> None:
    """Check that a portfolio's strategies suit its status.

    A live portfolio is paper traded, so each of its strategies must be live too. A prelive
    portfolio is still worked on, and may hold prelive and live strategies, but not a
    retired one. A retired portfolio has stopped, and may hold any strategy. A regime
    portfolio's links are checked here too (:func:`regime`).

    Args:
        registry: The registry.
        portfolio: The portfolio.

    Raises:
        RegistryError: A strategy's status doesn't suit the portfolio's.
    """
    regime(registry, portfolio)
    for h in portfolio.holdings:
        status = registry.strategies[h.strategy].status
        if portfolio.status == LIVE and status != LIVE:
            raise RegistryError(f"portfolios/{portfolio.id}: it is live, so its strategy "
                                f"{h.strategy} must be live, not {status}")  # fmt: skip
        if portfolio.status == PRELIVE and status == RETIRED:
            raise RegistryError(f"portfolios/{portfolio.id}: its strategy {h.strategy} is "
                                "retired, and a prelive portfolio can't hold it")  # fmt: skip


def regime(registry: Registry, portfolio: Portfolio) -> None:
    """Check a regime portfolio's condition: its ticker and its series (#3126).

    The condition's ticker need not be tradable, because the portfolio never trades it.

    Args:
        registry: The registry.
        portfolio: The portfolio.

    Raises:
        RegistryError: The ticker or a dataset isn't registered, or a series is no ticker's
            source.
    """
    if portfolio.regime is None:
        return
    signal, where = portfolio.regime.signal, f"portfolios/{portfolio.id}"
    check_ids("portfolios", portfolio.id, "regime ticker", signal.tickers, registry.tickers)
    check_ids("portfolios", portfolio.id, "regime dataset", [d.dataset for d in signal.datasets],
              registry.datasets)  # fmt: skip
    registered = {src for t in registry.tickers.values() for src in t.sources}
    if loose := [f"{d.dataset} {d.symbol}" for d in signal.datasets if d not in registered]:
        raise RegistryError(f"{where}: the regime reads {', '.join(loose)}, which is no "
                            "ticker's source")  # fmt: skip
    rule_series(registry, signal, where)


def _named_series(value: Any) -> list[Source]:
    """Return each ``Source`` named by a ``series``, ``before`` or ``after`` node (#3614).

    Args:
        value: A checked rule, a node, or any part of one.

    Returns:
        The named sources, in the order they appear.
    """
    if isinstance(value, Mapping):
        if len(value) == 1:
            [(op, args)] = value.items()
            if op in SERIES_OPS:
                return [Source(args["dataset"], args["symbol"])]
        return [s for v in value.values() for s in _named_series(v)]
    if isinstance(value, list):
        return [s for v in value for s in _named_series(v)]
    return []


def rule_series(registry: Registry, strategy: Strategy, where: str) -> None:
    """Check that every series a rule names is in ``datasets`` or a ticker's price series (#3614).

    A rule's ``series``, ``before`` and ``after`` nodes read only the series the strategy pulls.
    Those are its ``datasets`` and each ticker's price series at its bars, for ``tickers`` and
    ``reads``. An unlisted source has no bars in the backtest, so the loader refuses the spec.

    Args:
        registry: The registry.
        strategy: The strategy (or a regime portfolio's signal strategy).
        where: The unit's path label for the error, such as ``strategies/my-id``.

    Raises:
        RegistryError: The rule names a series not in ``datasets`` or its tickers' price series.
    """
    if strategy.rule is None:
        return
    bars = bar_horizon(strategy.horizon)
    allowed = set(strategy.datasets) | {
        registry.tickers[t].price(bars) for t in (*strategy.tickers, *strategy.reads)
    }
    missing = list(dict.fromkeys(s for s in _named_series(strategy.rule) if s not in allowed))
    if missing:
        names = ", ".join(f"{s.dataset}.{s.symbol}" for s in missing)
        lines = ", ".join(f"{{dataset: {s.dataset}, symbol: {s.symbol}}}" for s in missing)
        raise RegistryError(
            f"{where}: rule reads {names}, which is not in datasets: add {lines} under datasets"
        )


def hourly(reg: Registry, ticker: Ticker, source: Source) -> None:
    """Check a ticker's hourly source: a registered dataset that gives hourly bars (#1360).

    Args:
        reg: The registry.
        ticker: The ticker.
        source: Its ``hourly`` source.

    Raises:
        RegistryError: The dataset isn't registered, or doesn't give hourly bars.
    """
    check_ids("tickers", ticker.id, "dataset", [source.dataset], reg.datasets)
    if HOURLY not in reg.datasets[source.dataset].frequencies:
        raise RegistryError(f"tickers/{ticker.id}: its hourly source {source.dataset} "
                            "gives no hourly bars")  # fmt: skip
    if ticker.id not in reg.datasets[source.dataset].tickers:
        reg.datasets[source.dataset].tickers.append(ticker.id)
