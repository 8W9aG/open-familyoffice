"""The policy rate that each decision of five central banks set, as ``<bank>.rate`` (#1624).

Each bar is at the time of one decision of ``<bank>.decision`` (:mod:`central_banks`).

The field ``rate`` is the policy rate that the decision set, in percent.

The field ``change`` is ``rate`` less the rate of the decision before. It is above 0 for a
rise, below 0 for a cut and 0 for a hold. The first bar has none, nor has the first after a
gap.

It is a series apart from ``<bank>.decision``. A scheduled decision's day is known from
January, but its rate only when it is announced. An unscheduled decision with no recorded time
is at 00:00 of its day, so its rate is known from the day after.

The banks' rates, each from the bank's own record:

- **ECB.** ``rate`` is the deposit facility rate. ``main`` and ``main_change`` are the main
  refinancing rate, which moved alone in some decisions, such as the cuts of May and November
  2013. The ECB's data API (:data:`ECB_CHANGES`) gives both by the day they took effect. That
  is days after the decision, so the newest decision's rates come from its press release.
- **Bank of England.** Bank Rate, from the MPC's voting history. A decision that the workbook
  doesn't have yet comes from the news on its monetary policy page (:data:`BOE_NEWS`).
- **Bank of Japan.** The target for the overnight call rate (:mod:`boj_rates`).
- **Bank of Canada.** The target for the overnight rate, from each release's title, or its
  description when the title gives none.
- **Reserve Bank of Australia.** The cash rate target, from its cash rate page
  (:data:`RBA_CASH`). The page has a row for each meeting, by the day after it.
"""

from __future__ import annotations

import csv
import functools
import html
import io
import re
from collections.abc import Iterable, Sequence
from datetime import UTC, date, datetime, time, timedelta

from open_familyoffice.data.macro import central_bank_pages as pages
from open_familyoffice.data.macro import central_banks as cb
from open_familyoffice.data.macro import markup
from open_familyoffice.data.macro.bank_pages import Get, cells, fetch, month, page_text, plain
from open_familyoffice.data.macro.banks import boj_rates
from open_familyoffice.data.macro.central_banks import BOC, BOE, BOJ, ECB, RBA, Decision
from open_familyoffice.store.store import KNOWN, Bar

ECB_SITE = "https://www.ecb.europa.eu"
ECB_CHANGES = ("https://data-api.ecb.europa.eu/service/data/FM/B.U2.EUR.4F.KR."
               "DFR+MRR_FR+MRR_MBR.LEV?format=csvdata&detail=dataonly")  # fmt: skip
# The API's name of each rate. The main rate was a fixed rate, or the least bid allowed.
ECB_RATES = {"DFR": "rate", "MRR_FR": "main", "MRR_MBR": "main"}
ECB_NAMES = {"deposit facility": "rate", "main refinancing operations": "main",
             "marginal lending facility": "lending"}  # fmt: skip
BOE_NEWS = "https://www.bankofengland.co.uk/monetary-policy"
RBA_CASH = "https://www.rba.gov.au/statistics/cash-rate/"
# Decisions whose release in the feed doesn't give the target. The first four name Bank Rate,
# 0.25 above the target, and the fifth only the size of the cut. The last is the joint one.
BOC_LISTED = {
    date(2000, 12, 5): 5.75, date(2001, 1, 23): 5.5, date(2001, 3, 6): 5.0,
    date(2001, 4, 17): 4.75, date(2001, 5, 29): 4.5, date(2008, 10, 8): 2.5,
}  # fmt: skip
CHANGES = {"rate": "change", "main": "main_change"}  # each rate's field, and its change's
# The range of a policy rate, in percent. The banks' own run from -0.5 to 14, the RBA's of 1990.
PLAUSIBLE = (-2.0, 25.0)
LATE = timedelta(days=2)  # how long after a decision its rate may still be missing
_FRACTIONS = {"¼": 0.25, "½": 0.5, "¾": 0.75, "1/4": 0.25, "1/2": 0.5, "3/4": 0.75}
_BOC_RATE = re.compile(r"\b(?:at|to|bound of) (?:(\d+(?:\.\d+)?) ?)?(¼|½|¾|1/4|1/2|3/4)? ?"
                       r"(?:%|per ?cent\b)")  # fmt: skip
_BOC_TEXT, _BOC_END = re.compile(r"<description>"), re.compile(r"</description>")
_BOE_ITEM = re.compile(r'datetime="(\d{4}-\d{2}-\d{2})"(?:(?!datetime=).)*?'
                       r"Bank Rate \w+ (?:at|to) ([\d.]+)%", re.S | re.I)  # fmt: skip
_ECB_NAME = re.compile("|".join(ECB_NAMES))
_ECB_PERCENT = re.compile(r"([-\u2212]?\d+\.\d+) ?%")
_RBA_DAY = re.compile(r"(\d{1,2}) ([A-Z][a-z]+) (\d{4})")

Rates = dict[date, dict[str, float]]  # the fields that each decision set, by its day


def ecb_changes(text: str) -> dict[str, dict[date, float]]:
    """The ECB's rates by the day each took effect.

    Args:
        text: The CSV (:data:`ECB_CHANGES`).

    Returns:
        ``rate`` and ``main``, each a rate in percent by day. A row with no value marks the
        end of a kind of tender, and is left out.
    """
    out: dict[str, dict[date, float]] = {"rate": {}, "main": {}}
    for row in csv.DictReader(io.StringIO(text)):
        if row["OBS_VALUE"]:
            day = date.fromisoformat(row["TIME_PERIOD"])
            out[ECB_RATES[row["PROVIDER_FM_ID"]]][day] = float(row["OBS_VALUE"])
    return out


def ecb_release(text: str) -> dict[str, float]:
    """The rates that a press release of the ECB gives.

    A sentence gives them when it names as many rates as it has percentages, in one order.

    Args:
        text: The release as plain text.

    Returns:
        ``rate`` and ``main``, or nothing when the release doesn't give both.
    """
    out: dict[str, float] = {}
    for sentence in text.split(". "):
        names, values = _ECB_NAME.findall(sentence), _ECB_PERCENT.findall(sentence)
        if len(names) == len(values):
            for name, value in zip(names, values, strict=True):  # pragma: no mutate
                out.setdefault(ECB_NAMES[name], float(value.replace("\u2212", "-")))
    return {name: out[name] for name in CHANGES} if set(CHANGES) <= set(out) else {}


def ecb(days: Sequence[date], get: Get) -> Rates:
    """The ECB's rates after each decision.

    Args:
        days: The days of its decisions, sorted.
        get: Reads one URL's bytes.

    Returns:
        The rates. A decision before the newest set what took effect last before the decision
        after it. The newest one's come from its release, because the API doesn't have a
        change until it takes effect.
    """
    changes, out = ecb_changes(page_text(get, ECB_CHANGES)), {}
    for day, after in zip(days, days[1:], strict=False):  # pragma: no mutate
        out[day] = {name: by_day[max(d for d in by_day if d < after)]
                    for name, by_day in changes.items()}  # fmt: skip
    for day in days[-1:]:
        year = page_text(get, pages.ECB_YEAR.format(year=day.year))
        for listed, item in pages.ecb_items(year):
            link = pages.ECB_DECISION.search(item)
            if link and listed == day:
                out[day] = ecb_release(plain(page_text(get, ECB_SITE + link.group(1))))
    return out


def boe(get: Get) -> Rates:
    """Bank Rate after each decision of the Bank of England.

    Args:
        get: Reads one URL's bytes.

    Returns:
        The rates. The workbook's take the place of the news'.
    """
    news = {date.fromisoformat(day): float(rate)
            for day, rate in _BOE_ITEM.findall(page_text(get, BOE_NEWS))}  # fmt: skip
    votes = pages.boe_rates(get(pages.BOE_VOTES))
    return {day: {"rate": rate} for day, rate in (news | votes).items()}


def boc_rate(text: str) -> float | None:
    """The target that a Bank of Canada title or description gives.

    Args:
        text: The text, such as "Bank of Canada lowers overnight rate target by 1/4
            percentage point to 2 1/4 per cent". Its HTML can be escaped twice.

    Returns:
        The rate in percent, or None when the text gives none.
    """
    text = " ".join(html.unescape(html.unescape(text)).split())
    for whole, part in _BOC_RATE.findall(text):
        if whole or part:
            return float(whole or 0) + _FRACTIONS.get(part, 0.0)
    return None


def boc(get: Get) -> Rates:
    """The target for the overnight rate after each decision of the Bank of Canada.

    Args:
        get: Reads one URL's bytes.

    Returns:
        The rates, from the feed of its releases and :data:`BOC_LISTED`.
    """
    out: Rates = {}
    for number in range(1, pages.BOC_PAGES + 1):
        page = pages.feed_page(get, pages.BOC_RELEASES.format(page=number))
        for title, url, day, item in pages.boc_entries(page):
            if not pages.boc_decides(title, url):
                continue
            rate = boc_rate(title)
            if rate is None:
                texts = (text for _, text in markup.blocks(item, _BOC_TEXT, _BOC_END))
                rate = boc_rate(" ".join(texts))
            if rate is not None:
                out[day] = {"rate": rate}
        if pages.boc_releases(page)[1]:
            break
    return out | {day: {"rate": rate} for day, rate in BOC_LISTED.items()}


def rba(get: Get) -> Rates:
    """The cash rate target after each decision of the Reserve Bank of Australia.

    Args:
        get: Reads one URL's bytes.

    Returns:
        The rates, by the day before each took effect. A target that was a range, as in 1990,
        is left out.
    """
    out: Rates = {}
    for row in cells(page_text(get, RBA_CASH)):
        day = _RBA_DAY.fullmatch(row[0])
        if day and len(row) > 2 and re.fullmatch(r"\d+\.\d+", row[2]):
            effective = date(int(day.group(3)), month(day.group(2)), int(day.group(1)))
            out[effective - timedelta(days=1)] = {"rate": float(row[2])}
    return out


def read(bank: str, days: Sequence[date], get: Get) -> Rates:
    """The rates that a bank's decisions set.

    Args:
        bank: The bank, one of :data:`central_banks.BANKS`.
        days: The days of its decisions so far, sorted.
        get: Reads one URL's bytes.

    Returns:
        The rates by day. A day can be missing, and some days can be no decision's.
    """
    if bank == ECB:
        return ecb(days, get)
    if bank == BOJ:
        return {day: {"rate": rate} for day, rate in boj_rates.rates(days, get).items()}
    return {BOE: boe, BOC: boc, RBA: rba}[bank](get)


def bars(bank: str, found: Iterable[Decision], rates: Rates) -> list[Bar]:
    """Each decision's rates as a bar, with their changes from the decision before.

    Args:
        bank: The bank.
        found: Its decisions so far.
        rates: The rates that they set (:func:`read`).

    Returns:
        The bars, in time order. A decision with no rate has none.
    """
    out: list[Bar] = []
    before: dict[str, float] = {}
    for decision in sorted(found, key=lambda d: d.day):
        fields = rates.get(decision.day, {})
        changes = {CHANGES[name]: round(value - before[name], 4)
                   for name, value in fields.items() if name in before}  # fmt: skip
        before = fields
        if fields:
            at = cb.at(bank, decision)
            next_day = cb.moment(bank, decision.day + timedelta(days=1), time(0))
            known = {KNOWN: (at if decision.at else next_day).timestamp()}
            out.append(Bar(at.astimezone(UTC).isoformat(), fields | changes | known))
    return out


def pull(bank: str, get: Get = fetch, now: datetime | None = None) -> list[Bar]:
    """The bars of ``<bank>.rate`` now.

    Args:
        bank: The bank, one of :data:`central_banks.BANKS`.
        get: Reads one URL's bytes. Each URL is read once.
        now: The time of the pull. The default is now.

    Returns:
        The bars.

    Raises:
        ValueError: A rate is outside :data:`PLAUSIBLE`. Or the newest decision is over
            :data:`LATE` old and its rate can't be read. In both cases, the bank changed a page.
    """
    now, once = now or datetime.now(UTC), functools.cache(get)
    found = cb.load(bank, lambda b: pages.read(b, once), now)
    past = {d.day: d for d in found if cb.at(bank, d) <= now}
    days = sorted(past)
    rates = read(bank, days, once)
    low, high = PLAUSIBLE
    for day, fields in rates.items():
        if not all(low <= rate <= high for rate in fields.values()):
            raise ValueError(f"the {bank} rates of {day} are not plausible: {fields}")
    if days and not rates.get(days[-1]) and now - cb.at(bank, past[days[-1]]) > LATE:
        raise ValueError(f"no rate for the {bank} decision of {days[-1]}: did its page change?")
    return bars(bank, past.values(), rates)


def series(bank: str, name: str) -> list[Bar]:
    """One series of a bank now: this module's ``rate``, or one of :mod:`central_banks`.

    Args:
        bank: The bank, one of :data:`central_banks.BANKS`.
        name: ``rate``, ``decision`` or ``ahead``.

    Returns:
        The bars. :func:`central_banks.check` refuses a name that is unknown.
    """
    return pull(bank) if name == cb.RATE else cb.pull(bank, name, pages.read)
