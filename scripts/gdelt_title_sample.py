"""Count the articles that a match on the page title adds to each ticker's ``gdelt`` series (#3447).

``gdelt.bars`` counts an article for a ticker when one of its organisations, cleaned, is one of
the ticker's names. GDELT's extractor rarely gives some one-word brands as an organisation,
such as Uber or Amazon. Each GKG row also has the page title, in ``<PAGE_TITLE>`` of its
``V2ExtrasXML`` field. This study reads a fixed sample of batches. For each ticker, it counts
the articles that the organisations match, that the title matches, and that both match. A name
matches a title when the cleaned title holds the name's words as whole words.

Run it with ``uv run python scripts/gdelt_title_sample.py``. It reads :data:`COUNT` batches
from GDELT, :data:`EVERY` apart from :data:`FIRST`, with ``gdelt.fetch``'s pause. It writes
:data:`OUT`, one line per batch and one line per ticker. For each ticker in :data:`KEPT`, it
writes to ``--label`` the :data:`PER` articles that only the title matches. A hash of the URL
chooses them, so that the choice doesn't depend on the time. A person labels these, and
the labels are in ``docs/analyses/gdelt-title-match-labels.jsonl``. It writes every title-only
article to ``--all``. The files of ``--label`` and ``--all`` stay out of the repository.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import urllib.error
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice import gdelt, units

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "gdelt-title-match.jsonl"
ALL = ROOT / "logs" / "gdelt-title-only.jsonl"  # every title-only article; not committed
LABEL = ROOT / "logs" / "gdelt-title-to-label.jsonl"  # the articles to label; not committed
FIRST = datetime(2026, 1, 3, tzinfo=UTC)  # the first batch of the sample
EVERY = timedelta(hours=85)  # between batches: 3.5 days, so the hour of day turns round
COUNT = 100  # the batches in the sample
EXTRAS, URL = 26, 4  # the GKG 2.1 fields of V2ExtrasXML and the article's URL
TITLE = re.compile(r"<PAGE_TITLE>(.*?)</PAGE_TITLE>", re.DOTALL)
PER = 25  # the title-only articles to label for each ticker
# The tickers whose title-only articles are labelled. These are the six of the issue, META,
# and tickers whose one-word name is also a common word.
KEPT = ("AAPL", "AMZN", "CSCO", "NKE", "TSLA", "UBER", "TGT", "V", "SPINCO-1564708", "MMM",
        "SO", "SPINCO-1944013", "BKNG", "DOW", "META", "HIG")  # fmt: skip


def sample(first: datetime = FIRST, every: timedelta = EVERY, count: int = COUNT) -> list[datetime]:
    """The times of the sample's batches.

    Args:
        first: The first batch's time, on a batch.
        every: The time between batches, a whole number of ``gdelt.STEP``.
        count: The number of batches.

    Returns:
        The times, oldest first.
    """
    return [first + every * k for k in range(count)]


def title(row: list[str]) -> str:
    """An article's page title, with its HTML entities decoded.

    Args:
        row: The article's GKG fields.

    Returns:
        The title, or "" when the row has none.
    """
    if len(row) <= EXTRAS:
        return ""
    found = TITLE.search(row[EXTRAS])
    return html.unescape(found.group(1)).strip() if found else ""


def in_title(cleaned: str, named: Mapping[str, str]) -> dict[str, str]:
    """The tickers whose name a cleaned title holds as whole words.

    Args:
        cleaned: The title, cleaned with ``gdelt.clean``.
        named: The ticker's id by each cleaned name (``gdelt.names``).

    Returns:
        The name that matched, by ticker. Where two names of one ticker match, the longer.
    """
    padded = f" {cleaned} "
    found: dict[str, str] = {}
    for name, ticker in named.items():
        if name and f" {name} " in padded and len(name) > len(found.get(ticker, "")):
            found[ticker] = name
    return found


def tally(rows: Iterable[list[str]], named: Mapping[str, str],
          counts: dict[str, dict[str, int]]) -> tuple[int, list[dict[str, str]]]:  # fmt: skip
    """Add one batch's articles to each ticker's counts.

    Args:
        rows: The batch's rows (``gdelt.rows``).
        named: The ticker's id by each cleaned name.
        counts: Each ticker's ``org``, ``title`` and ``both`` counts, added to in place.

    Returns:
        The batch's articles, and each article that only its title matches, with the ticker,
        the name, the title and the URL.
    """
    articles, only = 0, []
    for row in rows:
        if len(row) <= gdelt.GCAM:
            continue  # a short row, which gdelt.bars skips too
        articles += 1
        by_org = {named[o] for o in map(gdelt.clean, row[gdelt.ORGANISATIONS].split(";"))
                  if o in named}  # fmt: skip
        text = title(row)
        by_title = in_title(gdelt.clean(text), named)
        for ticker in by_org | set(by_title):
            cell = counts.setdefault(ticker, {"org": 0, "title": 0, "both": 0})
            key = "both" if ticker in by_org and ticker in by_title else (
                "org" if ticker in by_org else "title")  # fmt: skip
            cell[key] += 1
            if key == "title":
                only.append({"ticker": ticker, "name": by_title[ticker], "title": text,
                             "url": row[URL]})  # fmt: skip
    return articles, only


def label_order(url: str) -> str:
    """The key that orders the articles to label: a hash of the URL, not the time.

    Args:
        url: The article's URL.

    Returns:
        The URL's SHA-256, in hex.
    """
    return hashlib.sha256(url.encode()).hexdigest()


def to_label(only: Iterable[Mapping[str, str]], ticker: str,
             per: int = PER) -> list[dict[str, str]]:  # fmt: skip
    """The title-only articles of one ticker to label: the first ``per`` by :func:`label_order`.

    The same URL in two batches counts once.

    Args:
        only: The title-only articles.
        ticker: The ticker.
        per: How many to give.

    Returns:
        The articles, in label order.
    """
    seen = {a["url"]: dict(a) for a in only if a["ticker"] == ticker}
    return sorted(seen.values(), key=lambda a: label_order(a["url"]))[:per]


def run(get: gdelt.Get, times: list[datetime], named: Mapping[str, str]) -> dict[str, Any]:
    """Read each batch of the sample and count its articles.

    Args:
        get: Reads one URL.
        times: The batches' times.
        named: The ticker's id by each cleaned name.

    Returns:
        ``batches`` (each time read and its articles), ``missing`` (each time GDELT skipped),
        ``counts`` by ticker, and ``only``, every title-only article.
    """
    counts: dict[str, dict[str, int]] = {}
    batches: list[dict[str, Any]] = []
    missing: list[str] = []
    only: list[dict[str, str]] = []
    progress = Progress("GDELT batches sampled", len(times))
    for at in times:
        progress.step()
        try:
            raw = get(gdelt.BATCH.format(stamp=at.strftime("%Y%m%d%H%M%S")))
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            missing.append(at.isoformat())
            continue
        articles, found = tally(gdelt.rows(raw), named, counts)
        batches.append({"at": at.isoformat(), "articles": articles})
        only.extend({"at": at.isoformat()} | a for a in found)
    return {"batches": batches, "missing": missing, "counts": counts, "only": only}


def lines(result: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The lines of :data:`OUT`.

    Args:
        result: What :func:`run` returns.

    Returns:
        One line per batch and per missing batch, and one per ticker.
    """
    out: list[dict[str, Any]] = [{"kind": "batch"} | b for b in result["batches"]]
    out += [{"kind": "missing", "at": at} for at in result["missing"]]
    return out + [{"kind": "ticker", "ticker": t} | c for t, c in sorted(result["counts"].items())]


def labels(result: Mapping[str, Any], kept: Iterable[str] = KEPT) -> list[dict[str, Any]]:
    """The articles to label: :func:`to_label` for each ticker in ``kept``.

    Args:
        result: What :func:`run` returns.
        kept: The tickers.

    Returns:
        The articles, ticker by ticker.
    """
    return [{"ticker": ticker} | a for ticker in kept for a in to_label(result["only"], ticker)]


def main() -> None:
    """Read the sample, write :data:`OUT` and ``--all``, and print the counts."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--all", type=Path, default=ALL)
    parser.add_argument("--label", type=Path, default=LABEL)
    args = parser.parse_args()
    result = run(gdelt.fetch, sample(), gdelt.names(units.load()))
    args.out.write_text("".join(json.dumps(x) + "\n" for x in lines(result)))
    for path, found in ((args.all, result["only"]), (args.label, labels(result))):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(x) + "\n" for x in found))
    ranked = sorted(result["counts"].items(), key=lambda x: -x[1]["title"])
    for ticker, cell in ranked[:40]:
        print(f"{ticker:6} org {cell['org']:6} both {cell['both']:6} title only {cell['title']:6}")


if __name__ == "__main__":
    main()
