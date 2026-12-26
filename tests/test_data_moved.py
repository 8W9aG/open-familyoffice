"""The names of the modules from before they moved (``open_familyoffice.data.moved``)."""

import dataclasses
import importlib
import io
import pickle
import re
import typing
from collections.abc import Callable

import pytest

from open_familyoffice.costs.costs import VENUES
from open_familyoffice.data import moved
from open_familyoffice.evaluation import harness, one_over_n
from open_familyoffice.evaluation.evaluation import Check
from open_familyoffice.phases import simulated


@pytest.mark.parametrize(("old", "now"), [
    ("open_familyoffice.actions", "open_familyoffice.data.markets.actions"),
    ("open_familyoffice.polymarket_prices", "open_familyoffice.data.markets.polymarket_prices"),
    ("open_familyoffice.fetchers.sub", "open_familyoffice.data.markets.fetchers.sub"),
    ("open_familyoffice.wikipedia", "open_familyoffice.data.macro.wikipedia"),
    ("open_familyoffice.filings", "open_familyoffice.data.filings.filings"),
    ("open_familyoffice.interpreter", "open_familyoffice.rules.interpreter"),
    ("open_familyoffice.rules.spec", "open_familyoffice.rules.spec"),
    ("open_familyoffice.spinoff.parent", "open_familyoffice.spinoff.parent"),
    ("open_familyoffice.harness", "open_familyoffice.evaluation.harness"),
    ("open_familyoffice.evaluation", "open_familyoffice.evaluation.evaluation"),
    ("open_familyoffice.evaluation.evaluation", "open_familyoffice.evaluation.evaluation"),
    ("open_familyoffice.evaluation.runs", "open_familyoffice.evaluation.runs"),
    ("open_familyoffice.metrics", "open_familyoffice.evaluation.stats.metrics"),
    ("open_familyoffice.evaluation.stats.tails", "open_familyoffice.evaluation.stats.tails"),
    ("open_familyoffice.costs", "open_familyoffice.costs.costs"),
    ("open_familyoffice.costs.costs", "open_familyoffice.costs.costs"),
    ("open_familyoffice.tax", "open_familyoffice.costs.tax"),
    ("open_familyoffice.costs.tax", "open_familyoffice.costs.tax"),
    ("open_familyoffice.betting", "open_familyoffice.betting.betting"),
    ("open_familyoffice.betting.betting", "open_familyoffice.betting.betting"),
    ("open_familyoffice.event_contracts", "open_familyoffice.betting.event_contracts"),
    ("open_familyoffice.betting.odds", "open_familyoffice.betting.odds"),
    ("open_familyoffice.graph", "open_familyoffice.graph.graph"),
    ("open_familyoffice.graph.graph", "open_familyoffice.graph.graph"),
    ("open_familyoffice.pcmci_parallel", "open_familyoffice.graph.pcmci_parallel"),
    ("open_familyoffice.graph.graphs", "open_familyoffice.graph.graphs"),
    ("open_familyoffice.site_parts.graph", "open_familyoffice.site_parts.graph"),
    ("open_familyoffice.store", "open_familyoffice.store.store"),
    ("open_familyoffice.store.store", "open_familyoffice.store.store"),
    ("open_familyoffice.volume_seed", "open_familyoffice.store.volume_seed"),
    ("open_familyoffice.store.vintages", "open_familyoffice.store.vintages"),
    ("open_familyoffice.storage.files", "open_familyoffice.storage.files"),
    ("open_familyoffice.labels", "open_familyoffice.site.labels"),
    ("open_familyoffice.site", "open_familyoffice.site.site"),
    ("open_familyoffice.site.site", "open_familyoffice.site.site"),
    ("open_familyoffice.data.markets.actions", "open_familyoffice.data.markets.actions"),
    ("open_familyoffice.strategies.football_rest_advantage",
     "open_familyoffice.strategies.football.situational.football_rest_advantage"),
    ("open_familyoffice.strategies.dixon_coles_football.State",
     "open_familyoffice.strategies.football.pricing.dixon_coles_football.State"),
    ("open_familyoffice.strategies.football.situational.football_rest_advantage",
     "open_familyoffice.strategies.football.situational.football_rest_advantage"),
    ("open_familyoffice.strategies.kalshi_gdp_favourites_maker",
     "open_familyoffice.strategies.kalshi.macro.kalshi_gdp_favourites_maker"),
    ("open_familyoffice.strategies.kalshi_momentum",
     "open_familyoffice.strategies.kalshi.trading.kalshi_momentum"),
    ("open_familyoffice.strategies.polymarket_btc_monday_up",
     "open_familyoffice.strategies.polymarket.trading.polymarket_btc_monday_up"),
    ("open_familyoffice.strategies.own", "open_familyoffice.strategies.own"),
    ("open_familyoffice.football_rest_advantage", "open_familyoffice.football_rest_advantage"),
    ("other.strategies.football_rest_advantage", "other.strategies.football_rest_advantage"),
    ("open_familyoffice", "open_familyoffice"),
    ("other.actions", "other.actions"),
    ("actions", "actions"),
])  # fmt: skip
def test_moved_module_gives_a_moved_module_s_name_now(old, now):
    assert moved.moved_module(old) == now


@pytest.mark.parametrize(("old", "now"), [
    ("actions.py", "data/markets/actions.py"),
    ("yahoo_fx.py", "data/markets/yahoo_fx.py"),
    ("cot.py", "data/macro/cot.py"),
    ("filings.py", "data/filings/filings.py"),
    ("dcf_reads.py", "rules/dcf_reads.py"),
    ("rules/spec.py", "rules/spec.py"),
    ("harness.py", "evaluation/harness.py"),
    ("evaluation.py", "evaluation/evaluation.py"),
    ("evaluation/evaluation.py", "evaluation/evaluation.py"),
    ("metrics.py", "evaluation/stats/metrics.py"),
    ("evaluation/stats/metrics.py", "evaluation/stats/metrics.py"),
    ("costs.py", "costs/costs.py"),
    ("costs/costs.py", "costs/costs.py"),
    ("fills.py", "costs/fills.py"),
    ("betting.py", "betting/betting.py"),
    ("betting/betting.py", "betting/betting.py"),
    ("event_replay.py", "betting/event_replay.py"),
    ("graph.py", "graph/graph.py"),
    ("graph/graph.py", "graph/graph.py"),
    ("edges.py", "graph/edges.py"),
    ("site_parts/graph.py", "site_parts/graph.py"),
    ("store.py", "store/store.py"),
    ("store/store.py", "store/store.py"),
    ("records.py", "store/records.py"),
    ("storage/files.py", "storage/files.py"),
    ("site.py", "site/site.py"),
    ("site/site.py", "site/site.py"),
    ("wanted.py", "site/wanted.py"),
    ("data/markets/actions.py", "data/markets/actions.py"),
    ("sub/actions.py", "sub/actions.py"),
    ("strategies/football_flb_calibration.py",
     "strategies/football/calibration/football_flb_calibration.py"),
    ("strategies/football/calibration/football_flb_calibration.py",
     "strategies/football/calibration/football_flb_calibration.py"),
    ("strategies/kalshi_gdp_nowcast.py", "strategies/kalshi/macro/kalshi_gdp_nowcast.py"),
    ("strategies/kalshi_dip_bounce.py", "strategies/kalshi/trading/kalshi_dip_bounce.py"),
    ("strategies/polymarket_btc_weekly_momentum.py",
     "strategies/polymarket/trading/polymarket_btc_weekly_momentum.py"),
    ("strategies/own.py", "strategies/own.py"),
    ("strategies/football_flb_calibration.pyc", "strategies/football_flb_calibration.pyc"),
    ("football_flb_calibration.py", "football_flb_calibration.py"),
    ("actions.pyc", "actions.pyc"),
    ("actions", "actions"),
])  # fmt: skip
def test_moved_path_gives_a_moved_file_s_path_now(old, now):
    assert moved.moved_path(old) == now


def test_each_moved_module_is_in_the_folder_now():
    for name in moved.MOVED:
        importlib.import_module(moved.moved_module(f"open_familyoffice.{name}"))
    for name in moved.STRATEGIES:
        importlib.import_module(moved.moved_module(f"open_familyoffice.strategies.{name}"))


OLD = """from open_familyoffice import betting, dixon_coles, football
from open_familyoffice.fetchers import backfill
from open_familyoffice.store import Store

x = open_familyoffice.football.MATCHES
"""
NOW = """from open_familyoffice import betting, dixon_coles
from open_familyoffice.data.markets import football
from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.store import Store

x = open_familyoffice.data.markets.football.MATCHES
"""


def test_legacy_source_gives_a_module_s_text_from_before_2151():
    assert moved.legacy_source(NOW) == OLD
    assert moved.legacy_source(OLD) == OLD


def test_legacy_source_sorts_the_moved_names_among_the_package_s():
    now = ("from open_familyoffice import betting, odds\n"
           "from open_familyoffice.data.markets import cups, football\n")  # fmt: skip
    assert (
        moved.legacy_source(now) == "from open_familyoffice import betting, cups, football, odds\n"
    )


def test_legacy_source_drops_a_moved_import_with_no_package_line_to_join():
    now = "import os\nfrom open_familyoffice.data.markets import football\n"
    assert moved.legacy_source(now) == "import os\n"


def test_legacy_source_puts_a_macro_import_back_in_its_old_place():
    now = ("from open_familyoffice.data.macro.wikipedia import VIEWS\n"
           "from open_familyoffice.event_contracts import YES\n"
           "from open_familyoffice.units import Source\n\nx = 1\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice.event_contracts import YES\n"
        "from open_familyoffice.units import Source\n"
        "from open_familyoffice.wikipedia import VIEWS\n\nx = 1\n"
    )


def test_legacy_source_joins_a_macro_module_to_the_package_s_imports():
    now = ("from open_familyoffice import betting, odds\n"
           "from open_familyoffice.data.macro import gdelt\n")  # fmt: skip
    assert moved.legacy_source(now) == "from open_familyoffice import betting, gdelt, odds\n"


def test_legacy_source_leaves_a_market_import_s_line_where_2151_left_it():
    now = ("from open_familyoffice.data.markets.kalshi import TAKER\n"
           "from open_familyoffice.event_contracts import YES\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice.kalshi import TAKER\n"
        "from open_familyoffice.event_contracts import YES\n"
    )


def test_legacy_source_keeps_a_module_that_was_made_in_its_folder():
    now = ("from open_familyoffice.data.macro.cleveland_nowcast import DELAY\n"
           "from open_familyoffice.betting import x\n")  # fmt: skip
    assert moved.legacy_source(now) == now


def test_legacy_source_takes_only_the_moved_modules_out_of_a_line():
    now = ("from open_familyoffice import betting\n"
           "from open_familyoffice.data.macro import gdelt, release_forecasts\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import betting, gdelt\n"
        "from open_familyoffice.data.macro import release_forecasts\n"
    )


def test_legacy_source_gives_a_filings_module_its_old_name():
    now = ("from open_familyoffice import betting, odds\n"
           "from open_familyoffice.data.filings import filings, spincos\n"
           "from open_familyoffice.data.filings.filings import FIELDS\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import betting, filings, odds, spincos\n"
        "from open_familyoffice.filings import FIELDS\n"
    )


def test_legacy_source_gives_a_rules_module_its_old_name():
    now = ("from open_familyoffice import betting, units\n"
           "from open_familyoffice.rules import dcf, spec\n"
           "from open_familyoffice.rules.dcf_reads import FIELDS\n"
           "from open_familyoffice.sizing.rules import check_sizing\n\n"
           "x = open_familyoffice.rules.spec.GRAMMAR, open_familyoffice.rules.new.X\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import betting, dcf, spec, units\n"
        "from open_familyoffice.dcf_reads import FIELDS\n"
        "from open_familyoffice.sizing.rules import check_sizing\n\n"
        "x = open_familyoffice.spec.GRAMMAR, open_familyoffice.rules.new.X\n"
    )


def test_legacy_source_gives_an_evaluation_module_its_old_name():
    now = ("from open_familyoffice import betting, units\n"
           "from open_familyoffice.evaluation import evaluation, harness\n"
           "from open_familyoffice.evaluation.evaluation import Check\n"
           "from open_familyoffice.evaluation.runs import Run\n"
           "from open_familyoffice.fills import partial\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import betting, evaluation, harness, units\n"
        "from open_familyoffice.evaluation import Check\n"
        "from open_familyoffice.fills import partial\n"
        "from open_familyoffice.runs import Run\n"
    )


def test_legacy_source_gives_a_stats_module_its_old_name():
    now = ("from open_familyoffice import cash, futures\n"
           "from open_familyoffice.evaluation import harness\n"
           "from open_familyoffice.evaluation.stats import metrics, stress\n"
           "from open_familyoffice.evaluation.stats.bootstrap import circular\n"
           "from open_familyoffice.units import Source\n\nx = 1\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import cash, futures, harness, metrics, stress\n"
        "from open_familyoffice.bootstrap import circular\n"
        "from open_familyoffice.units import Source\n\nx = 1\n"
    )


def test_legacy_source_gives_a_costs_module_its_old_name():
    now = ("from open_familyoffice import betting, units\n"
           "from open_familyoffice.costs import costs, futures\n"
           "from open_familyoffice.costs.costs import Costs\n"
           "from open_familyoffice.costs.fills import partial\n"
           "from open_familyoffice.evaluation.runs import Run\n\n"
           "x = open_familyoffice.costs.tax.NONE\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import betting, costs, futures, units\n"
        "from open_familyoffice.costs import Costs\n"
        "from open_familyoffice.fills import partial\n"
        "from open_familyoffice.runs import Run\n\n"
        "x = open_familyoffice.tax.NONE\n"
    )


def test_legacy_source_gives_a_betting_module_its_old_name():
    now = ("from open_familyoffice import units\n"
           "from open_familyoffice.betting import betting, odds\n"
           "from open_familyoffice.betting.betting import Bet\n"
           "from open_familyoffice.betting.event_contracts import YES\n"
           "from open_familyoffice.data.markets import football\n"
           "from open_familyoffice.units import Source\n\n"
           "x = open_familyoffice.betting.dixon_coles.fit\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import betting, football, odds, units\n"
        "from open_familyoffice.betting import Bet\n"
        "from open_familyoffice.event_contracts import YES\n"
        "from open_familyoffice.units import Source\n\n"
        "x = open_familyoffice.dixon_coles.fit\n"
    )


def test_legacy_source_gives_a_graph_module_its_old_name():
    now = ("from open_familyoffice import units\n"
           "from open_familyoffice.graph import edges, graph\n"
           "from open_familyoffice.graph.graph import Edge\n"
           "from open_familyoffice.units import Source\n\n"
           "x = open_familyoffice.graph.panel.READ\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import edges, graph, units\n"
        "from open_familyoffice.graph import Edge\n"
        "from open_familyoffice.units import Source\n\n"
        "x = open_familyoffice.panel.READ\n"
    )


def test_legacy_source_gives_a_store_module_its_old_name():
    now = ("from open_familyoffice import units\n"
           "from open_familyoffice.storage.files import digest\n"
           "from open_familyoffice.store import pointintime, store\n"
           "from open_familyoffice.store.records import Observation\n"
           "from open_familyoffice.store.store import Store\n"
           "from open_familyoffice.units import Source\n\n"
           "x = open_familyoffice.store.vintages.READ\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import pointintime, store, units\n"
        "from open_familyoffice.records import Observation\n"
        "from open_familyoffice.storage.files import digest\n"
        "from open_familyoffice.store import Store\n"
        "from open_familyoffice.units import Source\n\n"
        "x = open_familyoffice.vintages.READ\n"
    )


def test_legacy_source_puts_back_a_package_line_that_lost_all_its_modules():
    now = ("import os\n\n"
           "from open_familyoffice.baskets import weights\n"
           "from open_familyoffice.betting import betting, odds\n"
           "from open_familyoffice.data.markets import football\n"
           "from open_familyoffice.units import Source\n\nx = 1\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "import os\n\n"
        "from open_familyoffice import betting, football, odds\n"
        "from open_familyoffice.baskets import weights\n"
        "from open_familyoffice.units import Source\n\nx = 1\n"
    )


def test_legacy_source_joins_an_import_that_a_longer_name_wrapped():
    now = ("from open_familyoffice.betting.event_contracts import ("
           "  # a moved module's name, #2158\n"
           "    NO,\n    daily_closes,\n)\n"
           "from open_familyoffice.units import Source\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice.event_contracts import NO, daily_closes\n"
        "from open_familyoffice.units import Source\n"
    )


def test_legacy_source_leaves_an_import_that_was_always_wrapped():
    now = "from open_familyoffice.betting.odds import (\n    a,\n    b,\n)\n"
    assert moved.legacy_source(now) == now.replace("betting.odds", "odds")


def test_legacy_source_takes_out_the_mark_of_a_docstring_that_a_longer_name_made_wide():
    now = '"""Uses :mod:`open_familyoffice.betting.event_replay`.\n"""'
    mark = "  # noqa: E501  (a moved module's name, #2158)"
    old = '"""Uses :mod:`open_familyoffice.event_replay`.\n"""\n\nx = 1\n'
    assert moved.legacy_source(f"{now}{mark}\n\nx = 1\n") == old


@pytest.mark.parametrize(("now", "before"), [
    ("fills it, for one day. It fills only when a taker who\nbuys\n",
     "fills it, for one day, only when a taker who\nbuys\n"),
    ("by ``move`` or more. ``fresh`` and ``base`` are in hours. The\nrule\n",
     "by ``move`` or more, with ``fresh`` and ``base`` in hours. The\nrule\n"),
])  # fmt: skip
def test_legacy_source_gives_a_sentence_that_a_longer_name_split_its_old_words(now, before):
    assert moved.legacy_source(now) == before


def test_legacy_source_leaves_a_package_line_that_no_module_joins_in_its_order():
    now = "from open_familyoffice import units, backtests\n"
    assert moved.legacy_source(now) == now


def test_legacy_source_keeps_each_module_that_was_made_in_a_folder():
    now = ("from open_familyoffice import units\n"
           "from open_familyoffice.data.macro import cleveland_nowcast, gdelt, release_forecasts\n"
           )  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice import gdelt, units\n"
        "from open_familyoffice.data.macro import cleveland_nowcast, release_forecasts\n"
    )


def test_a_file_pickled_before_2155_still_loads():
    check = Check("tax", True, "none due")
    # Protocol 3 writes the module's name as plain text, so the old name can be put in.
    new, old = b"open_familyoffice.evaluation.evaluation", b"open_familyoffice.evaluation"
    data = pickle.dumps(check, protocol=3)
    assert new in data
    for saved in (data, data.replace(new, old)):
        assert moved.Unpickler(io.BytesIO(saved)).load() == check


def _named(module, name):
    """What the unpickler gives for a pickle that names one thing (the GLOBAL opcode)."""
    return moved.Unpickler(io.BytesIO(f"c{module}\n{name}\n.".encode())).load()


@pytest.mark.parametrize(
    ("module", "name"),
    [
        ("datetime", "date"),
        ("datetime", "datetime"),
        ("datetime", "timedelta"),
        ("datetime", "timezone"),
        ("open_familyoffice.evaluation.runs", "Run"),  # a class
        ("open_familyoffice.fees.rules", "ibkr_fixed"),
        ("open_familyoffice.fees.rules", "kalshi"),
        ("open_familyoffice.data.markets.actions", "basis"),
    ],
)
def test_the_unpickler_finds_each_kind_of_name_that_a_simulation_needs(module, name):  # #3846
    assert _named(module, name) is getattr(importlib.import_module(module), name)


@pytest.mark.parametrize(
    ("module", "name"),
    [
        ("os", "system"),
        ("builtins", "eval"),
        ("datetime", "tzinfo"),
        ("open_familyoffice_other.costs", "CostModel"),
        ("open_familyoffice.phases.simulation_volume", "subprocess.run"),  # through a module
        ("open_familyoffice.phases.simulation_volume", "subprocess"),
        ("open_familyoffice.phases.simulation_volume", "Path"),  # a class from elsewhere
        ("open_familyoffice.phases.simulation_volume", "share"),  # the package's function
        ("open_familyoffice.data.markets.actions", "scaled"),
        ("open_familyoffice.phases.simulation_volume", "Volume"),  # a class no bundle holds
        ("open_familyoffice.store.store", "Store"),
        ("open_familyoffice.fees.rules", "math"),
        ("open_familyoffice.fees.rules", "Callable"),
    ],
)
def test_the_unpickler_refuses_every_other_name(module, name):  # #3846
    message = f"^a cached simulation can't name {re.escape(module)}.{re.escape(name)}$"
    with pytest.raises(pickle.UnpicklingError, match=message):
        _named(module, name)


def _held(kind, seen):
    """Add each of the package's classes that a value of a type can hold to ``seen``."""
    if typing.get_origin(kind) is Callable:  # a pickle names a function, and holds no argument
        return
    for part in typing.get_args(kind):
        _held(part, seen)
    if dataclasses.is_dataclass(kind) or getattr(kind, "_fields", None):
        if kind not in seen:
            seen.add(kind)
            for hint in typing.get_type_hints(kind).values():
                _held(hint, seen)


def test_the_unpickler_allows_each_class_that_a_bundle_s_fields_can_hold():  # #4372
    seen = {one_over_n.BenchmarkRuns}  # a list of runs, in the field ``benchmarks``
    _held(simulated.Cached, seen)
    _held(harness.Settings, seen)  # the field ``settings`` is Any
    assert {(c.__module__, c.__qualname__) for c in seen} == moved._CLASSES


def test_the_unpickler_loads_each_venue_s_costs_that_can_be_kept():  # #3846
    loaded = []
    for venue, costs in VENUES.items():
        try:
            saved = pickle.dumps(costs)
        except (pickle.PicklingError, AttributeError):
            continue  # a fee made by a call, which simulated.keep doesn't cache either
        assert moved.Unpickler(io.BytesIO(saved)).load() == costs
        loaded.append(venue)
    assert {"ibkr-us-stocks", "ibkr-us-futures", "kalshi", "polymarket-us"} <= set(loaded)


FOOTBALL = "open_familyoffice.strategies.football"


def test_legacy_source_gives_a_moved_strategy_its_old_name_and_order():
    now = (f"from {FOOTBALL}.pricing.football_elo_fade import step\n"
           f"from {FOOTBALL}.pricing.football_odds_dispersion import ALPHA\n"
           f"from {FOOTBALL}.situational import football_midweek_away as parent\n"
           f"from {FOOTBALL}.situational.football_cod_overreaction import best\n"
           "from open_familyoffice.units import Source\n\n"
           f"x = {FOOTBALL}.calibration.football_flb_calibration_rolling.step\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice.strategies import football_midweek_away as parent\n"
        "from open_familyoffice.strategies.football.pricing.football_elo_fade import step\n"
        "from open_familyoffice.strategies.football_cod_overreaction import best\n"
        "from open_familyoffice.strategies.football_odds_dispersion import ALPHA\n"
        "from open_familyoffice.units import Source\n\n"
        "x = open_familyoffice.strategies.football_flb_calibration_rolling.step\n"
    )


def test_legacy_source_gives_an_import_in_a_function_its_old_name():
    now = f"def f():\n    from {FOOTBALL}.pricing import dixon_coles_football as dcf\n"
    assert moved.legacy_source(now) == (
        "def f():\n    from open_familyoffice.strategies import dixon_coles_football as dcf\n"
    )


@pytest.mark.parametrize(("name", "joined"), [("n" * 34, True), ("n" * 35, False)])
def test_legacy_source_puts_a_strategy_s_import_on_one_line_where_it_fits(name, joined):
    old = f"from open_familyoffice.strategies.football_midweek_away import A, {name}\n"
    split = (
        "from open_familyoffice.strategies.football_midweek_away import (\n"
        f"    A,\n    {name},\n)\n"
    )
    now = split.replace("strategies.", "strategies.football.situational.")
    assert len(old) == (101 if joined else 102)  # with the line's end
    assert moved.legacy_source(now) == (old if joined else split)


def test_legacy_source_joins_the_import_of_a_moved_strategy_s_folder():
    now = (f"from {FOOTBALL}.pricing import (\n"
           "    football_favourites_pinnacle_value as pinnacle_value,\n)\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice.strategies import "
        "football_favourites_pinnacle_value as pinnacle_value\n"
    )


def test_legacy_source_keeps_an_import_that_was_on_several_lines_before():
    now = (f"from {FOOTBALL}.calibration.football_flb_calibration import (  # on several lines"
           " before #2162\n    State,\n)\n")  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice.strategies.football_flb_calibration import (\n    State,\n)\n"
    )


def test_legacy_source_leaves_a_block_with_no_moved_strategy_as_it_was():
    now = (f"from {FOOTBALL}.pricing.football_elo_fade import (\n    step,\n)\n"
           "from open_familyoffice.betting_x import a\n")  # fmt: skip
    assert moved.legacy_source(now) == now


def test_legacy_source_leaves_a_split_import_beside_a_moved_strategy_s():
    now = (f"from {FOOTBALL}.pricing.football_odds_dispersion import ALPHA\n"
           "from open_familyoffice.units import (\n    Source,\n)\n")  # fmt: skip
    assert moved.legacy_source(now) == now.replace("football.pricing.", "")


def test_legacy_source_leaves_a_later_strategy_in_its_folder():
    now = (f"from {FOOTBALL}.pricing import football_elo_fade\n"
           f"from {FOOTBALL}.pricing.football_odds_dispersion_kalshi import step\n")  # fmt: skip
    assert moved.legacy_source(now) == now


def test_legacy_source_gives_a_prediction_market_strategy_its_old_name_and_order():
    now = ("from open_familyoffice.strategies.kalshi.kalshi_fed_employment_premium import side\n"
           "from open_familyoffice.strategies.kalshi.macro import kalshi_macro_favourites\n"
           "from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import (\n"
           "    quarter_of,\n    threshold,  # on several lines before #2162\n)\n"
           "from open_familyoffice.strategies.kalshi.trading.kalshi_dip_bounce import step\n\n"
           "x = open_familyoffice.strategies.polymarket.trading.polymarket_btc_monday_up.step\n"
           )  # fmt: skip
    assert moved.legacy_source(now) == (
        "from open_familyoffice.strategies import kalshi_macro_favourites\n"
        "from open_familyoffice.strategies.kalshi.kalshi_fed_employment_premium import side\n"
        "from open_familyoffice.strategies.kalshi_dip_bounce import step\n"
        "from open_familyoffice.strategies.kalshi_gdp_nowcast import (\n"
        "    quarter_of,\n    threshold,\n)\n\n"
        "x = open_familyoffice.strategies.polymarket_btc_monday_up.step\n"
    )
