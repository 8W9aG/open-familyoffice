"""The registry of units: its checks, and the links back between units."""

import re
import textwrap
from pathlib import Path

import pytest

from open_familyoffice import units
from open_familyoffice.units import RegistryError, load

DATASET = """
name: Prices
description: Daily prices.
provider: A provider
url: https://example.org/
access: free
frequencies: [daily, hourly]
"""
TICKER = """
name: A fund
market: equities
venue: An exchange
currency: USD
sources:
  - dataset: prices
    symbol: {symbol}
"""
# A portfolio's fields before its strategies.
P = "name: N\ndescription: D\nstatus: prelive\nstrategies:\n"
RATES = "datasets:\n  - dataset: rates\n    symbol: DGS10\n"  # a series beyond its tickers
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
    assert t.sources == (units.Source("prices", "AAA"),)
    assert (s.name, s.description) == ("A strategy", "Buys and holds.")
    assert (s.horizon, s.status, s.tickers) == ("daily", "prelive", ("AAA",))
    assert s.datasets == (units.Source("rates", "DGS10"),)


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
        ("datasets", "x", "name: N\n", "missing access, description, frequencies, provider, url"),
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
        ("tickers", "CCC", TICKER.format(symbol="C").replace("equities", "art"), "market 'art'"),
        (
            "tickers",
            "CCC",
            TICKER.format(symbol="C").replace("dataset: prices", "dataset: nope"),
            "tickers/CCC: dataset 'nope' is not in the registry",
        ),
        (
            "tickers",
            "CCC",
            "name: N\nmarket: fx\nvenue: V\ncurrency: USD\nsources: []\n",
            "sources is not a list of at least 1 source",
        ),
        (
            "tickers",
            "CCC",
            "name: N\nmarket: fx\nvenue: V\ncurrency: USD\nsources:\n  - dataset: prices\n",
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
