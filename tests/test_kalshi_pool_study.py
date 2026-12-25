"""Tests of the study of the paper on ``kalshi-daily-fade-maker-yield-pool`` (#4021)."""

# Reads data: backtests/portfolios

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import kalshi_pool_measures as km  # noqa: E402
import kalshi_pool_study as ks  # noqa: E402

from open_familyoffice.evaluation.harness import CAPITAL  # noqa: E402
from open_familyoffice.evaluation.stats.metrics import psr  # noqa: E402

RNG = np.random.default_rng(1)


def test_the_capital_is_the_harness_s():
    assert ks.CAPITAL == CAPITAL


def test_as_seen_leaves_out_later_lines(tmp_path):
    early, late = ({"seen_at": f"2026-12-{d}T00:00:00+00:00"} for d in ("09", "11"))
    source = tmp_path / "in"
    source.mkdir()
    (source / "a.jsonl").write_text(json.dumps(early) + "\n" + json.dumps(late) + "\n")
    (source / "b.jsonl").write_text(json.dumps(late) + "\n")
    assert ks.as_seen(source, tmp_path / "out", "2026-12-10") == 1
    assert [p.name for p in (tmp_path / "out").iterdir()] == ["a.jsonl"]
    assert json.loads((tmp_path / "out" / "a.jsonl").read_text()) == early


def test_ratio():
    x = np.array([0.01, 0.03])
    assert ks.ratio(x) == pytest.approx(0.02 / x.std(ddof=1) * 365.25**0.5)
    assert ks.ratio(np.zeros(3)) == 0.0


def test_summary_measures_the_fall_from_the_start():
    got = ks.summary(np.array([-0.1, 0.05, 0.02]), np.zeros(3))
    assert got["drawdown"] == pytest.approx(0.1)
    assert got["a_year"] == pytest.approx((0.9 * 1.05 * 1.02) ** (365.25 / 3) - 1)


def test_gap_is_zero_for_the_same_book_and_repeats():
    x, y = RNG.normal(0.001, 0.01, (2, 200))
    assert ks.gap(x, x) == {"diff": 0.0, "low": 0.0, "high": 0.0, "p_studentised": 1.0}
    got = ks.gap(x, y)
    assert got == ks.gap(x, y)
    assert got["low"] < got["diff"] < got["high"]


def test_on_calendar_holds_cash_outside_the_run():
    run = SimpleNamespace(times=["b", "c"], returns=[0.03, 0.01], bills=[0.01, 0.01])
    assert ks.on_calendar(run, ["a", "b", "c", "d"]) == pytest.approx([0, 0.02, 0, 0])


def test_book_rows_give_the_same_ratio_to_both_rules_of_capital():
    days = [f"{y}-{m:02d}-{d:02d}" for y in range(2022, 2027) for m in range(1, 13)
            for d in (1, 15)]  # fmt: skip
    new = {s: RNG.normal(0.001, 0.01, len(days)) for s in ks.MEMBERS}
    old = {s: RNG.normal(0.0, 0.01, len(days)) for s in ks.OLD}
    rows = ks.book_rows(new, old, np.zeros(len(days)), days)
    spans = {r["span"]: r for r in rows if r["kind"] == "span"}
    assert spans["to 2025"]["days"] + spans["2026"]["days"] == spans["full"]["days"] == 120
    capital = {r["members"]: r for r in rows if r["kind"] == "capital"}
    for row in capital.values():  # a third of every position is only a third of the size
        assert row["thirds"]["sharpe"] == pytest.approx(row["shared"]["sharpe"])
        assert row["thirds"]["volatility"] == pytest.approx(row["shared"]["volatility"] / 3)
    shares = next(r for r in rows if r["kind"] == "correlation")
    assert sum(shares["risk"]) == pytest.approx(1) == pytest.approx(sum(shares["return"]))
    assert sum(r["kind"] == "versus" for r in rows) == 6


def stake(member, market, points, release):
    """A settled position."""
    return km.Stake(member, market, "yes", "2026-01-01", release, 1.0, points, points > 0)


def test_release_rows_add_up():
    rows = [stake(m, f"KX{s}-{k}", p, f"2026-0{k}-10")
            for m in ks.MEMBERS for s in ("PAYROLLS", "CPI", "FED", "GDP")
            for k, p in ((1, 1.0), (2, -0.5))]  # fmt: skip
    got = ks.release_rows(rows)
    total = sum(r["total"] for r in got if r["kind"] == "release")
    assert total == pytest.approx(6.0)
    assert sum(r["total"] for r in got if r["kind"] == "series") == pytest.approx(total)
    pool, *own = (r for r in got if r["kind"] == "evidence")
    assert (pool["book"], pool["releases"]) == ("pool", 8)
    assert sum(r["total"] for r in own) == pytest.approx(total)


def test_cost_rows_charge_the_takers_or_every_member():
    days = ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04"]
    pool = np.array([0.01, 0.02, -0.01, 0.03])
    rows = [stake(ks.MAKER, "KXCPI-1", 1.0, "2026-01-03")]
    got = {(r["who"], r["cents"]): r["sharpe"] for r in ks.cost_rows(pool, 0 * pool, days, rows)}
    assert len(got) == 2 * len(ks.CENTS)
    assert got["takers", 5.0] == got["takers", 0.0] == got["all", 0.0]
    assert got["all", 5.0] < got["all", 1.0] < got["all", 0.0]


def test_trial_rows_fall_with_the_count():
    pool = RNG.normal(0.001, 0.01, 500)
    rows = ks.trial_rows(pool, ks.LINE)
    assert [r["trials"] for r in rows] == list(ks.TRIALS)
    assert rows[0]["dsr"] == pytest.approx(psr(pool.tolist()))
    values = [r["dsr"] for r in rows]
    assert values == sorted(values, reverse=True)
    assert values[-1] < values[0]


def test_length_row_by_ratio_and_by_release():
    pool = RNG.normal(0.001, 0.01, 731)
    points = [3.0, 1.0, -1.0, 1.0]
    got = ks.length_row(pool, points)
    assert got["years"] == pytest.approx(6.18 / ks.ratio(pool) ** 2)
    assert got["years_half"] == pytest.approx(4 * got["years"])
    # The mean is 1 and the variance 8/3, so the test needs 6.18 x 8/3 releases.
    assert got["releases"] == pytest.approx(6.18 * 8 / 3)
    assert got["release_years"] == pytest.approx(got["releases"] / (4 / (731 / 365.25)))


def test_peak_adds_the_requests_of_one_day():
    first = SimpleNamespace(times=["a", "b"], exposures=[0.1, 0.2])
    second = SimpleNamespace(times=["b", "c"], exposures=[0.3, 0.4])
    assert ks.peak([first, second]) == pytest.approx(0.5)
