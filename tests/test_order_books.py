"""Tests for the hourly snapshots of three venues' order books (#2648)."""

# Reads data: units

from __future__ import annotations

import gzip
import json
import time
import urllib.error
import urllib.parse
from datetime import UTC, date, datetime, timedelta, timezone
from typing import Any

import pytest

from open_familyoffice import units
from open_familyoffice.data.markets import coinbase, kalshi, polymarket
from open_familyoffice.order_books import snapshots, venues
from open_familyoffice.storage.pull_holes import stale
from open_familyoffice.store.store import Store
from open_familyoffice.units import Registry, Source, Strategy, Ticker

NOW = datetime(2026, 12, 28, 8, 7, tzinfo=UTC)
READ = NOW + timedelta(seconds=30)
STAMP = "2026-12-28T08:07:30+00:00"


def clock() -> datetime:
    return READ


def missing(url: str, code: int = 404) -> urllib.error.HTTPError:
    return urllib.error.HTTPError(url, code, "no", {}, None)  # type: ignore[arg-type]


@pytest.fixture(autouse=True)
def _fresh():
    coinbase.clear()
    yield
    coinbase.clear()


class Coinbase:
    """A fake Coinbase: each product's status, and its book, None for a 404."""

    def __init__(self, books: dict[str, Any], delisted: tuple[str, ...] = ()) -> None:
        self.books, self.delisted, self.asked = books, delisted, []

    def __call__(self, url: str) -> Any:
        if url == "https://api.exchange.coinbase.com/products":
            return [{"id": p, "status": "delisted" if p in self.delisted else "online"}
                    for p in (*self.books, *self.delisted)]  # fmt: skip
        self.asked.append(url)
        product = url.removeprefix("https://api.exchange.coinbase.com/products/")
        assert product.endswith("/book?level=2")
        book = self.books[product.removesuffix("/book?level=2")]
        if isinstance(book, Exception):
            raise book
        return book


def cb_book(bids: list[Any], asks: list[Any]) -> dict[str, Any]:
    return {"bids": bids, "asks": asks, "time": "2026-12-28T08:07:29Z"}


def test_a_coinbase_row_has_the_best_levels_and_the_depth_of_the_whole_book():
    bids = [["100", "1", 1], ["99.9", "2", 3], ["94", "7", 1], ["0", "5", 1], ["98", "nan", 1]]
    asks = [["100.2", "4", 1], ["101", "inf", 1], ["103", "3", 1]]
    read = Coinbase({"BTC-USD": cb_book(bids, asks)})
    [(symbol, row)] = venues.coinbase_books(["BTC-USD"], read, clock)
    assert symbol == "BTC-USD"
    depth = row.pop("depth")
    assert row == {"symbol": "BTC-USD", "read": STAMP, "at": "2026-12-28T08:07:29Z",
                   "bids": [[100, 1], [99.9, 2], [94, 7]], "asks": [[100.2, 4], [103, 3]],
                   "levels": [3, 2]}  # fmt: skip
    # The mid price is 100.1, so 0.1% is 0.1001 away, 0.25% is 0.25025 and 5% is 5.005.
    assert depth["bids"] == [pytest.approx(x) for x in (
        [1, 100], [3, 299.8], [3, 299.8], [3, 299.8], [3, 299.8], [3, 299.8])]  # fmt: skip
    assert depth["asks"] == [pytest.approx(x) for x in (
        [4, 400.8], [4, 400.8], [4, 400.8], [4, 400.8], [4, 400.8], [7, 709.8])]  # fmt: skip


def test_a_level_exactly_at_a_band_counts_and_an_empty_side_has_no_depth():
    # The mid price is 128, and 1% of it is 1.28. The bid at 96 is 25% away.
    found = venues.depth([[96.0, 2.0], [127.0, 1.0]], [[129.0, 1.0]])
    assert found["bids"][2:4] == [[0.0, 0.0], [1.0, 127.0]]
    assert venues.depth([[95.0, 1.0]], [[105.0, 2.0]]) == {
        "bids": [[0.0, 0.0]] * 5 + [[1.0, 95.0]], "asks": [[0.0, 0.0]] * 5 + [[2.0, 210.0]]
    }  # fmt: skip
    assert venues.depth([], [[1.0, 1.0]]) is None
    assert venues.depth([[1.0, 1.0]], []) is None


def test_a_row_keeps_fifty_levels_best_first_and_counts_them_all():
    bids = [[str(p), "1", 1] for p in range(1, 61)]
    asks = [[str(p), "1", 1] for p in range(160, 100, -1)]
    read = Coinbase({"X-USD": cb_book(bids, asks)})
    [(_, row)] = venues.coinbase_books(["X-USD"], read, clock)
    assert [p for p, _ in row["bids"]] == list(range(60, 10, -1))
    assert [p for p, _ in row["asks"]] == list(range(101, 151))
    assert row["levels"] == [60, 60]


def test_coinbase_skips_a_delisted_product_and_goes_on_after_a_missing_book():
    read = Coinbase({"A-USD": missing("a"), "B-USD": cb_book([], [])}, delisted=("OLD-USD",))
    found = list(venues.coinbase_books(["OLD-USD", "A-USD", "B-USD"], read, clock))
    assert found == [("A-USD", None), ("B-USD", {
        "symbol": "B-USD", "read": STAMP, "at": "2026-12-28T08:07:29Z", "bids": [], "asks": [],
        "levels": [0, 0], "depth": None})]  # fmt: skip
    assert len(read.asked) == 2


def test_each_book_that_is_read_alone_is_a_step_of_the_progress(monkeypatch):
    bars: list[list[Any]] = []

    class Bar:
        def __init__(self, what: str, total: int) -> None:
            self.bar = [what, total, 0]
            bars.append(self.bar)

        def step(self) -> None:
            self.bar[2] += 1

    monkeypatch.setattr(venues, "Progress", Bar)
    coins = Coinbase({"A-USD": missing("a"), "B-USD": cb_book([], [])}, delisted=("OLD-USD",))
    list(venues.coinbase_books(["OLD-USD", "A-USD", "B-USD"], coins, clock))
    list(venues.polymarket_books(["series:btc"], _reads()["polymarket"], clock))
    assert bars == [["Coinbase order books", 2, 2], ["Polymarket order books", 1, 1]]


def test_an_error_that_is_not_a_missing_book_is_raised():
    read = Coinbase({"A-USD": missing("a", 503)})
    with pytest.raises(urllib.error.HTTPError, match="503"):
        list(venues.coinbase_books(["A-USD"], read, clock))


class Kalshi:
    """A fake Kalshi: the open markets of each series. A ticker in ``lost`` has no book."""

    def __init__(self, series: dict[str, list[str]], lost: tuple[str, ...] = ()) -> None:
        self.series, self.lost, self.batches = series, lost, []

    def __call__(self, url: str) -> Any:
        path, _, query = url.removeprefix(kalshi.URL).partition("?")
        asked = urllib.parse.parse_qs(query)
        if path == "/markets":
            assert asked["status"] == ["open"]
            return {"markets": [{"ticker": t} for t in self.series[asked["series_ticker"][0]]]}
        assert path == "/markets/orderbooks"
        self.batches.append(asked["tickers"])
        book = {"yes_dollars": [["0.0100", "5.00"], ["0.4000", "7.00"]],
                "no_dollars": [["0.1000", "3.00"], ["0.5500", "2.00"]]}  # fmt: skip
        return {"orderbooks": [{"ticker": t, "orderbook_fp": book}
                               for t in asked["tickers"] if t not in self.lost]}  # fmt: skip


def test_a_kalshi_row_is_the_book_of_yes():
    read = Kalshi({"KXFED": ["KXFED-A"], "KXGDP": ["KXGDP-B"]}, lost=("KXGDP-B",))
    found = dict(venues.kalshi_books(["KXFED", "KXGDP"], read, clock))
    assert found == {"KXGDP-B": None, "KXFED-A": {
        "symbol": "KXFED-A", "read": STAMP, "at": None, "bids": [[0.4, 7], [0.01, 5]],
        "asks": [[0.45, 2], [0.9, 3]], "levels": [2, 2]}}  # fmt: skip


def test_kalshi_reads_a_hundred_books_at_a_time():
    names = [f"KXFED-{i}" for i in range(201)]
    read = Kalshi({"KXFED": names})
    assert [s for s, _ in venues.kalshi_books(["KXFED"], read, clock)] == names
    assert [len(b) for b in read.batches] == [100, 100, 1]


def test_one_market_is_not_a_series():
    with pytest.raises(ValueError, match="^'KXFED-27APR' is not a Kalshi series$"):
        list(venues.kalshi_books(["KXFED", "KXFED-27APR"], Kalshi({}), clock))
    with pytest.raises(ValueError, match="^'0xab' is not a Polymarket series$"):
        list(venues.polymarket_books(["0xab"], lambda _: None, clock))


class Polymarket:
    """A fake Polymarket: one open event, whose markets are given with their books."""

    def __init__(self, markets: list[dict[str, Any]], books: dict[str, Any]) -> None:
        self.markets, self.books = markets, books

    def __call__(self, url: str) -> Any:
        base, _, query = url.partition("?")
        asked = urllib.parse.parse_qs(query)
        if base == polymarket.SERIES_URL:
            assert asked["slug"] == ["btc"]
            return [{"id": 7}]
        if base == polymarket.EVENTS_URL:
            assert (asked["series_id"], asked["closed"]) == (["7"], ["false"])
            return {"events": [{"markets": self.markets}]}
        assert base == "https://clob.polymarket.com/book"
        book = self.books[asked["token_id"][0]]
        if isinstance(book, Exception):
            raise book
        return book


def _contract(name: str, taking: bool = True) -> dict[str, Any]:
    return {"conditionId": name, "acceptingOrders": taking,
            "clobTokenIds": json.dumps([f"{name}-up", f"{name}-down"])}  # fmt: skip


def test_a_polymarket_row_is_the_first_outcome_s_book():
    book = {"timestamp": "1798445249500", "bids": [{"price": "0.01", "size": "9"},
                                                   {"price": "0.49", "size": "22"}],
            "asks": [{"price": "0.99", "size": "8"}, {"price": "0.51", "size": "27"}]}  # fmt: skip
    read = Polymarket([_contract("a", taking=False), _contract("b"), _contract("c")],
                      {"b-up": missing("b"), "c-up": book})  # fmt: skip
    assert list(venues.polymarket_books(["series:btc"], read, clock)) == [("b", None), ("c", {
        "symbol": "c", "read": STAMP, "at": "2026-12-28T08:07:29.500000+00:00",
        "bids": [[0.49, 22], [0.01, 9]], "asks": [[0.51, 27], [0.99, 8]],
        "levels": [2, 2]})]  # fmt: skip


def test_the_tick_reads_the_clock_and_each_venue_s_own_reader():
    readers = {"coinbase": coinbase.get, "kalshi": kalshi.get, "polymarket": polymarket.get}
    assert readers == snapshots.READS
    assert snapshots.BOOKS.keys() == snapshots.READS.keys()
    assert snapshots._utc().tzinfo is UTC


def _registry(status: str = "live", *more: Source) -> Registry:
    sources = {"BTC": Source("coinbase-exchange", "BTC-USD"), "FED": Source("kalshi", "KXFED"),
               "GDP": Source("kalshi", "KXGDP"), "PM": Source("polymarket", "series:btc"),
               "PMW": Source("polymarket-wallets", "series:btc"),
               "SPY": Source("yahoo-finance", "SPY")}  # fmt: skip
    kinds = {"BTC": "crypto", "SPY": "US stocks"}
    tickers = {t: Ticker(t, t, kinds.get(t, units.PREDICTION), "v", True, "USD",
                         (x, *(more if t == "FED" else ())))
               for t, x in sources.items()}  # fmt: skip
    held = {"fed": ("FED",), "pm": ("PM",), "pmw": ("PMW",), "stock": ("SPY",), "coin": ("BTC",)}
    found = {i: Strategy(i, i, "A test rule.", "daily", status, t, (), {}, benchmark="cash")
             for i, t in held.items()}  # fmt: skip
    return Registry({}, tickers, found, {})


@pytest.mark.parametrize("status", ["live", "prelive"])
def test_the_books_are_each_coin_and_each_series_that_an_active_strategy_trades(status):
    # No strategy trades KXGDP. The two Polymarket datasets name one series, read once.
    registry = _registry(status, Source("macro-calendar", "fomc"))
    assert snapshots.wanted(registry) == {"coinbase": ["BTC-USD"], "kalshi": ["KXFED"],
                                          "polymarket": ["series:btc"]}  # fmt: skip


def test_a_retired_strategy_s_series_has_no_snapshot():
    assert snapshots.wanted(_registry("retired")) == {"coinbase": ["BTC-USD"]}


def test_the_registry_s_books_have_a_reader_and_its_series_are_series():
    found = snapshots.wanted(units.load())
    assert found.keys() == snapshots.BOOKS.keys()
    assert "BTC-USD" in found["coinbase"]
    assert all(kalshi.is_series(s) for s in found["kalshi"])
    # Each is one of the kinds of series that the reader takes, not one market's condition id.
    assert {s.partition(":")[0] for s in found["polymarket"]} == {"series", "tag"}
    assert polymarket.SERIES.keys() == {"series", "tag"}
    assert snapshots.DATASET in units.load().datasets


def test_a_day_s_rows_are_added_to_its_file(tmp_path):
    day = date(2026, 12, 28)
    assert snapshots.read_rows(tmp_path, "kalshi", day) == []
    snapshots.save(tmp_path, "kalshi", day, [{"symbol": "a"}, {"symbol": "b"}])
    snapshots.save(tmp_path, "kalshi", day, [{"symbol": "c"}])
    path = tmp_path / "order_books" / "kalshi" / "2026-12-28.jsonl.gz"
    assert gzip.decompress(path.read_bytes()) == b'{"symbol":"a"}\n{"symbol":"b"}\n{"symbol":"c"}\n'
    assert [r["symbol"] for r in snapshots.read_rows(tmp_path, "kalshi", day)] == ["a", "b", "c"]
    assert snapshots.read_rows(tmp_path, "coinbase", day) == []


def _reads(**changed: Any) -> dict[str, Any]:
    level = [{"price": "0.5", "size": "1"}]
    book = {"timestamp": "1798445249500", "bids": level, "asks": []}
    return {"coinbase": Coinbase({"BTC-USD": cb_book([["1", "1", 1]], [["2", "1", 1]])}),
            "kalshi": Kalshi({"KXFED": ["KXFED-A", "KXFED-B"]}),
            "polymarket": Polymarket([_contract("c")], {"c-up": book})} | changed  # fmt: skip


def _logged(store: Store) -> dict[str, tuple[str, int]]:
    return {f"{p['dataset']}/{p['symbol']}": (p["status"], p["new"]) for p in store.pulls()}


@pytest.fixture
def _tokyo(monkeypatch):
    """The machine's own time zone, 9 hours ahead of UTC."""
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.mark.usefixtures("_tokyo")
def test_a_pull_keeps_and_logs_each_venue_s_books(tmp_path):
    # The tick's day in UTC names the file: 00:07 on the 29th in Berlin is still the 28th.
    late = datetime(2026, 12, 29, 0, 7, tzinfo=timezone(timedelta(hours=1)))
    store = Store(tmp_path)
    found = snapshots.pull(_registry(), store, late, _reads(), clock)
    assert found == {"order-books/coinbase": "ok", "order-books/kalshi": "ok",
                     "order-books/polymarket": "ok"}  # fmt: skip
    assert _logged(store) == {"order-books/coinbase": ("ok", 1), "order-books/kalshi": ("ok", 2),
                              "order-books/polymarket": ("ok", 1)}  # fmt: skip
    rows = snapshots.read_rows(tmp_path, "kalshi", date(2026, 12, 28))
    assert [(r["symbol"], r["read"]) for r in rows] == [("KXFED-A", STAMP), ("KXFED-B", STAMP)]


def test_a_failed_venue_keeps_what_it_read_and_the_others_go_on(tmp_path):
    coins = Coinbase({"BTC-USD": cb_book([], []), "ETH-USD": missing("e", 503)})
    registry = _registry()
    registry.tickers["ETH"] = Ticker("ETH", "ETH", "crypto", "v", True, "USD",
                                     (Source("coinbase-exchange", "ETH-USD"),))  # fmt: skip
    store = Store(tmp_path)
    found = snapshots.pull(registry, store, NOW, _reads(coinbase=coins), clock)
    assert found["order-books/coinbase"] == "error: HTTPError: HTTP Error 503: no"
    assert found["order-books/kalshi"] == "ok"
    assert _logged(store)["order-books/coinbase"] == (found["order-books/coinbase"], 1)
    assert [r["symbol"] for r in snapshots.read_rows(tmp_path, "coinbase", NOW.date())] == [
        "BTC-USD"
    ]
    assert stale(store.pulls(), NOW, found) == ["order-books/coinbase"]


def test_a_long_error_is_cut_and_shows_no_key(tmp_path, monkeypatch):
    monkeypatch.setenv("ODDS_API_KEY", "s3cret-key")

    def fails(url: str) -> Any:
        raise ValueError("s3cret-key " + "x" * 400)

    found = snapshots.pull(_registry(), Store(tmp_path), NOW, _reads(kalshi=fails), clock)
    status = found["order-books/kalshi"]
    assert len(status) == 300 and "s3cret-key" not in status


def test_missing_books_are_counted_and_none_at_all_is_a_failure(tmp_path):
    store = Store(tmp_path)
    some = Kalshi({"KXFED": ["KXFED-A", "KXFED-B"]}, lost=("KXFED-B",))
    found = snapshots.pull(_registry(), store, NOW, _reads(kalshi=some), clock)
    assert found["order-books/kalshi"] == "no order book for 1 of 2 markets"
    none = Kalshi({"KXFED": ["KXFED-A", "KXFED-B"]}, lost=("KXFED-A", "KXFED-B"))
    found = snapshots.pull(_registry(), store, NOW, _reads(kalshi=none), clock)
    assert found["order-books/kalshi"] == "error: no order book for 2 of 2 markets"
    assert len(snapshots.read_rows(tmp_path, "kalshi", NOW.date())) == 1


def test_a_series_with_no_open_market_is_ok_and_writes_no_file(tmp_path):
    empty = Kalshi({"KXFED": []})
    found = snapshots.pull(_registry(), Store(tmp_path), NOW, _reads(kalshi=empty), clock)
    assert found["order-books/kalshi"] == "ok"
    assert not (tmp_path / "order_books" / "kalshi").exists()


def test_a_malformed_book_is_given_as_its_error_and_the_next_ones_are_read():  # #4805
    good = cb_book([["1", "1", 1]], [["2", "1", 1]])
    books = {"A-USD": {"bids": []}, "B-USD": cb_book([["x", "1", 1]], []), "C-USD": None,
             "D-USD": ValueError("no JSON"), "E-USD": good}  # fmt: skip
    books["C-USD"] = []
    found = dict(venues.coinbase_books(list(books), Coinbase(books), clock))
    kinds = {s: type(r) for s, r in found.items()}
    assert kinds == {"A-USD": KeyError, "B-USD": ValueError, "C-USD": TypeError,
                     "D-USD": ValueError, "E-USD": dict}  # fmt: skip


def test_a_malformed_kalshi_book_loses_no_other():
    names = ["KXFED-A", "KXFED-B", "KXFED-C", "KXFED-D"]
    good = Kalshi({"KXFED": names})

    def read(url: str) -> Any:
        reply = good(url)
        if "orderbooks" in reply:
            first, second, third, _ = reply["orderbooks"]
            first["orderbook_fp"] = {"yes_dollars": [["0.1"]]}
            second["orderbook_fp"] = ["x"]
            del third["orderbook_fp"]
        return reply

    found = dict(venues.kalshi_books(["KXFED"], read, clock))
    assert [type(r) for r in found.values()] == [ValueError, AttributeError, type(None), dict]


def test_a_malformed_polymarket_market_or_book_loses_no_other():
    level = [{"price": "0.5", "size": "1"}]
    late = {"timestamp": "9" * 30, "bids": level, "asks": []}
    bare = _contract("a") | {"clobTokenIds": "[]"}
    read = Polymarket([bare, _contract("b"), _contract("c"), _contract("d")],
                      {"b-up": late, "c-up": {"timestamp": "1"},
                       "d-up": late | {"timestamp": "1798445249500"}})  # fmt: skip
    found = dict(venues.polymarket_books(["series:btc"], read, clock))
    assert isinstance(found["a"], IndexError) and isinstance(found["c"], KeyError)
    assert isinstance(found["b"], (OverflowError, ValueError)) and found["d"]["bids"] == [[0.5, 1]]


def test_a_failed_request_still_ends_a_snapshot():
    read = Coinbase({"A-USD": TimeoutError("slow"), "B-USD": cb_book([], [])})
    with pytest.raises(TimeoutError):
        list(venues.coinbase_books(["A-USD", "B-USD"], read, clock))


def test_a_pull_says_how_many_books_are_malformed_and_keeps_the_rest(tmp_path):
    names = ["KXFED-A", "KXFED-B", "KXFED-C"]
    some = Kalshi({"KXFED": names}, lost=("KXFED-B",))

    def read(url: str) -> Any:
        reply = some(url)
        if "orderbooks" in reply:
            reply["orderbooks"][0]["orderbook_fp"] = {"yes_dollars": [["x", "1"]]}
        return reply

    store = Store(tmp_path)
    status = snapshots.pull(_registry(), store, NOW, _reads(kalshi=read), clock)[
        "order-books/kalshi"
    ]
    assert status == ("no order book for 1 of 3 markets; "
                      "malformed order book for 1 of 3 markets, such as KXFED-A: ValueError: "
                      "could not convert string to float: 'x'")  # fmt: skip
    assert [r["symbol"] for r in snapshots.read_rows(tmp_path, "kalshi", NOW.date())] == ["KXFED-C"]


def test_the_status_of_a_snapshot(monkeypatch):
    monkeypatch.setenv("ODDS_API_KEY", "s3cret-key")
    assert snapshots._status(0, 0, []) == snapshots._status(2, 2, []) == "ok"
    bad = [("A", KeyError("bids")), ("B", ValueError("x"))]
    text = "malformed order book for 2 of 3 markets, such as A: KeyError: 'bids'"
    assert snapshots._status(3, 1, bad) == text
    assert snapshots._status(2, 0, bad) == f"error: {text.replace('3', '2')}"
    long = snapshots._status(1, 0, [("A", ValueError("s3cret-key" + "x" * 400))])
    assert len(long) == 297 and "s3cret-key" not in long
