"""One way to read YAML text, with libyaml when PyYAML has it (#4190)."""

from datetime import date

import pytest
import yaml

from open_familyoffice.pooling import regimes
from open_familyoffice.research import reports
from open_familyoffice.storage.yaml_text import parse
from open_familyoffice.units import Source

# Scalars that YAML 1.1 reads in unusual ways, and the block forms that the registry uses.
TRICKY = """
z_first: 2020-01-01
bool: [yes, off, "yes"]
number: [010, 1e5, 1.0e+5, 1_000, .5, 0x1F]
none: [~, null, ""]
base: &base {a: 1, b: é}
merged: {<<: *base, b: 2}
folded: >-
  one
  two
literal: |
  three
  four
twice: 1
twice: 2
"""
DATA = {
    "z_first": date(2020, 1, 1),
    "bool": [True, False, "yes"],
    "number": [8, "1e5", 100000.0, 1000, 0.5, 31],
    "none": [None, None, ""],
    "base": {"a": 1, "b": "é"},
    "merged": {"a": 1, "b": 2},
    "folded": "one two",
    "literal": "three\nfour\n",
    "twice": 2,
}


@pytest.fixture(params=["libyaml", "python"])
def loader(request, monkeypatch):
    """The loader that ``parse`` must use, with and without libyaml in PyYAML."""
    if request.param == "python":
        monkeypatch.delattr(yaml, "CSafeLoader", raising=False)
        return yaml.SafeLoader
    if not yaml.__with_libyaml__:
        pytest.skip("this PyYAML has no libyaml")
    return yaml.CSafeLoader


def test_parse_uses_the_fastest_loader_that_pyyaml_has(loader, monkeypatch):
    used, real = [], yaml.load
    monkeypatch.setattr(
        yaml, "load", lambda text, Loader: used.append(Loader) or real(text, Loader)
    )
    assert parse("a: 1") == {"a": 1}
    assert used == [loader]


@pytest.mark.usefixtures("loader")
def test_each_loader_gives_the_same_data():
    found = parse(TRICKY)
    assert repr(found) == repr(DATA)  # repr also compares the types and the keys' order
    assert parse("") is None


@pytest.mark.usefixtures("loader")
@pytest.mark.parametrize("text", ["a: [1", "a: b: c", "!!python/object/apply:os.getcwd []"])
def test_each_loader_refuses_bad_yaml_and_an_unsafe_tag(text):
    with pytest.raises(yaml.YAMLError):
        parse(text)


def test_the_regime_set_is_read_from_the_file(tmp_path):
    path = tmp_path / "regimes.yaml"
    path.write_text("regimes:\n  - {id: fear, series: {dataset: cboe, symbol: VIX}, "
                    "test: zscore-above, window: 252, level: 1, reason: r}\n")  # fmt: skip
    source = Source("cboe", "VIX")
    assert regimes.read(path) == [regimes.Regime("fear", source, "zscore-above", 252, 1.0, "r")]


def test_a_report_s_front_matter_is_read_as_a_mapping(tmp_path):
    path = tmp_path / "SPY.md"
    path.write_text("---\nticker: SPY\n---\nbody\n")
    with pytest.raises(ValueError, match="the front matter has no ") as error:
        reports.parse(path)
    assert "ticker" not in str(error.value).split(" has no ")[1].split(", ")
