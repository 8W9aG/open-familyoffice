"""The project's research units: datasets, tickers, strategies and portfolios.

Each unit is one YAML file, ``registry/<kind>/<id>.yaml``, and the file's name is the
unit's id. :func:`load` reads every file, checks each field and each reference between
units, and works out the links back:

- a dataset lists the tickers that come from it, and the strategies that read it;
- a ticker lists the strategies that trade it, and the portfolios that hold them;
- a strategy lists the portfolios that hold it.

It also checks the lifecycle. A live portfolio holds only live strategies, so a strategy
that a live portfolio relies on can't be retired, or go back to prelive. A prelive
portfolio holds no retired strategy.

``registry/README.md`` describes the fields of each kind.
"""

from __future__ import annotations

import math
import re
from collections.abc import Container, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from open_familyoffice import fields
from open_familyoffice.fields import RegistryError, choice, flag, parameters, positive, read_fields

REGISTRY = Path(__file__).resolve().parents[1] / "registry"
KINDS = ("datasets", "tickers", "strategies", "portfolios")
# A listed future is in FUTURES, whatever its underlying. An option on a future is in
# FUTURES_OPTIONS, and an option on any other ticker is in OPTIONS. So a ticker is in one market.
FUTURES, OPTIONS, FUTURES_OPTIONS = "futures", "options", "futures options"
MARKETS = (
    "equities", "bonds", "fx", "commodities", "crypto", "sports betting", "prediction markets",
    FUTURES, OPTIONS, FUTURES_OPTIONS,
)  # fmt: skip
MONTH_CODES = "FGHJKMNQUVXZ"  # a future's expiry months, January to December
STYLES = ("american", "european")  # when an option may be exercised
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


@dataclass(frozen=True)
class Contract:
    """How a future is specified and rolled. Its ticker is the continuous series of the roll."""

    multiplier: float  # the currency that one point of the price is worth
    months: tuple[str, ...]  # the expiry months, as MONTH_CODES, in calendar order
    roll: str  # the rule that moves the series to the next contract, in words


@dataclass(frozen=True)
class Chain:
    """The options on an underlying ticker. A strategy picks its contracts by a rule."""

    underlying: str  # the ticker that the options are on
    style: str  # one of STYLES
    multiplier: float  # how many units of the underlying one contract is for


@dataclass
class Ticker:
    """A tradeable unit, such as a stock, an ETF, a currency pair or a market's outcome."""

    id: str
    name: str
    market: str  # one of MARKETS
    venue: str
    regulated: bool  # whether a market regulator or a licence oversees the venue
    currency: str
    sources: tuple[Source, ...]
    contract: Contract | None = None  # a future's, and only a future's
    chain: Chain | None = None  # an option's or a futures option's, and only theirs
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


@dataclass
class Registry:
    """Every unit, by kind and then by id, in id order."""

    datasets: dict[str, Dataset]
    tickers: dict[str, Ticker]
    strategies: dict[str, Strategy]
    portfolios: dict[str, Portfolio]


def _ids(path: Path, name: str, value: Any) -> tuple[str, ...]:
    """``value`` as a tuple of ids, after a check that it is a list of strings.

    Args:
        path: The unit's file, for the error.
        name: The field's name, for the error.
        value: The field's value.

    Returns:
        The ids, in the file's order.

    Raises:
        RegistryError: The value isn't a list of strings, or names an id twice.
    """
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise RegistryError(f"{path}: {name} is not a list of ids")
    if len(set(value)) != len(value):
        raise RegistryError(f"{path}: {name} names an id twice")
    return tuple(value)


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
    frequencies = _ids(path, "frequencies", f["frequencies"])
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


def _contract(path: Path, data: Any) -> Contract:
    """Read a future's ``contract`` block.

    Args:
        path: The ticker's file, for the error.
        data: The block.

    Returns:
        The contract, with its months in calendar order.

    Raises:
        RegistryError: A month isn't a month code or comes twice, or the roll is empty.
    """
    c = read_fields(path, data, {"multiplier", "months", "roll"}, set())
    months = c["months"]
    if not isinstance(months, list) or not months:
        raise RegistryError(f"{path}: months is not a list of month codes")
    if any(m not in MONTH_CODES for m in months):
        raise RegistryError(f"{path}: months {months} are not all of {MONTH_CODES}")
    if len(set(months)) != len(months):
        raise RegistryError(f"{path}: months {months} name a month twice")
    if not isinstance(c["roll"], str) or not c["roll"].strip():
        raise RegistryError(f"{path}: the roll is empty: say how the series rolls")
    ordered = tuple(sorted(months, key=MONTH_CODES.index))
    return Contract(positive(path, "multiplier", c["multiplier"]), ordered, c["roll"])


def _chain(path: Path, data: Any) -> Chain:
    """Read an option's ``chain`` block.

    Args:
        path: The ticker's file, for the error.
        data: The block.

    Returns:
        The chain.
    """
    c = read_fields(path, data, {"underlying", "style", "multiplier"}, set())
    style = choice(path, "style", c["style"], STYLES)
    return Chain(str(c["underlying"]), style, positive(path, "multiplier", c["multiplier"]))


def _ticker(path: Path, data: Any) -> Ticker:
    """Read one ticker. A future has a ``contract`` block, and an option a ``chain`` block.

    Args:
        path: The ticker's file.
        data: The parsed YAML.

    Returns:
        The ticker.

    Raises:
        RegistryError: A future has no contract, an option no chain, or a ticker has the
            block of another market.
    """
    required = {"name", "market", "venue", "regulated", "currency", "sources"}
    f = read_fields(path, data, required, {"contract", "chain"})
    market = choice(path, "market", f["market"], MARKETS)
    # Only a future has a contract block, and only an option or a futures option a chain.
    wants = {FUTURES: "contract", OPTIONS: "chain", FUTURES_OPTIONS: "chain"}.get(market)
    for block in ("contract", "chain"):
        if block == wants and block not in f:
            raise RegistryError(f"{path}: a ticker in {market} needs a {block} block")
        if block != wants and block in f:
            raise RegistryError(f"{path}: a ticker in {market} has no {block} block")
    return Ticker(
        path.stem,
        f["name"],
        market,
        f["venue"],
        flag(path, "regulated", f["regulated"]),
        f["currency"],
        _sources(path, "sources", f["sources"], 1),
        _contract(path, f["contract"]) if "contract" in f else None,
        _chain(path, f["chain"]) if "chain" in f else None,
    )


def _strategy(path: Path, data: Any) -> Strategy:
    """Read one strategy.

    Args:
        path: The strategy's file.
        data: The parsed YAML.

    Returns:
        The strategy.

    Raises:
        RegistryError: The strategy names no ticker.
    """
    f = read_fields(path, data, {"name", "description", "horizon", "status", "tickers"},
                {"datasets", "parameters"})  # fmt: skip
    tickers = _ids(path, "tickers", f["tickers"])
    if not tickers:
        raise RegistryError(f"{path}: tickers names no ticker")
    return Strategy(path.stem, f["name"], f["description"],
                    choice(path, "horizon", f["horizon"], HORIZONS),
                    choice(path, "status", f["status"], STATUSES), tickers,
                    _sources(path, "datasets", f.get("datasets", []), 0),
                    parameters(path, f.get("parameters", {})))  # fmt: skip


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
    f = read_fields(path, data, {"name", "description", "status", "strategies"}, set())
    if not isinstance(f["strategies"], list) or not f["strategies"]:
        raise RegistryError(f"{path}: strategies is not a list with at least one strategy")
    holdings = []
    for item in f["strategies"]:
        h = read_fields(path, item, {"strategy"}, {"weight"})
        weight = h.get("weight")
        if weight is not None and (not isinstance(weight, int | float) or weight <= 0):
            raise RegistryError(f"{path}: the weight of {h['strategy']} is not positive")
        holdings.append(Holding(str(h["strategy"]), None if weight is None else float(weight)))
    _ids(path, "strategies", [h.strategy for h in holdings])  # each strategy once
    weights = [h.weight for h in holdings]
    if None in weights and any(w is not None for w in weights):
        raise RegistryError(f"{path}: give every strategy a weight, or none")
    given = [w for w in weights if w is not None]
    if None not in weights and not math.isclose(sum(given), 1.0):
        raise RegistryError(f"{path}: the weights sum to {sum(given):g}, not 1")
    status = choice(path, "status", f["status"], STATUSES)
    return Portfolio(path.stem, f["name"], f["description"], status, tuple(holdings))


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


def _check(
    kind: str, unit: str, field_name: str, ids: Iterable[str], known: Container[str]
) -> None:
    """Check that each id a unit names is a unit of the kind it should be.

    Args:
        kind: The unit's kind, for the error.
        unit: The unit's id, for the error.
        field_name: The field that names the ids, for the error.
        ids: The ids that the unit names.
        known: The ids that exist.

    Raises:
        RegistryError: An id names no unit.
    """
    for name in ids:
        if name not in known:
            raise RegistryError(f"{kind}/{unit}: {field_name} {name!r} is not in the registry")


def _underlying(registry: Registry, ticker: Ticker, chain: Chain) -> None:
    """Check that an option's chain is on a ticker of the right market.

    Args:
        registry: The registry.
        ticker: An option or a futures option.
        chain: Its chain.

    Raises:
        RegistryError: The underlying isn't a ticker, or is in the wrong market.
    """
    _check("tickers", ticker.id, "underlying", [chain.underlying], registry.tickers)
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
    """
    reg = Registry(*(_read(root, kind) for kind in KINDS))
    for t in reg.tickers.values():
        _check("tickers", t.id, "dataset", [s.dataset for s in t.sources], reg.datasets)
        if t.chain is not None:
            _underlying(reg, t, t.chain)
        for dataset in dict.fromkeys(s.dataset for s in t.sources):
            reg.datasets[dataset].tickers.append(t.id)
    for s in reg.strategies.values():
        _check("strategies", s.id, "ticker", s.tickers, reg.tickers)
        _check("strategies", s.id, "dataset", [d.dataset for d in s.datasets], reg.datasets)
        for ticker in s.tickers:
            reg.tickers[ticker].strategies.append(s.id)
        for dataset in dict.fromkeys(d.dataset for d in s.datasets):
            reg.datasets[dataset].strategies.append(s.id)
    for p in reg.portfolios.values():
        _check("portfolios", p.id, "strategy", [h.strategy for h in p.holdings],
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
