"""Quarterly EPS beside the analysts' consensus, from Alpha Vantage, back to 1996 (#3333).

Alpha Vantage's ``EARNINGS`` gives, for each quarter, the day of the report and whether it came
before the open or after the close. It also gives the reported EPS, the consensus estimate and
the surprise. One request reads a company's whole history.

The reported EPS is the adjusted ("street") EPS that analysts estimate, not the GAAP EPS of
``sec-xbrl``. Alpha Vantage restates past values for each later split. So a split revises the
past lines, but not the surprise in percent.

Each quarter's bar is stamped at the first New York close that can react to the report
(:func:`earnings.first_close`, #567). A pre-market report moves that day's close. A post-market
report, or one with no time, moves the next weekday's close. So the stamp is the time the value
is public, and the dataset needs no back-fill delay.
"""

from __future__ import annotations

import math
from datetime import UTC, date, datetime, time

from open_familyoffice.data.filings.earnings import NEW_YORK, first_close
from open_familyoffice.data.markets import alpha_vantage_intraday as intraday
from open_familyoffice.data.markets import web
from open_familyoffice.store.store import Bar

DATASET = "alpha-vantage-earnings"  # the dataset's id in the registry
QUARTERS = "quarterlyEarnings"  # the reply's key for the quarters
PRE_MARKET = "pre-market"  # the reply's reportTime of a report before the open
# The time at which a report comes out. A pre-market report comes out before the open. Any other
# report comes out at the close, which :func:`earnings.first_close` counts as too late for that
# day's close.
BEFORE_OPEN, AT_CLOSE = time(9), time(16)
# Each bar field, by the reply's field that gives it
FIELDS = {"eps": "reportedEPS", "estimate": "estimatedEPS", "surprise": "surprise",
          "surprise_pct": "surprisePercentage"}  # fmt: skip


def fetch(symbol: str, horizon: str, last: str | None,
          read: intraday.Get | None = None) -> list[Bar]:  # fmt: skip
    """Pull a company's quarterly reports, with one ``EARNINGS`` request.

    Args:
        symbol: The company's ticker, such as "AAPL".
        horizon: Unused: a report has no horizon.
        last: Unused: each pull reads the whole history, so the store sees each restatement.
        read: Reads one query's JSON reply, or None for :func:`alpha_vantage_intraday.get`.

    Returns:
        The quarters' bars (:func:`quarter_bars`).

    Raises:
        FetchSkipped: ALPHA_VANTAGE_API_KEY isn't set, or the reply has no quarters, as for a
            delisted symbol. The message gives the reply's note.
    """
    from open_familyoffice.data.markets.fetchers import FetchSkipped  # fetchers imports this module

    del horizon, last  # one request reads the whole history
    try:
        reply = (read or intraday.get)({"function": "EARNINGS", "symbol": symbol})
    except intraday.NoKey as e:
        raise FetchSkipped(str(e)) from e
    if not reply.get(QUARTERS):
        raise FetchSkipped(f"no quarters: {web.note(reply)}")
    return quarter_bars(reply[QUARTERS])


def reacting_close(reported: str, report_time: str | None) -> str:
    """The first New York close that can react to a report, in this store's UTC form.

    Args:
        reported: The report's day, YYYY-MM-DD.
        report_time: The reply's ``reportTime``: "pre-market", "post-market", another value,
            or None when the reply has none.

    Returns:
        The close's time, ISO 8601 with "+00:00".

    Examples:
        >>> reacting_close("2026-04-30", "pre-market")
        '2026-04-30T20:00:00+00:00'
        >>> reacting_close("2026-05-01", "post-market")  # a Friday
        '2026-05-04T20:00:00+00:00'
    """
    at = BEFORE_OPEN if report_time == PRE_MARKET else AT_CLOSE
    out = datetime.combine(date.fromisoformat(reported), at, NEW_YORK)
    return datetime.fromtimestamp(first_close(out), tz=UTC).isoformat()


def quarter_bars(rows: list[dict[str, str]]) -> list[Bar]:
    """The reply's quarters as bars, each at its reacting close (:func:`reacting_close`).

    A bar has each field of :data:`FIELDS` whose value is a finite number. Alpha Vantage gives
    "None" for a quarter with no estimate, so such a bar has ``eps`` only. A quarter with no
    report day, or with no field left, gives no bar.

    Args:
        rows: The reply's quarters.

    Returns:
        The bars, in time order.
    """
    bars = []
    for row in rows:
        values = {name: number for name, field in FIELDS.items()
                  if (number := _number(row.get(field))) is not None}  # fmt: skip
        reported = row.get("reportedDate", "None")
        if values and reported != "None":
            bars.append(Bar(reacting_close(reported, row.get("reportTime")), values))
    return sorted(bars, key=lambda b: b.time)


def _number(text: str | None) -> float | None:
    """A reply's value as a finite number.

    Args:
        text: The value, such as "2.05", "None" or "", or None when the field is absent.

    Returns:
        The number, or None when the text isn't a finite number.
    """
    if not text:
        return None
    try:
        number = float(text)
    except ValueError:
        return None
    return number if math.isfinite(number) else None
