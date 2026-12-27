"""Pull the filings that mark an event of an S&P 100 company, from SEC EDGAR (#3729).

The store's ``sec-edgar`` series holds four 8-K items from each company's recent filings. The
event catalogue (``scripts/event_catalogue.py``) needs every item since 2008. So this script
reads every page of EDGAR's submissions index for each company. It keeps the 8-Ks, the late
filings (Form NT), the Schedules 13D and the 424B prospectuses. Two forms need their text:

- A Schedule 13D is listed for its filer and for its subject. The filing's header names the
  subject, and only a filing on the company itself is kept (:func:`subjects`).
- A 424B sells debt more often than shares. The cover says which (:func:`sells_shares`). A
  finance company's 424Bs are left out, because banks file thousands of structured notes.

Each filing is a row at its acceptance time, which EDGAR gives in UTC. The rows go to
``events/filings/<CIK>.jsonl`` in a staging folder, for ``modal volume put``:

    uv run python scripts/event_filings_pull.py [--root DIR]

It needs ``SEC_USER_AGENT``. A document's answer is kept in ``documents.json`` beside the rows,
so a second run reads only the new ones.
"""

from __future__ import annotations

import argparse
import json
import re
import threading
import time
import urllib.error
from collections.abc import Callable, Iterator, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import units
from open_familyoffice.data.filings.filing_times import utc_text
from open_familyoffice.data.filings.filings import NOT_FOUND, _submissions
from open_familyoffice.data.filings.spinoffs import GAP, Get, retried
from open_familyoffice.data.filings.spinoffs import text as plain
from open_familyoffice.data.markets import fetchers
from open_familyoffice.storage.symbol_windows import split

STAGING = Path.home() / ".cache/open-familyoffice/volume-staging/events-3729"
FOLDER = Path("events") / "filings"  # the rows' folder, in the store's layout
EDGAR = "sec-edgar"
INDEX = "index-history"  # a ticker with this series was in the S&P 100
START = "2008-01-01"  # the index's members are known from December 2008
EIGHT_K = "8-K"
LATE = ("NT 10-K", "NT 10-Q")
STAKES = ("SC 13D", "SCHEDULE 13D", "SC 13D/A", "SCHEDULE 13D/A")  # EDGAR renamed the form in 2024
PROSPECTUS = "424B"  # then a digit, such as 424B5
FINANCE = ((6000, 6499), (6700, 6799))  # SIC codes: banks, brokers, insurers, holding companies
WORKERS = 4  # requests at a time, all under one limit (:func:`limited`)
COVER = 4000  # the characters of a prospectus that count as its cover
TEXT_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{folder}/{accession}.txt"
PAGE_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{folder}/{document}"
SUBJECT = re.compile(r"SUBJECT COMPANY:.*?CENTRAL INDEX KEY:\s*(\d+)", re.S)
SHARES = re.compile(r"\bshares\b.{0,80}\b(?:common stock|common shares|ordinary shares|"
                    r"class [a-c]\b)|\bcommon stock\b", re.I | re.S)  # fmt: skip
NOT_SHARES = re.compile(r"\bnotes\b|\bdebentures\b|\bbonds\b|\bpreferred\b|\bwarrants\b|"
                        r"\bdepositary shares\b|\bmedium-term\b", re.I)  # fmt: skip


def limited(get: Get, gap: float = GAP) -> Get:
    """``get`` with ``gap`` seconds between the starts of requests, over every thread.

    Args:
        get: Reads one URL.
        gap: The least time between two requests, in seconds.

    Returns:
        The reader, which several threads can share.
    """
    lock, last = threading.Lock(), [0.0]

    def read(url: str) -> bytes:
        """Wait for this request's turn, then read the URL.

        Args:
            url: The URL.

        Returns:
            Its bytes.
        """
        with lock:
            time.sleep(max(0.0, last[0] + gap - time.monotonic()))
            last[0] = time.monotonic()
        return get(url)

    return read


def finance(sic: str) -> bool:
    """Whether a company's SIC code is in :data:`FINANCE`.

    Args:
        sic: The code as EDGAR gives it, or "".

    Returns:
        True for a finance company.
    """
    return sic.isdigit() and any(low <= int(sic) <= high for low, high in FINANCE)


def wanted(form: str, sic: str) -> bool:
    """Whether the catalogue reads a form of a company.

    Args:
        form: The form, such as "8-K".
        sic: The company's SIC code.

    Returns:
        True for an 8-K, a Form NT, a Schedule 13D, or a 424B of a company outside finance.
    """
    return (form == EIGHT_K or form in LATE or form in STAKES
            or (form.startswith(PROSPECTUS) and not finance(sic)))  # fmt: skip


def listed(pages: Sequence[dict[str, list[str]]], sic: str,
           start: str = START) -> Iterator[dict[str, Any]]:  # fmt: skip
    """The filings of :func:`wanted` forms on a company's submissions pages.

    Args:
        pages: The columns of each page.
        sic: The company's SIC code.
        start: The first day, YYYY-MM-DD.

    Yields:
        Each filing since ``start``: its acceptance time, form, 8-K items, accession
        number and primary document.
    """
    for page in pages:
        for n, form in enumerate(page["form"]):
            when = page["acceptanceDateTime"][n]
            if when >= start and wanted(form, sic):
                items = [i.strip() for i in page["items"][n].split(",") if i.strip()]
                yield {"accepted": utc_text(when), "form": form, "items": items,
                       "accession": page["accessionNumber"][n],
                       "document": page["primaryDocument"][n]}  # fmt: skip


def subjects(header: str) -> list[int]:
    """The CIKs of the companies that a Schedule 13D is on, from the filing's header.

    Args:
        header: The start of the filing's full text.

    Returns:
        The CIKs, or none when the header names no subject.
    """
    return [int(cik) for cik in SUBJECT.findall(header)]


def sells_shares(words: str) -> bool:
    """Whether a prospectus sells common stock and nothing else, by its cover.

    Args:
        words: The prospectus's plain text.

    Returns:
        True when the cover names common stock, and no debt, preferred stock or warrants.
    """
    cover = words[:COVER]
    return bool(SHARES.search(cover)) and not NOT_SHARES.search(cover)


def counts(row: dict[str, Any], cik: int, get: Get) -> bool:
    """Whether a filing that needs its text is an event of the company.

    Args:
        row: The filing (:func:`listed`).
        cik: The company's CIK.
        get: Reads one URL of the SEC's.

    Returns:
        For a Schedule 13D, whether it is on this company. For a 424B, whether it sells
        shares. False when EDGAR no longer serves the document.

    Raises:
        urllib.error.HTTPError: EDGAR answers with another error than 404.
    """
    stake = row["form"] in STAKES
    folder = row["accession"].replace("-", "")
    url = (TEXT_URL if stake else PAGE_URL).format(cik=cik, folder=folder, **row)
    try:
        raw = get(url)
    except urllib.error.HTTPError as error:
        if error.code != NOT_FOUND:
            error.add_note(f"{row['form']} of CIK {cik}: {url}")
            raise
        return False
    if stake:
        return cik in subjects(raw.decode("utf-8", "replace"))
    return sells_shares(plain(raw).strip())


def company(cik: int, get: Get, answers: dict[str, bool],
            start: str = START) -> tuple[str, list[dict[str, Any]]]:  # fmt: skip
    """One company's filings that mark an event, in time order.

    Args:
        cik: The company's CIK.
        get: Reads one URL of the SEC's.
        answers: What each document read before said (:func:`counts`), by CIK and accession
            number. New answers are added.
        start: The first day, YYYY-MM-DD.

    Returns:
        The company's SIC code, and its rows.
    """
    main = json.loads(get(fetchers.EDGAR_URL.format(cik=cik)))
    sic = str(main.get("sic", ""))
    rows = []
    for row in listed(_submissions(cik, get, None), sic, start):
        if row["form"] in STAKES or row["form"].startswith(PROSPECTUS):
            key = f"{cik}/{row['accession']}"
            if key not in answers:
                answers[key] = bool(row["document"]) and counts(row, cik, get)
            if not answers[key]:
                continue
        rows.append(row)
    return sic, sorted(rows, key=lambda r: (r["accepted"], r["accession"]))


def ciks(registry: units.Registry) -> list[int]:
    """The CIKs of every ticker that was in the S&P 100.

    Args:
        registry: The registry.

    Returns:
        The CIKs, each once, in order.
    """
    return sorted({int(split(s.symbol)[0]) for t in registry.tickers.values()
                   if any(s.dataset == INDEX for s in t.sources)
                   for s in t.sources if s.dataset == EDGAR})  # fmt: skip


def pull(root: Path, numbers: Sequence[int], get: Get,
         say: Callable[[str], None] = print, start: str = START,
         workers: int = WORKERS) -> int:  # fmt: skip
    """Write each company's rows under ``root``.

    Args:
        root: The staging folder.
        numbers: The companies' CIKs.
        get: Reads one URL of the SEC's.
        say: Prints the summary.
        start: The first day, YYYY-MM-DD.
        workers: The companies read at a time, all under the limit of ``get``.

    Returns:
        The number of rows.
    """
    (root / FOLDER).mkdir(parents=True, exist_ok=True)
    kept = root / "documents.json"
    answers: dict[str, bool] = json.loads(kept.read_text()) if kept.is_file() else {}
    progress, total = Progress("companies read", len(numbers)), 0
    try:
        with ThreadPoolExecutor(workers) as pool:
            for cik, (sic, rows) in zip(numbers, pool.map(
                    lambda c: company(c, get, answers, start), numbers), strict=True):  # fmt: skip
                lines = [json.dumps({**row, "sic": sic}, sort_keys=True) + "\n" for row in rows]
                (root / FOLDER / f"{cik}.jsonl").write_text("".join(lines), encoding="utf-8")
                total += len(rows)
                progress.step()
    finally:  # a stopped run keeps what it read
        kept.write_text(json.dumps(dict(answers), sort_keys=True), encoding="utf-8")
    say(f"{total} filings of {len(numbers)} companies under {root / FOLDER}")
    return total


def main(args: Sequence[str] | None = None) -> None:
    """Pull every company's filings into the staging folder.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--root", type=Path, default=STAGING)
    root = parser.parse_args(args).root
    pull(root, ciks(units.load()), limited(retried(fetchers._sec)))


if __name__ == "__main__":  # pragma: no cover
    main()
