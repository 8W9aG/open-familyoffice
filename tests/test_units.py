"""The registry of units: its checks, and the links back between units."""

# Reads data: registry/README.md, units

import re
import textwrap
from datetime import date
from pathlib import Path

import pytest

from open_familyoffice import draw, units
from open_familyoffice.costs import currency
from open_familyoffice.overnight import opens
from open_familyoffice.research.markets import priced
from open_familyoffice.sizing import passive
from open_familyoffice.sizing.rules import MARKET_MARGIN
from open_familyoffice.storage.symbol_windows import symbols, window
from open_familyoffice.units import REGISTRY, RegistryError, Source, load

DATASET = """
name: Prices
description: Daily prices.
provider: A provider
url: https://example.org/
access: free
frequencies: [daily, hourly]
survivorship: free
publish: raw
"""
TICKER = """
name: A fund
market: equities
venue: An exchange
regulated: true
currency: USD
sources:
  - dataset: prices
    symbol: {symbol}
"""
FUTURE = """
name: E-mini S&P 500
market: futures
venue: CME
regulated: true
currency: USD
sources:
  - dataset: prices
    symbol: ES=F
contract:
  multiplier: 50
  months: [Z, H, U, M]
  roll: 5 days before expiry, to the next quarterly contract
  trigger: days before expiry
  adjustment: ratio
"""
LAST_DAY = """  last_trading_day:
    month: {month}
    from: {anchor}
    bars: {bars}
"""
OPTION = """
name: Options on AAA
market: {market}
venue: Cboe
regulated: true
currency: USD
sources:
  - dataset: prices
    symbol: AAA-options
chain:
  underlying: {underlying}
  style: american
  multiplier: 100
"""
# A portfolio's fields before its strategies.
P = "name: N\ndescription: D\nstatus: prelive\nstrategies:\n"
RATES = "datasets:\n  - dataset: rates\n    symbol: DGS10\n"  # a series beyond its tickers
# The series' own ticker: every series a strategy reads is registered (#851).
RATE = """
name: A yield
market: economic
venue: A publisher
regulated: false
currency: USD
tradable: false
sources:
  - dataset: rates
    symbol: DGS10
"""
STRATEGY = """
name: A strategy
description: Buys and holds.
horizon: daily
status: prelive
tickers: [{tickers}]
"""


def _write(root: Path, kind: str, unit: str, text: str) -> None:
    (root / kind).mkdir(parents=True, exist_ok=True)
    (root / kind / f"{unit}.yaml").write_text(textwrap.dedent(text))


@pytest.fixture
def root(tmp_path):
    """A registry with one dataset, two tickers, two strategies and one portfolio."""
    _write(tmp_path, "datasets", "prices", DATASET)
    _write(tmp_path, "datasets", "rates", DATASET)
    _write(tmp_path, "tickers", "AAA", TICKER.format(symbol="AAA"))
    _write(tmp_path, "tickers", "BBB", TICKER.format(symbol="BBB"))
    _write(tmp_path, "tickers", "DGS10", RATE)
    _write(tmp_path, "strategies", "hold-a", STRATEGY.format(tickers="AAA") + RATES)
    _write(tmp_path, "strategies", "pair", STRATEGY.format(tickers="AAA, BBB"))
    _write(
        tmp_path,
        "portfolios",
        "mix",
        """
        name: A mix
        description: Both strategies.
        status: prelive
        strategies:
          - strategy: hold-a
            weight: 0.25
          - strategy: pair
            weight: 0.75
        """,
    )
    return tmp_path


def test_the_links_back_name_every_unit_that_uses_a_unit(root):
    reg = load(root)
    assert reg.datasets["prices"].tickers == ["AAA", "BBB"]
    assert (
        reg.datasets["rates"].strategies == ["hold-a"] and reg.datasets["prices"].strategies == []
    )
    assert reg.tickers["AAA"].strategies == ["hold-a", "pair"]
    assert reg.tickers["BBB"].strategies == ["pair"]
    assert reg.tickers["AAA"].portfolios == ["mix"] and reg.tickers["BBB"].portfolios == ["mix"]
    assert reg.strategies["pair"].portfolios == ["mix"]
    assert reg.portfolios["mix"].tickers == ["AAA", "BBB"]  # each ticker once, in order
    assert [h.weight for h in reg.portfolios["mix"].holdings] == [0.25, 0.75]
    assert (reg.portfolios["mix"].name, reg.portfolios["mix"].description) == (
        "A mix",
        "Both strategies.",
    )


def test_the_fields_are_read_into_the_unit(root):
    reg = load(root)
    d, t, s = reg.datasets["prices"], reg.tickers["AAA"], reg.strategies["hold-a"]
    assert (d.name, d.provider, d.url, d.access, d.frequencies) == (
        "Prices",
        "A provider",
        "https://example.org/",
        "free",
        ("daily", "hourly"),
    )
    assert (t.name, t.market, t.venue, t.currency) == ("A fund", "equities", "An exchange", "USD")
    assert d.survivorship == "free" and t.regulated is True
    assert (d.id, d.description, d.publish) == ("prices", "Daily prices.", "raw")
    assert t.sources == (units.Source("prices", "AAA"),)
    assert (s.name, s.description) == ("A strategy", "Buys and holds.")
    assert (s.horizon, s.status, s.tickers) == ("daily", "prelive", ("AAA",))
    assert s.datasets == (units.Source("rates", "DGS10"),)


def test_each_optional_field_of_a_ticker_reaches_the_unit():
    sources = [{"dataset": "prices", "symbol": "X"}]
    source = {"source": "https://example.org/", "checked": date(2026, 12, 2)}
    base = {"name": "X", "venue": "V", "regulated": True, "currency": "USD", "sources": sources}
    pair = units._ticker(Path("tickers/pair.yaml"), base | {
        "market": "fx", "spread": {"bps": 2, "since": date(2024, 1, 1)} | source,
        "wikipedia": "A pair", "aliases": ["the pair"], "title_names": ["pair title"],
        "exact_aliases": ["pair co"],
        "rates": {"base": "R1", "quote": "R2"}, "fees": "ibkr-fx", "team": "Wales"})  # fmt: skip
    assert pair.spread is not None and pair.spread.bps == 2
    assert (pair.wikipedia, pair.aliases, pair.title_names, pair.exact_aliases) == (
        "A_pair", ("the pair",), ("pair title",), ("pair co",))  # fmt: skip
    assert pair.rates is not None and (pair.rates.base, pair.rates.quote) == ("R1", "R2")
    assert (pair.fees, pair.team, pair.replication) == ("ibkr-fx", "Wales", None)
    index = units._ticker(Path("tickers/index.yaml"), base | {
        "market": "options", "replication": {"roll_bps": 5} | source})  # fmt: skip
    assert index.replication is not None and index.replication.roll_bps == 5


def test_a_ticker_names_the_country_its_dividends_come_from(root):
    _write(root, "tickers", "CHX", TICKER.format(symbol="CHX") + "dividend_source: CH\n")
    reg = load(root)
    assert reg.tickers["CHX"].dividend_source == "CH"
    assert reg.tickers["AAA"].dividend_source is None  # none given


@pytest.mark.parametrize("value", ["ch", "CHE", "", 1])
def test_a_dividend_source_must_be_a_country_code(root, value):
    _write(root, "tickers", "x", TICKER.format(symbol="x") + f"dividend_source: {value!r}\n")
    message = f"tickers/x.yaml: dividend_source {value!r} must be an ISO 3166 country code"
    with pytest.raises(RegistryError, match=re.escape(message) + ", such as CH$"):
        load(root)


def test_a_ticker_names_the_field_its_profile_reads(root):
    _write(root, "tickers", "COT", TICKER.format(symbol="COT") + "value_field: noncomm_net\n")
    reg = load(root)
    assert reg.tickers["COT"].value_field == "noncomm_net"
    assert reg.tickers["AAA"].value_field is None  # none given


@pytest.mark.parametrize("value", ["Noncomm", "1net", "net-long", "", 1])
def test_a_value_field_must_be_a_key(root, value):
    _write(root, "tickers", "x", TICKER.format(symbol="x") + f"value_field: {value!r}\n")
    message = f"tickers/x.yaml: value_field {value!r} must be a key such as noncomm_net"
    with pytest.raises(RegistryError, match=re.escape(message) + "$"):
        load(root)


def test_a_strategy_reads_its_parameters_in_order(root):
    text = (
        STRATEGY.format(tickers="AAA")
        + "parameters:\n  lookback: 20\n  hedge: true\n  band: 0.5\n  rule: momentum\n"
    )
    _write(root, "strategies", "p", text)
    p = load(root).strategies["p"]
    assert p.parameters == {"lookback": 20, "hedge": True, "band": 0.5, "rule": "momentum"}
    assert list(p.parameters) == ["lookback", "hedge", "band", "rule"]
    assert load(root).strategies["pair"].parameters == {}  # none given


def test_a_future_and_option_chains_are_read_with_their_blocks(root):
    _write(root, "tickers", "ES", FUTURE)
    _write(root, "tickers", "AAA-opt", OPTION.format(market="options", underlying="AAA"))
    _write(root, "tickers", "ES-opt", OPTION.format(market="futures options", underlying="ES"))
    reg = load(root)
    es, opt, fop = reg.tickers["ES"], reg.tickers["AAA-opt"], reg.tickers["ES-opt"]
    assert es.contract == units.Contract(
        50.0,
        ("H", "M", "U", "Z"),
        "5 days before expiry, to the next quarterly contract",
        "days before expiry",
        "ratio",
    )  # the months in calendar order
    assert es.chain is None and opt.contract is None and fop.contract is None
    assert opt.chain == units.Chain("AAA", "american", 100.0)
    assert fop.chain == units.Chain("ES", "american", 100.0)
    assert reg.tickers["AAA"].contract is None and reg.tickers["AAA"].chain is None


@pytest.mark.parametrize(
    ("anchor", "bars", "read"),
    [
        ("start", 10, "start"),
        ("end", 0, "end"),
        (14, 0, 14),
        (1, 0, 1),
        (31, 0, 31),
        ('"third friday"', 2, "third friday"),
    ],
)
def test_a_provider_future_reads_its_last_trading_day(root, anchor, bars, read):
    from open_familyoffice.costs.contracts import LastDay

    text = FUTURE.replace("trigger: days before expiry", "trigger: provider")
    _write(root, "tickers", "ES", text + LAST_DAY.format(month=-1, anchor=anchor, bars=bars))
    assert load(root).tickers["ES"].contract.last_trading_day == LastDay(-1, read, bars)
    # An unadjusted provider series needs no rule (#464), and a chain may state one.
    _write(root, "tickers", "ES", text.replace("adjustment: ratio", "adjustment: none"))
    assert load(root).tickers["ES"].contract.last_trading_day is None
    _write(root, "tickers", "ES", FUTURE + LAST_DAY.format(month=0, anchor=anchor, bars=bars))
    assert load(root).tickers["ES"].contract.last_trading_day == LastDay(0, read, bars)


def test_a_future_states_that_its_rolls_do_not_move(root):
    text = FUTURE + LAST_DAY.format(month=0, anchor="end", bars=0).rstrip("\n")

    def moves(value: str) -> bool:
        _write(root, "tickers", "ES", f"{text}\n    moves: {value}\n")
        return load(root).tickers["ES"].contract.last_trading_day.moves

    _write(root, "tickers", "ES", text + "\n")
    assert load(root).tickers["ES"].contract.last_trading_day.moves is True  # by default
    assert moves("false") is False and moves("true") is True
    message = "last_trading_day moves 0 is not true or false"
    with pytest.raises(RegistryError, match=f"ES.yaml: {message}$"):
        moves("0")


def test_the_new_markets_are_in_markets():
    assert units.MARKETS[-4:] == ("futures", "options", "futures options", "economic")
    assert units.MARKETS[-4:] == (units.FUTURES, units.OPTIONS, units.FUTURES_OPTIONS,
                                  units.ECONOMIC)  # fmt: skip
    assert units.UNTRADED == ("art", "nft", "memecoins", "economic")
    assert units.UNREPORTED == ("art", "nft", "memecoins")
    assert {units.ART, units.NFT, units.MEMECOINS} <= set(units.MARKETS)


def test_a_listed_property_fund_is_treated_as_an_equity_fund_is():
    assert units.REAL_ESTATE in units.MARKETS and units.REAL_ESTATE not in units.UNTRADED
    assert units.LISTED == ("equities", "real estate")
    for markets in (passive.MARKETS, currency.FUNDED, opens.MARKETS):
        assert {"equities", "real estate"} <= set(markets)
    assert MARKET_MARGIN["real estate"] == MARKET_MARGIN["equities"]
    reg = units.load()
    assert "real estate" in draw.TRADED
    assert reg.tickers["VNQ"].market == "real estate" and not reg.tickers["UK-HOMES"].tradable
    assert set(priced(reg)["real estate"]) == set(units.HORIZONS)


@pytest.mark.parametrize(
    ("market", "underlying", "message"),
    [
        ("options", "ES", "underlying 'ES' is a future: an option on it is in futures options"),
        (
            "futures options",
            "AAA",
            "underlying 'AAA' is in equities: a futures option is on a future",
        ),
        ("options", "AAA-opt", "underlying 'AAA-opt' is an option: a chain is on a ticker that"),
        ("options", "ES-opt", "underlying 'ES-opt' is an option: a chain is on a ticker that"),
        ("options", "nope", "underlying 'nope' is not in the registry"),
    ],
)
def test_a_chain_must_be_on_a_ticker_of_the_right_market(root, market, underlying, message):
    _write(root, "tickers", "ES", FUTURE)
    _write(root, "tickers", "AAA-opt", OPTION.format(market="options", underlying="AAA"))
    _write(root, "tickers", "ES-opt", OPTION.format(market="futures options", underlying="ES"))
    _write(root, "tickers", "x", OPTION.format(market=market, underlying=underlying))
    with pytest.raises(RegistryError, match=f"^tickers/x: {re.escape(message)}"):
        load(root)


def test_a_ticker_from_one_dataset_twice_is_listed_once(root):
    _write(
        root,
        "tickers",
        "AAA",
        TICKER.format(symbol="AAA") + "  - dataset: prices\n    symbol: A2\n",
    )
    assert load(root).datasets["prices"].tickers == ["AAA", "BBB"]


def test_a_portfolio_with_no_weights_is_fine(root):
    _write(
        root,
        "portfolios",
        "mix",
        "name: M\ndescription: D\nstatus: prelive\nstrategies:\n  - strategy: pair\n",
    )
    assert load(root).portfolios["mix"].holdings == (units.Holding("pair", None),)


def test_an_empty_registry_has_no_units(tmp_path):
    reg = load(tmp_path)
    assert (reg.datasets, reg.tickers, reg.strategies, reg.portfolios) == ({}, {}, {}, {})


def test_the_projects_own_registry_loads():
    reg = load()
    assert "yahoo-finance" in reg.datasets and "SPY" in reg.tickers


@pytest.mark.parametrize(
    ("kind", "unit", "text", "message"),
    [
        ("datasets", "x", "[1, 2]", "not a mapping"),
        (
            "datasets",
            "x",
            "name: N\n",
            "missing access, description, frequencies, provider, publish, survivorship, url",
        ),
        (
            "datasets",
            "x",
            DATASET.replace("survivorship: free", "survivorship: fine"),
            "survivorship 'fine' is not one of free, biased, unknown",
        ),
        (
            "datasets",
            "x",
            DATASET.replace("publish: raw", "publish: all"),
            "publish 'all' is not one of raw, derived, none",
        ),
        (
            "tickers",
            "CCC",
            TICKER.format(symbol="C").replace("regulated: true\n", ""),
            "missing regulated",
        ),
        (
            "tickers",
            "CCC",
            TICKER.format(symbol="C").replace("regulated: true", "regulated: yes please"),
            "regulated 'yes please' is not true or false",
        ),
        (
            "tickers",
            "CCC",
            TICKER.format(symbol="C").replace("regulated: true", "regulated: 1"),
            "regulated 1 is not true or false",
        ),
        ("datasets", "x", DATASET + "colour: red\n", "unknown colour"),
        (
            "datasets",
            "x",
            DATASET.replace("access: free", "access: cheap"),
            "access 'cheap' is not one of free, key, paid",
        ),
        (
            "datasets",
            "x",
            DATASET.replace("[daily, hourly]", "[daily, yearly]"),
            "frequency 'yearly'",
        ),
        (
            "datasets",
            "x",
            DATASET.replace("[daily, hourly]", "daily"),
            "frequencies is not a list of ids",
        ),
        (
            "datasets",
            "x",
            DATASET.replace("[daily, hourly]", "[daily, daily]"),
            "frequencies names an id twice",
        ),
        ("datasets", "bad id", DATASET, "'bad id' is not a valid id"),
        ("tickers", "CCC", TICKER.format(symbol="C").replace("equities", "wine"), "market 'wine'"),
        (
            "tickers",
            "CCC",
            TICKER.format(symbol="C").replace("dataset: prices", "dataset: nope"),
            "tickers/CCC: dataset 'nope' is not in the registry",
        ),
        (
            "tickers",
            "CCC",
            "name: N\nmarket: fx\nvenue: V\nregulated: true\ncurrency: USD\nsources: []\n",
            "sources is not a list of at least 1 source",
        ),
        (
            "tickers",
            "CCC",
            "name: N\nmarket: fx\nvenue: V\nregulated: true\ncurrency: USD\n"
            "sources:\n  - dataset: prices\n",
            "missing symbol",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="ZZZ"),
            "strategies/s: ticker 'ZZZ' is not in the registry",
        ),
        ("strategies", "s", STRATEGY.format(tickers=""), "tickers names no ticker"),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA").replace("daily", "yearly"),
            "horizon 'yearly'",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA").replace("prelive", "paper trade"),
            "status 'paper trade'",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA") + RATES.replace("rates", "nope"),
            "strategies/s: dataset 'nope'",
        ),
        (
            "portfolios",
            "p",
            "name: N\ndescription: D\nstatus: prelive\nstrategies: []\n",
            "at least one strategy",
        ),
        (
            "portfolios",
            "p",
            (P + "  - strategy: pair\n").replace("prelive", "paper trade"),
            "p.yaml: status 'paper trade'",
        ),
        (
            "portfolios",
            "p",
            P + "  - strategy: nope\n",
            "portfolios/p: strategy 'nope'",
        ),
        (
            "portfolios",
            "p",
            P + "  - strategy: pair\n  - strategy: pair\n",
            "strategies names an id twice",
        ),
        (
            "portfolios",
            "p",
            P + "  - strategy: pair\n    weight: 0\n",
            "the weight of pair is not positive",
        ),
        (
            "portfolios",
            "p",
            P + "  - strategy: pair\n    weight: high\n",
            "the weight of pair is not positive",
        ),
        (
            "portfolios",
            "p",
            P + "  - strategy: pair\n    weight: 0.5\n  - strategy: hold-a\n",
            "give every strategy a weight, or none",
        ),
        (
            "portfolios",
            "p",
            P + "  - strategy: pair\n    weight: 0.5\n  - strategy: hold-a\n    weight: 0.4\n",
            "the weights sum to 0.9, not 1",
        ),
        (
            "tickers",
            "CCC",
            TICKER.format(symbol="C") + "colour: red\n",
            "unknown colour",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA") + "datasets: rates\n",
            "datasets is not a list of at least 0 source",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA").replace("[AAA]", "AAA"),
            "tickers is not a list of ids",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA").replace("status: prelive\n", ""),
            "missing status",
        ),
        ("portfolios", "p", "name: N\nstrategies:\n  - strategy: pair\n", "missing description"),
        ("portfolios", "p", P + "  - strategy: pair\n    colour: red\n", "unknown colour"),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA") + "parameters: [1, 2]\n",
            "parameters is not a mapping of names to values",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA") + "parameters:\n  1: 2\n",
            "the parameter name 1 is not a string",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA") + "parameters:\n  windows: [5, 20]\n",
            "parameter windows is ",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA") + "parameters:\n  lookback:\n",
            "parameter lookback is None: give one value",
        ),
        (
            "strategies",
            "s",
            STRATEGY.format(tickers="AAA") + "parameters:\n  bands: {low: 1}\n",
            "parameter bands is ",
        ),
        (
            "tickers",
            "x",
            FUTURE.split("contract:")[0],
            "a ticker in futures needs a contract block",
        ),
        (
            "tickers",
            "x",
            OPTION.format(market="options", underlying="AAA").split("chain:")[0],
            "a ticker in options needs a chain block",
        ),
        (
            "tickers",
            "x",
            OPTION.format(market="futures options", underlying="ES").split("chain:")[0],
            "a ticker in futures options needs a chain block",
        ),
        (
            "tickers",
            "x",
            TICKER.format(symbol="X") + "contract:\n  multiplier: 1\n  months: [H]\n  roll: r\n",
            "a ticker in equities has no contract block",
        ),
        (
            "tickers",
            "x",
            FUTURE + "chain:\n  underlying: AAA\n  style: american\n  multiplier: 1\n",
            "a ticker in futures has no chain block",
        ),
        (
            "tickers",
            "x",
            TICKER.format(symbol="X")
            + "chain:\n  underlying: AAA\n  style: american\n  multiplier: 1\n",
            "a ticker in equities has no chain block",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("[Z, H, U, M]", "[H, A]"),
            "are not all of FGHJKMNQUVXZ",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("[Z, H, U, M]", "[H, H]"),
            "name a month twice",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("[Z, H, U, M]", "[]"),
            "months is not a list of month codes",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("[Z, H, U, M]", "H"),
            "months is not a list of month codes",
        ),
        ("tickers", "x", FUTURE.replace("roll: 5 days", "roll: ' '\n  x: 5 days"), "unknown x"),
        (
            "tickers",
            "x",
            FUTURE.replace(
                "roll: 5 days before expiry, to the next quarterly contract", "roll: ' '"
            ),
            "the roll is empty",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("roll: 5 days before expiry, to the next quarterly contract", "roll: 3"),
            "the roll is empty",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("trigger: days before expiry", "trigger: luck"),
            "trigger 'luck' is not one of volume, open interest, days before expiry, provider",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("adjustment: ratio", "adjustment: smooth"),
            "adjustment 'smooth' is not one of ratio, difference, none",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("  adjustment: ratio\n", ""),
            "adjustment",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("trigger: days before expiry", "trigger: provider"),
            "a provider's series is adjusted by ratio only, and needs a last_trading_day",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("trigger: days before expiry", "trigger: provider").replace(
                "adjustment: ratio", "adjustment: difference"
            )
            + LAST_DAY.format(month=0, anchor="end", bars=0),
            "a provider's series is adjusted by ratio only",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=1, anchor="end", bars=0),
            "last_trading_day month 1 is not 0 or -1",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month="true", anchor="end", bars=0),
            "last_trading_day month True is not 0 or -1",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=0, anchor="start", bars=0),
            "last_trading_day bars 0 is not a count of bars",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=0, anchor="end", bars=-1),
            "last_trading_day bars -1 is not a count of bars",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=0, anchor="end", bars="false"),
            "last_trading_day bars False is not a count of bars",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=0, anchor=32, bars=0),
            "last_trading_day from 32 is not start, end, a day of the month",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=0, anchor=0, bars=0),
            "last_trading_day from 0 is not start",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=0, anchor="true", bars=0),
            "last_trading_day from True is not start",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=0, anchor='"fifth friday"', bars=0),
            "last_trading_day from 'fifth friday' is not start",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=0, anchor='"third sunday"', bars=0),
            "last_trading_day from 'third sunday' is not start",
        ),
        (
            "tickers",
            "x",
            FUTURE + LAST_DAY.format(month=0, anchor='"friday"', bars=0),
            "last_trading_day from 'friday' is not start",
        ),
        (
            "tickers",
            "x",
            FUTURE + "  last_trading_day:\n    month: 0\n    from: end\n",
            "missing bars",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("multiplier: 50", "multiplier: 0"),
            "multiplier 0 is not a number above 0",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("multiplier: 50", "multiplier: -2.5"),
            "multiplier -2.5 is not a number above 0",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("multiplier: 50", "multiplier: true"),
            "multiplier True is not a number above 0",
        ),
        (
            "tickers",
            "x",
            FUTURE.replace("multiplier: 50", "multiplier: fifty"),
            "multiplier 'fifty' is not a number above 0",
        ),
        (
            "tickers",
            "x",
            OPTION.format(market="options", underlying="AAA").replace("american", "bermudan"),
            "style 'bermudan' is not one of american, european",
        ),
        (
            "tickers",
            "x",
            OPTION.format(market="options", underlying="AAA").replace(
                "multiplier: 100", "multiplier: 0"
            ),
            "multiplier 0 is not a number above 0",
        ),
    ],
)
def test_a_wrong_unit_stops_the_load_with_a_message_that_names_it(root, kind, unit, text, message):
    _write(root, kind, unit, text)
    with pytest.raises(RegistryError, match=message.replace("(", r"\(")) as error:
        load(root)
    assert f"{kind}/{unit}" in str(error.value)  # the message names the unit's file


def _set(root: Path, kind: str, unit: str, status: str) -> None:
    path = root / kind / f"{unit}.yaml"
    path.write_text(re.sub(r"(?m)^status: .*$", f"status: {status}", path.read_text()))


def test_a_live_portfolio_holds_live_strategies(root):
    for strategy in ("hold-a", "pair"):
        _set(root, "strategies", strategy, "live")
    _set(root, "portfolios", "mix", "live")
    assert load(root).portfolios["mix"].status == "live"


@pytest.mark.parametrize("status", ["prelive", "retired"])
def test_a_live_portfolio_cannot_hold_a_strategy_that_is_not_live(root, status):
    # So a strategy that a live portfolio relies on can't be retired, or go back to prelive.
    _set(root, "strategies", "hold-a", "live")
    _set(root, "strategies", "pair", status)
    _set(root, "portfolios", "mix", "live")
    with pytest.raises(RegistryError, match=f"portfolios/mix: it is live, so its strategy "
                       f"pair must be live, not {status}"):  # fmt: skip
        load(root)


def test_a_prelive_portfolio_cannot_hold_a_retired_strategy(root):
    _set(root, "strategies", "pair", "retired")
    with pytest.raises(RegistryError, match="portfolios/mix: its strategy pair is retired"):
        load(root)
    _set(root, "strategies", "pair", "live")  # prelive and live strategies are fine
    assert load(root).portfolios["mix"].status == "prelive"


def test_a_retired_portfolio_may_hold_any_strategy(root):
    _set(root, "strategies", "pair", "retired")
    _set(root, "portfolios", "mix", "retired")
    assert load(root).portfolios["mix"].status == "retired"


@pytest.mark.parametrize("url", ["http://example.org/", "ftp://example.org/", "example.org"])
def test_a_dataset_url_must_be_https(root, url):
    _write(root, "datasets", "plain", DATASET.replace("https://example.org/", url))
    with pytest.raises(
        RegistryError,
        match=f"datasets/plain.yaml: url '{re.escape(url)}' must start with https://$",
    ):
        load(root)


ECONOMIC_SERIES = """
name: Consumer prices
market: {market}
venue: FRED, Federal Reserve Bank of St. Louis
regulated: false
currency: USD
{tradable}
sources:
  - dataset: prices
    symbol: CPIAUCSL
"""


def test_a_ticker_is_tradable_unless_it_says_otherwise(root):
    _write(
        root,
        "tickers",
        "cpi",
        ECONOMIC_SERIES.format(market="economic", tradable="tradable: false"),
    )
    reg = load(root)
    assert reg.tickers["cpi"].tradable is False
    assert reg.tickers["cpi"].market == "economic"
    assert all(t.tradable for k, t in reg.tickers.items() if k not in ("cpi", "DGS10"))


@pytest.mark.parametrize("tradable", ["", "tradable: true"])
def test_an_economic_series_must_be_untradable(root, tradable):
    _write(root, "tickers", "cpi", ECONOMIC_SERIES.format(market="economic", tradable=tradable))
    with pytest.raises(
        RegistryError, match="a ticker in economic doesn't trade: set tradable: false$"
    ):
        load(root)


def test_a_memecoin_launchpad_is_registered_as_untradable():
    found = load().tickers["PUMPFUN"]
    assert (found.market, found.tradable, found.regulated) == (units.MEMECOINS, False, False)


@pytest.mark.parametrize("tradable", ["", "tradable: true"])
def test_a_painting_must_be_untradable(root, tradable):
    _write(root, "tickers", "MW-001", ECONOMIC_SERIES.format(market="art", tradable=tradable))
    with pytest.raises(RegistryError, match="a ticker in art doesn't trade: set tradable: false$"):
        load(root)
    fixed = ECONOMIC_SERIES.format(market="art", tradable="tradable: false")
    _write(root, "tickers", "MW-001", fixed)
    assert load(root).tickers["MW-001"].market == "art"


def test_an_untradable_ticker_may_be_in_another_market(root):
    _write(
        root, "tickers", "irx", ECONOMIC_SERIES.format(market="bonds", tradable="tradable: false")
    )
    assert load(root).tickers["irx"].tradable is False


def test_no_strategy_may_hold_an_untradable_ticker(root):
    _write(
        root, "tickers", "AAA", ECONOMIC_SERIES.format(market="bonds", tradable="tradable: false")
    )
    with pytest.raises(RegistryError, match=r"^strategies/[\w-]+: AAA can't be traded$"):
        load(root)


COIN = """
name: A coin
market: crypto
venue: {venue}
regulated: {regulated}
currency: USD
{tradable}
sources:
  - dataset: prices
    symbol: COIN-USD
"""


@pytest.mark.parametrize("tradable", ["", "tradable: true"])
def test_a_tradable_coin_needs_a_regulated_venue(root, tradable):
    _write(
        root,
        "tickers",
        "COIN-USD",
        COIN.format(venue="A composite", regulated="false", tradable=tradable),
    )
    with pytest.raises(
        RegistryError,
        match=r"/tickers/COIN-USD\.yaml: a tradable crypto ticker "
        r"needs a regulated venue: take its prices from coinbase-exchange, or set "
        r"tradable: false$",
    ):
        load(root)


def test_a_coin_that_is_only_a_signal_may_be_unregulated(root):
    _write(
        root,
        "tickers",
        "COIN-USD",
        COIN.format(venue="A composite", regulated="false", tradable="tradable: false"),
    )
    coin = load(root).tickers["COIN-USD"]
    assert (coin.tradable, coin.regulated) == (False, False)


def test_a_coin_on_a_regulated_venue_is_tradable(root):
    _write(
        root,
        "tickers",
        "COIN-USD",
        COIN.format(venue="Coinbase Exchange", regulated="true", tradable=""),
    )
    coin = load(root).tickers["COIN-USD"]
    assert (coin.tradable, coin.regulated, coin.venue) == (True, True, "Coinbase Exchange")


def test_another_market_may_trade_on_an_unregulated_venue(root):
    _write(
        root,
        "tickers",
        "COIN-USD",
        COIN.format(venue="A composite", regulated="false", tradable="").replace(
            "market: crypto", "market: equities"
        ),
    )
    coin = load(root).tickers["COIN-USD"]
    assert (coin.tradable, coin.regulated) == (True, False)


def test_the_registry_coins_trade_on_coinbase():
    reg = load()
    for coin in ("BTC-USD", "ETH-USD"):
        ticker = reg.tickers[coin]
        assert (ticker.market, ticker.regulated, ticker.venue) == (
            "crypto",
            True,
            "Coinbase Exchange",
        )
        assert ticker.sources == (Source("coinbase-exchange", coin),)
        assert ticker.hourly is None


def test_contract_and_chain_stay_importable_from_units():
    from open_familyoffice.costs import contracts

    assert units.Contract is contracts.Contract and units.Chain is contracts.Chain
    assert units.MONTH_CODES == contracts.MONTH_CODES and units.STYLES == contracts.STYLES


def test_tradable_must_be_true_or_false(root):
    _write(
        root, "tickers", "cpi", ECONOMIC_SERIES.format(market="bonds", tradable="tradable: maybe")
    )
    with pytest.raises(RegistryError, match="tradable 'maybe' is not true or false"):
        load(root)


def test_a_strategy_may_not_read_a_series_that_is_no_ticker(root):
    (root / "tickers" / "DGS10.yaml").unlink()
    with pytest.raises(
        RegistryError,
        match=r"^strategies/hold-a: rates DGS10 is no ticker's "
        r"source: register it in registry/tickers$",
    ):
        load(root)


def test_two_untradable_tickers_are_both_named(root):
    for unit in ("strategies/hold-a", "portfolios/mix"):  # leave pair, which holds both
        (root / f"{unit}.yaml").unlink()
    for ticker in ("AAA", "BBB"):
        series = ECONOMIC_SERIES.format(market="bonds", tradable="tradable: false")
        _write(root, "tickers", ticker, series.replace("CPIAUCSL", ticker))
    with pytest.raises(RegistryError, match=r"^strategies/pair: AAA, BBB can't be traded$"):
        load(root)


def test_two_series_that_are_no_ticker_are_both_named(root):
    (root / "tickers" / "DGS10.yaml").unlink()
    extra = RATES + "  - dataset: rates\n    symbol: DGS2\n"
    _write(root, "strategies", "hold-a", STRATEGY.format(tickers="AAA") + extra)
    with pytest.raises(RegistryError, match=r"^strategies/hold-a: rates DGS10, rates DGS2 is no"):
        load(root)


def test_the_s_and_p_100_universe_is_registered_with_prices_and_filings():
    readme = (REGISTRY / "README.md").read_text(encoding="utf-8")
    section = readme.split("## Universes", 1)[1].split("\n## ", 1)[0]
    members = section.split("```text", 1)[1].split("```", 1)[0].split()
    assert len(members) == len(set(members)) == 101  # Alphabet has two share classes
    reg = load()
    for ticker in members:
        datasets = {s.dataset: s.symbol for s in reg.tickers[ticker].sources}
        assert {"yahoo-finance", "sec-edgar"} <= set(datasets), ticker
        assert window(datasets["sec-edgar"])[0].isdigit(), ticker  # a CIK, maybe windowed
        assert reg.tickers[ticker].market == "equities" and reg.tickers[ticker].tradable


def test_the_departed_s_and_p_100_members_are_registered_with_their_index_symbol():
    readme = (REGISTRY / "README.md").read_text(encoding="utf-8")
    section = readme.split("## Universes", 1)[1].split("\n## ", 1)[0]
    departed = section.split("```text")[2].split("```", 1)[0].split()  # the second list
    assert len(departed) == len(set(departed)) == 39
    reg = load()
    for ticker in departed:
        sources = {s.dataset for s in reg.tickers[ticker].sources}
        assert {"yahoo-finance", "sec-edgar", "sec-xbrl", "index-history"} <= sources, ticker
        # The same CIKs in the same order. APA names two, each with a window (#2558).
        ciks = [window(s)[0] for s in symbols(reg.tickers[ticker], "sec-xbrl")]
        assert [window(s)[0] for s in symbols(reg.tickers[ticker], "sec-edgar")] == ciks
        assert all(cik.isdigit() for cik in ciks), ticker
    assert {s.symbol for s in reg.tickers["CL.N"].sources} >= {"CL"}  # CL itself is crude oil
    assert set(departed) <= set(reg.strategies["graham-defensive"].tickers)


def test_every_cik_sec_edgar_ticker_has_sec_insiders_pulled_daily():
    from open_familyoffice import tick
    from open_familyoffice.units import Source

    reg = load()
    # An issuer that sold rights names only its CIK, by which a rule finds its offers. AU also
    # names the CIK of its offer in 2010, which it left in 2023 (#4813). A small bank names it for
    # its earnings only (#4954).
    sold = {t for name in ("rights-offering-companies", "rights-offering-funds", "small-banks")
            for t in reg.baskets[name].members}  # fmt: skip
    issuers = {(t, s.symbol) for t in sold for s in reg.tickers[t].sources
               if Source("sec-insiders", s.symbol) not in reg.tickers[t].sources}  # fmt: skip
    cik_tickers = [
        (t.id, s.symbol)
        for t in reg.tickers.values()
        for s in t.sources
        if s.dataset == "sec-edgar"
        and window(s.symbol)[0].isdigit()
        and (t.id, s.symbol) not in issuers
    ]
    # 140 S&P 100, 17 departed (#1352), 12 extra CIKs (#2531, #2558, #4329), and 4 biotechs
    # (#3795). Also STX, WDC, PBR, LNG, SHEL, ASML, PWR, TSM, IBKR, AU, TXT, TSSI, NOC, CRCL,
    # HIMS, and NVO.
    assert len(cik_tickers) == 189
    for ticker, _cik in cik_tickers:
        sources = reg.tickers[ticker].sources
        edgar = {s.symbol for s in sources if s.dataset == "sec-edgar"}
        edgar -= {cik for t, cik in issuers if t == ticker}
        assert {s.symbol for s in sources if s.dataset == "sec-insiders"} == edgar, ticker
    assert "sec-insiders" not in {s.dataset for s in reg.tickers["SPIN-OFFS"].sources}
    wanted = tick.needs(reg, [])
    for _ticker, cik in cik_tickers:
        assert wanted[Source("sec-insiders", cik), "daily"] == "daily"


def test_strategy_benchmark_accepts_cash_or_tradable_ticker_and_rejects_bad_values(root):
    _write(root, "strategies", "cash-b", STRATEGY.format(tickers="AAA") + "benchmark: cash\n")
    _write(root, "strategies", "tick-b", STRATEGY.format(tickers="AAA") + "benchmark: BBB\n")
    reg = load(root)
    assert reg.strategies["cash-b"].benchmark == "cash"
    assert reg.strategies["tick-b"].benchmark == "BBB"
    assert reg.strategies["pair"].benchmark is None

    for bad_val in ("123", '""', "[AAA]"):
        _write(
            root, "strategies", "bad", STRATEGY.format(tickers="AAA") + f"benchmark: {bad_val}\n"
        )
        with pytest.raises(RegistryError, match="benchmark must be a ticker id or 'cash'"):
            load(root)
    (root / "strategies" / "bad.yaml").unlink()

    _write(root, "strategies", "miss", STRATEGY.format(tickers="AAA") + "benchmark: NOPE\n")
    with pytest.raises(RegistryError, match=r"^strategies/miss: benchmark 'NOPE' is not in"):
        load(root)
    (root / "strategies" / "miss.yaml").unlink()

    _write(
        root,
        "tickers",
        "INDX",
        TICKER.format(symbol="INDX") + "tradable: false\n",
    )
    _write(root, "strategies", "untr", STRATEGY.format(tickers="AAA") + "benchmark: INDX\n")
    with pytest.raises(RegistryError, match=r"^strategies/untr: benchmark INDX can't be traded"):
        load(root)


def test_strategy_family_names_the_root_of_a_registered_family(root):
    _write(root, "strategies", "rev", STRATEGY.format(tickers="AAA") + "family: pair\n")
    reg = load(root)
    assert reg.strategies["rev"].family == "pair"
    assert reg.strategies["pair"].family is None

    for bad_val in ("123", '""', "[pair]"):
        _write(root, "strategies", "bad", STRATEGY.format(tickers="AAA") + f"family: {bad_val}\n")
        with pytest.raises(RegistryError, match=r"bad\.yaml: family must be a strategy id$"):
            load(root)
    (root / "strategies" / "bad.yaml").unlink()

    _write(root, "strategies", "miss", STRATEGY.format(tickers="AAA") + "family: nope\n")
    with pytest.raises(RegistryError, match=r"^strategies/miss: family 'nope' is not in"):
        load(root)
    (root / "strategies" / "miss.yaml").unlink()

    _write(root, "strategies", "self", STRATEGY.format(tickers="AAA") + "family: self\n")
    with pytest.raises(RegistryError, match=r"^strategies/self: family names the strategy itself$"):
        load(root)
    (root / "strategies" / "self.yaml").unlink()

    # A revision of a revision names the root, so a family is one level deep.
    _write(root, "strategies", "rev2", STRATEGY.format(tickers="AAA") + "family: rev\n")
    with pytest.raises(RegistryError, match=r"^strategies/rev2: family 'rev' is in family 'pair': "
                                            r"name 'pair'$"):  # fmt: skip
        load(root)


HOURLY_SOURCE = "hourly:\n  dataset: {dataset}\n  symbol: AAA.H\n"


def test_a_tickers_hourly_source_gives_its_hourly_bars_only(root):
    _write(root, "datasets", "bars", DATASET.replace("[daily, hourly]", "[hourly]"))
    _write(
        root, "tickers", "AAA", TICKER.format(symbol="AAA") + HOURLY_SOURCE.format(dataset="bars")
    )
    reg = load(root)
    aaa, bbb = reg.tickers["AAA"], reg.tickers["BBB"]
    hourly, first = units.Source("bars", "AAA.H"), units.Source("prices", "AAA")
    assert aaa.hourly == hourly
    assert (aaa.price(units.HOURLY), aaa.price(units.DAILY)) == (hourly, first)
    assert bbb.hourly is None and bbb.price(units.HOURLY) == units.Source("prices", "BBB")
    assert (aaa.price_in({hourly: [], first: []}), aaa.price_in({first: []})) == (hourly, first)
    assert bbb.price_in({units.Source("prices", "BBB"): []}) == units.Source("prices", "BBB")
    assert reg.datasets["bars"].tickers == ["AAA"]


def test_a_tickers_hourly_source_needs_a_registered_dataset_with_hourly_bars(root):
    _write(root, "datasets", "days", DATASET.replace("[daily, hourly]", "[daily]"))
    _write(
        root, "tickers", "AAA", TICKER.format(symbol="AAA") + HOURLY_SOURCE.format(dataset="days")
    )
    with pytest.raises(RegistryError, match="^tickers/AAA: its hourly source days gives no hourly"):
        load(root)
    _write(
        root, "tickers", "AAA", TICKER.format(symbol="AAA") + HOURLY_SOURCE.format(dataset="nope")
    )
    with pytest.raises(RegistryError, match="^tickers/AAA: dataset 'nope' is not in the registry$"):
        load(root)
    _write(root, "tickers", "AAA", TICKER.format(symbol="AAA") + "hourly: [1]\n")
    with pytest.raises(RegistryError, match="hourly"):
        load(root)


def test_a_tickers_hourly_source_in_its_first_dataset_is_listed_once(root):
    _write(
        root, "tickers", "AAA", TICKER.format(symbol="AAA") + HOURLY_SOURCE.format(dataset="prices")
    )
    assert load(root).datasets["prices"].tickers.count("AAA") == 1


def test_a_tickers_events_name_a_ticker_in_the_registry(root):
    _write(root, "tickers", "AAA", TICKER.format(symbol="AAA") + "events: BBB\n")
    assert load(root).tickers["AAA"].events == "BBB"
    assert load(root).tickers["BBB"].events is None
    _write(root, "tickers", "AAA", TICKER.format(symbol="AAA") + "events: NOPE\n")
    with pytest.raises(RegistryError, match="^tickers/AAA: events 'NOPE' is not in the registry$"):
        load(root)


def test_rule_series_refuses_unlisted_sources_in_score_when_scale_and_events(root):
    # Unlisted series in when, scale, and repeated inside an `and` list are reported once in order.
    _write(
        root,
        "strategies",
        "miss",
        STRATEGY.format(tickers="AAA")
        + """parameters:
  x: 0
  h: 24
rule:
  score: price
  when: series(rates.DGS10) > $x and before(rates, FOMC, h) > $x and series(rates.DGS10) > $x
  scale: series(prices.BBB, Close)
  sizing: {weights: equal, side: long}
""",
    )
    with pytest.raises(
        RegistryError,
        match=(
            r"^strategies/miss: rule reads rates\.DGS10, rates\.FOMC, prices\.BBB, "
            r"which is not in datasets: add \{dataset: rates, symbol: DGS10\}, "
            r"\{dataset: rates, symbol: FOMC\}, \{dataset: prices, symbol: BBB\} under datasets$"
        ),
    ):
        load(root)

    # Also refuses `after` and `series` in `score`.
    _write(
        root,
        "strategies",
        "miss",
        STRATEGY.format(tickers="AAA")
        + """parameters:
  x: 0
  h: 24
rule:
  score: series(rates.DGS10)
  when: after(rates, FOMC, h) > $x
  sizing: {weights: equal, side: long}
""",
    )
    with pytest.raises(
        RegistryError,
        match=(
            r"^strategies/miss: rule reads rates\.DGS10, rates\.FOMC, "
            r"which is not in datasets: add \{dataset: rates, symbol: DGS10\}, "
            r"\{dataset: rates, symbol: FOMC\} under datasets$"
        ),
    ):
        load(root)


def test_rule_series_allows_datasets_and_ticker_or_read_price_series_at_bars(root):
    # Allowed through datasets, traded ticker's price series, and reads ticker's price series.
    _write(
        root,
        "strategies",
        "ok",
        STRATEGY.format(tickers="AAA")
        + "reads: [BBB]\n"
        + RATES
        + """parameters:
  x: 0
  h: 24
rule:
  score: series(prices.AAA, Close)
  when: series(rates.DGS10) > $x and after(prices, BBB, h) > $x
  scale: series(rates.DGS10)
  sizing: {weights: equal, side: long}
""",
    )
    assert "ok" in load(root).strategies

    # A ticker's secondary source is not loaded as its price series, so reading it is refused.
    _write(
        root,
        "tickers",
        "AAA",
        TICKER.format(symbol="AAA") + "  - dataset: rates\n    symbol: DGS10\n",
    )
    _write(
        root,
        "strategies",
        "sec",
        STRATEGY.format(tickers="AAA")
        + """parameters:
  x: 0
rule:
  score: price
  when: series(rates.DGS10) > $x
  sizing: {weights: equal, side: long}
""",
    )
    with pytest.raises(
        RegistryError,
        match=r"^strategies/sec: rule reads rates\.DGS10, which is not in datasets: "
        r"add \{dataset: rates, symbol: DGS10\} under datasets$",
    ):
        load(root)


def test_rule_series_checks_price_series_at_the_strategys_bars(root):
    _write(root, "datasets", "bars", DATASET.replace("[daily, hourly]", "[hourly]"))
    _write(
        root, "tickers", "AAA", TICKER.format(symbol="AAA") + HOURLY_SOURCE.format(dataset="bars")
    )
    # Hourly strategy allows the ticker's hourly source, not its daily source.
    _write(
        root,
        "strategies",
        "hr",
        STRATEGY.format(tickers="AAA").replace("horizon: daily", "horizon: hourly")
        + """parameters:
  x: 0
rule:
  score: price
  when: series(bars.AAA.H, Close) > $x
  sizing: {weights: equal, side: long}
""",
    )
    assert "hr" in load(root).strategies

    _write(
        root,
        "strategies",
        "hr",
        STRATEGY.format(tickers="AAA").replace("horizon: daily", "horizon: hourly")
        + """parameters:
  x: 0
rule:
  score: price
  when: series(prices.AAA, Close) > $x
  sizing: {weights: equal, side: long}
""",
    )
    with pytest.raises(
        RegistryError,
        match=r"^strategies/hr: rule reads prices\.AAA, which is not in datasets: "
        r"add \{dataset: prices, symbol: AAA\} under datasets$",
    ):
        load(root)


def test_regime_portfolio_refuses_unlisted_series_in_when_and_blend(root):
    regime_head = (
        P
        + "  - strategy: hold-a\n  - strategy: pair\n"
        + "weighting: regime\nregime:\n  ticker: AAA\n"
        + "  then: {hold-a: 1}\n  otherwise: {pair: 1}\n"
    )
    _write(
        root,
        "portfolios",
        "sw",
        regime_head + "  parameters: {x: 0}\n  when: series(rates.DGS10) > $x\n",
    )
    with pytest.raises(
        RegistryError,
        match=r"^portfolios/sw: rule reads rates\.DGS10, which is not in datasets: "
        r"add \{dataset: rates, symbol: DGS10\} under datasets$",
    ):
        load(root)

    # Listing the series under regime.datasets passes.
    _write(
        root,
        "portfolios",
        "sw",
        regime_head
        + "  datasets:\n    - dataset: rates\n      symbol: DGS10\n"
        + "  parameters: {x: 0}\n  when: series(rates.DGS10) > $x\n",
    )
    assert "sw" in load(root).portfolios

    # Blend (`scale`) also refuses an unlisted series.
    _write(
        root,
        "portfolios",
        "sw",
        regime_head + "  blend: series(rates.DGS10)\n",
    )
    with pytest.raises(
        RegistryError,
        match=r"^portfolios/sw: rule reads rates\.DGS10, which is not in datasets: "
        r"add \{dataset: rates, symbol: DGS10\} under datasets$",
    ):
        load(root)


def test_portfolio_chosen_by_results_reads_iso_date_and_rejects_bad_values(root):
    from datetime import date

    base = P + "  - strategy: hold-a\n  - strategy: pair\n"
    _write(
        root,
        "portfolios",
        "sel",
        base + "weighting: hrp\nwindow: 10\nbuffer: 0.2\nchosen_by_results: 2026-12-25\n",
    )
    sel = load(root).portfolios["sel"]
    assert sel.chosen_by_results == date(2026, 12, 25) and sel.window == 10 and sel.buffer == 0.2
    _write(root, "portfolios", "sel", base + "chosen_by_results: '2026-12-23'\n")
    assert load(root).portfolios["sel"].chosen_by_results == date(2026, 12, 23)
    for bad in ("'2026-13-40'", "2026-12-25T00:00:00Z", "true", "2026"):
        _write(root, "portfolios", "sel", base + f"chosen_by_results: {bad}\n")
        with pytest.raises(
            RegistryError, match=r"sel\.yaml: chosen_by_results .* is not an ISO 8601 date"
        ):
            load(root)
