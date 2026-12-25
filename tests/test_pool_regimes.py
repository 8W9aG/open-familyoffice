"""Market regimes, and strategies gated by them, in the climb over every kind (#3484)."""

# Reads data: registry/regimes.yaml

from __future__ import annotations

import json
import math
import random
from datetime import UTC, date, datetime, timedelta

import pytest
from click.testing import CliRunner

from open_familyoffice import cli, units
from open_familyoffice.pooling import climb_report, regimes
from open_familyoffice.pooling.climb_pool import achievable, calendar_of, climb, path, with_variants
from open_familyoffice.pooling.regimes import Points, Regime, holds, known_by
from open_familyoffice.pooling.sleeves import Sleeve
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source

DAYS = [(date(2000, 1, 1) + timedelta(days=k)).isoformat() for k in range(3000)]
RISK = 0.10 / math.sqrt(365.25)
DAY = 86400.0
VIX = Source("fred", "VIXCLS")


def _t(day):
    return datetime.fromisoformat(day).replace(tzinfo=UTC).timestamp()


def _points(values, start=0, lag=DAY):
    times = tuple(_t(DAYS[start + k]) for k in range(len(values)))
    return Points(times, tuple(t + lag for t in times), tuple(float(v) for v in values))


def _regime(test, window=3, level=0.0, rid="r"):
    return Regime(rid, VIX, test, window, level, "a reason")


# The regime set


def test_the_registry_fixes_four_regimes_on_two_series_each_with_a_reason():
    found = regimes.read()
    assert [r.id for r in found] == ["fear", "calm", "rates-rising", "rates-falling"]
    assert {r.source for r in found} == {VIX, Source("fred", "DGS10")}
    assert all(r.reason and r.test in regimes.TESTS for r in found)
    assert found[0].reason.startswith("Equity fear is high: VIX is more than one")
    assert (found[0].window, found[0].level, found[2].window) == (252, 1.0, 63)


@pytest.mark.parametrize("test,window", [("above", 3), ("zscore-above", 1)])
def test_a_regime_with_an_unknown_test_or_a_short_window_is_refused(tmp_path, test, window):
    path = tmp_path / "regimes.yaml"
    path.write_text(f"regimes:\n  - {{id: x, series: {{dataset: fred, symbol: V}}, "
                    f"test: {test}, window: {window}, level: 0, reason: r}}\n")  # fmt: skip
    with pytest.raises(ValueError) as error:
        regimes.read(path)
    assert str(error.value) == (
        "regime 'x': test is one of zscore-above, zscore-at-most, change-above, change-at-most, "
        "and the window is 2 or more")  # fmt: skip


def test_a_window_of_two_values_is_the_shortest(tmp_path):
    path = tmp_path / "regimes.yaml"
    path.write_text("regimes:\n  - {id: r, series: {dataset: fred, symbol: VIXCLS}, "
                    "test: zscore-above, window: 2, level: 0, reason: r}\n")  # fmt: skip
    (found,) = regimes.read(path)
    assert found.window == 2


def test_points_read_the_known_time_and_skip_a_bar_with_no_value():
    bars = [Bar("2000-01-01T00:00:00+00:00", {"value": 1.0, "known": 5.0}),
            Bar("2000-01-02T00:00:00", {"value": 2.0}),
            Bar("2000-01-03", {"other": 3.0})]  # fmt: skip
    p = regimes.points(bars)
    assert p.values == (1.0, 2.0) and p.known == (5.0, _t("2000-01-02") + DAY)
    assert p.times == (_t("2000-01-01"), _t("2000-01-02"))


# Labels


def test_known_by_reads_only_values_known_at_the_cutoff():
    p = _points([1, 2, 3, 4])
    assert known_by(p, _t(DAYS[3]), 9) == [1.0, 2.0, 3.0]  # day 3's value is known on day 4
    assert known_by(p, _t(DAYS[4]), 2) == [3.0, 4.0]
    assert known_by(p, _t(DAYS[0]), 2) == []
    late = Points(p.times, (p.known[0], p.known[1] + 10 * DAY, *p.known[2:]), p.values)
    assert known_by(late, _t(DAYS[4]), 9) == [1.0, 3.0, 4.0]  # a late release is skipped


def test_a_z_score_regime_compares_the_last_value_with_its_window():
    p = _points([1, 1, 1, 5, 1, 1])
    at = _t(DAYS[4])  # the last value known is the 5
    z = (5 - 7 / 3) / math.sqrt(sum((x - 7 / 3) ** 2 for x in (1, 1, 5)) / 3)
    assert holds(_regime("zscore-above", 3, z - 0.01), p, at)
    assert not holds(_regime("zscore-above", 3, z), p, at)
    assert holds(_regime("zscore-at-most", 3, z), p, at)
    assert not holds(_regime("zscore-at-most", 3, z - 0.01), p, at)
    assert not holds(_regime("zscore-at-most", 3, 9.0), p, _t(DAYS[3]))  # no spread: no label
    assert not holds(_regime("zscore-at-most", 9, 9.0), p, at)  # too few values
    small = _points([0.1, 0.1, 0.1, 0.5])  # a spread far below 1 still gives a label
    assert holds(_regime("zscore-above", 3, 1.0), small, at)


def test_a_change_regime_compares_the_last_value_with_the_one_a_window_before():
    p = _points([1, 2, 4])
    at = _t(DAYS[3])
    assert holds(_regime("change-above", 2, 2.9), p, at)
    assert not holds(_regime("change-above", 2, 3.0), p, at)
    assert holds(_regime("change-at-most", 2, 3.0), p, at)
    assert not holds(_regime("change-at-most", 2, 2.9), p, at)
    assert not holds(_regime("change-at-most", 3, 9.0), p, at)  # too few values
    assert holds(_regime("change-above", 1, 1.9), p, at)  # 4 less 2, not 4 less 1
    assert not holds(_regime("change-above", 1, 2.0), p, at)


def test_a_label_reads_nothing_known_after_its_period_starts():
    rng = random.Random(0)
    values = [rng.gauss(20, 5) for _ in range(400)]
    sleeve = Sleeve(tuple(DAYS[300:400]), (0.01,) * 100, (1.0,) * 100, "candidate")
    regime = _regime("zscore-above", 252, 0.5)
    before = regimes.variants({"s": sleeve}, [regime], {VIX: _points(values)})["s@r"]
    moved = values[:350] + [x * 10 for x in values[350:]]  # every value from day 350 changes
    after = regimes.variants({"s": sleeve}, [regime], {VIX: _points(moved)})["s@r"]
    # Period k ends on day 300 + k and starts on day 299 + k, which knows values up to day
    # 298 + k. So the periods that end by day 350 keep their labels.
    assert before.exposures[:51] == after.exposures[:51]
    assert before.exposures[51:] != after.exposures[51:]


def test_each_period_starts_the_day_before_it_ends_or_at_the_end_before_it():
    sleeve = Sleeve(("2000-01-05", "2000-01-09", "2000-01-10"), (0.0,) * 3, (1.0,) * 3, "x")
    assert regimes.starts(sleeve) == [_t("2000-01-04"), _t("2000-01-05"), _t("2000-01-09")]


# Gated variants


def test_a_gated_sleeve_holds_and_earns_nothing_outside_its_regime():
    sleeve = Sleeve(("a", "b", "c"), (0.1, 0.2, 0.3), (1.0, 0.5, 2.0), "candidate")
    gated = regimes.gated(sleeve, [True, False, True])
    assert gated == Sleeve(("a", "b", "c"), (0.1, 0.0, 0.3), (1.0, 0.0, 2.0), "candidate")
    with pytest.raises(ValueError):
        regimes.gated(sleeve, [True, False])  # one label a period


def test_variants_gate_each_sleeve_by_each_regime_and_drop_one_never_in_it():
    sleeve = Sleeve(tuple(DAYS[5:9]), (0.1,) * 4, (1.0,) * 4, "candidate")
    rising = _points([1, 2, 3, 4, 5, 6, 7, 8])
    found = regimes.variants({"s": sleeve, "t": sleeve},
                             [_regime("change-above", 1, 0.0, "up"),
                              _regime("change-at-most", 1, -9.0, "never")],
                             {VIX: rising})  # fmt: skip
    assert sorted(found) == ["s@up", "t@up"]
    assert found["s@up"].exposures == (1.0,) * 4
    assert regimes.parent("s@up") == "s" and regimes.parent("s") == "s"


# The climb


def _sleeve(mu, sd, seed):
    rng = random.Random(seed)
    return Sleeve(tuple(DAYS), tuple(rng.gauss(mu, sd) for _ in DAYS), (1.0,) * len(DAYS), "c")


def _world():
    """A strategy that earns only in the even half of the days, and a steady one."""
    rng = random.Random(9)
    half = [k % 200 < 100 for k in range(len(DAYS))]
    split = tuple(rng.gauss(0.003 if h else -0.003, 0.01) for h in half)
    world = {"split": Sleeve(tuple(DAYS), split, (1.0,) * len(DAYS), "c"),
             "steady": _sleeve(0.0006, 0.01, 1)}  # fmt: skip
    gated = {"split@in": regimes.gated(world["split"], half),
             "steady@in": regimes.gated(world["steady"], half),
             "gone@in": _sleeve(0.01, 0.01, 2)}  # fmt: skip
    return world, gated


def test_a_variant_keeps_its_strategy_s_size_and_needs_its_strategy():
    world, gated = _world()
    cal = with_variants(calendar_of(world, DAYS, RISK), gated)
    assert "gone@in" not in cal.sleeves
    assert cal.sizes["split@in"] == cal.sizes["split"]
    assert cal.exposures["split@in"][1] == cal.sizes["split"]
    assert cal.excess["split@in"][150] == 0.0 and cal.exposures["split@in"][150] == 0.0
    assert cal.sizes["split"] != 1.0  # so the next line tells the size from its inverse
    assert cal.excess["split@in"][1] == cal.excess["split"][1] != 0.0


def test_the_climb_takes_the_gated_variant_and_one_variant_a_strategy():
    world, gated = _world()
    cal = with_variants(calendar_of(world, DAYS, RISK), gated)
    steps = climb(cal, RISK, 1.0, reps=40)
    chosen = [s.chosen for s in steps if s.chosen]
    assert chosen[0] == "split@in"
    assert len({regimes.parent(c) for c in chosen}) == len(chosen)
    assert all("split" not in s.scores for s in steps[1:])
    held = climb(cal, RISK, 1.0, start=["split@in"], reps=20)
    assert all(regimes.parent(c) != "split" for s in held for c in s.scores)


def test_the_report_counts_the_variants_and_labels_a_gated_member():
    world, gated = _world()
    lines = []
    report = climb_report.run("p", world, DAYS, 0.10, (1.0,), 30, 0, lines.append, gated)
    assert report["candidates"] == 4
    assert report["climbs"][0]["labels"]["split@in"] == "c"
    assert any("step 0: split@in (c)" in line for line in lines)
    year = calendar_of(world, DAYS, RISK).per_year
    said = [line for line in lines if "5% quantile" in line]
    joined = [s for s in report["_steps"][1.0] if s.chosen]
    assert said == [
        f"cap 1: step {k}: {s.chosen} (c) +{s.scores[s.chosen].value * year:.4%} a year, "
        f"5% quantile {s.low[s.chosen] * year:+.4%}" for k, s in enumerate(joined)]  # fmt: skip
    assert joined[0].low["split@in"] > 0
    cal = with_variants(calendar_of(world, DAYS, RISK), gated)
    assert report["_steps"][1.0] == climb(cal, RISK, 1.0, reps=30)  # with the draws asked for


def test_a_climb_makes_200_draws_unless_told_otherwise():
    world, _ = _world()
    cal = calendar_of(world, DAYS, RISK)
    assert climb(cal, RISK, 1.0) == climb(cal, RISK, 1.0, reps=200)


def test_a_climb_from_a_start_scores_each_candidate_against_that_start():
    world, gated = _world()
    cal = with_variants(calendar_of(world, DAYS, RISK), gated)
    (first, *_) = climb(cal, RISK, 1.0, start=["split@in"], reps=5)
    for s, found in first.scores.items():
        a, b = (float(achievable(*path(cal, pool, 1.0), RISK, 1.0))
                for pool in (["split@in", s], ["split@in"]))  # fmt: skip
        assert found.value == pytest.approx(a - b)


def test_a_time_with_a_zone_keeps_it_and_one_with_none_is_in_utc():
    assert regimes._epoch("2026-01-01T10:00:00+10:00") == _t("2026-01-01")
    assert regimes._epoch("2026-01-01") == _t("2026-01-01")


def test_the_command_gates_by_the_regimes_from_the_shared_cache(tmp_path, monkeypatch):
    world, _ = _world()
    for sid, s in world.items():
        rows = [[f"{d}T00:00:00+00:00", x, 0.0] for d, x in zip(s.days, s.excess, strict=True)]
        (tmp_path / f"{sid}.json").write_text(json.dumps(
            {"verdict": "c", "series": rows, "exposures": list(s.exposures)}))  # fmt: skip
    rng = random.Random(3)
    folder = tmp_path / "cache" / "shared" / "observations" / "fred"
    folder.mkdir(parents=True)
    for symbol in ("VIXCLS", "DGS10"):
        (folder / f"{symbol}.jsonl").write_text("".join(json.dumps(
            {"seen_at": "2026-12-18T00:00:00+00:00", "time": f"{d}T00:00:00+00:00",
             "values": {"value": rng.gauss(20, 5)}}) + "\n" for d in DAYS))  # fmt: skip
    reg = type("R", (), {"strategies": dict.fromkeys(world)})()
    monkeypatch.setattr(units, "load", lambda *_a: reg)
    monkeypatch.setattr("open_familyoffice.backtests.BACKTESTS", tmp_path)
    monkeypatch.setattr("open_familyoffice.store.pullcache.CACHE", tmp_path / "cache")
    args = ["climb-pool", "p", "--cap", "1", "--reps", "20", "--since", DAYS[0]]
    result = CliRunner().invoke(cli.main, args)
    assert result.exit_code == 0, result.output
    assert "8 gated variants over 4 regimes: fear, calm, rates-rising, rates-falling" in (
        result.output)  # fmt: skip
    assert "climbing over 10 strategies" in result.output
    plain = CliRunner().invoke(cli.main, [*args, "--no-regimes"])
    assert "gated variants" not in plain.output and "climbing over 2 strategies" in plain.output
