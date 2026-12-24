"""The boards of the paper on coherent prediction-market boards, from the local cache (#3785).

A board is a dict with the event, its family, the decision time and one entry a contract in
``strikes``, ``bids``, ``asks``, ``mids`` and ``paid``. Contracts are in rising strike order, and
contract ``k`` pays when the event's number is above its strike. ``anchor`` holds the outside
chance of each contract, or None. Two fields come from after the decision time: ``paid``, and
the quotes one hour later in ``next``. Only the trading test reads ``next``.
"""

from __future__ import annotations

import json
import math
import re
from bisect import bisect_right
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from statistics import NormalDist
from typing import Any
from urllib.parse import quote

import coherent_ladders_measures as cm
import numpy as np

from open_familyoffice.data.macro.release_forecasts import FAMILIES, event_cutoff
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_gap import ERROR, chance
from open_familyoffice.strategies.kalshi.kalshi_cpi_nowcast_momentum import nowcast
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import quarter_of, threshold

LEADS = (0, 1, 3, 7, 14, 28)  # days before the cutoff at which a macro ladder is scored
BTC_LEADS = (1, 3, 7, 14, 21)  # days before the end of the month
SCAN = 28  # days before the cutoff that the trading test and the scan for arbitrage read
FEWEST = 3  # the least contracts in a board
FEWEST_ERRORS = 4  # the least past quarters in GDPNow's error
HOURS = 720  # the hourly returns in Bitcoin's volatility
DAY = 86_400
Quotes = tuple[list[int], list[tuple[float | None, float | None]]]


def prices(candle: Mapping[str, Any], side: str) -> float | None:
    """The last price of one side of a candle, whose field name differs by tier.

    Args:
        candle: The candle.
        side: ``yes_bid`` or ``yes_ask``.
    """
    found = candle.get(side) or {}
    value = found.get("close_dollars", found.get("close"))
    return None if value is None else float(value)


def quotes(candles: Sequence[Mapping[str, Any]]) -> Quotes:
    """The end of each hour with a candle, and the bid and the ask then.

    Args:
        candles: A contract's candles.
    """
    rows = sorted((int(c["end_period_ts"]), prices(c, "yes_bid"), prices(c, "yes_ask"))
                  for c in candles)  # fmt: skip
    return [r[0] for r in rows], [r[1:] for r in rows]


def quote_at(found: Quotes, at: float) -> tuple[float | None, float | None]:
    """The quote standing at a time: that of the last candle which ended by then.

    Args:
        found: The contract's quotes.
        at: The time, as a UNIX time.
    """
    k = bisect_right(found[0], at)
    return found[1][k - 1] if k else (None, None)


def quote_age(found: Quotes, at: float) -> float:
    """The seconds since the end of the candle that a quote at a time comes from.

    Args:
        found: The contract's quotes, with one or more by ``at``.
        at: The time, as a UNIX time.
    """
    return at - found[0][bisect_right(found[0], at) - 1]


def ladders(cache: Path) -> list[dict[str, Any]]:  # pragma: no cover (local cache)
    """Every settled macro event, with its contracts by rising strike and its cutoff.

    Args:
        cache: The folder with ``markets.json`` and ``candles``.
    """
    records = json.loads((cache / "markets.json").read_text())
    out = []
    for family, (series, hour, minute, _) in FAMILIES.items():
        groups: dict[str, list[dict]] = {}
        for m in records[series]:
            if m.get("result") in ("yes", "no") and threshold(m["ticker"]) is not None:
                groups.setdefault(m["event_ticker"], []).append(m)
        for event, legs in groups.items():
            if len(legs) < FEWEST:
                continue
            legs.sort(key=lambda m: threshold(m["ticker"]))
            files = (cache / "candles" / f"{quote(m['ticker'], safe='')}.json" for m in legs)
            out.append({
                "family": family, "event": event,
                "end": event_cutoff(legs, hour, minute).timestamp(),
                "closes": max(datetime.fromisoformat(m["close_time"]) for m in legs),
                "tickers": [m["ticker"] for m in legs],
                "strikes": [threshold(m["ticker"]) for m in legs],
                "paid": [int(m["result"] == "yes") for m in legs],
                "actual": actual(legs),
                "quotes": [quotes(json.loads(f.read_text())) for f in files],
            })  # fmt: skip
    return sorted(out, key=lambda e: e["end"])


def actual(legs: Sequence[Mapping[str, Any]]) -> float | None:
    """The number that an event settled on, or None when its records don't give one.

    Args:
        legs: The records of the event's markets.
    """
    said = {str(m.get("expiration_value") or "").strip().rstrip("%") for m in legs}
    try:
        return float(said.pop()) if len(said) == 1 else None
    except ValueError:
        return None


def board(event: Mapping[str, Any], at: float) -> dict[str, Any] | None:
    """An event's board at a time, or None with fewer than :data:`FEWEST` usable quotes.

    Args:
        event: One of :func:`ladders`.
        at: The time, as a UNIX time.
    """
    now = [quote_at(q, at) for q in event["quotes"]]
    keep = [i for i, (b, a) in enumerate(now) if cm.usable(b, a)]
    if len(keep) < FEWEST:
        return None
    bids, asks = ([now[i][k] for i in keep] for k in (0, 1))
    return {
        "family": event["family"], "event": event["event"], "end": event["end"], "at": at,
        "strikes": [event["strikes"][i] for i in keep],
        "paid": [event["paid"][i] for i in keep],
        "bids": bids, "asks": asks, "keep": keep,
        "mids": [(b + a) / 2 for b, a in zip(bids, asks, strict=True)],
        "ages": [quote_age(event["quotes"][i], at) for i in keep],
        "next": [quote_at(event["quotes"][i], at + 3600) for i in keep],
    }  # fmt: skip


def cpi_anchor(event: Mapping[str, Any], got: Mapping[str, Any],
               bars: Sequence[Bar]) -> list[float] | None:  # fmt: skip
    """The Cleveland Fed's nowcast as a chance for each strike of a CPI board.

    Args:
        event: The event.
        got: Its board.
        bars: The nowcast's bars, in time order.
    """
    month = reference_month(event["tickers"][0])
    found = nowcast(bars, month, datetime.fromtimestamp(got["at"], UTC)) if month else None
    return None if found is None else [chance(found, k, ERROR) for k in got["strikes"]]


def gdpnow(rows: Sequence[Mapping[str, Any]], quarter: str, at: float) -> float | None:
    """GDPNow's newest nowcast of a quarter that was known at a time.

    Args:
        rows: The stored rows of the nowcast, each with ``known``.
        quarter: The quarter's first day.
        at: The time, as a UNIX time.
    """
    mine = [r["values"] for r in rows
            if r["time"][:10] == quarter and r["values"]["known"] <= at]  # fmt: skip
    return max(mine, key=lambda v: v["known"])["value"] if mine else None


def gdp_anchor(event: Mapping[str, Any], got: Mapping[str, Any], lead: float,
               events: Sequence[Mapping[str, Any]], rows: Sequence[Mapping[str, Any]]
               ) -> list[float] | None:  # fmt: skip
    """GDPNow as a chance for each strike, with its error on the quarters settled before.

    Args:
        event: The event.
        got: Its board.
        lead: The days before the cutoff.
        events: Every GDP event.
        rows: The stored rows of the nowcast.
    """
    centre = gdpnow(rows, quarter_of(event["closes"]), got["at"])
    misses = []
    for e in events:
        if e["end"] + DAY < got["at"] and e["actual"] is not None:
            then = gdpnow(rows, quarter_of(e["closes"]), e["end"] - lead * DAY)
            if then is not None:
                misses.append(e["actual"] - then)
    if centre is None or len(misses) < FEWEST_ERRORS:
        return None
    normal = NormalDist(centre, math.sqrt(sum(m * m for m in misses) / len(misses)))
    return [1 - normal.cdf(k) for k in got["strikes"]]


# ---- Polymarket's monthly Bitcoin ladders


def strike_of(item: str) -> tuple[str, float] | None:
    """The direction and the strike of a Bitcoin market, from a title such as "↑ 150,000".

    Args:
        item: The title.
    """
    found = re.fullmatch(r"([↑↓])\s*\$?([\d,]+)", item.strip())
    if not found:
        return None
    return ("up" if found[1] == "↑" else "down"), float(found[2].replace(",", ""))


def trades(path: Path) -> tuple[list[float], list[float]]:
    """The time and the yes price of each trade of a Polymarket market.

    Args:
        path: The market's stored file.
    """
    out = []
    with path.open(encoding="utf-8") as lines:
        for line in lines:
            row = json.loads(line)
            v = row["values"]
            if "price" in v:
                p = v["price"] if v["outcome"] == 0 else 1 - v["price"]
                out.append((datetime.fromisoformat(row["time"]).timestamp(), p))
    out.sort()
    return [t for t, _ in out], [p for _, p in out]


def btc_state(hours: Mapping[str, np.ndarray], start: float, at: float, end: float
              ) -> tuple[float, float, float, float]:  # fmt: skip
    """Bitcoin's price, its volatility to the end, and its range since the start.

    Args:
        hours: Hourly bars: ``t`` (the start of each hour), ``close``, ``high`` and ``low``.
        start: The start of the month's event.
        at: The decision time.
        end: The end of the month's event.

    Returns:
        The last close, the standard deviation of the log price at the end, and the highest
        and the lowest price since the start.
    """
    known = hours["t"] + 3600 <= at
    closes = hours["close"][known][-HOURS - 1 :]
    scale = float(np.sqrt(np.mean(np.diff(np.log(closes)) ** 2) * (end - at) / 3600))
    since = known & (hours["t"] >= start)
    return (float(closes[-1]), scale, float(hours["high"][since].max()),
            float(hours["low"][since].min()))  # fmt: skip


def btc_board(event: str, way: str, markets: Sequence[Mapping[str, Any]], at: float, end: float,
              state: tuple[float, float, float, float]) -> dict[str, Any] | None:  # fmt: skip
    """One side of a month's Bitcoin ladder at a time, or None with too few fresh prices.

    A strike that Bitcoin has touched since the start is left out, because its result is known.
    The strikes of the "dip" side change sign, so that the chance falls as the strike rises.

    Args:
        event: The event's name.
        way: ``up`` or ``down``.
        markets: The side's markets, each with ``strike``, ``open``, ``paid`` and ``trades``.
        at: The decision time.
        end: The end of the event.
        state: What :func:`btc_state` gives.
    """
    spot, scale, high, low = state
    rows = []
    for m in markets:
        k = bisect_right(m["trades"][0], at)
        touched = m["strike"] <= high if way == "up" else m["strike"] >= low
        if touched or not k or at - m["trades"][0][k - 1] > DAY:
            continue
        rows.append((m["strike"] if way == "up" else -m["strike"], m["trades"][1][k - 1],
                     m["paid"], cm.touch(m["strike"], spot, scale)))  # fmt: skip
    if len(rows) < FEWEST:
        return None
    rows.sort()
    strikes, mids, paid, anchor = (list(x) for x in zip(*rows, strict=True))
    return {"family": "btc", "event": event, "end": end, "at": at, "strikes": strikes,
            "mids": mids, "paid": paid, "anchor": anchor}  # fmt: skip
