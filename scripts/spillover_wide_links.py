"""Find which customers the 10-Ks of 1,000 US stocks a year name (#3884).

``scripts/event_spillover_wide.py`` tests whether a customer's earnings news moves its suppliers.
The suppliers are the stocks of ``scripts/event_wide_pull.py`` (#3733). This script finds their
customers in three steps:

1. ``companies.json``: each stock's CIK, names and 10-Ks. EDGAR lists the CIK of a stock that is
   listed today. A delisted stock's comes from its name (:func:`identified`).
2. ``passages/``: the passages of each 10-K that can name a large customer, by the rules of
   ``scripts/spillover_links.py``. The filings aren't kept. Each file is written once, so a
   stopped run resumes.
3. ``links.jsonl``: one row a 10-K, with the customers that it names (:func:`linked`).

A reader then judged each pair of a supplier and a customer, before any return was read. The
verdicts are in :data:`PAIRS`. ``--unread`` prints the pairs that have none. ``--filings`` then
stages the other filings of the suppliers that are left, which mark their own events:

    uv run python scripts/spillover_wide_links.py [--last YEAR] [--unread | --filings]

It needs ``SEC_USER_AGENT``, and the staged data of ``event_wide_pull``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_filings_pull as filings  # noqa: E402
import event_wide_pull as wide  # noqa: E402
import spillover_links as links  # noqa: E402
from event_filings_pull import TEXT_URL, limited  # noqa: E402
from spillover_names import NAMES  # noqa: E402

from open_familyoffice.data.markets import fetchers  # noqa: E402
from open_familyoffice.filings import _submissions  # noqa: E402
from open_familyoffice.spinoffs import Get, retried  # noqa: E402

ROOT = wide.ROOT.parent / "spillover-3884"
PAPER = Path(__file__).resolve().parents[1] / "papers" / "supplier-spillovers-wide"
PAIRS = PAPER / "pairs.jsonl"  # the reader's verdict on each pair
LINKS = "links.jsonl"  # the rows, in the staging folder
LOOKUP = "https://www.sec.gov/Archives/edgar/cik-lookup-data.txt"  # every name EDGAR has had
LAST = 2023  # the last year of the sample; the holdout needs later 10-Ks
OWN = "2014-12-01"  # the suppliers' own filings that can be near an entry from 2015
READERS, WORKERS = 12, 6  # downloads at a time under one limit, and processes that read them
NAMESAKES = 8  # the most companies of one name that are looked at
FORM = re.compile(r"\b(?:incorporated|inc|corporation|corp|company|companies|cos|co|limited|ltd|"
                  r"plc|l\.?p|llc|n\.?v|s\.?a|a\.?g|holdings?|group|trust|the|new|"
                  r"usa|adr|class [a-z])\b\.?", re.I)  # fmt: skip
STATE = re.compile(r"/[A-Za-z ]{2,4}/?\s*$| - .*$|\(.*?\)")  # "/DE/", and a share class
WORD = re.compile(r"[A-Za-z0-9]+")
SHOWN = 160  # the characters on each side of a name that a reader sees
SHORTEST = 3  # the letters of a name that can be looked for
ALSO = {
    "EPD": ("Enterprise Products", "Enterprise Crude"),
    "PAA": ("Plains Marketing",),
    "VLO": ("Valero",),
}  # the names under which a customer buys, where EDGAR gives only the parent's
COMMON = frozenset(
    {
        "advance",
        "bill",
        "box",
        "brands",
        "diagnostics",
        "fossil",
        "interactive",
        "key",
        "lemonade",
        "match",
        "mohawk",
        "networks",
        "northern",
        "people",
        "post",
        "rpm",
        "sea",
        "snap",
        "square",
        "strategy",
        "west",
    }
)  # names less their legal form that are common words, or another company's name


def core(name: str) -> list[str]:
    """The words of a company's name that tell it apart, less its legal form.

    Args:
        name: The name, such as "Best Buy Co., Inc.".

    Returns:
        The words, such as ["Best", "Buy"].
    """
    name = re.sub(r"['’`]", "", STATE.sub(" ", name))
    return WORD.findall(FORM.sub(" ", name))


def bare(name: str) -> str:
    """A name in one form, to compare names from two lists.

    Args:
        name: The name.

    Returns:
        Its :func:`core` in capitals with no spaces.
    """
    return "".join(w for w in core(name) if w.lower() != "and").upper()


def named(lines: Iterable[str]) -> dict[str, set[int]]:
    """The companies of each name on EDGAR.

    Args:
        lines: The lines of :data:`LOOKUP`, such as "CAVIUM, INC.:0001175609:".

    Returns:
        The CIKs, by the name's :func:`bare` form.
    """
    out: dict[str, set[int]] = defaultdict(set)
    for line in lines:
        name, _, rest = line.rstrip().rstrip(":").rpartition(":")
        if rest.isdecimal() and (key := bare(name)):
            out[key].add(int(rest))
    return out


def needed(years: Iterable[int], accepted: str) -> bool:
    """Whether a 10-K can be a stock's latest one while it is in the universe.

    Args:
        years: The years that it is in.
        accepted: When the 10-K was accepted, in ISO 8601.

    Returns:
        True when it comes at most 550 days before one of the years, or in it.
    """
    return any(f"{year - 2}-06-29" <= accepted[:10] <= f"{year}-12-31" for year in years)


def company(cik: int, years: Sequence[int], get: Get) -> dict[str, Any]:
    """A company's names and the 10-Ks that the study needs.

    Args:
        cik: Its CIK.
        years: The years that its stock is in the universe.
        get: Reads one URL of the SEC's.

    Returns:
        The CIK, the names and each report's acceptance time and accession number.
    """
    seen: list[dict[str, Any]] = []

    def kept(url: str) -> bytes:
        """Read a page and keep it, because the first one also holds the names.

        Args:
            url: The page's URL.

        Returns:
            Its bytes.
        """
        raw = get(url)
        seen.append(json.loads(raw))
        return raw

    pages = _submissions(cik, kept, None)
    names = [seen[0].get("name", ""), *(n["name"] for n in seen[0].get("formerNames", []))]
    found = sorted((r.accepted, r.accession) for r in links.annual(pages, cik)
                   if needed(years, r.accepted))  # fmt: skip
    return {"cik": cik, "names": [n for n in names if n], "reports": found}


def identified(years: Sequence[int], candidates: Iterable[int], get: Get) -> dict[str, Any] | None:
    """The company of a delisted stock, from those that have had its name.

    Args:
        years: The years that the stock is in the universe.
        candidates: The companies' CIKs.
        get: Reads one URL of the SEC's.

    Returns:
        The one company that filed a 10-K in those years (:func:`company`), or None when none
        did, or several.
    """
    ciks = sorted(candidates)
    if len(ciks) > NAMESAKES:
        return None
    found = [c for c in (company(cik, years, get) for cik in ciks) if c["reports"]]
    return found[0] if len(found) == 1 else None


def reused(bars: Iterable[str], gone: str) -> bool:
    """Whether a delisted stock's symbol belongs to another company now.

    Args:
        bars: The dates of its daily prices.
        gone: Its last day, or "null" for a listed stock.

    Returns:
        True when the prices go on after the last day.
    """
    return gone != "null" and max(bars, default="") > gone


def companies(staged: Path, lookup: Mapping[str, set[int]], last: int,
              get: Get) -> dict[str, dict[str, Any]]:  # fmt: skip
    """Every stock's company, for the stocks in the universe up to a year.

    Args:
        staged: The folder of ``event_wide_pull``.
        lookup: The companies of each name (:func:`named`).
        last: The last year.
        get: Reads one URL of the SEC's.

    Returns:
        Each symbol's company, or an entry with no report for a stock whose company isn't known.
    """

    def load(name: str) -> Any:
        """One staged file.

        Args:
            name: Its path in the folder.

        Returns:
            What it holds.
        """
        return json.loads((staged / name).read_text(encoding="utf-8"))

    listing = {r["symbol"]: r for r in load("listing.json")}
    ciks: dict[str, int] = load("ciks.json")
    years: dict[str, list[int]] = defaultdict(list)
    for year, names in load("universe.json").items():
        for symbol in names:
            if int(year) <= last and (staged / "daily" / f"{symbol}.txt").is_file():
                years[symbol].append(int(year))

    def one(symbol: str) -> dict[str, Any]:
        """One stock's company.

        Args:
            symbol: The stock.

        Returns:
            Its company, with the listing's name first.
        """
        given, gone = listing[symbol]["name"], listing[symbol]["delistingDate"]
        found: dict[str, Any] | None = None
        if symbol in ciks:
            found = company(int(ciks[symbol]), years[symbol], get)
        elif not reused(load(f"daily/{symbol}.txt"), gone):
            found = identified(years[symbol], lookup.get(bare(given), ()), get)
        found = found or {"cik": None, "names": [], "reports": []}
        return {**found, "names": [given, *found["names"]], "gone": gone}

    symbols, out = sorted(years), {}
    progress = Progress("companies identified", len(symbols))
    with ThreadPoolExecutor(READERS) as pool:
        for symbol, found in zip(symbols, pool.map(one, symbols), strict=True):
            out[symbol] = found
            progress.step()
    return out


def read(raw: bytes) -> list[str]:
    """The passages of a filing that can name a large customer.

    Args:
        raw: The start of the filing's full text.

    Returns:
        The passages (``spillover_links.passages``), each once.
    """
    words = links.plain(links.trimmed(raw).decode("utf-8", "replace"))
    return list(dict.fromkeys(p.strip() for p in links.passages(words)))


def passages(root: Path, found: Mapping[str, Mapping[str, Any]], get: Get) -> int:
    """Read each 10-K, and write its passages under ``root``.

    Args:
        root: The staging folder.
        found: The companies (:func:`companies`).
        get: Reads the start of one filing.

    Returns:
        The number of reports read now.
    """
    folder = root / "passages"
    folder.mkdir(parents=True, exist_ok=True)
    every = sorted({(c["cik"], accession) for c in found.values() for _, accession in c["reports"]})
    left = [(c, a) for c, a in every if not (folder / f"{c}-{a}.json").is_file()]
    progress = Progress("reports read", len(left))
    with ProcessPoolExecutor(WORKERS, get_context("spawn")) as readers:

        def one(report: tuple[int, str]) -> None:
            """Read one report, and write its file whole or not at all.

            Args:
                report: Its company's CIK and its accession number.
            """
            cik, accession = report
            url = TEXT_URL.format(cik=cik, folder=accession.replace("-", ""), accession=accession)
            kept = readers.submit(read, get(url)).result()
            part = folder / f"{cik}-{accession}.part"
            part.write_text(json.dumps(kept), encoding="utf-8")
            part.rename(part.with_suffix(".json"))

        with ThreadPoolExecutor(READERS) as pool:
            for _ in pool.map(one, left):
                progress.step()
    return len(left)


class Names:
    """The names that a passage can use for each customer."""

    def __init__(self, given: Mapping[str, Iterable[str]], fixed: Mapping[str, str]) -> None:
        """Index the names by their first word, so that a passage is matched to few of them.

        Args:
            given: The names of each symbol, as EDGAR and the listing give them.
            fixed: A regular expression for each S&P 100 company (``spillover_names``).
        """
        self.fixed = {symbol: re.compile(pattern) for symbol, pattern in fixed.items()}
        self.first: dict[str, list[tuple[str, re.Pattern[str]]]] = defaultdict(list)
        for symbol, names in given.items():
            for words in {tuple(w.lower() for w in core(name)) for name in names}:
                if len("".join(words)) >= SHORTEST and " ".join(words) not in COMMON:
                    joined = r"['’`]?\W{0,3}(?:and\W{1,2})?".join(map(re.escape, words))
                    pattern = re.compile(rf"\b{joined}\b", re.I)
                    self.first[words[0]].append((symbol, pattern))

    def find(self, passage: str) -> dict[str, int]:
        """The companies that a passage names.

        Args:
            passage: The passage.

        Returns:
            Where each one's name starts, by symbol. A word in small letters isn't a name.
        """
        out = {s: m.start() for s, p in self.fixed.items() if (m := p.search(passage))}
        words = re.sub(r"['’`]", "", passage).lower()
        for word in set(WORD.findall(words)) & self.first.keys():
            for symbol, pattern in self.first[word]:
                for match in pattern.finditer(passage):
                    if all(not w[0].islower() for w in WORD.findall(match[0]) if w != "and"):
                        out.setdefault(symbol, match.start())
                        break
        return out


def shown(passage: str, at: int) -> str:
    """The part of a passage around a name.

    Args:
        passage: The passage.
        at: Where the name starts.

    Returns:
        At most :data:`SHOWN` characters on each side.
    """
    return passage[max(0, at - SHOWN) : at + SHOWN]


def linked(root: Path, found: Mapping[str, Mapping[str, Any]],
           customers: Names) -> list[dict[str, Any]]:  # fmt: skip
    """The customers that each 10-K names, before a reader judges them.

    Args:
        root: The staging folder, with the passages.
        found: The companies (:func:`companies`).
        customers: The names to look for.

    Returns:
        One row a stock and 10-K. ``customers`` holds the shortest passage for each symbol.
    """
    out = []
    of: dict[int, set[str]] = defaultdict(set)
    for symbol, mine in found.items():
        of[mine["cik"]].add(symbol)
    for symbol, mine in sorted(found.items()):
        for accepted, accession in mine["reports"]:
            path = root / "passages" / f"{mine['cik']}-{accession}.json"
            best: dict[str, tuple[int, str]] = {}
            for passage in json.loads(path.read_text(encoding="utf-8")):
                for customer, at in customers.find(passage).items():
                    size = len(passage)
                    if customer not in of[mine["cik"]] and size < best.get(customer, (1 << 30,))[0]:
                        best[customer] = (size, shown(passage, at))
            texts = {c: text for c, (_, text) in sorted(best.items())}
            out.append({"supplier": symbol, "cik": mine["cik"], "accepted": accepted,
                        "accession": accession, "customers": texts})  # fmt: skip
    return out


def verdicts(path: Path) -> dict[tuple[str, str], bool]:
    """The reader's verdict on each pair.

    Args:
        path: The file of :data:`PAIRS`.

    Returns:
        Whether the second company is a customer of the first, by the pair.
    """
    if not path.is_file():
        return {}
    rows = map(json.loads, path.read_text(encoding="utf-8").splitlines())
    return {(r["supplier"], r["customer"]): r["buys"] for r in rows}


def judged(rows: Iterable[Mapping[str, Any]],
           read_before: Mapping[tuple[str, str], bool]) -> list[dict[str, Any]]:  # fmt: skip
    """The rows of :func:`linked` with only the companies that a reader found to be customers.

    Args:
        rows: The rows.
        read_before: The verdicts (:func:`verdicts`).

    Returns:
        The rows. ``customers`` is a list of symbols.

    Raises:
        ValueError: A pair has no verdict.
    """
    rows = list(rows)
    unread = {(r["supplier"], c) for r in rows for c in r["customers"]} - read_before.keys()
    if unread:
        raise ValueError(f"{len(unread)} pairs have no verdict, such as {min(unread)}")
    return [{**r, "customers": [c for c in r["customers"] if read_before[r["supplier"], c]]}
            for r in rows]  # fmt: skip


def followed(staged: Path, found: Mapping[str, Mapping[str, Any]]) -> dict[str, list[str]]:
    """The names of the stocks that can be a source: listed, with a consensus.

    Args:
        staged: The folder of ``event_wide_pull``.
        found: The companies (:func:`companies`).

    Returns:
        The names, by symbol.
    """
    return {
        symbol: [*company["names"], *ALSO.get(symbol, ())]
        for symbol, company in found.items()
        if company["cik"]
        and company["gone"] == "null"
        and (staged / "earnings" / f"{symbol}.txt").stat().st_size > len("[]")
    }


def main(args: Sequence[str] | None = None) -> None:
    """Stage the 10-Ks' passages, then write the links that they give.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--staged", type=Path, default=wide.ROOT)
    parser.add_argument("--pairs", type=Path, default=PAIRS)
    parser.add_argument("--last", type=int, default=LAST, help="the last year of the universe")
    parser.add_argument("--unread", action="store_true", help="print the pairs with no verdict")
    parser.add_argument("--filings", action="store_true", help="stage the suppliers' filings")
    given = parser.parse_args(args)
    if given.filings:
        text = (given.root / LINKS).read_text(encoding="utf-8")
        rows = judged(map(json.loads, text.splitlines()), verdicts(given.pairs))
        ciks = sorted({r["cik"] for r in rows if r["customers"]})
        filings.pull(given.root, ciks, limited(retried(fetchers._sec)), start=OWN,
                     workers=READERS)  # fmt: skip
        return
    if given.unread:
        known, seen = verdicts(given.pairs), set()
        for row in map(json.loads, (given.root / LINKS).read_text(encoding="utf-8").splitlines()):
            for customer, text in row["customers"].items():
                pair = row["supplier"], customer
                if pair not in known and pair not in seen:
                    seen.add(pair)
                    print(f"{row['supplier']} -> {customer}: {text}")
        return
    get = limited(retried(fetchers._sec))
    given.root.mkdir(parents=True, exist_ok=True)
    kept = given.root / f"companies-{given.last}.json"
    if not kept.is_file():
        names = named(get(LOOKUP).decode("latin-1").splitlines())
        every = companies(given.staged, names, given.last, get)
        kept.write_text(json.dumps(every), encoding="utf-8")
    found = json.loads(kept.read_text(encoding="utf-8"))
    passages(given.root, found, limited(retried(links.sec_start)))
    rows = linked(given.root, found, Names(followed(given.staged, found), NAMES))
    lines = [json.dumps(row, sort_keys=True) + "\n" for row in rows]
    (given.root / LINKS).write_text("".join(lines), encoding="utf-8")
    pairs = {(r["supplier"], c) for r in rows for c in r["customers"]}
    print(f"{len(rows)} reports of {len({r['supplier'] for r in rows})} stocks name "
          f"{len(pairs)} pairs under {given.root / LINKS}")  # fmt: skip


if __name__ == "__main__":  # pragma: no cover
    main()
