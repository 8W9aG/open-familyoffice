"""Unit tests for the volatility-managed SPY model, French replication and figures (#605)."""

# Reads data: papers/volatility-managed-spy

from __future__ import annotations

import json
import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import volspy_figures as vfig  # noqa: E402
import volspy_french as vf  # noqa: E402
import volspy_model as vm  # noqa: E402

from open_familyoffice.store.store import Bar  # noqa: E402


def _synthetic_bars(months: int = 8, start_year: int = 2020) -> list[Bar]:
    bars: list[Bar] = []
    price = 100.0
    day = datetime(start_year, 1, 2, 21, tzinfo=UTC)
    for i in range(months * 22):
        step = 0.005 if i % 2 == 0 else -0.003
        price *= 1.0 + step
        bars.append(Bar(day.isoformat(), {"Close": price, "Dividends": 0.0}))
        day += timedelta(days=1)
    return bars


def test_ar1_expanding_scale_and_cowy_mix_are_strictly_real_time():
    months = [
        vm.MonthStats(
            (2010 + i // 12, i % 12 + 1),
            0.02 + 0.01 * (i % 3),
            0.01 if i % 4 else -0.015,
            0.009 if i % 4 else -0.016,
            0.001,
            21,
        )
        for i in range(130)
    ]
    assert vm.ar1_expected_var([m.rv2 for m in months[:5]]) == months[4].rv2
    pred = vm.ar1_expected_var([m.rv2 for m in months[:30]])
    assert pred > 0
    assert vm.expanding_scale(months[:10], vm.TARGET_VAR, burn_in=60) == vm.TARGET_VAR
    c_val = vm.expanding_scale(months[:80], vm.TARGET_VAR, burn_in=60)
    assert c_val > 0
    assert vm.cowy_mix_weight(months[:50], cap=5.0, burn_in=120) == 1.0
    w_mix = vm.cowy_mix_weight(months, cap=5.0, burn_in=120)
    assert -5.0 <= w_mix <= 5.0
    assert vm.weight_from_months([], vm.VARIANTS[0]) == 0.0
    with pytest.raises(ValueError, match="unknown variant kind"):
        vm.weight_from_months(months, vm.Variant("bad", "bad", 1.0))


def test_make_targets_incremental_matches_full_scan_and_resets_on_basis_change():
    bars = _synthetic_bars(5)
    v = vm.Variant("inv-var-cap1.5", "inv_var", 1.5)
    tgt = vm.make_targets(v, [])

    class _Data:
        def __init__(self, xs: list[Bar]) -> None:
            self._xs = xs

        def ticker(self, _sym: str) -> list[Bar]:
            return self._xs

    t_mid = datetime(2020, 3, 2, 21, tzinfo=UTC)
    t_end = datetime(2020, 4, 2, 21, tzinfo=UTC)
    w1 = tgt(_Data(bars[:60]), t_mid)
    w2 = tgt(_Data(bars), t_end)
    fresh = vm.make_targets(v, [])(_Data(bars), t_end)
    assert w1["SPY"] > 0
    assert w2["SPY"] == pytest.approx(fresh["SPY"])
    # Mutating bars inside the current month must not change the strictly lagged weight.
    tampered = [
        Bar(b.time, {"Close": b.values["Close"] * (5.0 if b.time[:7] == "2020-04" else 1.0)})
        for b in bars
    ]
    assert vm.make_targets(v, [])(_Data(tampered), t_end)["SPY"] == pytest.approx(w2["SPY"])
    # Reset when split basis changes.
    halved = [Bar(b.time, {"Close": b.values["Close"] / 2.0, "Dividends": 0.0}) for b in bars]
    assert tgt(_Data(halved), t_end)["SPY"] == pytest.approx(w2["SPY"])


def test_spanning_ols_and_french_slice_and_results_schema():
    mkt = [0.02, -0.01, 0.03, 0.01, -0.02, 0.015] * 20
    managed = [0.004 + 0.6 * r for r in mkt]
    ols = vm.spanning_ols(managed, mkt)
    assert ols["alpha_ann"] == pytest.approx(0.004 * 12, abs=1e-9)
    assert ols["beta"] == pytest.approx(0.6, abs=1e-9)
    assert math.isfinite(vm.cer_annual(mkt))

    months = [
        vm.MonthStats((1990 + i // 12, i % 12 + 1), 0.02 + 0.005 * (i % 4), 0.01, r, 0.001, 21)
        for i, r in enumerate(mkt)
    ]
    sl = vf.eval_french_slice(months, 0.015)
    assert sl["months"] == len(months) - 1 and sl["w_p90"] >= sl["w_p50"]

    rows = [json.loads(line) for line in (vfig.VOLSPY / "results.jsonl").read_text().splitlines()]
    exps = {r["experiment"] for r in rows}
    assert exps == {
        "spy_bh",
        "spy_variant",
        "family_summary",
        "waterfall",
        "margin_grid",
        "crisis",
        "french_subperiod",
        "french_cowy",
    }
    assert len([r for r in rows if r["experiment"] == "spy_variant"]) == 12
    assert "<svg" in vfig.waterfall(rows)
    assert "<svg" in vfig.century(rows)
    assert "<svg" in vfig.risk_margin(rows)
