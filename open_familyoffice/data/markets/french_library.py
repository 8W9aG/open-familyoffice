"""Daily factors and industry returns from the Kenneth R. French Data Library (#330, #3887).

The library rebuilds each file's whole history each month, so a pull reads the whole file. A
symbol is "<file>.<column>", such as "ff5.SMB", because the three- and five-factor files each
have their own SMB and HML.
"""

from __future__ import annotations

import io
import math
import urllib.request
import zipfile
from datetime import date

from open_familyoffice.data.markets import web
from open_familyoffice.store.store import Bar

FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRENCH_FILES = {
    "ff3": "F-F_Research_Data_Factors_daily_CSV.zip",  # Mkt-RF, SMB, HML, RF, from 1926
    "ff5": "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",  # adds RMW and CMA, from 1963
    "mom": "F-F_Momentum_Factor_daily_CSV.zip",  # Mom, from 1926
    # The value-weighted returns of 49 industries, from 1926. The file's equal-weighted returns
    # follow in a second section, which french_bars does not read.
    "ind49": "49_Industry_Portfolios_daily_CSV.zip",
}
FRENCH_MISSING = (-99.99, -999.0)  # the library's marks of a missing value, in percent
# The most bytes a French download, or the file inside it, may have. The industries' file has
# 21 MB, and grows by about 0.2 MB a year.
FRENCH_MAX = 40 * 1024 * 1024


def french(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull one daily series from the Kenneth R. French Data Library (#330).

    The library rebuilds the whole history each month, so each pull reads the whole file.
    :meth:`open_familyoffice.store.store.Store.record` keeps only the values that changed, so a
    revision becomes a new line.

    Args:
        symbol: The file and the column, such as "ff5.SMB" (:data:`FRENCH_FILES`).
        horizon: Unused: the files are daily.
        last: Unused: every pull reads the whole history.

    Returns:
        The bars, one per day, each with the field "value" (:func:`french_bars`).

    Raises:
        ValueError: The symbol's file is not one of :data:`FRENCH_FILES`, or the download or
            the file in it is over :data:`FRENCH_MAX` bytes.
    """
    del horizon, last  # the files are daily, and every pull reads the whole history
    name, _, column = symbol.partition(".")
    if name not in FRENCH_FILES:
        raise ValueError(f"{symbol}: the file must be one of {', '.join(FRENCH_FILES)}")
    url = FRENCH_URL + FRENCH_FILES[name]
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        data = web.read_bounded(response, f"{symbol}: the download", FRENCH_MAX)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        what = f"{symbol}: the file in the download"
        raw = web.unzip(archive, archive.infolist()[0], what, FRENCH_MAX)
    text = raw.decode("latin-1")  # pragma: no mutate, equivalent: a codec's name ignores case
    return french_bars(text, column)


def french_bars(text: str, column: str) -> list[Bar]:
    """One column of a French daily file, as bars.

    The file has notes, then a header line that starts with a comma, then one row per day
    as "YYYYMMDD, value, ...", in percent. A blank line ends the rows. A copyright line or a
    second section comes after it, and neither is read.

    Args:
        text: The file's text.
        column: The column's name in the header line, such as "Mkt-RF".

    Returns:
        The bars, one per day at 00:00 UTC, each with the field "value" as a fraction, so
        0.09% is 0.0009. A value in :data:`FRENCH_MISSING` is left out.

    Raises:
        ValueError: The file has no header line, the column is not in it, or a row's day is
            not a date.
    """
    lines = text.splitlines()
    header = next((i for i, line in enumerate(lines) if line.startswith(",")), None)
    if header is None:
        raise ValueError("no header line: a French file's starts with a comma")
    names = [name.strip() for name in lines[header].split(",")[1:]]
    if column not in names:
        raise ValueError(f"no column {column!r}: the file has {', '.join(names)}")
    index = names.index(column) + 1
    bars = []
    for line in lines[header + 1 :]:
        cells = [cell.strip() for cell in line.split(",")]
        day = cells[0]
        if not day.isdigit():
            break  # the blank line after the last day
        value = float(cells[index])
        if math.isfinite(value) and value not in FRENCH_MISSING:
            time = f"{date.fromisoformat(day)}T00:00:00+00:00"  # refuses a malformed day
            bars.append(Bar(time, {"value": value / 100}))
    return bars
