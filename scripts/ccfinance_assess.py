"""Measure the CCFinance news archive before anyone registers it as a dataset (#3868).

CCFinance is a Hugging Face dataset (:data:`REPO`). It links 14.8 million news captures of 2016
to 2026 to companies by SEC CIK. This study reads the columns of dates and links, and leaves the
embeddings and the texts. ``docs/analyses/ccfinance.md`` gives the result.

DuckDB is not a dependency. The script runs with its own copy::

    uv run --with duckdb==2.0.1 python scripts/ccfinance_assess.py --gdelt <folder>

``--gdelt`` is a local copy of the Volume's ``observations/gdelt`` folder. The first run
downloads the columns to ``--store`` in about two minutes. A later run reads them there. It
writes :data:`OUT`, one JSON line per count. The labels of the links that the study read are in
:data:`LABELS`. An agent wrote them, not this script.
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.error
import urllib.request
from collections.abc import Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from labinacan.progress import Progress
from retirement_rules_core import wilson
from scipy.stats import spearmanr

from open_familyoffice import units
from open_familyoffice.data.markets import web

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "ccfinance.jsonl"
LABELS = ROOT / "docs" / "analyses" / "ccfinance-labels.jsonl"
STORE = Path.home() / ".cache" / "open-familyoffice" / "ccfinance"
REPO = "datasets/marcusinthesky/CCFinance"
REVISION = "18e88ee23f05df2e10e076f78d1c8e2e4d0d0d7e"  # the release that the page describes.
SHARD = re.compile(r"data/([\w.-]+\.parquet)")  # a shard's path in the listing, and its name.
HUB = "https://huggingface.co"
TIMEOUT = 60  # the seconds that a request may wait for the next bytes.
MAX_BYTES = 16 * 1024 * 1024  # the most that the listing or an article's text may hold.
WIKI = "https://en.wikipedia.org/w/index.php?action=raw&oldid={}"
MEMBERS, CHANGES = 1392937500, 1391748949  # the revisions of the two S&P 500 articles.
SCORE = 0.5  # the link score that the dataset's card accepts.
FIRST, LAST = date(2017, 1, 1), date(2026, 4, 30)  # the removals from the index to check.
COMPARE = date(2023, 1, 1)  # the first day of the gdelt series.
YEAR = timedelta(days=365)
# Links in the archive under another ticker of the same company, found by the linked name.
SAME_COMPANY = {"DISCK": "DISCA", "NAVI": "JSM", "YHOO": "AABA", "SIVB": "SIVBP", "GPS": "GAP",
                "UA": "UAA", "ARNC": "HWM", "DWDP": "DD", "TFCFA": "FOX", "WYN": "TNL"}  # fmt: skip
# The SEC gives CIKs in order. Kenvue's, 1944048, dates from September 2022, so a larger one
# can't have been known in any capture before 2022.
NEW_CIK = 1_950_000
BEFORE_NEW = date(2022, 1, 1)
YEARS = range(2016, 2027)  # the years that the archive covers.
NEW_KEPT = 12  # the companies with a new CIK to list one by one.


def plain(cell: str) -> str:
    """The text of one wikitext cell, without its references and link marks.

    Args:
        cell: The cell's wikitext.

    Returns:
        The text.
    """
    cell = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", cell, flags=re.DOTALL)
    return re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", cell).strip()


def removals(wikitext: str, first: date = FIRST, last: date = LAST) -> list[dict[str, str]]:
    """The companies that left the S&P 500. Each one was listed until then.

    Args:
        wikitext: The article *Historical components of the S&P 500*.
        first: The first day of a removal to keep.
        last: The last day of a removal to keep.

    Returns:
        Each one's ``left`` day, ``ticker``, ``name`` and ``why``, in the article's order.
    """
    table = wikitext[wikitext.index('id="changes"') :]
    found = []
    for row in table[: table.index("\n|}")].split("\n|-")[1:]:
        cells = [plain(c) for c in re.split(r"\n\|\|?|\|\|", row)][1:]
        try:
            left = datetime.strptime(cells[0], "%B %d, %Y").replace(tzinfo=UTC).date()
        except (IndexError, ValueError):
            continue  # the table's header rows hold no date
        if len(cells) > 5 and cells[3] and first <= left <= last:
            found.append({"left": left.isoformat(), "ticker": cells[3], "name": cells[4],
                          "why": cells[5]})  # fmt: skip
    return found


def member_ciks(wikitext: str) -> list[int]:
    """The CIK of each current member of the S&P 500.

    Args:
        wikitext: The article *List of S&P 500 companies*.

    Returns:
        The CIKs, sorted, each one once.
    """
    table = wikitext[wikitext.index('id="constituents"') :]
    return sorted({int(c) for c in re.findall(r"\b0\d{9}\b", table[: table.index("\n|}")])})


def agreement(theirs: Mapping[str, float], ours: Mapping[str, float],
              days: Sequence[str]) -> dict[str, Any]:  # fmt: skip
    """Compare two daily counts of one company's articles.

    Args:
        theirs: CCFinance's articles by day. A day with none is absent.
        ours: The ``gdelt`` series' mentions by day. A day with none is absent.
        days: Every day to compare.

    Returns:
        Each side's articles and share of days with any, and the rank correlation of the
        daily counts, or None when one side never changes.
    """
    a, b = [theirs.get(d, 0) for d in days], [ours.get(d, 0) for d in days]
    varies = len(set(a)) > 1 and len(set(b)) > 1
    rank = round(float(spearmanr(a, b).statistic), 3) if varies else None
    return {
        "articles": sum(a),
        "gdelt": int(sum(b)),
        "days": round(sum(x > 0 for x in a) / len(days), 3),
        "gdelt_days": round(sum(x > 0 for x in b) / len(days), 3),
        "rank_correlation": rank,
    }


def precision(labels: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """The share of the read links that are about the linked company, by group.

    Args:
        labels: The labels, each with a ``group`` and an ``about``.

    Returns:
        One line for each group, in the order in which they first come.
    """
    groups: dict[str, list[bool]] = {}
    for label in labels:
        groups.setdefault(label["group"], []).append(label["about"])
    return [{"kind": "precision", "group": g, "about": sum(v), "read": len(v),
             "interval": [round(x, 2) for x in wilson(sum(v), len(v))]}
            for g, v in groups.items()]  # fmt: skip


def gdelt_days(path: Path) -> dict[str, float]:
    """A ``gdelt`` series' mentions by UTC day.

    Args:
        path: The series' file, one JSON bar per line.

    Returns:
        The mentions of each day that has a bar.
    """
    found: dict[str, float] = {}
    with path.open() as lines:
        for line in lines:
            bar = json.loads(line)
            day = bar["time"][:10]
            found[day] = found.get(day, 0) + bar["values"].get("mentions", 0)
    return found


def literal(text: str) -> str:
    """A text as an SQL string literal, whatever characters it has.

    Args:
        text: The text.

    Returns:
        The literal, in quotes, with each quote in the text doubled.
    """
    return "'" + text.replace("'", "''") + "'"


def shard(path: str) -> str:
    """A shard's file name, from its path in the dataset's listing.

    Args:
        path: The path.

    Returns:
        The file name.

    Raises:
        ValueError: The path isn't a Parquet file with a plain name.
    """
    if not (found := SHARD.fullmatch(path)):
        raise ValueError(f"not a shard of the dataset: {path!r}")
    return found[1]


class NoRedirect(urllib.request.HTTPRedirectHandler):  # pragma: no cover (needs the network)
    """Stop at a redirect, so that its target can be read."""

    def redirect_request(self, *args: Any) -> None:
        """Follow no redirect.

        Args:
            args: What ``urllib`` gives a redirect handler.
        """


def storage_url(path: str) -> str:  # pragma: no cover (needs the network)
    """The storage URL behind one file of the dataset.

    DuckDB reads a file in hundreds of ranges. Each range that goes through the Hub counts
    against its limit of 3,000 requests in 5 minutes. A range of the storage URL doesn't.

    Args:
        path: The file's path in the dataset.

    Returns:
        The URL, which is valid for about an hour.

    Raises:
        RuntimeError: When the Hub doesn't redirect to a storage URL.
    """
    url = f"{HUB}/{REPO}/resolve/{REVISION}/{path}"
    try:
        urllib.request.build_opener(NoRedirect).open(url, timeout=TIMEOUT).close()
    except urllib.error.HTTPError as reply:
        if reply.code in {301, 302, 303, 307, 308}:
            return reply.headers["Location"]
        raise
    raise RuntimeError(f"{url} gave no redirect to its storage")


def extract(path: str, store: Path) -> None:  # pragma: no cover (needs DuckDB and the network)
    """Save one shard's dates and links to ``store``, unless they are there.

    Args:
        path: The shard's path in the dataset.
        store: The folder for the extracts.
    """
    import duckdb

    out = store / shard(path)
    if out.exists():
        return
    db = duckdb.connect()
    # The signed URL can hold an asterisk, which DuckDB reads as a glob unless told not to.
    db.execute("install httpfs; load httpfs; set threads=16; set memory_limit='4GB';"
               "set allow_asterisks_in_http_paths=true")  # fmt: skip
    part = out.with_suffix(".part")
    source, target = literal(storage_url(path)), literal(str(part))
    db.execute(f"""copy (select id, host, captured, lag_days, date_status, usable,
        strptime(regexp_extract(warc_filename, 'CC-NEWS-(\\d{{14}})', 1), '%Y%m%d%H%M%S') warc,
        list_transform(issuer_links, lambda l: struct_pack(cik := l.cik, n := l.n_mentions,
                       score := l.link_score, ticker := l.ticker)) links
        from read_parquet({source})) to {target} (format parquet)""")  # noqa: S608
    part.rename(out)


def download(store: Path) -> None:  # pragma: no cover (needs the network)
    """Extract every shard, eight at a time.

    Args:
        store: The folder for the extracts.
    """
    store.mkdir(parents=True, exist_ok=True)
    listing = f"{HUB}/api/{REPO}/tree/{REVISION}/data"
    with urllib.request.urlopen(listing, timeout=TIMEOUT) as reply:  # noqa: S310
        paths = [f["path"] for f in json.loads(web.read(reply, listing, MAX_BYTES))]
    progress = Progress("CCFinance shards", len(paths))
    with ThreadPoolExecutor(8) as pool:
        for _ in pool.map(lambda p: extract(p, store), paths):
            progress.step()


def article(revision: int) -> str:  # pragma: no cover (needs the network)
    """The wikitext of one revision of a Wikipedia article.

    Args:
        revision: The revision's id.

    Returns:
        The wikitext.
    """
    url, headers = WIKI.format(revision), {"User-Agent": "research/1.0"}
    ask = urllib.request.Request(url, headers=headers)  # noqa: S310
    with urllib.request.urlopen(ask, timeout=TIMEOUT) as reply:  # noqa: S310
        return str(web.read(reply, url, MAX_BYTES), "utf-8")


def ask(db: Any, kind: str, sql: str) -> list[dict[str, Any]]:  # pragma: no cover (needs DuckDB)
    """Run one query.

    Args:
        db: The DuckDB connection.
        kind: The ``kind`` of its lines.
        sql: The query.

    Returns:
        One line per row.
    """
    done = db.execute(sql)
    names = [c[0] for c in done.description]
    return [{"kind": kind} | dict(zip(names, row, strict=True)) for row in done.fetchall()]


def archive_lines(db: Any) -> list[dict[str, Any]]:  # pragma: no cover (needs DuckDB)
    """The counts of the whole archive: its times, years, publishers and later CIKs.

    Args:
        db: The DuckDB connection, with the captures ``m`` and the links ``l``.

    Returns:
        One line per count.
    """
    new = f"from l where cik >= {NEW_CIK} and day < '{BEFORE_NEW}'"
    queries = {
        "archive": """select count(*) captures, count(*) filter (usable) usable,
            min(captured)::varchar first, max(captured)::varchar last,
            count(*) filter (captured < warc) before_warc,
            max(epoch(warc) - epoch(captured)) most_seconds_before from m""",
        "year": """select y as year, count(*) captures, count(*) filter (usable) usable,
            round(avg((date_status = 'archival')::int), 4) archival,
            round(avg((date_status = 'future')::int), 4) future,
            count(distinct host) filter (usable) hosts from m group by 1 order by 1""",
        "lag": """select lag_days, round(count(*) / sum(count(*)) over (), 4) share
            from m where usable group by 1 order by 1""",
        "linked": """select y as year, count(distinct id) articles,
            count(distinct cik) ciks from l group by 1 order by 1""",
        "publishers": """select y as year, map_from_entries(list(row(host, n)
            order by n desc)[1:5]) top from (select y, host, count(*) n from m where usable
            and id in (select id from l) group by 1, 2) group by 1 order by 1""",
        # A CIK that the SEC issued after the capture shows that a link knows the future.
        "new ciks": f"select count(distinct cik) ciks, count(distinct id) articles {new}",
        "new cik": f"""select cik, mode(ticker) ticker, count(*) articles,
            min(day)::varchar first {new} group by 1 order by 3 desc limit {NEW_KEPT}""",
    }
    return [line for kind, sql in queries.items() for line in ask(db, kind, sql)]


def registered() -> dict[str, set[int]]:  # pragma: no cover (reads the registry for measure)
    """The CIKs of each registered ticker.

    A symbol such as ``34088@..2026-06-30`` holds a CIK and the days that it covers. The archive
    gives a company one CIK for every year, so the study adds a ticker's CIKs together.

    Returns:
        The CIKs by ticker, for each ticker that has one.
    """
    found: dict[str, set[int]] = {}
    for unit in units.load().tickers.values():
        for source in unit.sources:
            cik = str(source.symbol).split("@")[0]
            if source.dataset == "sec-edgar" and cik.isdigit():
                found.setdefault(unit.id, set()).add(int(cik))
    return found


def ticker_lines(db: Any, gdelt: Path) -> list[dict[str, Any]]:  # pragma: no cover (needs DuckDB)
    """Each registered company's articles by year, beside its ``gdelt`` series.

    Args:
        db: The DuckDB connection, with the links ``l``.
        gdelt: The folder of the ``gdelt`` series.

    Returns:
        One line per ticker.
    """
    daily: dict[int, dict[str, int]] = {}
    for cik, day, n in db.execute(
        "select cik, day::varchar, count(*) from l group by 1, 2"
    ).fetchall():
        daily.setdefault(cik, {})[day] = n
    days = [(COMPARE + timedelta(k)).isoformat() for k in range((LAST - COMPARE).days + 1)]
    out = []
    for ticker, ciks in sorted(registered().items()):
        counts: dict[str, float] = {}
        for cik in ciks:
            for day, n in daily.get(cik, {}).items():
                counts[day] = counts.get(day, 0) + n
        years = {y: sum(n for d, n in counts.items() if d[:4] == str(y)) for y in YEARS}
        line = {"kind": "ticker", "ticker": ticker, "ciks": sorted(ciks), "articles": years}
        path = gdelt / f"{ticker}@hourly.jsonl"
        both = agreement(counts, gdelt_days(path), days) if path.exists() else {"gdelt": 0}
        # A series that starts after the archive's end was never back-filled: nothing to compare.
        out.append(line | ({"since 2023": both} if both["gdelt"] else {}))
    return out


def index_lines(db: Any) -> list[dict[str, Any]]:  # pragma: no cover (needs DuckDB and the network)
    """The links of the S&P 500's members, and of each company that left it.

    Args:
        db: The DuckDB connection, with the links ``l``.

    Returns:
        One line per company that left, and one for the members.
    """
    out = []
    # Each company was listed until it left, so a year before then with no link is a gap.
    for gone in removals(article(CHANGES)):
        tickers = [gone["ticker"], SAME_COMPANY.get(gone["ticker"], gone["ticker"])]
        left = date.fromisoformat(gone["left"])
        n = db.execute(
            "select count(*) from l where ticker in (?, ?) and day >= ? and day < ?",
            [*tickers, left - YEAR, left],
        ).fetchone()[0]
        out.append({"kind": "left index"} | gone | {"articles_year_before": n})
    ciks = member_ciks(article(MEMBERS))
    linked = {row[0] for row in db.execute("select distinct cik from l").fetchall()}
    out.append(
        {"kind": "members", "ciks": len(ciks), "unlinked": [c for c in ciks if c not in linked]}
    )
    return out


def measure(store: Path, gdelt: Path) -> list[dict[str, Any]]:  # pragma: no cover (needs DuckDB)
    """Every count of the study.

    Args:
        store: The folder of the extracts.
        gdelt: The folder of the ``gdelt`` series.

    Returns:
        The lines of :data:`OUT`, without the labels' precision.
    """
    import duckdb

    db = duckdb.connect()
    db.execute(f"create view m as select *, year(captured) y from '{store}/*.parquet'")  # noqa: S608
    # A link counts when the card would count it: a usable capture and an accepted score.
    db.execute(f"""create table l as select id, y, captured::date as day, k.cik cik,
        k.ticker ticker from (select id, y, captured, unnest(links) k from m where usable)
        where k.score >= {SCORE}""")  # noqa: S608
    return archive_lines(db) + ticker_lines(db, gdelt) + index_lines(db)


def main() -> None:  # pragma: no cover (needs DuckDB, the network and the gdelt series)
    """Download the columns, measure them and write :data:`OUT`."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--store", type=Path, default=STORE)
    parser.add_argument("--gdelt", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    download(args.store)
    lines = measure(args.store, args.gdelt)
    lines += precision(json.loads(x) for x in LABELS.read_text().splitlines())
    args.out.write_text("".join(json.dumps(x) + "\n" for x in lines))
    print(f"wrote {len(lines)} lines to {args.out}")


if __name__ == "__main__":
    main()
