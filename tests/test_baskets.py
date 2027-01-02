"""Baskets: their files, the strategies that name them, and the project's own ones (#3327)."""

# Reads data: units, docs/analyses/new-listings-successors.md

import re
from datetime import date
from pathlib import Path

import jsonschema
import pytest

from open_familyoffice import backtests, baskets, units
from open_familyoffice.baskets import Basket
from open_familyoffice.rules import expr
from open_familyoffice.units import RegistryError, load
from tests.test_units import STRATEGY, _write, root  # noqa: F401  (a fixture)

PAIR = "name: A pair\ndescription: Two funds.\nkind: set\nmembers: [BBB, AAA]\n"
SECTOR = ("name: Staples\ndescription: D\nkind: sector\nmembers: [AAA]\n"
          "source: https://example.org/staples\nformed: 2020-01-31\n")  # fmt: skip
ON_BASKET = STRATEGY.replace("tickers: [{tickers}]", "basket: {basket}")


def test_a_strategy_on_a_basket_gets_its_members_and_keeps_its_fingerprint(root):  # noqa: F811
    _write(root, "baskets", "two", PAIR)
    _write(root, "strategies", "named", ON_BASKET.format(basket="two"))
    _write(root, "strategies", "written", STRATEGY.format(tickers="BBB, AAA"))
    reg = load(root)
    named, written = reg.strategies["named"], reg.strategies["written"]
    assert named.tickers == written.tickers == ("BBB", "AAA")
    assert backtests.fingerprint(named) == backtests.fingerprint(written)
    assert (named.baskets, written.baskets) == (("two",), ())
    assert reg.baskets == {"two": Basket("two", "A pair", "Two funds.", "set", ("BBB", "AAA"),
                                         strategies=["named"])}  # fmt: skip
    assert "named" in reg.tickers["AAA"].strategies


def test_several_baskets_give_each_shared_ticker_once_at_its_first_place(root):  # noqa: F811
    _write(root, "baskets", "one", PAIR.replace("[BBB, AAA]", "[BBB]"))
    _write(root, "baskets", "two", PAIR.replace("[BBB, AAA]", "[AAA, BBB]"))
    _write(root, "strategies", "named", ON_BASKET.format(basket="[one, two]"))
    reg = load(root)
    assert reg.strategies["named"].tickers == ("BBB", "AAA")
    assert reg.strategies["named"].baskets == ("one", "two")
    assert reg.baskets["one"].strategies == reg.baskets["two"].strategies == ["named"]


def test_a_registry_with_no_baskets_folder_has_none(root):  # noqa: F811
    assert load(root).baskets == {}


def test_an_index_names_its_history_and_a_sector_its_source_and_date(root):  # noqa: F811
    _write(root, "baskets", "big", PAIR.replace("kind: set", "kind: index\nindex: sp100")
           + "proxy: AAA\n")  # fmt: skip
    _write(root, "baskets", "staples", SECTOR)
    found = load(root).baskets
    assert (found["big"].index, found["big"].proxy) == ("sp100", "AAA")
    assert (found["big"].source, found["big"].formed) == (None, None)
    assert found["staples"] == Basket(
        "staples", "Staples", "D", "sector", ("AAA",), source="https://example.org/staples",
        formed=date(2020, 1, 31))  # fmt: skip


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("[1, 2]", r"x\.yaml: kind None is not one of index, sector, theme, set$"),
        (PAIR.replace("kind: set", "kind: bag"), r"x\.yaml: kind 'bag' is not one of"),
        (PAIR.replace("description: Two funds.\n", ""), r"x\.yaml: missing description"),
        (PAIR + "index: sp100\n", r"x\.yaml: unknown index"),
        (PAIR.replace("kind: set", "kind: index"), r"x\.yaml: missing index"),
        (PAIR.replace("kind: set", "kind: index\nindex: ftse"), r"x\.yaml: index 'ftse' is not"),
        (PAIR.replace("[BBB, AAA]", "[]"), r"x\.yaml: members names no ticker$"),
        (PAIR.replace("[BBB, AAA]", "[AAA, AAA]"), r"x\.yaml: members names an id twice"),
        (PAIR.replace("AAA", "ZZZ"), "baskets/x: member 'ZZZ' is not in the registry"),
        (PAIR + "proxy: ZZZ\n", "baskets/x: proxy 'ZZZ' is not in the registry"),
        (PAIR + "proxy: DGS10\n", "baskets/x: proxy DGS10 can't be traded$"),
        (PAIR.replace("kind: set", "kind: theme"), r"x\.yaml: missing formed, source"),
        (SECTOR.replace("2020-01-31", "lately"), r"x\.yaml: formed 'lately' is not a date$"),
        (SECTOR.replace("https", "http"), r"x\.yaml: url .* must start with https://"),
    ],
)
def test_a_wrong_basket_stops_the_load(root, text, message):  # noqa: F811
    _write(root, "baskets", "x", text)
    with pytest.raises(RegistryError, match=message):
        load(root)


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (ON_BASKET.format(basket="two") + "tickers: [AAA]\n",
         r"s\.yaml: give tickers or basket, not both$"),
        (ON_BASKET.format(basket="[]"), r"s\.yaml: basket names no basket$"),
        (ON_BASKET.format(basket="3"), r"s\.yaml: basket is not a list of ids"),
        (ON_BASKET.format(basket="[two, two]"), r"s\.yaml: basket names an id twice"),
        (ON_BASKET.format(basket="nope"), "strategies/s: basket 'nope' is not in the registry"),
        (ON_BASKET.format(basket="staples"),
         r"s\.yaml: basket 'staples' is a sector: the harness can't start a backtest at its "
         r"formed date yet$"),
        ("[1, 2]", r"s\.yaml: not a mapping"),
    ],
)  # fmt: skip
def test_a_wrong_use_of_a_basket_stops_the_load(root, text, message):  # noqa: F811
    _write(root, "baskets", "two", PAIR)
    _write(root, "baskets", "staples", SECTOR)
    _write(root, "strategies", "s", text)
    with pytest.raises(RegistryError, match=message):
        load(root)


def test_only_a_strategy_can_name_a_basket(root):  # noqa: F811
    _write(root, "baskets", "two", PAIR)
    path = root / "portfolios" / "mix.yaml"
    path.write_text(path.read_text() + "basket: two\n")
    with pytest.raises(RegistryError, match="unknown basket"):
        load(root)


def test_the_schema_takes_tickers_or_a_basket_and_not_both():
    validator = jsonschema.Draft202012Validator(expr.schema())
    base = {"name": "N", "description": "D", "horizon": "daily", "status": "prelive"}
    for good in ({"tickers": ["A"]}, {"basket": "sp100"}, {"basket": ["sp100", "other"]}):
        validator.validate(base | good)
    for bad in ({}, {"tickers": ["A"], "basket": "sp100"}, {"basket": []}, {"basket": ""}):
        with pytest.raises(jsonschema.ValidationError):
            validator.validate(base | bad)


def test_no_strategy_writes_out_a_list_that_a_basket_holds():
    reg = load()
    held = {b.members: b.id for b in reg.baskets.values()}
    assert len(held) == len(reg.baskets), "two baskets have the same members"
    copies = [f"registry/strategies/{s.id}.yaml: write `basket: {held[s.tickers]}`, not tickers"
              for s in reg.strategies.values() if not s.baskets and s.tickers in held]  # fmt: skip
    assert copies == []


def test_every_basket_is_used_and_is_a_file():
    reg = load()
    files = {p.stem for p in Path(units.REGISTRY, baskets.FOLDER).iterdir()}
    assert files == set(reg.baskets)
    assert [b.id for b in reg.baskets.values() if not b.strategies] == []


def test_no_old_company_is_in_the_basket_of_new_listings():
    page = Path("docs/analyses/new-listings-successors.md").read_text()
    old = set(re.findall(r"^\| `([^`]+)` \|", page, re.MULTILINE))
    members = set(load().baskets["new-listings"].members)
    assert len(old) == 72 and {"HPR", "HAR", "VIAV", "UA"} <= old
    assert old & members == set()
    # A spin-off, a new listing and the two hedges stay.
    assert {"PYPL", "TSLA", "IWM", "QQQ"} <= members
