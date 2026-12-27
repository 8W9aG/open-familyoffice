"""Find which S&P 100 companies name each other as customers, from their 10-Ks (#3734).

The spillover study (``scripts/event_spillover.py``) needs the links between companies as they
were known at each date. A 10-K gives two of them:

- **The customers it names.** The SEC asks a company for its large customers. Some name them.
  A sentence counts when it has a member's name, a percentage, a word for sales and a word for
  a customer. Many filings put the names in a table after a phrase on customers of 10% or
  more. So a name in the :data:`REACH` characters after such a phrase counts too.
- **Its SIC code**, from the header that EDGAR wrote when it accepted the filing. EDGAR's
  submissions index gives only today's code.

``spillover_names`` holds the members' names, and the pairs that a reader found not to be
customers. This script writes one row a 10-K to ``events/links/<CIK>.jsonl`` in a staging
folder, for ``modal volume put``:

    uv run python scripts/spillover_links.py [--root DIR]

It needs ``SEC_USER_AGENT``. The filings stay in ``raw/`` beside the rows, so a second run
reads only the new ones.
"""

from __future__ import annotations

import argparse
import gzip
import html
import json
import os
import re
import sys
import urllib.request
import zlib
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
from multiprocessing import get_context
from pathlib import Path
from typing import Any, NamedTuple

from labinacan.progress import Progress

sys.path.insert(0, str(Path(__file__).resolve().parent))

from event_filings_pull import TEXT_URL, ciks, limited  # noqa: E402
from spillover_names import NAMES, NOT_CUSTOMERS  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.filings.filing_times import utc_text  # noqa: E402
from open_familyoffice.data.filings.filings import _submissions  # noqa: E402
from open_familyoffice.data.filings.spinoffs import Get, retried  # noqa: E402
from open_familyoffice.data.markets import fetchers, web  # noqa: E402

STAGING = Path.home() / ".cache/open-familyoffice/volume-staging/spillover-3734"
FOLDER = Path("events") / "links"  # the rows' folder, in the store's layout
FORMS = ("10-K", "10-KT")  # an annual report, and one for a shorter first year
START = "2007-10-01"  # so that every company has a 10-K when the sample starts in 2009
READERS, WORKERS = 12, 8  # downloads at a time under one limit, and processes that read them
CHUNK, CAP = 1 << 18, 60_000_000  # bytes a read, and the most that is read of one filing
DOCUMENT = re.compile(rb"<DOCUMENT>\s*<TYPE>([^\s<]+)")
KEPT = re.compile(rb"10-K|EX-13")  # the report, and the annual report that it may point to
REST = re.compile(rb"EX-(?:3[12]|99|101)|GRAPHIC|XML|ZIP|EXCEL")  # what comes after them
FILER = re.compile(r"CENTRAL INDEX KEY:\s*(\d+)")
SIC = re.compile(r"STANDARD INDUSTRIAL CLASSIFICATION:[^\n\[]*\[(\d{3,4})\]")
HEAD = 20_000  # the characters that hold the header of a filing
DROPPED = re.compile(r"<(script|style|ix:header)\b.*?</\1>", re.I | re.S)
BREAK = re.compile(r"</?(?:p|div|tr|li|br|h\d|table)\b[^>]*>", re.I)
TAG = re.compile(r"<[^>]{0,5000}>")
SHORT = re.compile(r"\b(Inc|Corp|Co|Ltd|Cos|U\.S|vs|No|St|Mr|Dr)\.\s")  # no sentence ends here
SENTENCE = re.compile(r"(?<=[.;:])\s+(?=[A-Z(•])")
SHARE = re.compile(r"\d\s?%|\bper\s?cent\b")
SALES = re.compile(r"\b(?:sales|revenues?|turnover)\b", re.I)
CUSTOMER = re.compile(r"\b(?:customers?|sales to|sold to|accounted for|represent(?:ed|s|ing)?|"
                      r"derived from|attributable to|purchas\w+)\b", re.I)  # fmt: skip
TEN = r"(?:10|ten)\s?(?:%|percent)"
LARGE = re.compile(rf"customers?[^.]{{0,160}}\b{TEN}|{TEN}[^.]{{0,160}}\bcustomers?", re.I)
REACH = 700  # the characters after such a phrase that can hold the names
LONGEST = 1500  # the most characters of a sentence
MEMBERS = {ticker: re.compile(pattern) for ticker, pattern in NAMES.items()}


class Report(NamedTuple):
    """One annual report of a company."""

    cik: int
    accepted: str  # the acceptance time, ISO 8601 in UTC
    accession: str


def annual(pages: Sequence[Mapping[str, Sequence[str]]], cik: int) -> Iterator[Report]:
    """The annual reports on a company's submissions pages.

    Args:
        pages: The columns of each page.
        cik: The company's CIK.

    Yields:
        Each report accepted since :data:`START`.
    """
    for page in pages:
        for n, form in enumerate(page["form"]):
            when = page["acceptanceDateTime"][n]
            if form in FORMS and when >= START:
                yield Report(cik, utc_text(when), page["accessionNumber"][n])


def trimmed(raw: bytes) -> bytes:
    """A filing's header, its report and its Exhibit 13, without the other documents.

    Args:
        raw: The start of the filing's full text.

    Returns:
        The parts, in order.
    """
    parts = re.split(rb"(?=<DOCUMENT>)", raw)
    return b"".join([parts[0], *(p for p in parts[1:]
                                 if (m := DOCUMENT.match(p)) and KEPT.match(m[1]))])  # fmt: skip


def leading(chunks: Iterable[bytes], packed: bool) -> bytes:
    """The start of a filing, up to the first document that comes after its report.

    A filing's pictures and data can be 50 MB, and the report comes before them.

    Args:
        chunks: The reply's bytes, in order.
        packed: Whether the reply is compressed with gzip.

    Returns:
        The bytes read, unpacked.
    """
    unpack, out, seen = zlib.decompressobj(31), bytearray(), 0
    for chunk in chunks:
        remaining = CAP - len(out)
        out += unpack.decompress(chunk, remaining) if packed else chunk[:remaining]
        if any(REST.match(kind) for kind in DOCUMENT.findall(out, max(0, seen - 200))):
            break
        if len(out) >= CAP:
            break
        seen = len(out)
    return bytes(out)


def sec_start(url: str) -> bytes:
    """The start of one filing's full text on EDGAR (:func:`leading`).

    Args:
        url: The filing's URL.

    Returns:
        Its bytes, unpacked.
    """
    headers = {"User-Agent": web.contact(os.environ["SEC_USER_AGENT"]), "Accept-Encoding": "gzip"}
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as reply:  # noqa: S310 (a fixed https URL)
        packed = reply.headers.get("Content-Encoding") == "gzip"
        return leading(iter(partial(reply.read, CHUNK), b""), packed)


def kept(report: Report, folder: Path) -> Path:
    """Where a report stays on this machine.

    Args:
        report: The report.
        folder: The folder of the raw filings.

    Returns:
        The path.
    """
    return folder / f"{report.cik}-{report.accession}.gz"


def download(report: Report, folder: Path, get: Get) -> None:
    """Keep one report's text, unless it is there already.

    Args:
        report: The report.
        folder: The folder of the raw filings.
        get: Reads the start of one filing.
    """
    path = kept(report, folder)
    if path.is_file():
        return
    url = TEXT_URL.format(cik=report.cik, folder=report.accession.replace("-", ""),
                          accession=report.accession)  # fmt: skip
    part = path.with_suffix(".part")  # a stopped run leaves no half of a filing under its name
    part.write_bytes(gzip.compress(trimmed(get(url)), 3))
    part.rename(path)


def industry(words: str, cik: int) -> str | None:
    """A company's SIC code, from the header of its filing.

    Args:
        words: The filing's text.
        cik: The company's CIK. A filing can have several filers.

    Returns:
        The code, or None when the header gives none.
    """
    for block in words[:HEAD].split("FILER:")[1:]:
        found = FILER.search(block)
        if found and int(found[1]) == cik:
            code = SIC.search(block)
            return code[1] if code else None
    return None


def plain(words: str) -> str:
    """A filing's words with its markup dropped, and a full stop where a block ends.

    Args:
        words: The HTML.

    Returns:
        The text, on one line.
    """
    words = TAG.sub(" ", BREAK.sub(". ", DROPPED.sub(" ", words)))
    words = re.sub(r"\s+", " ", html.unescape(words))
    return SHORT.sub(r"\1 ", re.sub(r"(?:\. ?){2,}", ". ", words))


def passages(words: str) -> Iterator[str]:
    """The passages that can name a large customer.

    Args:
        words: The plain text.

    Yields:
        Each sentence on a share of sales, then the text after each phrase on large customers.
    """
    for sentence in SENTENCE.split(words):
        if len(sentence) < LONGEST and all(p.search(sentence) for p in (SHARE, SALES, CUSTOMER)):
            yield sentence
    for found in LARGE.finditer(words):
        yield words[found.start() : found.end() + REACH]


def named(words: str) -> dict[str, str]:
    """The members that a report's passages name, each with the shortest such passage.

    Args:
        words: The plain text.

    Returns:
        The passages, by the ticker of the member named.
    """
    out: dict[str, str] = {}
    for passage in passages(words):
        for ticker, pattern in MEMBERS.items():
            if pattern.search(passage) and len(passage) < len(out.get(ticker, passage + " ")):
                out[ticker] = passage
    return out


def row(report: Report, folder: Path, own: Mapping[int, Sequence[str]]) -> dict[str, Any]:
    """What one report says of its company's links.

    Args:
        report: The report.
        folder: The folder of the raw filings.
        own: The tickers of each CIK.

    Returns:
        The report's times and SIC code, the customers it names, and the other members that
        its passages name, which a reader found not to be customers.
    """
    words = gzip.decompress(kept(report, folder).read_bytes()).decode("utf-8", "replace")
    found = {t: p for t, p in named(plain(words)).items() if t not in own[report.cik]}
    wrong = {t for t in found for s in own[report.cik] if (s, t) in NOT_CUSTOMERS}
    return {**report._asdict(), "sic": industry(words, report.cik),
            "customers": {t: p for t, p in sorted(found.items()) if t not in wrong},
            "others": sorted(wrong)}  # fmt: skip


def owners(registry: units.Registry) -> dict[int, list[str]]:
    """The tickers of each CIK that was in the S&P 100.

    Args:
        registry: The registry.

    Returns:
        The tickers, by CIK. One CIK can have two, such as DowDuPont's and DuPont's.
    """
    out: dict[int, list[str]] = {cik: [] for cik in ciks(registry)}
    for ticker, unit in registry.tickers.items():
        for source in unit.sources:
            number = source.symbol.split("@")[0]
            if source.dataset == "sec-edgar" and number.isdecimal() and int(number) in out:
                out[int(number)].append(ticker)
    return out


def pairs(registry: units.Registry, folder: Path) -> Iterator[dict[str, Any]]:
    """The pairs of a supplier and a customer that the 10-Ks name.

    Args:
        registry: The registry.
        folder: The rows that :func:`pull` wrote.

    Yields:
        One row a pair: the filing years of its first and last 10-K, and how many there are.
    """
    years: dict[tuple[str, str], list[str]] = defaultdict(list)
    for cik, tickers in owners(registry).items():
        for line in (folder / f"{cik}.jsonl").read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            for customer in row["customers"]:
                years[tickers[0], customer].append(row["accepted"][:4])
    for (supplier, customer), found in sorted(years.items()):
        yield {"sample": "links", "type": "customer named", "supplier": supplier,
               "customer": customer, "first": min(found), "last": max(found),
               "reports": len(found)}  # fmt: skip


def pull(root: Path, own: Mapping[int, Sequence[str]], index: Get, get: Get,
         say: Callable[[str], None] = print) -> int:  # fmt: skip
    """Read every company's annual reports, and write their rows under ``root``.

    Args:
        root: The staging folder.
        own: The tickers of each CIK.
        index: Reads one page of the submissions index.
        get: Reads the start of one filing.
        say: Prints the summary.

    Returns:
        The number of reports.
    """
    raw = root / "raw"
    for folder in (raw, root / FOLDER):
        folder.mkdir(parents=True, exist_ok=True)
    every: list[Report] = []
    progress = Progress("companies listed", len(own))
    with ThreadPoolExecutor(READERS) as pool:
        for cik, pages in zip(own, pool.map(lambda c: _submissions(c, index, None), own),
                              strict=True):  # fmt: skip
            every += sorted(annual(pages, cik), key=lambda r: r.accepted)
            progress.step()
    progress = Progress("reports downloaded", len(every))
    with ThreadPoolExecutor(READERS) as pool:
        for _ in pool.map(lambda r: download(r, raw, get), every):
            progress.step()
    progress = Progress("reports read", len(every))
    lines: dict[int, list[str]] = {cik: [] for cik in own}
    with ProcessPoolExecutor(WORKERS, get_context("spawn")) as pool:  # threads ran before
        for got in pool.map(partial(row, folder=raw, own=own), every, chunksize=8):
            lines[got["cik"]].append(json.dumps(got, sort_keys=True) + "\n")
            progress.step()
    for cik, rows in lines.items():
        (root / FOLDER / f"{cik}.jsonl").write_text("".join(rows), encoding="utf-8")
    say(f"{len(every)} reports of {len(own)} companies under {root / FOLDER}")
    return len(every)


def main(args: Sequence[str] | None = None) -> None:
    """Pull every company's annual reports into the staging folder.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--root", type=Path, default=STAGING)
    root = parser.parse_args(args).root
    pull(root, owners(units.load()), limited(retried(fetchers._sec)), limited(retried(sec_start)))


if __name__ == "__main__":  # pragma: no cover
    main()
