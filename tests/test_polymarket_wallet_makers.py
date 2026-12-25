"""Tests for the maker's side of each of Polymarket's fills (#3408)."""

from __future__ import annotations

import urllib.parse
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from open_familyoffice.betting import event_contracts, event_replay
from open_familyoffice.betting.event_replay import Trade
from open_familyoffice.betting.prediction_series import PAYOUT
from open_familyoffice.data.markets import (
    fetchers,
    kalshi,
    polymarket,
    polymarket_wallet_makers,
    polymarket_wallets,
)
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

TAKER = "0xfb30ac0f213c80db02881dbc411a93c06737c480"
MAKER = "0x1C7EA49C1B1BADD8CDDF6FBD3E2CBCAF7FE3A4B0"
OTHER = "0x69e32ff559ad348a0af951c51d5ee31cd26d22d5"


def _row(wallet: str, side: str, size: float = 25.7, tx: str = "0xT1",
         at: int = 1742060529) -> dict[str, Any]:  # fmt: skip
    return {"proxy_wallet": wallet, "side": side, "size": size, "price": 0.999, "token_id": "11",
            "outcome_index": 1, "transaction_hash": tx, "timestamp": at}  # fmt: skip


def _reader(every: list[dict[str, Any]], takers: list[dict[str, Any]], seen: list[str]):
    """A fake of ``/v2/trades``: the full set with taker_only=false, else the taker rows."""

    def read(url: str):
        seen.append(url)
        query = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        assert query["condition"] == ["0xM"]
        rows = every if query.get("taker_only") == ["false"] else takers
        return {"data": rows, "pagination": {"has_more": False}}

    return read


def test_trades_asks_for_the_maker_rows_only_when_told_to():
    seen: list[str] = []
    read = _reader([_row(TAKER, "SELL"), _row(MAKER, "BUY")], [_row(TAKER, "SELL")], seen)
    assert len(polymarket.trades("0xM", None, read)) == 1
    assert len(polymarket.trades("0xM", None, read, taker_only=False)) == 2
    assert "taker_only" not in seen[0]  # the default asks as before, so stored pulls don't change
    assert urllib.parse.parse_qs(urllib.parse.urlparse(seen[1]).query) == {
        "condition": ["0xM"], "limit": ["500"], "taker_only": ["false"]}  # fmt: skip


def test_maker_trades_are_the_full_set_less_the_taker_rows_read_after_it():
    seen: list[str] = []
    taker = _row(TAKER, "SELL")
    makers = [_row(MAKER, "BUY"), _row(OTHER, "BUY", size=10.0)]
    # A taker row in the second read that the first did not hold removes nothing.
    late = _row(TAKER, "BUY", tx="0xT2")
    read = _reader([taker, *makers], [late, taker], seen)
    assert polymarket_wallet_makers.maker_trades("0xM", None, read) == makers
    assert ["taker_only=false" in url for url in seen] == [True, False]  # the full set first


@pytest.mark.parametrize("field", ["transaction_hash", "proxy_wallet", "token_id", "side",
                                   "size", "price"])  # fmt: skip
def test_a_row_differing_in_one_field_is_not_the_taker_s(field: str):
    taker = _row(TAKER, "SELL")
    other = {**taker, field: {"side": "BUY", "size": 25.70001, "price": 0.998}.get(field, "x")}
    # The other row comes first, so it would take the taker's place if the two were equal.
    read = _reader([other, taker], [taker], [])
    assert polymarket_wallet_makers.maker_trades("0xM", None, read) == [other]


def test_a_repeated_row_is_removed_as_often_as_the_taker_rows_hold_it():
    taker = _row(TAKER, "SELL")
    read = _reader([taker, taker, taker], [taker, taker], [])
    assert polymarket_wallet_makers.maker_trades("0xM", None, read) == [taker]


def test_maker_trades_keep_only_rows_since_the_time():
    old, new = _row(MAKER, "BUY", at=100), _row(MAKER, "BUY", tx="0xT2", at=200)
    read = _reader([new, old], [], [])
    since = datetime.fromtimestamp(150, UTC)
    assert polymarket_wallet_makers.maker_trades("0xM", since, read) == [new]


def test_the_dataset_s_fetcher_pulls_the_maker_rows_into_its_own_folder(tmp_path: Path):
    every = [_row(TAKER, "SELL"), _row(MAKER, "BUY")]

    def read(url: str):
        if "/trades?" in url:
            return _reader(every, every[:1], [])(url)
        if "/resolutions?" in url:
            return {"data": []}
        if "series?slug=" in url:
            return [{"id": 7}]
        if url.startswith(polymarket.GAMMA_URL):
            return []
        if "closed=true" in url:
            return {"events": [{"startDate": "2026-12-16T17:00:00Z",
                                "endDate": "2026-12-17T17:00:00Z",
                                "markets": [{"conditionId": "0xM"}]}]}  # fmt: skip
        return {"events": []}

    dataset = polymarket_wallet_makers.DATASET
    assert fetchers.FETCHERS[dataset] is polymarket_wallet_makers.fetch
    assert dataset in fetchers.ROOTED
    wallet = polymarket_wallets.wallet_id(MAKER)
    (one,) = polymarket_wallet_makers.fetch("0xM", "daily", None, read)
    assert one.values == {kalshi.PRICE: 0.999, kalshi.SIZE: 25.7, polymarket.BUY: 1.0,
                          polymarket.OUTCOME: 1.0, polymarket_wallets.WALLET: wallet}  # fmt: skip
    listed = polymarket_wallet_makers.fetch("series:btc-up-or-down-daily", "daily", None, read,
                                            root=tmp_path)  # fmt: skip
    assert len(listed) == 1
    stored = Store(tmp_path).bars(Source(dataset, "0xM"))
    assert [b.values[polymarket_wallets.WALLET] for b in stored if kalshi.PRICE in b.values] == [
        wallet
    ]
    assert not (tmp_path / "observations" / polymarket_wallets.DATASET).exists()
    hourly = tmp_path / "hourly"
    polymarket_wallet_makers.fetch("series:btc-up-or-down-daily", "hourly", None, read, root=hourly)
    assert Store(hourly).bars(Source(dataset, "0xM"), "hourly")  # the horizon picks the files
    assert not Store(hourly).bars(Source(dataset, "0xM"))


def test_the_replay_reads_a_maker_row_on_the_maker_s_side_but_never_trades_the_dataset(
    tmp_path: Path,
):
    dataset = polymarket_wallet_makers.DATASET
    series = Source(dataset, "series:btc-up-or-down-daily")
    store, seen = Store(tmp_path), datetime(2026, 6, 1, tzinfo=UTC)
    t0 = datetime(2026, 4, 1, tzinfo=UTC)
    store.record(series, [Bar(t0.isoformat(), {"M": datetime(2026, 4, 4, tzinfo=UTC)
                                               .timestamp()})], seen)  # fmt: skip
    values = polymarket_wallets.trade_values(_row(MAKER, "BUY"))
    store.record(
        Source(dataset, "M"),
        [Bar("2026-04-02T00:00:00+00:00", values), Bar("2026-04-05T00:00:00+00:00", {PAYOUT: 0.0})],
        seen,
    )
    (got,) = event_replay.load(store, [series], datetime(2026, 5, 1, tzinfo=UTC))
    # A buy of Down at 0.999 is a buy of no at a yes price of 0.001, by the maker.
    assert got.trades == (Trade(datetime(2026, 4, 2, tzinfo=UTC), pytest.approx(0.001), 25.7,
                                False, polymarket_wallets.wallet_id(MAKER)),)  # fmt: skip
    assert dataset in event_contracts.POLYMARKET_BARS
    assert dataset not in event_contracts.DATASETS  # with the taker rows, each fill twice
    assert dataset not in event_contracts.HAIRCUTS


def test_trades_read_on_past_a_page_whose_oldest_trade_is_at_the_floor():
    floor = datetime.fromtimestamp(200, UTC)
    pages = [{"data": [_row(MAKER, "BUY", at=300), _row(MAKER, "BUY", at=200)],
              "pagination": {"has_more": True, "next_cursor": "c1"}},
             {"data": [_row(MAKER, "BUY", at=200), _row(MAKER, "BUY", at=100)],
              "pagination": {"has_more": True, "next_cursor": "c2"}}]  # fmt: skip
    seen: list[str] = []

    def read(url: str):
        seen.append(url)
        return pages[len(seen) - 1]

    got = polymarket.trades("0xM", floor, read)
    assert [t["timestamp"] for t in got] == [300, 200, 200]
    assert len(seen) == 2 and "cursor=c1" in seen[1]  # stopped on the page that went past it


def test_trades_stop_after_the_most_pages_and_name_the_market(monkeypatch):
    monkeypatch.setattr(polymarket.web, "MAX_PAGES", 2)
    more = {"data": [], "pagination": {"has_more": True, "next_cursor": "c"}}
    with pytest.raises(RuntimeError, match=r"^Polymarket 0xM trades: no short page in 2 pages$"):
        polymarket.trades("0xM", None, lambda url: more)


def test_maker_trades_read_the_taker_rows_only_back_to_the_time():
    since = datetime.fromtimestamp(150, UTC)
    first = {"data": [_row(TAKER, "SELL", at=200), _row(TAKER, "SELL", tx="0xT0", at=100)],
             "pagination": {"has_more": True, "next_cursor": "c1"}}  # fmt: skip
    seen: list[str] = []

    def read(url: str):
        seen.append(url)
        if "cursor=c1" in url:
            return {"data": [_row(TAKER, "SELL", tx="0xT9", at=50)],
                    "pagination": {"has_more": False}}  # fmt: skip
        return first

    polymarket_wallet_makers.maker_trades("0xM", since, read)
    assert len(seen) == 2  # each read stops on its first page, which goes past the time
