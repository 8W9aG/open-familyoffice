"""Each Form 13F filer's opened and closed positions in a security (#3391).

The ``sec-13f`` dataset (:mod:`open_familyoffice.data.filings.holdings`) sums the holdings of
all filers of a security, so it loses who held it. This dataset reads the same SEC Form 13F
zips and keeps the filer. A rule can then rank each filer on the positions that it made public
before.

A filer's holdings change in size each quarter, and a large stock has thousands of holders.
So this dataset keeps only a filer's *opened* and *closed* positions. A position is opened
when the filer held no shares of the security in its report for the quarter before, and holds
shares now. It is closed in the reverse case. A bar is one opened or closed position, from one
filer's 13F holdings report. Its fields:

- :data:`FILER`: the filer's central index key (CIK), as a float.
- :data:`SIGN`: +1 for an opened position, -1 for a closed one.
- :data:`SHARES` and :data:`VALUE`: the shares and US dollars of the position opened, or of the
  position closed, as the filer reported them. A value from before
  :data:`holdings.DOLLAR_CUTOFF` is in thousands of dollars, so it is multiplied by 1,000.

Only a filer's original 13F-HR holdings reports count. These are left out:

- an amendment (13F-HR/A), so a confidential position that an amendment discloses later is not
  an opened position.
- a notice or a combination report, which leaves out positions that another manager reports.
- a second report for a quarter that the filer reported already.
- a report for a quarter before the one that the filer reported last.

A filer's first report gives no bars, because the quarter before is not known. A report whose
quarter does not follow the filer's last reported quarter also gives no bars.

Long shares only count: a row of principal amounts, puts or calls is left out. A bar sits at
00:00 UTC on the filing date. Two bars of one day are a microsecond apart, in the order of the
filers' CIKs. A bar is known from 00:00 UTC on the next day, as in ``sec-13f``.

A position is known for each security of :func:`registered`: each CUSIP that a ticker names in
this dataset. Each process reads each of the SEC's zips once, for all those CUSIPs together.
One zip is about 300 MB, so a pass for each CUSIP would take too long.
"""

from __future__ import annotations

import csv
import io
import zipfile
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta

from labinacan.progress import Progress

from open_familyoffice.data.filings import holdings
from open_familyoffice.data.markets import web
from open_familyoffice.storage import symbol_windows
from open_familyoffice.store.store import KNOWN, Bar

DATASET = "sec-13f-filers"  # the dataset's registry id
FILER, SIGN, SHARES, VALUE = "filer", "sign", "shares", "value"
FIELDS = (FILER, SIGN, SHARES, VALUE)
FORM = "13F-HR"  # the original report: amendments are left out
AMENDMENT = "13F-HR/A"  # an amendment: only filers.sizes reads it, and only a NEW HOLDINGS one
NEW_HOLDINGS = "NEW HOLDINGS"  # the cover page's type of an amendment that adds positions (#3411)
REPORT = "13F HOLDINGS REPORT"  # the cover page's type of a report with every position
TICK = timedelta(microseconds=1)  # the gap between two bars of one day
# A pull after the first reads the zips from this long before the series' last bar. It covers
# at least two quarters, so each filer's quarter before is known again.
OVERLAP = timedelta(days=200)
NONE = (0.0, 0.0)  # the shares and dollars of a stock that a report does not hold
COLUMNS = ("ACCESSION_NUMBER", "CUSIP", "VALUE", "SSHPRNAMT", "SSHPRNAMTTYPE", "PUTCALL")

Position = tuple[float, float]  # shares and US dollars
Row = tuple[str, int, float, float, float]  # filing date, filer, sign, shares, dollars


@dataclass
class Report:
    """One filer's holdings report: its positions in the wanted CUSIPs.

    Attributes:
        filed: The filing date, YYYY-MM-DD.
        accession: The accession number, which orders two reports of one day.
        period: The quarter's last day, YYYY-MM-DD.
        filer: The filer's CIK.
        positions: Each wanted CUSIP that the report holds, with its shares and dollars.
        amended: Whether the report is a NEW HOLDINGS amendment, not an original report.
        total: The US dollars of every row of the report, in any security (#3411).
    """

    filed: str
    accession: str
    period: str
    filer: int
    positions: dict[str, Position] = field(default_factory=dict)
    amended: bool = False
    total: float = 0.0


@dataclass
class Built:
    """The bars of each wanted CUSIP, from the zips read up to now.

    Attributes:
        rows: Each CUSIP's rows, in the order of their reports.
        last: Each filer's last reported quarter and its positions.
    """

    rows: dict[str, list[Row]] = field(default_factory=dict)
    last: dict[int, tuple[str, dict[str, Position]]] = field(default_factory=dict)


# Each process's bars, by the wanted CUSIPs and the first zip read.
_built: dict[tuple[frozenset[str], str], Built] = {}
_registered: dict[str, frozenset[str]] = {}  # each dataset's CUSIPs, once read in this process


def clear() -> None:
    """Drop the bars built and the CUSIPs read, so that the next pull reads them again."""
    _built.clear()
    _registered.clear()


def registered(dataset: str = DATASET) -> frozenset[str]:
    """Each CUSIP that a ticker names in a dataset, without its window.

    The registry is read once in each process for each dataset.

    Args:
        dataset: The dataset: this one, or ``sec-13f-filer-sizes`` (#3411).

    Returns:
        The CUSIPs.
    """
    from open_familyoffice import units

    if dataset not in _registered:
        registry = units.load()
        _registered[dataset] = frozenset(
            symbol_windows.window(s.symbol)[0]
            for t in registry.tickers.values()
            for s in t.sources
            if s.dataset == dataset
        )  # fmt: skip
    return _registered[dataset]


def _member(archive: zipfile.ZipFile, name: str) -> zipfile.ZipInfo:
    """A table of a 13F zip, at the top or in one folder, as the zip of 2025-06 to 2025-08 has.

    Args:
        archive: The zip.
        name: The table, such as ``SUBMISSION.tsv``.

    Returns:
        The table's entry.

    Raises:
        KeyError: The zip has no such table.
    """
    for info in archive.infolist():
        if info.filename.rpartition("/")[2] == name:
            return info
    raise KeyError(f"no {name} in the zip")


def _rows(archive: zipfile.ZipFile, name: str) -> Iterator[dict[str, str]]:
    """The rows of a small table in a 13F zip.

    Args:
        archive: The zip.
        name: The table, such as ``SUBMISSION.tsv``.

    Yields:
        Each row, by column name.
    """
    body = web.unzip(archive, _member(archive, name), name, holdings.MAX_META)
    # pragma: no mutate, equivalent: the SEC's tables are UTF-8
    text = io.TextIOWrapper(io.BytesIO(body), "utf-8", errors="replace")  # pragma: no mutate
    yield from csv.DictReader(text, delimiter="\t", quoting=csv.QUOTE_NONE)


def _reports(archive: zipfile.ZipFile) -> dict[str, Report]:
    """The zip's holdings reports, by accession number, with no positions yet.

    These are the original 13F-HR holdings reports, and the 13F-HR/A amendments of the type
    NEW HOLDINGS (#3411). An amendment's report has ``amended`` set.

    Args:
        archive: The zip.

    Returns:
        The reports.
    """
    full: dict[str, bool] = {}  # each holdings report's accession: whether it adds positions
    for r in _rows(archive, "COVERPAGE.tsv"):
        if (r.get("REPORTTYPE") or "").strip().upper() == REPORT:
            # pragma: no mutate, equivalent: any default but NEW HOLDINGS reads the same
            kind = (r.get("AMENDMENTTYPE") or "").strip().upper()  # pragma: no mutate
            full[(r.get("ACCESSION_NUMBER") or "").strip()] = kind == NEW_HOLDINGS
    out: dict[str, Report] = {}
    for row in _rows(archive, "SUBMISSION.tsv"):
        accession = (row.get("ACCESSION_NUMBER") or "").strip()
        filed = holdings._iso_date(row.get("FILING_DATE"))
        period = holdings._iso_date(row.get("PERIODOFREPORT"))
        cik = (row.get("CIK") or "").strip()
        form = str(row.get("SUBMISSIONTYPE")).strip()
        if not (accession in full and filed and period and cik.isdigit()):
            continue
        if form == FORM or (form == AMENDMENT and full[accession]):
            out[accession] = Report(filed, accession, period, int(cik), amended=form != FORM)
    return out


def parse_zip(raw: bytes, wanted: frozenset[str]) -> list[Report]:
    """One 13F zip's original holdings reports, with their positions in the wanted CUSIPs.

    Args:
        raw: The zip.
        wanted: The CUSIPs to keep, in capitals.

    Returns:
        The reports, in the order of their filing dates and accession numbers. A report with
        none of the wanted CUSIPs is kept too, with no positions: its filer closed them all.
        Each report's ``total`` sums the dollars of all its rows, in every security.
    """
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        reports = _reports(archive)
        info = _member(archive, "INFOTABLE.tsv")
        web.check_zip_member(info, "INFOTABLE.tsv")
        with archive.open(info) as stream:
            lines = web.read_lines(stream, "INFOTABLE.tsv", holdings.MAX_TABLE)
            # pragma: no mutate, equivalent: a table with no header fails on its columns anyway
            first = next(lines, b"")  # pragma: no mutate
            header = first.decode(errors="replace").strip().split("\t")
            at = {name.strip(): i for i, name in enumerate(header)}
            i_acc, i_cusip, i_value, i_shares, i_type, i_putcall = (at[c] for c in COLUMNS)
            need = max(at[c] for c in COLUMNS)
            for line in lines:
                parts = line.decode(errors="replace").rstrip("\r\n").split("\t")
                if len(parts) <= need:
                    continue
                report = reports.get(parts[i_acc].strip())
                if report is None:
                    continue
                scale = 1000.0 if report.filed < holdings.DOLLAR_CUTOFF else 1.0
                dollars = holdings._number(parts[i_value]) * scale
                report.total += dollars
                cusip = parts[i_cusip].strip().upper()
                if (cusip not in wanted or parts[i_putcall].strip()
                        or parts[i_type].strip().upper() != "SH"):  # fmt: skip
                    continue
                shares, value = report.positions.get(cusip, (0.0, 0.0))
                report.positions[cusip] = (shares + holdings._number(parts[i_shares]),
                                           value + dollars)  # fmt: skip
    return sorted(reports.values(), key=lambda r: (r.filed, r.accession))


def _next_quarter(period: str) -> str:
    """The last day of the quarter after the one that ends on ``period``.

    Args:
        period: A quarter's last day, YYYY-MM-DD.

    Returns:
        The next quarter's last day, YYYY-MM-DD.

    Examples:
        >>> _next_quarter("2023-12-31")
        '2024-03-31'
        >>> _next_quarter("2024-03-31")
        '2024-06-30'
    """
    day = date.fromisoformat(period)
    month = day.month + 3
    year, month = day.year + (month > 12), (month - 1) % 12 + 1
    return f"{year:04d}-{month:02d}-{holdings._QUARTER_END[(month - 1) // 3 + 1][3:]}"


def replay(built: Built, reports: Iterable[Report]) -> None:
    """Add the opened and closed positions of reports to ``built``.

    Args:
        built: The bars so far, with each filer's last reported quarter.
        reports: The reports, in filing order.
    """
    for report in reports:
        if report.amended:
            continue  # an amendment: only filers.sizes reads it (#3411)
        before = built.last.get(report.filer)
        if before is not None and report.period <= before[0]:
            continue  # a second report for a quarter, or an older quarter
        built.last[report.filer] = (report.period, report.positions)
        if before is None or _next_quarter(before[0]) != report.period:
            continue  # no quarter before to compare with
        held = before[1]
        for cusip in sorted(set(held) | set(report.positions)):
            old, new = held.get(cusip, NONE), report.positions.get(cusip, NONE)
            if (old[0] > 0) == (new[0] > 0):
                continue
            sign, (shares, value) = (1.0, new) if new[0] > 0 else (-1.0, old)
            row = (report.filed, report.filer, sign, shares, value)
            built.rows.setdefault(cusip, []).append(row)


def build(get: holdings.Get, wanted: frozenset[str], since: str = "") -> Built:
    """The bars of each wanted CUSIP, from the zips whose window ends on or after ``since``.

    Each process reads the zips once for each set of CUSIPs and each first zip. So the pulls of
    two CUSIPs whose ``since`` falls in one zip's window share one build.

    Args:
        get: Reads one SEC URL.
        wanted: The CUSIPs, in capitals.
        since: The first window end to read, YYYY-MM-DD, or "" for every zip.

    Returns:
        The bars built.
    """
    files = [(end, url) for end, url in holdings.catalog(get) if end >= since]
    key = (wanted, files[0][0] if files else "")
    if key not in _built:
        built = Built()
        progress = Progress("13F zips read for the filers' positions", len(files))
        for _end, url in files:
            progress.step()
            replay(built, parse_zip(get(url), wanted))
        _built[key] = built
    return _built[key]


def bars(rows: Iterable[Row]) -> list[Bar]:
    """The bars of one CUSIP's rows, a microsecond apart within a day.

    Args:
        rows: Each row's filing date, filer, sign, shares and dollars.

    Returns:
        The bars, in time order: by day, then by filer.
    """
    out: list[Bar] = []
    place: dict[str, int] = {}  # each day's next bar's microseconds
    for filed, filer, sign, shares, value in sorted(rows, key=lambda r: (r[0], r[1])):
        n = place.get(filed, 0)
        place[filed] = n + 1
        day = datetime.fromisoformat(filed).replace(tzinfo=UTC)
        known = (day + timedelta(days=1)).timestamp()
        values = {FILER: float(filer), SIGN: sign, SHARES: shares, VALUE: value, KNOWN: known}
        out.append(Bar((day + n * TICK).isoformat(), values))
    return out


def fetch(symbol: str, horizon: str, last: str | None, get: holdings.Get,
          wanted: Callable[[], frozenset[str]] = registered) -> list[Bar]:  # fmt: skip
    """Pull one security's opened and closed positions: a bar for each.

    Args:
        symbol: The security's 9-character CUSIP, such as ``037833100``.
        horizon: Unused: a filing has no horizon.
        last: The time of the series' last bar, or None for every zip from 2013.
        get: Reads one SEC URL, paced under the SEC's rate limit.
        wanted: Gives the CUSIPs to read together (:func:`registered`).

    Returns:
        The bars after ``last``, in time order.
    """
    del horizon  # a filing has no horizon
    cusip = holdings._cusip(symbol)
    since = ""
    if last:
        since = (datetime.fromisoformat(last) - OVERLAP).date().isoformat()
    built = build(get, frozenset({cusip, *wanted()}), since)
    out = bars(built.rows.get(cusip, []))
    if last is None:
        return out
    after = datetime.fromisoformat(last)
    return [b for b in out if datetime.fromisoformat(b.time) > after]
