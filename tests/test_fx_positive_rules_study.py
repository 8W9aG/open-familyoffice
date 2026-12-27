"""Tests of the study behind the paper on the weekly currency portfolio (#4242)."""

# Reads data: backtests, papers/fx-weekly-positive-rules-gold-value-invvol, units

from __future__ import annotations

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import fx_positive_rules_hindsight as fh  # noqa: E402
import fx_positive_rules_lab as fx  # noqa: E402
import fx_positive_rules_measures as fm  # noqa: E402
import fx_positive_rules_study as study  # noqa: E402

from open_familyoffice import units  # noqa: E402

DAYS = 900


def _times(first: str = "2005-01-01", days: int = DAYS) -> list[str]:
    """Days in a row, as a run gives them.

    Args:
        first: The first day.
        days: Their number.
    """
    start = date.fromisoformat(first)
    return [f"{start + timedelta(days=d)}T00:00:00+00:00" for d in range(days)]


def _found(means: dict[str, float]) -> dict:
    """Made-up runs of every member alone.

    Args:
        means: The mean of a day's return over bills, by member. Any other member has 0.
    """
    out = {}
    for seed, member in enumerate(fx.POOL):
        noise = np.random.default_rng(seed).normal(0, 0.01, DAYS)
        noise -= noise.mean()
        returns = (1e-4 + noise + means.get(member, 0.0)).tolist()
        out["alone", member] = {"times": _times(), "bills": [1e-4] * DAYS, "returns": returns}
    return out


@pytest.fixture(scope="module")
def rows() -> list[dict]:
    """The committed results."""
    text = (ROOT / "papers" / fx.UNIT / "results.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def _one(rows: list[dict], **keys: object) -> dict:
    """The one row with the given values.

    Args:
        rows: The rows.
        keys: The values.
    """
    [row] = [r for r in rows if keys.items() <= r.items()]
    return row


def test_the_families_are_every_weekly_currency_family_in_the_order_of_their_records():
    strategies = units.load().strategies
    ratios = [fx.record(m, strategy=True)["strategy, net"]["sharpe"] for m in fx.FAMILIES]
    assert ratios == sorted(ratios, reverse=True)
    assert ratios[fx.RULE - 1] > 0 > ratios[fx.RULE]  # the rule takes four families, not three
    roots = [strategies[m].family or m for m in fx.FAMILIES]
    assert len(set(roots)) == len(roots) == 10
    assert all(strategies[m].horizon == "weekly" for m in fx.FAMILIES)


def test_the_top_three_book_is_the_registered_portfolio():
    assert fx.book("top 3") == units.load().portfolios[fx.UNIT]
    assert fx.book("equal").weighting is None and fx.book("equal").window is None


def test_the_books_leave_out_or_add_one_member():
    books = fx.books()
    own = set(books["top 3"][0])
    assert set(books[f"with {fx.FIFTH}"][0]) == set(books["top 4"][0]) == own | {fx.FIFTH}
    assert all(set(books[f"without {m}"][0]) == own - {m} for m in own)
    assert len(books["top 10"][0]) == 11 and books["top 0"][0] == (fx.VALUE,)


def test_a_basket_holds_every_ticker_of_a_books_members_once():
    got = fx.tickers(units.load(), "top 1")
    assert got == ["EURUSD", "GLD"]


def test_a_replay_refuses_other_days_and_a_far_return():
    rec = {"series": [["a", 0.1, 0.0], ["b", 0.2, 0.0]]}
    assert fx.matches(["a", "b"], [0.1, 0.2], rec) == 0
    with pytest.raises(SystemExit, match="a day differs"):
        fx.matches(["a", "b"], [0.1, 0.21], rec)
    with pytest.raises(SystemExit, match="days differ"):
        fx.matches(["a"], [0.1], rec)


def test_the_replay_refuses_another_verdict_or_p_value():
    committed = {"series": [["2020-01-01", 0.1, 0.0]], "verdict": "paper trade", "run": "r",
                 "periods": 1, "start": "2020-01-01", "end": "2020-01-01", "factors": {},
                 "checks": [{"name": "excess after costs", "reason": "p 0.0476"}]}  # fmt: skip
    run = {"times": ["2020-01-01"], "returns": [0.1]}
    own = {"run": run, "judged": {"verdict": "paper trade", "p": 0.0476}}
    assert study.replayed({("book", "top 3"): own}, committed)["largest_gap"] == 0
    for wrong in ({"verdict": "candidate"}, {"p": 0.05}):
        bad = own | {"judged": own["judged"] | wrong}
        with pytest.raises(SystemExit, match="verdict differs"):
            study.replayed({("book", "top 3"): bad}, committed)


def test_the_kept_data_has_no_stock_factor():
    lines = {units.Source("french-library", "ff3.HML"): [1], units.Source("fred", "DTB3"): [2]}
    assert list(fx.traded(lines).values()) == [[2]]


def test_a_size_reads_only_past_days_in_the_market():
    x = np.random.default_rng(0).normal(0, 0.01, 60)
    x[30:35] = 0.0  # five days in bills
    size = fm.sizes(x[:, None])[:, 0]
    assert not size[: fm.FIRST_DAYS].any() and not size[30:35].any()
    past = np.delete(x[:40], range(30, 35))
    assert size[40] == pytest.approx(1 / past.std())
    later = x.copy()
    later[41:] *= 9
    assert fm.sizes(later[:, None])[40, 0] == size[40]


def test_a_mix_weighs_its_members_by_size_and_is_flat_when_all_hold_bills():
    excess = np.array([[0.02, -0.01, 0.5], [0.0, 0.0, 0.5]])
    size = np.array([[1.0, 3.0, 1.0], [0.0, 0.0, 1.0]])
    got = fm.mixed(excess, size, np.array([1.0, 1.0, 0.0]))
    assert got.tolist() == pytest.approx([(0.02 - 0.03) / 4, 0.0])


def test_a_ratio_of_a_flat_series_is_zero():
    assert fm.ratio(np.zeros(5), 252) == 0
    x = np.array([0.01, 0.03])
    assert fm.ratio(x, 252) == pytest.approx(0.02 / x.std(ddof=1) * math.sqrt(252))


def test_a_cut_keeps_its_span_and_compounds_its_months():
    run = {"times": _times("2005-05-10", 60), "returns": [0.01] * 60, "bills": [0.0] * 60}
    returns, _, ppy = fm.cut(run, "late")
    assert len(returns) == 53 and ppy == pytest.approx(365.25)
    monthly, _, year = fm.cut(run, "late", "monthly")
    assert year == 12 and monthly[0] == pytest.approx(1.01**15 - 1)


def test_the_subsets_count_every_set_and_rank_the_chosen_one():
    got = fh.subset_rows(_found({fx.FAMILIES[0]: 0.002}))
    assert [r["count"] for r in got] == [math.comb(10, k) for k in range(11)]
    assert got[1]["above"] == 0 and got[1]["chosen"] == got[1]["best"]
    assert got[10]["low"] == got[10]["high"] == got[10]["chosen"]


def test_choosing_from_noise_earns_more_than_not_choosing():
    choice, fixed = fh.null_rows(_found({m: 0.0002 for m in fx.FAMILIES[:4]}), draws=120)
    assert choice["mean"] > fixed["mean"] + 0.2 and abs(fixed["mean"]) < 0.3
    assert 3 < choice["families"] < 7
    assert sum(choice["share"]) == pytest.approx(1)
    assert choice["portfolio's p"] >= fixed["portfolio's p"]


def test_a_tail_counts_the_draws_at_or_above():
    assert fh.tail(np.array([0.1, 0.2, 0.3]), 0.2) == pytest.approx(3 / 4)


def test_the_yearly_choice_reads_only_the_years_before():
    times = _times("2004-01-01", 1100)
    excess = np.full((1100, len(fx.POOL)), -0.001)
    excess[:, 0] = 0.001
    excess[:, 1] = 0.001
    excess[:300, 1] = 0.0  # too few days in the market by the end of the first year
    got = fx.yearly(times, excess)
    first, second, third = 0, 366, 731  # the first day of each year
    assert got[first].tolist() == got[second - 1].tolist() and not got[first, :-1].any()
    assert got[second, :-1].tolist() == [1.0] + [0.0] * 9
    assert got[third, :2].tolist() == [1.0, 1.0] and got[third, 2:-1].sum() == 0
    changed = excess.copy()
    changed[second:, 0] = -1.0
    assert fx.yearly(times, changed)[second].tolist() == got[second].tolist()


def test_the_wide_count_has_every_trial_of_the_candidates_families(rows):
    got = fm.searched(units.load().strategies)
    families = got["their families"]
    assert set(fx.POOL) < set(families) and "fx-majors-tsmom-band" in families
    counts = {r["counted"]: r for r in rows if r["kind"] == "trials"}
    # The paper's rows are frozen, and a later revision can add a trial to a family.
    assert len(counts) == 4
    assert len(fx.POOL) + 1 < counts["their families"]["trials"] <= len(families) + 1
    assert all(r["dsr"] < counts["the record's"]["dsr"] for r in list(counts.values())[1:])


def test_the_recorded_run_and_the_studys_row_agree(rows):
    committed = fx.record()
    book, span = _one(rows, kind="book", book="top 3"), {"span": "full", "freq": "daily"}
    assert book["verdict"] == "paper trade"
    assert committed["verdict"] == "candidate"
    checks = {c["name"]: c["passed"] for c in committed["checks"]}
    assert not checks["member selection"]
    for name, passed in book["checks"].items():
        assert checks[name] == passed
    # The study ran before the pairs paid a spread from 2010-09 to 2023-12 (#1358). That cost
    # lowers the record's DSR from 0.99875 to 0.99859. The paper's addendum gives both.
    assert book["dsr"] == pytest.approx(committed["metrics"]["dsr"], abs=2e-4)
    assert _one(rows, kind="span", book="top 3", **span)["max_drawdown"] == pytest.approx(
        committed["strategy, net"]["max drawdown"], abs=1e-4
    )


def test_the_rule_as_written_is_a_candidate(rows):
    book = _one(rows, kind="book", book="top 4")
    assert book["verdict"] == "candidate" and not book["checks"]["excess after costs and tax"]


def test_each_length_is_the_planning_formula(rows):
    for r in (r for r in rows if r["kind"] == "length" and r["years"]):
        assert r["years"] == pytest.approx(fm.PAPER_TRADE_CONST / r["ratio"] ** 2)
