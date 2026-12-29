"""Kalshi's ask and the size on offer, when the paper trade decides on a match (#3725).

The history of Kalshi's match contracts has no size (:mod:`kalshi_matches`, #3719). So it can't
say whether a trader could have bought. This module records it as the paper trade runs. For each
match that a live betting strategy decides on, it reads Kalshi's order books just after:

- **When.** :func:`pull` runs in the tick after the live units have acted, so it can't stop or
  lose a decision. It tries a match again in later ticks for :data:`RETRY`. A row has the time
  of the decision and the time of the read.
- **The match.** The odds table has The Odds API's team names. :func:`club` finds the club that
  a name means among the clubs with an open contract in the division. :func:`find` needs both
  clubs, the tie, and an event within a day of the kick-off.
- **The book.** Kalshi gives the bids on each side. A bid on "no" at 40 cents is an offer of
  "yes" at 60 cents, so :func:`side` turns the no bids into asks.
- **The table.** ``kalshi_books/<division>.jsonl`` has one row for each decided match. A match
  with no event on Kalshi has a row with the reason, and no books.
- **The numbers.** :func:`compare` sets each bet beside Kalshi's price for the same side.
  :func:`numbers` gives the means for the paper part of the strategy's page.

It places no order, and Kalshi's market data needs no key.
"""

from __future__ import annotations

import json
import math
import re
import statistics
import unicodedata
import urllib.parse
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.data import football_teams, kalshi_matches, odds_api
from open_familyoffice.data.kalshi_matches import NEAR, SERIES, TEAMS, TIE
from open_familyoffice.data.markets import kalshi
from open_familyoffice.data.markets.web import redact
from open_familyoffice.fees.rules import kalshi as kalshi_fee
from open_familyoffice.paper_trading.closing import placed
from open_familyoffice.store.store import Store, series_key
from open_familyoffice.units import LIVE, Registry, Source

FOLDER = "kalshi_books"  # the store's folder of each division's rows
KIND = "strategies"  # the ledger kind of a betting strategy
RETRY = timedelta(hours=3)  # how long after its decision a match's books are still read
LEVELS = 20  # the most ask levels that a row keeps for one contract
BATCH = 33  # the matches of one request: Kalshi gives at most 100 books, and a match has 3
STAKE = 1_000.0  # the order in USD that the numbers test, as #3719 did
taker_fee = partial(kalshi_fee, maker=False)  # an order at the ask is a taker's
NO_EVENT = "no open event"
# The Odds API's name of each club whose name shares no words with Kalshi's, or shares them with
# another club too. Such a name fits only by its football-data name (football_teams).
ALIASES = frozenset(
    ("Athletic Bilbao", "Atlético Madrid", "Borussia Monchengladbach", "Inter Milan")
)


def words(name: str) -> frozenset[str]:
    """The words of a club's name, in lower case and without accents.

    Args:
        name: The name.

    Returns:
        The words.
    """
    letters = unicodedata.normalize("NFKD", name)  # each accent becomes its own character
    plain = "".join(c for c in letters if not unicodedata.combining(c))
    return frozenset(re.findall(r"[a-z0-9]+", plain.lower()))


def club(name: str, known: Iterable[str]) -> str | None:
    """football-data's name of the club that a name of The Odds API means.

    Args:
        name: The Odds API's name.
        known: Kalshi's names of the division's clubs. Kalshi can have two names of one club.

    Returns:
        The club that has the same football-data name. With none, the one club with a name, at
        Kalshi or football-data, whose words are all in ``name`` or have all of ``name``'s. None
        when no club or several clubs fit. A name in :data:`ALIASES` fits only by its
        football-data name.
    """
    ours = football_teams.ODDS_API_TEAMS.get(name) or TEAMS.get(name, name)
    clubs = {k: TEAMS.get(k, k) for k in known}
    if ours in clubs.values():
        return ours
    if name in ALIASES:
        return None
    mine = words(name)
    # One name's words are all in the other's when they share as many as the shorter name has.
    fits = {
        both[1]
        for both in clubs.items()
        if any(len(words(n) & mine) == min(len(words(n)), len(mine)) for n in both)
    }
    return fits.pop() if len(fits) == 1 else None


def _name(record: Mapping[str, Any]) -> str:
    """Kalshi's name of the club of a contract, or :data:`kalshi_matches.TIE`.

    Args:
        record: The market's record.

    Returns:
        The name.
    """
    return str(record["yes_sub_title"]).removesuffix(" wins")


def find(row: Mapping[str, Any], records: Iterable[Mapping[str, Any]]) -> dict[str, str] | None:
    """The contract on each outcome of a match.

    Args:
        row: The match's row of the odds table, with its teams and its kick-off.
        records: The records of the division's open markets.

    Returns:
        The contract's ticker by ``H``, ``D`` and ``A``, or None when not exactly one event fits.
    """
    records = list(records)
    known = {_name(r) for r in records} - {TIE}
    home, away = club(row["home"], known), club(row["away"], known)
    events: dict[str, dict[str | None, str]] = {}  # no event has the club None
    for record in records:
        name = _name(record)
        events.setdefault(record["event_ticker"], {})[TEAMS.get(name, name)] = record["ticker"]
    day = datetime.fromisoformat(row["kickoff"]).astimezone(UTC).date()
    near = [legs for event, legs in events.items() if legs.keys() == {home, away, TIE}
            and abs(kalshi_matches.event_day(event) - day) <= NEAR]  # fmt: skip
    if len(near) != 1:
        return None
    return {"H": near[0][home], "D": near[0][TIE], "A": near[0][away]}


def levels(found: Iterable[Sequence[str]] | None, ask: bool = False) -> list[list[float]]:
    """The levels of one side of an order book that someone can trade.

    Args:
        found: The bids as ``[price, contracts]``, or None for an empty side.
        ask: Whether to give the asks on the other side, each at one less the bid's price.

    Returns:
        Each level's price and contracts. A level is left out when its price is not between 0
        and 1, or its size is not a finite number above 0.
    """
    pairs = [(float(price), float(size)) for price, size in found or []]
    priced = [[round(1.0 - price, 4) if ask else price, size] for price, size in pairs]
    return [[price, size] for price, size in priced if 0 < price < 1 and 0 < size < math.inf]


def side(ticker: str, book: Mapping[str, Any]) -> dict[str, Any]:
    """The offers of one contract, from its order book.

    Args:
        ticker: The contract's ticker.
        book: The book, with the bids on each side as ``[price, contracts]``.

    Returns:
        ``ticker``, the best ``bid`` and ``ask``, the ``size`` at the best ask in contracts, and
        ``asks``, the best :data:`LEVELS` asks as ``[price, contracts]``, best first. With
        nothing on offer, ``ask`` is None and ``size`` is 0. With no bid, ``bid`` is None.
    """
    bids = [price for price, _ in levels(book.get("yes_dollars"))]
    asks = sorted(levels(book.get("no_dollars"), ask=True))
    best, size = asks[0] if asks else (None, 0.0)
    return {"ticker": ticker, "bid": max(bids, default=None), "ask": best, "size": size,
            "asks": asks[:LEVELS]}  # fmt: skip


def raw_books(tickers: Sequence[str], read: kalshi.Get) -> dict[str, dict[str, Any]]:
    """The order books of some contracts as Kalshi gives them, in one request.

    Args:
        tickers: The contracts' tickers, at most 100.
        read: Reads a URL as JSON.

    Returns:
        Each contract's bids on each side, by its ticker. A contract whose book the reply lacks
        has none.
    """
    query = urllib.parse.urlencode([("tickers", t) for t in tickers])
    found = read(f"{kalshi.URL}/markets/orderbooks?{query}")["orderbooks"]
    return {b["ticker"]: b["orderbook_fp"] for b in found if "orderbook_fp" in b}


def books(tickers: Sequence[str], read: kalshi.Get) -> dict[str, dict[str, Any]]:
    """The order books of some contracts, in one request.

    Args:
        tickers: The contracts' tickers, at most 100.
        read: Reads a URL as JSON.

    Returns:
        Each contract's :func:`side`, by its ticker.
    """
    return {t: side(t, book) for t, book in raw_books(tickers, read).items()}


def _file(root: Path, division: str) -> Path:
    """The file of a division's rows, under a store's root.

    Args:
        root: The store's root.
        division: The division's code, a key of :data:`kalshi_matches.SERIES`.

    Returns:
        The path.
    """
    return root / FOLDER / f"{division}.jsonl"


def read_rows(root: Path, division: str) -> list[dict[str, Any]]:
    """A division's rows.

    Args:
        root: The store's root.
        division: The division's code.

    Returns:
        The rows, in the order they were kept, or none when there is no file.
    """
    path = _file(root, division)
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")  # pragma: no mutate (ASCII JSON)
    return [json.loads(line) for line in text.splitlines()]


def save(root: Path, division: str, rows: Iterable[Mapping[str, Any]]) -> None:
    """Keep some rows after a division's earlier ones.

    Args:
        root: The store's root.
        division: The division's code.
        rows: The rows.
    """
    path = _file(root, division)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:  # pragma: no mutate (ASCII JSON)
        f.writelines(json.dumps(row, sort_keys=True) + "\n" for row in rows)


def pending(registry: Registry, store: Store, now: datetime) -> dict[str, list[dict[str, Any]]]:
    """The decided matches whose books must be read now.

    Args:
        registry: The registry.
        store: The store.
        now: The tick's time.

    Returns:
        Each division's matches: the row of the odds table that the decision read, with the time
        of the decision as ``decided``. A match is there when a live betting strategy decided on
        it at most :data:`RETRY` ago, it hasn't kicked off, and it has no row yet. Two
        strategies that decide on one match share its row.
    """
    decided: dict[str, str] = {}
    divisions: dict[str, None] = {}  # in the registry's order
    for s in registry.strategies.values():
        if s.status != LIVE or not betting.is_betting(registry, s):
            continue
        recent = [line for line in store.ledger(KIND, s.id)
                  if now - datetime.fromisoformat(line["at"]) <= RETRY]  # fmt: skip
        new = {event: line["at"] for line in recent for event in line["decided"]}
        if new:
            decided = {**new, **decided}
            divisions |= dict.fromkeys(registry.tickers[t].sources[0].symbol for t in s.tickers)
    found = {}
    for division in divisions:
        if division not in SERIES:
            continue
        done = {row["id"] for row in read_rows(store.root, division)}
        rows = [{**row, "decided": decided[row["id"]]}
                for row in odds_api.read(store.root, odds_api.ODDS, division)
                if decided.get(row["id"]) == row["pulled"] and row["id"] not in done
                and datetime.fromisoformat(row["kickoff"]) > now]  # fmt: skip
        if rows:
            found[division] = rows
    return found


def _utc() -> datetime:
    """The clock's time.

    Returns:
        Now, in UTC.
    """
    return datetime.now(UTC)


def record(division: str, matches: Sequence[Mapping[str, Any]], read: kalshi.Get,
           clock: Callable[[], datetime] = _utc) -> list[dict[str, Any]]:  # fmt: skip
    """Read the books of some matches of one division.

    Args:
        division: The division's code.
        matches: The matches (:func:`pending`).
        read: Reads a URL as JSON.
        clock: Gives the time of each read.

    Returns:
        One row for each match: ``id``, ``kickoff``, ``home``, ``away``, ``decided``, ``read``
        (the time that its books came), ``why`` and ``books``. ``books`` has the :func:`side` of
        each outcome, and ``why`` is None. With no event, ``books`` is empty, and ``why`` says so.
        A match has no row when Kalshi's reply lacks one of its books (#3846).
    """
    records = kalshi.series_markets(SERIES[division], read, only_open=True).values()
    joined = [(match, find(match, records)) for match in matches]
    rows = []
    for start in range(0, len(joined), BATCH):
        part = joined[start:start + BATCH]  # fmt: skip
        tickers = [t for _, legs in part if legs for t in legs.values()]
        found = books(tickers, read) if tickers else {}
        at = clock().isoformat()
        for match, legs in part:
            if legs and not found.keys() >= set(legs.values()):
                continue  # a later tick tries this match again
            rows.append({
                **{k: match[k] for k in ("id", "kickoff", "home", "away", "decided")},
                "read": at, "why": None if legs else NO_EVENT,
                "books": {o: found[t] for o, t in legs.items()} if legs else {},
            })  # fmt: skip
    return rows


def pull(registry: Registry, store: Store, now: datetime, read: kalshi.Get = kalshi.get,
         clock: Callable[[], datetime] = _utc) -> dict[str, str]:  # fmt: skip
    """Read and keep the books of each match that the paper trade has just decided on.

    Args:
        registry: The registry.
        store: The store, after the live units have acted.
        now: The tick's time.
        read: Reads a URL as JSON.
        clock: Gives the time of each read.

    Returns:
        The status of each division with a pending match, by its key (``store.series_key``): "ok",
        how many matches lack a book, or why the read failed. It is logged too. Later ticks try
        a failed division and a match with no row again. When the stored rows can't be read,
        one status stands for every division.
    """
    statuses = {}
    try:
        waiting = pending(registry, store, now)
    except Exception as error:  # noqa: BLE001 (one bad stored row mustn't stop the tick)
        every = Source(kalshi_matches.DATASET, "books")
        status = redact(f"error: {type(error).__name__}: {error}")[:300]
        store.log_pull(every, now, status)
        return {series_key(every): status}
    for division, matches in waiting.items():
        series = Source(kalshi_matches.DATASET, f"{division}/books")
        kept = 0
        try:
            rows = record(division, matches, read, clock)
            save(store.root, division, rows)
            kept, lost = len(rows), len(matches) - len(rows)
            status = f"no order book for {lost} of {len(matches)} matches" if lost else "ok"
        except Exception as error:  # noqa: BLE001 (one failed read mustn't stop the tick)
            status = redact(f"error: {type(error).__name__}: {error}")[:300]
        store.log_pull(series, now, status, kept)
        statuses[series_key(series)] = status
    return statuses


def fill(asks: Iterable[Sequence[float]], usd: float = STAKE) -> float | None:
    """The decimal odds of an order that takes the asks, best first, after Kalshi's fee.

    Args:
        asks: The ask levels as ``[price, contracts]``, best first.
        usd: What to spend on the contracts, before the fee.

    Returns:
        The contracts bought over the money spent with the fee. None when the levels don't have
        ``usd`` on offer.
    """
    left, bought, fees = usd, 0.0, 0.0
    for price, size in asks:
        count = min(size, left / price)
        bought += count
        fees += taker_fee(price, count)
        if size * price >= left:
            return bought / (usd + fees)
        left -= count * price
    return None


def compare(ledger: Iterable[Mapping[str, Any]],
            rows: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:  # fmt: skip
    """Each bet of a paper trade beside Kalshi's price for the same side.

    Args:
        ledger: The strategy's ledger's lines.
        rows: The rows of its divisions (:func:`read_rows`).

    Returns:
        For each bet whose match has a row: its ``event``, ``home``, ``away``, ``outcome``,
        ``bookmaker`` and ``odds``, the ``decided`` and ``read`` times, and ``why``. It also has
        ``ask``, and ``size`` in contracts. ``kalshi`` is the odds at the best ask after the fee
        (:func:`kalshi_matches.net_odds`). ``offered`` is the USD on offer at the best ask.
        ``filled`` is the odds of :data:`STAKE` (:func:`fill`). A value that Kalshi doesn't
        give is None.
    """
    by_event = {row["id"]: row for row in rows}
    out = []
    for bet in placed(ledger):
        if (row := by_event.get(bet["event"])) is None:
            continue
        book = row["books"].get(bet["outcome"]) or {}
        ask = book.get("ask")
        out.append({
            **{k: bet[k] for k in ("event", "home", "away", "outcome", "bookmaker", "odds")},
            **{k: row[k] for k in ("decided", "read", "why")},
            "ask": ask, "size": book.get("size"),
            "kalshi": None if ask is None else kalshi_matches.net_odds(ask),
            "offered": None if ask is None else ask * book["size"],
            "filled": fill(book.get("asks", [])),
        })  # fmt: skip
    return out


def numbers(ledger: Iterable[Mapping[str, Any]],
            rows: Iterable[Mapping[str, Any]]) -> list[tuple[str, str]]:  # fmt: skip
    """What a paper trade's bets would have cost on Kalshi, and whether the size was there.

    Args:
        ledger: The strategy's ledger's lines.
        rows: The rows of its divisions (:func:`read_rows`).

    Returns:
        Each number's label and text, for the paper part's table. There are none before a bet's
        match has a row.
    """
    found = compare(ledger, rows)
    if not found:
        return []
    priced = [f for f in found if f["kalshi"] is not None]
    out = [("Bets with an offer on Kalshi at the decision", f"{len(priced)} of {len(found)}")]
    if priced:
        ours = statistics.fmean(f["odds"] for f in priced)
        theirs = statistics.fmean(f["kalshi"] for f in priced)
        better = sum(f["kalshi"] > f["odds"] for f in priced)
        enough = sum(f["offered"] >= STAKE for f in priced)
        filled = sum(f["filled"] is not None for f in priced)
        out += [("Mean odds of these bets, at the bookmaker and on Kalshi after its fee",
                 f"{ours:.2f} and {theirs:.2f} (Kalshi better on {better})"),
                (f"Bets with USD {STAKE:,.0f} on offer on Kalshi",
                 f"{enough} at the best ask, {filled} over the {LEVELS} best asks")]  # fmt: skip
    return out
