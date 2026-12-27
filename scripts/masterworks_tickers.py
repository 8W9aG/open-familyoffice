"""Register each Masterworks painting on EDGAR as a ticker (#1710).

    uv run python scripts/masterworks_tickers.py            # list the paintings with no ticker
    uv run python scripts/masterworks_tickers.py --write    # write their files

Each painting has a number, and its ticker is ``MW-<number>``. A company such as Masterworks
013, LLC holds one painting. A Masterworks Vault company holds one in each series, under the same
numbers: Masterworks 075, LLC became Series 075 of a Vault in 2026. So a ticker has one source for
each issuer that the painting has had, oldest first, and the tick pulls the last one. Run this
again to find the series that a Vault has offered since. It needs ``SEC_USER_AGENT``.
"""

from __future__ import annotations

import argparse
import html
import json
import re
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import NamedTuple

from labinacan.progress import Progress

from open_familyoffice.art import filing_text, masterworks
from open_familyoffice.data.filings import spinoffs
from open_familyoffice.data.markets import fetchers, web

TICKERS = Path(__file__).resolve().parents[1] / "registry" / "tickers"
SEARCH = ("https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&company=masterworks"
          "&owner=include&start={start}&count=100&output=atom")  # fmt: skip
PAGE = 100  # the companies on one page of the search
FOUND = re.compile(r"<cik>(\d+)</cik>.*?<name>(.*?)</name>", re.S)
COMPANY = re.compile(r"Masterworks (\d+), ?LLC")
VAULT = re.compile(r"Masterworks Vault (\d+), LLC")
NAME = (r"by (?:the artist )?(.{2,120}?)(?=,| ?\(|(?<! [A-Z])\.(?: |$)| in \d{4}| entitled"
        r"| better| as described| created| circa|$)")  # fmt: skip
OWN_ARTIST = re.compile(r"(?:hold|investment in) a single.{1,160}?\b" + NAME)
SERIES_ARTIST = re.compile(r"Artwork held by Series (\d+),?.{1,700}? single work of art,? "
                           r"(?:created )?" + NAME)  # fmt: skip
SPACED = re.compile(r"(?:x \S ){3}")  # a name with an x between its letters, as some circulars have
Get = Callable[[str], bytes]


class Offer(NamedTuple):
    """One Vault's offer of a series: the Vault's number, the artist, the amount and the symbol."""

    vault: int
    artist: str
    raised: float
    symbol: str


def plain(name: str) -> str:
    """An artist's name without the letters that some circulars put between its own.

    Args:
        name: The name as the circular has it.

    Returns:
        The name.

    Examples:
        >>> plain("x A x n x d x y x x W x o x l x")
        'Andy Wol'
        >>> plain("Pablo  Picasso ")
        'Pablo Picasso'
    """
    if SPACED.match(name):
        letters, after = list[str](), False  # after: the last word was an x between two letters
        for word in name.split():
            if word == "x":
                letters += [" "] if after else []
            else:
                letters.append(word)
            after = word == "x"
        name = "".join(letters)
    return " ".join(name.split())


def companies(get: Get) -> dict[int, str]:
    """Every company on EDGAR whose name starts with Masterworks.

    Args:
        get: Reads one URL.

    Returns:
        Each company's name, by its CIK.

    Raises:
        ValueError: EDGAR sends no short page in ``web.MAX_PAGES`` pages.
    """
    found: dict[int, str] = {}
    for number in range(web.MAX_PAGES):
        page = FOUND.findall(get(SEARCH.format(start=number * PAGE)).decode("latin-1"))
        found |= {int(cik): html.unescape(name) for cik, name in page}
        if len(page) < PAGE:
            return found
    raise ValueError(web.too_many_pages("the companies called Masterworks"))


def artist(cik: int, reader: masterworks.Reader, get: Get) -> str:
    """The artist of a company's one painting, from its circular.

    Args:
        cik: The company's CIK.
        reader: Keeps the documents that are read.
        get: Reads one URL.

    Returns:
        The name, or "" when no circular gives it.
    """
    for _, form, accession, document in reader.listed(cik, get):
        if form in masterworks.CIRCULARS:
            named = OWN_ARTIST.search(reader.words(cik, accession, document, get))
            if named:
                return plain(named.group(1))
    return ""


def vault(cik: int, reader: masterworks.Reader, get: Get) -> dict[int, tuple[str, float]]:
    """The series of a Vault, with each one's artist.

    A series is in the Vault when a circular states its terms, or a report states its value or
    its sale. A painting that moved to the Vault can be sold before the first list of values.

    Args:
        cik: The Vault's CIK.
        reader: Keeps the documents that are read.
        get: Reads one URL.

    Returns:
        By the series' number, the artist's name, or "" where the circulars don't give it, and
        the amount that the offering raises, or 0.
    """
    found: dict[int, tuple[str, float]] = {}
    for _, form, accession, document in reader.listed(cik, get):
        if form in masterworks.AMENDED:
            words = reader.words(cik, accession, masterworks.STATEMENT, get)
            who = {int(n): plain(name) for n, name in SERIES_ARTIST.findall(words)}
            for number, terms in filing_text.series_terms(words).items():
                before = found.get(number, ("", 0.0))
                found[number] = (who.get(number) or before[0], terms[filing_text.RAISED])
        elif form in masterworks.REPORTS:
            words = reader.words(cik, accession, document, get)
            named, about = filing_text.listed(words), filing_text.subject(words)
            if about is not None and filing_text.PAID in filing_text.report(words, about):
                named[about] = 0.0
            for number in named:
                found.setdefault(number, ("", 0.0))
    return found


def ticker(title: str, symbols: list[str]) -> str:
    """The text of one painting's ticker file.

    Args:
        title: The ticker's name.
        symbols: The painting's issuers, oldest first.

    Returns:
        The YAML.
    """
    name = json.dumps(title, ensure_ascii=False)  # a JSON string is valid YAML
    sources = "".join(f'  - dataset: {masterworks.DATASET}\n    symbol: "{s}"\n' for s in symbols)
    return (f"name: {name}\nmarket: art\nvenue: Masterworks\nregulated: false\ncurrency: USD\n"
            f"tradable: false\nsources:\n{sources}")  # fmt: skip


def series_tickers(offers: list[Offer]) -> dict[str, tuple[str, list[str]]]:
    """The tickers of one series number, which more than one Vault can have used.

    A Vault can pass an offering to another Vault before it is sold, with the same number and the
    same amount. That is one painting with two issuers. With another amount, the number was used
    again for another painting. Then each ticker's id ends in its Vault's number.

    Args:
        offers: Each Vault's offer of the number, the oldest Vault first.

    Returns:
        Each ticker's artist and symbols, by the end of its id: "" or "-V<Vault>".
    """
    if len({o.raised for o in offers}) == 1:
        return {"": (offers[-1].artist, [o.symbol for o in offers])}
    return {f"-V{o.vault}": (o.artist, [o.symbol]) for o in offers}


def paintings(get: Get, reader: masterworks.Reader) -> dict[str, str]:
    """Every painting on EDGAR.

    Args:
        get: Reads one URL.
        reader: Keeps the documents that are read.

    Returns:
        Each painting's ticker file, by its id.

    Raises:
        ValueError: Two companies have the same number, so one painting would hide another.
    """
    issuers = companies(get)
    progress = Progress("Masterworks companies", len(issuers))
    owned: dict[int, tuple[str, str]] = {}
    series: dict[int, list[tuple[str, Offer]]] = {}
    for cik, name in issuers.items():
        if own := COMPANY.fullmatch(name):
            number = int(own.group(1))
            if number in owned:
                raise ValueError(f"{name} is both CIK {owned[number][1]} and CIK {cik}")
            owned[number] = (artist(cik, reader, get), str(cik))
        elif held := VAULT.fullmatch(name):
            began = reader.listed(cik, get)[0][0]
            for number, (who, raised) in vault(cik, reader, get).items():
                offer = Offer(int(held.group(1)), who, raised, f"{cik}.{number}")
                series.setdefault(number, []).append((began, offer))
        progress.step()
    files = {}
    for number in sorted(owned.keys() | series.keys()):
        offers = [offer for _, offer in sorted(series.get(number, []))]
        if number in owned:  # its own company, and then the Vault that it moved to
            who, first = owned[number]
            found = {"": (who, [first, *(o.symbol for o in offers)])}
        else:
            found = series_tickers(offers)
        for end, (who, symbols) in found.items():
            title = f"Masterworks {number:03d}" + (f" ({who})" if who else "")
            files[f"MW-{number:03d}{end}"] = ticker(title, symbols)
    return files


def write(files: Mapping[str, str], folder: Path, save: bool) -> list[str]:
    """List the paintings whose file is missing or differs, and write them if asked.

    Args:
        files: The files (:func:`paintings`).
        folder: The tickers' folder.
        save: Whether to write the files.

    Returns:
        The ids of the tickers.
    """
    changed = []
    for name, body in files.items():
        path = folder / f"{name}.yaml"
        if not path.exists() or path.read_text() != body:
            changed.append(name)
            if save:
                path.write_text(body)
    return changed


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: The arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="write the files")
    save = parser.parse_args(argv).write
    get = spinoffs.retried(spinoffs.paced(fetchers._sec))
    changed = write(paintings(get, masterworks.Reader()), TICKERS, save)
    print(f"{len(changed)} ticker(s) {'written' if save else 'to write'}: {', '.join(changed)}")


if __name__ == "__main__":
    main()
