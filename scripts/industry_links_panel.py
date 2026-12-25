"""Read the monthly returns of the 49 French industries (#3887).

``scripts/industry_links_study.py`` uses it.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from open_familyoffice.store.store import Store
from open_familyoffice.units import Source

DATASET = "french-library"
FACTORS = {"Mkt": "ff3.Mkt-RF", "SMB": "ff3.SMB", "HML": "ff3.HML", "Mom": "mom.Mom"}


@dataclass(frozen=True)
class Panel:
    """The monthly returns that the study reads.

    Attributes:
        months: The months, as "YYYY-MM".
        names: The industries.
        returns: Each month's return of each industry, or NaN.
        late: The same without the month's first trading day.
        sizes: Each month's market value of each industry, or NaN.
        factors: Each month's return of each of :data:`FACTORS`.
    """

    months: list[str]
    names: list[str]
    returns: np.ndarray
    late: np.ndarray
    sizes: np.ndarray
    factors: np.ndarray


def compound(
    days: Sequence[str], values: np.ndarray, months: Sequence[str], skip: int = 0
) -> np.ndarray:
    """Compound daily returns into months.

    Args:
        days: The days, as "YYYY-MM-DD", in order.
        values: One row per day, one column per series.
        months: The months to give.
        skip: How many of each month's first days to leave out.

    Returns:
        One row per month. A series that misses a day of the month is NaN.
    """
    where: dict[str, list[int]] = {}
    for i, day in enumerate(days):
        where.setdefault(day[:7], []).append(i)
    return np.array([np.prod(1 + values[where[m][skip:]], axis=0) - 1 for m in months])


def section(text: str, title: str) -> dict[str, list[float]]:
    """Read one section of the library's monthly file.

    Args:
        text: The file.
        title: The start of the section's title.

    Returns:
        Each month's values, in the order of the industries.
    """
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip().startswith(title)) + 2
    rows = {}
    for line in lines[start:]:
        cells = [c.strip() for c in line.split(",")]
        if not cells[0].isdigit():
            break
        rows[f"{cells[0][:4]}-{cells[0][4:]}"] = [float(c) for c in cells[1:]]
    return rows


def load(store: Store, sizes: Path, names: Sequence[str], first: str, last: str) -> Panel:
    """Read the returns.

    Args:
        store: The store of the library's daily series.
        sizes: The library's monthly file of the 49 industries.
        names: The industries.
        first: The first month held.
        last: The last month held.

    Returns:
        The panel, from the month before the first one held.

    Raises:
        ValueError: The store lacks a series.
    """
    symbols = [f"ind49.{n}" for n in names] + list(FACTORS.values())
    series = [
        {b.time[:10]: b.values["value"] for b in store.bars(Source(DATASET, s))} for s in symbols
    ]
    # A missing series would leave an industry out of every sort without an error.
    if empty := [s for s, bars in zip(symbols, series, strict=True) if not bars]:
        raise ValueError(f"the store has no {', '.join(empty)}")
    days = sorted(d for d in series[-1] if d[:7] <= last)
    months = sorted({d[:7] for d in days})
    months = months[months.index(first) - 1 :]
    values = np.array([[s.get(d, np.nan) for s in series] for d in days])
    cut = len(names)
    text = sizes.read_text("latin-1")
    firms, value = section(text, "Number of Firms"), section(text, "Average Firm Size")
    size = np.array(
        [
            [a * b if a > 0 and b > 0 else np.nan for a, b in zip(firms[m], value[m], strict=True)]
            for m in months
        ]
    )
    returns = compound(days, values, months)
    return Panel(
        months,
        list(names),
        returns[:, :cut],
        compound(days, values, months, skip=1)[:, :cut],
        size,
        returns[:, cut:],
    )
