"""The files of Land Registry, the ONS and the Bank of England, and what is read from them (#4570).

``scripts/property_pull.py`` reads the first history with it, and
:mod:`open_familyoffice.property.releases` reads each later release.
"""

# ruff: noqa: S608  # the queries hold only this file's constants and local paths

from __future__ import annotations

import csv
import io
import math
import urllib.request
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np

from open_familyoffice.data.markets import aqr
from open_familyoffice.property import repeat_sales, taxes
from open_familyoffice.property.regions import COUNTIES
from open_familyoffice.property.taxes import Floats, number
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.units import Source

if TYPE_CHECKING:
    import duckdb

# Land Registry's own host. It has two buckets behind it, prod1 and prod2, and only one of them has
# the newest release. So never read a bucket by its name (#4616).
SALES = "https://price-paid-data.publicdata.landregistry.gov.uk/"
ONS = "https://www.ons.gov.uk/"
_BANK = (
    "https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes&"
    "Datefrom=01/Jan/1995&Dateto=now&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N&SeriesCodes="
)
MORTGAGE, BILLS, GILT, DOLLARS = "IUMBV34", "IUMBEDR", "IUMAMNPY", "XUMLUSS"
BANK = _BANK + ",".join((MORTGAGE, BILLS, GILT, DOLLARS))
PAUSE = 60  # seconds without a byte before a download fails
LARGEST = 1024 * 1024 * 1024  # the most bytes of one file: a year of sales has about 0.2 GB
BOOK = 512 * 1024 * 1024  # the most bytes of a workbook's sheet
REGIONS = tuple(COUNTIES)
CODES = (*(f"E1200000{n}" for n in range(1, 10)), "W92000004")  # the ONS's, in the same order
# Each type: Land Registry's letter, the price's column in the average file, and the rent's
# column in the ONS's sheet.
TYPES = {"detached": ("D", "DetachedPrice", "AB"), "semi": ("S", "SemiDetachedPrice", "AF"),
         "terraced": ("T", "TerracedPrice", "AJ"), "flat": ("F", "FlatPrice", "AN")}  # fmt: skip
CELLS = tuple((region, kind) for region in REGIONS for kind in TYPES)
NAMES = tuple(f"{region} {kind}".lower().replace(" ", "_") for region, kind in CELLS)
SHORTEST = 6  # a home sold again sooner was often rebuilt or resold by a dealer
EXCEL = date(1899, 12, 30)  # day 0 of a workbook's dates
COLUMNS = {name: "VARCHAR" for name in (
    "id", "price", "day", "postcode", "type", "new", "tenure", "number", "flat", "street",
    "locality", "town", "district", "county", "category", "status")}  # fmt: skip
# What a sale must have to be read: a price above 0, and a day of the calendar.
USABLE = ("coalesce(TRY_CAST(price AS DOUBLE) > 0 AND isfinite(TRY_CAST(price AS DOUBLE)) "
          "AND isfinite(TRY_CAST(day AS TIMESTAMP)), false)")  # fmt: skip
HOMES = Source("land-registry-prices", "UK-HOMES")
RENTS = Source("ons-private-rents", "UK-RENTS")
RATE = Source("bank-of-england-rates", MORTGAGE)


def first_of(month: int) -> date:
    """The first day of a month.

    Args:
        month: The months since January 1995.

    Returns:
        The date.
    """
    return taxes.day(month).replace(day=1)


def last_of(month: int) -> date:
    """The last day of a month.

    Args:
        month: The months since January 1995.

    Returns:
        The date.
    """
    return first_of(month + 1) - timedelta(days=1)


def opened(url: str) -> Any:
    """Open a page with a browser's name, which the ONS and the Bank of England ask for.

    Args:
        url: The page.

    Returns:
        The response.
    """
    headers = {"User-Agent": "Mozilla/5.0"}  # pragma: no mutate, equivalent: urllib fixes case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (this file's own URLs)
    return urllib.request.urlopen(request, timeout=PAUSE)  # noqa: S310 (this file's own URLs)


def download(url: str, path: Path, get: Callable[[str], Any] = opened) -> dict[str, Any]:
    """Keep a file as it was published.

    Args:
        url: Where it is.
        path: Where it goes. A file that came whole is there under its name, and a part isn't.
        get: How to open the page.

    Returns:
        The address, the size and the time of the pull.

    Raises:
        ValueError: Fewer bytes came than the server said, or more than :data:`LARGEST`.
    """
    part = path.with_suffix(".part")
    with get(url) as response, part.open("wb") as file:
        while piece := response.read(1 << 20):  # pragma: no mutate, equivalent: any size
            if file.tell() + len(piece) > LARGEST:
                part.unlink()
                raise ValueError(f"{path.name}: more than {LARGEST} bytes came")
            file.write(piece)
        said = response.headers.get("Content-Length")
    size = part.stat().st_size
    if said is not None and int(said) != size:
        raise ValueError(f"{path.name}: {size} bytes came of {said}")
    part.rename(path)
    return {"url": url, "bytes": size, "pulled": datetime.now(UTC).isoformat()}


def month_bar(month: int, known: float, values: Mapping[str, float]) -> Bar:
    """The bar of a month, at its last day.

    Args:
        month: The months since January 1995.
        known: When the values were public, in seconds since 1970 (UTC).
        values: The values.

    Returns:
        The bar.
    """
    end = datetime.combine(last_of(month), time(), UTC)
    return Bar(end.isoformat(), {**values, KNOWN: known})


def tables(db: duckdb.DuckDBPyConnection, sales: str) -> None:
    """Make the tables that :func:`pairs` reads.

    Args:
        db: The database.
        sales: The query that gives the sales, with the columns of :data:`COLUMNS`. A sale that
            isn't :data:`USABLE` is left out, so that one wrong row can't stop the index.
    """
    # SQL ignores the case of a name, so a mutant of it is equivalent.
    db.execute("CREATE TEMP TABLE counties (county VARCHAR, region INTEGER)")  # pragma: no mutate
    places = [(county, n) for n, names in enumerate(COUNTIES.values())
              for county in names.split("|")]  # fmt: skip
    db.executemany("INSERT INTO counties VALUES (?, ?)", places)  # pragma: no mutate, as above
    db.execute("CREATE TEMP TABLE types (type VARCHAR, place INTEGER)")  # pragma: no mutate
    letters = [(letter, n) for n, (letter, _, _) in enumerate(TYPES.values())]
    db.executemany("INSERT INTO types VALUES (?, ?)", letters)  # pragma: no mutate, as above
    db.execute(f"""
        CREATE TEMP TABLE sales AS SELECT price::DOUBLE AS price, day::TIMESTAMP::DATE AS day,
               postcode, type, new = 'Y' AS new, number, coalesce(flat, '') AS flat,
               coalesce(street, '') AS street, county, category
        FROM ({sales}) WHERE {USABLE}
    """)


def pairs(db: duckdb.DuckDBPyConnection, path: Path, last: date) -> None:
    """Write each home's sale with its next one.

    A home is a postcode, the two parts of its number and its street. Both sales are at the full
    market price, by Land Registry's category A. That leaves out most sales by a lender, and
    most sales to a landlord with a mortgage since October 2013. A home with two sales on one
    day is unclear, so both go.

    Args:
        db: The database with the tables of :func:`tables`.
        path: The Parquet file to write.
        last: The last day of the sales to use.
    """
    query = f"""
            WITH homes AS (
                SELECT postcode, number, flat, street, day, any_value(price) AS price,
                       any_value(type) AS type, any_value(new) AS new, any_value(county) AS county
                FROM sales WHERE category = 'A' AND postcode <> '' AND day <= DATE '{last}'
                GROUP BY postcode, number, flat, street, day HAVING count(*) = 1),
            joined AS (
                SELECT *, lead(price) OVER home AS sale, lead(day) OVER home AS sold,
                       lead(type) OVER home AS next_type FROM homes
                WINDOW home AS (PARTITION BY postcode, number, flat, street ORDER BY day)),
            placed AS (
                SELECT region * {len(TYPES)} + place AS cell, price, sale, new,
                       (year(day) - {taxes.FIRST}) * 12 + month(day) - 1 AS bought,
                       (year(sold) - {taxes.FIRST}) * 12 + month(sold) - 1 AS sold
                FROM joined JOIN counties USING (county) JOIN types USING (type)
                WHERE type = next_type)
            SELECT * FROM placed WHERE sold - bought >= {SHORTEST}
            ORDER BY cell, bought, sold, price, sale, new
    """
    # Two rows for one home on one day can't be put in order, so `HAVING` drops them.
    db.execute(f"COPY ({query}) TO '{path}' (FORMAT parquet, COMPRESSION zstd)")


def indices(
    db: duckdb.DuckDBPyConnection, path: Path, months: int
) -> tuple[list[repeat_sales.Index], repeat_sales.Index]:
    """Fit the index of each cell, and the one of all the homes.

    The index leaves out each pair whose first sale was of a new home. A new home costs more
    than the same home later, and that loss isn't a move of the market.

    Args:
        db: Any database.
        path: The file of :func:`pairs`.
        months: How many months the index has.

    Returns:
        The index of each of :data:`CELLS`, and the index of all.
    """
    found = db.execute(
        f"SELECT cell, bought, sold, ln(sale / price) AS gain FROM '{path}' WHERE NOT new"
    ).fetchnumpy()
    whole = {k: found[k].astype(np.int64) for k in ("cell", "bought", "sold")}
    cell, bought, sold = whole["cell"], whole["bought"], whole["sold"]
    gain = np.asarray(found["gain"], np.float64)  # pragma: no mutate, equivalent: it is a DOUBLE
    fits = [repeat_sales.build(bought[own], sold[own], gain[own], months)
            for n in range(len(CELLS)) for own in (cell == n,)]  # fmt: skip
    return fits, repeat_sales.build(bought, sold, gain, months)


def bank(text: str, months: int) -> dict[str, Floats]:
    """The series of the Bank of England's file.

    Args:
        text: The file, with a column for each series.
        months: How many months to read, from January 1995.

    Returns:
        Each series, with a value for each month, and nan where there is none.
    """
    rows = list(csv.reader(io.StringIO(text)))
    out = {name: np.full(months, np.nan) for name in rows[0][1:]}
    for row in rows[1:]:
        day = datetime.strptime(row[0], "%d %b %Y").date()  # noqa: DTZ007 (a day has no zone)
        month = number(day)
        if month < months:
            for name, value in zip(rows[0][1:], row[1:], strict=True):
                out[name][month] = float(value) if value else np.nan
    return out


def sheet(data: bytes, code: str) -> list[dict[str, str]]:
    """The dated rows of an ONS workbook's table.

    Args:
        data: The workbook.
        code: The letters of a column that a dated row must have.

    Returns:
        The rows whose first cell is a date, which a workbook keeps as a number.
    """
    rows = aqr.cells(data, "Table 1", BOOK)
    return [row for row in rows if "A" in row and row["A"].isdigit() and code in row]


def _level(text: str) -> float:
    """The number in a cell of the rents.

    Args:
        text: The cell's text. The ONS writes a marker such as "[x]" where it has no value.

    Returns:
        The number, or nan when there is none.
    """
    try:
        return float(text)
    except ValueError:
        return math.nan


def rent_levels(data: bytes, months: int) -> Floats:
    """The rents in pounds of the Price Index of Private Rents.

    Args:
        data: The workbook.
        months: How many months to read, from January 1995.

    Returns:
        The rents: a row for each of :data:`CELLS`, and nan where there is none.
    """
    out = np.full((len(CELLS), months), np.nan)
    for row in sheet(data, "B"):
        month = number(EXCEL + timedelta(days=int(row["A"])))
        if row["B"] in CODES and month < months:
            first = CODES.index(row["B"]) * len(TYPES)
            for n, (_, _, column) in enumerate(TYPES.values()):
                if column in row:
                    out[first + n, month] = _level(row[column])
    return out
