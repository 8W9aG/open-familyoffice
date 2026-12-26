"""News emotion counts per ticker, from GDELT's Global Knowledge Graph, fetched forward (#963).

GDELT publishes a GKG batch every 15 minutes with organisations and GCAM word counts.
The maintainer chose a fixed set of GCAM dimensions (#963), mapped in #965's definitions.
An article counts when an organisation matches an equity's name or ``aliases``, both cleaned, or is
one of its ``exact_aliases`` (#4316). It also counts when ``<PAGE_TITLE>`` holds a ``title_names``
entry as whole words (#3447). Each mentioned ticker gets a bar per batch, known at the batch's
time. :data:`ALL` holds total articles and words. The tick fetches forward and retries missing
batches of the last day (#3935). :func:`backfill` reads archived batches locally (#966).
"""

from __future__ import annotations

import html
import io
import logging
import math
import re
import time
import unicodedata
import urllib.request
import zipfile
import zlib
from collections.abc import Callable, Collection, Iterable, Mapping
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

from labinacan.progress import Progress

from open_familyoffice.data.markets import web
from open_familyoffice.schedule import HOURLY
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Registry, Source

DATASET = "gdelt"  # the store's dataset: one series per ticker, and ALL
ALL = "_all"  # the series of each batch's articles and words; no ticker id has "_" (#1985)
LATEST = "https://storage.googleapis.com/data.gdeltproject.org/gdeltv2/lastupdate.txt"
log = logging.getLogger(__name__)
# One GKG batch, in the storage bucket behind GDELT's site. The site's cache keeps a 404 for an
# hour. So a batch that anyone asked for before its upload stays missing there after it (#3935).
BATCH = "https://storage.googleapis.com/data.gdeltproject.org/gdeltv2/{stamp}.gkg.csv.zip"
STEP = timedelta(minutes=15)  # the time between batches
RETRY = timedelta(days=1)  # how far back a run asks again for the batches it lacks (#3935)
PULLED = 8  # the batches a pull records at once: two hours
GAP = 1.0  # seconds between downloads
MAX_ZIP = 64 * 1024 * 1024  # cap on one downloaded GDELT batch zip
MAX_CSV = 256 * 1024 * 1024  # cap on one decompressed GDELT GKG CSV
FUTURE_GRACE = timedelta(hours=1)  # clock skew allowance for newest batch time
WORKERS = 2  # downloads at once in a back-fill, each with its GAP
CHUNK = 672  # the batches a back-fill records at once: one week (#966)
# The longest page title read, in characters. The longest of 5,364 real ones had 346 (#3846).
MAX_TITLE = 2000
ORGANISATIONS, GCAM, EXTRAS = 13, 17, 26  # GKG 2.1 fields: organisations, GCAM, V2ExtrasXML
TITLE_START, TITLE_END = "<PAGE_TITLE>", "</PAGE_TITLE>"  # around the page title in EXTRAS
# Each dimension's field name and its GCAM code, from GDELT's master codebook (2026-12-01)
DIMENSIONS = {
    "wna anger": "c15.15", "wna anticipation": "c15.20", "wna disgust": "c15.81",
    "wna joy": "c15.167", "wna sadness": "c15.227", "wna surprise": "c15.254",
    "wna negative-fear": "c15.198", "wna panic": "c15.204",
    "liwc anxiety": "c5.33", "liwc anger": "c5.32", "liwc sadness": "c5.31",
    "liwc positive": "c5.35", "liwc negative": "c5.34",
    "lm negative": "c6.4", "lm positive": "c6.5", "lm uncertainty": "c6.6",
}  # fmt: skip
# Words that end a company's legal name, which news leaves out
SUFFIXES = re.compile(r"\b(inc|incorporated|corp|corporation|co|company|plc|ltd|limited|"
                      r"holdings|group|the|class [a-z]|common stock|sa|nv|ag|se)\b")  # fmt: skip

# A possessive "'s", which GDELT's organisations leave out: "McDonald's" is "mcdonald" (#2007)
POSSESSIVE = re.compile(r"'s\b", re.IGNORECASE)

Get = Callable[[str], bytes]  # reads one URL


def clean(name: str) -> str:
    """A company's name as news gives it: lower case, with no punctuation or legal suffix.

    GDELT's organisations have no "&" and no possessive "'s" (#2007). So "&" is a space, as
    in GDELT's "s p global", and "'s" is dropped.

    Args:
        name: The name, such as "NVIDIA Corporation" or "Alphabet Inc. (Class A)".

    Returns:
        The cleaned name, such as "nvidia", "alphabet" or "procter gamble", with no text in
        parentheses and no accents.
    """
    typed = name.replace("\N{RIGHT SINGLE QUOTATION MARK}", "'")  # "McDonald’s" as "McDonald's"
    flat = unicodedata.normalize("NFKD", typed)
    # pragma: no mutate, equivalent: a codec's name has no case
    plain = flat.encode("ascii", "ignore").decode()  # pragma: no mutate
    # Only text before the last ")" can be in parentheses, so the search stops there. A name
    # with many "(" and no ")" would otherwise take a time that grows with the square of its length
    head, close, tail = plain.rpartition(")")
    plain = re.sub(r"\([^)]*\)", " ", head + close) + tail
    plain = POSSESSIVE.sub("", plain).lower()
    words = SUFFIXES.sub(" ", re.sub(r"[^a-z0-9 ]", " ", plain)).split()
    while words and words[-1] == "and":  # "Eli Lilly and Company" leaves an "and"
        words.pop()
    return " ".join(words)


def names(registry: Registry) -> dict[str, str]:
    """Each name that counts for an equity ticker: its cleaned name and its aliases.

    Args:
        registry: The registry.

    Returns:
        The ticker's id by each cleaned name and each exact alias. An alias wins over another
        ticker's name. Where two tickers share one, the first by id keeps it.
    """
    found: dict[str, str] = {}
    equities = [t for t in sorted(registry.tickers.values(), key=lambda t: t.id)
                if t.market == "equities" and t.tradable]  # fmt: skip
    for ticker in equities:  # an alias first, so it wins over another ticker's name
        for alias in (*map(clean, ticker.aliases), *ticker.exact_aliases):  # suffix kept (#4316)
            found.setdefault(alias, ticker.id)
    for ticker in equities:
        found.setdefault(clean(ticker.name), ticker.id)
    return found


def title_names(registry: Registry) -> dict[str, str]:
    """Each name that counts in a page title for an equity ticker (#3447).

    Args:
        registry: The registry.

    Returns:
        The ticker's id by each cleaned ``title_names`` entry. Where two tickers share one,
        the first by id keeps it.
    """
    found: dict[str, str] = {}
    equities = [t for t in sorted(registry.tickers.values(), key=lambda t: t.id)
                if t.market == "equities" and t.tradable]  # fmt: skip
    for ticker in equities:
        for name in ticker.title_names:
            found.setdefault(clean(name), ticker.id)
    return found


def title(row: list[str]) -> str:
    """An article's page title, with its HTML entities decoded (#3447).

    Args:
        row: The article's GKG fields.

    Returns:
        The title, or "" when the row has none, or one longer than :data:`MAX_TITLE`.
    """
    if len(row) <= EXTRAS:
        return ""
    found, end, _ = row[EXTRAS].partition(TITLE_START)[2].partition(TITLE_END)
    return html.unescape(found).strip() if end and len(found) <= MAX_TITLE else ""


def _matched_title(row: list[str], titled: Mapping[str, str]) -> set[str]:
    """The tickers whose allowlisted name the article's cleaned page title holds as words.

    Args:
        row: The article's GKG fields.
        titled: The ticker's id by each allowlisted page-title name (:func:`title_names`).

    Returns:
        The matched ticker ids.
    """
    padded = f" {clean(title(row))} "
    return {ticker for name, ticker in titled.items() if name and f" {name} " in padded}


def gcam(field: str) -> dict[str, float]:
    """A GCAM field's word count and counts by code.

    Args:
        field: Such as "wc:30,c5.32:2,c15.15:1".

    Returns:
        Each code's count, with ``wc`` for the article's words.
    """
    out = {}
    for part in field.split(","):
        code, _, value = part.partition(":")
        try:
            parsed = float(value)
        except ValueError:
            continue  # a score that isn't a count, or an empty field
        if math.isfinite(parsed):
            out[code] = parsed
    return out


def rows(raw: bytes) -> list[list[str]]:
    """A GKG batch's rows.

    Args:
        raw: The batch's zip.

    Returns:
        Each article's tab-separated fields.
    """
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        body = web.unzip(archive, archive.infolist()[0], "gdelt", MAX_CSV)
    # A stray byte in a GDELT export is replaced rather than crashing the batch.
    text = body.decode(errors="replace")  # pragma: no mutate
    return [line.split("\t") for line in text.splitlines() if line]


def bars(found: Iterable[list[str]], named: Mapping[str, str],
         at: datetime,
         titled: Mapping[str, str] | None = None) -> tuple[dict[str, Bar], Bar]:  # fmt: skip
    """A batch's bar for each ticker it mentions, and its bar of every article.

    Args:
        found: The batch's rows (:func:`rows`).
        named: The ticker's id by each name that counts for it (:func:`names`).
        at: The batch's time, when its counts became public.
        titled: The ticker's id by each allowlisted page-title name (:func:`title_names`).

    Returns:
        Each mentioned ticker's bar, with ``mentions``, ``words`` and each of
        :data:`DIMENSIONS`, and the :data:`ALL` bar, with ``articles`` and ``words``.
    """
    each: dict[str, dict[str, float]] = {}
    articles = words = 0.0
    for row in found:
        if len(row) <= GCAM:
            continue  # a short row: no scores to read
        scores = gcam(row[GCAM])
        articles, words = articles + 1, words + scores.get("wc", 0.0)
        given = row[ORGANISATIONS].lower().split(";")  # as written, then cleaned
        tickers = {named[o] for o in (*given, *map(clean, given)) if o in named}
        if titled:
            tickers |= _matched_title(row, titled)
        for ticker in tickers:
            cell = each.setdefault(ticker, {"mentions": 0.0, "words": 0.0} |
                                   dict.fromkeys(DIMENSIONS, 0.0))  # fmt: skip
            cell["mentions"] += 1
            cell["words"] += scores.get("wc", 0.0)
            for name, code in DIMENSIONS.items():
                cell[name] += scores.get(code, 0.0)
    stamp, known = at.isoformat(), {KNOWN: at.timestamp()}
    return ({t: Bar(stamp, cell | known) for t, cell in each.items()},
            Bar(stamp, {"articles": articles, "words": words} | known))  # fmt: skip


def fetch(url: str, gap: float = GAP) -> bytes:
    """One file of GDELT's, after a pause.

    Args:
        url: The file's URL.
        gap: Seconds to wait first.

    Returns:
        The file's bytes.
    """
    time.sleep(gap)
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib fixes a name's case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed URL)
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310 (a fixed URL)
        return web.read(response, url, MAX_ZIP)


def latest(get: Get) -> datetime:
    """The time of GDELT's newest GKG batch.

    Args:
        get: Reads one URL.

    Returns:
        The batch's time, UTC.

    Raises:
        ValueError: The list names no GKG batch.
    """
    found = re.search(r"/(\d{14})\.gkg\.csv\.zip", get(LATEST).decode("ascii", "replace"))
    if not found:
        raise ValueError("GDELT's latest list names no GKG batch")
    return datetime.strptime(found.group(1), "%Y%m%d%H%M%S").replace(tzinfo=UTC)


def due(kept: Collection[datetime], newest: datetime) -> list[datetime]:
    """The batches to read: each one of the last day that the store lacks (#3935).

    So a batch that GDELT didn't give to one run is asked for again, and a pause of up to a
    day loses nothing.

    Args:
        kept: The batches recorded, or none before the first run.
        newest: GDELT's newest batch.

    Returns:
        The batches' times, oldest first, from :data:`RETRY` before the newest, and none before
        the first one recorded. Only the newest before the first run.
    """
    if not kept:
        return [newest]
    return [at for at in stamps(max(min(kept), newest - RETRY), newest + STEP) if at not in kept]


def batch(
    get: Get, named: Mapping[str, str], at: datetime, titled: Mapping[str, str] | None = None
) -> tuple[dict[str, Bar], Bar] | None:
    """One batch's bars (:func:`bars`), read from GDELT.

    Args:
        get: Reads one URL.
        named: The ticker's id by each name that counts for it (:func:`names`).
        at: The batch's time.
        titled: The ticker's id by each allowlisted page-title name (:func:`title_names`).

    Returns:
        The bars, or None on a 404 or a corrupt archive. Any other HTTP error stops the read.
    """
    import urllib.error

    try:
        raw = get(BATCH.format(stamp=at.strftime("%Y%m%d%H%M%S")))
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        return None
    try:
        return bars(rows(raw), named, at, titled)
    except (zipfile.BadZipFile, zlib.error, EOFError, IndexError, ValueError,
            RuntimeError) as error:  # fmt: skip
        log.warning("GDELT: skipping corrupt batch %s: %s", at.isoformat(), error)
        return None


def stamps(start: datetime, end: datetime) -> list[datetime]:
    """Every batch's time from ``start`` up to, not including, ``end``.

    Args:
        start: The first time. A time between batches starts at the next batch.
        end: The time after the last batch.

    Returns:
        The times, :data:`STEP` apart, oldest first.
    """
    epoch = datetime(2000, 1, 1, tzinfo=UTC)  # pragma: no mutate, equivalent: any midnight
    first = epoch + STEP * math.ceil((start - epoch) / STEP)
    return [first + STEP * k for k in range(max(0, math.ceil((end - first) / STEP)))]


def backfill(store: Store, registry: Registry, get: Get, start: datetime, end: datetime,
             now: datetime, workers: int = WORKERS,
             only: Collection[str] = ()) -> dict[str, int]:  # fmt: skip
    """Read GDELT's archived batches from ``start`` to ``end``, as :func:`pull` reads new ones.

    A back-filled bar is the same as a pulled one, and is known at its batch's time. A batch
    with an :data:`ALL` bar is done, so a run that stopped starts again after its last
    :data:`CHUNK` (:func:`_read`).

    A run for ``only`` some tickers reads every batch from ``start``. An example is the
    tickers that a fix to :func:`clean` adds (#2007). The run records only those tickers'
    bars. It doesn't write :data:`ALL`, which holds those batches already. So it doesn't
    start again where it stopped: run it again from a later ``start``.

    Args:
        store: The store.
        registry: The registry, for the tickers' names.
        get: Reads one URL.
        start: The first batch's time.
        end: The time after the last batch: the first one that the tick pulled.
        now: The time of the back-fill.
        workers: The downloads at once.
        only: The tickers to record, or none for every ticker and :data:`ALL`.

    Returns:
        How many batches were read and missing, and the ticker bars recorded.
    """
    named, titled, every = names(registry), title_names(registry), Source(DATASET, ALL)
    if only:
        named = {name: ticker for name, ticker in named.items() if ticker in only}
        titled = {name: ticker for name, ticker in titled.items() if ticker in only}
    kept = set() if only else {bar.time for bar in store.bars(every, HOURLY)}
    todo = [at for at in stamps(start, end) if at.isoformat() not in kept]
    return _read(store, lambda at: batch(get, named, at, titled), todo, now, workers, CHUNK,
                 whole=not only)  # fmt: skip


def _read(store: Store, one: Callable[[datetime], tuple[dict[str, Bar], Bar] | None],
          todo: list[datetime], now: datetime, workers: int, size: int,
          whole: bool = True) -> dict[str, int]:  # fmt: skip
    """Read batches and record their bars, ``size`` batches at once.

    Each chunk records its tickers' bars first and its :data:`ALL` bars last. So a run that
    stopped reads the chunk again.

    Args:
        store: The store.
        one: Reads one batch's bars, or None when GDELT has no such batch (:func:`batch`).
        todo: The batches' times.
        now: The time of the read.
        workers: The downloads at once.
        size: The batches recorded at once.
        whole: Whether to record :data:`ALL` too.

    Returns:
        How many batches were read and missing, and the ticker bars recorded.
    """
    counts = {"batches": 0, "missing": 0, "bars": 0}
    progress = Progress("GDELT batches read", len(todo))
    with ThreadPoolExecutor(workers) as pool:
        for first in range(0, len(todo), size):
            each: dict[str, list[Bar]] = {}
            totals = []
            for found in pool.map(one, todo[first : first + size]):
                progress.step()
                if found is None:
                    counts["missing"] += 1  # GDELT has no such batch, or not yet
                    continue
                tickers, total = found
                for ticker, bar in tickers.items():
                    each.setdefault(ticker, []).append(bar)
                totals.append(total)
                counts["batches"] += 1
                counts["bars"] += len(tickers)
            for ticker, found_bars in sorted(each.items()):
                store.record(Source(DATASET, ticker), found_bars, now, HOURLY)
            if whole:
                store.record(Source(DATASET, ALL), totals, now, HOURLY)
    return counts


def kept(symbol: str, bars: str, last: str | None) -> list[Bar]:
    """No bars to add to one ticker's series: :func:`pull` writes every ticker's at once (#1986).

    A rule that reads ``emotion`` pulls each of its tickers' ``gdelt`` series one by one, as
    it pulls any series. The hourly task ``pull-gdelt`` already reads each batch for every
    ticker, and a backtest's store is seeded from the Volume. So a reader keeps the bars that
    the store holds.

    Args:
        symbol: The ticker's id.
        bars: The bars' horizon.
        last: The time of the newest bar held.

    Returns:
        No bars.
    """
    del symbol, bars, last  # the store holds what pull-gdelt read
    return []


def pull(store: Store, registry: Registry, get: Get, now: datetime) -> dict[str, int]:
    """Read each batch due, and record its tickers' bars and its bar of every article.

    A batch after the newest one kept is known at its own time. An earlier run passed by any
    older one, so nothing shows that it was public then. Its bars are known at ``now`` (#3935).

    Args:
        store: The store.
        registry: The registry, for the tickers' names.
        get: Reads one URL.
        now: The time of the pull.

    Returns:
        How many batches were read and missing, and the ticker bars recorded.

    Raises:
        ValueError: GDELT's newest batch timestamp is beyond :data:`FUTURE_GRACE`.
    """
    named, titled = names(registry), title_names(registry)
    kept = {datetime.fromisoformat(b.time) for b in store.bars(Source(DATASET, ALL), HOURLY)}
    # The newest batch kept separates a new batch from one that an earlier run passed by.
    last, newest = max(kept, default=None), latest(get)
    if newest > now + FUTURE_GRACE:
        raise ValueError(f"GDELT's latest batch {newest.isoformat()} is in the future")

    def one(at: datetime) -> tuple[dict[str, Bar], Bar] | None:
        """One batch's bars, known at ``now`` when an earlier run passed it by.

        Args:
            at: The batch's time.

        Returns:
            The bars, or None when GDELT has no such batch.
        """
        found = batch(get, named, at, titled)
        # Equivalent mutant: the last batch kept is never due, so at is never equal to last.
        if found is None or last is None or at > last:  # pragma: no mutate
            return found
        tickers, total = found
        return {t: _known(bar, now) for t, bar in tickers.items()}, _known(total, now)

    return _read(store, one, due(kept, newest), now, 1, PULLED)


def _known(bar: Bar, at: datetime) -> Bar:
    """The same bar, public at another time.

    Args:
        bar: The bar.
        at: When it became public.

    Returns:
        The bar with that :data:`KNOWN`.
    """
    return Bar(bar.time, bar.values | {KNOWN: at.timestamp()})
