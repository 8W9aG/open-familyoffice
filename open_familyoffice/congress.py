"""Trades that US senators and representatives disclose under the STOCK Act (#814).

Members report each trade over $1,000 in a Periodic Transaction Report (PTR) within 45 days.
The House publishes a yearly index (``{year}FD.zip``) and e-filed PDFs (:func:`house_trades`).
The Senate publishes an HTML search (``efdsearch.senate.gov``, notice accepted 2026-11-30) and
HTML tables (:func:`senate_trades`). Scanned paper reports are counted and skipped.
Trades are public from 00:00 UTC the next day. Raw trades live under :data:`FOLDER`, and the
store holds one daily bar series per ticker (:func:`bars`).
"""

from __future__ import annotations

import html
import io
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

from labinacan.progress import Progress

from open_familyoffice.data.markets import web
from open_familyoffice.store import KNOWN, Bar, Store
from open_familyoffice.units import Source

DATASET = "congress-trades"  # the store's dataset: one series per ticker
FOLDER = "congress"  # the Volume's folder of each report's trades
HOUSE = "https://disclosures-clerk.house.gov/public_disc"
HOUSE_INDEX = HOUSE + "/financial-pdfs/{year}FD.zip"
HOUSE_REPORT = HOUSE + "/ptr-pdfs/{year}/{doc}.pdf"
SENATE = "https://efdsearch.senate.gov"
DOC_ID = re.compile(r"[A-Za-z0-9_-]+")  # a House report's DocID
PAGE = 100  # the Senate search's rows per request
MAX_PAGES = 1000  # the most pages read, 100,000 reports; the Senate files a few hundred a year
MAX_INDEX = 50_000_000  # the largest House index read, in bytes; a year's is about 1 MB
GAP = 0.5  # seconds between requests to either site
AGENT = "open-familyoffice research"  # the User-Agent of every request
HEADERS = {"User-Agent": AGENT, "Referer": SENATE + "/search/"}  # every Senate request's
# The owner codes of the House's reports and the Senate's words, in one vocabulary
OWNERS = {"SP": "spouse", "JT": "joint", "DC": "child", "Self": "self", "Spouse": "spouse",
          "Joint": "joint", "Child": "child"}  # fmt: skip
HOUSE_SIDES = {"P": "buy", "S": "sell", "E": "exchange"}
HOUSE_KINDS = {"ST": "stock", "OP": "option"}  # the House's asset codes; others are "other"
# Pre-2018 PDFs omit [kind], drop spaces after ")", and use 1-digit dates (#1167).
# Older PDF fonts also extract uppercase glyphs as lowercase or split tickers with spaces.
ROW = re.compile(
    r"\((?P<ticker>\s*[A-Za-z](?:[A-Za-z0-9.-]|\s(?=[A-Za-z0-9.-])){0,9}\s*)\)\s*"
    r"(?:\[(?P<kind>[A-Za-z]{2})\])?\s*(?P<side>S\s*\(partial\)|[PSE])\s+"
    r"(?P<traded>\d{1,2}/\d{1,2}/\d{4})\s+\d{1,2}/\d{1,2}/\d{4}\s+"
    r"(?P<amount>\$[\d,]+(?:\.\d{2})?(?:\s*[-\xad]\s*\$[\d,]+(?:\.\d{2})?)?|"
    r"(?:Spouse/DC\s+)?Over\s+\$[\d,]+)",
    re.I,
)
# An owner code before a House row's asset. A digit after it is the Clerk's address, "DC 20515".
OWNER = re.compile(r"(?:^|\s)(SP|JT|DC)\s+[^\s\d]", re.I)
CELL = re.compile(r"<t[hd][^>]*>(.*?)</t[hd]>", re.S)
FIELDS = ("purchases", "sales", "purchase_low", "purchase_high", "sale_low", "sale_high",
          "house", "senate", "amendments")  # fmt: skip


@dataclass(frozen=True)
class Report:
    """One Periodic Transaction Report, as a chamber's index lists it.

    Attributes:
        chamber: "house" or "senate".
        member: The member's name, as filed.
        report: The report's id: the House's DocID, or the Senate's path.
        filed: The filing date, ISO 8601.
        amendment: Whether the report amends an earlier one.
        paper: Whether the report is a scan, with no text to read.
    """

    chamber: str
    member: str
    report: str
    filed: str
    amendment: bool = False
    paper: bool = False


@dataclass(frozen=True)
class Trade:
    """One disclosed trade.

    Attributes:
        report: The report that discloses it.
        traded: The trade date, ISO 8601.
        owner: "self", "spouse", "joint" or "child", or the Senate's own word in lower case
            for any other owner.
        ticker: The ticker, as the report gives it.
        kind: "stock", "option" or "other".
        side: "buy", "sell" or "exchange".
        low: The amount range's lower end, in US dollars.
        high: Its upper end, or the lower end when the range is open ("Over $50,000,000").
    """

    report: Report
    traded: str
    owner: str
    ticker: str
    kind: str
    side: str
    low: float
    high: float


def amount(text: str) -> tuple[float, float]:
    """An amount range's ends, from its text.

    Args:
        text: Such as "$1,001 - $15,000", or "Over $50,000,000".

    Returns:
        The lower and the upper end. An open range's upper end is its lower end.
    """
    ends = [float(n.replace(",", "")) for n in re.findall(r"\$([\d,]+(?:\.\d+)?)", text)]
    return ends[0], ends[-1]


def _day(text: str) -> str:
    """An ISO 8601 date from a month/day/year one.

    Args:
        text: Such as "09/10/2025" or "9/10/2025".

    Returns:
        The date, such as "2025-09-10".
    """
    return datetime.strptime(text.strip(), "%m/%d/%Y").date().isoformat()


# The House


def house_reports(raw: bytes) -> list[Report]:
    """The transaction reports in one year's index of the House's filings.

    Args:
        raw: The year's ``{year}FD.zip``.

    Returns:
        Each report of filing type P, in the index's order.

    Raises:
        ValueError: The index's XML is over :data:`MAX_INDEX` bytes, or a DocID is not sound.
    """
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        name = next(n for n in archive.namelist() if n.endswith(".xml"))
        with archive.open(name) as member:
            data = web.read(member, f"the House's index {name}", MAX_INDEX)
        root = ElementTree.fromstring(data)  # noqa: S314 (its size is capped)
    found = []
    for entry in root:
        if entry.findtext("FilingType") == "P":
            doc = entry.findtext("DocID") or ""
            if not DOC_ID.fullmatch(doc):
                raise ValueError(f"{doc!r} is not a House report id")
            who = " ".join(entry.findtext(k) or "" for k in ("First", "Last")).strip()
            # pragma: no mutate, equivalent: any missing FilingDate fails _day
            filed = _day(entry.findtext("FilingDate") or "")  # pragma: no mutate
            found.append(Report("house", f"{who} ({entry.findtext('StateDst')})", doc, filed))
    return found


def pdf_text(raw: bytes) -> str:
    """The text of a PDF, every page joined.

    Args:
        raw: The PDF.

    Returns:
        The text, empty for a scan.
    """
    import pypdf  # only the House's reports need it

    return "\n".join(page.extract_text() or "" for page in pypdf.PdfReader(io.BytesIO(raw)).pages)


def house_trades(text: str, report: Report) -> list[Trade]:
    """The trades of an e-filed House report, from its text.

    A row counts only when it names a ticker. Each row's owner code (SP, JT or DC) comes before
    its asset, and a row with none is the member's own.

    Args:
        text: The report's text (:func:`pdf_text`).
        report: The report.

    Returns:
        One trade per row with a ticker, in the report's order.
    """
    words, found, last = " ".join(text.split()), [], 0
    for row in ROW.finditer(words):
        raw_ticker = "".join(row["ticker"].split())
        if re.search(r"[a-z]{4}", raw_ticker):
            last = row.end()
            continue  # plain word in parens such as "(Bitcoin)", not a ticker
        owners = OWNER.findall(words[last : row.start()])
        low, high = amount(row["amount"])
        # Pre-2018 e-filed PTRs omit [ST]/[OP] codes; tickered rows are equities (#1167).
        kind = HOUSE_KINDS.get(row["kind"].upper(), "other") if row["kind"] else "stock"
        found.append(Trade(report, _day(row["traded"]),
                           OWNERS[owners[-1].upper()] if owners else "self",
                           raw_ticker.upper(), kind, HOUSE_SIDES[row["side"][0].upper()],
                           low, high))  # fmt: skip
        last = row.end()
    return found


# The Senate


class Session:
    """Requests to the Senate's search, with its cookies kept between them.

    Args:
        opener: Opens a request, as ``urllib.request.build_opener`` gives. None builds one that
            keeps cookies.
        gap: Seconds to wait before each request.
    """

    def __init__(self, opener: Any = None, gap: float = GAP) -> None:
        self.opener = opener or urllib.request.build_opener(
            web.SameHostRedirects, urllib.request.HTTPCookieProcessor()
        )
        self.gap, self.token = gap, ""

    def send(self, path: str, form: dict[str, str] | None = None) -> str:
        """One request, a POST when it has a form, with the CSRF token once it is known.

        Args:
            path: The path on the Senate's site.
            form: The form's fields, or None for a GET.

        Returns:
            The response's text.

        Raises:
            ValueError: The path isn't a site-relative path, or the reply is over
                :data:`web.MAX_BYTES`.
        """
        if not path.startswith("/") or path.startswith("//"):
            raise ValueError(f"{path!r} is not a path on the Senate's site")
        time.sleep(self.gap)
        data = urllib.parse.urlencode(form).encode() if form is not None else None
        # pragma: no mutate, equivalent: urllib capitalises HTTP header names
        headers = HEADERS | {"X-CSRFToken": self.token}  # pragma: no mutate
        url = SENATE + path
        request = urllib.request.Request(url, data, headers)  # noqa: S310 (a fixed https URL)
        with self.opener.open(request, timeout=60) as response:
            body = web.read(response, url)
        return body.decode(errors="replace")  # UTF-8, with a stray byte replaced

    def accept(self) -> None:
        """Accept the search's notice, as the maintainer chose to (#814)."""
        page = self.send("/search/home/")
        found = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page)
        self.token = found.group(1) if found else ""
        self.send("/search/home/", {"prohibition_agreement": "1",
                                    "csrfmiddlewaretoken": self.token})  # fmt: skip


def senate_reports(session: Session, since: date) -> list[Report]:
    """The Senate's transaction reports filed from ``since``, page by page.

    Args:
        session: A session that has accepted the notice.
        since: The first filing date.

    Returns:
        Each report, newest first, as the search lists them. At most :data:`MAX_PAGES` pages
        are read.
    """
    found: list[Report] = []
    seen = 0  # the rows read, with or without a link
    for _ in range(MAX_PAGES):  # a bound, should the site's total never be reached
        form = {"start": str(seen), "length": str(PAGE), "report_types": "[11]",
                "filer_types": "[]", "submitted_start_date": since.strftime("%m/%d/%Y 00:00:00"),
                "submitted_end_date": "", "candidate_state": "", "senator_state": "",
                "office_id": "", "first_name": "", "last_name": "",
                "csrfmiddlewaretoken": session.token}  # fmt: skip
        page = json.loads(session.send("/search/report/data/", form))
        for first, last, _, link, filed in page["data"]:
            seen += 1
            path = re.search(r'href="([^"]+)"', link)
            if path:  # a row with no link has no report to read
                found.append(Report("senate", f"{first} {last}", path.group(1), _day(filed),
                                    "Amendment" in link, "/paper/" in link))  # fmt: skip
        if not page["data"] or seen >= page["recordsTotal"]:
            return found
    return found


def senate_trades(page: str, report: Report) -> list[Trade]:
    """The trades of an e-filed Senate report, from its table.

    Args:
        page: The report's HTML.
        report: The report.

    Returns:
        One trade per row with a ticker, in the table's order.
    """
    found = []
    for row in re.findall(r"<tr.*?</tr>", page, re.S):
        cells = [" ".join(html.unescape(re.sub(r"<[^>]+>", " ", c)).split())
                 for c in CELL.findall(row)]  # fmt: skip
        if len(cells) < 8 or not re.fullmatch(r"\d+", cells[0]) or cells[3] in ("", "--"):
            continue
        _, traded, owner, ticker, _, kind, side, money = cells[:8]
        low, high = amount(money)
        found.append(Trade(report, _day(traded), OWNERS.get(owner, owner.lower()), ticker,
                           {"Stock": "stock", "Stock Option": "option"}.get(kind, "other"),
                           "buy" if side == "Purchase" else "sell" if side.startswith("Sale")
                           else "exchange", low, high))  # fmt: skip
    return found


# The store


def bars(trades: Iterable[Trade]) -> dict[str, list[Bar]]:
    """Each ticker's bars: one per filing day, known from the start of the next day.

    An amendment's trades are counted in ``amendments`` only, since its first report already
    gave them.

    Args:
        trades: The trades.

    Returns:
        The bars by ticker, in time order.
    """
    days: dict[tuple[str, str], dict[str, float]] = {}
    for t in trades:
        cell = days.setdefault((t.ticker, t.report.filed), dict.fromkeys(FIELDS, 0.0))
        if t.report.amendment:
            cell["amendments"] += 1
            continue
        if t.side in ("buy", "sell"):
            kind = "purchase" if t.side == "buy" else "sale"
            cell[f"{kind}s"] += 1
            cell[f"{kind}_low"] += t.low
            cell[f"{kind}_high"] += t.high
        cell[t.report.chamber] += 1
    out: dict[str, list[Bar]] = {}
    for (ticker, filed), cell in sorted(days.items()):
        day = datetime.fromisoformat(filed).replace(tzinfo=UTC)
        out.setdefault(ticker, []).append(Bar(day.isoformat(), cell | {
            KNOWN: (day + timedelta(days=1)).timestamp()}))  # fmt: skip
    return out


def _kept(root: Path, report: Report) -> Path:
    """Where a report's trades are kept on the Volume.

    Args:
        root: The store's root.
        report: The report.

    Returns:
        The file's path, one per report.
    """
    name = re.sub(r"[^A-Za-z0-9-]+", "-", report.report).strip("-")
    return root / FOLDER / report.chamber / f"{name}.json"


def keep(root: Path, report: Report, trades: list[Trade]) -> None:
    """Keep a report's trades on the Volume, with the report.

    Args:
        root: The store's root.
        report: The report.
        trades: Its trades, none for a scan.
    """
    path = _kept(root, report)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [{k: v for k, v in asdict(t).items() if k != "report"} for t in trades]
    path.write_text(json.dumps({"report": asdict(report), "trades": rows}))


def kept(root: Path) -> list[Trade]:
    """Every trade kept on the Volume.

    Args:
        root: The store's root.

    Returns:
        The trades of every kept report.
    """
    found = []
    for path in sorted((root / FOLDER).glob("*/*.json")):
        data = json.loads(path.read_text())
        report = Report(**data["report"])
        found += [Trade(report, **row) for row in data["trades"]]
    return found


def fetch(url: str, gap: float = GAP) -> bytes:
    """One file of the House's site, after a pause.

    Args:
        url: The file's URL.
        gap: Seconds to wait first.

    Returns:
        The file's bytes.
    """
    time.sleep(gap)
    # pragma: no mutate, equivalent: urllib capitalises HTTP header names
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})  # noqa: S310  # pragma: no mutate
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return web.read(response, url)


def _house(root: Path, year: int, get: Callable[[str], bytes], counts: Counter[str]) -> None:
    """Keep each of a year's House reports that isn't kept yet.

    Args:
        root: The store's root.
        year: The year of the index.
        get: Reads one URL.
        counts: The outcomes so far, which this adds to.
    """
    reports = house_reports(get(HOUSE_INDEX.format(year=year)))
    progress = Progress(f"House reports of {year} read", len(reports))  # one request each
    for report in reports:
        progress.step()
        if _kept(root, report).exists():
            counts["kept before"] += 1
            continue
        try:
            text = pdf_text(get(HOUSE_REPORT.format(year=year, doc=report.report)))
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            counts["missing"] += 1  # the index lists it, but the site has no file
            continue
        scan = not text.strip()
        counts["scanned" if scan else "read"] += 1
        keep(root, replace(report, paper=scan), house_trades(text, report))


def _senate(root: Path, since: date, session: Session, counts: Counter[str]) -> None:
    """Keep each of the Senate's reports from ``since`` that isn't kept yet.

    Args:
        root: The store's root.
        since: The first filing date.
        session: A session, which this makes accept the notice.
        counts: The outcomes so far, which this adds to.
    """
    session.accept()
    reports = senate_reports(session, since)
    progress = Progress("Senate reports read", len(reports))  # one request each
    for report in reports:
        progress.step()
        if _kept(root, report).exists():
            counts["kept before"] += 1
            continue
        counts["scanned" if report.paper else "read"] += 1
        found = [] if report.paper else senate_trades(session.send(report.report), report)
        keep(root, report, found)


def pull(store: Store, since: int, get: Callable[[str], bytes], session: Session,
         now: datetime) -> Counter[str]:  # fmt: skip
    """Keep both chambers' reports from ``since``, then record each ticker's bars.

    Args:
        store: The store.
        since: The first year.
        get: Reads one URL of the House's site.
        session: A session for the Senate's search.
        now: The time of the pull.

    Returns:
        How many reports were read, scanned, missing or kept before, and the trades kept.
    """
    counts: Counter[str] = Counter()
    for year in range(since, now.year + 1):
        _house(store.root, year, get, counts)
    _senate(store.root, date(since, 1, 1), session, counts)
    trades = kept(store.root)
    for ticker, series in bars(trades).items():
        store.record(Source(DATASET, ticker), series, now)
    counts["trades"] = len(trades)
    return counts
