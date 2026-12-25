"""The pools and the gap split of the commodity, trend and relegation paper (#3766)."""

# Reads data: papers/futures-monthly-commodity-trend-relegation-pool, units

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import relegation_pool_study as study  # noqa: E402
from relegation_pool import BETS, INDEX, MEMBERS, TREND, UNIT, Book, kept  # noqa: E402

DAYS = 500  # past the warm-up of 365 days


@pytest.fixture(scope="module")
def book():
    start = datetime(2020, 1, 1, tzinfo=UTC)
    times = [(start + timedelta(days=d)).isoformat() for d in range(DAYS)]
    rng = np.random.default_rng(0)
    runs = {
        s: SimpleNamespace(times=times, returns=list(rng.normal(0.001, 0.01, DAYS)),
                           exposures=[0.05] * DAYS, bills=None)
        for s in MEMBERS
    }  # fmt: skip
    return Book(runs, [])


@pytest.fixture(scope="module")
def rows():
    text = (ROOT / "papers" / UNIT / "results.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def test_a_pool_under_its_budget_is_the_sum_of_its_members(book):
    whole, pair = book.pool(), book.pool((INDEX, BETS))
    assert whole.scaled == 0
    assert whole.returns == pytest.approx(sum(whole.parts.values()))
    assert set(pair.parts) == {INDEX, BETS}
    for s in pair.parts:  # leaving a member out doesn't change the others
        assert pair.parts[s] == pytest.approx(whole.parts[s])
        assert not whole.sizes[s][:365].any() and whole.sizes[s][-1] > 0


def test_a_daily_frame_sums_the_parts_to_the_pool(book):
    days, ser = study.frame_of(book, {study.POOL: book.pool()}, "daily")
    assert len(days) == DAYS
    parts = sum(ser[f"part {s}"] for s in MEMBERS)
    assert ser[study.POOL] - ser["bills"] == pytest.approx(parts)


def test_a_check_refuses_another_calendar_and_a_far_return(book):
    returns = book.pool().returns
    rec = {"series": [[t, r, 0.0] for t, r in zip(book.times, returns, strict=True)]}
    assert study.check(book, returns, rec)["largest_gap"] == 0
    with pytest.raises(SystemExit, match="from the record"):
        study.check(book, returns + 1e-3, rec)
    with pytest.raises(SystemExit, match="same periods"):
        study.check(book, returns, {"series": rec["series"][1:]})


def test_kept_makes_a_result_once(tmp_path):
    made = []
    for _ in range(2):
        assert kept(tmp_path / "a" / "x.pkl", lambda: made.append(1) or {"a": 1}) == {"a": 1}
    assert len(made) == 1


def test_the_recorded_replay_and_gap_agree_with_the_record(rows):
    by = {r["kind"]: r for r in rows}
    assert by["replay"]["largest_gap"] <= study.NEAR and len(by["replay"]["off"]) == 2
    gaps = [r for r in rows if r["kind"] == "gap"]
    spans = {r["span"]: r for r in rows if r["kind"] == "span" and r["freq"] == "daily"}
    for r in gaps:
        assert sum(r["parts"].values()) == pytest.approx(r["result"] - r["expected"])
        assert r["result"] == pytest.approx(spans[r["span"]]["series"]["pool"]["sharpe"], abs=5e-3)


def test_the_recorded_fall_adds_up_and_the_overlap_starts_from_the_pool(rows):
    change = next(r for r in rows if r["kind"] == "fall")["change"]
    assert sum(change[s]["excess"] for s in MEMBERS) == pytest.approx(
        change[study.POOL]["excess"], abs=2e-4
    )
    whole = next(r for r in rows if r["kind"] == "overlap" and r["span"] == "full")
    assert not whole["index_without"] and not whole["trend_without"] and "boot" not in whole
    pair = whole["corr"][MEMBERS.index(INDEX)][MEMBERS.index(TREND)]
    assert pair == pytest.approx(0.49, abs=0.01)


def test_a_live_ratio_starts_at_the_members_first_return():
    days = [f"2020-01-{d:02d}" for d in range(1, 31)]
    x = np.where(np.arange(30) < 10, 0.0, np.resize([0.02, -0.01], 30))
    rows = study.live_ratios((days, {f"part {s}": x for s in MEMBERS}))
    assert {r["first"] for r in rows} == {"2020-01-11"}
    own = x[10:]
    assert rows[0]["sharpe"] == pytest.approx(own.mean() / own.std(ddof=1) * 365.25**0.5)
