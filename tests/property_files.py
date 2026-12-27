"""Small files in the shapes of Land Registry, the ONS, the Bank of England and the funds (#1714).

Every price, rent and rate here is made up. A home's price follows one path for all the cells.
"""

import csv
import io
import json
import zipfile
from datetime import date, timedelta

import numpy as np
from test_aqr import workbook

GROWTH = 0.005  # the rise of every price in a month
RENT = 500.0  # the rent of the first type in the first region, in January 2015
COUNTIES = (
    "DURHAM",
    "CUMBRIA",
    "YORK",
    "RUTLAND",
    "WREKIN",
    "ESSEX",
    "GREATER LONDON",
    "KENT",
    "DEVON",
    "GWENT",
)  # one for each region, in the script's order
LETTERS = "DSTF"
CODES = [f"E1200000{n}" for n in range(1, 10)] + ["W92000004"]
RENT_COLUMNS = ("AB", "AF", "AJ", "AN")


def month(n):
    """The first day of a month, from January 1995."""
    return date(1995 + n // 12, n % 12 + 1, 1)


def price(cell, n):
    """The price of a cell's home in a month."""
    return round((100_000 + 1_000 * cell) * (1 + GROWTH) ** n)


def sale(cell, n, number, **changed):
    """One line of Land Registry's file."""
    row = {"id": f"{{{cell}-{n}-{number}}}", "price": price(cell, n),
           "day": f"{month(n)} 00:00", "postcode": f"AA{cell} 1AA", "type": LETTERS[cell % 4],
           "new": "N", "tenure": "F", "number": str(number), "flat": "", "street": "HIGH STREET",
           "locality": "", "town": "TOWN", "district": "DISTRICT",
           "county": COUNTIES[cell // 4], "category": "A", "status": "A"}  # fmt: skip
    return list((row | changed).values())


def sales(months):
    """Each cell has homes that sell every 7 or 11 months, so each month has a sale."""
    return [sale(cell, n, f"{step}/{n % step}") for cell in range(40) for step in (7, 11)
            for n in range(months)]  # fmt: skip


def _csv(rows):
    out = io.StringIO()
    csv.writer(out, quoting=csv.QUOTE_ALL).writerows(rows)
    return out.getvalue()


def _serial(n):
    return str((month(n) - date(1899, 12, 30)).days)


def _row(place, cells):
    return [(f"{column}{place}", text, words) for column, text, words in cells]


def rents(months):
    """The ONS's rents: 500 pounds and 10 more for each cell, up 1% a month from 2015."""
    rows = [_row(3, [("A", "Time period", True), ("B", "Area code", True)])]
    for n in range(240, months):
        for r, code in enumerate(["K02000001", *CODES]):
            cells = [("A", _serial(n), False), ("B", code, True)]
            for k, column in enumerate(RENT_COLUMNS):
                level = (RENT + 10 * ((r - 1) * 4 + k)) * 1.01 ** (n - 240)
                cells.append((column, str(level), False))
            rows.append(_row(len(rows) + 4, cells))
    return workbook(rows, sheet="Table 1")


def older_rents():
    """The ONS's older index: 50 in 2005 and 100 in 2015. Wales starts in 2010, at 80."""
    letters = [chr(ord("B") + k) for k in range(len(CODES))]
    rows = [_row(3, [("A", "Region Code", True)]
                 + [(c, code, True) for c, code in zip(letters, CODES, strict=True)])]  # fmt: skip
    for n in range(120, 245):
        cells = [("A", _serial(n), False)]
        for column, code in zip(letters, CODES, strict=True):
            welsh, start = code.startswith("W"), 180 if code.startswith("W") else 120
            first = 80 if welsh else 50
            level = first + (100 - first) * (n - start) / (240 - start)
            text = "[x]" if n < start else str(level)
            cells.append((column, text, text == "[x]"))
        rows.append(_row(len(rows) + 4, cells))
    return workbook(rows, sheet="Table 1")


def ons(months, first, step):
    """An ONS series, with its notes and its yearly and quarterly rows."""
    rows = [["Title", "RENTS"], [], ["1995", "1"], ["1995 Q1", "2"], ["1994 DEC", "9"]]
    names = [f"{month(n):%b}".upper() for n in range(12)]
    rows += [[f"{1995 + n // 12} {names[n % 12]}", str(first + step * n)]
             for n in range(months + 2)]  # fmt: skip
    return _csv(rows)


def bank(months):
    """The Bank of England's file: the mortgage rate, Bank Rate, the gilt yield, the pound."""
    lines = ["DATE,IUMBV34,IUMBEDR,IUMAMNPY,XUMLUSS"]
    for n in range(months + 1):
        end = month(n + 1) - timedelta(days=1)
        lines.append(f"{end:%d %b %Y},{5 + n / 100},3,4,1.5")
    return "\n".join(lines) + "\n"


def average(months):
    """The UK House Price Index's file, with a region that the study doesn't use."""
    names = ("DetachedPrice", "SemiDetachedPrice", "TerracedPrice", "FlatPrice")
    lines = [",".join(("Date", "RegionName", "AreaCode", *names))]
    lines += [f"{month(n):%d/%m/%Y},Scotland,S92000003,1,1,1,1" for n in range(3)]
    lines += [f"{month(-1):%d/%m/%Y},North East,E12000001,1,1,1,1"]
    lines += [f"{month(n):%d/%m/%Y},x,{code}," + ",".join(str(price(r * 4 + k, n))
                                                         for k in range(4))
              for n in range(months + 1) for r, code in enumerate(CODES)]  # fmt: skip
    return "\n".join(lines) + "\n"


def equities(months):
    """French's file: 1% a month over a bill rate of 0.2%, then a yearly table."""
    lines = ["This file was made up", "", ",Mkt-RF,SMB,HML,RF"]
    lines += [f"{month(n):%Y%m},1.00,0,0,0.20" for n in range(-3, months + 1)]
    lines += ["", " Annual Factors", ",Mkt-RF,SMB,HML,RF", "1996,5,0,0,1"]
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("Developed_3_Factors.csv", "\n".join(lines))
    return out.getvalue()


def fund(months, first, dividend):
    """A listed fund at 100 whose first dividend comes six months after its first price."""
    bars = []
    for n in range(first, months + 1):
        for day in (2, 20):
            paid = dividend if day == 20 and n >= first + 6 else 0.0
            bars.append([f"{month(n).replace(day=day)}T00:00:00+00:00",
                         {"Close": 100.0 if day == 20 else 1.0, "Dividends": paid}])  # fmt: skip
    bars.append([f"{month(months).replace(day=28)}T00:00:00+00:00", {"Close": float(np.nan)}])
    return json.dumps(bars)


def files(months):
    """Every file of the script but Land Registry's, by its name."""
    return {"average.csv": average(months), "rents.xlsx": rents(months),
            "rents-2005.xlsx": older_rents(), "rents-1988.csv": ons(months, 20.0, 0.25),
            "rpi.csv": ons(months, 146.0, 0.5), "bank.csv": bank(months),
            "equities.zip": equities(months), "IUKP.L.json": fund(months, 200, 1.0),
            "IYR.json": fund(months, 100, 2.0)}  # fmt: skip


def write(root, months, extra=()):
    """Write a staging folder's raw files."""
    raw = root / "raw"
    raw.mkdir(parents=True)
    for name, data in files(months).items():
        (raw / name).write_bytes(data if isinstance(data, bytes) else data.encode())
    (raw / "pp-1995.csv").write_text(_csv(sales(months)))
    (raw / "pp-1996.csv").write_text(_csv(extra))
