"""Map the benchmark input-output tables to the 49 French industry portfolios (#3887).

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
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from industry_links_read import (  # noqa: E402
    SIC_YEARS,
    Table,
    french_ranges,
    naics_concordance,
    pairs,
    sheet,
    sic_concordance,
    use_rows,
    use_text,
)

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
OTHER = "Other"  # the portfolio of every SIC code that no range holds
# The accounts of the SIC tables from 78 up are government, imports, scrap, inventories and
# final demand. 71.01 is owner-occupied housing, and 71.0202 is royalties.
LAST_ACCOUNT, NO_INDUSTRY = 77, {"710100", "710202"}
# The same accounts of the NAICS tables: management of companies, owner-occupied housing,
# households and customs duties.
NOT_INDUSTRIES = {"550000", "551114", "5310HS", "531HSO", "S00800", "814000", "4200ID"}
CONSTRUCTION = 1500  # the SIC code of accounts 11 and 12, whose lists name no code of their own
# The industries of 1982 that the list of 1987 does not have, with their SIC codes of 1977.
SIC_1982 = {
    "140101": 2011,
    "140102": 2013,
    "140103": 2016,
    "140104": 2017,
    "143200": 2099,
    "170200": 2291,
    "170300": 2292,
    "170400": 2293,
    "170500": 2294,
    "171002": 2299,
    "200902": 2492,
    "240200": 2621,
    "240300": 2631,
    "240602": 2661,
    "240704": 2646,
    "260502": 2795,
    "260801": 2753,
    "260804": 2793,
    "270101": 2812,
    "270102": 2813,
    "270103": 2816,
    "270104": 2819,
    "270105": 2869,
    "320301": 3031,
    "320302": 3069,
    "361800": 3293,
    "380200": 3332,
    "380300": 3333,
    "380500": 3339,
    "470403": 3549,
    "490400": 3565,
    "500001": 3592,
    "500002": 3599,
    "510101": 3573,
    "510300": 3576,
    "530100": 3825,
    "530600": 3623,
    "540600": 3636,
    "560400": 3662,
    "580300": 3693,
    "580500": 3699,
    "610602": 2451,
    "620100": 3811,
    "630100": 3832,
    "640600": 3962,
    "640701": 3963,
    "640702": 3964,
    "760100": 7810,
}
# The industries that shared codes put in the wrong portfolio, with the SIC code that the
# industry's own title names. For example, the count puts food stores in wholesale trade.
MAIN_SIC = {
    "311611": 2011,
    "311942": 2099,
    "321920": 2448,
    "33131A": 3334,
    "331313": 3334,
    "333315": 3861,
    "333316": 3861,
    "33331A": 3581,
    "333415": 3585,
    "33299B": 3484,
    "33451A": 3829,
    "334515": 3825,
    "335311": 3612,
    "336310": 3714,
    "336350": 3714,
    "336390": 3714,
    "336500": 3743,
    "336612": 3732,
    "336991": 3751,
    "336992": 3795,
    "337215": 2542,
    "339111": 3821,
    "339112": 3841,
    "339113": 3842,
    "339920": 3949,
    "33999A": 3999,
    "339990": 3999,
    "444000": 5211,
    "445000": 5411,
    "512200": 3652,
    "516110": 7375,
    "519130": 7375,
    "525000": 6722,
    "532A00": 7359,
    "541700": 8731,
    "621900": 8099,
    "700200": 6141,
    "720100": 7011,
    "721000": 7011,
    "7211A0": 7011,
    "812200": 7261,
}


def portfolio(sic: int, ranges: Iterable[tuple[int, int, str]]) -> str:
    """The French portfolio that holds a SIC code.

    Args:
        sic: The four-digit code.
        ranges: The library's ranges.

    Returns:
        The portfolio's name, which is "Other" for a code outside every range.
    """
    return next((name for low, high, name in ranges if low <= sic <= high), OTHER)


def to_sic(
    codes: Iterable[tuple[str, bool]], chain: Sequence[Mapping[str, list[str]]]
) -> list[tuple[int, bool]]:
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


def majority(
    sics: Sequence[tuple[int, bool]], ranges: Sequence[tuple[int, int, str]]
) -> str | None:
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


def tables(
    folder: Path,
) -> tuple[
    list[str], dict[int, Table], dict[int, dict[str, str]]
]:  # pragma: no cover (reads the files that BEA and the Census Bureau publish)
    """Read every table, and give each of its industries a portfolio.

    Args:
        folder: The folder that holds ``FILES``.

    Returns:
        The portfolios in order, each year's Use table, and each year's map.
    """
    at = {key: folder / name for key, name in FILES.items()}
    text = {
        k: p.read_text("latin-1")
        for k, p in at.items()
        if p.suffix.lower() in {".txt", ".dat", ".doc"}
    }
    names, ranges = french_ranges(text["sic_ranges"])
    old = {y: pairs(sheet(at[f"naics_{y}"]), 3 if y == 1997 else 2) for y in YEARS[3:]}  # noqa: PLR2004
    every = {
        c: [c] for v in (*old[1997].values(), *old[2002].values()) for c in (x.zfill(4) for x in v)
    }
    use = {y: use_text(text[f"use_{y}"], y) for y in YEARS[:5]}
    use |= {y: use_rows(sheet(at[f"use_{y}"], str(y))) for y in YEARS[5:]}
    maps: dict[int, dict[str, str]] = {}
    lists = {y: sic_concordance(text[f"codes_{y}"]) for y in (1987, 1992)}
    lists[1982] = {**lists[1992], **lists[1987]}
    chains = {
        1997: [old[1997]],
        2002: [old[2002]],
        2007: [old[2007], old[2002]],
        2012: [old[2012], old[2007], old[2002]],
        2017: [old[2017], old[2012], old[2007], old[2002]],
    }
    for year in YEARS:
        codes = {c for pair in use[year] for c in pair if not dropped(c, year)}
        if year not in SIC_YEARS:
            source = at.get(f"codes_{year}", at[f"use_{year}"])
            lists[year] = naics_concordance(sheet(source, "naics"), codes)
        chain = [every] if year in SIC_YEARS else chains[year]
        maps[year] = {
            c: majority(to_sic(lists[year].get(c, []), chain), ranges) or "" for c in sorted(codes)
        }
        if year in SIC_YEARS:
            maps[year] |= {
                c: portfolio(CONSTRUCTION, ranges) for c in codes if c[:2] in {"11", "12"}
            }
        maps[year] |= {c: portfolio(MAIN_SIC[c], ranges) for c in codes if c in MAIN_SIC}
    maps[1982] |= {c: portfolio(sic, ranges) for c, sic in SIC_1982.items()}
    return names, use, maps


def main(
    args: Sequence[str] | None = None,
) -> None:  # pragma: no cover (reads the files that BEA and the Census Bureau publish)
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
                row = {
                    b: round(total[seller, b]) for b in names if total.get((seller, b), 0) >= 0.5
                }  # noqa: PLR2004
                file.write(json.dumps({"table": year, "seller": seller, "sells_to": row}) + "\n")
            print(
                year,
                len(home),
                "mapped;",
                "unplaced:",
                [c for c, n in maps[year].items() if not n],
                "empty:",
                [n for n in names if n not in home.values()],
            )
    with (PAPER / "map.jsonl").open("w", encoding="utf-8") as file:
        for year in YEARS:
            groups: dict[str, list[str]] = defaultdict(list)
            for code, name in maps[year].items():
                groups[name].append(code)
            for name in names:
                file.write(
                    json.dumps({"table": year, "portfolio": name, "industries": groups[name]})
                    + "\n"
                )


if __name__ == "__main__":  # pragma: no cover
    main()
