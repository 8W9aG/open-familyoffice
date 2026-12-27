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
import urllib.request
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
from open_familyoffice.property import repeat_sales, taxes
from open_familyoffice.property.taxes import Floats, number
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source

STAGING = Path.home() / ".cache/open-familyoffice/volume-staging/property/property"
LAST = date(2026, 6, 30)  # sales after this are still being registered
MONTHS = number(LAST) + 1
YEARS = range(1995, 2027)
SALES = "http://prod1.publicdata.landregistry.gov.uk.s3-website-eu-west-1.amazonaws.com/"
ONS = "https://www.ons.gov.uk/"
_INFLATION = "economy/inflationandpriceindices/"
_BANK = (
    "https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp?csv.x=yes&"
    "Datefrom=01/Jan/1995&Dateto=now&CSVF=TN&UsingCodes=Y&VPD=Y&VFD=N&SeriesCodes="
)
MORTGAGE, BILLS, GILT, DOLLARS = "IUMBV34", "IUMBEDR", "IUMAMNPY", "XUMLUSS"
FILES = {f"pp-{year}.csv": f"{SALES}pp-{year}.csv" for year in YEARS} | {
    "average.csv": "https://publicdata.landregistry.gov.uk/market-trend-data/"
                   "house-price-index-data/UK-HPI-full-file-2026-10.csv",
    "rents.xlsx": f"{ONS}file?uri=/{_INFLATION}datasets/priceindexofprivaterentsukmonthlyprice"
                  "statistics/16december2026/priceindexofprivaterentsukmonthlypricestatistics.xlsx",
    "rents-2005.xlsx": f"{ONS}file?uri=/{_INFLATION}datasets/indexofprivatehousingrentalprices"
                       "referencetables/current/iphrpreferencetablejanuary2024accessible1.xlsx",
    "rents-1988.csv": f"{ONS}generator?format=csv&uri=/{_INFLATION}timeseries/d7ce/mm23",
    "rpi.csv": f"{ONS}generator?format=csv&uri=/{_INFLATION}timeseries/chaw/mm23",
    "bank.csv": _BANK + ",".join((MORTGAGE, BILLS, GILT, DOLLARS)),
    "equities.zip": "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
                    "Developed_3_Factors_CSV.zip",
}  # fmt: skip
FUNDS = ("IUKP.L", "IYR")  # the UK's listed property firms, and the US's
WORKERS = 4  # files at once
BOOK = 512 * 1024 * 1024  # the most bytes of a workbook's sheet
PAUSE = 60  # seconds without a byte before a download fails
# Each region, with the counties that Land Registry has named in it since 1995.
COUNTIES = {
    "North East": "CLEVELAND|COUNTY DURHAM|DARLINGTON|DURHAM|HARTLEPOOL|MIDDLESBROUGH|"
                  "NORTHUMBERLAND|REDCAR AND CLEVELAND|STOCKTON-ON-TEES|TYNE AND WEAR",
    "North West": "BLACKBURN WITH DARWEN|BLACKPOOL|CHESHIRE|CHESHIRE EAST|"
                  "CHESHIRE WEST AND CHESTER|CUMBERLAND|CUMBRIA|GREATER MANCHESTER|HALTON|"
                  "LANCASHIRE|MERSEYSIDE|WARRINGTON|WESTMORLAND AND FURNESS",
    "Yorkshire and The Humber": "CITY OF KINGSTON UPON HULL|EAST RIDING OF YORKSHIRE|HUMBERSIDE|"
                                "NORTH EAST LINCOLNSHIRE|NORTH LINCOLNSHIRE|NORTH YORKSHIRE|"
                                "SOUTH YORKSHIRE|WEST YORKSHIRE|YORK",
    "East Midlands": "CITY OF DERBY|CITY OF NOTTINGHAM|DERBYSHIRE|LEICESTER|LEICESTERSHIRE|"
                     "LINCOLNSHIRE|NORTH NORTHAMPTONSHIRE|NORTHAMPTONSHIRE|NOTTINGHAMSHIRE|"
                     "RUTLAND|WEST NORTHAMPTONSHIRE",
    "West Midlands": "HEREFORD AND WORCESTER|HEREFORDSHIRE|SHROPSHIRE|STAFFORDSHIRE|"
                     "STOKE-ON-TRENT|WARWICKSHIRE|WEST MIDLANDS|WORCESTERSHIRE|WREKIN",
    "East of England": "BEDFORD|BEDFORDSHIRE|CAMBRIDGESHIRE|CENTRAL BEDFORDSHIRE|"
                       "CITY OF PETERBOROUGH|ESSEX|HERTFORDSHIRE|LUTON|NORFOLK|SOUTHEND-ON-SEA|"
                       "SUFFOLK|THURROCK",
    "London": "GREATER LONDON",
    "South East": "BERKSHIRE|BRACKNELL FOREST|BRIGHTON AND HOVE|BUCKINGHAMSHIRE|EAST SUSSEX|"
                  "HAMPSHIRE|ISLE OF WIGHT|KENT|MEDWAY|MILTON KEYNES|OXFORDSHIRE|PORTSMOUTH|"
                  "READING|SLOUGH|SOUTHAMPTON|SURREY|WEST BERKSHIRE|WEST SUSSEX|"
                  "WINDSOR AND MAIDENHEAD|WOKINGHAM",
    "South West": "AVON|BATH AND NORTH EAST SOMERSET|BOURNEMOUTH|"
                  "BOURNEMOUTH, CHRISTCHURCH AND POOLE|CITY OF BRISTOL|CITY OF PLYMOUTH|CORNWALL|"
                  "DEVON|DORSET|GLOUCESTERSHIRE|ISLES OF SCILLY|NORTH SOMERSET|POOLE|SOMERSET|"
                  "SOUTH GLOUCESTERSHIRE|SWINDON|THAMESDOWN|TORBAY|WILTSHIRE",
    "Wales": "BLAENAU GWENT|BRIDGEND|CAERPHILLY|CARDIFF|CARMARTHENSHIRE|CEREDIGION|CLWYD|CONWY|"
             "DENBIGHSHIRE|DYFED|FLINTSHIRE|GWENT|GWYNEDD|ISLE OF ANGLESEY|MERTHYR TYDFIL|"
             "MID GLAMORGAN|MONMOUTHSHIRE|NEATH PORT TALBOT|NEWPORT|PEMBROKESHIRE|POWYS|"
             "RHONDDA CYNON TAFF|SOUTH GLAMORGAN|SWANSEA|THE VALE OF GLAMORGAN|TORFAEN|"
             "WEST GLAMORGAN|WREXHAM",
}  # fmt: skip
REGIONS = tuple(COUNTIES)
CODES = (*(f"E1200000{n}" for n in range(1, 10)), "W92000004")  # the ONS's, in the same order
# Each type: Land Registry's letter, the price's column in the average file, and the rent's
# column in the ONS's sheet.
TYPES = {"detached": ("D", "DetachedPrice", "AB"), "semi": ("S", "SemiDetachedPrice", "AF"),
         "terraced": ("T", "TerracedPrice", "AJ"), "flat": ("F", "FlatPrice", "AN")}  # fmt: skip
CELLS = tuple((region, kind) for region in REGIONS for kind in TYPES)
SHORTEST = 6  # a home sold again sooner was often rebuilt or resold by a dealer
EXCEL = date(1899, 12, 30)  # day 0 of a workbook's dates
RENTS_FROM = number(date(2015, 1, 1))  # the first month with rents in pounds
RENTS_PUBLIC = date(2024, 3, 20)  # the first release of these rents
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


def _open(url: str) -> Any:
    """Open a page with a browser's name, which the ONS and the Bank of England ask for.

    Args:
        url: The page.

    Returns:
        The response.
    """
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})  # noqa: S310
    return urllib.request.urlopen(request, timeout=PAUSE)  # noqa: S310 (this file's own URLs)


def download(url: str, path: Path, opened: Callable[[str], Any] = _open) -> dict[str, Any]:
    """Keep a file as it was published.

    Args:
        url: Where it is.
        path: Where it goes. A file that came whole is there under its name, and a part isn't.
        opened: How to open the page.

    Returns:
        The address, the size and the time of the pull.

    Raises:
        ValueError: Fewer bytes came than the server said.
    """
    part = path.with_suffix(".part")
    with opened(url) as response, part.open("wb") as file:
        while piece := response.read(1 << 20):
            file.write(piece)
        said = response.headers.get("Content-Length")
    size = part.stat().st_size
    if said is not None and int(said) != size:
        raise ValueError(f"{path.name}: {size} bytes came of {said}")
    part.rename(path)
    return {"url": url, "bytes": size, "pulled": datetime.now(UTC).isoformat()}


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
    """Write each home's sale with its next one, to ``pairs.parquet``.

    A home is a postcode, the two parts of its number and its street. Both sales are at the full
    market price, by Land Registry's category A. That leaves out most sales by a lender, and
    most sales to a landlord with a mortgage since October 2013. A home with two sales on one
    day is unclear, so both go.

    Args:
        root: The staging folder.
    """
    with duckdb.connect() as db:
        _pairs(root, db)


def _pairs(root: Path, db: duckdb.DuckDBPyConnection) -> None:
    """Do the work of :func:`pairs`.

    Args:
        root: The staging folder.
        db: An empty database.
    """
    found = root / "raw" / "pp-*.csv"
    columns = {name: "VARCHAR" for name in (
        "id", "price", "day", "postcode", "type", "new", "tenure", "number", "flat", "street",
        "locality", "town", "district", "county", "category", "status")}  # fmt: skip
    # The release as it was published, in one file that the Volume keeps.
    db.execute(f"""
        COPY (FROM read_csv('{found}', header = false, quote = '"', columns = {columns}))
        TO '{root}/sales.parquet' (FORMAT parquet, COMPRESSION zstd)
    """)
    db.execute("CREATE TEMP TABLE counties (county VARCHAR, region INTEGER)")
    places = [(county, n) for n, names in enumerate(COUNTIES.values())
              for county in names.split("|")]  # fmt: skip
    db.executemany("INSERT INTO counties VALUES (?, ?)", places)
    db.execute("CREATE TEMP TABLE types (type VARCHAR, place INTEGER)")
    db.executemany("INSERT INTO types VALUES (?, ?)",
                   [(letter, n) for n, (letter, _, _) in enumerate(TYPES.values())])  # fmt: skip
    db.execute(f"""
        CREATE TEMP TABLE sales AS SELECT price::DOUBLE AS price, day::TIMESTAMP::DATE AS day,
               postcode, type, new = 'Y' AS new, number, coalesce(flat, '') AS flat,
               coalesce(street, '') AS street, county, category
        FROM read_parquet('{root}/sales.parquet')
    """)
    db.execute(f"""
        COPY (
            WITH homes AS (
                SELECT postcode, number, flat, street, day, any_value(price) AS price,
                       any_value(type) AS type, any_value(new) AS new, any_value(county) AS county
                FROM sales WHERE category = 'A' AND postcode <> '' AND day <= DATE '{LAST}'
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
            ORDER BY cell, bought, sold, price, sale, new)
        TO '{root}/pairs.parquet' (FORMAT parquet, COMPRESSION zstd)
    """)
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


def _bank(text: str) -> dict[str, Floats]:
    """The series of the Bank of England's file.

    Args:
        text: The file, with a column for each series.

    Returns:
        Each series, with a value for each month.
    """
    rows = list(csv.reader(io.StringIO(text)))
    out = {name: np.full(MONTHS, np.nan) for name in rows[0][1:]}
    for row in rows[1:]:
        month = number(datetime.strptime(row[0], "%d %b %Y").replace(tzinfo=UTC).date())
        if month < MONTHS:
            for name, text_value in zip(rows[0][1:], row[1:], strict=True):
                out[name][month] = float(text_value) if text_value else np.nan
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


def _sheet(data: bytes, code: str) -> list[dict[str, str]]:
    """The dated rows of an ONS workbook's table.

    Args:
        data: The workbook.
        code: The letters of a column that a dated row must have.

    Returns:
        The rows whose first cell is a date, which a workbook keeps as a number.
    """
    return [row for row in aqr.cells(data, "Table 1", BOOK)
            if row.get("A", "").isdigit() and code in row]  # fmt: skip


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
    out = np.full((len(CELLS), MONTHS), np.nan)
    for row in _sheet(levels, "B"):
        month = number(EXCEL + timedelta(days=int(row["A"])))
        if row["B"] in CODES and month < MONTHS:
            first = CODES.index(row["B"]) * len(TYPES)
            for n, (_, _, column) in enumerate(TYPES.values()):
                out[first + n, month] = float(row[column])
    header = next(row for row in aqr.cells(regional, "Table 1") if row.get("A") == "Region Code")
    places = {code: letters for letters, code in header.items()}
    past = np.full((len(REGIONS), MONTHS), np.nan)
    for row in _sheet(regional, places[CODES[0]]):
        month = number(EXCEL + timedelta(days=int(row["A"])))
        for n, code in enumerate(CODES):
            text = row.get(places[code], "")
            if month <= RENTS_FROM and not text.startswith("["):
                past[n, month] = float(text)
    for path in past:
        first = int(np.flatnonzero(np.isfinite(path))[0])
        path[:first] = path[first] * national[:first] / national[first]
    for cell, path in enumerate(out):
        index = past[cell // len(TYPES), : RENTS_FROM + 1]
        path[:RENTS_FROM] = path[RENTS_FROM] * index[:-1] / index[-1]
    return out


def paths(root: Path) -> None:
    """Write the paths that the replay follows, to ``paths.npz``.

    The index leaves out each pair whose first sale was of a new home. A new home costs more
    than the same home later, and that loss isn't a move of the market.

    Args:
        root: The staging folder.

    Raises:
        ValueError: A path has a month with no value.
    """
    folder, stages = root / "raw", Stages(2)
    with duckdb.connect() as db:
        found = db.execute(
            f"SELECT cell, bought, sold, ln(sale / price) AS gain "
            f"FROM '{root}/pairs.parquet' WHERE NOT new"
        ).fetchnumpy()
    stages.next("index")
    cell, bought, sold = (np.asarray(found[k], dtype=np.int64) for k in ("cell", "bought", "sold"))
    gain = np.asarray(found["gain"], dtype=np.float64)
    fits = [repeat_sales.build(bought[own], sold[own], gain[own], MONTHS)
            for n in range(len(CELLS)) for own in (cell == n,)]  # fmt: skip
    every = repeat_sales.build(bought, sold, gain, MONTHS)
    stages.next("rents and rates")
    bank = _bank((folder / "bank.csv").read_text())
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
    names = [f"{region} {kind}".lower().replace(" ", "_") for region, kind in CELLS]
    out: dict[Source, list[Bar]] = {HOMES: [], RENTS: [], RATE: []}

    def add(source: Source, month: int, known: date, values: dict[str, float]) -> None:
        """Add one bar.

        Args:
            source: The series.
            month: The month.
            known: The day on which the values were public.
            values: The values.
        """
        end = datetime.combine(first_of(month + 1) - timedelta(days=1), time(), UTC)
        at = datetime.combine(known, time(), UTC).timestamp()
        out[source].append(Bar(end.isoformat(), values | {KNOWN: at}))

    for month in range(MONTHS):
        homes = dict(zip(names, (float(x) for x in found["index"][:, month]), strict=True))
        add(HOMES, month, first_of(month + 4), {"value": float(found["all"][month]), **homes})
        add(RATE, month, first_of(month + 1) + timedelta(days=9),
            {"value": round(float(found["mortgage"][month]) * 100, 4)})  # fmt: skip
        if month >= RENTS_FROM:
            rent = dict(zip(names, (float(x) for x in found["rent"][:, month]), strict=True))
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
