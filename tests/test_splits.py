"""Time-series splits (``evaluation/stats/splits.py``): no test period leaks into training."""

import math
import re

import pytest

from open_familyoffice.evaluation.stats.splits import (
    Split,
    blocks,
    cpcv,
    cpcv_paths,
    purged_kfold,
    walk_forward,
)


def _no_leak(split, n, purge, embargo):
    """No training index is in the test set, purged before a test block, or embargoed after."""
    test = set(split.test)
    for i in split.train:
        assert i not in test
        assert not any(i <= t <= i + purge for t in test), (i, "its label reaches the test set")
        assert not any(0 < i - t <= embargo for t in test), (i, "embargoed")
    assert set(split.train) | test | set(range(n)) == set(range(n))


def test_blocks_are_contiguous_and_near_equal():
    assert [list(b) for b in blocks(7, 3)] == [[0, 1, 2], [3, 4], [5, 6]]
    assert [list(b) for b in blocks(6, 3)] == [[0, 1], [2, 3], [4, 5]]
    assert [list(b) for b in blocks(3, 3)] == [[0], [1], [2]]
    assert [list(b) for b in blocks(5, 1)] == [[0, 1, 2, 3, 4]]


@pytest.mark.parametrize(("n", "parts", "message"), [
    (5, 0, "parts 0 is not a whole number of at least 1"),
    (2, 3, "3 parts of 2 observations: each part needs one"),
    (5, True, "parts True is not a whole number of at least 1"),
])  # fmt: skip
def test_blocks_refuse_bad_parts(n, parts, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        blocks(n, parts)


def test_purged_kfold_by_hand():
    splits = purged_kfold(6, 3, purge=1, embargo=1)
    assert splits == [
        Split((3, 4, 5), (0, 1)),  # fold [0, 1]: index 2 is embargoed
        Split((0, 5), (2, 3)),  # fold [2, 3]: 1 is purged, 4 embargoed
        Split((0, 1, 2), (4, 5)),  # fold [4, 5]: 3 is purged
    ]


def test_purged_kfold_without_purge_or_embargo_is_plain_kfold():
    splits = purged_kfold(6, 3, purge=0, embargo=0)
    assert [s.train for s in splits] == [(2, 3, 4, 5), (0, 1, 4, 5), (0, 1, 2, 3)]


@pytest.mark.parametrize(
    ("n", "k", "purge", "embargo"), [(100, 5, 3, 2), (37, 4, 0, 5), (20, 10, 2, 0)]
)
def test_purged_kfold_never_leaks_and_tests_every_index_once(n, k, purge, embargo):
    splits = purged_kfold(n, k, purge, embargo)
    assert sorted(i for s in splits for i in s.test) == list(range(n))
    for s in splits:
        _no_leak(s, n, purge, embargo)
        kept = set(range(n)) - set(s.test)
        lo, hi = min(s.test), max(s.test)
        dropped = set(range(max(0, lo - purge), lo)) | set(range(hi + 1, min(n, hi + 1 + embargo)))
        assert set(s.train) == kept - dropped  # only the purged and embargoed are dropped


def test_walk_forward_rolls_by_default():
    splits = walk_forward(7, train=3, test=2, purge=1)
    assert splits == [Split((0, 1), (3, 4)), Split((2, 3), (5, 6))]


def test_walk_forward_can_expand_and_step():
    splits = walk_forward(8, train=3, test=2, purge=0, step=1, expanding=True)
    assert [(s.train, s.test) for s in splits] == [
        ((0, 1, 2), (3, 4)),
        ((0, 1, 2, 3), (4, 5)),
        ((0, 1, 2, 3, 4), (5, 6)),
        ((0, 1, 2, 3, 4, 5), (6, 7)),
    ]
    rolling = walk_forward(8, train=3, test=2, purge=0, step=1)
    assert [s.train for s in rolling] == [(0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 4, 5)]


def test_walk_forward_leaves_out_a_test_window_that_would_pass_the_end():
    assert walk_forward(6, train=3, test=2, purge=0) == [Split((0, 1, 2), (3, 4))]
    assert walk_forward(4, train=3, test=2, purge=0) == []
    assert walk_forward(5, train=3, test=2, purge=0) == [Split((0, 1, 2), (3, 4))]


def test_walk_forward_tests_only_after_its_training():
    for s in walk_forward(50, train=10, test=5, purge=2, step=3):
        assert max(s.train) + 2 < min(s.test)  # the purge keeps a gap of 2
        _no_leak(s, 50, 2, 0)


@pytest.mark.parametrize(("kwargs", "message"), [
    ({"train": 0, "test": 2, "purge": 0}, "train 0 is not a whole number of at least 1"),
    ({"train": 3, "test": 0, "purge": 0}, "test 0 is not a whole number of at least 1"),
    ({"train": 3, "test": 2, "purge": -1}, "purge -1 is not a whole number of at least 0"),
    ({"train": 3, "test": 2, "purge": 0, "step": 0}, "step 0 is not a whole number of at least 1"),
    ({"train": 3, "test": 2, "purge": 3}, "purge 3 leaves no training data in a window of 3"),
])  # fmt: skip
def test_walk_forward_refuses_bad_settings(kwargs, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        walk_forward(20, **kwargs)


@pytest.mark.parametrize(("k", "purge", "embargo", "message"), [
    (1, 0, 0, "k 1 is not a whole number of at least 2"),
    (2, -1, 0, "purge -1 is not a whole number of at least 0"),
    (2, 0, -1, "embargo -1 is not a whole number of at least 0"),
    (2, 1.5, 0, "purge 1.5 is not a whole number of at least 0"),
])  # fmt: skip
def test_purged_kfold_refuses_bad_settings(k, purge, embargo, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        purged_kfold(10, k, purge, embargo)


def test_cpcv_by_hand():
    splits = cpcv(8, groups=4, test_groups=2, purge=1, embargo=1)
    assert len(splits) == math.comb(4, 2) == 6
    # Groups [0,1] [2,3] [4,5] [6,7]. The first split tests groups 0 and 1.
    assert splits[0] == Split((5, 6, 7), (0, 1, 2, 3))  # 4 is embargoed
    assert splits[1] == Split((7,), (0, 1, 4, 5))  # 2 embargoed, 3 purged, 6 embargoed
    assert splits[5] == Split((0, 1, 2), (4, 5, 6, 7))  # 3 is purged


def test_cpcv_never_leaks_and_counts_its_splits():
    n, groups, k, purge, embargo = 60, 6, 2, 2, 1
    splits = cpcv(n, groups, k, purge, embargo)
    assert len(splits) == math.comb(groups, k) == 15
    for s in splits:
        _no_leak(s, n, purge, embargo)
        assert len(s.test) == 2 * (n // groups)


@pytest.mark.parametrize(("groups", "k", "message"), [
    (1, 1, "groups 1 is not a whole number of at least 2"),
    (4, 0, "test_groups 0 is not between 1 and 3"),
    (4, 4, "test_groups 4 is not between 1 and 3"),
])  # fmt: skip
def test_cpcv_refuses_bad_settings(groups, k, message):
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        cpcv(20, groups, k, 0, 0)
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        cpcv_paths(groups, k)


@pytest.mark.parametrize(("bad", "message"), [
    ({"purge": -1}, "purge -1 is not a whole number of at least 0"),
    ({"embargo": -2}, "embargo -2 is not a whole number of at least 0"),
])  # fmt: skip
def test_cpcv_refuses_a_negative_purge_or_embargo(bad, message):
    settings = {"purge": 0, "embargo": 0, **bad}
    with pytest.raises(ValueError, match="^" + re.escape(message) + "$"):
        cpcv(20, 4, 2, **settings)


@pytest.mark.parametrize(("groups", "k"), [(4, 2), (6, 2), (6, 3), (8, 2), (5, 1)])
def test_cpcv_paths_number_k_over_n_times_n_choose_k(groups, k):
    paths = cpcv_paths(groups, k)
    assert len(paths) == k * math.comb(groups, k) // groups == math.comb(groups - 1, k - 1)
    tests = [set(s.test) for s in cpcv(groups * 3, groups, k, 0, 0)]
    parts = blocks(groups * 3, groups)
    for path in paths:
        assert len(path) == groups
        for g, s in enumerate(path):
            assert set(parts[g]) <= tests[s]  # the split that the path uses for g tests g
    # Each split's tested group is used by exactly one path.
    uses = sorted((s, g) for path in paths for g, s in enumerate(path))
    assert len(uses) == len(set(uses)) == len(tests) * k


def test_cpcv_paths_by_hand():
    assert cpcv_paths(4, 2) == [[0, 0, 1, 2], [1, 3, 3, 4], [2, 4, 5, 5]]
    assert cpcv_paths(3, 1) == [[0, 1, 2]]  # one test group: one path, like k-fold


@pytest.mark.parametrize("purge", [0, 1, 3])
def test_the_embargo_defaults_to_the_purge_the_rq4_rule(purge):
    assert purged_kfold(30, 5, purge) == purged_kfold(30, 5, purge, embargo=purge)
    assert cpcv(30, 6, 2, purge) == cpcv(30, 6, 2, purge, embargo=purge)


def test_an_explicit_embargo_still_overrides_the_default():
    assert purged_kfold(30, 5, 2, embargo=0) != purged_kfold(30, 5, 2)
    assert purged_kfold(30, 5, 2, embargo=0) == purged_kfold(30, 5, 2, 0)
    assert cpcv(30, 6, 2, 2, embargo=0) != cpcv(30, 6, 2, 2)


def test_a_default_embargo_drops_h_observations_after_each_test_fold():
    first = purged_kfold(20, 4, 2)[0]  # test 0..4, purge has nothing before it
    assert first.test == (0, 1, 2, 3, 4)
    assert first.train[:3] == (7, 8, 9)  # 5 and 6 are the embargo of h = 2


@pytest.mark.parametrize(("n", "k"), [(20, 4), (23, 5), (7, 7)])
def test_every_fold_is_one_contiguous_block(n, k):
    for split in purged_kfold(n, k, 1):
        assert split.test == tuple(range(split.test[0], split.test[-1] + 1))
