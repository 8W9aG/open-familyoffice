"""AQR's data library: the monthly factor returns of AQR's papers (#602).

Two files, each an Excel workbook (:data:`FILES`):

- ``qmj``: Quality Minus Junk, Factors, Monthly. One column for each country, such as USA,
  and the aggregates, such as Global.
- ``vme``: Value and Momentum Everywhere, Factors, Monthly. VAL and MOM everywhere, and one
  value and one momentum column for each market, such as VALLS_VME_US90.

AQR's terms of use forbid reproducing, distributing or publishing its information without
its written consent. So the dataset is ``publish: derived``: the values stay private on the
Modal Volume, and the site shows only results computed from them. The data library asks
users to cite "AQR Capital Management, LLC." AQR rebuilds the whole history at each update,
so each pull reads the whole file, and the store keeps each revision as a new line.

A workbook is a zip of XML parts. :func:`cells` reads one sheet with the standard library,
and caps the download and each part at :data:`MAX` bytes.
"""

from __future__ import annotations

import io
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from datetime import UTC, datetime

from open_familyoffice.store import Bar

URL = "https://www.aqr.com/-/media/AQR/Documents/Insights/Data-Sets/"
# Each file's name at URL, and the sheet that holds its returns.
FILES = {
    "qmj": ("Quality-Minus-Junk-Factors-Monthly.xlsx", "QMJ Factors"),
    "vme": ("Value-and-Momentum-Everywhere-Factors-Monthly.xlsx", "VME Factors"),
    "bab": ("Betting-Against-Beta-Equity-Factors-Monthly.xlsx", "BAB Factors"),  # #587
}
MAX = 20 * 1024 * 1024  # the most bytes that a download, or a part inside it, may have
AGENT = "open-familyoffice"  # a generic client name, with no personal details
_MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
_STRINGS = "xl/sharedStrings.xml"


def _part(archive: zipfile.ZipFile, name: str) -> bytes:
    """One part of the workbook, if it is no larger than :data:`MAX`.

    Args:
        archive: The workbook.
        name: The part's path inside it.

    Returns:
        The part's bytes.

    Raises:
        ValueError: The part is over :data:`MAX` bytes.
    """
    info = archive.getinfo(name)
    if info.file_size > MAX:
        raise ValueError(f"{name}: the part is over {MAX} bytes")
    return archive.read(info)  # zipfile reads no more than the stated size, and checks the CRC


def cells(data: bytes, sheet: str) -> list[dict[str, str]]:
    """The text of each row of one sheet of a workbook.

    Args:
        data: The workbook's bytes.
        sheet: The sheet's name.

    Returns:
        One dict for each row, in order, from each cell's column letters to its text. A
        cell with no value is left out. A shared string is replaced by its text.

    Raises:
        ValueError: The workbook has no sheet of that name.
    """
    archive = zipfile.ZipFile(io.BytesIO(data))
    book = ET.fromstring(_part(archive, "xl/workbook.xml"))  # noqa: S314 (sizes are capped)
    links = ET.fromstring(_part(archive, "xl/_rels/workbook.xml.rels"))  # noqa: S314
    targets = {link.get("Id"): link.attrib["Target"] for link in links}
    sheets = {s.get("name"): targets[s.get(_ID)] for s in book.iter(f"{_MAIN}sheet")}
    if sheet not in sheets:
        raise ValueError(f"no sheet {sheet!r}: the workbook has {', '.join(map(str, sheets))}")
    target = sheets[sheet]
    path = target.removeprefix("/") if target.startswith("/") else f"xl/{target}"
    # pragma: no mutate, equivalent: with no shared strings, no cell indexes the list
    strings: list[str] = []  # pragma: no mutate
    if _STRINGS in archive.namelist():
        shared = ET.fromstring(_part(archive, _STRINGS))  # noqa: S314 (sizes are capped)
        strings = ["".join(t.text or "" for t in item.iter(f"{_MAIN}t")) for item in shared]
    rows = []
    for row in ET.fromstring(_part(archive, path)).iter(f"{_MAIN}row"):  # noqa: S314
        found = {}
        for cell in row.findall(f"{_MAIN}c"):
            value = cell.find(f"{_MAIN}v")
            if value is None or value.text is None:
                continue
            column = cell.attrib["r"].rstrip("0123456789")
            found[column] = strings[int(value.text)] if cell.get("t") == "s" else value.text
        rows.append(found)
    return rows


def bars(rows: list[dict[str, str]], column: str) -> list[Bar]:
    """One column of a sheet, as monthly bars.

    The sheet has notes, then a header row whose first cell is "DATE". Then it has one row
    for each month, dated "MM/DD/YYYY" on the month's last day. The returns are fractions.

    Args:
        rows: The sheet's rows (:func:`cells`).
        column: The column's name in the header row, such as "USA".

    Returns:
        The bars, one for each month with a value, at 00:00 UTC of its date, each with the
        field "value". A row with no date, such as a blank row, is left out.

    Raises:
        ValueError: No row starts with "DATE", or the column is not in that row.
    """
    header = next((i for i, row in enumerate(rows) if row.get("A") == "DATE"), None)
    if header is None:
        raise ValueError("no header row: an AQR sheet's starts with DATE")
    names = {name: letters for letters, name in rows[header].items() if letters != "A"}
    if column not in names:
        raise ValueError(f"no column {column!r}: the file has {', '.join(names)}")
    letters = names[column]
    out = []
    for row in rows[header + 1 :]:
        try:
            # pragma: no mutate, equivalent: strptime refuses any default with no date
            day = datetime.strptime(row.get("A", ""), "%m/%d/%Y").replace(
                tzinfo=UTC
            )  # pragma: no mutate
        except ValueError:
            continue  # a blank row, or a note below the data
        if text := row.get(letters):
            out.append(Bar(day.isoformat(), {"value": float(text)}))
    return out


def fetch(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull one factor from AQR's data library.

    Args:
        symbol: The file and the column, such as "qmj.USA" or "vme.VAL" (:data:`FILES`).
        horizon: Unused: the files are monthly.
        last: Unused: every pull reads the whole history.

    Returns:
        The bars, one for each month (:func:`bars`).

    Raises:
        ValueError: The symbol's file is not one of :data:`FILES`, or the download is over
            :data:`MAX` bytes.
    """
    del horizon, last  # the files are monthly, and every pull reads the whole history
    name, _, column = symbol.partition(".")
    if name not in FILES:
        raise ValueError(f"{symbol}: the file must be one of {', '.join(FILES)}")
    file, sheet = FILES[name]
    headers = {"User-Agent": AGENT}  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(URL + file, headers=headers)  # noqa: S310
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        # pragma: no mutate, equivalent: any read past MAX shows the download is too big
        data = response.read(MAX + 1)  # pragma: no mutate
    if len(data) > MAX:
        raise ValueError(f"{symbol}: the download is over {MAX} bytes")
    return bars(cells(data, sheet), column)
