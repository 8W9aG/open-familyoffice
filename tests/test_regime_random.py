"""The regime variants against exposure-matched random gates (#2597)."""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import regime_random as rr  # noqa: E402


def test_shifted_rotates_the_values_and_keeps_the_lead():
    values = [None, None, 0.0, 1.0, 2.0, 3.0]
    assert rr.shifted(values, 1) == [None, None, 3.0, 0.0, 1.0, 2.0]
    assert rr.shifted(values, 5) == [None, None, 3.0, 0.0, 1.0, 2.0]  # 5 is 1 of 4
    assert rr.shifted(values, 0) == values
    assert rr.shifted([None, None], 3) == [None, None]
    assert rr.shifted([], 2) == []


def test_gate_is_closed_with_no_value_and_above_the_states():
    assert rr.gate([None, 0.0, 1.0, 2.0, 3.0]) == [False, True, True, False, False]
    assert rr.gate([0.0, 1.0], states=0) == [True, False]


def test_factor_clips_and_drops_tiny_or_missing_values():
    assert rr.factor(None) == 0.0
    assert rr.factor(math.nan) == 0.0
    assert rr.factor(1e-7) == 0.0
    assert rr.factor(rr.HELD) == rr.HELD
    assert rr.factor(0.4) == 0.4
    assert rr.factor(1.5) == 1.0


def test_gated_and_scaled_targets():
    targets = {"X": 0.5, "Y": -0.25}
    assert rr.gated(targets, True) == targets
    assert rr.gated(targets, True) is not targets
    assert rr.gated(targets, False) == {}
    assert rr.scaled(targets, 0.5) == {"X": 0.25, "Y": -0.125}
    assert rr.scaled(targets, None) == {}
    assert rr.scaled(targets, 0.0) == {}


def test_in_market_counts_held_and_open_times():
    targets = [{"X": 1.0}, {}, {"X": 1.0}, {"X": 0.5}]
    assert rr.in_market(targets, [True, True, False, True]) == 0.5
    assert rr.in_market([], []) == 0.0
    assert rr.in_market([None, {"X": 1.0}, None, {}], [True, True, True, True]) == 0.5
    assert rr.in_market([None], [True]) == 0.0


def test_mean_scale_is_over_held_times_only():
    targets = [{"X": 1.0}, {}, {"X": 1.0}]
    assert rr.mean_scale(targets, [0.5, 1.0, None]) == 0.25
    assert rr.mean_scale([{}, {}], [0.5, 0.5]) == 0.0
    assert rr.mean_scale([None, {"X": 1.0}], [1.0, 0.5]) == 0.5


def test_close_is_a_share_of_the_real_value():
    assert rr.close(1.09, 1.0)
    assert not rr.close(1.11, 1.0)
    assert rr.close(0.91, 1.0)
    assert not rr.close(0.89, 1.0)
    assert rr.close(-1.09, -1.0)
    assert rr.close(0.0, 0.0)
    assert rr.close(0.5, 0.4, tolerance=0.25)


def test_matched_keeps_only_shifts_with_the_same_exposure():
    targets = [{"X": 1.0}] * 6 + [{}] * 6
    values = [0.0] * 3 + [3.0] * 9

    def exposure(vals):
        return rr.in_market(targets, rr.gate(vals))

    shifts = rr.matched(values, exposure, least=1, draws=50, seed=1)
    # The real gate is open on 3 of the 6 held times. Shifts by 1 to 3 keep it so, and the
    # others leave it open on fewer held times.
    assert sorted(shifts) == [1, 2, 3]
    assert rr.matched(values, exposure, least=1, draws=0, seed=1) == []


def test_matched_stops_at_the_draws_and_respects_the_least_shift():
    values = [None, *([0.0] * 10)]
    shifts = rr.matched(values, lambda vals: 1.0, least=3, draws=4, seed=7)
    assert len(shifts) == 4
    assert all(3 <= k <= 7 for k in shifts)
    assert len(set(shifts)) == 4
    assert sorted(rr.matched(values, lambda vals: 1.0, least=3, draws=99)) == [3, 4, 5, 6, 7]


def test_p_value_counts_the_random_gates_at_or_above():
    assert rr.p_value(1.0, [0.5, 1.0, 1.5]) == 3 / 4
    assert rr.p_value(2.0, [0.5, 1.0, 1.5]) == 1 / 4
    assert math.isnan(rr.p_value(1.0, []))


def test_at_times_picks_in_order():
    assert rr.at_times([1.0, 2.0, 3.0], ["a", "b", "c"], ["c", "a"]) == [3.0, 1.0]


def test_by_condition_splits_the_periods():
    returns = [0.01, 0.02, -0.01, 0.03, 0.0]
    bills = [0.0] * 5
    rows = rr.by_condition(returns, bills, [0, 0, 1, None, 0], rate=1.0, k=3)
    assert [r["periods"] for r in rows] == [3, 1, 0]
    assert rows[0]["worst"] == 0.0
    assert rows[0]["excess"] == pytest.approx(0.01)
    assert rows[0]["sharpe"] == pytest.approx(0.01 / 0.01)
    assert rows[1] == {"condition": 1, "periods": 1, "sharpe": None, "excess": None,
                       "worst": None}  # fmt: skip
    assert rows[2]["sharpe"] is None


def test_gross_sums_absolute_weights():
    assert rr.gross({"X": 0.5, "Y": -0.25}) == 0.75
    assert rr.gross({}) == 0.0


def test_forecasts_from_the_scale_on_a():
    held_a = [{"X": 1.0}, {"X": 1.0}, {}, {"X": 0.5}, {"X": 1.0}]
    held_d = [{"X": 0.5}, {"X": 2.0}, {"X": 1.0}, {"X": 1.0}, {}]
    out = rr.forecasts(held_a, held_d, target=0.1, most=2.0)
    assert out[0] == pytest.approx(0.2)  # scale 0.5
    assert out[1] is None  # the cap binds
    assert out[2] is None  # A holds nothing
    assert out[3] == pytest.approx(0.05)  # scale 2 on a gross of 0.5, under the cap
    assert out[4] is None  # D holds nothing


def test_spearman_ranks_with_ties():
    assert rr.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == pytest.approx(1.0)
    assert rr.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert rr.spearman([1, 1, 2, 3], [1, 2, 3, 4]) == pytest.approx(0.9486833)
    assert math.isnan(rr.spearman([1, 2], [1, 2]))
    assert math.isnan(rr.spearman([1, 1, 1], [1, 2, 3]))
    assert math.isnan(rr.spearman([1, 2, 3], [5, 5, 5]))


def _saved(random_b, random_c, random_e):
    times = [f"2020-01-{d:02d}T00:00:00+00:00" for d in range(1, 11)]
    base = [0.01, -0.005, 0.02, 0.0, 0.01, -0.01, 0.015, 0.005, -0.002, 0.008]
    returns = {k: [r * s for r in base] for k, s in zip("ABCDE", (1, 1, 1, 1, 1), strict=True)}
    returns["B"] = [r + 0.001 for r in base]
    return {"times": times, "bills": [0.0] * 10, "returns": returns,
            "labels": [0, 1, 2, 3, 0, 1, 2, 3, 0, None],
            "random": {"B": random_b, "C": random_c, "E": random_e},
            "checks": {"B": 0.0}, "exposure": {"B": {"real": 0.3, "random": 0.31}},
            "pairs": [[0.1, 0.5, 0.9], [0.3, 0.2, 0.1]]}  # fmt: skip


def test_strategy_row_tests_each_variant_against_its_random_gates():
    row = rr.strategy_row("s", _saved([0.0, 100.0], [], [1.0]))
    b = row["tests"]["B"]
    assert b["draws"] == 2
    assert b["p"] == pytest.approx(2 / 3)
    assert b["random median"] == 50.0
    assert b["gap"] == pytest.approx(b["sharpe"] - 50.0)
    assert b["minus D"] > 0
    assert b["p vs D"] == 0.0  # B is ahead of D in every period
    assert row["tests"]["C"]["p vs D"] == 1.0  # C equals D
    assert math.isnan(row["tests"]["C"]["p"])
    assert math.isnan(row["tests"]["C"]["random median"])
    assert row["calm vs forecast"] == pytest.approx(-1.0)
    assert row["forecast periods"] == 3
    assert row["periods"] == 10
    assert row["start"].startswith("2020-01-01") and row["end"].startswith("2020-01-10")
    assert [c["periods"] for c in row["variants"]["A"]["conditions"]] == [3, 2, 2, 2]
    assert row["variants"]["A"]["drawdown"] < 0
    assert row["checks"] == {"B": 0.0}


def test_summary_counts_the_wins_and_those_that_lose_to_d():
    rows = [rr.strategy_row("s", _saved([-1.0] * 99, [-1.0] * 99, [100.0] * 99)),
            rr.strategy_row("t", _saved([100.0] * 99, [-1.0] * 99, [100.0] * 99))]  # fmt: skip
    out = rr.summary(rows)
    assert out["B"]["strategies"] == 2
    assert out["B"]["beat random"] == 1  # s only
    assert out["B"]["beat random, not D"] == 0  # B is ahead of D in every period of s
    assert out["C"]["beat random"] == 2
    assert out["C"]["beat random, not D"] == 2  # C equals D, which is not a win
    assert out["E"]["beat random"] == 0
    assert out["E"]["median p"] == 1.0
    low, high = out["C"]["interval"]
    assert low <= out["C"]["mean gap"] <= high


def test_summary_with_no_rows():
    out = rr.summary([])
    assert out["B"]["strategies"] == 0
    assert math.isnan(out["B"]["mean gap"]) and math.isnan(out["B"]["median p"])


def test_sequence_picks_the_condition_for_b_and_calm_for_c_and_e():
    import regime_random_run as run

    starts = ["t0", "t1", "t2"]
    values = ([None, 1.0, 2.0], [None, 0.4, 0.0])
    seq, transform, at = run._sequence("B", starts, values)
    assert seq == [None, 1.0, 2.0]
    assert transform is rr.gated
    assert at(seq) == {"t0": False, "t1": True, "t2": False}
    seq, transform, at = run._sequence("C", starts, values)
    assert seq == [None, 0.4, 0.0]
    assert transform is rr.scaled
    assert at(seq) == {"t0": None, "t1": 0.4, "t2": 0.0}


def test_values_read_the_condition_and_calm_from_the_last_row_read():
    from datetime import UTC, datetime

    import numpy as np
    import regime_conditions as rc
    import regime_random_run as run

    probs = [None, np.array([0.1, 0.7, 0.2]), np.array([0.6, 0.3, 0.1])]
    sets = rc.readings([1.0, 2.0, 3.0], [[0.0]] * 3, lambda kept: probs[: len(kept)])
    starts = [datetime.fromtimestamp(t, UTC) for t in (0.0, 1.0, 2.0, 3.0)]
    labels, calm = run._values(starts, sets)
    # No row, then a row before the first fit, then the most likely condition and p(0).
    assert labels == [None, None, 1.0, 0.0]
    assert calm == [None, None, 0.1, 0.6]


def test_returns_reads_a_run_at_the_given_times():
    import regime_random_run as run

    class Run:
        times = ("a", "b", "c")
        returns = (0.1, 0.2, 0.3)

    assert run._returns(Run(), ["c", "a"]) == [0.3, 0.1]


def test_opened_sets_the_gate_above_every_condition_and_keeps_the_rest():
    from dataclasses import dataclass, field

    import regime_random_run as run

    @dataclass(frozen=True)
    class Unit:
        id: str
        parameters: dict = field(default_factory=dict)

    unit = Unit("s--regime-b", {"regime_states": 1, "top_n": 10})
    got = run.opened(unit)
    assert got == Unit("s--regime-b", {"regime_states": rr.CONDITIONS, "top_n": 10})
    assert unit.parameters["regime_states"] == 1  # the variant itself is unchanged
    assert all(rr.gate([float(c) for c in range(rr.CONDITIONS)], rr.CONDITIONS))
    assert rr.TESTED["B"] == "B"  # B's random gates wrap B with its gate open
