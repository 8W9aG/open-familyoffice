"""Time-series splits that never let the test period leak into training (#10).

Each splitter works on the indices 0..n−1 of a strategy's observations, in time order. It
gives :class:`Split` pairs of training and test indices (López de Prado 2018, ch. 7, 12).

Two settings keep the test period out of training:

- ``purge`` is each observation's label horizon h, in bars. Observation i's label spans
  [i, i + h], so a training observation is dropped when its label reaches into a test
  block. Each splitter requires it, because only the caller knows how many bars a label
  spans. A monthly label is 21 bars on daily data but 1 bar on monthly data.
- ``embargo`` drops the observations just after each test block, whose features may still
  carry the test period's information. It defaults to the purge.

**The rule** comes from RQ4 (#31, ``papers/purge-embargo/``). Folds are contiguous blocks,
with a purge of h before each test block and an embargo of h after it. On simulated paths,
shuffled k-fold overstated the forward rank IC by up to 0.80 when labels overlapped. With the
rule, the leak's 95% interval held zero in all 15 settings. A longer embargo moved it by at
most 0.004. So the embargo defaults to h. For a label of one bar, the purge and the embargo
may be 0, since shuffled and contiguous folds then leaked little.

Every splitter here makes contiguous blocks (:func:`blocks`), so no caller can ask for
shuffled folds. A shuffled splitter, if one is ever added, must refuse labels longer than
one bar.

Every window length and setting is a choice, so the harness records it in the trial
ledger (#7).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Split:
    """One split: the training indices and the test indices, each sorted."""

    train: tuple[int, ...]
    test: tuple[int, ...]


def _check(name: str, value: int, least: int) -> None:
    """Check that a setting is a whole number of at least ``least``.

    Args:
        name: The setting's name, for the error.
        value: Its value.
        least: The smallest value it may have.

    Raises:
        ValueError: It isn't a whole number of at least ``least``.
    """
    if isinstance(value, bool) or not isinstance(value, int) or value < least:
        raise ValueError(f"{name} {value!r} is not a whole number of at least {least}")


def blocks(n: int, parts: int) -> list[range]:
    """``range(n)`` cut into ``parts`` contiguous blocks, whose sizes differ by at most 1.

    Args:
        n: The number of observations.
        parts: The number of blocks, from 1 to n.

    Returns:
        The blocks, in order. The first n mod parts blocks are 1 longer.

    Raises:
        ValueError: ``parts`` is not between 1 and n.

    Examples:
        >>> [list(b) for b in blocks(7, 3)]
        [[0, 1, 2], [3, 4], [5, 6]]
    """
    _check("parts", parts, 1)
    if parts > n:
        raise ValueError(f"{parts} parts of {n} observations: each part needs one")
    size, extra = divmod(n, parts)
    out, start = [], 0
    for p in range(parts):
        end = start + size + (p < extra)
        out.append(range(start, end))
        start = end
    return out


def _train(n: int, test: list[range], purge: int, embargo: int) -> tuple[int, ...]:
    """The training indices for the test blocks: the rest, purged and embargoed.

    Args:
        n: The number of observations.
        test: The test blocks.
        purge: The label horizon h. Index i is dropped if [i, i + h] meets a test block.
        embargo: How many indices just after each test block are dropped.

    Returns:
        The training indices, sorted.
    """
    banned: set[int] = set()
    for block in test:
        banned.update(range(max(0, block.start - purge), min(n, block.stop + embargo)))
    return tuple(i for i in range(n) if i not in banned)


def purged_kfold(n: int, k: int, purge: int, embargo: int | None = None) -> list[Split]:
    """K-fold splits in time order, each fold's training set purged and embargoed.

    Args:
        n: The number of observations.
        k: The number of folds, at least 2.
        purge: The label horizon h in bars, at least 0.
        embargo: The observations to drop after each test fold, at least 0. None means
            ``purge``, the RQ4 rule.

    Returns:
        One split for each fold, in order. The test folds cover every index once.

    Examples:
        >>> [s.train for s in purged_kfold(6, 3, purge=1, embargo=1)]
        [(3, 4, 5), (0, 5), (0, 1, 2)]
    """
    _check("k", k, 2)
    _check("purge", purge, 0)
    embargo = purge if embargo is None else embargo
    _check("embargo", embargo, 0)
    return [Split(_train(n, [b], purge, embargo), tuple(b)) for b in blocks(n, k)]


def walk_forward(
    n: int, train: int, test: int, purge: int, step: int | None = None, expanding: bool = False
) -> list[Split]:
    """Walk-forward splits: a training window, then the test window that follows it.

    The test window never comes before its training data, so there is no embargo. The
    last ``purge`` observations before each test window are dropped from its training.

    Args:
        n: The number of observations.
        train: The length of the first training window, at least 1.
        test: The length of each test window, at least 1.
        purge: The label horizon h in bars, at least 0, less than ``train``.
        step: How far each window moves, at least 1. None moves it by ``test``.
        expanding: Whether each training window starts at 0, rather than rolling.

    Returns:
        The splits, in time order. A last test window that would pass n is left out.

    Raises:
        ValueError: A setting is out of range.

    Examples:
        >>> [(s.train, s.test) for s in walk_forward(7, train=3, test=2, purge=1)]
        [((0, 1), (3, 4)), ((2, 3), (5, 6))]
    """
    _check("train", train, 1)
    _check("test", test, 1)
    _check("purge", purge, 0)
    step = test if step is None else step
    _check("step", step, 1)
    if purge >= train:
        raise ValueError(f"purge {purge} leaves no training data in a window of {train}")
    splits = []
    for start in range(0, n - train - test + 1, step):
        first = 0 if expanding else start
        cut = start + train
        splits.append(Split(tuple(range(first, cut - purge)), tuple(range(cut, cut + test))))
    return splits


def cpcv(
    n: int, groups: int, test_groups: int, purge: int, embargo: int | None = None
) -> list[Split]:
    """Combinatorial purged cross-validation: every choice of ``test_groups`` of the groups.

    The observations are cut into ``groups`` contiguous groups. Each split tests one
    combination of ``test_groups`` of them, and trains on the rest, purged and embargoed
    around each test group.

    Args:
        n: The number of observations.
        groups: The number of groups, N, at least 2.
        test_groups: The groups in each test set, k, from 1 to N − 1.
        purge: The label horizon h in bars, at least 0.
        embargo: The observations to drop after each test group, at least 0. None means
            ``purge``, the RQ4 rule.

    Returns:
        C(N, k) splits, in the order of ``itertools.combinations``.

    Raises:
        ValueError: A setting is out of range.
    """
    _check("groups", groups, 2)
    _check("purge", purge, 0)
    embargo = purge if embargo is None else embargo
    _check("embargo", embargo, 0)
    if not 1 <= test_groups < groups:
        raise ValueError(f"test_groups {test_groups} is not between 1 and {groups - 1}")
    parts = blocks(n, groups)
    splits = []
    for chosen in combinations(range(groups), test_groups):
        test = [parts[g] for g in chosen]
        splits.append(Split(_train(n, test, purge, embargo), tuple(i for b in test for i in b)))
    return splits


def cpcv_paths(groups: int, test_groups: int) -> list[list[int]]:
    """CPCV's backtest paths: for each group, which split tests it, once per path.

    Each group is tested in C(N − 1, k − 1) splits. Path j takes, for each group, the j-th
    split that tests it. So there are (k/N)·C(N, k) paths, and each covers every group once
    with out-of-sample predictions. Keep each path's returns apart for PBO and DSR.

    Args:
        groups: The number of groups, N, at least 2.
        test_groups: The groups in each test set, k, from 1 to N − 1.

    Returns:
        One list per path: for each group in order, the index of the split, in
        :func:`cpcv`'s order, whose test set holds it.

    Raises:
        ValueError: A setting is out of range.

    Examples:
        >>> cpcv_paths(4, 2)
        [[0, 0, 1, 2], [1, 3, 3, 4], [2, 4, 5, 5]]
    """
    _check("groups", groups, 2)
    if not 1 <= test_groups < groups:
        raise ValueError(f"test_groups {test_groups} is not between 1 and {groups - 1}")
    tested: list[list[int]] = [[] for _ in range(groups)]
    for s, chosen in enumerate(combinations(range(groups), test_groups)):
        for g in chosen:
            tested[g].append(s)
    count = math.comb(groups - 1, test_groups - 1)  # = (k/N)·C(N, k)
    return [[tested[g][j] for g in range(groups)] for j in range(count)]
