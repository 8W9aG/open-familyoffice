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
- **Returns.** Each ledger line holds the paper account's new daily periods, as ``[end, return,
  bill, share staked]``, as a contract strategy's do (#3485). A wager is its share of the
  bankroll at the start of its day. Idle cash earns the bill rate. So the site's paper part
  comes from :func:`contract_paper.part_of`.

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
from typing import Any

from open_familyoffice import betting, cash
from open_familyoffice.cash import RISK_FREE
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import afl, atp, football
from open_familyoffice.data.markets.fetchers import FetchSkipped
from open_familyoffice.data.markets.web import redact
from open_familyoffice.paper_trading import closing, odds_schedule
from open_familyoffice.paper_trading.closing import placed as _bets
from open_familyoffice.paper_trading.closing import results as _settled
from open_familyoffice.paper_trading.odds_schedule import DECIDE_WITHIN
from open_familyoffice.schedule import DAILY
from open_familyoffice.sports.matches import TWO_WAY
from open_familyoffice.store import Store, series_key
from open_familyoffice.units import LIVE, Registry, Source, Strategy

KIND = "strategies"  # the ledger kind of a betting strategy
SCORES_EVERY = timedelta(hours=24)  # 2 credits a pull, only while a started match is open
# The divisions pulled with no live strategy, and how often. AFL needs about 120 credits a month
# (#1504). ATP needs one a day for each active tournament, and most months have one or two (#3930).
STANDING = {"AFL": timedelta(hours=6), "ATP": timedelta(hours=24)}
AVERAGE = "Avg"  # football-data's code of the market average, which fixture() gives a quote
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
                get: odds_api.Get) -> str:  # fmt: skip
    """Pull one of a division's tables, keep its rows, and log the pull.

    Args:
        store: The store.
        division: The division's code.
        table: :data:`odds_api.ODDS` or :data:`odds_api.SCORES`.
        now: The tick's time.
        get: Makes a request (:func:`odds_api.request`).

    Returns:
        "ok", or why it was skipped or failed.
    """
    series = source(division, table)
    read = odds_api.quotes if table == odds_api.ODDS else odds_api.results
    try:
        kept = odds_api.save(store.root, table, division, read(division, get), now)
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


def pull(registry: Registry, store: Store, now: datetime,
         get: odds_api.Get = odds_api.request) -> dict[str, str]:  # fmt: skip
    """Pull each due table of the live betting strategies' divisions, and of each STANDING one.

    Args:
        registry: The registry.
        store: The store.
        now: The tick's time.
        get: Makes a request (:func:`odds_api.request`).

    Returns:
        Each table's status by its key (``store.series_key``), "ok", "not due", or why it was
        skipped or failed. A live strategy's division also has the status of its events. Its
        odds are pulled when :func:`odds_schedule.due` or :func:`closing.due` says so. A
        division's scores are listed only while a bet on a match that has kicked off is open. A
        :data:`STANDING` division's odds are pulled at its own interval, held or not.
    """
    pending: dict[str, list[dict[str, Any]]] = {}  # each division's open bets
    for s in (found := active(registry, store)):
        bets = open_bets(store.ledger(KIND, s.id))
        for division in divisions(registry, s):
            pending.setdefault(division, []).extend(b for b in bets if b["division"] == division)
    held = {d for s in found if s.status == LIVE for d in divisions(registry, s)}
    for division in STANDING:
        pending.setdefault(division, [])
    statuses = {}
    for division, bets in pending.items():
        series = source(division, odds_api.ODDS)
        last = store.last_pull(series)
        due = division in STANDING and _due(store, series, STANDING[division], now)
        if division in held:
            status, events = _upcoming(division, store, now, get)
            statuses[series_key(source(division, odds_api.EVENTS))] = status
            done = odds_schedule.quoted(odds_api.read(store.root, odds_api.ODDS, division))
            due = (due or odds_schedule.due(events, done, last, now)
                   or closing.due(store, last, division, bets, now))  # fmt: skip
        tables = [(odds_api.ODDS, due)]
        if any(datetime.fromisoformat(b["kickoff"]) <= now for b in bets):
            scores = source(division, odds_api.SCORES)
            tables.append((odds_api.SCORES, _due(store, scores, SCORES_EVERY, now)))
        for table, wanted in tables:
            status = _pull_table(store, division, table, now, get) if wanted else "not due"
            statuses[series_key(source(division, table))] = status
    return statuses


def season(kickoff: datetime) -> str:
    """football-data's code of the season of a kick-off, such as "2627" for 2026/27.

    Args:
        kickoff: The kick-off.

    Returns:
        The code. A season starts on 1 July.
    """
    start = kickoff.year if kickoff.month >= 7 else kickoff.year - 1
    return f"{start % 100:02d}{(start + 1) % 100:02d}"


def fixture(row: Mapping[str, Any], division: str) -> betting.Match:
    """A quote's row as a blind match, with football-data's codes where a bookmaker has one.

    Args:
        row: A row of the odds table (:func:`odds_api.quotes`).
        division: The division's code.

    Returns:
        The match, with no goals, and each price keyed ``<book>.pre.<H|D|A>``. A bookmaker that
        football-data has is keyed by its code (:data:`odds_api.BOOKS`), and any other by its
        Odds API key, which no rule reads. The market average (:func:`odds_api.average`) is
        keyed ``Avg``, as football-data's, when enough bookmakers quote the match (#3594). A
        price that the quote doesn't have, such as AFL's draw, has no key. An AFL quote's teams
        get AFL Tables' names (:func:`afl.team`), so that the match joins the history (#3508).
        An ATP quote gets the sides of the ATP rows (:func:`atp.quote`), and the calendar year as
        its season (#3930).
    """
    if division == atp.DIVISION:
        row = atp.quote(row)
    kickoff = datetime.fromisoformat(row["kickoff"])
    found = {}
    for key, prices in row["books"].items():
        book = odds_api.BOOKS.get(key, key)
        # odds_api.quotes() keeps three prices for each bookmaker, so a mutant of strict is
        # equivalent.
        for outcome, price in zip(betting.OUTCOMES, prices, strict=True):  # pragma: no mutate
            if price is not None:
                found[f"{book}.{football.PRE}.{outcome}"] = float(price)
    two_way = division in TWO_WAY
    if mean := odds_api.average(row["books"], two_way=two_way):
        # Both have three items, so a mutant of strict is equivalent.
        for outcome, price in zip(betting.OUTCOMES, mean, strict=True):  # pragma: no mutate
            if price is not None:
                found[f"{AVERAGE}.{football.PRE}.{outcome}"] = price
    home, away = row["home"], row["away"]
    if division == afl.DIVISION:
        home, away = afl.team(home) or home, afl.team(away) or away
    code = str(kickoff.year) if division == atp.DIVISION else season(kickoff)
    return betting.Match(division, code, kickoff.astimezone(UTC).date(), home, away,
                         None, None, found)  # fmt: skip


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
        ``(division, row)`` for each match, in the table's order.
    """
    found = []
    for division in divisions(registry, s):
        for row in odds_api.read(store.root, odds_api.ODDS, division):
            kickoff = datetime.fromisoformat(row["kickoff"])
            fresh = datetime.fromisoformat(row["pulled"]) == now
            if fresh and row["id"] not in decided and now < kickoff <= now + DECIDE_WITHIN:
                found.append((division, row))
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
    history = betting.load_matches(store.root, divisions(registry, s), now)
    forecasts, _ = step(history, upcoming, s.parameters, None)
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


def settle(store: Store, ledger: Sequence[Mapping[str, Any]]) -> list[dict[str, str]]:
    """The open bets' events that the scores table now has a result for.

    Args:
        store: The store, with the scores tables.
        ledger: The strategy's ledger's lines.

    Returns:
        ``{"event", "result"}`` for each such event, once, in the order of its first bet. The
        result is "H", "D" or "A".
    """
    found: dict[str, str] = {}
    pending = open_bets(ledger)
    for division in dict.fromkeys(b["division"] for b in pending):
        for row in odds_api.read(store.root, odds_api.SCORES, division):
            home, away = row["home_goals"], row["away_goals"]
            found[row["id"]] = "H" if home > away else "D" if home == away else "A"
    events = dict.fromkeys(b["event"] for b in pending if b["event"] in found)
    return [{"event": e, "result": found[e]} for e in events]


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
    results = _settled(ledger)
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
                pnl += wager * closing.unit_return(bets[i], result)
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
        ``"; no forecast for <n> of <m> quoted matches"`` (#3594).
    """
    step = (find or betting.step_for)(s)
    if step is None:
        return "no code"
    try:
        ledger = store.ledger(KIND, s.id)
        # Every line that act() writes has "decided", so a mutant of the default is equivalent.
        decided = {e for line in ledger for e in line.get("decided", [])}  # pragma: no mutate
        events, bets, missed = decide(registry, store, s, now, step, decided)
        settled = settle(store, ledger)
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
    if not (events or settled or closed or new):
        return "nothing new"
    store.act_bets(KIND, s.id, now, bets, events, settled, new, closed)
    store.acted(KIND, s.id, now)
    return f"acted{note}"
