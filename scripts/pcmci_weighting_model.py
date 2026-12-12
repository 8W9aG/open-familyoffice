"""The pure functions of the paper on a weighting from PCMCI edges alone (#2817).

#2599 found one positive effect between strategies. Some pairs of strategies have tickers
that share a persistent PCMCI edge. Their later weekly correlation was 0.029 higher than that
of unlinked pairs with the same earlier correlation. This paper asks whether a weighting
gains when it raises the correlation of those pairs only.

``scripts/pcmci_weighting_study.py`` reads the builds and the records. It gives these
functions plain mappings and arrays, so the tests can check each one on small inputs.
The links, the books and the measures are those of #2599 (``edge_strategy_model.py``) and
#2458 (``edge_diversity_model.py``).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from itertools import combinations
from typing import Any

import numpy as np
from edge_diversity_model import CAP, Pair, Weigher, lagged, lead, nearest_psd, ols

from open_familyoffice.portfolio_weights import (
    hrp_from_covariance,
    ledoit_wolf_cc,
    long_only_min_variance,
)


def exposure(tickers: Mapping[str, Sequence[str]], linked: set[Pair]) -> dict[Pair, float]:
    """The share of two strategies' exposure that an edge joins, with equal ticker weights.

    The records give only each strategy's net return, not its position in each ticker. So
    each ticker of a strategy has the share ``1 / len(tickers)``. Each linked pair ``(s, t)``
    adds ``1 / (|T_a| |T_b|)`` to the weight of strategies ``a`` and ``b``. Here ``s`` is in
    ``T_a``, ``t`` is in ``T_b``, and ``s != t``. Two strategies that each trade one linked
    ticker have the weight 1.

    Args:
        tickers: Each strategy's tickers, as the graph's member keys.
        linked: The pairs of tickers that an edge links.

    Returns:
        The weight of each pair of strategies with a weight above 0.
    """
    out = {}
    for a, b in combinations(sorted(tickers), 2):
        x, y = set(tickers[a]), set(tickers[b])
        hits = sum(frozenset((s, t)) in linked for s in x for t in y if s != t)
        if hits:
            out[frozenset((a, b))] = hits / (len(x) * len(y))
    return out


def weights(pairs: Mapping[Pair, float], names: Sequence[str]) -> np.ndarray:
    """A matrix of each named pair's weight, 0 for a pair not in ``pairs``.

    Args:
        pairs: The weight of each pair.
        names: The strategies, in the order of the rows and the columns.

    Returns:
        The symmetric matrix, 0 on the diagonal.
    """
    return np.array([[0.0 if a == b else pairs.get(frozenset((a, b)), 0.0) for b in names]
                     for a in names])  # fmt: skip


def rise(cov: np.ndarray, scale: np.ndarray, delta: float) -> np.ndarray:
    """The covariance with each pair's correlation raised by ``delta`` times its scale.

    A boolean ``scale`` gives the rise of #2599 (``edge_diversity_model.raised``) for the
    pairs that are True. A pair's correlation stays at most :data:`CAP`, and a pair with a
    scale of 0 keeps its correlation.

    Args:
        cov: The covariance matrix.
        scale: Each pair's scale: 1 or 0 for a link, or an exposure weight.
        delta: The rise for a scale of 1.

    Returns:
        The adjusted covariance, made positive definite (:func:`nearest_psd`).
    """
    sd = np.sqrt(np.diag(cov))
    corr = cov / np.outer(sd, sd)
    step = delta * np.asarray(scale, float)
    up = np.where(step > 0, np.minimum(corr + step, CAP), corr)
    np.fill_diagonal(up, 1.0)
    return nearest_psd(up * np.outer(sd, sd))


def fit_rises(rows: Sequence[Mapping[str, Any]], linked: set[Pair],
              weight: Mapping[Pair, float]) -> dict[str, Any]:  # fmt: skip
    """The three rises of the paper, each fitted on the first half after the builds.

    - ``gap``: the coefficient on a link in a fit of the weekly less the daily correlation,
      from 2020 to 2022, as #2599 fitted it.
    - ``level``: the coefficient on a link in a fit of the weekly correlation from 2020 to
      2022. The fit also holds the weekly correlation from 2017 to 2019.
    - ``exposure``: the same fit as ``level``, with the exposure weight in place of the link.

    Each rise is floored at 0, because a weighting would not lower a correlation for a link.

    Args:
        rows: The pairs in the fit, each with ``pair``, ``pre_weekly``, ``half1_weekly`` and
            ``half1_daily``.
        linked: The pairs that an edge links.
        weight: Each pair's exposure weight.

    Returns:
        Each fit by name, and each floored rise under ``deltas``.
    """
    flags = [float(r["pair"] in linked) for r in rows]
    shares = [weight.get(r["pair"], 0.0) for r in rows]
    pre = [r["pre_weekly"] for r in rows]
    level = [r["half1_weekly"] for r in rows]
    gap = [r["half1_weekly"] - r["half1_daily"] for r in rows]
    fits = {"gap": ols(gap, {"linked": flags}),
            "level": ols(level, {"pre_weekly": pre, "linked": flags}),
            "exposure": ols(level, {"pre_weekly": pre, "linked": shares})}  # fmt: skip
    return {"fits": fits, "deltas": {k: max(0.0, f["linked"]) for k, f in fits.items()}}


def weighers(variants: Mapping[str, tuple[np.ndarray, float]]) -> dict[str, Weigher]:
    """The weightings to compare: each base, each base with one lag, and each rise.

    Args:
        variants: Each rise's scale matrix and delta, by the name of the variant.

    Returns:
        HRP on the sample covariance and long-only minimum variance on the shrunk one, each
        plain, with one lag (Newey and West), and with each rise.
    """
    out: dict[str, Weigher] = {
        "hrp": lambda r: hrp_from_covariance(np.cov(r, rowvar=False, ddof=1)),
        "hrp_lag": lambda r: hrp_from_covariance(nearest_psd(lagged(r))),
        "minvar": lambda r: long_only_min_variance(ledoit_wolf_cc(r)),
        "minvar_lag": lambda r: long_only_min_variance(nearest_psd(ledoit_wolf_cc(r) + lead(r))),
    }
    for name, (scale, delta) in variants.items():
        out[f"hrp_{name}"] = _risen(hrp_from_covariance, scale, delta, sample=True)
        out[f"minvar_{name}"] = _risen(long_only_min_variance, scale, delta, sample=False)
    return out


def _risen(weigh: Any, scale: np.ndarray, delta: float, sample: bool) -> Weigher:
    """A weighting on a covariance whose pairs have their correlation raised (:func:`rise`).

    Args:
        weigh: The weighting of a covariance.
        scale: Each pair's scale.
        delta: The rise for a scale of 1.
        sample: True for the sample covariance (HRP), False for the shrunk one.

    Returns:
        The weighting of a window of returns.
    """

    def run(r: np.ndarray) -> np.ndarray:
        """The weights of one window, from its raised covariance.

        Args:
            r: The window's returns, one row a day and one column a strategy.

        Returns:
            The weights.
        """
        cov = np.cov(r, rowvar=False, ddof=1) if sample else ledoit_wolf_cc(r)
        return weigh(rise(cov, scale, delta))

    return run
