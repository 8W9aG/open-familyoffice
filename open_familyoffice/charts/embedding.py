"""Places on a plane for series of returns, so that series that move together sit close (#4987).

:func:`correlations` correlates each pair of series on the periods that both have.
:func:`distances` turns a correlation ρ into Mantegna's distance √((1 − ρ) / 2). It is 0 for two
series that move as one, and 1 for two that move opposite. :func:`project` gives each series a
place by UMAP. UMAP keeps near neighbours together, and a long distance on the plane means
little. :func:`kept` measures how many near neighbours stay near.

``umap-learn`` is in the ``dev`` group, which the site's build installs. So the import is inside
:func:`project`, and the hourly tick doesn't need it.
"""

from __future__ import annotations

import importlib
import warnings
from typing import Any

import numpy as np

from open_familyoffice.site_cache.memo import memo

NEIGHBOURS = 15  # UMAP's default: the near neighbours of each series that it keeps together
SEED = 0  # one seed, so that the same returns give the same map


def correlations(returns: np.ndarray, least: int) -> np.ndarray:
    """The correlation of each pair of series, on the periods that both have.

    Args:
        returns: One row for each series and one column for each period, NaN where a series has
            no value.
        least: The fewest common periods that a correlation is computed on.

    Returns:
        A square matrix, with 1 on its diagonal. A pair with fewer than ``least`` common periods,
        or in which a series has no spread on them, is NaN.
    """
    has = ~np.isnan(returns)
    ones = has.astype(float)
    scale = np.array([np.std(r[h]) if h.any() else 0.0 for r, h in zip(returns, has, strict=True)])
    # At one scale, a spread of rounding error alone is far below the bound under it.
    values = np.where(has, returns, 0.0) / np.where(scale > 0, scale, 1.0)[:, None]
    count = ones @ ones.T
    sums = values @ ones.T  # each row's sum on the periods that the column's series has
    spread = count * (values**2 @ ones.T) - sums**2
    varied = spread > 1e-9  # pragma: no mutate, equivalent: a real spread is far from the bound
    known = (count >= least) & varied & varied.T
    size = np.sqrt(np.where(known, spread * spread.T, 1.0))
    out = np.where(known, (count * (values @ values.T) - sums * sums.T) / size, np.nan)
    out = np.clip(out, -1.0, 1.0)
    np.fill_diagonal(out, 1.0)
    return out


def distances(correlation: np.ndarray) -> np.ndarray:
    """Mantegna's distance √((1 − ρ) / 2) of each pair. An unknown correlation counts as 0.

    Args:
        correlation: The correlations (:func:`correlations`).

    Returns:
        The distances, from 0 to 1.
    """
    found: np.ndarray = np.sqrt((1.0 - np.nan_to_num(correlation, nan=0.0)) / 2.0)
    return found


@memo
def project(distance: np.ndarray) -> np.ndarray:
    """A place on the plane for each series, by UMAP with a fixed seed.

    Args:
        distance: The distances (:func:`distances`), of more than :data:`NEIGHBOURS` series.

    Returns:
        One row for each series: its x and its y.
    """
    umap: Any = importlib.import_module("umap")  # slow, and only the build has it

    with warnings.catch_warnings():  # it warns that a precomputed distance has no inverse
        warnings.simplefilter("ignore")
        fitted = umap.UMAP(n_neighbors=NEIGHBOURS, metric="precomputed", random_state=SEED)
        return np.asarray(fitted.fit_transform(distance), dtype=float)


def kept(distance: np.ndarray, places: np.ndarray, nearest: int) -> float:
    """The share of each series' nearest others that are also its nearest on the plane.

    Args:
        distance: The distances.
        places: The places (:func:`project`).
        nearest: How many near neighbours to compare.

    Returns:
        The mean share, from 0 to 1.
    """

    def near(gaps: np.ndarray) -> np.ndarray:
        """Which others are each series' nearest.

        Args:
            gaps: The gap between each pair.

        Returns:
            A square matrix, True for the nearest.
        """
        gaps = gaps.copy()
        # None becomes NaN, which argsort puts last too.
        np.fill_diagonal(gaps, np.inf)  # pragma: no mutate, equivalent: None is NaN, also last
        order = np.argsort(gaps, kind="stable")[:, :nearest]
        out = np.zeros(gaps.shape, dtype=bool)
        np.put_along_axis(out, order, True, axis=-1)  # pragma: no mutate, equivalent: the default
        return out

    apart = np.sqrt(((places[:, None] - places[None]) ** 2).sum(axis=-1))
    return float((near(distance) & near(apart)).sum() / (len(distance) * nearest))
