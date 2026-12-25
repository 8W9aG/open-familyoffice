"""The CFTC's weekly Commitments of Traders, as point-in-time positions (#1398).

Each report gives the open interest of a futures market on one day, split by the type of
trader. That day was a Tuesday up to 8 December 2026. The CFTC published the report on the
Friday after, at 15:30 ET, or later in a holiday week. Since then it publishes two a week:
Monday's positions on Wednesday, and Wednesday's on Friday (#3979). The store's files keep both.
Each read keeps the Friday's only (:mod:`storage.cot_weeks`), so a rule's window still counts
weeks. A rule may read a report only from its release, never from its own day. The dataset
``cftc-cot`` has these symbols:

- ``release``: each release, with ``released`` 1 at its time in ET. It is known from 00:00
  ET of the day before (:func:`releases.known`), so a rule can act on the eve.
- ``legacy.<ticker>``: the legacy report: commercial, non-commercial and non-reportable
  positions. ``noncomm_net`` (the speculators' net position) is the crowding signal.
- ``disagg.<ticker>``: the disaggregated report of a physical commodity: producers and
  merchants, swap dealers, managed money and other reportables.
- ``tff.<ticker>``: Traders in Financial Futures: dealers, asset managers, leveraged money
  and other reportables.

``<ticker>`` is the repo's future, such as ``GC`` (:data:`MARKETS`). Each position bar is
at its release time, and its :data:`KNOWN` is that time. Every report is futures only.

**Release times** come from :mod:`open_familyoffice.data.macro.cot_calendar`. Each era has its own
record: the schedule from 2009, the irregular releases, a weekly rule from 2001, and a
bound for the 1990s. Reports before 1991 are not kept.

A report after :data:`~cot_calendar.CHECKED` takes the schedule's day. It can appear more
than :data:`LATE` after that time, as in a shutdown that no table records yet. Then it has
no :data:`KNOWN`, and the store counts it as known when the tick saw it.

**Backfilled history.** The disaggregated report was first published on 4 September 2009.
Its history back to June 2006 for the remaining markets came out on 7 May 2010. The TFF
history back to June 2006 came out on 3 December 2010. So a report is never known before
its history came out (:attr:`Report.available`).

The values are the CFTC's latest. The CFTC rarely revises a report, and lists each revision
on its special announcements page. Every report is a US government work, in the public
domain.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta

from open_familyoffice.data.macro import releases
from open_familyoffice.data.macro.cot_calendar import (
    CHECKED,
    FIRST,
    IRREGULAR,
    SCHEDULE,
    UNKNOWN,
    WEEKLY,
    in_et,
    past_days,
    release_time,
    schedule_days,
)
from open_familyoffice.data.macro.cot_calendar import DATASET as DATASET
from open_familyoffice.data.macro.cot_calendar import RELEASE as RELEASE
from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.units import Source

LEGACY, DISAGG, TFF = "legacy", "disagg", "tff"  # the three reports
API = "https://publicreporting.cftc.gov/resource/{}.json"
DATE = "report_date_as_yyyy_mm_dd"  # the API's column of a report's date
CODE = "cftc_contract_market_code"  # the API's column of a market's code

LATE = timedelta(days=1)  # how late after its schedule a new report may appear


@dataclass(frozen=True)
class Report:
    """One of the three reports: where the API keeps it, and the columns kept.

    Attributes:
        resource: The API's id of the futures-only report.
        columns: Each field's name here, and its column in the API.
        nets: Each net field, with its long and its short field.
        available: When its history came out. No report is known before this.
    """

    resource: str
    columns: Mapping[str, str]
    nets: Mapping[str, tuple[str, str]]
    available: datetime | None = None


REPORTS = {
    LEGACY: Report("6dca-aqww", {
        "open_interest": "open_interest_all",
        "noncomm_long": "noncomm_positions_long_all",
        "noncomm_short": "noncomm_positions_short_all",
        "noncomm_spread": "noncomm_postions_spread_all",  # the API's own spelling
        "comm_long": "comm_positions_long_all",
        "comm_short": "comm_positions_short_all",
        "nonrept_long": "nonrept_positions_long_all",
        "nonrept_short": "nonrept_positions_short_all",
    }, {"noncomm_net": ("noncomm_long", "noncomm_short"),
        "comm_net": ("comm_long", "comm_short")}),
    DISAGG: Report("72hh-3qpy", {
        "open_interest": "open_interest_all",
        "prod_long": "prod_merc_positions_long",
        "prod_short": "prod_merc_positions_short",
        "swap_long": "swap_positions_long_all",
        "swap_short": "swap__positions_short_all",  # the API's own spelling
        "swap_spread": "swap__positions_spread_all",
        "mm_long": "m_money_positions_long_all",
        "mm_short": "m_money_positions_short_all",
        "mm_spread": "m_money_positions_spread",
        "other_long": "other_rept_positions_long",
        "other_short": "other_rept_positions_short",
        "other_spread": "other_rept_positions_spread",
        "nonrept_long": "nonrept_positions_long_all",
        "nonrept_short": "nonrept_positions_short_all",
    }, {"prod_net": ("prod_long", "prod_short"), "swap_net": ("swap_long", "swap_short"),
        "mm_net": ("mm_long", "mm_short"), "other_net": ("other_long", "other_short")},
        in_et(date(2010, 5, 7), UNKNOWN)),  # the remaining markets' history (#1398)
    TFF: Report("gpe5-46if", {
        "open_interest": "open_interest_all",
        "dealer_long": "dealer_positions_long_all",
        "dealer_short": "dealer_positions_short_all",
        "dealer_spread": "dealer_positions_spread_all",
        "asset_long": "asset_mgr_positions_long",
        "asset_short": "asset_mgr_positions_short",
        "asset_spread": "asset_mgr_positions_spread",
        "lev_long": "lev_money_positions_long",
        "lev_short": "lev_money_positions_short",
        "lev_spread": "lev_money_positions_spread",
        "other_long": "other_rept_positions_long",
        "other_short": "other_rept_positions_short",
        "other_spread": "other_rept_positions_spread",
        "nonrept_long": "nonrept_positions_long_all",
        "nonrept_short": "nonrept_positions_short_all",
    }, {"dealer_net": ("dealer_long", "dealer_short"), "asset_net": ("asset_long", "asset_short"),
        "lev_net": ("lev_long", "lev_short"), "other_net": ("other_long", "other_short")},
        in_et(date(2010, 12, 3), UNKNOWN)),  # Release 5943-10
}  # fmt: skip


@dataclass(frozen=True)
class Market:
    """One of the repo's futures, as the CFTC codes it.

    Attributes:
        code: The CFTC's contract market code.
        reports: The reports that give it, beside :data:`LEGACY`.
        start: Its first report kept, when the code meant another market before.
    """

    code: str
    reports: tuple[str, ...]
    start: date = field(default=FIRST)


# The repo's futures, by ticker. 099741 was the ECU before the euro, so 6E starts in 1999.
MARKETS = {
    "GC": Market("088691", (DISAGG,)), "SI": Market("084691", (DISAGG,)),
    "HG": Market("085692", (DISAGG,)), "CL": Market("067651", (DISAGG,)),
    "LE": Market("057642", (DISAGG,)), "ZC": Market("002602", (DISAGG,)),
    "ZS": Market("005602", (DISAGG,)), "ZW": Market("001602", (DISAGG,)),
    "ES": Market("13874A", (TFF,)), "NQ": Market("209742", (TFF,)),
    "ZN": Market("043602", (TFF,)), "ZB": Market("020601", (TFF,)),
    "6E": Market("099741", (TFF,), date(1999, 1, 1)),
}  # fmt: skip

Get = Callable[[str], str]  # reads one URL's text


def fetch(url: str) -> str:
    """One page's or one query's text, from the CFTC.

    Args:
        url: The URL.

    Returns:
        The text.
    """
    # urllib sets a header's name in its own case, so another case of it is the same request.
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib fixes the case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (fixed hosts)
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310 (fixed hosts)
        return web.read(response, "cftc").decode(errors="replace")


def query(resource: str, where: str, select: str | None = None,
          group: str | None = None) -> str:  # fmt: skip
    """The URL of one query of the CFTC's API, in date order.

    Args:
        resource: The report's id (:attr:`Report.resource`).
        where: The SoQL filter.
        select: The columns, or None for all.
        group: The columns to group by, or None.

    Returns:
        The URL.
    """
    params = {"$where": where, "$order": DATE, "$limit": "50000"}
    params |= {"$select": select} if select else {}
    params |= {"$group": group} if group else {}
    return f"{API.format(resource)}?{urllib.parse.urlencode(params)}"


def _day(stamp: str) -> date:
    """A report's date from the API's timestamp, such as "2026-11-24T00:00:00.000".

    Args:
        stamp: The timestamp.

    Returns:
        The date.
    """
    return date.fromisoformat(stamp[:10])


def positions(row: Mapping[str, str], report: Report) -> dict[str, float]:
    """One row's fields, with its net positions.

    Args:
        row: The API's row.
        report: Which report it is from.

    Returns:
        The fields that the row has, as numbers. A blank or missing column is left out, and
        so is a net position whose long or short is.
    """
    out = {}
    for name, column in report.columns.items():
        # Any text that is not a number is left out, so another default changes nothing.
        raw = (row.get(column) or "").strip()  # pragma: no mutate, equivalent
        if re.fullmatch(r"-?\d+(\.\d+)?", raw):
            out[name] = float(raw)
    for name, (long, short) in report.nets.items():
        if long in out and short in out:
            out[name] = out[long] - out[short]
    return out


def _since(last: str | None) -> date:
    """The first report date that a pull asks for.

    Args:
        last: The time of the series' last bar, or None for its whole history.

    Returns:
        :data:`FIRST`, or 14 days before the last bar's release, so the last reports overlap.
    """
    if last is None:
        return FIRST
    return datetime.fromisoformat(last).astimezone(ET).date() - timedelta(days=14)


def _known(report: date, at: datetime, floor: datetime | None, now: datetime) -> float | None:
    """When a report became known, or None when the tick's own time must stand in for it.

    Args:
        report: The report's date.
        at: Its release.
        floor: When its report's history came out, if later than some releases.
        now: The time of the pull.

    Returns:
        The later of its release and ``floor``, in seconds since 1970. None for a report
        after :data:`CHECKED` that appears more than :data:`LATE` after its release.
    """
    if report > CHECKED and now - at > LATE:
        return None
    return max(at, floor).timestamp() if floor is not None else at.timestamp()


def bars(rows: Iterable[Mapping[str, str]], report: Report, days: Iterable[date],
         now: datetime, last: str | None = None) -> list[Bar]:  # fmt: skip
    """One market's bars of one report, each at its release.

    Several reports can come out at one time, as in the catch-up after a shutdown. Then the
    bar holds the latest of them, because a rule reads the latest positions known then.

    Args:
        rows: The API's rows, any order. A repeated date keeps its last row.
        report: Which report they are from.
        days: The schedule's release days.
        now: The time of the pull. A release still to come is left out.
        last: The time of the series' last bar. Only later bars are returned.

    Returns:
        The bars, in time order.
    """
    by_day = {_day(row[DATE]): row for row in rows}
    days = sorted(days)
    after = None if last is None else datetime.fromisoformat(last).astimezone(UTC)
    latest: dict[datetime, Bar] = {}
    for report_day, row in sorted(by_day.items()):
        at = release_time(report_day, days)
        if at is None or at > now or (after is not None and at <= after):
            continue
        values = positions(row, report)
        known = _known(report_day, at, report.available, now)
        if known is not None:
            values[KNOWN] = known
        latest[at] = Bar(at.astimezone(UTC).isoformat(), values)  # a later report replaces it
    return [latest[at] for at in sorted(latest)]


def release_bars(reports: Iterable[date], days: Iterable[date], now: datetime) -> list[Bar]:
    """The release days, one bar for each release of a report.

    A release on the schedule or by the weekly rule is known from 00:00 ET of the day before
    (:func:`releases.known`). An irregular release, and a release before 2001, is known only
    at its time. Some were announced on the day. The others are bounds, not announced days.
    A report after :data:`CHECKED` that appeared late is left out, because its time is not
    known. A release still to come is left out too.

    Args:
        reports: The reports' dates.
        days: The schedule's release days.
        now: The time of the pull.

    Returns:
        The bars, in time order, each with ``released`` 1 and :data:`KNOWN`.
    """
    days = sorted(days)
    known: dict[datetime, float] = {}
    for report in reports:
        at = release_time(report, days)
        if at is None or at > now or _known(report, at, None, now) is None:
            continue
        notice = report >= WEEKLY and report not in IRREGULAR
        known[at] = releases.known(at.date()) if notice else at.timestamp()
    return [Bar(at.astimezone(UTC).isoformat(), {"released": 1.0, KNOWN: known[at]})
            for at in sorted(known)]  # fmt: skip


_CACHE: dict[str, tuple[date, ...]] = {}  # the schedule's days, by the hour they were read


def schedule(get: Get, now: datetime) -> tuple[date, ...]:
    """Every release day on the schedule: the past years', and the live page's.

    The live page is read once an hour, however many symbols a pull asks for.

    Args:
        get: Reads one URL's text.
        now: The time of the pull.

    Returns:
        The days, sorted.
    """
    hour = now.strftime("%Y-%m-%dT%H")
    if hour not in _CACHE:
        _CACHE.clear()
        live = [d for year in schedule_days(get(SCHEDULE)).values() for d in year]
        _CACHE[hour] = tuple(sorted(set(past_days()) | set(live)))
    return _CACHE[hour]


def pull_symbol(symbol: str, last: str | None, get: Get, now: datetime) -> list[Bar]:
    """One series' bars (the module's docstring).

    Args:
        symbol: ``release``, or ``<report>.<ticker>``, such as ``legacy.GC``.
        last: The time of the series' last bar, or None for its whole history.
        get: Reads one URL's text.
        now: The time of the pull.

    Returns:
        The bars.

    Raises:
        ValueError: The symbol is none of these, or the market isn't in that report.
    """
    days = schedule(get, now)
    since = _since(last).isoformat()
    if symbol == RELEASE:
        url = query(REPORTS[LEGACY].resource, f"{DATE} >= '{since}'", select=DATE, group=DATE)
        reports = {_day(row[DATE]) for row in json.loads(get(url))}
        found = release_bars(reports, days, now)
        if last is None:
            return found
        stamp = datetime.fromisoformat(last).astimezone(UTC).isoformat()
        return [b for b in found if b.time > stamp]
    # A symbol with a second dot is refused whichever dot splits it.
    name, _, ticker = symbol.partition(".")  # pragma: no mutate, equivalent
    market = MARKETS.get(ticker)
    if name not in REPORTS or market is None or (name != LEGACY and name not in market.reports):
        valid = [RELEASE] + [f"{r}.{t}" for t, m in MARKETS.items() for r in (LEGACY, *m.reports)]
        raise ValueError(f"{symbol!r} is not one of {', '.join(valid)}")
    report = REPORTS[name]
    start = max(since, market.start.isoformat())
    url = query(report.resource, f"{CODE} = '{market.code}' AND {DATE} >= '{start}'")
    return bars(json.loads(get(url)), report, days, now, last)


def fields_of(report: str) -> tuple[str, ...]:
    """Every numeric field that one CFTC report keeps: its columns and net positions.

    Args:
        report: One of :data:`REPORTS`.

    Returns:
        The field names, in order.
    """
    spec = REPORTS[report]
    return (*spec.columns, *spec.nets)


def all_fields() -> list[str]:
    """Every numeric field kept by any CFTC report, sorted for the JSON Schema.

    Returns:
        Sorted unique field names across :data:`REPORTS`.
    """
    return sorted({f for r in REPORTS for f in fields_of(r)})


def field_error(report: str, fld: str, where: str) -> str | None:
    """Validate a ``cot(report, field)`` node's report and field names.

    Args:
        report: The requested CFTC report name.
        fld: The requested position field name.
        where: The node's location in the rule, for error messages.

    Returns:
        An error message when invalid, or None when valid.
    """
    if report not in REPORTS:
        return f"{where}.cot.report: one of {', '.join(REPORTS)}"
    if fld not in (allowed := fields_of(report)):
        return f"{where}.cot.field: one of {', '.join(allowed)}"
    return None


def reports_in(rule: object) -> set[str]:
    """The CFTC report names that a rule's ``cot`` inputs read.

    Args:
        rule: A checked rule, or any part of one.

    Returns:
        The report names, such as ``{"legacy"}``.
    """
    if isinstance(rule, list):
        return set().union(*(reports_in(x) for x in rule))
    if not isinstance(rule, Mapping):
        return set()
    found = {rule["cot"]["report"]} if isinstance(rule.get("cot"), Mapping) else set()
    return found.union(*(reports_in(v) for v in rule.values()))


def sources(tickers: Iterable[str], reports: Iterable[str]) -> list[Source]:
    """Each ticker's ``cftc-cot`` series for the reports a rule reads.

    Tickers outside :data:`MARKETS`, or without a report (such as ``disagg`` on a financial
    future), are left out.

    Args:
        tickers: The strategy's tickers, in order.
        reports: The report names, such as ``("legacy",)``.

    Returns:
        The series, by ticker and then report.
    """
    found: list[Source] = []
    for ticker in tickers:
        market = MARKETS.get(ticker)
        if market is None:
            continue
        for report in reports:
            if report == LEGACY or report in market.reports:
                found.append(Source(DATASET, f"{report}.{ticker}"))
    return found


def pull(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """The fetcher of ``cftc-cot``: one series' bars now (:func:`pull_symbol`).

    Args:
        symbol: The series' symbol.
        horizon: Unused: a report has no horizon.
        last: The time of the series' last bar, or None.

    Returns:
        The bars.
    """
    del horizon  # a report has no horizon
    return pull_symbol(symbol, last, fetch, datetime.now(UTC))
