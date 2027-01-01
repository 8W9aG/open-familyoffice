"""Pre-match odds and scores of football matches from The Odds API, as tables (#3252).

football-data.co.uk posts its odds after a match, so a paper trade can't bet on them. The Odds
API gives each bookmaker's price on each upcoming match, as it is now. The maintainer chose it
on #3252. A pull reads one league. The store keeps it as a table, as :mod:`football` does,
and not as bars. A match has team names, and several matches share a kick-off.

**The cost.** The free plan gives 500 credits a month. One odds request costs 1 credit for
each group of 10 named bookmakers, so :func:`quotes` names at most 10 (:data:`REQUESTED`).
One scores request with ``daysFrom`` costs 2 credits. A request of a league's events, which
gives each match's kick-off and no price, costs none (:func:`events`). So the tick reads the
events to choose when to pull the odds (``paper_trading.odds_schedule``, #3598).
``paper_trading.betting`` sets how often the tick pulls the scores.

**The bookmakers.** A row keeps each bookmaker's home, draw and away prices by its Odds API
key. :data:`BOOKS` maps the bookmakers that football-data has too to football-data's codes,
which a betting rule reads (``football_favourites_best_price.BOOKS``). The Odds API doesn't have
Bet365, bwin or Interwetten. The exchanges (:data:`EXCHANGES`) are kept under their own keys,
which no rule reads.

**The market average.** The Odds API gives no average, and a rule such as
``football_odds_dispersion_named_books`` reads football-data's ``Avg``. :func:`average` takes the
mean of each outcome's price over a quote's bookmakers, without exchanges. A pull names three
more bookmakers for it (:data:`AVERAGED`), so the mean has up to 7 at 1 credit. On 110 matches,
the mean of 7 was 0.70 points of implied probability from ``Avg``. The mean of every UK and EU
bookmaker (34, at 2 credits) was 0.60. One bookmaker's own price moved 0.73 points between
the two sources' times. So the 7 are as close as the timing lets any mean be
(``docs/analyses/odds-api-market-average.md``, #3594).

**AFL.** The tick pulls the AFL's odds with no strategy on them, to build a history of quotes
(``paper_trading.betting.STANDING``, #1504). An AFL pull names Pinnacle and nine Australian
bookmakers (:data:`TWO_WAY`). AFL's head-to-head market has two outcomes, so a row's draw price
is None when a bookmaker gives none. Then :func:`average` takes the mean of the home and away
prices only. The rows keep The Odds API's team names, which :func:`afl.team` maps to AFL
Tables' names. ``paper_trading.fixtures.fixture`` joins a quote to the AFL Tables rows with them
(#3508).

**ATP.** The Odds API has one sport key for each big tournament (:data:`TOURNAMENTS`), and no key
for the tour. So an ATP request first reads the list of active sports, which costs no credit
(:func:`keys`). Then it asks for each active tournament's matches, at 1 credit a tournament. With no
active tournament it costs none. The players keep The Odds API's names, and ``atp.quote`` puts
the two sides in the order of the ATP match rows (#3930). A pull can also name the tournaments
that it needs, so that the others cost nothing (``paper_trading.at_start``, #3982).

**The tables.** ``odds/<division>.jsonl`` keeps every pull's rows, each with ``pulled``. So the
price of each bet can be checked against the quote that the tick saw. ``scores/<division>.jsonl``
keeps each completed match once.
"""

from __future__ import annotations

import json
import math
import os
import urllib.parse
import urllib.request
from collections.abc import Callable, Collection, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any, cast
from urllib.parse import quote

from open_familyoffice.data.markets import web  # also installs the redirect rules for every request
from open_familyoffice.data.markets.fetchers import FetchSkipped
from open_familyoffice.data.markets.football import MAX_PRICE
from open_familyoffice.storage.files import hold_file, write_atomic

DATASET = "the-odds-api"  # the dataset's id in registry/datasets/
KEY = "ODDS_API_KEY"  # the environment variable of the API key
URL = "https://api.the-odds-api.com/v4/sports/{sport}/{endpoint}"
LIST = "https://api.the-odds-api.com/v4/sports/"  # the active sports, at no cost
MAX_BYTES = 2 * 1024 * 1024  # the most one reply may hold: a league's odds are about 50 KB
YEARS = range(2000, 2100)  # the plausible years of a kick-off
ODDS, SCORES = "odds", "scores"  # the two tables, and the endpoints that fill them
EVENTS = "events"  # the endpoint of a league's upcoming matches, with no price and at no cost
DAYS_FROM = 3  # the days of completed matches that a scores request asks for: the API's most
# Each football-data division and its Odds API sport key.
SPORTS = {
    "E0": "soccer_epl",
    "E1": "soccer_efl_champ",
    "E2": "soccer_england_league1",
    "E3": "soccer_england_league2",
    "SC0": "soccer_spl",
    "D1": "soccer_germany_bundesliga",
    "D2": "soccer_germany_bundesliga2",
    "I1": "soccer_italy_serie_a",
    "I2": "soccer_italy_serie_b",
    "SP1": "soccer_spain_la_liga",
    "SP2": "soccer_spain_segunda_division",
    "F1": "soccer_france_ligue_one",
    "N1": "soccer_netherlands_eredivisie",
    "B1": "soccer_belgium_first_div",
    "P1": "soccer_portugal_primeira_liga",
    "T1": "soccer_turkey_super_league",
    "G1": "soccer_greece_super_league",
    # Ligue 2. The Odds API listed it as inactive on 2026-12-19, in Ligue 2's winter break,
    # with no event. A pull of an inactive league gives no row (#3594).
    "F2": "soccer_france_ligue_two",
    "AFL": "aussierules_afl",  # AFL Tables' matches (afl.py, #1504)
}
# The divisions with one Odds API sport for each tournament, and the start of those keys.
TOURNAMENTS = {"ATP": "tennis_atp_"}
# The bookmakers that football-data has too, by their Odds API key, with football-data's code.
BOOKS = {"pinnacle": "PS", "williamhill": "WH", "ladbrokes_uk": "LB", "betvictor": "VC"}
EXCHANGES = ("betfair_ex_uk", "smarkets", "matchbook")  # kept, and read by no rule
# Bookmakers that no rule bets with. Each quotes almost every match of the strategies'
# leagues, so they add to the market average (:func:`average`, #3594).
AVERAGED = ("betfred_uk", "casumo", "tipico_de")
REQUESTED = (*BOOKS, *EXCHANGES, *AVERAGED)  # at most 10, so that an odds request costs 1 credit
# The exchanges of every region, which a mean of bookmakers' prices leaves out.
NOT_AVERAGED = (*EXCHANGES, "betfair_ex_eu", "betfair_ex_au")
MIN_AVERAGE = 3  # the fewest bookmakers with all three prices that make an average
# The divisions whose head-to-head market can have no draw price, and the bookmakers that a pull
# of each names, at most 10. AFL's are Australian, and Pinnacle.
TWO_WAY = {"AFL": ("pinnacle", "sportsbet", "tab", "pointsbetau", "ladbrokes_au", "neds",
                   "unibet", "betfair_ex_au", "tabtouch", "betr_au"),
           "ATP": REQUESTED}  # fmt: skip
DRAW = "Draw"  # the Odds API's name of the draw outcome

Get = Callable[[str, Mapping[str, str]], Any]  # an endpoint's URL and query to its JSON reply


def request(url: str, query: Mapping[str, str]) -> Any:
    """One request to The Odds API, with the key from the environment.

    Args:
        url: The endpoint.
        query: The query, without the key.

    Returns:
        The reply's JSON.

    Raises:
        FetchSkipped: :data:`KEY` isn't set.
    """
    key = os.environ.get(KEY)
    if not key:
        raise FetchSkipped(f"no key: set {KEY}")
    full = f"{url}?{urllib.parse.urlencode({**query, 'apiKey': key})}"
    with urllib.request.urlopen(full, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return json.loads(web.read(response, url, MAX_BYTES))


def sport(division: str) -> str:
    """The Odds API's sport key of a football-data division.

    Args:
        division: The division's code, such as "P1".

    Returns:
        The sport key.

    Raises:
        ValueError: :data:`SPORTS` has no key for the division.
    """
    if division not in SPORTS:
        raise ValueError(f"no Odds API sport for division {division}")
    return SPORTS[division]


def keys(division: str, get: Get) -> list[str]:
    """The Odds API's sport keys to ask for a division's matches now.

    Args:
        division: The division's code, such as "P1" or "ATP".
        get: Makes a request (:func:`request`).

    Returns:
        The division's one key (:func:`sport`). For a division of :data:`TOURNAMENTS`, the key of
        each active tournament, which can be none.
    """
    if division not in TOURNAMENTS:
        return [sport(division)]
    return [s["key"] for s in get(LIST, {})
            if s["key"].startswith(TOURNAMENTS[division]) and s.get("active")]  # fmt: skip


def _ask(division: str, endpoint: str, query: Mapping[str, str], get: Get,
         sports: Collection[str] | None = None) -> list[dict[str, Any]]:  # fmt: skip
    """The events of a division from one endpoint, over each of its sport keys.

    Args:
        division: The division's code.
        endpoint: :data:`ODDS`, :data:`SCORES` or :data:`EVENTS`.
        query: The query of each request.
        get: Makes a request (:func:`request`).
        sports: The sport keys to ask for, or None for each of the division's.

    Returns:
        The events, in the order of :func:`keys`, each with its key as ``sport_key``.
    """
    return [{**event, "sport_key": key} for key in keys(division, get)
            if sports is None or key in sports
            for event in get(URL.format(sport=key, endpoint=endpoint), query)]  # fmt: skip


def _prices(event: Mapping[str, Any], book: Mapping[str, Any],
            two_way: bool) -> list[float | None] | None:  # fmt: skip
    """One bookmaker's home, draw and away prices on an event.

    Args:
        event: The event, with its teams.
        book: The bookmaker's entry, with its markets.
        two_way: Whether the market can have no draw price, as AFL's (:data:`TWO_WAY`).

    Returns:
        ``[home, draw, away]``, or None when the head-to-head market lacks one of them or gives
        a price that isn't finite, is at most 1, or is above ``football.MAX_PRICE``. In a two-way
        market, a missing draw is None in the list.
    """
    names = (event["home_team"], DRAW, event["away_team"])
    for market in book.get("markets", []):
        if market.get("key") == "h2h":
            found: dict[str, float | None] = {}
            for outcome in market.get("outcomes", []):
                try:
                    price = float(outcome["price"])
                except (TypeError, ValueError):
                    continue
                if math.isfinite(price) and 1.0 < price <= MAX_PRICE:
                    found[outcome["name"]] = price
            if two_way:
                found.setdefault(DRAW, None)
            if all(n in found for n in names):
                return [found[n] for n in names]
    return None


def average(books: Mapping[str, Sequence[float | None]], minimum: int = MIN_AVERAGE,
            two_way: bool = False) -> tuple[float, float | None, float] | None:  # fmt: skip
    """The mean of each outcome's decimal price over the bookmakers, as football-data's ``Avg``.

    Args:
        books: Each bookmaker's ``[home, draw, away]`` by its Odds API key, as a row of
            :func:`quotes` has them.
        minimum: The fewest bookmakers that make an average.
        two_way: Whether the market has no draw price, as AFL's (:data:`TWO_WAY`).

    Returns:
        ``(home, draw, away)``, or None when fewer than ``minimum`` bookmakers have each price.
        In a two-way market, the mean is over the home and away prices, and the draw is None.
        An exchange (:data:`NOT_AVERAGED`) is never in the mean.
    """
    outcomes = (0, 2) if two_way else (0, 1, 2)
    full = [p for k, p in books.items()
            if k not in NOT_AVERAGED and all(p[i] is not None for i in outcomes)]  # fmt: skip
    if len(full) < minimum:
        return None
    mean = {i: sum(cast(float, p[i]) for p in full) / len(full) for i in outcomes}
    return mean[0], mean.get(1), mean[2]


def _zoned(time: Any) -> bool:
    """Whether a value from a reply is an ISO 8601 time with a time zone, in :data:`YEARS`.

    Args:
        time: The value, which can be of any type.

    Returns:
        True when the tick can compare it with its own time.
    """
    try:
        found = datetime.fromisoformat(time)
    except (TypeError, ValueError):
        return False
    return found.tzinfo is not None and found.year in YEARS


def _readable(event: Mapping[str, Any]) -> bool:
    """Whether an event of an odds reply can be kept: every later tick reads its row again.

    Args:
        event: The event.

    Returns:
        True when its id and its two teams are text, and its kick-off passes :func:`_zoned`.
    """
    names = (event.get(k) for k in ("id", "home_team", "away_team"))
    return all(isinstance(n, str) for n in names) and _zoned(event.get("commence_time"))


def events(division: str, get: Get = request) -> list[dict[str, str]]:
    """Each upcoming match of a division, without prices. The request costs no credit.

    Args:
        division: The division's code.
        get: Makes a request (:func:`request`).

    Returns:
        One row per match: ``id``, as :func:`quotes` gives it, ``kickoff`` (ISO 8601, UTC), and
        ``sport``, the sport key to pull the match's odds with.
        An event whose id is not text, or whose kick-off is not a time with a zone, is left out.
    """
    found = _ask(division, EVENTS, {"dateFormat": "iso"}, get)
    return [{"id": e["id"], "kickoff": e["commence_time"], "sport": e["sport_key"]}
            for e in found
            if isinstance(e.get("id"), str) and _zoned(e.get("commence_time"))]  # fmt: skip


def quotes(division: str, get: Get = request,
           sports: Collection[str] | None = None) -> list[dict[str, Any]]:  # fmt: skip
    """Each upcoming match of a division, with each requested bookmaker's prices now.

    Args:
        division: The division's code.
        get: Makes a request (:func:`request`).
        sports: The sport keys to pull, at 1 credit each, or None for each of the division's.

    Returns:
        One row per match: ``id``, ``kickoff`` (ISO 8601, UTC), ``home``, ``away``, and
        ``books``, each bookmaker's ``[home, draw, away]`` by its Odds API key. A bookmaker
        without the three prices is left out. In a :data:`TWO_WAY` division the draw can be
        None, and the teams keep The Odds API's names. An event that isn't
        :func:`_readable` is left out.

    Raises:
        ValueError: The reply has events, and none is :func:`_readable`.
    """
    two_way = division in TWO_WAY
    query = {"markets": "h2h", "oddsFormat": "decimal", "dateFormat": "iso",
             "bookmakers": ",".join(TWO_WAY.get(division, REQUESTED))}  # fmt: skip
    rows = []
    events = _ask(division, ODDS, query, get, sports)
    for event in events:
        if not _readable(event):
            continue
        books = {b["key"]: p for b in event.get("bookmakers", [])
                 if (p := _prices(event, b, two_way))}  # fmt: skip
        rows.append({"id": event["id"], "kickoff": event["commence_time"],
                     "home": event["home_team"], "away": event["away_team"],
                     "books": books})  # fmt: skip
    if events and not rows:
        raise ValueError(f"{DATASET}: no event of {division} has a text id, two "
                         "text teams and a kick-off with a time zone")  # fmt: skip
    return rows


def _goals(event: Mapping[str, Any]) -> dict[str, int]:
    """The score of each team of an event.

    Args:
        event: The event of a scores reply.

    Returns:
        The goals by the team's name. Empty when the event has no score, or one that can't be
        read, so that one bad match loses no other (#4805).
    """
    try:
        goals = {}
        for team in event.get("scores") or []:
            score = team["score"]
            count = int(score)
            if count < 0 or (isinstance(score, float) and count != score):
                return {}
            goals[team["name"]] = count
        return goals
    except (KeyError, TypeError, ValueError, OverflowError):
        return {}


def results(division: str, get: Get = request) -> list[dict[str, Any]]:
    """Each match of a division completed in the last :data:`DAYS_FROM` days, with its score.

    Args:
        division: The division's code.
        get: Makes a request (:func:`request`).

    Returns:
        One row per completed match: ``id``, ``kickoff``, ``home``, ``away``,
        ``home_goals`` and ``away_goals``. A match not yet completed, or whose
        score is not a number, is left out.
    """
    query = {"daysFrom": str(DAYS_FROM), "dateFormat": "iso"}
    rows = []
    for event in _ask(division, SCORES, query, get):
        goals = _goals(event)
        home, away = event["home_team"], event["away_team"]
        if event.get("completed") and home in goals and away in goals:
            rows.append({"id": event["id"], "kickoff": event["commence_time"], "home": home,
                         "away": away, "home_goals": goals[home],
                         "away_goals": goals[away]})  # fmt: skip
    return rows


def _file(root: Path, table: str, division: str) -> Path:
    """The file of one of a division's tables, under a store's root.

    Args:
        root: The store's root.
        table: :data:`ODDS` or :data:`SCORES`.
        division: The division's code.

    Returns:
        The path. Every reserved character is escaped, so a code is one file.
    """
    return root / table / f"{quote(division, safe='')}.jsonl"  # pragma: no mutate


def read(root: Path, table: str, division: str) -> list[dict[str, Any]]:
    """Every row of one of a division's tables, in the order they were kept.

    Args:
        root: The store's root.
        table: :data:`ODDS` or :data:`SCORES`.
        division: The division's code.

    Returns:
        The rows, each with ``pulled``. The list is empty when the table doesn't exist.
    """
    path = _file(root, table, division)
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")  # pragma: no mutate (a codec's case)
    return [json.loads(line) for line in text.splitlines()]


def save(root: Path, table: str, division: str, found: list[dict[str, Any]],
         pulled: datetime) -> int:  # fmt: skip
    """Keep one pull's rows in one of a division's tables, after the earlier pulls.

    The odds table keeps every row, so that it has each quote that the tick saw. The scores
    table keeps a match only once.

    Args:
        root: The store's root: the Volume's mount, or a local folder.
        table: :data:`ODDS` or :data:`SCORES`.
        division: The division's code.
        found: The rows, from :func:`quotes` or :func:`results`.
        pulled: When they were pulled, with a time zone.

    Returns:
        How many rows were kept.

    Raises:
        ValueError: ``pulled`` has no time zone.
    """
    if pulled.tzinfo is None:
        raise ValueError("pulled needs a time zone")
    path = _file(root, table, division)
    with hold_file(path):  # a second writer would lose this one's rows
        known = {r["id"] for r in read(root, table, division)} if table == SCORES else set()
        new = [{**r, "pulled": pulled.isoformat()} for r in found if r["id"] not in known]
        if new:
            # pragma: no mutate, equivalent: ASCII JSON, any UTF-8 codec
            existing = path.read_text("utf-8") if path.is_file() else ""  # pragma: no mutate
            added = "".join(json.dumps(r, sort_keys=True) + "\n" for r in new)
            write_atomic(path, existing + added)
    return len(new)
