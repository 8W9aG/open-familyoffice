"""The holes of the hourly tick: the series whose every pull failed for two days (#2603).

The tick (:mod:`open_familyoffice.tick`) lists them after each run, and the Modal app fails its
run while the list isn't empty. So a pull that never passes is seen.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.schedule import DAILY
from open_familyoffice.store.store import series_key
from open_familyoffice.units import Source

# A series whose pulls in this time all failed is a hole (#2603). Two days give a daily-only
# series two pulls, and let an outage of a few hours pass.
STALE_AFTER = timedelta(hours=48)
PASSED = ("ok", "no bars")  # the statuses of a pull that passed (:func:`tick._pull_one`)
# How a failed pull's status starts. A pull with no key or SEC contact can never pass, so it counts
# (#3596). Any other skip, such as a used-up quota, doesn't.
FAILED = ("error: ", "no fetcher for ", "no key: set ", "no contact: set ")


def stale(pulls: Iterable[dict[str, Any]], now: datetime, planned: Collection[str]) -> list[str]:
    """The series whose every pull failed in the last :data:`STALE_AFTER` (#2603).

    A series counts when at least one of its pulls in that time failed (:data:`FAILED`) and
    none passed (:data:`PASSED`). A pull with no API key counts as failed (#3596). Any other
    skipped pull, such as one past a quota, neither passes nor fails. A series that the tick
    no longer plans doesn't count, such as the old key of a renamed symbol (#2649).

    Args:
        pulls: The records of ``pulls.jsonl`` (:meth:`Store.pulls`).
        now: The tick's time.
        planned: The keys of the series that the tick plans, due or not (``Report.pulls``).

    Returns:
        The series' keys (:func:`store.series_key`), sorted.
    """
    failed, passed = set(), set()
    for record in pulls:
        if datetime.fromisoformat(record["at"]) < now - STALE_AFTER:
            continue
        source = Source(record["dataset"], record["symbol"])
        key = series_key(source, record.get("horizon", DAILY))
        if record["status"] in PASSED:
            passed.add(key)
        elif record["status"].startswith(FAILED):
            failed.add(key)
    return sorted((failed - passed) & set(planned))
