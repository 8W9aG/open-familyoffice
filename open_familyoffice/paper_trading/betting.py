"""Paper trading of a sports-betting strategy in the hourly tick (#3252).

A price strategy gives target shares, and a contract strategy gives orders
(:mod:`contract_paper`). A betting strategy gives forecasts and bets on upcoming matches
(:mod:`betting`). The backtest reads football-data's pre-match odds, which are posted after the
match. So the paper trade reads the prices of The Odds API (:mod:`odds_api`) before kick-off.
The tick does this for each live betting strategy:

- **Pull.** It reads the upcoming matches of each of the strategy's divisions, which costs no
  credit. It pulls a division's odds when one of these matches needs a quote before its kick-off
  (:mod:`odds_schedule`, #3598). It also pulls the odds once in the hour before an open bet's
  kick-off (:mod:`closing`, #3307). It doesn't when a pull in that hour was made already. One pull
  reads the whole league, so the bets of one kick-off share it. It pulls the scores every
  :data:`SCORES_EVERY` while a bet whose match has kicked off is open. The tick also pulls the
  odds of each :data:`STANDING` division, such as AFL, at its own interval. No strategy needs to
  hold it. These pulls build a history of quotes (#1504).
- **Decide.** A match is decided once. That is at the first tick whose own pull quotes the
  match with a kick-off in the next :data:`DECIDE_WITHIN`. football-data's pre-match odds are
  taken about as early, on the Tuesday or Friday afternoon before a match. The strategy's
  ``step`` gets the backtest's football-data history (:func:`betting.load_matches`). It also
  gets the match as a blind :class:`betting.Match`, with the quote's prices.
- **Record.** Each bet is recorded at the decision, before kick-off. It has the event, the
  kick-off, the teams and the side. It also has the bookmaker's code and Odds API key, the
  price, the units, and its share of the bankroll (``units × unit_stake``).
- **Close.** At the first tick at or after a bet's kick-off, the bet gets its closing record
  (:mod:`closing`). That is the event's newest quote pulled before kick-off. The record has the
  best price of the bet's side over the bookmakers that a rule can bet with. It also has Shin's
  probability of the side from the sharpest closing book (``betting.CLOSING_BOOKS``).
- **Settle.** A bet settles when the scores table has its match. A win pays the wager times
  ``odds − 1``, and a loss loses the wager, as :func:`betting.replay` settles a bet. An AFL
  match that ends level is a dead heat, which pays half the wager at the price (#3508).
- **History.** The tick pulls AFL Tables when a finished match isn't in the history. It does so
  while a live strategy holds the AFL (:mod:`paper_trading.history`, #3977).
- **Returns.** Each ledger line holds the paper account's new daily periods, as ``[end, return,
  bill, share staked]``, as a contract strategy's do (#3485). A wager is its share of the
  bankroll at the start of its day. Idle cash earns the bill rate. So the site's paper part
  comes from :func:`contract_paper.part_of`.

**A decision at the start.** A division such as ATP has a history of closing prices only. Its
matches are decided in the last hour before the start, at the price then. They settle from ESPN's
rows, with the bookmaker's rule on a void bet (:mod:`at_start`, #3982).

The ledger line is ``{"at", "bets", "decided", "settled", "closed", "returns"}``. ``decided``
lists each event decided at ``at``, with a bet or not. ``closed`` lists the closing records
made at ``at``. A tick with nothing to record writes no line. :func:`closing.numbers` gives
the paper record's return at the bet's price and at the best closing price. It also gives the
closing line value (CLV), as ``betting_checks.score_reports`` does for a backtest.

**The credits.** The free plan gives 500 credits a month, and the maintainer chose to stay on it
(#3598). The 12 leagues of ``football-odds-dispersion-named-books``, P1 and the AFL history fit
in it. ``docs/analyses/odds-api-credits.md`` shows this on past kick-offs.

No real money moves.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from functools import partial
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.costs import cash
from open_familyoffice.costs.cash import RISK_FREE
from open_familyoffice.data import atp, odds_api
from open_familyoffice.data.markets import afl
from open_familyoffice.data.markets.fetchers import FetchSkipped
from open_familyoffice.data.markets.web import redact
from open_familyoffice.paper_trading import at_start, closing, history
from open_familyoffice.paper_trading.closing import placed as _bets
from open_familyoffice.paper_trading.closing import results as _settled
from open_familyoffice.paper_trading.fixtures import fixture
from open_familyoffice.paper_trading.odds_schedule import DECIDE_WITHIN
from open_familyoffice.schedule import DAILY
from open_familyoffice.sports.matches import AT_START
from open_familyoffice.store.store import Store, series_key
from open_familyoffice.units import LIVE, Registry, Source, Strategy

KIND = "strategies"  # the ledger kind of a betting strategy
SCORES_EVERY = timedelta(hours=24)  # 2 credits a pull, only while a started match is open
# The divisions pulled with no live strategy, and how often. AFL needs about 120 credits a month
# (#1504). ATP needs one a day for each active tournament, and most months have one or two (#3930).
STANDING = {"AFL": timedelta(hours=6), "ATP": timedelta(hours=24)}
DAY = timedelta(days=1)  # the length of a paper period
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)  # the origin of the periods: each 00:00 UTC


def divisions(registry: Registry, s: Strategy) -> list[str]:
    """The football-data divisions that a betting strategy bets on.

    Args:
        registry: The registry.
        s: The strategy.

    Returns:
        The division codes, one for each ticker, in the strategy's order.
    """
    return [registry.tickers[t].sources[0].symbol for t in s.tickers]


def active(registry: Registry, store: Store) -> list[Strategy]:
    """The betting strategies that are live, or whose bets aren't all in their record (#3942).

    Args:
        registry: The registry.
        store: The store, with the ledgers.

    Returns:
        The strategies, in the registry's order.
    """
    return [s for s in registry.strategies.values() if betting.is_betting(registry, s) and (
        s.status == LIVE or open_bets(ledger := store.ledger(KIND, s.id))
        or closing.unrecorded(ledger))]  # fmt: skip


def source(division: str, table: str) -> Source:
    """The series under which a division's pulls of one table are logged.

    Args:
        division: The division's code.
        table: :data:`odds_api.ODDS`, :data:`odds_api.SCORES` or :data:`odds_api.EVENTS`.

    Returns:
        The source, such as ``the-odds-api`` and ``P1/odds``.
    """
    return Source(odds_api.DATASET, f"{division}/{table}")


def open_bets(ledger: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """The bets in a ledger whose match has no result yet.

    Args:
        ledger: The ledger's lines.

    Returns:
        The bets, in order.
    """
    done = _settled(ledger)
    return [b for b in _bets(ledger) if b["event"] not in done]


def _pull_table(store: Store, division: str, table: str, now: datetime,
                get: odds_api.Get, sports: set[str] | None = None) -> str:  # fmt: skip
    """Pull one of a division's tables, keep its rows, and log the pull.

    Args:
        store: The store.
        division: The division's code.
        table: :data:`odds_api.ODDS` or :data:`odds_api.SCORES`.
        now: The tick's time.
        get: Makes a request (:func:`odds_api.request`).
        sports: The sport keys whose odds to pull, or None for each of the division's.

    Returns:
        "ok", or why it was skipped or failed.
    """
    series = source(division, table)
    try:
        rows = (odds_api.quotes(division, get, sports) if table == odds_api.ODDS
                else odds_api.results(division, get))  # fmt: skip
        kept = odds_api.save(store.root, table, division, rows, now)
    except FetchSkipped as skipped:  # no key: the next tick tries again, at no cost
        status = redact(str(skipped))
        store.log_pull(series, now, status)
        return status
    except Exception as error:  # noqa: BLE001 (one failed pull mustn't stop the tick)
        status = redact(f"error: {type(error).__name__}: {error}")[:300]
        store.log_pull(series, now, status)
        # A failed request can still cost credits, so the next try waits for the interval.
        store.pulled(series, now)
        return status
    store.log_pull(series, now, "ok", kept)
    store.pulled(series, now)
    return "ok"


def _upcoming(division: str, store: Store, now: datetime,
              get: odds_api.Get) -> tuple[str, list[dict[str, str]]]:  # fmt: skip
    """Read a division's upcoming matches, at no credit, and log the pull.

    Args:
        division: The division's code.
        store: The store.
        now: The tick's time.
        get: Makes a request (:func:`odds_api.request`).

    Returns:
        ``(status, events)``. The status is "ok", or why the pull was skipped or failed. Then
        there is no event, and the next tick tries again.
    """
    found: list[dict[str, str]] = []
    try:
        found, status = odds_api.events(division, get), "ok"
    except FetchSkipped as skipped:
        status = redact(str(skipped))
    except Exception as error:  # noqa: BLE001 (one failed pull mustn't stop the tick)
        status = redact(f"error: {type(error).__name__}: {error}")[:300]
    store.log_pull(source(division, odds_api.EVENTS), now, status)
    return status, found


def _due(store: Store, series: Source, every: timedelta, now: datetime) -> bool:
    """Whether a table's interval has passed since its last pull.

    Args:
        store: The store.
        series: The table's series (:func:`source`).
        every: The interval.
        now: The tick's time.

    Returns:
        True when it was never pulled, or was last pulled at least ``every`` ago.
    """
    last = store.last_pull(series)
    return last is None or now - last >= every


def pull(registry: Registry, store: Store, now: datetime, get: odds_api.Get = odds_api.request,
         seasons: at_start.Seasons = atp.fetch,
         pages: history.Pages = afl.fetch) -> dict[str, str]:  # fmt: skip
    """Pull each due table of the live betting strategies' divisions, and of each STANDING one.

    Args:
        registry: The registry.
        store: The store.
        now: The tick's time.
        get: Makes a request (:func:`odds_api.request`).
        seasons: Reads one ESPN season, for a division that decides at the start of a match.
        pages: Reads one season's page of AFL Tables, for the AFL's history.

    Returns:
        Each table's status by its key (``store.series_key``), "ok", "not due", or why it was
        skipped or failed. A live strategy's division also has the status of its events. Its
        odds are pulled when :func:`closing.odds_due` says so. A
        division's scores are listed only while a bet on a match that has kicked off is open. A
        :data:`STANDING` division's odds are pulled at its own interval, held or not. A division
        of ``matches.AT_START`` has ESPN's rows in place of the scores (:mod:`at_start`). The AFL
        also has the status of its history while a live strategy holds it (:mod:`history`).
    """
    pending: dict[str, list[dict[str, Any]]] = {}  # each division's open bets
    for s in (found := active(registry, store)):
        bets = open_bets(store.ledger(KIND, s.id))
        for division in divisions(registry, s):
            pending.setdefault(division, []).extend(b for b in bets if b["division"] == division)
    held = {d for s in found if s.status == LIVE for d in divisions(registry, s)}
    for division in STANDING:
        pending.setdefault(division, [])
    statuses: dict[str, str] = {}
    for division, bets in pending.items():
        series = source(division, odds_api.ODDS)
        try:
            last = store.last_pull(series)
            due = division in STANDING and _due(store, series, STANDING[division], now)
            events: list[dict[str, str]] = []
            if division in held:
                status, events = _upcoming(division, store, now, get)
                statuses[series_key(source(division, odds_api.EVENTS))] = status
            if division in AT_START:
                read = partial(_pull_table, store, division, odds_api.ODDS, now, get)
                statuses |= at_start.pull(store, division, events, bets, division in held, due, now,
                                          read, seasons)  # fmt: skip
                continue
            if division in held:
                due = due or closing.odds_due(store, last, division, events, bets, now)
            tables = [(odds_api.ODDS, due)]
            if any(datetime.fromisoformat(b["kickoff"]) <= now for b in bets):
                scores = source(division, odds_api.SCORES)
                tables.append((odds_api.SCORES, _due(store, scores, SCORES_EVERY, now)))
            for table, needed in tables:
                status = _pull_table(store, division, table, now, get) if needed else "not due"
                statuses[series_key(source(division, table))] = status
            if division == afl.DIVISION and division in held:  # after the odds, which it reads
                statuses[series_key(history.RESULTS)] = history.pull(store, now, pages)
        except Exception as error:  # noqa: BLE001 (one failed division mustn't stop the tick)
            status = redact(f"error: {type(error).__name__}: {error}")[:300]
            store.log_pull(series, now, status)
            statuses[series_key(series)] = status
    return statuses


def _quoted(store: Store, registry: Registry, s: Strategy, now: datetime,
            decided: set[str]) -> list[tuple[str, dict[str, Any]]]:  # fmt: skip
    """The matches to decide now: quoted by this tick's pull, not decided, and kicking off soon.

    Args:
        store: The store.
        registry: The registry.
        s: The strategy.
        now: The tick's time.
        decided: The events decided before.

    Returns:
        ``(division, row)`` for each match, in the table's order. An ATP row has the sides of the
        ATP match rows (:func:`atp.quote`), so that a bet's side names its player.
    """
    found = []
    for division in divisions(registry, s):
        within = at_start.START_WITHIN if division in AT_START else DECIDE_WITHIN
        for row in odds_api.read(store.root, odds_api.ODDS, division):
            kickoff = datetime.fromisoformat(row["kickoff"])
            fresh = datetime.fromisoformat(row["pulled"]) == now
            if fresh and row["id"] not in decided and now < kickoff <= now + within:
                found.append((division, atp.quote(row) if division == atp.DIVISION else row))
    return found


# The events decided, the bets placed, and how many decided events had no forecast.
Decision = tuple[list[str], list[dict[str, Any]], int]


def decide(registry: Registry, store: Store, s: Strategy, now: datetime,
           step: betting.StepFn, decided: set[str]) -> Decision:  # fmt: skip
    """Let the strategy decide on each match that :func:`_quoted` gives.

    Args:
        registry: The registry.
        store: The store, with the match tables of football-data and The Odds API.
        s: The strategy.
        now: The tick's time.
        step: The strategy's ``step`` (:func:`betting.step_for`).
        decided: The events decided before.

    Returns:
        ``(events, bets, missed)``: the events decided now, the bets placed on them, and how
        many of the events the strategy gave no forecast for. A miss means that the quote
        lacks a price that the rule reads (#3594).
    """
    quoted = _quoted(store, registry, s, now, decided) if s.status == LIVE else []  # #3942
    if not quoted:
        return [], [], 0
    rows = {}
    upcoming = []
    for division, row in quoted:
        match = fixture(row, division)
        rows[match.key] = (division, row)
        upcoming.append(match)
    past = betting.load_matches(store.root, divisions(registry, s), now)
    forecasts, _ = step(past, upcoming, s.parameters, None)
    unit_stake = float(s.parameters.get("unit_stake", betting.UNIT_STAKE))
    keys = {code: key for key, code in odds_api.BOOKS.items()}
    bets = []
    for fc in forecasts:
        division, row = rows[fc.match_key]
        for bet in fc.bets:
            bets.append({"event": row["id"], "division": division, "kickoff": row["kickoff"],
                         "home": row["home"], "away": row["away"],
                         "outcome": betting.OUTCOMES[bet.outcome], "bookmaker": bet.bookmaker,
                         "book": keys.get(bet.bookmaker, bet.bookmaker), "odds": bet.odds,
                         "stake": bet.stake, "share": bet.stake * unit_stake,
                         "quoted": row["pulled"]})  # fmt: skip
    missed = len(upcoming) - len({fc.match_key for fc in forecasts})
    return [row["id"] for _, row in quoted], bets, missed


def settle(store: Store, ledger: Sequence[Mapping[str, Any]],
           now: datetime) -> list[dict[str, Any]]:  # fmt: skip
    """The open bets' events that the scores table, or ESPN's rows, now have a result for.

    Args:
        store: The store, with the scores tables.
        ledger: The strategy's ledger's lines.
        now: The tick's time.

    Returns:
        ``{"event", "result"}`` for each such event, once, in the order of its first bet. The
        result is "H", "D" or "A". An event of a division that decides at the start also has
        ``void`` (:func:`at_start.settle`).
    """
    found: dict[str, dict[str, Any]] = {}
    pending = open_bets(ledger)
    for division in dict.fromkeys(b["division"] for b in pending):
        if division in AT_START:
            found |= at_start.settle(store, [b for b in pending if b["division"] == division], now)
            continue
        for row in odds_api.read(store.root, odds_api.SCORES, division):
            home, away = row["home_goals"], row["away_goals"]
            result = "H" if home > away else "D" if home == away else "A"
            found[row["id"]] = {"event": row["id"], "result": result}
    events = dict.fromkeys(b["event"] for b in pending if b["event"] in found)
    return [found[e] for e in events]


def _day(at: datetime) -> datetime:
    """The start of a time's day: the 00:00 UTC at or before it.

    Args:
        at: The time.

    Returns:
        The start of its day.
    """
    return at - (at - EPOCH) % DAY


def periods(ledger: Sequence[Mapping[str, Any]], now: datetime,
            bill_records: Sequence[dict[str, Any]] = ()) -> list[list[Any]]:  # fmt: skip
    """The paper account's daily periods, from the first line's day to the last full day.

    A wager is its share of the bankroll at the start of the day it was placed. It leaves the
    idle cash when it is placed, and its profit or loss counts on the day it is settled. Idle
    cash earns the bill rate.

    Args:
        ledger: The strategy's ledger's lines, the line of this tick among them.
        now: The tick's time.
        bill_records: The bill rate's stored lines, or none.

    Returns:
        Each period as ``[end, return, bill, share staked]``, in order, ending at each 00:00
        UTC up to ``now``. There are none when the ledger is empty or before its first full day.
    """
    if not ledger:
        return []
    times = [_day(datetime.fromisoformat(ledger[0]["at"]))]
    while times[-1] + DAY <= now:
        times.append(times[-1] + DAY)
    bills = cash.bill_returns(bill_records, times)
    bets = _bets(ledger)
    results, void = _settled(ledger), closing.voided(ledger)
    wagers: dict[int, float] = {}  # each placed bet's wager, by its place in ``bets``
    # Each return scales with the bankroll, so any starting bankroll gives the same returns.
    equity, rows = 1.0, []  # pragma: no mutate
    for start, end in zip(times, times[1:], strict=False):  # pragma: no mutate (one shorter)
        for i, b in enumerate(bets):
            if i not in wagers and datetime.fromisoformat(b["placed"]) < end:
                wagers[i] = b["share"] * equity
        pnl, staked = 0.0, 0.0
        for i, wager in wagers.items():
            result, at = results.get(bets[i]["event"], (None, None))
            if at is not None and datetime.fromisoformat(at) < start:
                continue  # settled on an earlier day
            staked += wager
            if at is not None and datetime.fromisoformat(at) < end:
                pnl += wager * closing.unit_return(bets[i], result, void)
        bill = bills.get(end, 0.0)
        r = (pnl + max(equity - staked, 0.0) * bill) / equity if equity > 0 else 0.0
        opening = equity
        equity = max(equity * (1.0 + r), 0.0)
        rows.append([end.isoformat(), r, bill, staked / opening if opening > 0 else 0.0])
    return rows


def act(registry: Registry, store: Store, s: Strategy, now: datetime,
        find: Callable[[Strategy], betting.StepFn | None] | None = None) -> str:  # fmt: skip
    """Let one live betting strategy decide, settle its bets, and record its new periods.

    Args:
        registry: The registry.
        store: The store, after this tick's pulls.
        s: The strategy.
        now: The tick's time.
        find: Finds the strategy's ``step``. None means :func:`betting.step_for`.

    Returns:
        What happened: "acted", "nothing new", "no code", or the error. When the strategy gave
        no forecast for some matches it decided, "acted" is followed by
        ``"; no forecast for <n> of <m> quoted matches"`` (#3594). When the AFL's history has a
        gap (:func:`history.behind`), a note says how many matches it touches (#3977).
    """
    step = (find or betting.step_for)(s)
    if step is None:
        return "no code"
    try:
        ledger = store.ledger(KIND, s.id)
        # Every line that act() writes has "decided", so a mutant of the default is equivalent.
        decided = {e for line in ledger for e in line.get("decided", [])}  # pragma: no mutate
        events, bets, missed = decide(registry, store, s, now, step, decided)
        holds_afl = afl.DIVISION in divisions(registry, s)
        gaps = history.behind(store, events, now) if events and holds_afl else 0
        settled = settle(store, ledger, now)
        closed = closing.close(store, ledger, now)
        # periods() reads no bet or result of this line: each is in no day that has ended.
        line = {"at": now.isoformat(), "bets": bets,  # pragma: no mutate
                "decided": events, "settled": settled}  # fmt: skip # pragma: no mutate
        # Every line that store.act_bets() writes has "returns", so a mutant of the default is
        # equivalent.
        ends = [r[0] for row in ledger for r in row.get("returns", [])]  # pragma: no mutate
        # DAILY is the default of records(), so a mutant that drops it is equivalent.
        bills = store.records(RISK_FREE, DAILY)  # pragma: no mutate
        done = periods([*ledger, line], now, bills)
        new = [r for r in done if not ends or r[0] > max(ends)]
    except Exception as error:  # noqa: BLE001 (one strategy mustn't stop the tick)
        return f"error: {type(error).__name__}: {error}"[:300]
    note = f"; no forecast for {missed} of {len(events)} quoted matches" if missed else ""
    if gaps:
        note += (f"; {gaps} of {len(events)} quoted matches have a team with no result of an "
                 "earlier match")  # fmt: skip
    if not (events or settled or closed or new):
        return "nothing new"
    store.act_bets(KIND, s.id, now, bets, events, settled, new, closed)
    store.acted(KIND, s.id, now)
    return f"acted{note}"
