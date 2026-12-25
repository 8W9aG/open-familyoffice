"""Fit each recorded backtest's returns on the factors, and keep the fits in its record (#1842).

A fit needs only a record's series, its bills and the French library's factors. So this
script gives every record in ``backtests/`` its fits without a new run of its backtest. This
includes the betting and contract records, whose evaluators fit nothing (#1918). It reads the
factors from the shared local cache (``pullcache.CACHE``), which ``scripts/backtest.py``
fills. Its first period's start is not in the record, so that period is left out.

Usage::

    uv run python scripts/factor_records.py [--store PATH]
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.backtests import BACKTESTS, BILLS, PORTFOLIO_BACKTESTS, SERIES, dumps
from open_familyoffice.evaluation import factors
from open_familyoffice.evaluation.betas import MARKET


def refit(record: Mapping[str, Any], factor_lines: Mapping[Any, Sequence[dict[str, Any]]],
          at: datetime) -> dict[str, Any]:  # fmt: skip
    """The record with its fits from its series, or with none when no model has a fit.

    Args:
        record: A recorded backtest, with its series and, when it has them, its bills.
        factor_lines: Each factor's stored lines.
        at: When the factors are read.

    Returns:
        A copy of the record whose "factors" are the new fits (``factors.kept``).
    """
    rows = record[SERIES]
    bills = record.get(BILLS) or [0.0] * len(rows)
    times = [datetime.fromisoformat(r[0]) for r in rows]
    y = [float(r[1]) - float(b) for r, b in zip(rows[1:], bills[1:], strict=True)]
    found = factors.fits(times, y, factor_lines, at) if len(times) > 1 else {}
    out = {k: v for k, v in record.items() if k != factors.FACTORS}
    return out | factors.kept({k: {"value": e.value, "se": e.se} for k, e in found.items()})


def refit_all(folders: Sequence[Path], store: Any, at: datetime) -> list[str]:
    """Fit every record in the folders, and write the ones whose fits changed.

    Args:
        folders: The folders of the records.
        store: The store of the factors (``store.Store``).
        at: When the factors are read.

    Returns:
        The paths written.
    """
    lines = {s: store.records(s) for s in dict.fromkeys([MARKET, *factors.SOURCES])}
    paths = [p for folder in folders for p in sorted(folder.glob("*.json"))]
    written = []
    progress = Progress("records fitted on the factors", len(paths))
    for path in paths:
        record = json.loads(path.read_text())
        new = refit(record, lines, at)
        if new.get(factors.FACTORS) != record.get(factors.FACTORS):
            path.write_text(dumps(new))
            written.append(str(path))
        progress.step()
    return written


def main() -> None:  # pragma: no cover
    """Fit every recorded backtest, and print how many records changed."""
    from open_familyoffice.store.pullcache import CACHE, SHARED
    from open_familyoffice.store.store import Store

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--store", type=Path, default=None,
                        help="the store of the factors; the shared cache by default")  # fmt: skip
    args = parser.parse_args()
    store = Store(args.store or CACHE / SHARED)
    written = refit_all([BACKTESTS, PORTFOLIO_BACKTESTS], store, datetime.now(UTC))
    print(f"{len(written)} record(s) given new fits")


if __name__ == "__main__":
    main()
