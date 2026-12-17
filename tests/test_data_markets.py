"""The names of the market data modules from before #2151 (``open_familyoffice.data.markets``)."""

import importlib

import pytest

from open_familyoffice.data import markets


@pytest.mark.parametrize(("old", "now"), [
    ("open_familyoffice.actions", "open_familyoffice.data.markets.actions"),
    ("open_familyoffice.polymarket_prices", "open_familyoffice.data.markets.polymarket_prices"),
    ("open_familyoffice.fetchers.sub", "open_familyoffice.data.markets.fetchers.sub"),
    ("open_familyoffice.harness", "open_familyoffice.harness"),
    ("open_familyoffice.data.markets.actions", "open_familyoffice.data.markets.actions"),
    ("open_familyoffice", "open_familyoffice"),
    ("other.actions", "other.actions"),
    ("actions", "actions"),
])  # fmt: skip
def test_moved_module_gives_a_moved_module_s_name_now(old, now):
    assert markets.moved_module(old) == now


@pytest.mark.parametrize(("old", "now"), [
    ("actions.py", "data/markets/actions.py"),
    ("yahoo_fx.py", "data/markets/yahoo_fx.py"),
    ("harness.py", "harness.py"),
    ("data/markets/actions.py", "data/markets/actions.py"),
    ("sub/actions.py", "sub/actions.py"),
    ("actions.pyc", "actions.pyc"),
    ("actions", "actions"),
])  # fmt: skip
def test_moved_path_gives_a_moved_file_s_path_now(old, now):
    assert markets.moved_path(old) == now


def test_each_moved_module_is_in_the_folder_now():
    for name in markets.MOVED:
        importlib.import_module(f"open_familyoffice.data.markets.{name}")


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
    assert markets.legacy_source(NOW) == OLD
    assert markets.legacy_source(OLD) == OLD


def test_legacy_source_sorts_the_moved_names_among_the_package_s():
    now = ("from open_familyoffice import betting, odds\n"
           "from open_familyoffice.data.markets import cups, football\n")  # fmt: skip
    assert (
        markets.legacy_source(now)
        == "from open_familyoffice import betting, cups, football, odds\n"
    )


def test_legacy_source_drops_a_moved_import_with_no_package_line_to_join():
    now = "import os\nfrom open_familyoffice.data.markets import football\n"
    assert markets.legacy_source(now) == "import os\n"
