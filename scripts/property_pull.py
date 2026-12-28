"""Pull the sales of every home in England and Wales, the rents and the rates (#1714).

HM Land Registry publishes each sale since 1995 with its address. So a home that sold twice
gives a real return. The steps, in order::

    uv run python scripts/property_pull.py raw      # the files, as published
    uv run python scripts/property_pull.py pairs    # each sale with the home's next one
    uv run python scripts/property_pull.py paths    # the prices, the rents and the rates
    uv run python scripts/property_pull.py bars     # the bars of the registered tickers

The files go to :data:`STAGING`, outside the repository. ``raw`` skips a file that it has
whole, and ``raw/pulled.json`` says when each one came and from where.
"""

# ruff: noqa: S608  # the queries hold only this file's constants and local paths

from __future__ import annotations

import argparse
import csv
import io
import json
from collections.abc import Callable, Iterable, Mapping
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
from labinacan.progress import Progress, Stages

from open_familyoffice.data.markets import aqr
from open_familyoffice.data.markets.fetchers import FETCHERS
from open_familyoffice.property import files
from open_familyoffice.property.files import (
    BANK,
    BILLS,
    CELLS,
    CODES,
    COLUMNS,
    DOLLARS,
    EXCEL,
    GILT,
    HOMES,
    MORTGAGE,
    NAMES,
    ONS,
    RATE,
    RENTS,
    SALES,
    TYPES,
    download,
    first_of,
)
from open_familyoffice.property.files import REGIONS as REGIONS
from open_familyoffice.property.files import SHORTEST as SHORTEST
from open_familyoffice.property.taxes import Floats, number
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

STAGING = Path.home() / ".cache/open-familyoffice/volume-staging/property/property"
LAST = date(2026, 6, 30)  # sales after this are still being registered
MONTHS = number(LAST) + 1
YEARS = range(1995, 2027)
_INFLATION = "economy/inflationandpriceindices/"
FILES = {f"pp-{year}.csv": f"{SALES}pp-{year}.csv" for year in YEARS} | {
    "average.csv": "https://publicdata.landregistry.gov.uk/market-trend-data/"
                   "house-price-index-data/UK-HPI-full-file-2026-10.csv",
    "rents.xlsx": f"{ONS}file?uri=/{_INFLATION}datasets/priceindexofprivaterentsukmonthlyprice"
                  "statistics/16december2026/priceindexofprivaterentsukmonthlypricestatistics.xlsx",
    "rents-2005.xlsx": f"{ONS}file?uri=/{_INFLATION}datasets/indexofprivatehousingrentalprices"
                       "referencetables/current/iphrpreferencetablejanuary2024accessible1.xlsx",
    "rents-1988.csv": f"{ONS}generator?format=csv&uri=/{_INFLATION}timeseries/d7ce/mm23",
    "rpi.csv": f"{ONS}generator?format=csv&uri=/{_INFLATION}timeseries/chaw/mm23",
    "bank.csv": BANK,
    "equities.zip": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
                    "Developed_3_Factors_CSV.zip",
}  # fmt: skip
FUNDS = ("IUKP.L", "IYR")  # the UK's listed property firms, and the US's
WORKERS = 4  # files at once
RENTS_FROM = number(date(2015, 1, 1))  # the first month with rents in pounds
RENTS_PUBLIC = date(2024, 3, 20)  # the first release of these rents


def raw(root: Path) -> None:
    """Pull each file that isn't there yet, and the funds' prices.

    Args:
        root: The staging folder.
    """
    folder = root / "raw"
    folder.mkdir(parents=True, exist_ok=True)
    notes = folder / "pulled.json"
    pulled = json.loads(notes.read_text()) if notes.exists() else {}
    todo = [name for name in FILES if name not in pulled]
    bar = Progress("files", len(todo))
    with ThreadPoolExecutor(WORKERS) as pool:
        for name, note in zip(
            todo, pool.map(lambda n: download(FILES[n], folder / n), todo), strict=True
        ):
            pulled[name] = note
            notes.write_text(json.dumps(pulled, indent=1))
            bar.step()
    for fund in FUNDS:
        bars = FETCHERS["yahoo-finance"](fund, "daily", None)
        (folder / f"{fund}.json").write_text(json.dumps([[b.time, b.values] for b in bars]))


def pairs(root: Path) -> None:
    """Write each home's sale with its next one, to ``pairs.parquet`` (:func:`files.pairs`).

    Args:
        root: The staging folder.
    """
    with duckdb.connect() as db:
        _sales(root, db)
        _pairs(root, db)


def _sales(root: Path, db: duckdb.DuckDBPyConnection) -> None:
    """Write every sale to ``sales.parquet``, and make the tables that :func:`_pairs` reads.

    Args:
        root: The staging folder.
        db: An empty database.
    """
    found = root / "raw" / "pp-*.csv"
    # The release as it was published, in one file that the Volume keeps.
    db.execute(f"""
        COPY (FROM read_csv('{found}', header = false, quote = '"', columns = {COLUMNS}))
        TO '{root}/sales.parquet' (FORMAT parquet, COMPRESSION zstd)
    """)
    files.tables(db, f"FROM read_parquet('{root}/sales.parquet')")


def _pairs(root: Path, db: duckdb.DuckDBPyConnection) -> None:
    """Write ``pairs.parquet`` and ``counts.json``.

    Args:
        root: The staging folder.
        db: The database with the tables of :func:`_sales`.
    """
    files.pairs(db, root / "pairs.parquet", LAST)
    # A county that no region names would lose its homes, so `unplaced` counts them.
    row = db.execute(f"""
        SELECT count(*) AS sales, count(*) FILTER (category = 'A') AS at_full_price,
               count(*) FILTER (county NOT IN (SELECT county FROM counties)) AS unplaced,
               min(day)::VARCHAR AS first, max(day)::VARCHAR AS last,
               (SELECT count(*) FROM read_parquet('{root}/pairs.parquet')) AS pairs
        FROM sales
    """).fetchone()
    names = ("sales", "at_full_price", "unplaced", "first", "last", "pairs")
    (root / "counts.json").write_text(json.dumps(dict(zip(names, row or (), strict=True))))


def _ons(text: str) -> Floats:
    """The months of one series from the ONS's file of it.

    Args:
        text: The file. Its months are such as "1995 JAN".

    Returns:
        The value of each month from January 1995 to :data:`LAST`, and nan where there is none.
    """
    out = np.full(MONTHS, np.nan)
    for row in csv.reader(io.StringIO(text)):
        try:
            when = datetime.strptime(row[0], "%Y %b").replace(tzinfo=UTC).date()
        except (ValueError, IndexError):
            continue  # a note, or a year or a quarter
        if 0 <= (month := number(when)) < MONTHS:
            out[month] = float(row[1])
    return out


def _average(lines: Iterable[str]) -> Floats:
    """The average price of each cell and month, from the UK House Price Index's full file.

    Args:
        lines: The file's lines.

    Returns:
        The prices in pounds: a row for each of :data:`CELLS`.
    """
    out = np.full((len(CELLS), MONTHS), np.nan)
    for row in csv.DictReader(lines):
        if row["AreaCode"] in CODES:
            month = number(datetime.strptime(row["Date"], "%d/%m/%Y").replace(tzinfo=UTC).date())
            if 0 <= month < MONTHS:
                first = CODES.index(row["AreaCode"]) * len(TYPES)
                for n, (_, column, _) in enumerate(TYPES.values()):
                    out[first + n, month] = float(row[column])
    return out


def rents(levels: bytes, regional: bytes, national: Floats) -> Floats:
    """The rent of each cell and month in pounds.

    The levels start in January 2015. Before it, each cell's first level is moved back by its
    region's index, which has no types. Before the index starts, the national rents of the
    consumer prices index move it back.

    Args:
        levels: The workbook of the Price Index of Private Rents.
        regional: The workbook of the older index of private housing rental prices.
        national: The national index of each month.

    Returns:
        The rents: a row for each of :data:`CELLS`.
    """
    out = files.rent_levels(levels, MONTHS)
    header = next(row for row in aqr.cells(regional, "Table 1") if row.get("A") == "Region Code")
    places = {code: letters for letters, code in header.items()}
    past = np.full((len(REGIONS), MONTHS), np.nan)
    for row in files.sheet(regional, places[CODES[0]]):
        month = number(EXCEL + timedelta(days=int(row["A"])))
        for n, code in enumerate(CODES):
            text = row.get(places[code], "")
            if month <= RENTS_FROM and not text.startswith("["):
                past[n, month] = float(text)
    # The regional index starts later in some regions, so the national one fills what is before.
    for path in past:
        first = int(np.flatnonzero(np.isfinite(path))[0])
        path[:first] = path[first] * national[:first] / national[first]
    for cell, path in enumerate(out):
        index = past[cell // len(TYPES), : RENTS_FROM + 1]
        path[:RENTS_FROM] = path[RENTS_FROM] * index[:-1] / index[-1]
    return out


def paths(root: Path) -> None:
    """Write the paths that the replay follows, to ``paths.npz``.

    Args:
        root: The staging folder.

    Raises:
        ValueError: A path has a month with no value.
    """
    folder, stages = root / "raw", Stages(2)
    stages.next("index")
    with duckdb.connect() as db:
        fits, every = files.indices(db, root / "pairs.parquet", MONTHS)
    stages.next("rents and rates")
    bank = files.bank((folder / "bank.csv").read_text(), MONTHS)
    out = {
        "index": np.array([f.levels for f in fits]), "all": every.levels,
        "fixed": np.array([f.fixed for f in fits]), "drift": np.array([f.drift for f in fits]),
        "pairs": np.array([f.pairs for f in fits]),
        "average": _average((folder / "average.csv").read_text().splitlines()),
        "rent": rents((folder / "rents.xlsx").read_bytes(),
                      (folder / "rents-2005.xlsx").read_bytes(),
                      _ons((folder / "rents-1988.csv").read_text())),
        "prices": _ons((folder / "rpi.csv").read_text()),
        "mortgage": bank[MORTGAGE] / 100, "bills": bank[BILLS] / 100, "gilt": bank[GILT] / 100,
        "dollars": bank[DOLLARS],
    }  # fmt: skip
    for name, path in out.items():
        if not np.isfinite(path).all():
            raise ValueError(f"{name}: a month has no value")
    np.savez_compressed(root / "paths.npz", **out)  # type: ignore[arg-type]


def _bars(found: Mapping[str, Any]) -> dict[Source, list[Bar]]:
    """The bars of the registered tickers.

    Args:
        found: ``paths.npz``.

    Returns:
        Each source's bars, one for each month at its last day. ``known`` is when the value was
        public. For the homes it is an estimate: the first day of the fourth month after, when
        about all the sales of the month are registered.
    """
    out: dict[Source, list[Bar]] = {HOMES: [], RENTS: [], RATE: []}

    def add(source: Source, month: int, known: date, values: dict[str, float]) -> None:
        """Add one bar.

        Args:
            source: The series.
            month: The month.
            known: The day on which the values were public.
            values: The values.
        """
        at = datetime.combine(known, time(), UTC).timestamp()
        out[source].append(files.month_bar(month, at, values))

    for month in range(MONTHS):
        homes = dict(zip(NAMES, (float(x) for x in found["index"][:, month]), strict=True))
        add(HOMES, month, first_of(month + 4), {"value": float(found["all"][month]), **homes})
        add(RATE, month, first_of(month + 1) + timedelta(days=9),
            {"value": round(float(found["mortgage"][month]) * 100, 4)})  # fmt: skip
        if month >= RENTS_FROM:
            rent = dict(zip(NAMES, (float(x) for x in found["rent"][:, month]), strict=True))
            mean = float(found["pairs"] @ found["rent"][:, month] / found["pairs"].sum())
            public = max(first_of(month + 1) + timedelta(days=24), RENTS_PUBLIC)
            add(RENTS, month, public, {"value": mean, **rent})
    return out


def bars(root: Path) -> None:
    """Write the bars of the registered tickers, in the layout of the Modal Volume.

    Args:
        root: The staging folder. The store is the folder above it.
    """
    with np.load(root / "paths.npz") as kept:
        found = _bars({name: kept[name] for name in kept.files})
    now = datetime.now(UTC)
    for source, values in found.items():
        Store(root.parent).record(source, values, now)


STEPS: dict[str, Callable[[Path], None]] = {"raw": raw, "pairs": pairs, "paths": paths,
                                          "bars": bars}  # fmt: skip


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: The arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=STEPS)
    parser.add_argument("--root", type=Path, default=STAGING, help="the staging folder")
    args = parser.parse_args(argv)
    args.root.mkdir(parents=True, exist_ok=True)
    STEPS[args.step](args.root)


if __name__ == "__main__":
    main()
