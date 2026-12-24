"""Map the benchmark input-output tables to the 49 industry portfolios of the French library (#3887).

The Bureau of Economic Analysis (BEA) publishes, for each benchmark year, how much each industry
buys of each commodity (the Use table). This script gives every industry of a table to one of
the 49 portfolios, and adds up the flows between portfolios. The rules were posted on #3887
before any return was read:

- BEA's own concordance gives an industry's SIC codes. From 1997 on it gives NAICS codes, and
  the Census Bureau's concordances take those back to SIC codes.
- The industry goes to the portfolio that holds most of its four-digit SIC codes, by the ranges
  of the French library. A tie goes to the code that comes first.
- :data:`MAIN_SIC` and :data:`SIC_1982` name the industries that this count cannot place.
- Accounts with no industry behind them are dropped (:func:`dropped`).

It reads the files that ``FILES`` names from a folder, and writes the flows and the map:

    uv run --with openpyxl python scripts/industry_links_map.py <folder>
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

PAPER = Path(__file__).resolve().parents[1] / "papers" / "industry-links-after-publication"
FILES = {
    "sic_ranges": "french/Siccodes49/Siccodes49.txt",
    "use_1982": "bea/1982/82-6DT.DAT",
    "use_1987": "bea/1987/d2/TBL2-87.DAT",
    "use_1992": "bea/1992b/d2/SICUSE.TXT",
    "use_1997": "bea/1997/NAICSUseDetail.txt",
    "use_2002": "bea/2002/REV_NAICSUseDetail 4-24-08.txt",
    "use_2007": "bea/det2/IOUse_Before_Redefinitions_PRO_2007_Detail.xlsx",
    "use_2012": "bea/det/IOUse_Before_Redefinitions_PRO_DET.xlsx",
    "use_2017": "bea/sup/IOUse_Before_Redefinitions_PRO_2017_Detail.xlsx",
    "codes_1987": "bea/1987/d1/SIC-IO.DOC",
    "codes_1992": "bea/1992b/d1/Sic-IO.txt",
    "codes_1997": "bea/1997/NAICS-IO.xls",
    "codes_2002": "bea/2002/Appendix A_rev 4-24-08.xls",
    "naics_1997": "conc/1997_NAICS_to_1987_SIC.xls",
    "naics_2002": "conc/2002_NAICS_to_1987_SIC.xls",
    "naics_2007": "conc/2007_to_2002_NAICS.xls",
    "naics_2012": "conc/2012_to_2007_NAICS.xls",
    "naics_2017": "conc/2017_to_2012_NAICS.xlsx",
}
YEARS = (1982, 1987, 1992, 1997, 2002, 2007, 2012, 2017)
SIC_YEARS = (1982, 1987, 1992)  # the tables whose industries are groups of SIC codes
OTHER = "Other"  # the portfolio of every SIC code that no range holds
# The accounts of the SIC tables from 78 up are government, imports, scrap, inventories and
# final demand. 71.01 is owner-occupied housing, and 71.0202 is royalties.
LAST_ACCOUNT, NO_INDUSTRY = 77, {"710100", "710202"}
# The same accounts of the NAICS tables: management of companies, owner-occupied housing,
# households and customs duties.
NOT_INDUSTRIES = {"550000", "551114", "5310HS", "531HSO", "S00800", "814000",
                  "4200ID"}  # fmt: skip
CONSTRUCTION = 1500  # the SIC code of accounts 11 and 12, whose lists name no code of their own
# The industries of 1982 that the list of 1987 does not have, with their SIC codes of 1977.
SIC_1982 = {
    "140101": 2011, "140102": 2013, "140103": 2016, "140104": 2017, "143200": 2099,
    "170200": 2291, "170300": 2292, "170400": 2293, "170500": 2294, "171002": 2299,
    "200902": 2492, "240200": 2621, "240300": 2631, "240602": 2661, "240704": 2646,
    "260502": 2795, "260801": 2753, "260804": 2793, "270101": 2812, "270102": 2813,
    "270103": 2816, "270104": 2819, "270105": 2869, "320301": 3031, "320302": 3069,
    "361800": 3293, "380200": 3332, "380300": 3333, "380500": 3339, "470403": 3549,
    "490400": 3565, "500001": 3592, "500002": 3599, "510101": 3573, "510300": 3576,
    "530100": 3825, "530600": 3623, "540600": 3636, "560400": 3662, "580300": 3693,
    "580500": 3699, "610602": 2451, "620100": 3811, "630100": 3832, "640600": 3962,
    "640701": 3963, "640702": 3964, "760100": 7810,
}  # fmt: skip
# The industries that shared codes put in the wrong portfolio, with the SIC code that the
# industry's own title names. For example, the count puts food stores in wholesale trade.
MAIN_SIC = {
    "311611": 2011, "311942": 2099, "321920": 2448, "33131A": 3334, "331313": 3334,
    "333315": 3861, "333316": 3861, "33331A": 3581, "333415": 3585, "33299B": 3484,
    "33451A": 3829, "334515": 3825, "335311": 3612, "336310": 3714, "336350": 3714,
    "336390": 3714, "336500": 3743, "336612": 3732, "336991": 3751, "336992": 3795,
    "337215": 2542, "339111": 3821, "339112": 3841, "339113": 3842, "339920": 3949,
    "33999A": 3999, "339990": 3999, "444000": 5211, "445000": 5411, "512200": 3652,
    "516110": 7375, "519130": 7375, "525000": 6722, "532A00": 7359, "541700": 8731,
    "621900": 8099, "700200": 6141, "720100": 7011, "721000": 7011, "7211A0": 7011,
    "812200": 7261,
}  # fmt: skip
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


def portfolio(sic: int, ranges: Iterable[tuple[int, int, str]]) -> str:
    """The French portfolio that holds a SIC code.

    Args:
        sic: The four-digit code.
        ranges: The library's ranges.

    Returns:
        The portfolio's name, which is "Other" for a code outside every range.
    """
    return next((name for low, high, name in ranges if low <= sic <= high), OTHER)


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


def to_sic(codes: Iterable[tuple[str, bool]], chain: Sequence[Mapping[str, list[str]]]
           ) -> list[tuple[int, bool]]:  # fmt: skip
    """Take codes back to four-digit SIC codes.

    Args:
        codes: The codes or prefixes, with whether each is shared.
        chain: The concordances to apply in turn, newest first. The last one gives SIC codes.

    Returns:
        The SIC codes, each once, in order.
    """
    out: dict[int, bool] = {}
    for prefix, shared in codes:
        now = [c for c in chain[0] if c.startswith(prefix)]
        for table in chain:
            now = [old for c in now for old in table.get(c, [])]
        for c in now:
            out[int(c)] = out.get(int(c), True) and shared
    return list(out.items())


def majority(sics: Sequence[tuple[int, bool]], ranges: Sequence[tuple[int, int, str]]
             ) -> str | None:  # fmt: skip
    """The portfolio that holds most of an industry's SIC codes.

    Args:
        sics: The industry's codes, with whether each is shared. Shared codes count only when
            the industry has no code of its own.
        ranges: The library's ranges.

    Returns:
        The portfolio, or None for an industry with no code. A tie goes to the first code.
    """
    own = [c for c, shared in sics if not shared] or [c for c, _ in sics]
    count = Counter(portfolio(c, ranges) for c in own)
    return count.most_common(1)[0][0] if count else None


def dropped(code: str, year: int) -> bool:
    """Whether an account has no industry behind it.

    Args:
        code: The industry's code.
        year: The table's year.

    Returns:
        True for government, scrap, imports, inventories, final demand, value added,
        owner-occupied housing, households and management of companies.
    """
    if year in SIC_YEARS:
        return not code.isdigit() or int(code[:2]) > LAST_ACCOUNT or code in NO_INDUSTRY
    return code in NOT_INDUSTRIES or not code[:1].isdigit() or code.startswith("49100")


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
            cells = line.split("\t")[:4:1] if "\t" in line else [line[:6], line[7:13], "", line[15:24]]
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


def aggregate(flows: Table, home: Mapping[str, str]) -> dict[tuple[str, str], float]:
    """Add up the flows between portfolios.

    Args:
        flows: The flows between industries, in $ million. A negative flow counts as none.
        home: Each industry's portfolio.

    Returns:
        The flow from the first portfolio of each pair to the second.
    """
    total: dict[tuple[str, str], float] = defaultdict(float)
    for (seller, buyer), value in flows.items():
        if seller in home and buyer in home and value > 0:
            total[home[seller], home[buyer]] += value
    return dict(total)


def sheet(path: Path, name: str | None = None) -> list[list[Any]]:  # pragma: no cover (Excel files that CI lacks)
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


def tables(folder: Path) -> tuple[list[str], dict[int, Table], dict[int, dict[str, str]]]:  # pragma: no cover (reads the files that BEA and the Census Bureau publish)
    """Read every table, and give each of its industries a portfolio.

    Args:
        folder: The folder that holds ``FILES``.

    Returns:
        The portfolios in order, each year's Use table, and each year's map.
    """
    at = {key: folder / name for key, name in FILES.items()}
    text = {k: p.read_text("latin-1") for k, p in at.items()
            if p.suffix.lower() in {".txt", ".dat", ".doc"}}  # fmt: skip
    names, ranges = french_ranges(text["sic_ranges"])
    old = {y: pairs(sheet(at[f"naics_{y}"]), 3 if y == 1997 else 2) for y in YEARS[3:]}  # noqa: PLR2004
    every = {c: [c] for v in (*old[1997].values(), *old[2002].values()) for c in (x.zfill(4) for x in v)}
    use = {y: use_text(text[f"use_{y}"], y) for y in YEARS[:5]}
    use |= {y: use_rows(sheet(at[f"use_{y}"], str(y))) for y in YEARS[5:]}
    maps: dict[int, dict[str, str]] = {}
    lists = {y: sic_concordance(text[f"codes_{y}"]) for y in (1987, 1992)}
    lists[1982] = {**lists[1992], **lists[1987]}
    chains = {1997: [old[1997]], 2002: [old[2002]], 2007: [old[2007], old[2002]],
              2012: [old[2012], old[2007], old[2002]],
              2017: [old[2017], old[2012], old[2007], old[2002]]}  # fmt: skip
    for year in YEARS:
        codes = {c for pair in use[year] for c in pair if not dropped(c, year)}
        if year not in SIC_YEARS:
            source = at.get(f"codes_{year}", at[f"use_{year}"])
            lists[year] = naics_concordance(sheet(source, "naics"), codes)
        chain = [every] if year in SIC_YEARS else chains[year]
        maps[year] = {c: majority(to_sic(lists[year].get(c, []), chain), ranges) or ""
                      for c in sorted(codes)}  # fmt: skip
        if year in SIC_YEARS:
            maps[year] |= {c: portfolio(CONSTRUCTION, ranges) for c in codes if c[:2] in {"11", "12"}}
        maps[year] |= {c: portfolio(MAIN_SIC[c], ranges) for c in codes if c in MAIN_SIC}
    maps[1982] |= {c: portfolio(sic, ranges) for c, sic in SIC_1982.items()}
    return names, use, maps




def main(args: Sequence[str] | None = None) -> None:  # pragma: no cover (reads the files that BEA and the Census Bureau publish)
    """Write the flows and the map.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("folder", type=Path)
    given = parser.parse_args(args)
    names, use, maps = tables(given.folder)
    PAPER.mkdir(parents=True, exist_ok=True)
    with (PAPER / "flows.jsonl").open("w", encoding="utf-8") as file:
        for year in YEARS:
            home = {c: name for c, name in maps[year].items() if name}
            total = aggregate(use[year], home)
            for seller in names:
                row = {b: round(total[seller, b]) for b in names if total.get((seller, b), 0) >= 0.5}  # noqa: PLR2004
                file.write(json.dumps({"table": year, "seller": seller, "sells_to": row}) + "\n")
            print(year, len(home), "mapped;", "unplaced:", [c for c, n in maps[year].items() if not n],
                  "empty:", [n for n in names if n not in home.values()])  # fmt: skip
    with (PAPER / "map.jsonl").open("w", encoding="utf-8") as file:
        for year in YEARS:
            groups: dict[str, list[str]] = defaultdict(list)
            for code, name in maps[year].items():
                groups[name].append(code)
            for name in names:
                file.write(json.dumps({"table": year, "portfolio": name, "industries": groups[name]}) + "\n")


if __name__ == "__main__":  # pragma: no cover
    main()
