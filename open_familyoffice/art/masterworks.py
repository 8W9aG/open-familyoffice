"""Masterworks' paintings from SEC EDGAR: each offering, value and sale as a dated bar (#1710).

Masterworks sells shares in one painting at a time under Regulation A. Each painting has a
number, and one or two issuers over its life: its own company, and then a series of a
Masterworks Vault company. A symbol names one issuer:

- ``1811847`` is the central index key (CIK) of a company that holds one painting;
- ``1956601.300`` is Series 300 of the Vault company with that CIK.

Each filing that says something about the painting is one bar at its SEC acceptance time, so
nothing is known before it was public. :mod:`art.filing_text` reads the fields. The end of a
company's reports (Form 1-Z) is not a sale. Most companies filed one on 2026-06-29, when their
paintings moved into Vault series.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Iterator, Mapping
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.art import filing_text
from open_familyoffice.data.filings.filing_times import utc_text
from open_familyoffice.data.filings.spinoff_terms import (
    ACCESSION,
    DOCUMENT,
    FILING_URL,
    SUBMISSION,
    SUBMISSIONS_URL,
    check_name,
    text,
)
from open_familyoffice.store.store import Bar

DATASET = "masterworks-edgar"  # the dataset's registry id
CIRCULARS = ("253G1", "253G2", "253G3")  # the final offering circular of one company
AMENDED = ("1-A", "1-A POS")  # a Vault's offering statement, which adds its new series
REPORTS = ("1-U", "1-U/A")  # current reports: the quarterly value, a sale, the roll-up
STATEMENT = "partiiandiii.htm"  # the circular's file in an offering statement
# The amounts for one share, and the range that they can be in: 100 times either way around the
# USD 20 of every offering. An amount outside it was read from the wrong place in the filing.
SHARE_FIELDS = (filing_text.PRICE, filing_text.NAV, filing_text.PAID)
PLAUSIBLE = (0.2, 2_000.0)
Get = Callable[[str], bytes]
Filing = tuple[str, str, str, str]  # the acceptance time, form, accession number and document


def split(symbol: str) -> tuple[int, int | None]:
    """The issuer and the series that a symbol names.

    Args:
        symbol: A CIK, or a Vault's CIK and a series number with a point between them.

    Returns:
        The CIK, and the series number or None.

    Raises:
        ValueError: The symbol has another form.

    Examples:
        >>> split("1956601.300")
        (1956601, 300)
    """
    cik, point, series = symbol.partition(".")
    if not cik.isdecimal() or bool(point) != series.isdecimal():
        raise ValueError(f"{symbol!r} is not a CIK, or a CIK and a series such as 1956601.300")
    return int(cik), int(series) if point else None


def filings(cik: int, get: Get) -> list[Filing]:
    """An issuer's filings, oldest first.

    Args:
        cik: The issuer's CIK.
        get: Reads one URL.

    Returns:
        Each filing's acceptance time (ISO 8601, UTC), form, accession number and document.
    """
    main = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    pages: list[dict[str, Any]] = [main["filings"]["recent"]]
    for older in main["filings"]["files"]:
        name = check_name(older["name"], SUBMISSION, "submissions")
        pages.append(json.loads(get(SUBMISSIONS_URL.format(name=name))))
    return sorted(
        (utc_text(when), form, accession, document)
        for page in pages
        for when, form, accession, document in zip(
            page["acceptanceDateTime"], page["form"], page["accessionNumber"],
            page["primaryDocument"], strict=True)
    )  # fmt: skip


def _wanted(found: list[Filing], series: int | None) -> Iterator[Filing]:
    """The filings that can say something about the painting, each with the file to read.

    Args:
        found: The issuer's filings.
        series: The series number in a Vault, or None for a company of its own.

    Yields:
        The filings, in their order.
    """
    for when, form, accession, document in found:
        if form in REPORTS or (series is None and form in CIRCULARS):
            yield when, form, accession, document
        elif series is not None and form in AMENDED:
            yield when, form, accession, STATEMENT


def read(form: str, words: str, series: int | None) -> dict[str, float]:
    """The fields of one filing.

    Args:
        form: The filing's form.
        words: Its text.
        series: The series number in a Vault, or None.

    Returns:
        The fields, or nothing when the filing says nothing about the painting.
    """
    if form in REPORTS:
        return filing_text.report(words, series)
    if series is None:
        return filing_text.circular(words)
    return filing_text.series_terms(words).get(series, {})


def plausible(values: Mapping[str, float]) -> bool:
    """Whether a filing's amounts can be right.

    Args:
        values: The fields (:func:`read`).

    Returns:
        False when an amount is too large for a float, or one for a share is outside
        :data:`PLAUSIBLE`.
    """
    low, high = PLAUSIBLE
    shares = [values[name] for name in SHARE_FIELDS if name in values]
    return all(map(math.isfinite, values.values())) and all(low <= v <= high for v in shares)


class Reader:
    """Reads issuers' filings, and keeps each one's text for the other series of its Vault.

    A Vault files one report for all its series, so 60 tickers can read the same documents.
    """

    def __init__(self) -> None:
        """Start with nothing read."""
        self.lists: dict[int, list[Filing]] = {}
        self.texts: dict[str, str] = {}

    def clear(self) -> None:
        """Forget every document, so that the next tick asks for the new ones."""
        self.lists.clear()
        self.texts.clear()

    def listed(self, cik: int, get: Get) -> list[Filing]:
        """An issuer's filings (:func:`filings`), read from the SEC once.

        Args:
            cik: The issuer's CIK.
            get: Reads one URL.

        Returns:
            The filings, oldest first.
        """
        if cik not in self.lists:
            self.lists[cik] = filings(cik, get)
        return self.lists[cik]

    def words(self, cik: int, accession: str, document: str, get: Get) -> str:
        """One document's text, read from the SEC once.

        Args:
            cik: The issuer's CIK.
            accession: The filing's accession number.
            document: The file's name.
            get: Reads one URL.

        Returns:
            The text.
        """
        if accession not in self.texts:
            folder = check_name(accession, ACCESSION, "accession").replace("-", "")
            name = check_name(document, DOCUMENT, "document")
            self.texts[accession] = text(get(FILING_URL.format(cik=cik, folder=folder, name=name)))
        return self.texts[accession]

    def fetch(self, symbol: str, horizon: str, last: str | None, get: Get) -> list[Bar]:
        """Pull one painting's bars.

        Args:
            symbol: The issuer, as :func:`split` reads it.
            horizon: Unused: a filing has no horizon.
            last: The time of the last stored bar, or None. Only later filings are read: a
                filing never changes.
            get: Reads one URL.

        Returns:
            One bar for each filing that says something about the painting, in time order. A
            Vault repeats every series' terms in each amendment, so terms can come again. A
            filing with an amount that isn't :func:`plausible` gives no bar.
        """
        del horizon  # a filing has no horizon
        cik, series = split(symbol)
        wanted = [f for f in _wanted(self.listed(cik, get), series) if last is None or f[0] > last]
        progress, bars = Progress(f"{DATASET} {symbol}", len(wanted)), list[Bar]()
        for when, form, accession, document in wanted:
            values = read(form, self.words(cik, accession, document, get), series)
            if values and plausible(values):
                bars.append(Bar(when, values))
            progress.step()
        return bars


READER = Reader()  # one for the process, which the tick clears first
