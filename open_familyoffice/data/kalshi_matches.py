"""Kalshi's quotes on football matches, joined to football-data's match rows (#3719).

Kalshi lists one event for each match, with three contracts: the home team, the away team and
the tie. Each pays one dollar when its outcome happens after 90 minutes and stoppage time.
:data:`SERIES` has the series of each division. :func:`join` finds the football-data row of each
event. :func:`quote` gives a contract's bid, ask and contracts traded at a time. :func:`row_of`
takes it at the decision and at kick-off. :func:`save` keeps the quotes in their own table.
:func:`with_prices` puts them in the match rows as the odds of one more bookmaker, :data:`BOOK`.

**The prices.** Kalshi's hourly candles give the best bid and ask at the end of each hour. Settled
markets keep theirs. The candles don't give the size on offer. :func:`net_odds` turns an ask into
the decimal odds that a taker gets after Kalshi's fee.

**The time.** football-data takes its pre-closing odds on Friday afternoon for a weekend match. For
a midweek match, it takes them on Tuesday afternoon. It doesn't give the minute. :func:`decision`
is 17:00 in London on that day, or an hour before kick-off when that is earlier. A quote is the
last candle that ended by then.

**The kick-off** comes from football-data. A market closes when its match ends, so ``close_time``
depends on the match, and nothing here reads it (#3643).

**What is refused.** :func:`join` refuses an event, with its reason, in three cases. Its teams and
date fit no match row, it didn't settle at zero or one dollar, or it doesn't have three contracts.
An unknown team name raises ``ValueError``, so that a new club is added to :data:`TEAMS`.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.data.markets import football
from open_familyoffice.data.markets.kalshi import TIERS, URL, Get
from open_familyoffice.fees.rules import kalshi as kalshi_fee

DATASET = "kalshi-matches"  # the dataset's registry id
BOOK = "KALSHI"  # the bookmaker code of Kalshi's net odds in a match row
FOLDER = "kalshi_matches"  # the store's folder of each division's quotes
# The series of each division's matches.
SERIES = {
    "E0": "KXEPLGAME", "E1": "KXEFLCHAMPIONSHIPGAME", "E2": "KXEFLL1GAME", "E3": "KXEFLL2GAME",
    "D1": "KXBUNDESLIGAGAME", "D2": "KXBUNDESLIGA2GAME", "I1": "KXSERIEAGAME",
    "I2": "KXSERIEBGAME", "SP1": "KXLALIGAGAME", "SP2": "KXLALIGA2GAME", "F2": "KXLIGUE2GAME",
    "G1": "KXSLGREECEGAME",
}  # fmt: skip
TIE = "Tie"  # the team name of the contract on the draw
HOUR = timedelta(hours=1)
COLLECTED = time(17)  # the London time of the decision on the day football-data takes its odds
# How many days before a match football-data takes its odds, by the match's weekday from Monday.
DAYS_BEFORE = (3, 0, 1, 2, 0, 1, 2)
NEAR = timedelta(days=1)  # how far a match's date may be from its event's date
CONTRACTS = 10_000  # the order for net_odds: its fee's rounding to the cent doesn't matter
EVENT_DAY = re.compile(r"-(\d{2}[A-Z]{3}\d{2})")  # an event ticker's date, such as 25AUG22
# Kalshi's name of each club, and football-data's, where they differ.
TEAMS = {
    "1. FC Cologne": "FC Koln", "FC Köln": "FC Koln", "AEK Athens": "AEK",
    "Aris Thessaloniki": "Aris", "Atletico": "Ath Madrid", "Atromitos Athinon": "Atromitos",
    "Bilbao": "Ath Bilbao", "Birmingham City": "Birmingham", "Blackburn Rovers": "Blackburn",
    "Bremen": "Werder Bremen", "Bristol Rovers": "Bristol Rvs", "Celta Fortuna": "Celta B",
    "Celta Vigo": "Celta", "Charlton Athletic": "Charlton", "Clermont Foot": "Clermont",
    "Coventry City": "Coventry", "Crawley": "Crawley Town",
    "Deportivo De La Coruna": "La Coruna", "Derby County": "Derby",
    "Dusseldorf": "Fortuna Dusseldorf", "Entella": "Virtus Entella", "Espanyol": "Espanol",
    "Fleetwood": "Fleetwood Town", "Frankfurt": "Ein Frankfurt", "Gijon": "Sp Gijon",
    "Hellas Verona": "Verona", "Hull City": "Hull", "Ipswich Town": "Ipswich",
    "Kiel": "Holstein Kiel", "L.R. Vicenza": "Vicenza", "Larissa": "Larisa",
    "Leeds United": "Leeds", "Leicester City": "Leicester", "Leipzig": "RB Leipzig",
    "Levadiakos": "Levadeiakos", "Levante UD": "Levante", "M´gladbach": "M'gladbach",
    "Man Utd": "Man United", "Manchester City": "Man City", "Manchester United": "Man United",
    "Middlesbrough FC": "Middlesbrough", "Millwall FC": "Millwall",
    "Milton Keynes": "Milton Keynes Dons", "Munster": "Preußen Münster",
    "Nancy-Lorraine": "Nancy", "Newport": "Newport County", "Norwich City": "Norwich",
    "Nottingham": "Nott'm Forest", "Nottingham Forest": "Nott'm Forest", "Notts": "Notts County",
    "Nuremberg": "Nurnberg", "Olympiacos": "Olympiakos", "Oxford United": "Oxford",
    "POT Iraklis": "Iraklis", "Panaitolikos": "Panetolikos", "Parma Calcio": "Parma",
    "Pau": "Pau FC", "Peterborough": "Peterboro", "Peterborough United": "Peterboro",
    "Portsmouth FC": "Portsmouth", "Preston North End": "Preston",
    "Queens Park Rangers": "QPR", "Real Betis": "Betis", "Real Sociedad": "Sociedad",
    "Real Sociedad B": "Sociedad B", "Saint-Etienne": "St Etienne", "Schalke": "Schalke 04",
    "Sheffield Wednesday": "Sheffield Weds", "Sochaux-Montbeliard": "Sochaux",
    "Southampton FC": "Southampton", "St. Pauli": "St Pauli", "Stabia": "Juve Stabia",
    "Stade Lavallois": "Laval", "Stoke City": "Stoke", "Sudtirol Bolzano": "Sudtirol",
    "Swansea City": "Swansea", "Volos": "Volos NFC", "Watford FC": "Watford",
    "West Bromwich": "West Brom", "West Bromwich Albion": "West Brom", "Wimbledon": "AFC Wimbledon",
    "Wolverhampton": "Wolves", "Wrexham AFC": "Wrexham",
}  # fmt: skip


@dataclass(frozen=True)
class Event:
    """One Kalshi event joined to its match.

    Attributes:
        ticker: The event's ticker.
        row: football-data's row of the match.
        markets: The record of the contract on each outcome, by ``H``, ``D`` and ``A``.
    """

    ticker: str
    row: Mapping[str, Any]
    markets: Mapping[str, Mapping[str, Any]]


def decision(kickoff: datetime) -> datetime:
    """When the rule decides on a match: about when football-data takes its pre-closing odds.

    Args:
        kickoff: The kick-off, with a time zone.

    Returns:
        17:00 in London on the Friday or the Tuesday that football-data takes the match's odds,
        or an hour before kick-off when that is earlier. It is in UTC.
    """
    local = kickoff.astimezone(football.UK)
    day = local.date() - timedelta(days=DAYS_BEFORE[local.weekday()])
    taken = datetime.combine(day, COLLECTED, football.UK).astimezone(UTC)
    return min(taken, kickoff.astimezone(UTC) - HOUR)


def event_day(ticker: str) -> date:
    """The date in an event's ticker, such as 22 August 2025 in ``KXBUNDESLIGAGAME-25AUG22BMURBL``.

    Args:
        ticker: The event's ticker.

    Returns:
        The date that the match was first planned for.

    Raises:
        ValueError: The ticker has no date.
    """
    if (found := EVENT_DAY.search(ticker)) is None:
        raise ValueError(f"event {ticker!r} has no date")
    return datetime.strptime(found[1].title(), "%y%b%d").date()


def team(record: Mapping[str, Any], known: Iterable[str]) -> str:
    """football-data's name of the club of a contract, or :data:`TIE`.

    Args:
        record: The market's record.
        known: The division's club names in football-data.

    Returns:
        The name.

    Raises:
        ValueError: The name is in neither :data:`TEAMS` nor ``known``.
    """
    name = str(record["yes_sub_title"]).removesuffix(" wins")
    name = TEAMS.get(name, name)
    if name != TIE and name not in known:
        raise ValueError(f"club {name!r} of {record['ticker']} is not in kalshi_matches.TEAMS")
    return name


def join(records: Iterable[Mapping[str, Any]],
         rows: Iterable[Mapping[str, Any]]) -> tuple[list[Event], dict[str, str]]:  # fmt: skip
    """Find the match row of each settled event of a division.

    Args:
        records: The records of the series' markets (:func:`kalshi.series_markets`).
        rows: The division's rows (:func:`football.read`).

    Returns:
        The joined events in ticker order, and why each other event was refused. An event whose
        contracts have not all settled is still open, so it is in neither.
    """
    rows = list(rows)
    known = {r[side] for r in rows for side in ("home", "away")}
    by_pair: dict[frozenset[str], list[Mapping[str, Any]]] = {}
    for row in rows:
        by_pair.setdefault(frozenset((row["home"], row["away"])), []).append(row)
    events: dict[str, list[Mapping[str, Any]]] = {}
    for record in records:
        events.setdefault(record["event_ticker"], []).append(record)
    joined, refused = [], {}
    for ticker, legs in sorted(events.items()):
        if not all(leg.get("settlement_ts") for leg in legs):
            continue
        sides = {team(leg, known): leg for leg in legs}
        if len(legs) != 3 or len(sides) != 3 or TIE not in sides:
            refused[ticker] = "not three contracts"
            continue
        if sorted(float(leg["settlement_value_dollars"]) for leg in legs) != [0.0, 0.0, 1.0]:
            refused[ticker] = "settled at a fair price"
            continue
        day = event_day(ticker)
        near = [r for r in by_pair.get(frozenset(sides.keys() - {TIE}), [])
                if abs(date.fromisoformat(r["date"]) - day) <= NEAR and r["kickoff"]]  # fmt: skip
        if len(near) != 1:
            refused[ticker] = "no match row"
            continue
        row = near[0]
        markets = {"H": sides[row["home"]], "D": sides[TIE], "A": sides[row["away"]]}
        joined.append(Event(ticker, row, markets))
    return joined, refused


def candles(record: Mapping[str, Any], end: datetime, read: Get) -> list[dict[str, Any]]:
    """A market's hourly candles from its open to ``end``, from the tier that has them.

    Args:
        record: The market's record.
        end: The end of the last candle to read.
        read: Reads a URL as JSON.

    Returns:
        The candles, in time order. There are none when neither tier has the market, or when it
        opened at or after ``end``: Kalshi listed a few matches just after their kick-off.
    """
    ticker = str(record["ticker"])
    series = ticker.split("-")[0]
    start = int(datetime.fromisoformat(record["open_time"]).timestamp())
    if start >= int(end.timestamp()):
        return []  # Kalshi answers 400 to a window that ends before it starts
    query = urllib.parse.urlencode(
        {"start_ts": start, "end_ts": int(end.timestamp()), "period_interval": 60})  # fmt: skip
    for prefix in TIERS:
        place = f"{prefix}/markets" if prefix else f"/series/{series}/markets"
        try:
            page = read(f"{URL}{place}/{urllib.parse.quote(ticker)}/candlesticks?{query}")
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            continue
        return list(page["candlesticks"])
    return []


def _close(candle: Mapping[str, Any], side: str) -> float | None:
    """The last price of one side of a candle's book. The two tiers name the field differently.

    Args:
        candle: The candle.
        side: ``yes_bid`` or ``yes_ask``.

    Returns:
        The price in dollars, or None when the candle has none.
    """
    prices = candle.get(side) or {}
    value = prices.get("close_dollars", prices.get("close"))
    return None if value is None else float(value)


def quote(found: Iterable[Mapping[str, Any]], at: datetime) -> dict[str, float] | None:
    """The bid, the ask and the contracts traded, as known at a time.

    Args:
        found: The market's candles, in time order.
        at: The time.

    Returns:
        ``bid`` and ``ask`` of the last candle that ended by ``at``, and ``traded``, the contracts
        traded from the open to then. None when no candle had ended, or when the last has no bid
        or no ask.
    """
    past = [c for c in found if c["end_period_ts"] <= at.timestamp()]
    if not past:
        return None
    bid, ask = _close(past[-1], "yes_bid"), _close(past[-1], "yes_ask")
    if bid is None or ask is None:
        return None
    traded = sum(float(c.get("volume_fp", c.get("volume")) or 0) for c in past)
    return {"bid": bid, "ask": ask, "traded": traded}


def row_of(event: Event, found: Mapping[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """The quotes row of one match.

    Args:
        event: The event and its match.
        found: The candles of each outcome's contract, by ``H``, ``D`` and ``A``.

    Returns:
        The match's key, its event, its kick-off, the decision time, and each outcome's
        :func:`quote` at the two times, by the stages of :mod:`football`. The closing stage is
        the kick-off.
    """
    kickoff = datetime.fromisoformat(event.row["kickoff"])
    times = {football.PRE: decision(kickoff), football.CLOSING: kickoff}
    return {
        **{k: event.row[k] for k in ("division", "season", "date", "home", "away", "kickoff")},
        "event": event.ticker, "decided": times[football.PRE].isoformat(),
        "quotes": {stage: {o: quote(found[o], at) for o in found} for stage, at in times.items()},
    }  # fmt: skip


def net_odds(ask: float) -> float | None:
    """The decimal odds that a taker gets at an ask, after Kalshi's fee.

    Args:
        ask: The yes ask in dollars.

    Returns:
        One dollar over the ask and the fee of one contract. None when the ask is no offer:
        Kalshi shows an empty side as zero or one dollar.
    """
    if not 0 < ask < 1:
        return None
    return 1.0 / (ask + kalshi_fee(ask, CONTRACTS, False) / CONTRACTS)


def _file(root: Path, division: str) -> Path:
    """The file of a division's quotes, under a store's root.

    Args:
        root: The store's root.
        division: The division's code, a key of :data:`SERIES`.

    Returns:
        The path.
    """
    return root / FOLDER / f"{division}.jsonl"


def has(root: Path, division: str) -> bool:
    """Whether a store has the quotes of a division.

    Args:
        root: The store's root.
        division: The division's code.

    Returns:
        True when the division's file exists.
    """
    return _file(root, division).is_file()


def save(root: Path, division: str, rows: Iterable[Mapping[str, Any]]) -> int:
    """Write a division's quotes. Each settled event has one final row, so this replaces the file.

    Args:
        root: The store's root.
        division: The division's code.
        rows: The rows (:func:`row_of`).

    Returns:
        How many rows were written.
    """
    path = _file(root, division)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r, sort_keys=True) + "\n" for r in rows]
    path.write_text("".join(lines), encoding="utf-8")  # pragma: no mutate (ASCII JSON)
    return len(lines)


def read(root: Path, division: str) -> list[dict[str, Any]]:
    """A division's quotes.

    Args:
        root: The store's root.
        division: The division's code.

    Returns:
        The rows, or none when the store has no quotes of the division.
    """
    if not has(root, division):
        return []
    text = _file(root, division).read_text(encoding="utf-8")  # pragma: no mutate (ASCII JSON)
    return [json.loads(line) for line in text.splitlines()]


def with_prices(rows: Iterable[Mapping[str, Any]],
                quotes: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:  # fmt: skip
    """Match rows with Kalshi's net odds added, as the odds of the bookmaker :data:`BOOK`.

    Args:
        rows: Match rows (:func:`football.read`).
        quotes: The division's quotes (:func:`read`).

    Returns:
        A copy of each row, in order. An outcome with no offer at a stage gets no price there.
    """
    by_match = {(q["date"], q["home"], q["away"]): q["quotes"] for q in quotes}
    out = []
    for row in rows:
        odds = dict(row["odds"])
        for stage, sides in by_match.get((row["date"], row["home"], row["away"]), {}).items():
            for outcome, found in sides.items():
                if found is not None and (price := net_odds(found["ask"])) is not None:
                    odds[f"{BOOK}.{stage}.{outcome}"] = price
        out.append({**row, "odds": odds})
    return out
