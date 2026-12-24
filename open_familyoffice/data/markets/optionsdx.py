"""optionsDX's end-of-day option chains, read into the private store (#240).

optionsDX states no licence for its data, so the data never leaves the Modal Volume. The
maintainer decided this on 2026-11-28 (#240). Only derived results, such as a strategy's
metrics, may leave it. Its downloads go through a checkout, so someone downloads the files
by hand and puts them on the Volume:

    modal volume put open-familyoffice-data <folder> /inbox/optionsdx/
    uv run --frozen --only-group modal python scripts/modal_task.py import-optionsdx

A file has one row per quote time, expiry and strike, with the call's and the put's fields
side by side. Its headers are in brackets, such as ``[C_BID]``. The underlying is the start
of the file's name, such as ``spy`` in ``spy_eod_202301.txt``.

Each underlying and expiry is one series, such as ``SPY 2023-01-20``. Each of its bars is
one quote time, in UTC. Its values are each side's fields by strike, such as ``C 400 bid``
or ``P 400 iv``, and the underlying's price, ``underlying``.
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

DATASET = "optionsdx"  # the dataset's id in registry/datasets/
INBOX = Path("inbox") / DATASET  # where the files wait on the Volume, under the store's root
SUFFIXES = (".txt", ".csv")  # the files that :func:`import_folder` reads
# Each side's fields, by their name in the file after the C_ or P_, and in the bar.
FIELDS = {
    "BID": "bid", "ASK": "ask", "LAST": "last", "VOLUME": "volume", "IV": "iv",
    "DELTA": "delta", "GAMMA": "gamma", "VEGA": "vega", "THETA": "theta", "RHO": "rho",
}  # fmt: skip


def _number(text: str | None) -> float | None:
    """A cell's number, or None when it is blank or not a finite number.

    Args:
        text: The cell.

    Returns:
        The number, or None.
    """
    try:
        value = float(text)  # type: ignore[arg-type]  # None is caught below
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def _header(name: str) -> str:
    """A column's name without its brackets and spaces: ``[C_BID]`` becomes ``C_BID``.

    Args:
        name: The header as the file has it.

    Returns:
        The column's name.
    """
    return name.strip().removeprefix("[").removesuffix("]")


def read(path: Path) -> dict[str, list[Bar]]:
    """One file's series, by symbol.

    Args:
        path: The file, named after its underlying, such as ``spy_eod_202301.txt``.

    Returns:
        Each series' bars, by its symbol: the underlying and the expiry.

    Raises:
        ValueError: A row has no quote time, expiry or strike.
    """
    underlying = path.name.split("_")[0].upper()
    chains: dict[str, dict[str, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    # pragma: no mutate, equivalent: the files are ASCII CSV, read alike in any of these
    with path.open(newline="", encoding="utf-8") as handle:  # pragma: no mutate
        rows = csv.reader(handle)
        names = [_header(n) for n in next(rows, [])]
        for line, cells in enumerate(rows, start=2):
            row = {name: cells[i] for i, name in enumerate(names) if i < len(cells)}
            unix, strike = _number(row.get("QUOTE_UNIXTIME")), _number(row.get("STRIKE"))
            expiry = (row.get("EXPIRE_DATE") or "").strip()
            if unix is None or strike is None or not expiry:
                raise ValueError(f"{path.name} line {line}: no quote time, expiry or strike")
            time = datetime.fromtimestamp(unix, UTC).isoformat()
            values = chains[f"{underlying} {expiry}"][time]
            price = _number(row.get("UNDERLYING_LAST"))
            if price is not None:
                values["underlying"] = price
            for side in ("C", "P"):
                for column, field in FIELDS.items():
                    number = _number(row.get(f"{side}_{column}"))
                    if number is not None:
                        values[f"{side} {strike:g} {field}"] = number
    return {symbol: [Bar(t, v) for t, v in sorted(bars.items())]
            for symbol, bars in sorted(chains.items())}  # fmt: skip


def import_folder(store: Store, folder: Path) -> tuple[int, int]:
    """Record every file in ``folder`` into the store, each seen when it was downloaded.

    A file's ``seen_at`` is its modification time. A later file that changes a quote adds a
    revision, and importing a file again records nothing.

    Args:
        store: The store.
        folder: The folder of downloaded files. It may not exist yet.

    Returns:
        How many values were new, and how many were revised, over all the files.
    """
    new = revised = 0
    files = (
        sorted(p for p in folder.glob("*") if p.suffix.lower() in SUFFIXES)
        if folder.is_dir()
        else []
    )
    for path in files:
        seen = datetime.fromtimestamp(path.stat().st_mtime, UTC)
        for symbol, bars in read(path).items():
            source = Source(DATASET, symbol)
            added, changed = store.record(source, bars, seen)
            store.log_pull(source, seen, "ok", added, changed)
            new, revised = new + added, revised + changed
    return new, revised
