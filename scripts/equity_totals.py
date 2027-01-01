"""List the stored lines of ``equity`` that a wider total gave by mistake (#5138).

Before #5138, ``sec-xbrl`` read the total with noncontrolling interests as a restatement of the
company's own equity. This reads each registered company's companyfacts file by the old rule and
by the new one. It writes the lines that only the old rule gives to
``registry/corrections/equity-totals.json``. ``filings.equity_totals`` leaves those out of each
read of a store. It keeps the lines that the list has already, because a store can still hold them.
It needs ``SEC_USER_AGENT``, or a folder of saved files:

    uv run python scripts/equity_totals.py [--facts <folder>]

The old rule read every filing. So a run after 2027-01-01 also lists filings that no store read by
the old rule. Those entries match no stored line, so they change nothing.
"""

from __future__ import annotations

import argparse
import json
import math
from collections.abc import Mapping
from multiprocessing import Pool
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import units
from open_familyoffice.data.filings import equity_totals, spinoffs, xbrl, xbrl_recent
from open_familyoffice.data.markets import fetchers
from open_familyoffice.storage.symbol_windows import first_filing, window

Row = tuple[str, str, float]  # a period end, its filing date and the value
WORKERS = 4  # the processes that read files
# The seconds that a process waits before each request. The SEC allows ten requests a second.
WAIT = 0.5


def old_rule(document: Mapping[str, Any], since: str = "") -> list[Row]:
    """A company's equity as ``xbrl.facts`` read it before #5138.

    Args:
        document: The company-facts file.
        since: The first filing date to read, or "" for every filing.

    Returns:
        Each first value and restatement. The first concept wins only a tie of a period end and
        a filing.
    """
    found: xbrl.Values = {}
    for concept in reversed(xbrl.FIELDS["equity"][0]):
        found |= xbrl._values(document, concept, False, since, -math.inf)
    return xbrl.first_and_restated([(end, filed, value) for (end, filed), value in found.items()])


def false_lines(document: Mapping[str, Any], since: str = "") -> set[tuple[str, str]]:
    """The lines that a store must not give, because only the old rule reads them.

    A few lines have the right value one filing early: the total came first, and then the
    company's own equity was the same. Those aren't false, and a store has no other line for them.

    Args:
        document: The company-facts file.
        since: The first filing date to read, or "" for every filing.

    Returns:
        The ``(filing date, period end)`` pairs.
    """
    old, new = old_rule(document, since), xbrl.facts(document, "equity", since)
    moved = {(end, value) for end, _, value in set(new) - set(old)}
    return {(filed, end) for end, filed, value in set(old) - set(new) if (end, value) not in moved}


def company(job: tuple[str, set[str], Path | None]) -> tuple[str, set[tuple[str, str]]]:
    """Read one company's file, and find its false lines.

    Args:
        job: The CIK, the first filing date of each of its windows, and the folder of saved
            files. With no folder, the file comes from the SEC.

    Returns:
        The CIK, and its false lines in any window.
    """
    cik, dates, folder = job
    if folder is None:  # with the filings that the SEC's file doesn't have yet (#5089)
        get = spinoffs.paced(fetchers._sec, WAIT)
        document = xbrl_recent.cached_facts(int(cik), fetchers.XBRL_URL, get, {})
    else:
        document = json.loads((folder / f"CIK{int(cik):010d}.json").read_bytes())
    return cik, set().union(*(false_lines(document, since) for since in dates))


def text(found: Mapping[str, set[tuple[str, str]]]) -> str:
    """The list as JSON, with one company on each line.

    Args:
        found: Each CIK's ``(filing date, period end)`` pairs.

    Returns:
        The file's text. A company with no pair is left out.
    """
    rows = []
    for cik in sorted(found, key=int):
        filings: dict[str, list[str]] = {}
        for filed, end in sorted(found[cik]):
            filings.setdefault(filed, []).append(end)
        if filings:
            rows.append(f'"{cik}": {json.dumps(filings, separators=(",", ":"))}')
    return "{\n" + ",\n".join(rows) + "\n}\n"


def main() -> None:
    """Read every registered company, and write the list."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--facts", type=Path, help="a folder of saved CIK##########.json files")
    folder = parser.parse_args().facts
    wanted: dict[str, set[str]] = {}
    for ticker in units.load().tickers.values():
        for source in ticker.sources:
            if source.dataset == equity_totals.DATASET:
                wanted.setdefault(window(source.symbol)[0], set()).add(first_filing(source.symbol))
    found, progress = {}, Progress("companies read", len(wanted))
    jobs = [(cik, dates, folder) for cik, dates in wanted.items()]
    with Pool(WORKERS) as pool:
        for cik, lines in pool.imap_unordered(company, jobs):
            found[cik] = lines
            progress.step()
    for cik, lines in (equity_totals.listed() if equity_totals.FILE.exists() else {}).items():
        found[cik] = found.get(cik, set()) | lines
    equity_totals.FILE.parent.mkdir(exist_ok=True)
    equity_totals.FILE.write_text(text(found), encoding="utf-8")
    print(sum(map(len, found.values())), "lines of", sum(map(bool, found.values())), "companies")


if __name__ == "__main__":
    main()
