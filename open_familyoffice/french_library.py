"""Daily factors from the Kenneth R. French Data Library (#330).

The library rebuilds each factor file's whole history each month, so a pull reads the whole
file. A symbol is "<file>.<column>", such as "ff5.SMB", because the three- and five-factor
files each have their own SMB and HML.
"""

from __future__ import annotations

import io
import urllib.request
import zipfile

from open_familyoffice.store import Bar

FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRENCH_FILES = {
    "ff3": "F-F_Research_Data_Factors_daily_CSV.zip",  # Mkt-RF, SMB, HML, RF, from 1926
    "ff5": "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",  # adds RMW and CMA, from 1963
    "mom": "F-F_Momentum_Factor_daily_CSV.zip",  # Mom, from 1926
}
FRENCH_MISSING = (-99.99, -999.0)  # the library's marks of a missing value, in percent
FRENCH_MAX = 20 * 1024 * 1024  # the most bytes a French download, or the file inside it, may have


def french(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull one daily factor from the Kenneth R. French Data Library (#330).

    The library rebuilds the whole history each month, so each pull reads the whole file.
    :meth:`open_familyoffice.store.Store.record` keeps only the values that changed, so a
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
        # The check below refuses an oversize download either way: the cap only bounds the read.
        data = response.read(FRENCH_MAX + 1)  # pragma: no mutate, equivalent
    if len(data) > FRENCH_MAX:
        raise ValueError(f"{symbol}: the download is over {FRENCH_MAX} bytes")
    archive = zipfile.ZipFile(io.BytesIO(data))
    info = archive.infolist()[0]
    if info.file_size > FRENCH_MAX:
        raise ValueError(f"{symbol}: the file in the download is over {FRENCH_MAX} bytes")
    raw = archive.read(info)  # zipfile reads no more than the stated size, and checks the CRC
    text = raw.decode("latin-1")  # pragma: no mutate, equivalent: a codec's name ignores case
    return french_bars(text, column)


def french_bars(text: str, column: str) -> list[Bar]:
    """One column of a French daily file, as bars.

    The file has notes, then a header line that starts with a comma, then one row per day
    as "YYYYMMDD, value, ...", in percent. A blank line and a copyright line end it.

    Args:
        text: The file's text.
        column: The column's name in the header line, such as "Mkt-RF".

    Returns:
        The bars, one per day at 00:00 UTC, each with the field "value" as a fraction, so
        0.09% is 0.0009. A value in :data:`FRENCH_MISSING` is left out.

    Raises:
        ValueError: The file has no header line, or the column is not in it.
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
            break  # the blank line before the copyright
        value = float(cells[index])
        if value not in FRENCH_MISSING:
            bars.append(Bar(f"{day[:4]}-{day[4:6]}-{day[6:]}T00:00:00+00:00",
                            {"value": value / 100}))  # fmt: skip
    return bars
