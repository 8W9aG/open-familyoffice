"""Tests for Kalshi's order books at the paper trade's decisions (#3725)."""

# Reads data: units

from __future__ import annotations

import json
import sys
import urllib.parse
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from open_familyoffice import tick
from open_familyoffice.betting import betting, contract_paper
from open_familyoffice.data import kalshi_matches as km
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import kalshi
from open_familyoffice.fees.rules import kalshi as fee
from open_familyoffice.paper_trading import kalshi_books as kb
from open_familyoffice.store.store import Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import kalshi_books_report as report  # noqa: E402

NOW = datetime(2026, 12, 18, 17, 7, tzinfo=UTC)
READ = NOW + timedelta(minutes=2)
SID = "dispersion-test"
KEY = "kalshi-matches/D1/books"


def _registry(status: str = "live", tickers: tuple[str, ...] = ("D1",), more: int = 0) -> Registry:
    ds = Dataset("football-data", "football-data", "Matches", "football-data.co.uk",
                 "https://www.football-data.co.uk/data.php", "free", ("daily",), "free",
                 "derived")  # fmt: skip
    found = {t: Ticker(t, t, "sports betting", "f", True, "EUR", (Source("football-data", t),))
             for t in tickers}  # fmt: skip
    units = [Strategy(f"{SID}{i or ''}", "Test", "A test betting rule.", "quarterly", status,
                      tickers, (), {}, benchmark="cash") for i in range(more + 1)]  # fmt: skip
    return Registry({"football-data": ds}, found, {s.id: s for s in units}, {})


def _match(eid: str = "m1", home: str = "Borussia Dortmund", away: str = "FSV Mainz 05",
           kickoff: str = "2026-12-19T17:30:00Z") -> dict[str, Any]:  # fmt: skip
    return {"id": eid, "home": home, "away": away, "kickoff": kickoff, "books": {}}


def _bet(eid: str = "m1", outcome: str = "H", odds: float = 2.5) -> dict[str, Any]:
    return {"event": eid, "division": "D1", "kickoff": "2026-12-19T17:30:00Z", "home": "Dortmund",
            "away": "Mainz", "outcome": outcome, "bookmaker": "WH", "odds": odds, "stake": 1.0,
            "share": 0.01}  # fmt: skip


def _decide(store: Store, matches: list[dict[str, Any]], at: datetime = NOW,
            bets: list[dict[str, Any]] | None = None, unit: str = SID) -> None:  # fmt: skip
    store.act_bets("strategies", unit, at, bets or [], [m["id"] for m in matches], [], [])


def _market(code: str, name: str, event: str = "26DEC19BVBM05") -> dict[str, Any]:
    ticker = f"KXBUNDESLIGAGAME-{event}"
    return {"ticker": f"{ticker}-{code}", "event_ticker": ticker, "yes_sub_title": name}


def _event(event: str = "26DEC19BVBM05", home: str = "Dortmund",
           away: str = "Mainz") -> list[dict[str, Any]]:  # fmt: skip
    return [_market("1", f"{home} wins", event), _market("2", f"{away} wins", event),
            _market("TIE", "Tie", event)]  # fmt: skip


class Venue:
    """A fake Kalshi: the open markets of a division, and one order book for each."""

    def __init__(self, markets: list[dict[str, Any]], fail: bool = False) -> None:
        self.markets, self.fail, self.asked = markets, fail, []
        self.lost: set[str] = set()  # the contracts whose book a reply lacks

    def __call__(self, url: str) -> Any:
        parsed = urllib.parse.urlsplit(url)
        query = urllib.parse.parse_qs(parsed.query)
        self.asked.append((parsed.path.rsplit("/", 1)[1], query))
        if self.fail:
            raise OSError("down")
        if parsed.path.endswith("/trade-api/v2/markets"):
            return {"markets": self.markets, "cursor": ""}
        assert parsed.path.endswith("/trade-api/v2/markets/orderbooks")
        assert len(query["tickers"]) <= 100  # Kalshi answers 400 to more
        return {"orderbooks": [{"ticker": t, "orderbook_fp": {
            "yes_dollars": [["0.3000", "10.00"], ["0.3800", "5.00"]],
            "no_dollars": [["0.5000", "7000.00"], ["0.6000", "500.00"]]}}
            for t in query["tickers"] if t not in self.lost]}  # fmt: skip


def _pull(store: Store, venue: Venue, now: datetime = NOW,
          registry: Registry | None = None) -> dict[str, str]:  # fmt: skip
    return kb.pull(registry or _registry(), store, now, venue, lambda: READ)


# Real names: The Odds API's, Kalshi's, and football-data's, from 2026-12-20.
@pytest.mark.parametrize(
    ("name", "known", "expected"),
    [
        ("Manchester City", ["Manchester City", "Man Utd"], "Man City"),  # one name at both
        ("Nottingham Forest", ["Nottingham", "Fulham"], "Nott'm Forest"),
        ("Queens Park Rangers", ["QPR", "Burnley"], "QPR"),  # no word in common
        ("Sheffield United", ["Sheffield United", "Sheffield"], "Sheffield United"),  # exact first
        ("Inter Milan", ["AC Milan", "Inter"], "Inter"),  # "Milan" fits too
        ("Inter Milan", ["AC Milan", "Milan"], None),  # an alias never fits by its words
        ("AC Milan", ["AC Milan", "Inter"], "AC Milan"),
        ("Athletic Bilbao", ["Bilbao", "Atletico"], "Ath Bilbao"),
        ("Atlético Madrid", ["Atletico", "Real Madrid"], "Ath Madrid"),
        ("Borussia Monchengladbach", ["M´gladbach", "Dortmund"], "M'gladbach"),
        ("FSV Mainz 05", ["Mainz", "Dortmund"], "Mainz"),  # Kalshi's words are in ours
        ("Málaga", ["Malaga", "Elche"], "Malaga"),  # accents
        ("Newcastle", ["Newcastle United", "Leeds"], "Newcastle United"),  # ours are in Kalshi's
        ("Olympiakos Piraeus", ["Olympiacos", "AEK Athens"], "Olympiakos"),  # football-data's fits
        ("Iraklis FC", ["POT Iraklis", "Kalamata"], "Iraklis"),
        ("Levante", ["Levante", "Levante UD"], "Levante"),  # two names of one club
        ("Levante Valencia", ["Levante", "Levante UD"], "Levante"),
        ("Sheffield", ["Sheffield United", "Sheffield Wednesday"], None),  # two clubs fit
        ("Elversberg", ["Mainz", "Dortmund"], None),
        ("Elversberg", [], None),
    ],
)
def test_a_club_is_found_by_its_name_or_its_words(
    name: str, known: list[str], expected: str | None
) -> None:
    assert kb.club(name, known) == expected


def test_a_match_is_found_by_both_clubs_the_tie_and_the_day() -> None:
    other = _event("26DEC19RBLS04", "Leipzig", "Schalke")
    found = kb.find(_match(), other + _event())
    event = "KXBUNDESLIGAGAME-26DEC19BVBM05"
    assert found == {"H": f"{event}-1", "D": f"{event}-TIE", "A": f"{event}-2"}
    # The sides come from the odds table, whatever Kalshi's order.
    swapped = kb.find(_match(home="FSV Mainz 05", away="Borussia Dortmund"), iter(_event()))
    assert swapped == {"H": f"{event}-2", "D": f"{event}-TIE", "A": f"{event}-1"}
    # Kalshi's own name of a club differs from football-data's.
    bremen = kb.find(_match(home="Werder Bremen"), _event(home="Bremen"))
    assert bremen is not None and bremen["H"] == f"{event}-1"


@pytest.mark.parametrize(
    ("event", "fits"),
    [("26DEC18X", True), ("26DEC20X", True), ("26DEC17X", False), ("26DEC21X", False)],
)
def test_an_event_fits_within_a_day_of_the_kick_off(event: str, fits: bool) -> None:
    assert (kb.find(_match(), _event(event)) is not None) == fits


def test_the_day_of_a_kick_off_is_its_day_in_utc() -> None:
    late = _match(kickoff="2026-12-19T23:30:00-05:00")  # 20 December in UTC
    assert kb.find(late, _event("26DEC21X")) is not None
    assert kb.find(late, _event("26DEC18X")) is None


@pytest.mark.parametrize(
    ("home", "away", "markets"),
    [
        ("Borussia Dortmund", "FSV Mainz 05", []),
        ("Elversberg", "FSV Mainz 05", _event()),  # no such club
        ("Borussia Dortmund", "Elversberg", _event()),
        ("Borussia Dortmund", "FSV Mainz 05", _event()[:2]),  # no tie
        ("Borussia Dortmund", "FSV Mainz 05", _event() + _event("26DEC20X")),  # two events
    ],
)
def test_a_match_without_one_event_is_not_guessed(
    home: str, away: str, markets: list[dict[str, Any]]
) -> None:
    assert kb.find(_match(home=home, away=away), markets) is None


def test_the_asks_of_a_contract_are_the_bids_on_no() -> None:
    no = [[f"{p / 100:.4f}", "10.00"] for p in range(1, 31)] + [["0.6000", "2.50"]]
    found = kb.side("T", {"yes_dollars": [["0.3000", "10.00"], ["0.3800", "5.00"]],
                          "no_dollars": no})  # fmt: skip
    assert found["ticker"] == "T"
    assert (found["bid"], found["ask"], found["size"]) == (0.38, 0.4, 2.5)
    assert len(found["asks"]) == kb.LEVELS == 20
    assert found["asks"][:2] == [[0.4, 2.5], [0.7, 10.0]]  # best first
    fine = kb.side("T", {"no_dollars": [["0.12342", "1.00"]]})
    assert fine["ask"] == 0.8766  # an ask keeps four decimals, as Kalshi's prices have
    empty = {"ticker": "T", "bid": None, "ask": None, "size": 0.0, "asks": []}
    assert kb.side("T", {"yes_dollars": [], "no_dollars": []}) == empty
    assert kb.side("T", {"yes_dollars": None}) == empty


@pytest.mark.parametrize("bad", [
    ["1.0000", "5.00"], ["0.0000", "5.00"], ["-0.1000", "5.00"], ["1.1000", "5.00"],
    ["NaN", "5.00"], ["Infinity", "5.00"], ["0.7000", "NaN"], ["0.7000", "Infinity"],
    ["0.7000", "0.00"], ["0.7000", "-1.00"], ["0.99999", "5.00"],
])  # fmt: skip
def test_a_level_that_no_one_can_trade_is_left_out(bad: list[str]) -> None:
    good = [["0.6000", "2.50"]]
    found = kb.side("T", {"yes_dollars": good, "no_dollars": [bad, *good]})
    assert (found["bid"], found["ask"], found["size"]) == (0.6, 0.4, 2.5)
    assert found["asks"] == [[0.4, 2.5]]
    if bad[0] != "0.99999":  # as a bid it is a price, but its ask rounds to 0
        assert kb.side("T", {"yes_dollars": [bad, *good]})["bid"] == 0.6
    assert kb.fill(found["asks"], 1.0) is not None


def test_a_decided_match_gets_one_row_with_its_books(tmp_path: Path) -> None:
    store, venue = Store(tmp_path), Venue(_event())
    absent = _match("m2", "VfB Stuttgart", "Augsburg")
    odds_api.save(tmp_path, odds_api.ODDS, "D1", [_match(), absent, _match("m3")], NOW)
    _decide(store, [_match(), absent])  # m3 is not decided
    assert _pull(store, venue) == {KEY: "ok"}
    first, second = kb.read_rows(tmp_path, "D1")
    event = "KXBUNDESLIGAGAME-26DEC19BVBM05"
    assert {k: v for k, v in first.items() if k != "books"} == {
        "id": "m1", "kickoff": "2026-12-19T17:30:00Z", "home": "Borussia Dortmund",
        "away": "FSV Mainz 05", "decided": NOW.isoformat(), "read": READ.isoformat(),
        "why": None}  # fmt: skip
    assert first["books"]["D"] == {"ticker": f"{event}-TIE", "bid": 0.38, "ask": 0.4, "size": 500.0,
                                   "asks": [[0.4, 500.0], [0.5, 7000.0]]}  # fmt: skip
    assert [first["books"][o]["ticker"] for o in "HA"] == [f"{event}-1", f"{event}-2"]
    assert (second["id"], second["why"], second["books"]) == ("m2", "no open event", {})
    line = (tmp_path / "kalshi_books" / "D1.jsonl").read_text().splitlines()[0]
    assert line == json.dumps(first, sort_keys=True)
    # One list of the open markets, and one request for the books.
    assert [path for path, _ in venue.asked] == ["markets", "orderbooks"]
    assert venue.asked[0][1] == {"series_ticker": ["KXBUNDESLIGAGAME"], "limit": ["1000"],
                                 "status": ["open"]}  # fmt: skip
    logged = store.pulls()[-1]
    assert (logged["at"], logged["dataset"], logged["symbol"], logged["status"], logged["new"]) == (
        NOW.isoformat(), "kalshi-matches", "D1/books", "ok", 2)  # fmt: skip
    # The next tick has nothing to read.
    assert _pull(store, venue, NOW + timedelta(hours=1)) == {}
    assert len(venue.asked) == 2
    # A later decision adds its row after the first ones.
    later = NOW + timedelta(hours=1)
    odds_api.save(tmp_path, odds_api.ODDS, "D1", [_match("m4")], later)
    _decide(store, [_match("m4")], later)
    assert _pull(store, venue, later) == {KEY: "ok"}
    assert [r["id"] for r in kb.read_rows(tmp_path, "D1")] == ["m1", "m2", "m4"]


def test_matches_with_no_event_ask_for_no_book(tmp_path: Path) -> None:
    store, venue = Store(tmp_path), Venue([])
    odds_api.save(tmp_path, odds_api.ODDS, "D1", [_match()], NOW)
    _decide(store, [_match()])
    assert _pull(store, venue) == {KEY: "ok"}
    assert [path for path, _ in venue.asked] == ["markets"]
    [row] = kb.read_rows(tmp_path, "D1")
    assert (row["why"], row["read"]) == (kb.NO_EVENT, READ.isoformat())


def test_a_big_round_is_read_in_requests_of_at_most_100_books() -> None:
    found: list[dict[str, Any]] = []
    matches = []
    for i in range(34):  # 102 books
        home, away = f"home{i}", f"away{i}"
        found += _event(f"26DEC19N{i}", home, away)
        matches.append({**_match(f"m{i}", home, away), "decided": NOW.isoformat()})
    venue = Venue(found)
    before = datetime.now(UTC)
    rows = kb.record("D1", matches, venue)
    assert [len(q["tickers"]) for path, q in venue.asked if path == "orderbooks"] == [99, 3]
    assert [r["id"] for r in rows] == [m["id"] for m in matches]
    assert all(r["why"] is None and len(r["books"]) == 3 for r in rows)
    # The default clock is the machine's, in UTC.
    read = datetime.fromisoformat(rows[0]["read"])
    assert read.utcoffset() == timedelta(0)
    assert before <= read <= datetime.now(UTC)


def test_a_failed_read_is_logged_and_tried_again_for_three_hours(tmp_path: Path) -> None:
    store = Store(tmp_path)
    odds_api.save(tmp_path, odds_api.ODDS, "D1", [_match()], NOW)
    _decide(store, [_match()])
    assert _pull(store, Venue([], fail=True)) == {KEY: "error: OSError: down"}
    assert (store.pulls()[-1]["status"], store.pulls()[-1]["new"]) == ("error: OSError: down", 0)
    assert kb.read_rows(tmp_path, "D1") == []
    late = NOW + timedelta(hours=3)
    assert _pull(store, Venue(_event()), late + timedelta(seconds=1)) == {}  # too late
    assert _pull(store, Venue(_event()), late) == {KEY: "ok"}
    assert kb.read_rows(tmp_path, "D1")[0]["decided"] == NOW.isoformat()  # not the read's time


def test_a_match_with_a_missing_book_is_tried_again_and_the_others_are_kept(
    tmp_path: Path,
) -> None:  # fmt: skip  (#3846)
    other = "26DEC19VFBFCA"
    store, venue = Store(tmp_path), Venue(_event() + _event(other, "Stuttgart", "Augsburg"))
    matches = [_match(), _match("m2", "VfB Stuttgart", "Augsburg")]
    odds_api.save(tmp_path, odds_api.ODDS, "D1", matches, NOW)
    _decide(store, matches)
    venue.lost = {"KXBUNDESLIGAGAME-26DEC19BVBM05-TIE"}
    status = "no order book for 1 of 2 matches"
    assert _pull(store, venue) == {KEY: status}
    assert (store.pulls()[-1]["status"], store.pulls()[-1]["new"]) == (status, 1)
    assert [r["id"] for r in kb.read_rows(tmp_path, "D1")] == ["m2"]
    venue.lost = set()
    assert _pull(store, venue, NOW + timedelta(hours=1)) == {KEY: "ok"}
    assert [r["id"] for r in kb.read_rows(tmp_path, "D1")] == ["m2", "m1"]


def test_a_stored_row_that_can_t_be_read_doesn_t_stop_the_tick(tmp_path: Path) -> None:  # #4522
    store = Store(tmp_path)
    bad = _match() | {"kickoff": "x" * 400}
    odds_api.save(tmp_path, odds_api.ODDS, "D1", [bad], NOW)
    _decide(store, [bad])
    got = _pull(store, Venue(_event()))
    ((key, status),) = got.items()
    assert key == "kalshi-matches/books" and len(status) == 300
    assert status.startswith("error: ValueError: Invalid isoformat string: 'xxx")
    logged = store.pulls()[-1]
    assert (logged["dataset"], logged["symbol"]) == ("kalshi-matches", "books")
    assert logged["status"] == status and logged["at"] == NOW.isoformat()


def test_a_long_error_is_cut(tmp_path: Path) -> None:
    def broken(_url: str) -> Any:
        raise OSError("x" * 400)

    store = Store(tmp_path)
    odds_api.save(tmp_path, odds_api.ODDS, "D1", [_match()], NOW)
    _decide(store, [_match()])
    assert len(kb.pull(_registry(), store, NOW, broken)[KEY]) == 300


def test_only_a_live_strategy_s_match_before_its_kick_off_is_read(tmp_path: Path) -> None:
    store = Store(tmp_path)
    started = _match("gone", kickoff=NOW.isoformat())
    odds_api.save(tmp_path, odds_api.ODDS, "D1", [_match(), started], NOW)
    _decide(store, [_match(), started])
    assert kb.pending(_registry("prelive"), store, NOW) == {}
    found = kb.pending(_registry(), store, NOW)
    assert [m["id"] for m in found["D1"]] == ["m1"]
    # Kalshi has no series of Portugal's league, so its matches are not read.
    odds_api.save(tmp_path, odds_api.ODDS, "P1", [_match()], NOW)
    assert list(kb.pending(_registry(tickers=("P1", "D1")), store, NOW)) == ["D1"]
    assert "P1" not in km.SERIES


def test_every_live_strategy_s_divisions_are_read(tmp_path: Path) -> None:
    store, registry = Store(tmp_path), _registry(tickers=("D1", "E0"), more=2)
    units = list(registry.strategies.values())
    units[0] = replace(units[0], status="prelive")  # it comes first, and stops nothing
    units[1] = replace(units[1], tickers=("D1",))
    units[2] = replace(units[2], tickers=("E0",))
    registry = replace(registry, strategies={s.id: s for s in units})
    for division, eid, unit in (("D1", "m1", units[1].id), ("E0", "m2", units[2].id)):
        odds_api.save(tmp_path, odds_api.ODDS, division, [_match(eid)], NOW)
        _decide(store, [_match(eid)], unit=unit)
    found = kb.pending(registry, store, NOW)
    assert {d: [m["id"] for m in ms] for d, ms in found.items()} == {"D1": ["m1"], "E0": ["m2"]}


def test_a_match_is_read_from_the_quote_that_its_first_decision_used(tmp_path: Path) -> None:
    store, registry = Store(tmp_path), _registry(more=1)
    later = NOW + timedelta(hours=1)
    odds_api.save(tmp_path, odds_api.ODDS, "D1", [_match()], NOW)
    odds_api.save(tmp_path, odds_api.ODDS, "D1", [_match()], later)
    _decide(store, [_match()])
    _decide(store, [_match()], later, unit=f"{SID}1")
    [found] = kb.pending(registry, store, later)["D1"]  # two strategies share one row
    assert (found["decided"], found["pulled"]) == (NOW.isoformat(), NOW.isoformat())


def test_an_order_takes_the_asks_best_first_and_pays_the_fee() -> None:
    asks = [[0.4, 500.0], [0.5, 7000.0]]
    # USD 200 at 40 cents, and USD 800 at 50 cents.
    fees = fee(0.4, 500, False) + fee(0.5, 1600, False)
    assert kb.fill(asks) == pytest.approx(2100 / (1000 + fees))
    assert kb.fill(asks, 200) == pytest.approx(500 / (200 + fee(0.4, 500, False)))
    assert kb.fill([[0.4, 500.0], [0.5, 1599.0]]) is None  # USD 0.50 short
    assert kb.fill([]) is None


def _row(eid: str, asks: list[list[float]], why: str | None = None) -> dict[str, Any]:
    book = {"ticker": "T", "bid": 0.3, "ask": asks[0][0] if asks else None,
            "size": asks[0][1] if asks else 0.0, "asks": asks}  # fmt: skip
    return {"id": eid, "decided": NOW.isoformat(), "read": READ.isoformat(), "why": why,
            "books": {} if why else {"H": book}}  # fmt: skip


def test_each_bet_stands_beside_kalshi_s_price() -> None:
    ledger = [{"at": NOW.isoformat(), "bets": [_bet("m1"), _bet("m2"), _bet("none")]}]
    first, second = kb.compare(ledger, [_row("m1", [[0.4, 500.0], [0.5, 7000.0]]),
                                        _row("m2", [], "no open event")])  # fmt: skip
    assert first == {
        "event": "m1", "home": "Dortmund", "away": "Mainz", "outcome": "H", "bookmaker": "WH",
        "odds": 2.5, "decided": NOW.isoformat(), "read": READ.isoformat(), "why": None,
        "ask": 0.4, "size": 500.0, "kalshi": km.net_odds(0.4), "offered": 200.0,
        "filled": kb.fill([[0.4, 500.0], [0.5, 7000.0]])}  # fmt: skip
    assert second["why"] == "no open event"
    assert [second[k] for k in ("ask", "size", "kalshi", "offered", "filled")] == [None] * 5


def test_the_numbers_count_the_offers_and_the_size() -> None:
    ledger = [{"at": NOW.isoformat(), "bets": [
        _bet("m1", odds=2.5), _bet("m2", odds=2.0), _bet("m3", odds=3.5), _bet("m4")]}]  # fmt: skip
    rows = [_row("m1", [[0.4, 2500.0]]), _row("m2", [[0.4, 500.0], [0.5, 7000.0]]),
            _row("m3", [[0.4, 10.0]]), _row("m4", [])]  # fmt: skip
    theirs = km.net_odds(0.4)
    assert theirs is not None and 2.0 < theirs < 2.5
    assert kb.numbers(ledger, rows) == [
        ("Bets with an offer on Kalshi at the decision", "3 of 4"),
        ("Mean odds of these bets, at the bookmaker and on Kalshi after its fee",
         f"2.67 and {theirs:.2f} (Kalshi better on 1)"),
        ("Bets with USD 1,000 on offer on Kalshi", "1 at the best ask, 2 over the 20 best asks"),
    ]  # fmt: skip
    assert kb.numbers(ledger, [_row("m4", [])]) == [
        ("Bets with an offer on Kalshi at the decision", "0 of 1")]  # fmt: skip
    assert kb.numbers(ledger, []) == [] == kb.numbers([], rows)
    level = [{"at": NOW.isoformat(), "bets": [_bet("m1", odds=theirs)]}]  # the same odds at both
    assert "(Kalshi better on 0)" in kb.numbers(level, rows)[1][1]


def test_rows_are_kept_in_a_store_that_has_no_folder_yet(tmp_path: Path) -> None:
    kb.save(tmp_path / "new", "D1", [{"id": "m1"}])
    assert kb.read_rows(tmp_path / "new", "D1") == [{"id": "m1"}]


def test_the_paper_part_has_both_prices(tmp_path: Path) -> None:
    store, registry = Store(tmp_path), _registry()
    returns = [[f"2026-12-{d}T00:00:00+00:00", r, 0.0, 0.0]
               for d, r in ((19, 0.0), (20, 0.01), (21, -0.01), (22, 0.0))]  # fmt: skip
    store.act_bets("strategies", SID, NOW, [_bet()], ["m1"], [], returns)
    kb.save(tmp_path, "D1", [_row("m1", [[0.4, 2500.0]])])
    part = contract_paper.paper(registry, "strategies", registry.strategies[SID], store, None)
    assert part is not None
    assert part.numbers[-3] == ("Bets with an offer on Kalshi at the decision", "1 of 1")


def test_a_price_strategy_s_paper_part_gets_the_bill_rate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    unit = replace(_registry().strategies[SID], tickers=())
    monkeypatch.setattr(betting, "is_betting", lambda *_a: False)
    monkeypatch.setattr(contract_paper.event_replay, "is_contracts", lambda *_a: False)
    monkeypatch.setattr(Store, "records", lambda _self, source: [source])
    monkeypatch.setattr(contract_paper.tearsheet, "paper", lambda *a: a)
    found: Any = contract_paper.paper(_registry(), "strategies", unit, Store(tmp_path), None)
    assert found == ([], None, [contract_paper.RISK_FREE])


def test_the_tick_reads_the_books_after_its_decisions_are_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def step(_history: Any, upcoming: Any, _params: Any, state: Any) -> Any:
        return [betting.Forecast(m.key, (0.5, 0.3, 0.2), ()) for m in upcoming], state

    def odds(url: str, _query: Any) -> Any:
        prices = [{"name": "Borussia Dortmund", "price": 2.0}, {"name": "Draw", "price": 4.0},
                  {"name": "FSV Mainz 05", "price": 5.0}]  # fmt: skip
        return [{"id": "m1", "commence_time": "2026-12-19T14:30:00Z",
                 "home_team": "Borussia Dortmund", "away_team": "FSV Mainz 05",
                 "bookmakers": [{"key": "pinnacle",
                                 "markets": [{"key": "h2h", "outcomes": prices}]}]}]  # fmt: skip

    monkeypatch.setattr(betting, "step_for", lambda s: step)
    monkeypatch.setattr(betting, "load_matches", lambda *_a: [])
    store, venue, asked = Store(tmp_path), Venue(_event()), []
    found = tick.run(_registry(), store, NOW, {}, odds=odds, books=venue,
                     checkpoint=lambda: asked.append(len(venue.asked)))  # fmt: skip
    assert found.actions == {f"strategies/{SID}": "acted"}
    assert found.pulls[KEY] == "ok"
    assert asked == [0] and len(venue.asked) == 2  # no request before the checkpoint
    assert [r["id"] for r in kb.read_rows(tmp_path, "D1")] == ["m1"]


def test_every_market_of_a_series_is_listed_unless_only_the_open_ones_are_wanted() -> None:
    venue = Venue(_event())
    assert len(kalshi.series_markets("KXBUNDESLIGAGAME", venue, only_open=True)) == 3
    assert len(venue.asked) == 1 and venue.asked[0][1]["status"] == ["open"]


def test_the_report_prints_each_bet_and_the_matches_found(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    store = Store(tmp_path)
    store.act_bets("strategies", report.STRATEGY, NOW, [_bet()], ["m1"], [], [])
    kb.save(tmp_path, "D1", [_row("m1", [[0.4, 2500.0]]), _row("m2", [], "no open event")])
    report.main([str(tmp_path)])
    bet, last = capsys.readouterr().out.splitlines()
    assert json.loads(bet)["offered"] == 1000.0
    assert last == "1 of 2 decided matches had an event on Kalshi"
