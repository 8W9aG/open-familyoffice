"""The project's research units: datasets, tickers, strategies and portfolios.

Each unit is one YAML file, ``registry/<kind>/<id>.yaml``, and the file's name is the
unit's id. :func:`load` reads every file, checks each field and each reference between
units, and works out the links back:

- a dataset lists its tickers and the strategies that read it, and a ticker its strategies and
  their portfolios;
- a strategy lists the portfolios that hold it, and a basket the strategies on it.

It also checks the lifecycle: a live portfolio holds only live strategies, and a prelive one holds
no retired strategy. ``registry/README.md`` describes the fields of each kind.
"""

from __future__ import annotations

import re
from collections.abc import Collection
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from open_familyoffice import baskets, families, fields, model_spec
from open_familyoffice.baskets import Basket
from open_familyoffice.costs import a_shares, contracts
from open_familyoffice.costs.contracts import MONTH_CODES, STYLES, Chain, Contract, chain, contract
from open_familyoffice.costs.pairs import FX, Rates, rates
from open_familyoffice.costs.quotes import Spread, spread
from open_familyoffice.evaluation import search, source_dates
from open_familyoffice.fields import (
    LIVE,
    PRELIVE,
    RETIRED,
    RegistryError,
    check_ids,
    choice,
    flag,
    ids,
    parameters,
    read_fields,
)
from open_familyoffice.graph import reliance
from open_familyoffice.overnight import opens
from open_familyoffice.pooling import pool_spec
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.spec import MAX_LEVERAGE
from open_familyoffice.site import wanted
from open_familyoffice.sizing import passive
from open_familyoffice.storage import yaml_text
from open_familyoffice.switching import regime as regime_switch
from open_familyoffice.weightings import (
    SHARED_POOL,
    WEIGHTINGS,
    WINDOWED_WEIGHTINGS,
    fixed_weights,
    read_buffer,
    read_cap,
    read_chosen_by_results,
    read_weighting,
)

__all__ = ["LIVE", "MAX_LEVERAGE", "MONTH_CODES", "PRELIVE", "RETIRED", "STYLES", "Chain",
           "Contract", "SHARED_POOL", "WEIGHTINGS", "WINDOWED_WEIGHTINGS"]  # fmt: skip

REGISTRY = Path(__file__).resolve().parents[1] / "registry"
KINDS = ("datasets", "tickers", "strategies", "portfolios")
# A listed future is in FUTURES, whatever its underlying. An option on a future is in
# FUTURES_OPTIONS, and an option on any other ticker is in OPTIONS. So a ticker is in one market.
FUTURES, OPTIONS, FUTURES_OPTIONS = "futures", "options", "futures options"
ECONOMIC = "economic"  # a series such as CPI or GDP, which doesn't trade (#560)
PREDICTION = "prediction markets"  # a series of event contracts, such as Kalshi's Fed markets
CRYPTO = "crypto"  # a coin; a tradable one must trade on a regulated venue (#1701)
SPORTS_BETTING = "sports betting"  # odds on matches, which a betting strategy replays
ART = "art"  # shares in one painting, which a UK investor can't sell on (#1710)
MARKETS = (
    "equities", "bonds", FX, "commodities", CRYPTO, SPORTS_BETTING, PREDICTION, ART,
    FUTURES, OPTIONS, FUTURES_OPTIONS, ECONOMIC)  # fmt: skip
UNTRADED = (ART, ECONOMIC)  # the markets whose every ticker has tradable: false
DAILY = "daily"  # the bars of every series, except an hourly unit's
HOURLY = "hourly"  # the bars of an hourly unit's series, which the store keeps apart (#840)
HORIZONS = ("quarterly", "monthly", "weekly", DAILY, HOURLY)
ACCESS = ("free", "key", "paid")  # free, a free key, or a paid plan
# Whether a dataset keeps delisted or expired assets (free), drops them (biased), or doesn't say.
SURVIVORSHIP = ("free", "biased", "unknown")
# What the public site may show from a dataset: its values, or only results derived from it.
# Or nothing yet, while its terms are unread or need a contract (#340).
PUBLISH = ("raw", "derived", "none")
STATUSES, ACTIVE = (PRELIVE, LIVE, RETIRED), (PRELIVE, LIVE)  # ACTIVE: the tick pulls its data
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
    tradable: bool = True  # False for an index or FRED's CPI: its venue is its publisher (#560)
    spread: Spread | None = None  # its quoted spread, for a liquid fund (#841)
    wikipedia: str | None = None  # its article on English Wikipedia, for page views (#964)
    aliases: tuple[str, ...] = ()  # other names that news gives it, in lower case (#963)
    title_names: tuple[str, ...] = ()  # allowlisted page-title names for GDELT (#3447)
    exact_aliases: tuple[str, ...] = ()  # GDELT's names for it, legal suffix kept (#4316)
    rates: Rates | None = None  # a tradable currency pair's, and only a pair's (#1081)
    fees: str | None = None  # the costs.VENUES key whose fee each fill pays, if not the run's
    events: str | None = None  # the ticker of the events that cancel a taker's order (#2852)
    hourly: Source | None = None  # hourly bars source when not the first (#1360)
    team: str | None = None  # its country's national team, as cups names it (#1912)
    dividend_source: str | None = None  # its dividends' country, if not its currency's (#2475)
    value_field: str | None = None  # the field its research profile reads, if not "value"
    replication: contracts.Replication | None = None  # an options index's cost to copy (#3925)
    a_share: str | None = None  # an A share's board, one of a_shares.BOARDS (#1547)
    strategies: list[str] = field(default_factory=list)  # the strategies that trade it
    portfolios: list[str] = field(default_factory=list)  # the portfolios that hold them

    def price(self, bars: str) -> Source:
        """The series of the ticker's bars: its hourly source for hourly bars, else its first.

        Args:
            bars: The bars, ``"daily"`` or ``"hourly"`` (``schedule.DAILY``, ``schedule.HOURLY``).

        Returns:
            :attr:`hourly` for hourly bars when the ticker has one, else its first source.
        """
        return self.hourly if bars == HOURLY and self.hourly is not None else self.sources[0]

    def price_in(self, series: Collection[Source]) -> Source:
        """The series of the ticker's bars among ``series``, the series a run has read.

        A run reads the hourly source only for an hourly strategy (:meth:`price`). So the
        hourly source is the ticker's bars when it is there, and the first source is otherwise.

        Args:
            series: The series that the run has read.

        Returns:
            :attr:`hourly` when it is in ``series``, else the ticker's first source.
        """
        return self.hourly if self.hourly is not None and self.hourly in series else self.sources[0]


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
    reads: tuple[str, ...] = ()  # tickers the rule reads with ticker() but never trades (#1411)
    model: model_spec.ModelSpec | None = None  # language model provenance and O10 date (#800)
    fill: str = opens.AT_CLOSE  # the price of the day's bar that its orders fill at (#2092)
    baskets: tuple[str, ...] = ()  # the baskets that its tickers come from (#3327)
    passive: passive.Passive | None = None  # the weights it buys and holds, no signal (#3933)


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
    cap: float | None = None  # a shared_pool strategy's most capital, as a share (#1427)
    regime: regime_switch.Regime | None = None  # the regime weighting's switch (#3126)
    wanted: tuple[wanted.Wanted, ...] = ()  # datasets that would improve this portfolio (#1039)
    buffer: float | None = None  # the trading buffer on its net weights (#1640)
    pool: pool_spec.PoolSpec | None = None  # a shared pool's budget, sizes and gates (#3485)
    chosen_by_results: date | None = None  # when members were chosen by their results (#4253)


@dataclass
class Registry:
    """Every unit, by kind and then by id, in id order."""

    datasets: dict[str, Dataset]
    tickers: dict[str, Ticker]
    strategies: dict[str, Strategy]
    portfolios: dict[str, Portfolio]
    baskets: dict[str, Basket] = field(default_factory=dict)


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
            block of another market. Or a ticker in a market of :data:`UNTRADED` is tradable.
            Or a tradable crypto ticker trades on a venue that is not regulated. Or
            the venue or the currency is too long for a tag (:func:`fields.tag`).
    """
    required = {"name", "market", "venue", "regulated", "currency", "sources"}
    optional = {
        "contract", "chain", "tradable", "spread", "wikipedia", "aliases", "title_names",
        "exact_aliases", "rates", "fees", "hourly", "team", "dividend_source", "value_field",
        "events", "replication", "a_share"}  # fmt: skip
    f = read_fields(path, data, required, optional)
    market = choice(path, "market", f["market"], MARKETS)
    tradable = flag(path, "tradable", f["tradable"]) if "tradable" in f else True
    if market in UNTRADED and tradable:
        raise RegistryError(f"{path}: a ticker in {market} doesn't trade: set tradable: false")
    regulated = flag(path, "regulated", f["regulated"])
    # Tradable crypto needs a regulated venue; signal-only coins set tradable: false (#1701).
    if market == CRYPTO and tradable and not regulated:
        why = "a tradable crypto ticker needs a regulated venue: take its prices from"
        raise RegistryError(f"{path}: {why} coinbase-exchange, or set tradable: false")
    wants = {FUTURES: "contract", OPTIONS: "chain", FUTURES_OPTIONS: "chain"}.get(market)
    contracts.check_blocks(path, market, wants, f)
    hourly = (_sources(path, "hourly", [f["hourly"]], 1)[0] if "hourly" in f
              else None)  # fmt: skip # pragma: no mutate, equivalent
    return Ticker(path.stem, f["name"], market, fields.tag(path, "venue", f["venue"]),
                  regulated, fields.tag(path, "currency", f["currency"]),
                  _sources(path, "sources", f["sources"], 1),
                  contract(path, f["contract"]) if "contract" in f else None,
                  chain(path, f["chain"]) if "chain" in f else None, tradable,
                  spread(path, f["spread"]) if "spread" in f else None,
                  fields.title(path, f["wikipedia"]) if "wikipedia" in f else None,
                  aliases=fields.aliases(path, f.get("aliases", [])),
                  title_names=fields.aliases(path, f.get("title_names", []), "title_names"),
                  exact_aliases=fields.aliases(path, f.get("exact_aliases", []), "exact_aliases"),
                  rates=rates(path, f.get("rates"), market == FX and tradable),
                  a_share=a_shares.parse(path, f), fees=a_shares.fees(f), events=f.get("events"),
                  team=fields.team(path, f["team"]) if "team" in f else None, hourly=hourly,
                  dividend_source=fields.country(path, "dividend_source", f),
                  value_field=fields.key(path, "value_field", f),
                  replication=contracts.replication(path, f.get("replication")))  # fmt: skip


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
                {"reads", "datasets", "parameters", "rule", "edges", "search", "benchmark",
                 "leverage", "family", "wanted", "source", "model", "fill", "basket",
                 "passive"})  # fmt: skip
    tickers = ids(path, "tickers", f["tickers"])
    if not tickers:
        raise RegistryError(f"{path}: tickers names no ticker")
    reads = ids(path, "reads", f["reads"]) if "reads" in f else ()
    if overlap := ", ".join(t for t in reads if t in tickers):
        raise RegistryError(f"{path}: reads repeats ticker(s) already in tickers: {overlap}")
    held = passive.parse(path, f, tickers)
    benchmark = passive.benchmark(path, f, held)
    named = parameters(path, f.get("parameters", {}))
    try:
        compiled = expr.compile_rule(f["rule"]) if "rule" in f else None
        rule = None if compiled is None else spec.check(compiled, named, tickers, reads=reads)
        leverage = spec.leverage(f.get("leverage", 1.0), rule, named)
    except spec.SpecError as error:
        raise RegistryError(f"{path}: {error}") from error
    return Strategy(path.stem, f["name"], f["description"],
                    choice(path, "horizon", f["horizon"], HORIZONS),
                    choice(path, "status", f["status"], STATUSES), tickers,
                    _sources(path, "datasets", f.get("datasets", []), 0), named, rule=rule,
                    edges=reliance.parse(path, f.get("edges", []), "source" in f),
                    search=search.parse(path, f.get("search", {}), named),
                    benchmark=benchmark, leverage=leverage, fill=opens.parse(path, f, rule),
                    family=families.parse(path, f.get("family")),
                    wanted=wanted.parse(path, f.get("wanted", [])),
                    source=source_dates.parse(path, f.get("source")),
                    reads=reads, model=model_spec.parse(path, f.get("model")),
                    baskets=f.get("basket", ()), passive=held)  # fmt: skip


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
                    {"weighting", "window", "cap", "wanted", "regime", "buffer",
                     "pool", "chosen_by_results"})  # fmt: skip
    if not isinstance(f["strategies"], list) or not f["strategies"]:
        raise RegistryError(f"{path}: strategies is not a list with at least one strategy")
    holdings = []
    for item in f["strategies"]:
        h = read_fields(path, item, {"strategy"}, {"weight"})
        weight = h.get("weight")
        if weight is not None and (not isinstance(weight, int | float) or weight <= 0):
            raise RegistryError(f"{path}: the weight of {h['strategy']} is not positive")
        holdings.append(Holding(str(h["strategy"]), None if weight is None else float(weight)))
    held = ids(path, "strategies", [h.strategy for h in holdings])  # each strategy once
    given = fixed_weights(path, [h.weight for h in holdings])
    status = choice(path, "status", f["status"], STATUSES)
    weighting, window = read_weighting(path, f, given)
    regime = regime_switch.read(path, f, held, _strategy)
    return Portfolio(path.stem, f["name"], f["description"], status, tuple(holdings), [], weighting,
                     window, read_cap(path, f, weighting), regime,
                     wanted.parse(path, f.get("wanted", [])), read_buffer(path, f),
                     pool_spec.read(path, f, weighting, held),
                     read_chosen_by_results(path, f))  # fmt: skip


READERS = {"datasets": _dataset, "tickers": _ticker, "strategies": _strategy,
           "portfolios": _portfolio, baskets.FOLDER: baskets.parse}  # fmt: skip


def _read(root: Path, kind: str, groups: dict[str, Basket]) -> dict[str, Any]:
    """Every unit of one kind, by id, in id order.

    Args:
        root: The registry's folder.
        kind: One of :data:`READERS`.
        groups: Every basket, by id, for the strategies that name one.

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
        data = yaml_text.parse(text)
        units[path.stem] = READERS[kind](
            path, baskets.expand(path, data, groups) if kind == "strategies" else data)  # fmt: skip
    return units


def load(root: Path = REGISTRY) -> Registry:
    """Read the registry, check every reference, and fill in the links back.

    A wrong unit, or a reference to a unit that doesn't exist, stops the load. The
    :class:`RegistryError` names the unit's file.

    Args:
        root: The registry's folder.

    Returns:
        The registry.

    Raises:
        RegistryError: A strategy names an untradable ticker or an unlisted series.
    """
    from open_familyoffice import unit_links  # it reads this module's types
    from open_familyoffice.sizing.rules import check_margin

    groups = _read(root, baskets.FOLDER, {})  # pragma: no mutate, equivalent: unused for baskets
    reg = Registry(*[*(_read(root, kind, groups) for kind in KINDS), groups])
    unit_links.tickers(reg)
    baskets.check(reg)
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
        unit_links.benchmark(reg, s)
        families.check(reg.strategies, s)
        passive.check(reg, s)
        check_margin(s, reg.tickers)
        opens.check(reg, s)
        unit_links.abroad(reg, s)
        unit_links.rule_series(reg, s, f"strategies/{s.id}")
        for ticker in s.tickers:
            reg.tickers[ticker].strategies.append(s.id)
        for dataset in dict.fromkeys(d.dataset for d in s.datasets):
            reg.datasets[dataset].strategies.append(s.id)
    unit_links.portfolios(reg)
    return reg
