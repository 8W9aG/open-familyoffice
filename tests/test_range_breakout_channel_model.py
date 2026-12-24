"""Unit tests for ``scripts/range_breakout_channel_model.py`` and pure study helpers (#2963)."""

from __future__ import annotations

import math
import sys
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import range_breakout_channel_diagnostics as diag  # noqa: E402
import range_breakout_channel_figures as figs  # noqa: E402
import range_breakout_channel_model as rbm  # noqa: E402
import range_breakout_channel_study as study  # noqa: E402

from open_familyoffice.costs.costs import VENUES  # noqa: E402
from open_familyoffice.evaluation.harness import Market  # noqa: E402


def test_channel_signal_warmup_flat_and_crossover():
    # Flat segment yields None, rising segment yields True, falling segment yields False.
    closes = [10.0, 10.0, 10.0, 10.0, 12.0, 14.0, 16.0, 12.0, 8.0, 6.0]
    got = rbm.channel_signal(closes, channel=3, smooth=2)
    assert len(got) == len(closes)
    assert got[:4] == [None, None, None, None]
    assert got[4] is None  # smoothing includes the flat bar at index 3
    assert got[5] is True
    assert got[6] is True
    assert got[-1] is False


def test_parent_signal_warmup_and_post_high_hold():
    closes = [1.0, 2.0, 3.0, 4.0, 3.5, 3.4, 3.3, 3.2]
    got = rbm.parent_signal(closes, channel=4, hold=2)
    assert got[:3] == [None, None, None]
    assert got[3] is True  # new high at index 3
    assert got[4] is True  # high still inside last 2 bars
    assert got[5] is False  # high is now 3 bars ago


def test_spells_and_shuffle_spells_preserve_counts_and_multiset():
    assert rbm.spells([]) == []
    assert rbm.shuffle_spells([], draws=2, seed=0) == [[], []]
    seq = [True, True, False, False, False, True, False]
    blocks = rbm.spells(seq)
    assert blocks == [(True, 2), (False, 3), (True, 1), (False, 1)]
    draws = rbm.shuffle_spells(seq, draws=20, seed=42)
    assert len(draws) == 20
    orig_on = sorted(length for s, length in blocks if s)
    orig_off = sorted(length for s, length in blocks if not s)
    for d in draws:
        assert len(d) == len(seq)
        assert sum(d) == sum(seq)
        d_blocks = rbm.spells(d)
        assert len(d_blocks) == len(blocks)
        assert sorted(length for s, length in d_blocks if s) == orig_on
        assert sorted(length for s, length in d_blocks if not s) == orig_off


def test_circular_shifts_and_apply_shift():
    assert rbm.circular_shifts(1, 5) == []
    assert rbm.circular_shifts(10, 0) == []
    offsets = rbm.circular_shifts(100, 10)
    assert len(offsets) == 10
    assert all(1 <= o < 100 for o in offsets)
    assert offsets == sorted(offsets)
    assert rbm.apply_shift([], 3) == []
    assert rbm.apply_shift([True, False, False, True], 0) == [True, False, False, True]
    assert rbm.apply_shift([True, False, False, True], 1) == [True, True, False, False]


def test_weights_and_policies():
    times = ["2020-01-01T00:00:00+00:00", "2020-01-02T00:00:00+00:00", "2020-01-03T00:00:00+00:00"]
    sigs = {"BTC-USD": [True, True, False], "ETH-USD": [False, True, False]}
    w_cap = rbm.weights_from_signals(times, sigs, cap=0.5)
    assert w_cap[times[0]] == {"BTC-USD": 0.5}
    assert w_cap[times[1]] == {"BTC-USD": 0.5, "ETH-USD": 0.5}
    assert w_cap[times[2]] == {}
    w_nocap = rbm.weights_from_signals(times, sigs, cap=None)
    assert w_nocap[times[0]] == {"BTC-USD": 1.0}
    w_inv = rbm.weights_from_signals(times, sigs, cap=0.5, invert=True)
    assert w_inv[times[0]] == {"ETH-USD": 0.5}
    assert w_inv[times[2]] == {"BTC-USD": 0.5, "ETH-USD": 0.5}

    pol = rbm.no_drift_policy(times, sigs, cap=0.5)
    t0, t1, t2 = (datetime.fromisoformat(t) for t in times)
    assert pol(t0, {}) == {"BTC-USD": 0.5}
    # Same active set -> returns drifted unchanged.
    pol2 = rbm.no_drift_policy(
        times, {"BTC-USD": [True, True, False], "ETH-USD": [False, False, False]}, cap=0.5
    )
    assert pol2(t0, {}) == {"BTC-USD": 0.5}
    assert pol2(t1, {"BTC-USD": 0.62}) == {"BTC-USD": 0.62}
    assert pol2(t2, {"BTC-USD": 0.62}) == {}
    assert pol(t1, {"BTC-USD": 0.55}) == {"BTC-USD": 0.5, "ETH-USD": 0.5}
    assert pol(t2, {"BTC-USD": 0.5, "ETH-USD": 0.5}) == {}


def test_scaled_benchmark_policies():
    t0 = datetime.fromisoformat("2020-01-01T00:00:00+00:00")
    t1 = datetime.fromisoformat("2020-01-02T00:00:00+00:00")
    t2 = datetime.fromisoformat("2020-04-01T00:00:00+00:00")
    pol_qtr = rbm.scaled_quarterly_equal(["BTC-USD", "ETH-USD"], 0.5)
    assert pol_qtr(t0, {}) == {"BTC-USD": 0.25, "ETH-USD": 0.25}
    assert pol_qtr(t1, {"BTC-USD": 0.30, "ETH-USD": 0.22}) == {"BTC-USD": 0.30, "ETH-USD": 0.22}
    assert pol_qtr(t2, {"BTC-USD": 0.30, "ETH-USD": 0.22}) == {"BTC-USD": 0.25, "ETH-USD": 0.25}
    pol_daily = rbm.scaled_daily_equal(["BTC-USD", "ETH-USD"], 0.6)
    assert pol_daily(t0, {}) == {"BTC-USD": 0.3, "ETH-USD": 0.3}
    assert pol_daily(t1, {"BTC-USD": 0.4, "ETH-USD": 0.2}) == {"BTC-USD": 0.3, "ETH-USD": 0.3}
    blended = rbm.scale_with_bills([0.10, -0.04], [0.0, 0.0], 0.5)
    assert blended == [0.05, -0.02]


def test_newey_west_and_coin_signal_stats():
    assert rbm.newey_west_t([0.1], 5) == 0.0
    assert rbm.newey_west_t([0.1, 0.1, 0.1], 2) == 0.0
    t_pos = rbm.newey_west_t([0.02, 0.03, 0.01, 0.04, 0.02, 0.03], 2)
    assert t_pos > 3.0

    rets = [0.02, 0.03, -0.01, -0.02, 0.01, 0.04, -0.03, -0.01]
    act = [True, True, False, False, True, True, False, False]
    bills = [0.0001] * len(rets)
    st = rbm.coin_signal_stats(rets, act, bills)
    assert st["n_on"] == 4 and st["n_off"] == 4
    assert st["flips"] == 3
    assert st["mean_on_spell"] == 2.0 and st["mean_off_spell"] == 2.0
    assert st["on_mean"] > st["off_mean"]
    assert st["welch_t"] > 0.0
    assert st["on_hit_rate"] == 1.0
    assert st["off_hit_rate"] == 0.0
    # Single ON/OFF day exercises short-slice conditional Sharpe and zero Welch-t branches.
    tiny = rbm.coin_signal_stats([0.01, -0.01], [True, False], [0.0, 0.0])
    assert tiny["on_cond_sharpe"] == 0.0 and tiny["welch_t"] == 0.0


def test_calendar_years_leave_one_year_out_and_vol_scale():
    times = [
        "2020-01-01T00:00:00+00:00",
        "2020-01-02T00:00:00+00:00",
        "2020-01-03T00:00:00+00:00",
        "2021-01-01T00:00:00+00:00",
        "2021-01-02T00:00:00+00:00",
        "2021-01-03T00:00:00+00:00",
    ]
    a = [0.01, 0.02, -0.005, 0.015, -0.002, 0.01]
    b = [0.02, -0.01, 0.005, -0.01, 0.005, -0.005]
    bills = [0.0001] * 6
    yrs = rbm.calendar_years(times, {"a": a, "b": b}, bills, {"a": [0.5] * 6})
    assert [y["year"] for y in yrs] == ["2020", "2021"]
    assert math.isclose(yrs[0]["runs"]["a"]["exposure"], 0.5)
    loyo = rbm.leave_one_year_out(times, a, b, bills)
    assert [x["omit"] for x in loyo] == ["2020", "2021"]

    factor, scaled = rbm.scale_to_volatility(b, bills, target_vol=0.20)
    assert factor > 0.0
    assert len(scaled) == len(b)


def test_study_pure_helpers():
    model = study.free(VENUES["ibkr-us-stocks"])
    assert model.fee(100.0, 10.0, False) == 0.0
    flat = diag.flat_fee_model(25.0)
    assert math.isclose(flat.fee(100.0, 10.0, False), 2.5)
    act, defd = diag.align_signal(
        ["t0", "t1", "t2", "t3"], [None, True, False, True], ["t0", "t1", "t2", "t3"]
    )
    assert act == [False, False, True, False]
    assert defd == [False, False, True, True]
    expanded = diag._placebo_signals(4, {"BTC-USD": [1, 3]}, {"BTC-USD": [True, False]})
    assert expanded == {"BTC-USD": [False, True, False, False]}
    boot = study._boot_row(
        [0.01, 0.02, -0.01, 0.03, 0.01] * 8,
        [0.00, 0.01, -0.01, 0.01, 0.00] * 8,
        span="all",
        tax="pre-tax",
        against="bh",
        log_gap=0.1,
    )
    assert boot["experiment"] == "bootstrap" and boot["log_gap"] == 0.1
    entry = study._risk_entry(
        "rule",
        [0.01, -0.005, 0.02, 0.005, -0.01],
        [0.0001] * 5,
        [0.009, -0.005, 0.018, 0.005, -0.01],
        span="all",
    )
    assert entry["name"] == "rule" and "after_tax_sharpe" in entry
    boot_no_gap = study._boot_row(
        [0.01, 0.02, -0.01, 0.03, 0.01] * 8,
        [0.00, 0.01, -0.01, 0.01, 0.00] * 8,
        span="all",
        tax="uk-after-tax",
        against="bh",
    )
    assert "log_gap" not in boot_no_gap
    fake_run = SimpleNamespace(held=[{"BTC-USD": 0.5}, {}])
    assert diag.daily_exposures(fake_run) == [0.5, 0.0]
    assert diag.exposure(fake_run) == 0.25
    assert study.time_in_market(fake_run) == 0.5
    fake_market = Market(
        times=[],
        closes={"BTC-USD": {}},
        volumes={"BTC-USD": {}},
        spreads={"BTC-USD": {datetime(2020, 1, 1): 0.01}},
        dividends={"BTC-USD": {}},
        fees={"BTC-USD": "coinbase-advanced-us"},
    )
    stripped = study.bare(fake_market)
    assert stripped.spreads == {"BTC-USD": {}} and stripped.fees == {}
    rec = {
        "verdict": "paper trade", "run": "2026-12-13T00:00:00", "start": "2015-10-03T00:00:00",
        "end": "2026-12-12T00:00:00", "periods": 10, "fingerprint": "abc", "family": "fam",
        "strategy, net": {}, "buy and hold": {}, "1/N": {},
        "metrics": {"dsr": 1.0, "turnover": 0.02, "mean gross exposure": 0.5,
                    "time in market": 0.6, "costs": 1.0},
        "checks": [
            {"name": "bad tick", "passed": False, "reason": "x"},
            {"name": "DSR", "passed": True, "reason": "ok"},
        ],
    }  # fmt: skip
    snap = study.record_line(rec, rec)
    assert snap["bad_ticks"] == 1 and len(snap["checks"]) == 1
    # Exercise placebo figure when no circular shift exceeds the plot axis ceiling.
    svg = figs.placebo(
        [
            {
                "experiment": "placebo",
                "draws": 2,
                "shifts": 2,
                "sharpe": 1.0,
                "sharpes": {"share_at_or_above": 0.0, "p50": 0.5},
                "shifted": {"share_at_or_above": 0.0},
                "shifted_values": [0.4, 0.6],
                "values": [[0.5, 0.0], [0.7, 0.0]],
            },
            {"experiment": "run", "name": "control-qtr", "span": "all", "excess_sharpe": 1.1},
            {"experiment": "run", "name": "bh", "span": "all", "excess_sharpe": 0.9},
        ]
    )
    assert "<svg" in svg and "→" not in svg
