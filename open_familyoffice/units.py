"""The project's research units: datasets, tickers, strategies and portfolios.

Each unit is one YAML file, ``registry/<kind>/<id>.yaml``, and the file's name is the
unit's id. :func:`load` reads every file, checks each field and each reference between
units, and works out the links back:

- a dataset lists the tickers that come from it, and the strategies that read it;
- a ticker lists the strategies that trade it, and the portfolios that hold them;
- a strategy lists the portfolios that hold it.

It also checks the lifecycle. A live portfolio holds only live strategies, so a strategy that a
live portfolio relies on can't be retired, or go back to prelive. A prelive portfolio holds no
retired strategy. ``registry/README.md`` describes the fields of each kind.
"""

from __future__ import annotations

import math
import re
from dataclasses import astuple, dataclass, field
from pathlib import Path
from typing import Any

import yaml

from open_familyoffice import expr, families, fields, reliance, search, source_dates, spec, wanted
from open_familyoffice.contracts import MONTH_CODES, STYLES, Chain, Contract, chain, contract
from open_familyoffice.fields import (
    RegistryError,
    check_ids,
    choice,
    flag,
    ids,
    parameters,
    read_fields,
)
from open_familyoffice.pairs import FX, Rates, rates
from open_familyoffice.quotes import Spread, spread
from open_familyoffice.spec import MAX_LEVERAGE

__all__ = ["MAX_LEVERAGE", "MONTH_CODES", "STYLES", "Chain", "Contract"]  # kept importable

REGISTRY = Path(__file__).resolve().parents[1] / "registry"
KINDS = ("datasets", "tickers", "strategies", "portfolios")
# A listed future is in FUTURES, whatever its underlying. An option on a future is in
# FUTURES_OPTIONS, and an option on any other ticker is in OPTIONS. So a ticker is in one market.
FUTURES, OPTIONS, FUTURES_OPTIONS = "futures", "options", "futures options"
# A series that describes the economy, such as CPI or GDP. It doesn't trade (#560).
ECONOMIC = "economic"
PREDICTION = "prediction markets"  # a series of event contracts, such as Kalshi's Fed markets
MARKETS = (
    "equities", "bonds", FX, "commodities", "crypto", "sports betting", PREDICTION,
    FUTURES, OPTIONS, FUTURES_OPTIONS, ECONOMIC)  # fmt: skip
HORIZONS = ("quarterly", "monthly", "weekly", "daily", "hourly")
ACCESS = ("free", "key", "paid")  # free, a free key, or a paid plan
# Whether a dataset keeps delisted or expired assets (free), drops them (biased), or doesn't say.
SURVIVORSHIP = ("free", "biased", "unknown")
# What the public site may show from a dataset: its values, or only results derived from it.
# Or nothing yet, while its terms are unread or need a contract (#340).
PUBLISH = ("raw", "derived", "none")
# The lifecycle of a strategy or a portfolio: worked on, paper traded, or stopped.
PRELIVE, LIVE, RETIRED = "prelive", "live", "retired"
STATUSES = (PRELIVE, LIVE, RETIRED)
# How a portfolio weighs its strategies when no holding has a fixed weight (#612, #614).
WINDOWED_WEIGHTINGS = ("inverse_volatility", "hrp", "shrunk_min_variance")
WEIGHTINGS = ("equal", *WINDOWED_WEIGHTINGS)
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")  # also the page's file name


@dataclass
class Dataset:
    """A source of data, such as prices, odds or economic series."""

    id: str
    name: str
    description: str
    provider: str
    url: str
    access: str  # one of ACCESS
    frequencies: tuple[str, ...]  # each one of HORIZONS
    survivorship: str  # one of SURVIVORSHIP
    publish: str  # one of PUBLISH
    tickers: list[str] = field(default_factory=list)  # the tickers that come from it
    strategies: list[str] = field(default_factory=list)  # the strategies that read it


@dataclass(frozen=True)
class Source:
    """Where a ticker's data comes from: a dataset, and the ticker's symbol in it."""

    dataset: str
    symbol: str


@dataclass
class Ticker:
    """A unit with a price or a value, such as a stock, an ETF, a coin or an economic series."""

    id: str
    name: str
    market: str  # one of MARKETS
    venue: str
    regulated: bool  # whether a market regulator or a licence oversees the venue
    currency: str
    sources: tuple[Source, ...]
    contract: Contract | None = None  # a future's, and only a future's
    chain: Chain | None = None  # an option's or a futures option's, and only theirs
    # False for a series that no one can buy, such as an index or FRED's CPI. Its venue is
    # then its publisher, and no strategy may hold it (#560).
    tradable: bool = True
    spread: Spread | None = None  # its quoted spread, for a liquid fund (#841)
    wikipedia: str | None = None  # its article on English Wikipedia, for page views (#964)
    aliases: tuple[str, ...] = ()  # other names that news gives it, in lower case (#963)
    rates: Rates | None = None  # a tradable currency pair's, and only a pair's (#1081)
    fees: str | None = None  # the costs.VENUES key whose fee each fill pays, if not the run's
    strategies: list[str] = field(default_factory=list)  # the strategies that trade it
    portfolios: list[str] = field(default_factory=list)  # the portfolios that hold them


@dataclass
class Strategy:
    """A rule that turns data into actions on one or more tickers."""

    id: str
    name: str
    description: str
    horizon: str  # one of HORIZONS
    status: str  # one of STATUSES
    tickers: tuple[str, ...]
    datasets: tuple[Source, ...]  # the series that it reads beyond its tickers' sources
    parameters: dict[str, str | int | float | bool] = field(default_factory=dict)
    portfolios: list[str] = field(default_factory=list)  # the portfolios that hold it
    rule: dict[str, Any] | None = None  # what it does, in the grammar of spec.py (#612)
    edges: tuple[reliance.Reliance, ...] = ()  # the graph edges it rests on (#430)
    search: dict[str, tuple[Any, ...]] = field(default_factory=dict)  # its own search (#435)
    benchmark: str | None = None  # "cash", a ticker id, or None for buy-and-hold (#961)
    leverage: float = 1.0  # gross exposure cap Σ|w|, from 1 to MAX_LEVERAGE (#962)
    family: str | None = None  # the root unit whose trials its DSR counts with, or None (#1217)
    wanted: tuple[wanted.Wanted, ...] = ()  # datasets that would improve this strategy (#1039)
    source: source_dates.Source | None = None  # its paper and that paper's dates (#1342)


@dataclass(frozen=True)
class Holding:
    """One strategy of a portfolio, with its weight, or None when it has none yet."""

    strategy: str
    weight: float | None


@dataclass
class Portfolio:
    """A pool of strategies that work together for a better risk-return."""

    id: str
    name: str
    description: str
    status: str  # one of STATUSES
    holdings: tuple[Holding, ...]
    tickers: list[str] = field(default_factory=list)  # every ticker of its strategies
    weighting: str | None = None  # one of WEIGHTINGS, or None for fixed or equal weights
    window: int | None = None  # the bars that inverse_volatility reads (#612)
    wanted: tuple[wanted.Wanted, ...] = ()  # datasets that would improve this portfolio (#1039)


@dataclass
class Registry:
    """Every unit, by kind and then by id, in id order."""

    datasets: dict[str, Dataset]
    tickers: dict[str, Ticker]
    strategies: dict[str, Strategy]
    portfolios: dict[str, Portfolio]


def _dataset(path: Path, data: Any) -> Dataset:
    """Read one dataset.

    Args:
        path: The dataset's file.
        data: The parsed YAML.

    Returns:
        The dataset.
    """
    required = {"name", "description", "provider", "url", "access", "frequencies", "survivorship",
                "publish"}  # fmt: skip
    f = read_fields(path, data, required, set())
    frequencies = ids(path, "frequencies", f["frequencies"])
    for value in frequencies:
        choice(path, "frequency", value, HORIZONS)
    url = fields.https(path, f["url"])
    return Dataset(path.stem, f["name"], f["description"], f["provider"], url,
                   choice(path, "access", f["access"], ACCESS), frequencies,
                   choice(path, "survivorship", f["survivorship"], SURVIVORSHIP),
                   choice(path, "publish", f["publish"], PUBLISH))  # fmt: skip


def _sources(path: Path, name: str, value: Any, least: int) -> tuple[Source, ...]:
    """``value`` as sources: a list of mappings, each with a dataset and a symbol.

    Args:
        path: The unit's file, for the error.
        name: The field's name, for the error.
        value: The field's value.
        least: The fewest sources that the field may have.

    Returns:
        The sources, in the file's order.

    Raises:
        RegistryError: The value isn't such a list, or has fewer than ``least`` sources.
    """
    if not isinstance(value, list) or len(value) < least:
        raise RegistryError(f"{path}: {name} is not a list of at least {least} source(s)")
    sources = []
    for item in value:
        s = read_fields(path, item, {"dataset", "symbol"}, set())
        sources.append(Source(str(s["dataset"]), str(s["symbol"])))
    return tuple(sources)


def _ticker(path: Path, data: Any) -> Ticker:
    """Read one ticker. A future has a ``contract`` block, and an option a ``chain`` block.

    Args:
        path: The ticker's file.
        data: The parsed YAML.

    Returns:
        The ticker.

    Raises:
        RegistryError: A future has no contract, an option no chain, or a ticker has the
            block of another market. Or a ticker in the economic market is tradable.
    """
    required = {"name", "market", "venue", "regulated", "currency", "sources"}
    optional = {"contract", "chain", "tradable", "spread", "wikipedia", "aliases", "rates", "fees"}
    f = read_fields(path, data, required, optional)
    market = choice(path, "market", f["market"], MARKETS)
    tradable = flag(path, "tradable", f["tradable"]) if "tradable" in f else True
    if market == ECONOMIC and tradable:
        raise RegistryError(f"{path}: a ticker in {ECONOMIC} doesn't trade: set tradable: false")
    # Only a future has a contract block, and only an option or a futures option a chain.
    wants = {FUTURES: "contract", OPTIONS: "chain", FUTURES_OPTIONS: "chain"}.get(market)
    for block in ("contract", "chain"):
        if block == wants and block not in f:
            raise RegistryError(f"{path}: a ticker in {market} needs a {block} block")
        if block != wants and block in f:
            raise RegistryError(f"{path}: a ticker in {market} has no {block} block")
    return Ticker(path.stem, f["name"], market, f["venue"],
                  flag(path, "regulated", f["regulated"]), f["currency"],
                  _sources(path, "sources", f["sources"], 1),
                  contract(path, f["contract"]) if "contract" in f else None,
                  chain(path, f["chain"]) if "chain" in f else None, tradable,
                  spread(path, f["spread"]) if "spread" in f else None,
                  fields.title(path, f["wikipedia"]) if "wikipedia" in f else None,
                  aliases=fields.aliases(path, f.get("aliases", [])),
                  rates=rates(path, f.get("rates"), market == FX and tradable),
                  fees=str(f["fees"]) if "fees" in f else None)  # fmt: skip


def _strategy(path: Path, data: Any) -> Strategy:
    """Read one strategy.

    Args:
        path: The strategy's file.
        data: The parsed YAML.

    Returns:
        The strategy.

    Raises:
        RegistryError: The strategy names no ticker, or its rule breaks the grammar.
    """
    f = read_fields(path, data, {"name", "description", "horizon", "status", "tickers"},
                {"datasets", "parameters", "rule", "edges", "search", "benchmark",
                 "leverage", "family", "wanted", "source"})  # fmt: skip
    tickers = ids(path, "tickers", f["tickers"])
    if not tickers:
        raise RegistryError(f"{path}: tickers names no ticker")
    benchmark = f.get("benchmark")
    if benchmark is not None and (not isinstance(benchmark, str) or not benchmark):
        raise RegistryError(f"{path}: benchmark must be a ticker id or 'cash'")
    named = parameters(path, f.get("parameters", {}))
    try:
        rule = spec.check(expr.compile_rule(f["rule"]), named, tickers) if "rule" in f else None
        leverage = spec.leverage(f.get("leverage", 1.0), rule, named)
    except spec.SpecError as error:
        raise RegistryError(f"{path}: {error}") from error
    return Strategy(path.stem, f["name"], f["description"],
                    choice(path, "horizon", f["horizon"], HORIZONS),
                    choice(path, "status", f["status"], STATUSES), tickers,
                    _sources(path, "datasets", f.get("datasets", []), 0), named, rule=rule,
                    edges=reliance.parse(path, f.get("edges", [])),
                    search=search.parse(path, f.get("search", {}), named),
                    benchmark=benchmark, leverage=leverage,
                    family=families.parse(path, f.get("family")),
                    wanted=wanted.parse(path, f.get("wanted", [])),
                    source=source_dates.parse(path, f.get("source")))  # fmt: skip


def _portfolio(path: Path, data: Any) -> Portfolio:
    """Read one portfolio, and check its weights.

    Either every holding has a weight or none has. Weights are positive and sum to 1.

    Args:
        path: The portfolio's file.
        data: The parsed YAML.

    Returns:
        The portfolio.

    Raises:
        RegistryError: It holds no strategy, holds one twice, or its weights are wrong.
    """
    f = read_fields(path, data, {"name", "description", "status", "strategies"},
                    {"weighting", "window", "wanted"})  # fmt: skip
    if not isinstance(f["strategies"], list) or not f["strategies"]:
        raise RegistryError(f"{path}: strategies is not a list with at least one strategy")
    holdings = []
    for item in f["strategies"]:
        h = read_fields(path, item, {"strategy"}, {"weight"})
        weight = h.get("weight")
        if weight is not None and (not isinstance(weight, int | float) or weight <= 0):
            raise RegistryError(f"{path}: the weight of {h['strategy']} is not positive")
        holdings.append(Holding(str(h["strategy"]), None if weight is None else float(weight)))
    ids(path, "strategies", [h.strategy for h in holdings])  # each strategy once
    weights = [h.weight for h in holdings]
    if None in weights and any(w is not None for w in weights):
        raise RegistryError(f"{path}: give every strategy a weight, or none")
    given = [w for w in weights if w is not None]
    if None not in weights and not math.isclose(sum(given), 1.0):
        raise RegistryError(f"{path}: the weights sum to {sum(given):g}, not 1")
    status = choice(path, "status", f["status"], STATUSES)
    weighting, window = _weighting(path, f, given)
    return Portfolio(path.stem, f["name"], f["description"], status, tuple(holdings),
                     weighting=weighting, window=window,
                     wanted=wanted.parse(path, f.get("wanted", [])))  # fmt: skip


def _weighting(path: Path, f: dict[str, Any], given: list[float]) -> tuple[str | None, int | None]:
    """A portfolio's weighting rule and its window, and a check that they fit its weights.

    Args:
        path: The portfolio's file.
        f: Its fields.
        given: The holdings' fixed weights.

    Returns:
        The weighting, or None, and the window, or None.

    Raises:
        RegistryError: A rule is given with fixed weights, a window without a windowed
            weighting, or a windowed weighting without a window of 2 or more bars.
    """
    weighting = choice(path, "weighting", f["weighting"], WEIGHTINGS) if "weighting" in f else None
    window = f.get("window")
    if weighting is not None and given:
        raise RegistryError(f"{path}: give fixed weights or a weighting, not both")
    if (weighting in WINDOWED_WEIGHTINGS) != (window is not None):
        raise RegistryError(
            f"{path}: a window goes with a windowed weighting "
            f"({', '.join(WINDOWED_WEIGHTINGS)}), and only with it"
        )
    if window is not None and (isinstance(window, bool) or not isinstance(window, int)
                               or window < 2):  # fmt: skip
        raise RegistryError(f"{path}: the window is {window!r}: give 2 bars or more")
    return weighting, window


READERS = {"datasets": _dataset, "tickers": _ticker, "strategies": _strategy,
           "portfolios": _portfolio}  # fmt: skip


def _read(root: Path, kind: str) -> dict[str, Any]:
    """Every unit of one kind, by id, in id order.

    Args:
        root: The registry's folder.
        kind: One of :data:`KINDS`.

    Returns:
        The units. A kind with no folder has none.

    Raises:
        RegistryError: A file's name isn't a valid id.
    """
    units = {}
    for path in sorted((root / kind).glob("*.yaml")):
        if not ID.fullmatch(path.stem):
            raise RegistryError(f"{path}: {path.stem!r} is not a valid id")
        text = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: UTF-8
        units[path.stem] = READERS[kind](path, yaml.safe_load(text))
    return units


def _underlying(registry: Registry, ticker: Ticker, chain: Chain) -> None:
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


def _lifecycle(registry: Registry, portfolio: Portfolio) -> None:
    """Check that a portfolio's strategies suit its status.

    A live portfolio is paper traded, so each of its strategies must be live too. A prelive
    portfolio is still worked on, and may hold prelive and live strategies, but not a
    retired one. A retired portfolio has stopped, and may hold any strategy.

    Args:
        registry: The registry.
        portfolio: The portfolio.

    Raises:
        RegistryError: A strategy's status doesn't suit the portfolio's.
    """
    for h in portfolio.holdings:
        status = registry.strategies[h.strategy].status
        if portfolio.status == LIVE and status != LIVE:
            raise RegistryError(f"portfolios/{portfolio.id}: it is live, so its strategy "
                                f"{h.strategy} must be live, not {status}")  # fmt: skip
        if portfolio.status == PRELIVE and status == RETIRED:
            raise RegistryError(f"portfolios/{portfolio.id}: its strategy {h.strategy} is "
                                "retired, and a prelive portfolio can't hold it")  # fmt: skip


def load(root: Path = REGISTRY) -> Registry:
    """Read the registry, check every reference, and fill in the links back.

    A wrong unit, or a reference to a unit that doesn't exist, stops the load. The
    :class:`RegistryError` names the unit's file.

    Args:
        root: The registry's folder.

    Returns:
        The registry.

    Raises:
        RegistryError: A strategy names a ticker that can't be traded, or reads a series that
            is no ticker's source.
    """
    reg = Registry(*(_read(root, kind) for kind in KINDS))
    for t in reg.tickers.values():
        check_ids("tickers", t.id, "dataset", [s.dataset for s in t.sources], reg.datasets)
        if t.chain is not None:
            _underlying(reg, t, t.chain)
        check_ids("tickers", t.id, "rate", astuple(t.rates) if t.rates else (), reg.tickers)
        for dataset in dict.fromkeys(s.dataset for s in t.sources):
            reg.datasets[dataset].tickers.append(t.id)
    registered = {src for t in reg.tickers.values() for src in t.sources}
    for s in reg.strategies.values():
        check_ids("strategies", s.id, "ticker", s.tickers, reg.tickers)
        check_ids("strategies", s.id, "dataset", [d.dataset for d in s.datasets], reg.datasets)
        # Each series it reads is a ticker too, so the registry describes it (#851).
        if loose := [f"{d.dataset} {d.symbol}" for d in s.datasets if d not in registered]:
            raise RegistryError(f"strategies/{s.id}: {', '.join(loose)} is no ticker's source: "
                                "register it in registry/tickers")  # fmt: skip
        if stuck := [t for t in s.tickers if not reg.tickers[t].tradable]:
            raise RegistryError(f"strategies/{s.id}: {', '.join(stuck)} can't be traded")
        if s.benchmark is not None and s.benchmark != "cash":
            check_ids("strategies", s.id, "benchmark", [s.benchmark], reg.tickers)
            if not reg.tickers[s.benchmark].tradable:
                raise RegistryError(f"strategies/{s.id}: benchmark {s.benchmark} can't be traded")
        families.check(reg.strategies, s)
        for ticker in s.tickers:
            reg.tickers[ticker].strategies.append(s.id)
        for dataset in dict.fromkeys(d.dataset for d in s.datasets):
            reg.datasets[dataset].strategies.append(s.id)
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
        _lifecycle(reg, p)
    return reg
