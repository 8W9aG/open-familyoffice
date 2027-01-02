"""The models of the study on thematic fund holdings and later disclosures (#5258).

Each model is a logistic regression with a penalty. It learns from cohorts whose two years had
ended by the test's day, and chooses its penalty inside them. ``fund_theme_study.py`` makes the
tables and writes the result.
"""

from __future__ import annotations

import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
from labinacan.progress import Progress
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, log_loss
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fund_theme_rules as rules  # noqa: E402  (a script beside this one)
from fund_theme_cohorts import Cohort, sector  # noqa: E402  (a script beside this one)
from fund_theme_study import Table, percentile  # noqa: E402  (a script beside this one)

TRAINING = {2022: (2020,), 2023: (2020, 2021), 2024: (2020, 2021, 2022)}  # two full years each
BOOTSTRAPS, SHUFFLES = 2000, 200
STRENGTHS = (0.01, 0.1, 1.0, 10.0)  # the penalties to choose from
FOLDS = 5
THREADS = 4  # the shuffles run side by side. NumPy lets go of the lock in its heavy steps.
GIANTS = (1045810, 789019, 1730168)  # Nvidia, Microsoft and Broadcom
SEED = 5258
BASE, TEXT = "industry and size", "industry, size and text"
HOLD, BOTH = "industry, size and co-holding", "industry, size, text and co-holding"
OWNED, OWNED_BOTH = "industry, size, text and membership", "all, with membership and co-holding"
Ready = Mapping[int, tuple[Cohort, Mapping[str, Table]]]


def coholding(cohort: Cohort, theme: str, without: Sequence[int] = (),
              rng: np.random.Generator | None = None) -> np.ndarray:  # fmt: skip
    """Each firm's place by likeness to what the theme's funds hold.

    Args:
        cohort: The cohort.
        theme: The theme.
        without: Companies to drop from every fund before the vectors are made.
        rng: When given, each fund's stocks are first shuffled within industry and size.

    Returns:
        The places, from 0 to 1, in the cohort's order.
    """
    weights = cohort.weights.copy()
    if rng is not None:
        cells = rules.groups([sector(s) for s in cohort.sic], cohort.market)
        weights = rules.shuffled(weights, cells, rng)
    weights[:, np.isin(cohort.ciks, without)] = 0.0
    total = weights.sum(axis=1, keepdims=True)
    weights = np.divide(weights, total, out=np.zeros_like(weights), where=total > 0)
    mine = np.array([t == theme for t in cohort.themes])
    vectors = rules.vectors(rules.active(weights, cohort.market))
    return percentile(rules.likeness(vectors, weights[mine], cohort.assets[mine]))


def inputs(table: Table, model: str, score: np.ndarray) -> np.ndarray:
    """A model's inputs for one cohort.

    Args:
        table: The cohort's firms.
        model: The model's name.
        score: The co-holding places, in the cohort's order.

    Returns:
        One row a firm.
    """
    parts = [table.base]
    if model not in (BASE, HOLD):
        parts.append(table.text)
    if model in (OWNED, OWNED_BOTH):
        parts.append(table.held.astype(float)[:, None])
    if model in (HOLD, BOTH, OWNED_BOTH):
        parts.append(score[table.place][:, None])
    return np.column_stack(parts)


def fitted(
    x: np.ndarray, y: np.ndarray, strength: float
) -> tuple[StandardScaler, LogisticRegression]:
    """Fit one logistic regression on scaled inputs.

    Args:
        x: The inputs.
        y: The outcomes.
        strength: The inverse of the penalty.

    Returns:
        The scaler and the model.
    """
    scale = StandardScaler().fit(x)
    return scale, LogisticRegression(C=strength, max_iter=2000).fit(scale.transform(x), y)


def strength(x: np.ndarray, y: np.ndarray, firm: np.ndarray) -> float:
    """The penalty with the least log loss over folds that keep each firm whole.

    Args:
        x: The training inputs.
        y: The training outcomes.
        firm: Each row's company.

    Returns:
        One of :data:`STRENGTHS`.
    """
    folds = list(GroupKFold(FOLDS).split(x, y, firm))

    def loss(value: float) -> float:
        """The summed log loss of one penalty.

        Args:
            value: The inverse of the penalty.

        Returns:
            The loss.
        """
        total = 0.0
        for train, test in folds:
            scale, model = fitted(x[train], y[train], value)
            odds = model.predict_proba(scale.transform(x[test]))[:, 1]
            total += float(log_loss(y[test], odds, labels=[False, True], normalize=False))
        return total

    return min(STRENGTHS, key=loss)


def forecast(train: Sequence[tuple[Table, np.ndarray]], test: tuple[Table, np.ndarray], model: str,
             keep: bool, chosen: float | None = None) -> tuple[np.ndarray, float]:  # fmt: skip
    """Learn from the training cohorts and score the test cohort.

    Args:
        train: Each training cohort's table and co-holding places.
        test: The test cohort's.
        model: The model.
        keep: Keep the firms that a theme fund holds.
        chosen: The penalty, or None to choose it in the training cohorts.

    Returns:
        The chance of a role for each test firm, and the penalty.
    """
    rows = [np.ones(len(t.truth), bool) if keep else ~t.held for t, _ in train]
    x = np.concatenate([inputs(t, model, s)[r] for (t, s), r in zip(train, rows, strict=True)])
    y = np.concatenate([t.truth[r] for (t, _), r in zip(train, rows, strict=True)])
    firm = np.concatenate([t.firm[r] for (t, _), r in zip(train, rows, strict=True)])
    value = strength(x, y, firm) if chosen is None else chosen
    scale, fit = fitted(x, y, value)
    last, score = test
    use = np.ones(len(last.truth), bool) if keep else ~last.held
    odds: np.ndarray = fit.predict_proba(scale.transform(inputs(last, model, score)[use]))[:, 1]
    return odds, value


def interval(
    truths: Sequence[np.ndarray],
    firms: Sequence[np.ndarray],
    first: Sequence[np.ndarray],
    second: Sequence[np.ndarray],
) -> tuple[float, float, float]:
    """The gain in AUC of one model over another, averaged over the tests.

    The bootstrap draws companies, and a drawn company brings its row in every test.

    Args:
        truths: Each test's outcomes.
        firms: Each test's companies.
        first: The smaller model's scores in each test.
        second: The larger model's.

    Returns:
        The gain, and the 2.5% and 97.5% points.
    """
    rng = np.random.default_rng(SEED)
    names, where = np.unique(np.concatenate(firms), return_inverse=True)
    spots = np.split(where, np.cumsum([len(f) for f in firms])[:-1])

    def gain(times: np.ndarray) -> float:
        """The mean gain when each company counts ``times`` times.

        Args:
            times: The counts.

        Returns:
            The gain.
        """
        return float(np.mean([
            rules.auc(t, b, times[s]) - rules.auc(t, a, times[s])
            for t, s, a, b in zip(truths, spots, first, second, strict=True)
        ]))  # fmt: skip

    size = len(names)
    found = [gain(np.bincount(rng.integers(size, size=size), minlength=size).astype(float))
             for _ in range(BOOTSTRAPS)]  # fmt: skip
    low, high = np.nanquantile(found, [0.025, 0.975])
    return gain(np.ones(size)), float(low), float(high)


def compare(ready: Ready, theme: str, scores: Mapping[int, np.ndarray], models: Sequence[str],
            keep: bool) -> dict[str, Any]:  # fmt: skip
    """Score several models on every test.

    Args:
        ready: Each cohort and its tables, by year.
        theme: The theme.
        scores: Each cohort's co-holding places.
        models: The models.
        keep: Keep the firms that a theme fund holds.

    Returns:
        Each test's figures, and the scores and penalties that :func:`gains` needs.
    """
    tables = {y: r[1][theme] for y, r in ready.items()}
    odds: dict[str, list[np.ndarray]] = {m: [] for m in models}
    chosen: dict[str, list[float]] = {m: [] for m in models}
    tests = []
    for year, before in TRAINING.items():
        train = [(tables[y], scores[y]) for y in before]
        last = tables[year]
        use = np.ones(len(last.truth), bool) if keep else ~last.held
        truth = last.truth[use]
        row: dict[str, Any] = {"year": year, "firms": int(use.sum()), "roles": int(truth.sum())}
        for model in models:
            p, value = forecast(train, (last, scores[year]), model, keep)
            odds[model].append(p)
            chosen[model].append(value)
            row[model] = {
                "auc": rules.auc(truth, p),
                "log_loss": float(log_loss(truth, p)),
                "average_precision": float(average_precision_score(truth, p)),
            }
        tests.append(row)
    uses = {y: np.ones(len(tables[y].truth), bool) if keep else ~tables[y].held for y in TRAINING}
    return {"tests": tests, "odds": odds, "chosen": chosen,
            "truths": [tables[y].truth[uses[y]] for y in TRAINING],
            "firms": [tables[y].firm[uses[y]] for y in TRAINING]}  # fmt: skip


def gain(result: Mapping[str, Any], first: str, second: str) -> dict[str, float]:
    """One model's gain over another (:func:`interval`), by name.

    Args:
        result: What :func:`compare` gave.
        first: The smaller model.
        second: The larger model.

    Returns:
        The gain and its interval.
    """
    value, low, high = interval(result["truths"], result["firms"], result["odds"][first],
                                result["odds"][second])  # fmt: skip
    return {"gain": value, "low": low, "high": high}


def shuffles(ready: Ready, theme: str, result: Mapping[str, Any], number: int) -> list[float]:
    """The co-holding gain over text when the funds' stocks are shuffled.

    Args:
        ready: Each cohort and its tables, by year.
        theme: The theme.
        result: What :func:`compare` gave for the real holdings.
        number: How many shuffles.

    Returns:
        Each shuffle's gain. The penalty stays the real model's, so that only holdings differ.
    """

    def one(seed: int) -> float:
        """The mean gain over the tests in one shuffle.

        Args:
            seed: The shuffle's number.

        Returns:
            The gain.
        """
        rng = np.random.default_rng([SEED, seed])
        scores = {y: coholding(r[0], theme, rng=rng) for y, r in ready.items()}
        rise = []
        for k, (year, before) in enumerate(TRAINING.items()):
            train = [(ready[y][1][theme], scores[y]) for y in before]
            test = (ready[year][1][theme], scores[year])
            # Only the holdings change: the penalty and the text model stay the real ones.
            odds, _ = forecast(train, test, BOTH, False, result["chosen"][BOTH][k])
            truth = result["truths"][k]
            rise.append(rules.auc(truth, odds) - rules.auc(truth, result["odds"][TEXT][k]))
        return float(np.mean(rise))

    bar = Progress(f"{theme}: shuffles", number)
    found = []
    with ThreadPoolExecutor(THREADS) as pool:
        for rise in pool.map(one, range(number)):
            found.append(rise)
            bar.step()
    return found


def beaten(found: Sequence[float], real: float) -> dict[str, float]:
    """How the real holdings' gain compares with the shuffled ones.

    Args:
        found: Each shuffle's gain (:func:`shuffles`).
        real: The real gain.

    Returns:
        The shuffles' mean and 95% point, and the share that reach the real gain.
    """
    return {"mean": float(np.mean(found)), "high": float(np.quantile(found, 0.95)),
            "p": (1 + sum(c >= real for c in found)) / (1 + len(found))}  # fmt: skip


def covered(cohort: Cohort, table: Table) -> Table:
    """Only the firms that at least one fund of the vectors holds.

    Args:
        cohort: The cohort.
        table: Its table.

    Returns:
        The smaller table.
    """
    use = (cohort.weights > 0).any(axis=0)[table.place]
    return replace(
        table, place=table.place[use], firm=table.firm[use], truth=table.truth[use],
        strict=table.strict[use], held=table.held[use], base=table.base[use], text=table.text[use],
    )  # fmt: skip


def crowding(cohort: Cohort, theme: str, number: int) -> dict[str, float]:
    """How concentrated a theme's dollars are, and how much its funds overlap.

    Args:
        cohort: The cohort.
        theme: The theme.
        number: How many shuffles to compare with.

    Returns:
        The measures, each with its mean over the shuffles.
    """
    mine = np.array([t == theme for t in cohort.themes])
    weights, assets = cohort.weights[mine], cohort.assets[mine]
    cells = rules.groups([sector(s) for s in cohort.sic], cohort.market)

    def measure(held: np.ndarray) -> tuple[float, float]:
        """The concentration over stocks, and the mean shared weight of two funds.

        Args:
            held: The funds' weights.

        Returns:
            Both.
        """
        dollars = assets @ held
        pairs = [np.minimum(a, b).sum() for n, a in enumerate(held) for b in held[n + 1 :]]
        return rules.concentration(dict(enumerate(dollars.tolist()))), float(
            np.mean(pairs or [0.0])
        )

    real = measure(weights)
    rng = np.random.default_rng(SEED)
    null = np.array([measure(rules.shuffled(weights, cells, rng)) for _ in range(number)])
    return {"funds": int(mine.sum()), "concentration": real[0], "overlap": real[1],
            "concentration_shuffled": float(null[:, 0].mean()),
            "overlap_shuffled": float(null[:, 1].mean())}  # fmt: skip


def run(ready: Ready, theme: str, number: int = SHUFFLES) -> dict[str, Any]:
    """Every figure of one theme.

    Args:
        ready: Each cohort and its tables, by year.
        theme: The theme.
        number: How many shuffles.

    Returns:
        The figures for the page.
    """
    scores = {y: coholding(r[0], theme) for y, r in ready.items()}
    unheld = compare(ready, theme, scores, (BASE, TEXT, HOLD, BOTH), keep=False)
    every = compare(ready, theme, scores, (TEXT, BOTH, OWNED, OWNED_BOTH), keep=True)
    main = gain(unheld, TEXT, BOTH)
    bare = {y: coholding(r[0], theme, without=GIANTS) for y, r in ready.items()}
    no_giants = compare(ready, theme, bare, (TEXT, BOTH), keep=False)
    strict = {y: (r[0], {theme: replace(r[1][theme], truth=r[1][theme].strict)})
              for y, r in ready.items()}  # fmt: skip
    stricter = compare(strict, theme, scores, (TEXT, BOTH), keep=False)
    some = {y: (r[0], {theme: covered(r[0], r[1][theme])}) for y, r in ready.items()}
    inside = compare(some, theme, scores, (TEXT, BOTH), keep=False)
    hard = gain(stricter, TEXT, BOTH)
    return {
        "theme": theme,
        "cohorts": [{"year": y, **r[0].audit, "firms": r[1][theme].counts,
                     "at_risk": len(r[1][theme].truth), "roles": int(r[1][theme].truth.sum()),
                     "strict_roles": int(r[1][theme].strict.sum()),
                     "in_no_fund": int((~(r[0].weights > 0).any(axis=0)).sum()),
                     "knows_held": rules.auc(r[0].held[theme], scores[y]),
                     "held_at_risk": int(r[1][theme].held.sum())}
                    for y, r in ready.items()],
        "unheld": unheld["tests"], "every": every["tests"],
        "penalties": unheld["chosen"],
        "gains": {
            "text over industry and size": gain(unheld, BASE, TEXT),
            "co-holding over industry and size": gain(unheld, BASE, HOLD),
            "co-holding over text": main,
            "co-holding over text, no giants": gain(no_giants, TEXT, BOTH),
            "co-holding over text, strict role": hard,
            "co-holding over text, firms in a fund": gain(inside, TEXT, BOTH),
            "membership over text, all firms": gain(every, TEXT, OWNED),
            "co-holding over text and membership, all firms": gain(every, OWNED, OWNED_BOTH),
        },
        "shuffled": beaten(shuffles(ready, theme, unheld, number), main["gain"]),
        "shuffled_strict": beaten(shuffles(strict, theme, stricter, number), hard["gain"]),
        "crowding": [{"year": y, **crowding(r[0], theme, number)} for y, r in ready.items()],
    }  # fmt: skip
