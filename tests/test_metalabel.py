"""Sizing by a calibrated probability: `scripts/metalabel_model.py` and its study (#1430)."""

# Reads data: units

import json
import math
import random
import sys
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

from open_familyoffice.costs.matching import Trade as Fill
from open_familyoffice.evaluation.harness import Run, market, simulate, strategy_policy
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source
from tests.test_harness import FREE
from tests.test_portfolios import _world

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import metalabel_model as mm  # noqa: E402
import metalabel_study as ms  # noqa: E402

T0 = datetime(2010, 1, 1, 21, tzinfo=UTC)
SURE = mm.Forecast(p0=0.6, p1=0.7, score=0.65, spread=0.1, payoff=1.0, rate=0.5)


def _max_min(scores, labels, at):
    """The isotonic fit at index ``at`` by its max-min formula, on sorted, distinct scores."""
    y = [label for _, label in sorted(zip(scores, labels, strict=True))]
    return max(min(sum(y[a : b + 1]) / (b + 1 - a) for b in range(at, len(y)))
               for a in range(at + 1))  # fmt: skip


def _trade(k, net=0.01, days=1, **kw):
    """A closed trade that opens on day k and stays open for ``days`` days."""
    entry = T0 + timedelta(days=k)
    row = (float(k % 7), math.nan)
    return mm.Trade("AAA", 1, entry, entry.isoformat(), row, 0.0, exit=entry + timedelta(days=days),
                    net=net, **kw)  # fmt: skip


# Venn-Abers


def test_venn_abers_is_the_isotonic_fit_with_each_label_of_the_new_score():
    rng = random.Random(1)
    for _ in range(50):
        scores = [rng.random() for _ in range(12)]
        labels = [int(rng.random() < s) for s in scores]
        new = rng.random()
        at = sorted([*scores, new]).index(new)
        p0, p1 = mm.venn_abers(scores, labels, new)
        assert p0 == pytest.approx(_max_min([*scores, new], [*labels, 0], at))
        assert p1 == pytest.approx(_max_min([*scores, new], [*labels, 1], at))
        assert p0 < p1


def test_venn_abers_pools_trades_with_the_same_score():
    assert mm.venn_abers([0.5, 0.5, 0.5], [1, 1, 0], 0.5) == (0.5, 0.75)


def test_one_probability_lies_between_the_pair():
    assert SURE.p == pytest.approx(0.7 / 1.1)
    assert SURE.p0 < SURE.p < SURE.p1


# The sizings


def test_the_edge_is_0_at_the_break_even_probability():
    f = replace(SURE, payoff=3.0)
    assert f.edge(0.25) == 0.0
    assert f.edge(0.5) == pytest.approx(1 / 3)


def test_each_sizing_reads_its_own_part_of_the_forecast():
    edge = SURE.edge(SURE.p)
    got = {name: sizing(SURE) for name, sizing in mm.SIZINGS.items()}
    half = pytest.approx(edge / 2)
    assert got == {"filter": 1.0, "kelly": pytest.approx(0.1), "venn-abers": half,
                   "epistemic": half}  # fmt: skip
    assert mm.SIZINGS["epistemic"](replace(SURE, spread=0.3)) == pytest.approx(edge / 4)
    assert mm.SIZINGS["venn-abers"](replace(SURE, spread=0.3)) == pytest.approx(edge / 2)


def test_every_sizing_is_0_when_the_trade_is_not_expected_to_pay():
    poor = replace(SURE, p0=0.2, p1=0.3)
    assert [sizing(poor) for sizing in mm.SIZINGS.values()] == [0.0] * len(mm.SIZINGS)


# The features and the labels


def test_the_features_are_scaled_by_volatility_and_need_a_year_of_closes():
    closes = [100 * math.exp(0.01 * (i % 2) + 0.001 * i) for i in range(260)]
    row = mm.features(closes, -0.25)
    px = np.log(closes[-253:])
    vol = float(np.std(np.diff(px)))
    assert row[0] == pytest.approx((px[-1] - px[-6]) / (vol * math.sqrt(5)))
    assert row[3] == pytest.approx((px[-1] - px[0]) / (vol * math.sqrt(252)))
    assert row[4] == pytest.approx(float(np.std(np.diff(px)[-21:])))
    assert row[5] == pytest.approx(row[4] / vol)
    assert row[6] == pytest.approx((px[-1] - px.max()) / (vol * math.sqrt(252)))
    assert row[7] == 0.25
    for short in (closes[-252:], [1.0] * 260, [*closes[:-1], -1.0]):
        got = mm.features(short, 0.5)
        assert all(math.isnan(x) for x in got[:-1])
        assert len(got) == len(row)
        assert got[-1] == 0.5


def test_a_held_return_counts_the_dividends_after_the_entry():
    bars = [Bar("2020-01-01", {"Close": 90.0, "Dividends": 9.0}),
            Bar("2020-01-02", {"Close": 100.0, "Dividends": 5.0}),
            Bar("2020-01-03", {"Close": 104.0, "Dividends": 1.0}),
            Bar("2020-01-04", {"Dividends": 2.0})]  # fmt: skip
    assert mm.held_return(bars, "2020-01-02", 1) == pytest.approx(0.07)
    assert mm.held_return(bars, "2020-01-02", -1) == pytest.approx(-0.07)


# The split


def test_a_training_trade_that_closes_after_the_first_calibration_entry_is_purged():
    closed = [_trade(k) for k in range(10)]
    training, calibration = mm.split(closed)
    assert calibration == closed[7:]
    assert training == closed[:7]  # the last one closes as the first calibration trade opens
    long = sorted([*closed[:6], _trade(6, days=2), *closed[7:]], key=lambda t: t.exit)
    training, calibration = mm.split(long)
    assert training == closed[:6]


def test_a_model_needs_wins_and_losses():
    with pytest.raises(ValueError, match="some wins and some losses"):
        mm.Model([_trade(k) for k in range(100)], 0)


# The forecaster, in the harness


def _walks(days, seed=0, planted=0.0):
    """Two tickers' lines. ``planted`` makes a past month's move go on in the next one."""
    rng, out = random.Random(seed), {}
    for ticker in ("AAA", "BBB"):
        log, lines = 0.0, []
        path = []
        for k in range(days):
            trend = math.copysign(planted, path[-1] - path[-22]) if len(path) > 22 else 0.0
            log += rng.gauss(trend, 0.01)
            path.append(log)
            t = T0 + timedelta(days=k)
            lines.append({"time": t.isoformat(), "seen_at": t.isoformat(),
                          "values": {"Close": 100 * math.exp(log)}})  # fmt: skip
        out[Source("prices", ticker)] = lines
    return out


def _setup(records, *, renew=False, cost=0.0, base=None):
    """A forecaster on a rule that holds each ticker on three days of every four."""
    reg, _, _ = _world()
    unit = replace(reg.strategies["a"], tickers=("AAA", "BBB"))

    def rule(_data, now):
        day = (now - T0).days
        return {t: 0.5 for i, t in enumerate(("AAA", "BBB")) if (day + i) % 4}

    f = mm.Forecaster(base or rule, renew=renew, cost=lambda _t, _n: cost)
    m = market({s.symbol: r for s, r in records.items()}, T0 + timedelta(days=9_999))
    return reg, unit, f, m


def _run(records, sizing="venn-abers", **kw):
    """The run of one sizing, and its forecaster."""
    reg, unit, f, m = _setup(records, **kw)
    policy = strategy_policy(reg, unit, records, f.sized(mm.SIZINGS[sizing]))
    return simulate(m, policy, FREE, 1e5, unit.horizon), f, m


def test_no_forecast_changes_when_every_later_bar_changes():
    records = _walks(900)
    cut = T0 + timedelta(days=700)
    later = {
        s: [r if r["time"] <= cut.isoformat() else r | {"values": {"Close": 1 + k % 9}}
            for k, r in enumerate(lines)]
        for s, lines in records.items()
    }  # fmt: skip
    (_, a, _), (_, b, _) = _run(records), _run(later)
    made = {t: d for t, d in a._decisions.items() if t <= cut}
    assert made == {t: d for t, d in b._decisions.items() if t <= cut}
    assert sum(f is not None for d in made.values() for _, f in d.values()) > 100
    assert a._decisions != b._decisions  # the change did reach the decisions after it


def test_the_forecasts_start_after_the_first_fit_and_the_base_weight_holds_until_then():
    run, f, m = _run(_walks(900))
    k = m.times.index(f.first)
    before = [t for t in f.closed if t.exit <= f.first]
    assert len(before) >= mm.MIN_CLOSED
    assert all(t.forecast is None for t in f.closed if t.entry < f.first)
    assert set(run.held[k - 1].values()) <= {0.5}
    assert any(w not in (0.0, 0.5) for h in run.held[k:] for w in h.values())


def test_a_planted_trend_gives_better_forecasts_than_the_win_rate():
    _, f, _ = _run(_walks(2_500, planted=0.006))
    got = ms.probabilities(f.scored())
    assert got["log"]["calibrated"] < got["log"]["constant"]
    assert got["p"] < 0.01
    low, high = got["reliability"][0], got["reliability"][-1]
    assert low[1] < got["wins"] < high[1]


def test_a_trade_keeps_its_first_forecast_until_the_rule_leaves_the_ticker():
    _, f, _ = _run(_walks(900))
    assert {(t.exit - t.entry).days for t in f.closed} == {3}
    times = list(f._decisions)
    for day, after in zip(times[-9:], times[-8:], strict=False):
        for ticker in f._decisions[day].keys() & f._decisions[after].keys():
            assert f._decisions[day][ticker] == f._decisions[after][ticker]


def test_a_renewed_trade_pays_the_spread_only_when_the_position_is_a_fill():
    _, f, _ = _run(_walks(300), renew=True, cost=0.02)
    _, free, _ = _run(_walks(300), renew=True)
    assert {(t.exit - t.entry).days for t in f.closed} == {1}
    paid = {round(b.net - a.net, 9) for a, b in zip(f.closed, free.closed, strict=True)}
    assert paid == {0.0, 0.01}  # a hold of three days: an entry, a middle day and an exit


def test_a_change_of_side_closes_the_trade():
    flip = lambda _d, now: {"AAA": 0.5 if (now - T0).days % 4 < 2 else -0.5}  # noqa: E731
    _, f, _ = _run(_walks(40), base=flip, cost=0.02)
    assert [t.side for t in f.closed[:4]] == [1, -1, 1, -1]
    assert all((t.exit - t.entry).days == 2 for t in f.closed)


def test_a_second_run_reads_the_same_decisions_and_a_new_earlier_time_is_refused():
    records = _walks(900)
    _, f, m = _run(records)
    closed = list(f.closed)
    reg, unit, _, _ = _setup(records)
    policy = strategy_policy(reg, unit, records, f.sized(mm.SIZINGS["filter"]))
    simulate(m, policy, FREE, 1e5, unit.horizon)
    assert f.closed == closed
    with pytest.raises(ValueError, match="comes after a later one"):
        f.decide(None, T0 + timedelta(hours=1))


def test_no_first_forecast_before_a_fit():
    _, f, _ = _run(_walks(60))
    assert f.first is None
    assert f.scored() == []


# The study


def _result():
    """A run of four periods, with one buy on the second."""
    times = [T0 + timedelta(days=k) for k in range(5)]
    run = Run(tuple(t.isoformat() for t in times[1:]), (0.1, 0.02, -0.01, 0.02), 0.0, 0.0,
              (Fill("AAA", times[1].date(), 550.0, 100.0, 0.0),), False,
              ({}, {"AAA": 0.5}, {"AAA": 0.5}, {"AAA": -0.5}), (0.01,) * 4,
              drags=(0.5, 0.001, 0.0, 0.0))  # fmt: skip
    return run, times[:-1]


def test_the_window_leaves_out_every_period_before_the_first_forecast():
    run, starts = _result()
    got = ms.window(run, starts, starts[1], 100_000.0)
    years = 3 / ms.YEAR
    assert got["excess"] == pytest.approx([0.01, -0.02, 0.01])
    assert got["gross"] == 0.5
    assert got["turnover"] == pytest.approx(0.5 / years)  # 55,000 of the 110,000 then
    assert got["costs"] == pytest.approx(0.001 / years)
    assert got["capital efficiency"] == pytest.approx(0.0, abs=1e-12)
    assert got["start"] == "2010-01-02"
    assert got["sharpe"] == pytest.approx(0.0, abs=1e-9)
    assert got["before costs"] > 0.1


def test_a_window_with_no_position_has_no_capital_efficiency_and_no_bills_count_as_0():
    run, starts = _result()
    got = ms.window(replace(run, held=({},) * 4, bills=()), starts, starts[0], 100_000.0)
    assert math.isnan(got["capital efficiency"])
    assert got["excess"] == list(run.returns)


def test_the_spread_is_the_markets_own_for_the_month():
    _, _, _, m = _setup(_walks(60))
    cost = ms.spread_of(replace(m, spreads={"AAA": {"2010-02": 0.004}}), FREE)
    assert cost("AAA", datetime(2010, 2, 9, tzinfo=UTC)) == 0.004
    assert cost("AAA", datetime(2010, 3, 9, tzinfo=UTC)) == 0.0


def test_the_fills_label_has_the_venues_fee_and_the_spread_of_a_round_trip():
    _, _, _, m = _setup(_walks(60))
    m = replace(m, spreads={"AAA": {"2010-02": 0.004}})
    venue = replace(FREE, fee=lambda price, quantity, _maker: 0.009 * price * quantity)
    when = T0 + timedelta(days=40)
    assert ms.fills_of(m, venue)("AAA", when) == pytest.approx(0.004 + 2 * 0.009)
    assert ms.fills_of(m, FREE)("AAA", when) == pytest.approx(0.004)


def _results():
    """Numbers of one strategy: on/off and the sizings, the last of which never trades."""
    rng = random.Random(3)
    base = {"sharpe": 0.5, "before costs": 0.6, "a year": 0.05, "volatility": 0.1,
            "max drawdown": -0.2, "capital efficiency": 0.04, "gross": 0.5, "turnover": 2.0,
            "costs": 0.001,
            "start": "2011-01-03"}  # fmt: skip
    runs = {n: base | {"excess": [rng.gauss(0.001 * i, 0.01) for _ in range(300)]}
            for i, n in enumerate((ms.ON_OFF, ms.SIZED, *ms.RUNS))}  # fmt: skip
    runs["filter"] = runs[ms.ON_OFF]  # a filter that keeps every trade
    runs["epistemic"] = base | {"excess": [0.0] * 300, "sharpe": math.nan}
    pairs = [(_trade(k, net=rng.gauss(0, 1)), replace(SURE, p0=0.4 + 0.001 * k, p1=0.6))
             for k in range(50)]  # fmt: skip
    forecasts = dict.fromkeys(ms.LABELS, ms.probabilities(pairs))
    return {"a-strategy": {"trades": 400, "end": "2020-01-02", "runs": runs,
                           "forecasts": forecasts}}  # fmt: skip


def test_the_page_gives_every_run_and_keeps_the_hand_written_part():
    results = json.loads(json.dumps(_results()))  # as the kept numbers are read again
    text = ms.page(results, "2026-12-09", ms.HAND + "\n\nMine.\n")
    rows = [line for line in text.splitlines() if line.startswith("| `a-strategy` |")]
    assert len(rows) == 10 + 1 + 1  # the runs, the losses and the reliability
    assert text.count("| `a-strategy`, spread label |") == 2
    assert "| on/off | +0.50 | +0.60 | – | +5.0% |" in rows[0]
    assert "| filter | +0.50 | +0.60 | – | +5.0% |" in rows[2]
    assert rows[5].count("–") == 2  # no test and no DSR for a run that never trades
    assert ms.small(0.005) == "<0.01"
    assert "the 8 sized runs as trials" in text
    assert text.endswith("## What it shows\n\nMine.\n")
    assert ms.page(results, "2026-12-09", "").endswith("## What it shows\n")


def test_the_study_runs_strategies_that_are_registered():
    from open_familyoffice import units

    known = units.load().strategies
    assert all(a in known and b in known for a, b in ms.PAIRS.items())
