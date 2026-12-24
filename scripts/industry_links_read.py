"""Read the input-output tables and the lists of industry codes (#3887).

``scripts/industry_links_map.py`` uses it. The Bureau of Economic Analysis (BEA) changed the
layout of its files with almost every benchmark year.
"""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

SIC_YEARS = (1982, 1987, 1992)  # the tables whose industries are groups of SIC codes
Table = dict[tuple[str, str], float]  # (the commodity, the industry that uses it) -> $ million


def french_ranges(text: str) -> tuple[list[str], list[tuple[int, int, str]]]:
    """Read the SIC ranges of the French library's industries.

    Args:
        text: The library's definition file.

    Returns:
        The industries' names in order, and each range as (first code, last code, name).
    """
    names: list[str] = []
    ranges = []
    for line in text.splitlines():
        if head := re.match(r"\s?\d+ (\w+)\s+\S", line):
            names.append(head[1])
        elif found := re.match(r"\s+(\d{4})-(\d{4})", line):
            ranges.append((int(found[1]), int(found[2]), names[-1]))
    return names, ranges


def expand(text: str) -> list[tuple[str, bool]]:
    """Read a list of codes such as ``"0251-3, *019"``.

    Args:
        text: The list. A range names only the digits that change in its last code, and an
            asterisk marks a code that several industries share.

    Returns:
        Each code or prefix, with whether it is shared.
    """
    codes = []
    for part in re.findall(r"\*?\s?\d+(?:-\d+)?\*?", text):
        shared = "*" in part
        first, _, last = part.replace("*", "").strip().partition("-")
        end = first[: len(first) - len(last)] + last if last else first
        codes += [(str(c).zfill(len(first)), shared) for c in range(int(first), int(end) + 1)]
    return codes


def sic_concordance(text: str) -> dict[str, list[tuple[str, bool]]]:
    """Read BEA's list of the SIC codes in each industry, for 1987 or 1992.

    Args:
        text: The document. An industry is a line such as ``1.0100  Dairy farm products  024``,
            and its codes can go on over the next lines. Notes in parentheses are left out.

    Returns:
        Each six-digit industry's codes, as :func:`expand` gives them.
    """
    found: dict[str, list[tuple[str, bool]]] = {}
    code = ""
    for line in re.sub(r"\([^()]*\)", "", text).splitlines():
        if head := re.match(r"\s*(\d+)\.(\d{4})\s+(.*)", line):
            code = head[1].zfill(2) + head[2]
            tail = re.search(r"\s(\*?\d[\d\s,*-]*)$", head[3])
            found[code] = expand(tail[1]) if tail else []
        elif code and (more := re.search(r"(?:^|\s)(\*?\d[\d\s,*-]*)$", line)):
            found[code] += expand(more[1])
    return found


def plain(cell: Any) -> str:
    """A cell of a workbook as text, with a whole number written as one.

    Args:
        cell: The cell's value.

    Returns:
        The text. A code such as 1111.0 becomes "1111".
    """
    if isinstance(cell, float) and cell.is_integer():
        cell = int(cell)
    return "" if cell is None else str(cell).strip()


def naics_concordance(
    rows: Iterable[Sequence[Any]], industries: Iterable[str]
) -> dict[str, list[tuple[str, bool]]]:
    """Read BEA's list of the NAICS codes in each industry.

    Args:
        rows: The sheet's rows. An industry's row has its code, then its title, then its codes.
        industries: The industries of the Use table.

    Returns:
        Each industry's codes, as :func:`expand` gives them.
    """
    wanted, found = set(industries), {}
    for row in rows:
        cells = [plain(c) for c in row]
        at = next((i for i, c in enumerate(cells) if c in wanted), None)
        if at is not None:
            codes = [c for c in cells[at + 2 :] if re.match(r"[\d*][\d\s,*-]*$", c)]
            if codes and cells[at] not in found:
                found[cells[at]] = expand(", ".join(codes))
    return found


def pairs(rows: Iterable[Sequence[Any]], old: int) -> dict[str, list[str]]:
    """Read a concordance of the Census Bureau.

    Args:
        rows: The sheet's rows, with the new code first.
        old: The column of the old code.

    Returns:
        The old codes of each new code, in order.
    """
    found: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        new, past = plain(row[0]), plain(row[old])
        if new.isdigit() and past.isdigit():
            found[new].append(past)
    return dict(found)


def use_text(text: str, year: int) -> Table:
    """Read a Use table that BEA published as text.

    Args:
        text: The table.
        year: Its year, which decides the layout.

    Returns:
        The flows.
    """
    flows: Table = defaultdict(float)
    for line in text.splitlines():
        if year == 1982:  # noqa: PLR2004 (the year whose layout has no separators)
            cells = [line[:6], line[6:12], line[12:22]]  # in units of $100,000
        elif year in SIC_YEARS:
            cells = (
                line.split("\t")[:4:1] if "\t" in line else [line[:6], line[7:13], "", line[15:24]]
            )
            cells = [cells[0], cells[1], cells[3]]
        elif year == 1997:  # noqa: PLR2004 (the year with commas)
            quoted = line.replace('"', "").split(",")
            cells = [quoted[0], quoted[1], quoted[4]] if len(quoted) > 4 else []  # noqa: PLR2004
        else:
            cells = [line[:10], line[100:110], line[200:210]]
        if cells and re.match(r"\s*-?[\d.]+\s*$", cells[2]):
            flows[cells[0].strip(), cells[1].strip()] += float(cells[2])
    unit = 0.1 if year == 1982 else 1.0  # noqa: PLR2004 (the year in units of $100,000)
    return {pair: value * unit for pair, value in flows.items()}


def use_rows(rows: Iterable[Sequence[Any]]) -> Table:
    """Read a Use table from a workbook, with commodities down and industries across.

    Args:
        rows: The sheet's rows. The row that starts with "Code" names the industries.

    Returns:
        The flows.
    """
    flows, head = {}, []
    for row in rows:
        cells = [plain(c) for c in row]
        if cells and cells[0] == "Code":
            head = cells
        elif head and cells[0]:
            for i in range(2, len(cells)):
                if head[i] and isinstance(row[i], int | float):
                    flows[cells[0], head[i]] = float(row[i])
    return flows


def sheet(
    path: Path, name: str | None = None
) -> list[list[Any]]:  # pragma: no cover (Excel files that CI lacks)
    """Read a sheet of a workbook, old format or new.

    Args:
        path: The workbook.
        name: The start of the sheet's name, in any case, or None for the first sheet.

    Returns:
        The rows.
    """
    if path.suffix == ".xls":
        import xlrd

        old = xlrd.open_workbook(path).sheet_by_index(0)
        return [old.row_values(i) for i in range(old.nrows)]
    import openpyxl  # only this command reads new Excel files: ``uv run --with openpyxl``

    book = openpyxl.load_workbook(path, read_only=True)
    title = next(t for t in book.sheetnames if not name or t.lower().startswith(name))
    return [list(row) for row in book[title].iter_rows(values_only=True)]
