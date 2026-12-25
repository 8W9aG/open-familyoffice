"""Options-surface summary bars from Alpha Vantage ``HISTORICAL_OPTIONS`` (#3798).

Each request returns one trading day's US equity option chain with quotes, IV, and Greeks.
This module condenses each chain into one bar: ATM IV spread, term slope, volume ratio,
and spread in basis points.

Alpha Vantage rounds its implied volatility to a grid with steps of 0.976 volatility points. The
spread between a call and its put is often no larger. So the volatilities here come from the
quotes instead, with an American pricer (:mod:`options.american`, #4127). Alpha Vantage's own
volatility and delta only choose the pair.
"""

from __future__ import annotations

import json
import math
import os
import time
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable
from datetime import UTC, date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from labinacan.progress import Progress

from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.options import american, underlying
from open_familyoffice.store.store import Bar

DATASET = "alpha-vantage-options"
NEW_YORK = ZoneInfo("America/New_York")
GAP = 0.85  # seconds between requests to stay under Alpha Vantage's 75 req/min tier
DEFAULT_START = date(2018, 10, 5)  # first Friday after KOD's IPO
MAX_IV = 5.0  # drops deep-ITM 9.99+ placeholder IV prints
ATM_DTE = (30, 90)
FRONT_DTE = (14, 45)
BACK_DTE = (60, 120)
DELTA_BAND = (0.25, 0.75)
# The most pairs that one window tries, the best first. Without it, a chain of bad quotes that no
# volatility gives would solve every pair (#4209).
MAX_PAIRS = 100
# The most chains that one pull asks for. A first pull has over 2,000 weekdays, and once read them
# all in one tick (#3846). The weekly history to 2026 fits in one pull.
MAX_CHAINS = 500

Get = Callable[[str], bytes]


def _float(row: dict[str, Any], key: str) -> float | None:
    """Parse one finite float field from an option contract row.

    Args:
        row: One contract dictionary from Alpha Vantage.
        key: The field name to parse.

    Returns:
        The finite float value, or None if absent or non-finite.
    """
    raw = row.get(key)
    if raw is None:
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def _pairs(  # long-function: parses, filters, and ranks matched call/put pairs in one pass
    contracts: list[dict[str, Any]],
    day: date,
    dte_range: tuple[int, int],
    target_dte: int,
) -> list[tuple[dict[str, float], dict[str, float]]]:
    """Rank the matched-strike call/put pairs by how near the call is to 0.50 delta.

    Args:
        contracts: Parsed option contract rows for one quote day.
        day: The quote date.
        dte_range: Inclusive ``(min_dte, max_dte)`` bounds in calendar days.
        target_dte: Preferred days to expiry used to break delta ties.

    Returns:
        Each pair's ``(call_metrics, put_metrics)``, the best first.
    """
    calls: dict[tuple[str, str], dict[str, float]] = {}
    puts: dict[tuple[str, str], dict[str, float]] = {}
    low_dte, high_dte = dte_range
    # Index valid calls and puts by expiry and strike inside the DTE window.
    for row in contracts:
        exp_raw = row.get("expiration")
        strike = _float(row, "strike")
        side = row.get("type")
        if not strike or side not in ("call", "put"):
            continue
        try:
            dte = (date.fromisoformat(str(exp_raw or "")) - day).days
        except ValueError:
            continue
        if not (low_dte <= dte <= high_dte):
            continue
        iv = _float(row, "implied_volatility")
        delta = _float(row, "delta")
        bid = _float(row, "bid")
        ask = _float(row, "ask")
        mark = _float(row, "mark")
        if iv is None or not (0.0 < iv < MAX_IV) or delta is None:
            continue
        # With no bid, the middle of the quotes isn't a price.
        if bid is None or ask is None or bid <= 0.0 or ask < bid:
            continue
        item = {
            "strike": strike,
            "delta": delta,
            "bid": bid,
            "ask": ask,
            "mark": mark if mark is not None and mark > 0.0 else 0.5 * (bid + ask),
            "dte": float(dte),
        }
        key = (str(exp_raw), str(row["strike"]))
        (calls if side == "call" else puts)[key] = item

    found = [
        (call, puts[key])
        for key, call in calls.items()
        if key in puts and DELTA_BAND[0] <= call["delta"] <= DELTA_BAND[1]
    ]
    return sorted(
        found, key=lambda pair: (abs(pair[0]["delta"] - 0.5), abs(pair[0]["dte"] - target_dte))
    )


def _solve(
    quote: dict[str, float], call: bool, day: date, stock: underlying.Underlying, rate: float
) -> dict[str, float] | None:
    """Add to a quote its implied volatility, and the error that its bid-ask spread gives.

    Args:
        quote: One side of a pair, from :func:`_pairs`.
        call: True for the call, False for the put.
        day: The quote date.
        stock: The stock, with a close on ``day``.
        rate: The riskless rate.

    Returns:
        The quote with ``iv``, from the middle of the bid and the ask, and ``iv_error``, half
        the bid-ask spread in volatility. None when no volatility gives the middle price.
    """
    expiry = day + timedelta(days=quote["dte"])
    option = american.Option(
        call=call,
        spot=stock.closes[day],
        strike=quote["strike"],
        years=quote["dte"] / 365,
        rate=rate,
        dividends=stock.expected(day, expiry),
    )
    iv = american.implied_vol(option, 0.5 * (quote["bid"] + quote["ask"]))
    if iv is None:
        return None
    error = 0.5 * (quote["ask"] - quote["bid"]) / american.vega(option, iv)
    return quote | {"iv": iv, "iv_error": error}


def _atm_pair(
    contracts: list[dict[str, Any]],
    day: date,
    dte_range: tuple[int, int],
    target_dte: int,
    stock: underlying.Underlying,
    rate: float,
) -> tuple[dict[str, float], dict[str, float]] | None:
    """Select the best pair whose quotes both have an implied volatility.

    Args:
        contracts: Parsed option contract rows for one quote day.
        day: The quote date.
        dte_range: Inclusive ``(min_dte, max_dte)`` bounds in calendar days.
        target_dte: Preferred days to expiry used to break delta ties.
        stock: The stock, with a close on ``day``.
        rate: The riskless rate.

    Returns:
        ``(call_metrics, put_metrics)`` for the matched pair, or None if none of the
        best :data:`MAX_PAIRS` qualify.
    """
    for call, put in _pairs(contracts, day, dte_range, target_dte)[:MAX_PAIRS]:
        solved_call = _solve(call, True, day, stock, rate)
        solved_put = _solve(put, False, day, stock, rate)
        if solved_call is not None and solved_put is not None:
            return solved_call, solved_put
    return None


def summarize(  # long-function: builds surface, flow, spread, and term metrics together
    contracts: list[dict[str, Any]], day: date, stock: underlying.Underlying
) -> dict[str, float] | None:
    """Condense one day's option chain into surface, skew, and flow metrics.

    Args:
        contracts: The ``data`` list returned by ``HISTORICAL_OPTIONS``.
        day: The quote date.
        stock: The stock's closes and dividends, and the Treasury yields.

    Returns:
        A dictionary of finite floats, or None when no valid ATM pair exists, or the stock has no
        close or no yield for the day.
    """
    rate = stock.rate(day)
    if day not in stock.closes or rate is None:
        return None
    atm = _atm_pair(contracts, day, ATM_DTE, 45, stock, rate)
    if atm is None:
        return None
    call, put = atm
    call_vol = put_vol = call_oi = put_oi = 0.0
    # Aggregate chain-wide call and put volume and open interest.
    for row in contracts:
        side = row.get("type")
        vol = _float(row, "volume") or 0.0
        oi = _float(row, "open_interest") or 0.0
        if side == "call":
            call_vol += vol
            call_oi += oi
        elif side == "put":
            put_vol += vol
            put_oi += oi

    values: dict[str, float] = {
        "call_iv": round(call["iv"], 6),
        "put_iv": round(put["iv"], 6),
        "iv_spread": round(call["iv"] - put["iv"], 6),
        "iv_spread_error": round(call["iv_error"] + put["iv_error"], 6),
        "atm_iv": round(0.5 * (call["iv"] + put["iv"]), 6),
        "call_vol": call_vol,
        "put_vol": put_vol,
        "call_oi": call_oi,
        "put_oi": put_oi,
    }
    total_vol = call_vol + put_vol
    if total_vol > 0.0:
        values["cp_vol_ratio"] = round(call_vol / total_vol, 6)
    spread = (call["ask"] - call["bid"]) + (put["ask"] - put["bid"])
    values["atm_spread_bps"] = round(spread / (call["mark"] + put["mark"]) * 10000.0, 2)

    front = _atm_pair(contracts, day, FRONT_DTE, 30, stock, rate)
    back = _atm_pair(contracts, day, BACK_DTE, 90, stock, rate)
    if front is not None and back is not None:
        front_iv = 0.5 * (front[0]["iv"] + front[1]["iv"])
        back_iv = 0.5 * (back[0]["iv"] + back[1]["iv"])
        values["front_iv"] = round(front_iv, 6)
        values["back_iv"] = round(back_iv, 6)
        values["term_slope"] = round(front_iv - back_iv, 6)
    return values


def pull_dates(start: date, end: date, horizon: str) -> list[date]:
    """Build the ordered list of quote dates to request between ``start`` and ``end``.

    Args:
        start: First calendar date to consider (inclusive).
        end: Last calendar date to consider (inclusive).
        horizon: ``"weekly"`` selects Fridays only; any other value selects all weekdays.

    Returns:
        The quote dates in ascending order.
    """
    days: list[date] = []
    cur = start
    while cur <= end:
        if (horizon == "weekly" and cur.weekday() == 4) or (
            horizon != "weekly" and cur.weekday() < 5
        ):
            days.append(cur)
        cur += timedelta(days=1)
    return days


def _default_get(url: str) -> bytes:  # pragma: no cover (network)
    """Fetch one Alpha Vantage URL with the repo's bounded reader.

    Args:
        url: The full HTTPS query URL.

    Returns:
        The raw response bytes.
    """
    time.sleep(GAP)
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310
        return web.read(response, DATASET)


def _underlying(
    ask: Callable[[dict[str, str]], dict[str, Any]], symbol: str
) -> underlying.Underlying:
    """Pull the stock's daily rows and the three-month Treasury yields.

    Args:
        ask: Sends one Alpha Vantage query and returns the parsed reply.
        symbol: The stock's ticker.

    Returns:
        The stock's data.

    Raises:
        FetchSkipped: A reply has no rows. The message gives the reply's note.
    """
    from open_familyoffice.data.markets.fetchers import FetchSkipped

    replies = []
    for name, query in (
        (
            "Time Series (Daily)",
            {"function": "TIME_SERIES_DAILY_ADJUSTED", "symbol": symbol, "outputsize": "full"},
        ),
        ("data", {"function": "TREASURY_YIELD", "interval": "daily", "maturity": "3month"}),
    ):
        reply = ask(query)
        if not reply.get(name):
            raise FetchSkipped(f"no {query['function']}: {web.note(reply)}")
        replies.append(reply[name])
    return underlying.parse(*replies)


def fetch(  # long-function: validates key, builds dates, and loops over historical chains
    symbol: str,
    horizon: str,
    last: str | None,
    *,
    get: Get | None = None,
    dates: Iterable[date] | None = None,
    today: date | None = None,
) -> list[Bar]:
    """Pull historical options-surface bars for one symbol from Alpha Vantage (#3798).

    Args:
        symbol: Equity or ETF ticker symbol, such as ``"KOD"``.
        horizon: ``"weekly"`` pulls Fridays; other horizons pull weekdays.
        last: ISO timestamp of the newest bar already stored, or None on a first pull.
        get: Optional HTTP reader for tests.
        dates: Optional explicit quote dates to pull instead of generating from ``last``.
        today: Optional reference date for tests; defaults to yesterday UTC.

    Returns:
        The summarized option-surface bars in ascending time order.

    Raises:
        FetchSkipped: ``ALPHA_VANTAGE_API_KEY`` is unset, or the pull stopped before its last
            day. It stops at a rate limit or an error message, at a failed request, and after
            :data:`MAX_CHAINS` chains when it generates the dates. The exception holds the
            bars read before that, and the next pull goes on after them.

    A request that fails before any bar is read raises its own error. The pull stops before a
    day that is newer than the stock's last close, so that the next pull reads that day again.
    """
    from open_familyoffice.data.markets.fetchers import ALPHA_VANTAGE_URL, PARTIAL, FetchSkipped

    key = os.environ.get("ALPHA_VANTAGE_API_KEY")
    if not key:
        raise FetchSkipped("no key: set ALPHA_VANTAGE_API_KEY")

    end = today if today is not None else datetime.now(UTC).date() - timedelta(days=1)
    if dates is not None:
        target = sorted(dates)
    else:
        start = (
            datetime.fromisoformat(last).date() + timedelta(days=1)
            if last is not None
            else DEFAULT_START
        )
        target = pull_dates(start, end, horizon)
    if not target:
        return []

    read = get or _default_get

    def ask(query: dict[str, str]) -> dict[str, Any]:
        """Send one query with the key, and parse the reply.

        Args:
            query: The query's fields, without the key.

        Returns:
            The parsed reply.
        """
        url = f"{ALPHA_VANTAGE_URL}?{urllib.parse.urlencode(query | {'apikey': key})}"
        reply: dict[str, Any] = json.loads(read(url))
        return reply

    stock = _underlying(ask, symbol)
    bars: list[Bar] = []
    asked = 0

    # Pull one quote day per request, and keep what was read when the pull stops part way.
    progress = Progress(f"options days for {symbol}", len(target))
    for day in target:
        progress.step()
        if day > max(stock.closes):
            break
        if day not in stock.closes:  # the market was closed
            continue
        # With no bar yet, the next pull would start at the same day, so this one goes on.
        if dates is None and asked >= MAX_CHAINS and bars:
            raise FetchSkipped(f"{PARTIAL}read {asked} chains, up to {day.isoformat()}", bars)
        asked += 1
        query = {"function": "HISTORICAL_OPTIONS", "symbol": symbol, "date": day.isoformat()}
        try:
            reply = ask(query)
        except OSError as error:
            if not bars:
                raise
            raise FetchSkipped(f"{PARTIAL}{type(error).__name__}: {error}", bars) from error
        contracts = reply.get("data")
        if not isinstance(contracts, list):
            why = f"no chain: {web.note(reply)}"
            raise FetchSkipped(f"{PARTIAL}{why}" if bars else why, bars)
        summary = summarize(contracts, day, stock)
        if summary is not None:
            midnight = datetime.combine(day, datetime.min.time(), NEW_YORK)
            bars.append(Bar(midnight.astimezone(UTC).isoformat(), summary))
    return bars
