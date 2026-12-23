"""Check the causal novelty of ``matrix_profile_model`` against STUMPY (#3782).

STUMPY is not a dependency, so this script runs with its own copy::

    uv run --with stumpy==1.14.1 python scripts/matrix_profile_stumpy.py

``stumpy.stump(normalize=False)`` gives the left matrix profile of one series, on its raw
scale. So the check runs on one feature and takes off the scale that the novelty divides by.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matrix_profile_model as mp  # noqa: E402

ROWS = 1500


def largest_gap(x: np.ndarray, left: np.ndarray, m: int = mp.WINDOW) -> float:
    """The largest relative difference of the novelty from a left matrix profile.

    Args:
        x: One feature, one value per row.
        left: The nearest earlier window's distance on the raw scale, by the row at which
            each window ends. NaN where STUMPY gives none.
        m: The window.

    Returns:
        The difference, as a share of STUMPY's distance.
    """
    mine = mp.novelty(x[:, None], m)
    scale = np.array([x[: t + 1].std() for t in range(len(x))])
    ok = np.isfinite(mine) & np.isfinite(left)
    return float(np.max(np.abs(mine[ok] * scale[ok] / left[ok] - 1)))


def main() -> None:  # pragma: no cover (needs STUMPY, which is not a dependency)
    """Print the largest difference on a random walk."""
    import stumpy
    from stumpy import config

    m = mp.WINDOW
    # STUMPY leaves out the lags up to its zone, so a zone of m - 1 keeps a lag of m.
    config.STUMPY_EXCL_ZONE_DENOM = m / (m - 1.5)
    x = np.random.default_rng(mp.SEED).normal(size=ROWS).cumsum()
    zone = int(np.ceil(m / config.STUMPY_EXCL_ZONE_DENOM))
    found = stumpy.stump(x, m, normalize=False)
    left = np.full(ROWS, np.nan)
    nearest = ROWS
    for start, j in enumerate(found.left_I_):
        if j >= 0:
            nearest = min(nearest, start - int(j))
            left[start + m - 1] = np.linalg.norm(x[start : start + m] - x[j : j + m])
    print(f"zone {zone}, smallest lag {nearest}: largest gap {largest_gap(x, left):.2e}")


if __name__ == "__main__":
    main()
