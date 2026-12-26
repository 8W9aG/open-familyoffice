"""Each ticker's research report, renewed each quarter (#1706).

A report is ``docs/tickers/<TICKER>.md``: YAML front matter, then the research in fixed
sections (the ``research-ticker`` skill). A research draw writes it (:mod:`draw`). It goes
stale after its UTC calendar quarter ends. The draw then sends an agent to renew it. The
site shows the report on the ticker's page, with a badge when stale. The tickers index
counts fresh, stale and missing reports.

The front matter has:

- ``ticker``: the ticker's id, the same as the file's name.
- ``written``: when the agent wrote it, an ISO 8601 time in UTC.
- ``quarter``: the calendar quarter of ``written``, such as ``2026Q4``.
- ``data_through``: the last bar that the agent read, an ISO 8601 date.
- ``driver``: the model that wrote it, as ``<provider>/<model>``, or empty for Claude.
- ``sources``: the sources that the research cites, as URLs or references.
- ``summary``: the report's bottom line in two or three sentences (#2433). :func:`parse`
  reads a report without it, and :func:`problems` says that it is missing.

The site shows the summary in a card at the top of the page (:func:`render`). It also shows
a contents list of the sections, and it numbers the sources at the foot of the page, each
with its host. Under the heading of section 4, it shows a chart of the ticker's history in a
panel (:func:`place`). Each table scrolls in its own frame, and a caveat is a callout
(:mod:`report_dress`, #3116).
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from labinacan.site.maths import enable_maths
from labinacan.site.pii import redact_text
from markdown_it import MarkdownIt
from markupsafe import Markup

from open_familyoffice.research import report_dress, report_links
from open_familyoffice.storage import yaml_text

REPORTS = Path("docs/tickers")  # one report per ticker, <TICKER>.md
README = "README.md"  # the folder's description of the format, which is not a report
FENCE = "---"  # the line before and after the front matter
QUARTER = re.compile(r"^(\d{4})Q([1-4])$")  # a calendar quarter, such as 2026Q4
FIELDS = ("ticker", "written", "quarter", "data_through", "sources")  # the required fields
FRESH, STALE, MISSING = "fresh", "stale", "missing"  # a ticker's report states
_IDEAS = re.compile(r"^##\s+(?:\d+\.\s+)?Ideas[ \t]*\n(.*?)(?=^## |\Z)", re.M | re.S)
_BULLET = re.compile(r"^\s*[-*]\s+(\S.*)$")
# The eight sections of a report, in order (the research-ticker skill). "Who runs it" names
# the managers and their history (#2434).
SECTIONS = ("What it is", "Who runs it", "The data", "How it behaves", "What drives it",
            "What the project knows", "This quarter", "Ideas")  # fmt: skip
CHART_SECTION = SECTIONS.index("How it behaves")  # the section, from 0, with the chart (#2433)
_HEADING = re.compile(r"^## (.*?)[ \t]*$", re.M)
# A dated note patched into the text, such as "**Note, 2026-12-09:**" (#2433).
_DATED = re.compile(r"\*\*(?:Note|Update|Correction|Erratum)\b[^*\n]*\d{4}-\d{2}-\d{2}[^*\n]*\*\*")
_URL = re.compile(r"^https?://\S+$")
# The panel round the chart under section 4's heading (#3116).
CHART_PANEL = ("not-prose my-6 rounded-lg border border-slate-200 p-3 "
               "dark:border-slate-800")  # fmt: skip


@dataclass(frozen=True)
class Report:
    """One ticker's research report.

    Attributes:
        ticker: The ticker's id.
        written: When it was written, in UTC.
        quarter: The calendar quarter of ``written``, such as ``2026Q4``.
        data_through: The last bar that the agent read, ISO 8601.
        driver: The model that wrote it, or None for Claude.
        sources: The sources that it cites.
        body: The research: the Markdown after the front matter.
        summary: The report's bottom line, or empty when the front matter has none.
    """

    ticker: str
    written: datetime
    quarter: str
    data_through: str
    driver: str | None
    sources: tuple[str, ...]
    body: str
    summary: str = ""


@dataclass(frozen=True)
class Coverage:
    """How many tickers have a fresh, a stale or no report.

    Attributes:
        fresh: Tickers with a report of this quarter.
        stale: Tickers with a report of an earlier quarter.
        missing: Tickers with no report.
    """

    fresh: int
    stale: int
    missing: int


@dataclass(frozen=True)
class ReportView:
    """A report rendered for a ticker's site page.

    Attributes:
        report: The parsed report.
        stale: True after the end of the report's quarter.
        written_date: The date ``written``, ``YYYY-MM-DD``.
        html: The report's body as safe HTML, with an anchor on each section.
        summary: The summary as safe HTML, or empty.
        sections: Each section's heading and anchor, in order, for a contents list.
        sources: Each source's text, its URL when it is one, and the URL's host, in order.
    """

    report: Report
    stale: bool
    written_date: str
    html: Markup
    summary: Markup = Markup()
    sections: tuple[tuple[str, str], ...] = ()
    sources: tuple[tuple[str, str | None, str | None], ...] = ()


def quarter_of(when: datetime) -> str:
    """The calendar quarter of a time, in UTC.

    Args:
        when: The time, with a time zone.

    Returns:
        The quarter, such as ``2026Q4``.

    Examples:
        >>> quarter_of(datetime(2026, 12, 31, 23, 59, tzinfo=UTC))
        '2026Q4'
        >>> quarter_of(datetime(2026, 4, 1, tzinfo=UTC))
        '2026Q2'
    """
    at = when.astimezone(UTC)
    return f"{at.year}Q{(at.month - 1) // 3 + 1}"


def quarter_key(quarter: str) -> tuple[int, int]:
    """A quarter's year and number, which sort in time order.

    Args:
        quarter: The quarter, such as ``2026Q4``.

    Returns:
        (year, number).

    Raises:
        ValueError: The quarter isn't ``<year>Q<1 to 4>``.
    """
    found = QUARTER.match(quarter)
    if found is None:
        raise ValueError(f"a quarter is <year>Q<1 to 4>, such as 2026Q4, not {quarter!r}")
    return int(found.group(1)), int(found.group(2))


def stale(report: Report, now: datetime) -> bool:
    """Whether a report is stale: the current quarter is later than the report's.

    Args:
        report: The report.
        now: The current time.

    Returns:
        True after the end of the report's quarter.
    """
    return quarter_key(quarter_of(now)) > quarter_key(report.quarter)


def state(ticker: str, reports: Mapping[str, Report], now: datetime) -> str:
    """A ticker's report state.

    Args:
        ticker: The ticker's id.
        reports: The reports, by ticker.
        now: The current time.

    Returns:
        :data:`MISSING`, :data:`STALE` or :data:`FRESH`.
    """
    if ticker not in reports:
        return MISSING
    return STALE if stale(reports[ticker], now) else FRESH


def coverage(tickers: Iterable[str], reports: Mapping[str, Report], now: datetime) -> Coverage:
    """How many of the tickers have a fresh, a stale or no report.

    Args:
        tickers: The tickers' ids.
        reports: The reports, by ticker.
        now: The current time.

    Returns:
        The counts.
    """
    states = [state(t, reports, now) for t in tickers]
    return Coverage(states.count(FRESH), states.count(STALE), states.count(MISSING))


def ideas(report: Report) -> tuple[str, ...]:
    """Strategy ideas listed in a report's Ideas section (section 8).

    Args:
        report: The report.

    Returns:
        Each bullet line from ``## 8. Ideas`` or ``## Ideas``, in order, or none. The
        number before ``Ideas`` can be any number.
    """
    found = _IDEAS.search(report.body)
    if found is None:
        return ()
    out = []
    for line in found.group(1).splitlines():
        item = _BULLET.match(line)
        if item is not None:
            out.append(item.group(1).strip())
    return tuple(out)


def _time(value: Any, path: Path) -> datetime:
    """The ``written`` field as a time in UTC.

    YAML reads an unquoted ISO 8601 time as a datetime, and a quoted one as a string.

    Args:
        value: The field's value.
        path: The report, for the error.

    Returns:
        The time, in UTC.

    Raises:
        ValueError: The value isn't a time with a time zone.
    """
    when = value if isinstance(value, datetime) else datetime.fromisoformat(str(value))
    if when.tzinfo is None:
        raise ValueError(f"{path}: written needs a time zone, such as Z for UTC")
    return when.astimezone(UTC)


def _day(value: Any) -> str:
    """The ``data_through`` field as an ISO 8601 date.

    Args:
        value: The field's value: a date, a time, or a string.

    Returns:
        The date, ISO 8601.
    """
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return date.fromisoformat(str(value)).isoformat()


def parse(path: Path) -> Report:
    """Read one report.

    Args:
        path: The report's file, ``<TICKER>.md``.

    Returns:
        The report.

    Raises:
        ValueError: The front matter is missing or malformed, a required field is absent,
            the ticker does not match the file name, or the quarter disagrees with ``written``.
    """
    text = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: UTF-8
    head, fence, body = text.removeprefix(FENCE + "\n").partition("\n" + FENCE + "\n")
    if not text.startswith(FENCE + "\n") or not fence:
        raise ValueError(f"{path}: a report starts with front matter between {FENCE} lines")
    meta = yaml_text.parse(head)
    if not isinstance(meta, dict):
        raise ValueError(f"{path}: the front matter is not a mapping")
    missing = [f for f in FIELDS if f not in meta]
    if missing:
        raise ValueError(f"{path}: the front matter has no {', '.join(missing)}")
    if str(meta["ticker"]) != path.stem:
        raise ValueError(f"{path}: ticker {meta['ticker']} is not the file's name")
    written = _time(meta["written"], path)
    quarter = str(meta["quarter"])
    quarter_key(quarter)
    if quarter != quarter_of(written):
        raise ValueError(f"{path}: quarter {quarter} is not {written:%Y-%m-%d}'s, "
                         f"{quarter_of(written)}")  # fmt: skip
    sources = meta["sources"]
    if not isinstance(sources, list) or not sources:
        raise ValueError(f"{path}: sources is a list of at least one source")
    return Report(path.stem, written, quarter, _day(meta["data_through"]),
                  str(meta["driver"]) if meta.get("driver") else None,
                  tuple(str(s) for s in sources), body.strip() + "\n",
                  " ".join(str(meta.get("summary") or "").split()))  # fmt: skip


def load(folder: Path = REPORTS) -> dict[str, Report]:
    """Every report in a folder.

    Args:
        folder: The reports' folder, :data:`REPORTS` by default.

    Returns:
        Each report by its ticker, none when the folder doesn't exist.
    """
    paths = sorted(p for p in folder.glob("*.md") if p.name != README)
    return {p.stem: parse(p) for p in paths}


def problems(report: Report) -> list[str]:
    """What keeps a report from the format of the ``research-ticker`` skill (#2433).

    Args:
        report: The report.

    Returns:
        One line for each problem, or none. The front matter must have a ``summary``. The
        eight sections must be the only ``##`` headings, in order. A dated note such as
        ``**Note, 2026-12-09:**`` must not be patched into the text: a renewal rewrites the
        text, and git keeps the history.
    """
    found = [] if report.summary else [f"{report.ticker}: the front matter has no summary"]
    headings = _HEADING.findall(report.body)
    wanted = [f"{n}. {title}" for n, title in enumerate(SECTIONS, 1)]
    if headings != wanted:
        found.append(f"{report.ticker}: the ## headings are {headings}, not {wanted}")
    for note in _DATED.findall(report.body):
        found.append(f"{report.ticker}: fold the dated note {note} into the text")
    return found


def render_markdown(text: str, units: report_links.Units | None = None) -> Markup:
    """Render Markdown to escaped HTML, with tables, maths and PII redaction.

    Args:
        text: The Markdown source.
        units: Gives a unit's id the link to its page, to add the links of
            :func:`report_links.link`, or None for no added links.

    Returns:
        The rendered HTML as :class:`~markupsafe.Markup`.
    """
    return _render(text, units)[0]


def _render(text: str, units: report_links.Units | None) -> tuple[Markup, list[tuple[str, str]]]:
    """Render Markdown, and give each ``##`` heading an anchor.

    Args:
        text: The Markdown source.
        units: As :func:`render_markdown` says.

    Returns:
        The HTML, and each ``##`` heading's text and anchor.
    """
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    enable_maths(md)
    tokens = md.parse(redact_text(text))
    sections = report_links.anchor(tokens)
    tokens = report_dress.dress(tokens)
    if units is not None:
        report_links.link(tokens, units)
    options = md.options
    html = md.renderer.render(
        tokens, options, {}
    )  # pragma: no mutate, equivalent: no rule reads env
    return Markup(html), sections  # noqa: S704 (the renderer escapes the Markdown's raw HTML)


def _sources(sources: Sequence[str]) -> tuple[tuple[str, str | None, str | None], ...]:
    """Each source's text, its URL when the whole text is one, and the URL's host.

    Args:
        sources: The front matter's sources.

    Returns:
        (text, URL or None, host or None) for each source, in order. Text such as
        "http://[" looks like a URL and is no address, so it has neither.

    Examples:
        >>> _sources(["https://www.sec.gov/a", "A book"])
        (('https://www.sec.gov/a', 'https://www.sec.gov/a', 'www.sec.gov'), ('A book', None, None))
    """
    found = []
    for s in sources:
        url = s if _URL.match(s) else None
        try:
            host = urlsplit(url or "").hostname
        except ValueError:
            url = host = None
        found.append((s, url, host))
    return tuple(found)


def place(html: Markup, sections: Sequence[tuple[str, str]], figure: Markup | None) -> Markup:
    """Put a figure under the heading of section 4, "How it behaves" (#2433).

    Args:
        html: The report's HTML, with an anchor on each section (:func:`_render`).
        sections: Each section's heading and anchor, in order.
        figure: The figure, or None.

    Returns:
        The HTML with the figure, in a :data:`CHART_PANEL`, after section 4's heading. The
        HTML as it is when there is no figure or no fourth section.

    Examples:
        >>> s = [("1. A", "1-a"), ("2. B", "2-b"), ("3. C", "3-c"), ("4. D", "4-d")]
        >>> str(place(Markup('<h2 id="4-d">4. D</h2><p>x</p>'), s, Markup("<svg/>")))[:41]
        '<h2 id="4-d">4. D</h2><div class="not-pro'
        >>> str(place(Markup("<p>x</p>"), s[:3], Markup("<svg/>")))
        '<p>x</p>'
    """
    if figure is None or len(sections) <= CHART_SECTION:
        return html
    start = html.find(f'id="{sections[CHART_SECTION][1]}"')
    end = html.index("</h2>", start) + len("</h2>")
    frame = Markup('{}<div class="{}">{}</div>{}')
    return frame.format(html[:end], CHART_PANEL, figure, html[end:])


def render(
    report: Report,
    now: datetime,
    units: report_links.Units | None = None,
    figure: Markup | None = None,
) -> ReportView:
    """Prepare a report for a ticker's page on the site.

    Args:
        report: The report.
        now: The build's reference time, which decides whether it is stale.
        units: Gives a unit's id the link to its page, as :func:`render_markdown` says.
        figure: A chart to put under the heading of section 4 (:func:`place`), or None.

    Returns:
        The view with staleness, written date, safe HTML, contents and sources.
    """
    html, sections = _render(report.body, units)
    html = place(html, sections, figure)
    summary = _render(report.summary, units)[0] if report.summary else Markup()
    return ReportView(report, stale(report, now), f"{report.written:%Y-%m-%d}", html,
                      summary, tuple(sections), _sources(report.sources))  # fmt: skip
