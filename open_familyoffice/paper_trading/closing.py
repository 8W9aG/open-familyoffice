"""The closing price of each bet in a betting strategy's paper trade (#3307).

The backtest measures a bet against the closing line in two ways. One is the bet's return at
the best closing price. The other is its closing line value (CLV), ``odds × shin − 1``. Here
``shin`` is Shin's probability of the side from the sharpest closing book
(``betting_checks.score_reports``). The paper trade measures the same from The Odds API's
quotes (:mod:`paper_trading.betting`):

- **The pull.** A division's odds are pulled once in the :data:`CLOSE_WITHIN` before the
  kick-off of an open bet (:func:`due`). This pull is skipped when a pull in that time was made
  already. One pull reads the whole league, so the bets of one kick-off time share it.
- **The record.** At the first tick at or after a bet's kick-off, the bet gets one record
  (:func:`close`). It comes from the event's newest quote pulled before kick-off. A kick-off
  comes from the event's newest quote, so a moved match closes at its new time.
- **A bet at the start.** A division such as ATP takes the closing price itself
  (:mod:`paper_trading.at_start`, #3982). Its bets have no closing pull, no record and no CLV.
- **The numbers.** :func:`numbers` gives the settled bets' return at the price taken and at the
  best closing price. It also gives their CLV, for the paper part of the strategy's page.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.betting.betting_checks import mean_estimate
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import football
from open_familyoffice.paper_trading import odds_schedule
from open_familyoffice.sports.matches import AT_START, TWO_WAY
from open_familyoffice.store.store import Store

CLOSE_WITHIN = timedelta(hours=1)  # the closing pull comes in this time before a kick-off


def unrecorded(ledger: Sequence[Mapping[str, Any]]) -> bool:
    """Whether a ledger has a result that no recorded period covers yet (#3942).

    A bet settles during a day, and the tick records that day's return after midnight.

    Args:
        ledger: The ledger's lines.

    Returns:
        True when the newest result is later than the end of the newest period.
    """
    results = [str(line["at"]) for line in ledger if line.get("settled")]
    ends = [str(end) for line in ledger for end, *_ in line["returns"]]
    return max(results, default="") > max(ends, default="")


def placed(ledger: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Every bet in a ledger, each with the time of its decision as ``placed``.

    Args:
        ledger: The ledger's lines.

    Returns:
        The bets, in order.
    """
    return [{**b, "placed": line["at"]} for line in ledger for b in line.get("bets", [])]


def results(ledger: Iterable[Mapping[str, Any]]) -> dict[str, tuple[str, str]]:
    """Each settled event's result and the time it was settled.

    Args:
        ledger: The ledger's lines.

    Returns:
        ``(result, at)`` by event id. The result is "H", "D" or "A".
    """
    return {e["event"]: (e["result"], line["at"]) for line in ledger
            for e in line.get("settled", [])}  # fmt: skip


def voided(ledger: Iterable[Mapping[str, Any]]) -> set[tuple[str, str]]:
    """The bets that a bookmaker voided, because their match ended early (#3982).

    Args:
        ledger: The ledger's lines.

    Returns:
        ``(event, bookmaker)`` for each. Only :func:`at_start.settle` records them.
    """
    return {(e["event"], book) for line in ledger for e in line.get("settled", [])
            for book in e.get("void", [])}  # fmt: skip


def _latest(store: Store, division: str) -> dict[str, dict[str, Any]]:
    """Each event's newest quote in a division's odds table.

    Args:
        store: The store.
        division: The division's code.

    Returns:
        The row of the newest pull that quotes each event, by event id.
    """
    return {row["id"]: row for row in odds_api.read(store.root, odds_api.ODDS, division)}


def _kickoff(bet: Mapping[str, Any], latest: Mapping[str, Mapping[str, Any]]) -> datetime:
    """A bet's kick-off, from its event's newest quote, so that a moved match counts.

    Args:
        bet: The bet.
        latest: Each event's newest quote (:func:`_latest`).

    Returns:
        The kick-off in the newest quote, or the bet's own when no quote has the event.
    """
    return datetime.fromisoformat(latest.get(bet["event"], bet)["kickoff"])


def due(store: Store, last: datetime | None, division: str,
        bets: Sequence[Mapping[str, Any]], now: datetime) -> bool:  # fmt: skip
    """Whether a division needs its closing pull now.

    Args:
        store: The store.
        last: When the division's odds were last pulled, or None.
        division: The division's code.
        bets: The division's open bets.
        now: The tick's time.

    Returns:
        True when a bet kicks off in the next :data:`CLOSE_WITHIN`, and the division's odds
        were last pulled before the start of that time.
    """
    latest = _latest(store, division)
    for bet in bets:
        kickoff = _kickoff(bet, latest)
        if now < kickoff <= now + CLOSE_WITHIN and (last is None or last < kickoff - CLOSE_WITHIN):
            return True
    return False


def odds_due(store: Store, last: datetime | None, division: str,
             events: Sequence[Mapping[str, Any]], bets: Sequence[Mapping[str, Any]],
             now: datetime) -> bool:  # fmt: skip
    """Whether a held division needs an odds pull, for a match to decide or a bet to close.

    Args:
        store: The store.
        last: When the division's odds were last pulled, or None.
        division: The division's code.
        events: Its upcoming matches.
        bets: Its open bets.
        now: The tick's time.

    Returns:
        True when :func:`odds_schedule.due` or :func:`due` says so.
    """
    done = odds_schedule.quoted(odds_api.read(store.root, odds_api.ODDS, division))
    return odds_schedule.due(events, done, last, now) or due(store, last, division, bets, now)


def unit_return(bet: Mapping[str, Any], result: str | None,
                void: Collection[tuple[str, str]] = ()) -> float:  # fmt: skip
    """The return on one unit of a settled bet, as :func:`betting.replay` settles it.

    Args:
        bet: The bet, with its side ("H", "D" or "A"), its price and its division. A bet with
            no division is in a three-way market.
        result: The match's result, "H", "D" or "A", or None before it is known.
        void: The bets that are void (:func:`voided`).

    Returns:
        :func:`betting.settle`'s return: ``odds − 1`` for a win, −1 for a loss, and a dead heat
        at half the stake in a two-way market (#3508). 0 for a void bet.
    """
    if void and (bet["event"], bet["bookmaker"]) in void:
        return 0.0
    side = betting.OUTCOMES.index(bet["outcome"])
    found = betting.OUTCOMES.index(result) if result is not None else None
    return betting.settle(side, found, bet["odds"], bet.get("division") in TWO_WAY)


def record(bet: Mapping[str, Any], row: Mapping[str, Any] | None) -> dict[str, Any]:
    """A bet's closing record, from its event's last quote before kick-off.

    Args:
        bet: The bet.
        row: The event's newest row in the odds table pulled before its kick-off, or None.

    Returns:
        ``{"event", "outcome", "bookmaker", "odds", "quoted", "shin"}``. ``odds`` is the best
        price of the bet's side over the bookmakers of :data:`odds_api.BOOKS`, and
        ``bookmaker`` is football-data's code of the bookmaker that gives it. ``quoted`` is the
        time of the pull. ``shin`` is Shin's probability of the side from the first closing
        book of ``betting.CLOSING_BOOKS`` that has a price. A value is None when the quote
        doesn't give it.
    """
    record: dict[str, Any] = {"event": bet["event"], "outcome": bet["outcome"],
                              "bookmaker": None, "odds": None, "quoted": None,
                              "shin": None}  # fmt: skip
    if row is None:
        return record
    side, outcome = betting.OUTCOMES.index(bet["outcome"]), bet["outcome"]
    # Each bookmaker's prices by outcome. A two-way quote has no draw price (None), so its
    # draw has no key (#3508). A bookmaker with no price on the bet's side is left out.
    # Each quote holds three prices, so zip's strict flag can't change the result.
    quoted = {odds_api.BOOKS[key]: dict(zip(betting.OUTCOMES, three))  # noqa: B905
              for key, three in row["books"].items() if key in odds_api.BOOKS}  # fmt: skip
    prices = {code: {o: float(p) for o, p in found.items() if p is not None}
              for code, found in quoted.items()}  # fmt: skip
    prices = {code: found for code, found in prices.items()
              if outcome in found and all(p > 1.0 for p in found.values())}  # fmt: skip
    record["quoted"] = row["pulled"]
    if prices:
        book = max(prices, key=lambda code: prices[code][outcome])
        record["bookmaker"], record["odds"] = book, prices[book][outcome]
    keyed = {f"{code}.{football.CLOSING}.{o}": price
             for code, found in prices.items() for o, price in found.items()}  # fmt: skip
    kickoff = datetime.fromisoformat(row["kickoff"])
    # Shin's probabilities read only the odds. The match's other fields are there for a reader,
    # so a mutant of them is equivalent. A mutant of the odds fails the tests of the Shin value.
    match = betting.Match(bet["division"], "", kickoff.date(),  # pragma: no mutate
                          bet["home"], bet["away"], None, None, keyed)  # fmt: skip
    probs = betting._closing_probs(match)  # noqa: SLF001 (the backtest's closing line)
    if probs is not None:
        record["shin"] = probs[side]
    return record


def close(store: Store, ledger: Sequence[Mapping[str, Any]], now: datetime) -> list[dict[str, Any]]:
    """The closing records of the bets whose match has kicked off and that have none yet.

    Args:
        store: The store, with the odds tables.
        ledger: The strategy's ledger's lines.
        now: The tick's time.

    Returns:
        One record (:func:`record`) for each event and side, in the order of its first bet. A bet
        of a division that decides at the start has none.
    """
    done = {(c["event"], c["outcome"]) for line in ledger for c in line.get("closed", [])}
    tables: dict[str, list[dict[str, Any]]] = {}
    found = []
    for bet in placed(ledger):
        # Two bets on one side of one event share one closing price, so they share one record.
        if (bet["event"], bet["outcome"]) in done or bet["division"] in AT_START:
            continue
        division = bet["division"]
        # Read each division's odds table once, however many bets it holds.
        if division not in tables:
            tables[division] = odds_api.read(store.root, odds_api.ODDS, division)
        rows = [r for r in tables[division] if r["id"] == bet["event"]]
        # The newest quote gives the kick-off, so a moved match waits for its new time.
        if now < _kickoff(bet, {bet["event"]: rows[-1]} if rows else {}):
            continue
        # A quote at or after kick-off is in play, so it is not the closing price.
        before = [
            r
            for r in rows
            if datetime.fromisoformat(r["pulled"]) < datetime.fromisoformat(r["kickoff"])
        ]
        found.append(record(bet, before[-1] if before else None))
        done.add((bet["event"], bet["outcome"]))
    return found


def numbers(ledger: Sequence[Mapping[str, Any]]) -> list[tuple[str, str]]:
    """The paper record's settled bets at their price and at the close, and their CLV.

    Args:
        ledger: The strategy's ledger's lines.

    Returns:
        Each number's label and text, for the paper part's table. A bet's return is per unit
        staked (:func:`unit_return`): ``odds − 1`` when its side won, and −1 when it lost. The
        closing return is over the settled bets that have a closing price, beside their return
        at their own price. CLV is ``odds × shin − 1`` (``betting._settle_bet``). There are no
        numbers before a bet settles.
    """
    done, void = results(ledger), voided(ledger)
    closed = {(c["event"], c["outcome"]): c for line in ledger for c in line.get("closed", [])}
    taken, at_close, own, clvs = [], [], [], []
    for bet in placed(ledger):
        if bet["event"] not in done:
            continue
        result = done[bet["event"]][0]
        taken.append(unit_return(bet, result, void))
        c = closed.get((bet["event"], bet["outcome"]), {})
        if c.get("odds") is not None:
            at_close.append(unit_return({**bet, "odds": c["odds"]}, result))
            own.append(taken[-1])
        if c.get("shin") is not None:
            clvs.append(bet["odds"] * c["shin"] - 1.0)
    if not taken:
        return []
    rows = [("Return a unit staked, at the price taken",
             f"{mean_estimate(taken).value:+.2%} over {len(taken)} settled bets")]  # fmt: skip
    if at_close:
        rows.append(("Return a unit staked, at the best closing price",
                     f"{mean_estimate(at_close).value:+.2%} over {len(at_close)} bets "
                     f"({mean_estimate(own).value:+.2%} at the price taken)"))  # fmt: skip
    if clvs:
        clv, beat = mean_estimate(clvs), sum(v > 0 for v in clvs) / len(clvs)
        rows.append(("Closing line value", f"mean CLV {clv.value:+.2%} across {len(clvs)} bets "
                     f"({beat:.1%} beat closing line)"))  # fmt: skip
    return rows
