"""scripts/stamp_portfolio_context.py: stamp records that the current costs made (#3747)."""

from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import stamp_portfolio_context as spc  # noqa: E402
from test_simulated import _fixture  # noqa: E402

from open_familyoffice import backtests  # noqa: E402
from open_familyoffice.phases import portfolio_backtests  # noqa: E402

SPREAD = "spread:\n  bps: 2\n  since: 2024-01-01\n  source: https://a.example/\n  checked: {}\n"
HOURLY = "hourly:\n  dataset: dukascopy\n  symbol: AAA\n"


def test_costs_keep_only_the_hashed_fields():
    assert spc.costs(None, False) is None
    assert spc.costs("", False) == {"spread": None, "contract": None, "events": None}
    plain = spc.costs("name: A\n" + SPREAD.format("2026-01-01"), False)
    assert plain == {"spread": [2, "2024-01-01"], "contract": None, "events": None}
    # The page's day and the name are left out; the hourly source counts only when asked.
    assert spc.costs("name: B\n" + SPREAD.format("2026-12-01") + HOURLY, False) == plain
    assert spc.costs(HOURLY, True)["hourly"] == {"dataset": "dukascopy", "symbol": "AAA"}
    assert spc.costs("events: CPI\n", False)["events"] == "CPI"


def test_held_tickers_mark_those_of_an_hourly_member():
    reg, strat, folio, _ = _fixture()
    assert spc.held_tickers(reg, folio) == {"AAA": False, "SPY": False}
    hourly = replace(strat, id="h", horizon="hourly", tickers=("AAA",), reads=("QQQ",))
    both = replace(folio, holdings=(*folio.holdings, replace(folio.holdings[0], strategy="h")))
    reg = replace(reg, strategies={**reg.strategies, "h": hourly})
    # SPY is the hourly member's benchmark, so its hourly source counts too.
    assert spc.held_tickers(reg, both) == {"AAA": True, "QQQ": True, "SPY": True}


def test_changed_lists_the_tickers_whose_costs_differ():
    old = {"registry/tickers/AAA.yaml": SPREAD.format("2026-01-01")}
    new = {"registry/tickers/AAA.yaml": SPREAD.format("2026-02-01") + HOURLY,
           "registry/tickers/SPY.yaml": "name: S\n"}  # fmt: skip
    assert spc.changed({"AAA": False}, old.get, new.get) == []
    assert spc.changed({"AAA": True, "SPY": False}, old.get, new.get) == ["AAA", "SPY"]


def test_stamped_puts_the_context_after_the_fingerprint_once():
    text = '{\n  "portfolio": "p",\n  "fingerprint": "f",\n  "run": "r"\n}\n'
    once = spc.stamped(text, "c")
    assert once == text.replace('"f",\n', '"f",\n  "context": "c",\n')
    assert spc.stamped(once, "d") == once.replace('"c"', '"d"')
    with pytest.raises(ValueError, match="no fingerprint"):
        spc.stamped('{\n  "portfolio": "p"\n}\n', "c")


@pytest.fixture
def kept(tmp_path):
    """A portfolio record from before #3747, as its run wrote it."""
    reg, _strat, folio, _ = _fixture()
    rec = {"portfolio": "p", "fingerprint": portfolio_backtests.portfolio_fingerprint(reg, folio),
           "run": "2026-12-01T00:00:00+00:00"}  # fmt: skip
    (tmp_path / "p.json").write_text(backtests.dumps(rec))
    return reg, folio, tmp_path


def test_stamp_adds_the_context_when_one_version_has_the_current_costs(kept):
    reg, folio, folder = kept
    now = {"registry/tickers/AAA.yaml": SPREAD.format("2026-01-01")}
    before = {"registry/tickers/AAA.yaml": "spread:\n  bps: 9\n  since: 2024-01-01\n"}
    path = folder / "p.json"
    text = path.read_text()
    assert portfolio_backtests.load_portfolio(folio, reg, folder).current is False
    # Neither version: the costs changed since the run, and the record stays as it is.
    assert spc.stamp(reg, "p", folder, [before.get], now.get) == (
        "p: costs changed since its run (AAA), rerun it")  # fmt: skip
    assert path.read_text() == text
    # A dry run reports and writes nothing.
    assert spc.stamp(reg, "p", folder, [before.get, now.get], now.get, write=False) == "p: stamped"
    assert path.read_text() == text
    # The commit that wrote the record had the current costs.
    assert spc.stamp(reg, "p", folder, [before.get, now.get], now.get) == "p: stamped"
    assert portfolio_backtests.load_portfolio(folio, reg, folder).current is True
    assert json.loads(path.read_text()) == {
        **json.loads(text),
        "context": portfolio_backtests.portfolio_context(reg, folio),
    }
    assert spc.stamp(reg, "p", folder, [before.get], now.get) == "p: current"


def test_stamp_leaves_a_record_of_an_older_spec(kept):
    reg, folio, folder = kept
    other = replace(reg, portfolios={"p": replace(folio, weighting="equal")})
    assert spc.stamp(other, "p", folder, [dict().get], dict().get) == "p: stale spec, rerun it"
