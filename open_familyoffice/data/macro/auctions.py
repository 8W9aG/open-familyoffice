"""US Treasury auctions as point-in-time events: when each was known, and its results (#1395).

Two public sources are read and merged. Fiscal Data's ``auctions_query`` (:data:`HISTORY`) has
every auction from 31 October 1979, but stopped updating in October 2026. TreasuryDirect's
``auctioned`` (:data:`RECENT`) is current, but keeps about the last 18 months. An auction in
both, by its CUSIP and its day, takes TreasuryDirect's row.

Each auction is two bars in ``macro-calendar``, both at its competitive close in ET:

- ``auction.<key>`` holds what the announcement says, ``offering`` (billions) and
  ``reopening``. It is known from :data:`ANNOUNCED` ET on the announcement's day, so a rule
  can see it coming. Treasury usually announces at 11:00, but the sources give the day only.
- ``result.<key>`` holds the results, known only at the close. ``high`` is the high yield, a
  bill's high rate, or an FRN's high discount margin. Then come ``bid_to_cover``, and the
  shares of the competitive awards to ``indirect`` and ``direct`` bidders and ``dealers``.

A key is the kind and its term, such as ``note-10y`` or ``bill-13w`` (:func:`key`). A note or
a bond takes its original term, so a reopening counts with its first issue. Where a source
gives no close time, the usual one is assumed (:data:`USUAL_CLOSE`). The tail against the
when-issued yield is in neither source, and neither keeps the tentative quarterly schedule.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, time
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.macro.fomc import ET
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

HISTORY = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query"
RECENT = "https://www.treasurydirect.gov/TA_WS/securities/auctioned"
PAGE = 10_000  # the most rows that Fiscal Data gives in one page
DAYS = 4_000  # how far back TreasuryDirect is asked: more than it keeps
ANNOUNCED = time(17, 0)  # when an announcement's day is safely past its 11:00 ET release
USUAL_CLOSE = {"bill": time(11, 30), "cmb": time(11, 30)}  # else 13:00 ET (:data:`COUPON_CLOSE`)
COUPON_CLOSE = time(13, 0)
EVENT, RESULT = "auction", "result"  # the two families of symbols in macro-calendar
_TERM = re.compile(r"(\d+)-(Year|Month|Week|Day)")
_UNIT = {"Year": "y", "Month": "m", "Week": "w", "Day": "d"}

Get = Callable[[str], Any]  # reads one URL's JSON


@dataclass(frozen=True)
class Auction:
    """One auction, from either source.

    Attributes:
        cusip: The security's CUSIP.
        key: Its kind and term (:func:`key`).
        announced: The announcement's day.
        held: The auction's day.
        close: The competitive close, in ET.
        offering: The amount offered, in dollars.
        reopening: Whether it reopens an issue.
        high: The high yield, rate or discount margin, or None before the results.
        bid_to_cover: The bid-to-cover ratio, or None.
        indirect: The share of the competitive awards to indirect bidders, or None.
        direct: The share to direct bidders, or None.
        dealers: The share to primary dealers, or None.
    """

    cusip: str
    key: str
    announced: date
    held: date
    close: time
    offering: float
    reopening: bool
    high: float | None
    bid_to_cover: float | None
    indirect: float | None
    direct: float | None
    dealers: float | None


def fetch(url: str) -> Any:
    """One URL's JSON, from a public government source.

    Args:
        url: The URL.

    Returns:
        The parsed JSON.
    """
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib fixes the case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (fixed hosts)
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310 (fixed hosts)
        return json.loads(web.read(response, "treasury auctions"))


def _number(value: Any) -> float | None:
    """A source's number, or None for its empty or "null" ones.

    Args:
        value: The field's value.

    Returns:
        The number, or None.
    """
    if value in (None, "", "null"):
        return None
    return float(value)


def term(text: str | None) -> str | None:
    """A term as a key's suffix: "10-Year" is "10y", "5-Year 2-Month" is "5y2m".

    Args:
        text: The source's term.

    Returns:
        The suffix, or None for a term the sources leave empty.
    """
    parts = _TERM.findall(text or "")  # pragma: no mutate, equivalent: any text with no term
    return "".join(n + _UNIT[unit] for n, unit in parts) or None


def kind(security: str, tips: bool, frn: bool, cmb: bool) -> str:
    """An auction's kind: bill, cmb, note, bond, tips or frn.

    Args:
        security: The source's type: Bill, Note or Bond.
        tips: Whether it is inflation-protected.
        frn: Whether it is a floating-rate note.
        cmb: Whether it is a cash management bill.

    Returns:
        The kind.
    """
    return "tips" if tips else "frn" if frn else "cmb" if cmb else security.lower()


def key(kind_: str, current: str | None, original: str | None) -> str | None:
    """An auction's series key: its kind, then its term (:func:`term`).

    Args:
        kind_: Its kind (:func:`kind`).
        current: Its term as auctioned.
        original: Its term at first issue. A note or a bond takes this one.

    Returns:
        Such as "note-10y", or None when the term is missing.
    """
    found = term(current if kind_ in ("bill", "cmb") else original or current)
    return None if found is None else f"{kind_}-{found}"


def _shares(indirect: Any, direct: Any, dealers: Any) -> tuple[float | None, ...]:
    """Each bidder class's share of the competitive awards.

    Args:
        indirect: Indirect bidders' awards.
        direct: Direct bidders' awards.
        dealers: Primary dealers' awards.

    Returns:
        The three shares, or Nones when any is missing or they sum to 0.
    """
    found = [_number(v) for v in (indirect, direct, dealers)]
    if any(v is None for v in found) or not sum(found):  # type: ignore[arg-type]
        return None, None, None
    total = sum(found)  # type: ignore[arg-type]
    return tuple(v / total for v in found)  # type: ignore[operator]


def _close(text: Any, kind_: str) -> time:
    """The competitive close, or the kind's usual one when the source gives none.

    Args:
        text: Such as "01:00 PM", or empty.
        kind_: The auction's kind.

    Returns:
        The time, in ET.
    """
    if text in (None, "", "null"):
        return USUAL_CLOSE.get(kind_, COUPON_CLOSE)
    return datetime.strptime(str(text), "%I:%M %p").time()


def from_history(row: Mapping[str, Any]) -> Auction | None:
    """One Fiscal Data row as an auction.

    Args:
        row: The row.

    Returns:
        The auction, or None when it has no term or no amount offered.
    """
    k = kind(row["security_type"], row.get("inflation_index_security") == "Yes",
             row.get("floating_rate") == "Yes",
             row.get("cash_management_bill_cmb") == "Yes")  # fmt: skip
    found = key(k, row.get("security_term"), row.get("original_security_term"))
    offering = _number(row.get("offering_amt"))
    if found is None or offering is None:
        return None
    high = (_number(row.get("high_yield")) or _number(row.get("high_discnt_rate"))
            or _number(row.get("high_discnt_margin")))  # fmt: skip
    shares = _shares(row.get("indirect_bidder_accepted"), row.get("direct_bidder_accepted"),
                     row.get("primary_dealer_accepted"))  # fmt: skip
    return Auction(row["cusip"], found, date.fromisoformat(row["announcemt_date"]),
                   date.fromisoformat(row["auction_date"]), _close(row.get("closing_time_comp"), k),
                   offering, row.get("reopening") == "Yes", high,
                   _number(row.get("bid_to_cover_ratio")), *shares)  # fmt: skip


def from_recent(row: Mapping[str, Any]) -> Auction | None:
    """One TreasuryDirect row as an auction.

    Args:
        row: The row.

    Returns:
        The auction, or None when it has no term, no amount offered or no close date.
    """
    k = kind(row["securityType"], row.get("inflationProtected") == "Yes",
             row.get("floatingRate") == "Yes", row.get("cashManagementBill") == "Yes")  # fmt: skip
    found = key(k, row.get("securityTerm"), row.get("originalSecurityTerm"))
    offering = _number(row.get("offeringAmount"))
    held = row.get("competitiveAuctionCloseDate") or row.get("auctionDate")
    if found is None or offering is None or not held:
        return None
    high = (_number(row.get("highYield")) or _number(row.get("highRate"))
            or _number(row.get("highDiscountMargin")))  # fmt: skip
    shares = _shares(row.get("indirectBiddersCompetitiveParAwarded"),
                     row.get("directBiddersCompetitiveParAwarded"),
                     row.get("primaryDealersCompetitiveParAwarded"))  # fmt: skip
    return Auction(row["cusip"], found, date.fromisoformat(row["announcementDate"][:10]),
                   date.fromisoformat(held[:10]), _close(row.get("competitiveAuctionCloseTime"), k),
                   offering, row.get("reopening") == "Yes", high,
                   _number(row.get("bidToCoverRatio")), *shares)  # fmt: skip


def history(get: Get) -> list[Auction]:
    """Every auction in Fiscal Data, in pages, with a progress line.

    Args:
        get: Reads one URL's JSON.

    Returns:
        The auctions, in the source's order.

    Raises:
        ValueError: The source sends no short page in ``web.MAX_PAGES`` pages.
    """
    rows: list[Mapping[str, Any]] = []
    progress: Progress | None = None
    for number in range(1, web.MAX_PAGES + 1):
        query = {"sort": "auction_date", "page[size]": str(PAGE), "page[number]": str(number)}
        page = get(f"{HISTORY}?{urllib.parse.urlencode(query)}")
        rows += page["data"]
        total = page["meta"]["total-count"]
        progress = progress or Progress("Fiscal Data auction rows read", total)
        progress.step(len(page["data"]))
        if len(page["data"]) < PAGE:
            return [a for a in map(from_history, rows) if a is not None]
    raise ValueError(web.too_many_pages("Fiscal Data's auctions"))


def recent(get: Get) -> list[Auction]:
    """The auctions that TreasuryDirect keeps.

    Args:
        get: Reads one URL's JSON.

    Returns:
        The auctions.
    """
    query = {"format": "json", "days": str(DAYS)}
    return [a for a in map(from_recent, get(f"{RECENT}?{urllib.parse.urlencode(query)}"))
            if a is not None]  # fmt: skip


def merged(old: Iterable[Auction], new: Iterable[Auction]) -> list[Auction]:
    """The two sources as one: TreasuryDirect's row wins an auction that both have.

    Two auctions of one key at one close are one bar, so the larger offering is kept.

    Args:
        old: Fiscal Data's auctions.
        new: TreasuryDirect's.

    Returns:
        The auctions, by key and then close.
    """
    by_cusip = {(a.cusip, a.held): a for a in old} | {(a.cusip, a.held): a for a in new}
    by_bar: dict[tuple[str, date, time], Auction] = {}
    for a in by_cusip.values():
        slot = (a.key, a.held, a.close)
        if slot not in by_bar or a.offering > by_bar[slot].offering:
            by_bar[slot] = a
    return [by_bar[slot] for slot in sorted(by_bar)]


def _at(day: date, moment: time) -> datetime:
    """A day and a time in ET, as a UTC time.

    Args:
        day: The day.
        moment: The time in ET.

    Returns:
        The time in UTC.
    """
    return datetime.combine(day, moment, tzinfo=ET).astimezone(UTC)


def bars(found: Iterable[Auction], family: str, series: str, now: datetime) -> list[Bar]:
    """One series' bars: an auction family's events or results, for one key (#1395).

    Args:
        found: The auctions (:func:`merged`).
        family: :data:`EVENT` or :data:`RESULT`.
        series: The key, such as "note-10y".
        now: The time of the pull. A result still to come isn't kept.

    Returns:
        The bars, in time order, each with :data:`KNOWN`.
    """
    out = []
    for a in found:
        if a.key != series:
            continue
        at = _at(a.held, a.close)
        if family == EVENT:
            known = min(_at(a.announced, ANNOUNCED), at)  # never after the auction itself
            values = {"offering": a.offering / 1e9, "reopening": float(a.reopening)}
        elif a.high is None or at > now:
            continue  # no results yet
        else:
            known = at
            values = {"high": a.high} | {name: v for name, v in (
                ("bid_to_cover", a.bid_to_cover), ("indirect", a.indirect),
                ("direct", a.direct), ("dealers", a.dealers)) if v is not None}  # fmt: skip
        out.append(Bar(at.isoformat(), values | {KNOWN: known.timestamp()}))
    return out


_CACHE: dict[str, list[Auction]] = {}  # the merged auctions, by the hour they were read in


def load(get: Get, now: datetime) -> list[Auction]:
    """Both sources, merged, read once an hour however many symbols a pull asks for.

    Args:
        get: Reads one URL's JSON.
        now: The time of the pull.

    Returns:
        The auctions (:func:`merged`).
    """
    hour = now.strftime("%Y-%m-%dT%H")
    if hour not in _CACHE:
        _CACHE.clear()
        _CACHE[hour] = merged(history(get), recent(get))
    return _CACHE[hour]


def symbols(found: Iterable[Auction]) -> list[str]:
    """Every symbol the auctions give in macro-calendar: both families of each key.

    Args:
        found: The auctions.

    Returns:
        Such as "auction.note-10y" and "result.note-10y", sorted.
    """
    keys = {a.key for a in found}
    return sorted(f"{family}.{k}" for k in keys for family in (EVENT, RESULT))


def pull(family: str, series: str) -> list[Bar]:
    """One series' bars now, from the auctions read this hour (:func:`load`, :func:`bars`).

    Args:
        family: The auction's family of symbols, such as "auction".
        series: The series in it, such as "note-10y".

    Returns:
        The bars.
    """
    now = datetime.now(UTC)
    return bars(load(fetch, now), family, series, now)
