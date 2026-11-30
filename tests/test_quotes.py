"""A ticker's quoted spread replaces the estimate from its ``since`` (#841)."""

from datetime import date
from pathlib import Path

import pytest

from open_familyoffice import units
from open_familyoffice.fields import RegistryError
from open_familyoffice.quotes import Spread, quoted, spread

PATH = Path("registry/tickers/X.yaml")
BLOCK = {"bps": 1, "since": date(2001, 4, 9), "source": "https://example.org/x",
         "checked": "2026-11-29"}  # fmt: skip


def test_a_spread_block_is_read_and_checked():
    s = spread(PATH, BLOCK)
    assert s == Spread(1.0, date(2001, 4, 9), "https://example.org/x", date(2026, 11, 29))
    with pytest.raises(RegistryError, match=r"spread.bps 0 is not a number above 0"):
        spread(PATH, {**BLOCK, "bps": 0})
    with pytest.raises(RegistryError, match=r"must start with https://"):
        spread(PATH, {**BLOCK, "source": "http://example.org"})
    with pytest.raises(RegistryError, match=r"spread.since 'soon' is not a date"):
        spread(PATH, {**BLOCK, "since": "soon"})
    with pytest.raises(RegistryError, match=r"spread.checked 'x' is not a date"):
        spread(PATH, {**BLOCK, "checked": "x"})
    with pytest.raises(RegistryError, match=r"missing"):
        spread(PATH, {"bps": 1})


def test_the_quote_holds_from_its_since_and_the_estimate_before():
    estimated = {"2001-02": 0.003, "2001-03": 0.004, "2001-04": 0.005, "2001-05": 0.006}
    months = ["2001-02", "2001-03", "2001-04", "2001-05", "2001-06"]
    quote = Spread(1.0, date(2001, 4, 9), "https://example.org", date(2026, 11, 29))
    assert quoted(estimated, quote, months) == {
        "2001-02": 0.003, "2001-03": 0.004, "2001-04": 0.0001, "2001-05": 0.0001,
        "2001-06": 0.0001}  # fmt: skip
    assert quoted(estimated, None, months) == estimated


def test_the_registered_funds_have_their_quoted_spreads():
    reg = units.load()
    bps = {t: reg.tickers[t].spread.bps for t in ("SPY", "IWM", "EEM", "TLT")}
    assert bps == {"SPY": 1.0, "IWM": 1.0, "EEM": 2.0, "TLT": 1.0}
    assert reg.tickers["QQQ"].spread is None  # no published figure was readable


def test_the_harness_charges_the_quoted_spread():
    from open_familyoffice.harness import market
    from tests.test_harness import AT, _walk

    lines = _walk(120, seed=3)
    quote = Spread(1.0, date(2000, 1, 1), "https://example.org", date(2026, 11, 29))
    plain, cheap = market({"AAA": lines}, AT), market({"AAA": lines}, AT, None, {"AAA": quote})
    assert any(v > 0.0001 for v in plain.spreads["AAA"].values())
    assert set(cheap.spreads["AAA"].values()) == {0.0001}
    assert set(cheap.spreads["AAA"]) >= {t.strftime("%Y-%m") for t in cheap.times}
