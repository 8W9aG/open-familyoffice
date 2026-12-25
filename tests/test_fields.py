"""The checks of a registry field that the site draws as a tag (#3120)."""

import re
from pathlib import Path

import pytest

from open_familyoffice.fields import MAX_TAG, RegistryError, tag
from open_familyoffice.units import load
from tests.test_units import TICKER, _write, root  # noqa: F401  (root is a fixture)

FILE = Path("tickers/x.yaml")


def test_a_tag_at_the_limit_is_kept_as_it_is():
    assert MAX_TAG == 40
    assert tag(FILE, "venue", "v" * MAX_TAG) == "v" * MAX_TAG
    assert tag(FILE, "currency", "USD") == "USD"


def test_a_tag_over_the_limit_names_the_file_the_field_and_the_lengths():
    message = (
        "tickers/x.yaml: venue has 41 characters, and the site shows it as a tag of at most 40: "
        "put the details in the dataset's description"
    )
    with pytest.raises(RegistryError, match=f"^{re.escape(message)}$"):
        tag(FILE, "venue", "v" * 41)


@pytest.mark.parametrize("value", ["", "  ", "two\nlines", None, 7])
def test_a_tag_is_one_line_of_text(value):
    message = f"tickers/x.yaml: venue {value!r} must be one line of text"
    with pytest.raises(RegistryError, match=f"^{re.escape(message)}$"):
        tag(FILE, "venue", value)


@pytest.mark.parametrize(("name", "old"), [("venue", "An exchange"), ("currency", "USD")])
def test_the_registry_refuses_a_ticker_whose_tag_is_too_long(root, name, old):  # noqa: F811
    text = TICKER.format(symbol="LONG").replace(f"{name}: {old}", f"{name}: {'v' * 41}")
    _write(root, "tickers", "LONG", text)
    with pytest.raises(RegistryError, match=f"LONG.yaml: {name} has 41 characters"):
        load(root)
