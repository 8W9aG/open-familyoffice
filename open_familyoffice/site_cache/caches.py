"""The caches that the site's build keeps in the project's cache folder, between builds (#3353).

The deploy restores the folder that ``make -s cache-dir`` prints before its build, and saves
it after. :func:`on` turns on each cache in it for one build. The caches are these:

- the Monte Carlo bands (:mod:`charts.monte_carlo`).
- the memo of the slow pure functions (:mod:`.memo`).
- labinacan's personal-data matches (:func:`pii_cache`).
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from labinacan.site import pii

from open_familyoffice.charts import monte_carlo
from open_familyoffice.site_cache import memo as site_memo

PII_FOLDER = "pii"  # the cache folder's subfolder of the personal-data matches
PII_NAME = "open_familyoffice.sensitive"  # the project's name for the search (labinacan)


def folder() -> Path:
    """The project's cache folder, which ``make -s cache-dir`` prints.

    Returns:
        ``$XDG_CACHE_HOME/open-familyoffice``, or under ``~/.cache`` without it.
    """
    return monte_carlo.default_cache().parent


@contextmanager
def pii_cache(kept: Path) -> Iterator[Path]:
    """Keep labinacan's personal-data matches of each text in a folder, for one build.

    The search is slow, and a text's matches don't change. labinacan keeps nothing on disk
    unless it is told where (:func:`labinacan.site.pii.configure`). At the end, the matches
    that the build found are saved, and the setting is turned off again.

    Args:
        kept: The folder of the matches.

    Yields:
        The folder.
    """
    pii.configure(lambda: kept, PII_NAME)
    try:
        yield kept
        pii.save_spans()
    finally:
        pii.configure(lambda: None, PII_NAME)


@contextmanager
def on(root: Path | None = None) -> Iterator[Path]:
    """Turn on each of the build's caches, in one folder.

    Args:
        root: The cache folder, or None for :func:`folder`.

    Yields:
        The folder.
    """
    chosen = folder() if root is None else root
    with (monte_carlo.disk_cache(chosen / monte_carlo.FOLDER), site_memo.active(chosen),
          pii_cache(chosen / PII_FOLDER)):  # fmt: skip
        yield chosen


def warm(registry: Any, store: Path | None, folder: Path) -> int:
    """Compute cold Monte Carlo and tearsheet cache misses in parallel (#5013).

    Args:
        registry: The loaded unit registry.
        store: The store folder, or None.
        folder: The folder of the recorded backtests.

    Returns:
        The number of units whose missing cache entries were warmed in parallel.
    """
    # Under scripts/capped.sh the renderer computes misses as it goes. The worker
    # processes would share its memory cap while the registry is resident (#5087).
    if "CAPPED_REPORT" in os.environ:
        return 0
    from open_familyoffice.site_cache import warm as parallel

    return parallel.warm(registry, store, folder)
