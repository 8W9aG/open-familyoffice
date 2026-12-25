"""Tests of scripts/sleeve_pool_study.py: the shared pool of sleeves against equal (#1747)."""

# Reads data: units

import sys
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sleeve_pool_study as s  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.betting.betting_portfolios import PRICES, held_kind  # noqa: E402


def _ev(returns, bills):
    days = [f"2020-01-{d:02d}T00:00:00+00:00" for d in range(1, len(returns) + 1)]
    return SimpleNamespace(
        series=[(t, r, b) for t, r, b in zip(days, returns, bills, strict=True)], bills=bills
    )


def test_the_study_holds_every_portfolio_of_sleeves_and_no_price_portfolio():
    reg = units.load()
    ids = s.chosen(reg)
    assert ids == sorted(ids) and ids
    assert all(held_kind(reg, reg.portfolios[p]) != PRICES for p in ids)
    rest = set(reg.portfolios) - set(ids)
    assert all(held_kind(reg, reg.portfolios[p]) == PRICES for p in rest)


def test_scaling_to_a_volatility_keeps_the_bills_and_sets_the_spread():
    returns, bills = [0.03, -0.01, 0.02, 0.0], [0.01, 0.01, 0.0, 0.0]
    out = s.at_volatility(returns, bills, 0.004)
    excess = [r - b for r, b in zip(out, bills, strict=True)]
    assert sum(excess) / 4 / 0.004 == pytest.approx(0.005 / 0.000275**0.5)  # the same Sharpe
    assert s.spread_of(_ev(out, bills)) == pytest.approx(0.004)


def test_a_run_with_flat_excess_scales_to_the_bills():
    assert s.at_volatility([0.02, 0.02], [0.01, 0.01], 0.3) == [0.01, 0.01]


def test_matched_gives_the_return_and_drawdown_at_the_target():
    ev = _ev([0.04, -0.02, 0.0], [0.0, 0.0, 0.0])
    half = s.matched(ev, s.spread_of(ev) / 2)
    same = s.matched(ev, s.spread_of(ev))
    assert set(half) == {"a year at equal volatility", "max drawdown at equal volatility"}
    assert same["max drawdown at equal volatility"] == pytest.approx(-0.02)
    assert half["max drawdown at equal volatility"] == pytest.approx(-0.01)
    assert half["a year at equal volatility"] < same["a year at equal volatility"]


def test_the_page_names_the_missing_portfolios_and_has_a_row_for_each_run():
    run = {c: 0.1 for c in s.COLUMNS[:5]} | {"a year at equal volatility": 0.05}
    text = s.page({"p": {"equal": run, "shared_pool": run}}, datetime(2026, 12, 18, tzinfo=UTC),
                  {"q": "no matches"})  # fmt: skip
    assert "Run on 2026-12-18" in text
    assert "- Not run: q: no matches" in text
    assert "| p | equal | 10.0% |" in text and "| p | shared_pool |" in text
    rows = [ln for ln in text.splitlines() if ln.startswith("| p |")]
    assert len(rows) == 2 and all(ln.endswith("| – | – | 5.0% | – |") for ln in rows)
    assert "Not run" not in s.page({}, datetime(2026, 12, 18, tzinfo=UTC), {})


def test_a_ruined_run_reads_minus_one_a_year_and_a_sound_run_is_kept():
    run = {"total": -1.0001, "a year": complex(-0.29, 0.07), "a year at equal volatility": -0.03}
    assert s.ruined(run) == {"total": -1.0001, "a year": -1.0, "a year at equal volatility": -0.03}
    assert run["a year"] == complex(-0.29, 0.07)  # the input is not changed
    both = {"a year": complex(0, 1), "a year at equal volatility": complex(0, 1)}
    assert s.ruined(both) == {"a year": -1.0, "a year at equal volatility": -1.0}
