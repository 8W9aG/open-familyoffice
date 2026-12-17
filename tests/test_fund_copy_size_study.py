"""The study of position size, increases, cuts and amendments in the fund-copy paper (#3411)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fund_copy_measures as fm  # noqa: E402
import fund_copy_size_study as study  # noqa: E402

STAMPS = [float(i) for i in range(8)]


def test_sized_nets_each_filer_s_events_by_bar_and_kind():
    found = [
        (-1.0, 9, 1.0, 0.0, 0.1),  # before the first bar
        (1.0, 9, 1.0, 1.0, 0.2),  # an increase
        (1.0, 9, 1.0, 0.0, 0.3),  # an opened position: another kind, so its own event
        (1.5, 10, -1.0, 0.0, 0.4), (1.5, 10, 1.0, 0.0, 0.1),  # cancel: no event
        (2.0, 11, -1.0, 1.0, 0.5), (2.0, 11, -1.0, 1.0, 0.25),  # two cuts: one, of 0.75
        (3.0, 12, 1.0, 2.0, 0.05),  # an amendment
        (3.0, 13, -1.0, 2.0, 0.05),  # an amendment never closes: left out
        (9.0, 9, 1.0, 0.0, 0.1),  # after the last bar
    ]  # fmt: skip
    assert fm.sized(STAMPS, found) == [
        (1, 9, "opened", pytest.approx(0.3)), (1, 9, "increased", pytest.approx(0.2)),
        (2, 11, "cut", pytest.approx(0.75)), (3, 12, "amended", pytest.approx(0.05)),
    ]  # fmt: skip
    assert fm.sized([], found) == []


def test_paired_differences_the_months_with_both_groups():
    a = [{"month": "2020-01", "x": 0.03}, {"month": "2020-01", "x": 0.01},
         {"month": "2020-02", "x": 0.02}, {"month": "2020-03", "x": 0.05},
         {"month": "2020-04", "x": None}]  # fmt: skip
    b = [{"month": "2020-01", "x": 0.0}, {"month": "2020-02", "x": 0.01},
         {"month": "2020-04", "x": 0.0}]  # fmt: skip
    got = fm.paired(a, b, "x", lags=0)
    assert got["n"] == 2 and got["mean"] == pytest.approx(0.015)  # 0.02 and 0.01
    assert got["se"] == pytest.approx(0.0025 ** 0.5 / 10 / 2 ** 0.5)
    assert fm.paired(a, [], "x")["n"] == 0


def test_rows_sign_the_outcome_over_the_universe_and_experiments_group_by_kind():
    days = [f"2020-{m:02d}-{d:02d}" for m in (1, 2, 3, 4, 5, 6) for d in (1, 2, 3, 4, 5)]
    flat = [100.0] * len(days)
    rising = [100.0 + i for i in range(len(days))]
    closes_by = {"A": (days, rising), "B": (days, flat)}
    found = []
    for k, name in enumerate(fm.KINDS):  # one event of each kind in A each month, and B too
        for month in range(5):
            bar = month * 5 + k % 5
            found += [("A", bar, 9, name, 0.1 * (k + 1)), ("B", bar, 10, name, 0.05)]
    rows = study.rows_of(found, closes_by)
    first = rows[0]
    assert (first["kind"], first["t"], first["month"]) == ("opened", 0.1, "2020-01")
    index = study.cm.index_levels(closes_by)  # the equal-weighted universe, reset each day
    moved = index[days[5]] / index[days[0]] - 1
    assert 0 < moved < 0.05 and first["s5"] == pytest.approx(0.05 - moved)
    cut = next(r for r in rows if r["kind"] == "cut" and r["ticker"] == "A")
    assert cut["s5"] < 0  # A rose, and a cut is right when the stock then trails
    assert rows[-1]["s126"] is None
    out = study.experiments(rows)
    sample = out[0]
    assert sample["experiment"] == "sizes sample" and sample["events"] == 50
    assert sample["filers"] == 2 and sample["opened"] == 10 and sample["amended"] == 10
    kinds = {x["kind"]: x for x in out if x["experiment"] == "kind"}
    assert set(kinds) == set(fm.KINDS) and kinds["opened"]["s5"]["purchases"] == 10
    diffs = [(x["kind"], x["against"]) for x in out if x["experiment"] == "kind difference"]
    assert diffs == [("increased", "opened"), ("cut", "closed"), ("amended", "opened")]
    weight = out[-1]
    assert weight["experiment"] == "weight" and len(weight["quintiles"]) == 5
