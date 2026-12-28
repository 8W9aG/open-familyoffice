"""The regime-switching study's portfolios, shifts and results (#3126)."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import regime_switching_report as report  # noqa: E402
import regime_switching_study as study  # noqa: E402


def test_each_regime_portfolio_holds_the_defence_in_stress_and_the_offence_otherwise():
    for pair, (offence, defence, hold) in study.PAIRS.items():
        for condition in study.CONDITIONS:
            p = study.regime_portfolio(pair, condition)
            assert (p.weighting, p.regime.hold) == ("regime", hold)
            assert p.regime.on == {offence: 0.0, defence: 1.0}
            assert p.regime.off == {offence: 1.0, defence: 0.0}
            assert p.regime.signal.tickers == ("SPY",)


def test_each_blend_holds_the_defence_by_its_weight_with_no_hold():
    for pair, (offence, defence, _hold) in study.PAIRS.items():
        for condition in study.BLENDS:
            p = study.regime_portfolio(pair, f"{condition}{study.BLEND}")
            assert p.regime.blend and p.regime.hold == 1 and "when" not in p.regime.signal.rule
            assert p.regime.on == {offence: 0.0, defence: 1.0}
            assert p.id == f"{pair}-{condition}-blend"
    assert len(study.REGIMES) == 2 * len(study.CONDITIONS)


def test_the_static_mixes():
    offence, defence, _hold = study.PAIRS["equities-gold"]
    equal = study.static_portfolio("equities-gold", "equal")
    assert (equal.weighting, [h.weight for h in equal.holdings]) == ("equal", [None, None])
    inverse = study.static_portfolio("equities-gold", "inverse volatility")
    assert (inverse.weighting, inverse.window) == ("inverse_volatility", study.WINDOW)
    matched = study.static_portfolio("equities-gold", "matched", 0.25)
    assert [(h.strategy, h.weight) for h in matched.holdings] == [(offence, 0.75), (defence, 0.25)]


def test_a_shift_rotates_the_path_and_keeps_its_spells():
    path = [True, True, False, False, False, True]
    assert study.shifted(path, 2) == [False, True, True, True, False, False]
    assert study.shifted(path, 8) == study.shifted(path, 2)
    assert sorted(study.shifted(path, 3)) == sorted(path)


def test_the_shifts_are_seeded_and_at_least_a_year_from_none():
    ks = study.shifts(500, 52, draws=200)
    assert ks == study.shifts(500, 52, draws=200)
    assert min(ks) >= 52 and max(ks) <= 448


def _run(returns, states=(), acts=()):
    n = len(returns)
    return {"times": [f"2020-01-{d + 1:02d}" for d in range(n)], "returns": list(returns),
            "bills": [0.0001] * n, "turnover": 0.1, "costs": 0.001, "gross": 0.9,
            "acts": list(acts), "states": list(states)}  # fmt: skip


def _runs(draws=3):
    rng = np.random.default_rng(1)
    runs = {}
    acts = ["2020-01-01", "2020-01-08", "2020-01-15", "2020-01-22"]
    for pair in study.PAIRS:
        for name in ("equal", "inverse volatility", "offence", "defence"):
            runs[f"{pair} {name}"] = _run(rng.normal(0.0005, 0.01, 28))
        for c in study.REGIMES:
            path = [0.0, 0.5, 0.75, 0.25] if c.endswith(study.BLEND) else [False, True, True,
                                                                              False]  # fmt: skip
            real = _run(rng.normal(0.0004, 0.01, 28), path, acts)
            runs[f"{pair} {c}"] = real
            runs[f"{pair} {c} matched"] = _run(rng.normal(0.0004, 0.01, 28))
            runs[f"{pair} {c} forced"] = {"returns": real["returns"]}
            for i in range(draws):
                runs[f"{pair} {c} shift {i}"] = {
                    "returns": list(rng.normal(0.0, 0.01, 28)),
                    "costs": 0.002,
                    "states": [],
                    "turnover": 0.1,
                }
    return runs


def test_the_report_writes_every_kind_of_row(tmp_path):
    report.write(_runs(), tmp_path / "results.jsonl")
    rows = [json.loads(line) for line in (tmp_path / "results.jsonl").read_text().splitlines()]
    kinds = [r["kind"] for r in rows]
    n = len(study.PAIRS) * len(study.REGIMES)
    blends = len(study.PAIRS) * len(study.BLENDS)
    assert kinds.count("run") == len(study.PAIRS) * (2 * len(study.REGIMES) + 4)
    assert kinds.count("versus") == n * len(study.STATIC) + blends  # and each blend's switch
    assert kinds.count("random") == n and kinds.count("states") == n - blends
    assert rows[0] == {"kind": "span", "start": "2020-01-01", "end": "2020-01-28", "periods": 28}
    regime = next(r for r in rows if r["kind"] == "run" and r["variant"] == "vix")
    assert (regime["on"], regime["switches"]) == (0.5, 2)
    blend = next(r for r in rows if r["kind"] == "run" and r["variant"] == "vix blend")
    assert (blend["on"], blend["switches"]) == (0.375, 1.25)  # the mean and the sum of moves
    switch = next(r for r in rows if r["kind"] == "versus" and r["mix"] == "switch")
    assert switch["condition"] == "vix blend"
    assert next(r for r in rows if r["kind"] == "run" and r["variant"] == "equal")["on"] is None
    random = next(r for r in rows if r["kind"] == "random")
    assert random["draws"] == 3 and 0 < random["p"] <= 1 and len(random["ratios"]) == 3
    assert random["p"] <= random["holm"] <= 1
    assert next(r for r in rows if r["kind"] == "check")["largest"] == 0.0
    dsr = next(r for r in rows if r["kind"] == "dsr")
    assert dsr["trials"] == n and 0 <= dsr["dsr"] <= 1


def test_the_summary_and_the_gap():
    flat = report.summary([0.01, -0.01, 0.01, -0.01], [0.0] * 4)
    assert flat["sharpe"] == pytest.approx(0.0, abs=1e-12)
    assert flat["drawdown"] == pytest.approx(0.99980001 / 1.01 - 1)  # the last day is the trough
    assert report.sharpe(np.zeros(5)) == 0.0
    r = np.random.default_rng(2).normal(0.001, 0.01, 300)
    same = report.gap(r, r, np.zeros(300))
    assert same["gap"] == 0.0 and same["lo"] == same["hi"] == 0.0 and same["p"] == 1.0


def test_holm_steps_down_and_never_falls():
    assert report.holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]
    assert report.holm([0.5, 0.01]) == [0.5, 0.02]
    assert report.holm([0.9, 0.8]) == [1.0, 1.0]  # capped at 1


def test_each_period_takes_the_state_of_the_last_act_before_its_end():
    times = ["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-04"]
    flags = report.period_states(times, ["2020-01-01", "2020-01-03"], [True, False])
    assert flags.tolist() == [False, True, True, False]


def test_a_report_on_one_condition_leaves_out_what_needs_all_twelve(tmp_path):
    every = _runs()
    only = ("markov", f"markov{study.BLEND}")
    statics = {f"{p} {s}" for p in study.PAIRS
               for s in ("equal", "inverse volatility", "offence", "defence")}  # fmt: skip
    runs = {k: v for k, v in every.items() if k in statics or " markov" in k}
    report.write(runs, tmp_path / "new" / "markov.jsonl", only)
    text = (tmp_path / "new" / "markov.jsonl").read_text()
    rows = [json.loads(line) for line in text.splitlines()]
    kinds = [r["kind"] for r in rows]
    n = len(study.PAIRS)
    assert kinds.count("run") == n * (2 * len(only) + 4)
    assert kinds.count("versus") == n * (2 * len(study.STATIC) + 1)
    assert (kinds.count("random"), kinds.count("states"), kinds.count("dsr")) == (2 * n, n, 0)
    assert not any("holm" in r for r in rows)
    # Each row is the row that the whole report gives.
    report.write(every, tmp_path / "all.jsonl")
    whole = [json.loads(line) for line in (tmp_path / "all.jsonl").read_text().splitlines()]
    for row in rows:
        if row["kind"] in ("run", "versus", "states"):
            assert row in whole
