"""The purge study's follow-up (#738): four splits, three leaks, and the lines it adds."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import purge_followup as pf  # noqa: E402


def test_the_features_are_three_trailing_means_and_a_deviation():
    r = np.arange(1.0, 301.0)
    x = pf.features(r, 63)
    assert x.shape == (300, 4)
    assert np.isnan(x[61, 2]) and x[62, 2] == pytest.approx(r[:63].mean())
    assert x[4, 0] == pytest.approx(r[:5].mean()) and x[20, 1] == pytest.approx(r[:21].mean())
    assert x[20, 3] == pytest.approx(r[:21].std())


def test_the_states_are_slow_with_unit_deviation():
    s = pf.states(np.random.default_rng(0), 20_000, 252)
    assert s.shape == (20_000, 2)
    assert abs(float(s.std()) - 1) < 0.25
    assert float(np.corrcoef(s[1:, 0], s[:-1, 0])[0, 1]) > 0.99


def test_the_four_splits_and_their_folds():
    folds = pf.splits(2520 - 63, 63)
    assert list(folds) == list(pf.SPLITS)
    assert len(folds["kfold5"]) == 5 and len(folds["kfold2"]) == 2 and len(folds["cpcv"]) == 15
    first = folds["walk"][0]
    assert first.train[0] == 0 and first.test[0] == 2 * pf.DAYS
    assert max(first.train) == 2 * pf.DAYS - 63 - 1  # purged by h before the test year
    assert all(max(s.train) < min(s.test) for s in folds["walk"])  # the past only


def test_blocks_average_the_scores_of_equal_pieces():
    rng = np.random.default_rng(1)
    pred, y = rng.standard_normal(1000), rng.standard_normal(1000)
    whole = pf.blocks(pred, y, 5000)  # one block: the whole score
    assert whole == pytest.approx(pf.rank_ic(pred, y))
    four = pf.blocks(pred, y, 250)
    pieces = [pf.rank_ic(pred[a : a + 250], y[a : a + 250]) for a in range(0, 1000, 250)]
    assert four == pytest.approx(np.mean(pieces))


def test_a_simulated_window_scores_each_split_and_the_forward_part():
    cell = pf.Cell("split", "monthly", 21, 252, 63)
    row = pf.simulated(cell, np.random.default_rng(2))
    for name in pf.SPLITS:
        assert {name, f"{name}:pooled", f"{name}:length", f"{name}:forward"} <= set(row)
        assert -1 <= row[name] <= 1
    assert row["walk:length"] == pf.DAYS and row["kfold2:length"] > row["kfold5:length"]


def test_the_summary_gives_three_leaks_with_intervals():
    base = {"forward": 0.0}
    for n in pf.SPLITS:
        base |= {n: 0.1, f"{n}:pooled": -0.1, f"{n}:forward": 0.05, f"{n}:length": 500}
    rows = [base | {"walk": 0.1 + i / 100} for i in range(3)]
    out = pf.summary(pf.Cell("split", "monthly", 21, 252, 63), rows)
    assert out["replicates"] == 3 and out["forward"] == 0.0 and out["state_life"] == 252
    five = out["kfold5"]
    assert (five["leak"], five["matched"], five["pooled"]) == (0.1, 0.05, -0.1)
    assert five["length"] == 500 and five["leak_ci"] == [0.1, 0.1]  # no spread, no width
    walk = out["walk"]
    assert walk["leak"] == pytest.approx(0.11) and walk["leak_ci"][0] < 0.11 < walk["leak_ci"][1]


def test_the_real_windows_start_every_five_years_after_a_year():
    span = 2 * pf.PART * pf.DAYS + pf.GAP * pf.DAYS + 21
    got = pf.starts(pf.DAYS + span + 6 * pf.DAYS, 21)
    assert got == [pf.DAYS, pf.DAYS + pf.STEP * pf.DAYS]


def test_the_cells_and_the_merge_keep_the_main_study():
    cells = pf.cells()
    assert len(cells) == 2 * len(pf.STATE_LIVES) * len(pf.LONGEST) + 2
    assert [c.experiment for c in cells[-2:]] == ["real", "real"]
    assert pf.seed(cells[0]) == pf.seed(pf.Cell(**cells[0].__dict__)) != pf.seed(cells[1])
    old = [{"experiment": "leak"}, {"experiment": "split", "old": 1}, {"experiment": "folds"}]
    assert pf.merge(old, [{"experiment": "real"}]) == [
        {"experiment": "leak"}, {"experiment": "folds"}, {"experiment": "real"}]  # fmt: skip
