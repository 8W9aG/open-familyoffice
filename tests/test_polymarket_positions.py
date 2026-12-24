"""Tests for the dataset of a wallet's closed positions, and the script that pulls it (#3539)."""

from __future__ import annotations

import sys
import urllib.parse
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.fetchers import FETCHERS
from open_familyoffice.data.markets.polymarket_wallets import wallet_id
from open_familyoffice.data.markets.wallets import positions
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pull_wallet_positions as pulled  # noqa: E402

WALLET = "0xfb30ac0f213c80db02881dbc411a93c06737c480"
OTHER = "0x69e32ff559ad348a0af951c51d5ee31cd26d22d5"


def _position(at: int = 1742060529, **fields: Any) -> dict[str, Any]:
    return {"proxy_wallet": WALLET, "condition_id": "0xAB", "outcome_index": 1, "title": "A cup?",
            "total_size": 10.0, "avg_price": 0.4, "total_pnl": 5.9, "entry_fees_usdc": 0.1,
            "last_event_at": at} | fields  # fmt: skip


def _reader(pages: dict[tuple[str, str | None], dict[str, Any]], seen: list[dict[str, Any]]):
    """A fake of ``/v2/positions``: a page for each status and cursor."""

    def read(url: str):
        address, _, query = url.partition("?")
        assert address == "https://data-api.polymarket.com/v2/positions"
        asked = {k: v for k, (v,) in urllib.parse.parse_qs(query).items()}
        seen.append(asked)
        return pages.get((asked["status"], asked.get("cursor")), {"data": []})

    return read


def test_a_position_is_a_bar_at_its_last_event():
    seen: list[dict[str, Any]] = []
    read = _reader({("CLOSED", None): {"data": [_position()]}}, seen)
    (bar,) = positions.fetch(WALLET.upper().replace("0X", "0x"), "daily", None, read)
    assert bar.time == "2025-03-15T17:42:09+00:00"
    assert bar.values == {"market": positions.market_id("0xab"), "outcome": 1.0, "cost": 4.0,
                          "profit": 5.9, "fees": 0.1, "crypto": 0.0}  # fmt: skip
    assert seen == [
        {"user": WALLET, "limit": "1000", "status": "CLOSED"},
        {"user": WALLET, "limit": "1000", "status": "REDEEMABLE", "include_archived": "true"},
    ]
    assert FETCHERS["polymarket-wallet-positions"] is positions.fetch


def test_every_page_of_both_statuses_is_read_in_time_order():
    more = {"pagination": {"has_more": True, "next_cursor": "two"}}
    last = {"pagination": {"has_more": False, "next_cursor": None}}
    pages = {("CLOSED", None): {"data": [_position(300)]} | more,
             ("CLOSED", "two"): {"data": [_position(200)]} | last,
             ("REDEEMABLE", None): {"data": [_position(100), _position(300)]}}  # fmt: skip
    seen: list[dict[str, Any]] = []
    bars = positions.fetch(WALLET, "daily", None, _reader(pages, seen))
    assert [b.time[11:] for b in bars] == ["00:01:40+00:00", "00:03:20+00:00", "00:05:00+00:00",
                                           "00:05:00.000001+00:00"]  # fmt: skip
    assert [q.get("cursor") for q in seen] == [None, "two", None]


def test_another_wallet_s_position_and_one_with_no_event_are_left_out():
    rows = [_position(proxy_wallet=OTHER), _position(0), _position(5, proxy_wallet=WALLET.upper())]
    bars = positions.fetch(WALLET, "daily", None, _reader({("CLOSED", None): {"data": rows}}, []))
    assert [b.time for b in bars] == ["1970-01-01T00:00:05+00:00"]


def test_a_later_pull_starts_a_second_after_the_last_bar():
    seen: list[dict[str, Any]] = []
    positions.fetch(WALLET, "daily", "1970-01-01T00:05:00.000001+00:00", _reader({}, seen))
    assert [q["start"] for q in seen] == ["301", "301"]


def test_a_pull_that_never_ends_its_pages_fails(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(web, "MAX_PAGES", 3)
    seen: list[dict[str, Any]] = []

    def read(url: str):
        seen.append({"url": url})
        return {"data": [], "pagination": {"has_more": True, "next_cursor": "again"}}

    with pytest.raises(RuntimeError, match=f"Polymarket {WALLET} positions"):
        positions.fetch(WALLET, "daily", None, read)
    assert len(seen) == 3


@pytest.mark.parametrize("symbol", ["0x12", "series:nba", WALLET + "0", WALLET[2:]])
def test_a_symbol_that_is_not_an_address_is_refused(symbol: str):
    with pytest.raises(ValueError, match="is not a wallet's address"):
        positions.fetch(symbol, "daily", None, _reader({}, []))


def test_markets_of_one_event_have_their_own_ids():
    one, two = (f"0x02268362b61a926c9d66ee0ff0416c4a8e000{k}00" for k in (3, 4))
    assert positions.market_id(one) != positions.market_id(two)
    assert positions.market_id("0xAB") == positions.market_id("0xab")
    assert positions.market_id("0xab") == 2902938563955707.0 < 2**52  # exact in a float


@pytest.mark.parametrize(
    ("title", "crypto"),
    [("Bitcoin Up or Down on August 7?", 1.0), ("Will ETH reach $5,000?", 1.0),
     ("Base airdrop in Q1?", 1.0), ("Solar storm this week?", 0.0),
     ("Will Real Madrid win?", 0.0)],
)  # fmt: skip
def test_the_title_says_whether_a_market_is_on_crypto(title: str, crypto: float):
    assert positions.values(_position(title=title))["crypto"] == crypto


def test_the_wallets_with_enough_markets_come_first_then_one_in_ten():
    ten, eleven, twenty = (f"0x{k:040x}" for k in (10, 11, 20))
    far = [f"0x{k:x}" + "0" * 38 for k in (0xAA, 0xAB)]  # each has an id of its own
    settled = {wallet_id(far[1]): 25, wallet_id(far[0]): 24}
    assert pulled.chosen([twenty, eleven, *far, ten], settled)[0] == far[1]
    got = pulled.chosen([twenty, eleven, *far, ten], settled)
    assert got[1:3] == [ten, twenty] and eleven not in got
    assert (far[0] in got) == (int(far[0], 16) % 10 == 0)


def test_a_pull_is_tried_again_after_a_network_error():
    answers: list[Any] = [OSError("reset"), ValueError("cut off"), "done"]
    slept: list[float] = []

    def pull():
        got = answers.pop(0)
        if isinstance(got, Exception):
            raise got
        return got

    assert pulled.tried(pull, sleep=slept.append) == "done" and slept == [5.0, 5.0]
    answers[:] = [OSError("a"), OSError("b")]
    with pytest.raises(OSError, match="b"):
        pulled.tried(pull, tries=2, sleep=slept.append)
    answers[:] = [KeyError("bug")]
    with pytest.raises(KeyError):
        pulled.tried(pull, sleep=slept.append)


def test_the_addresses_are_those_of_every_market_s_takers():
    def read(url: str):
        wallet = WALLET.upper() if "condition=0x1" in url else OTHER
        return {"data": [{"timestamp": 1, "proxy_wallet": wallet}, {"timestamp": 1}]}

    assert pulled.addresses_of(["0x1", "0x2"], read) == [OTHER, WALLET]


def test_a_wallet_in_the_store_is_not_read_again(tmp_path: Path):
    store = Store(tmp_path)
    seen: list[dict[str, Any]] = []
    read = _reader({("CLOSED", None): {"data": [_position(), _position(9)]}}, seen)
    assert pulled.pull_all(store, [WALLET], read) == 2
    assert len(store.bars(Source(positions.DATASET, WALLET))) == 2
    assert pulled.pull_all(store, [WALLET, OTHER], read) == 0  # the rows are not OTHER's
    assert {q["user"] for q in seen[2:]} == {OTHER}
    assert datetime.fromisoformat(store.bars(Source(positions.DATASET, WALLET))[0].time) == (
        datetime.fromtimestamp(9, UTC))  # fmt: skip


def test_a_wallet_that_fails_does_not_stop_the_others(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(pulled, "PAUSE", 0.0)
    good = _reader({("CLOSED", None): {"data": [_position()]}}, [])

    def read(url: str):
        if OTHER in url:
            raise OSError("refused")
        return good(url)

    with pytest.raises(RuntimeError, match=f"1 wallets failed, so run again: .*{OTHER}"):
        pulled.pull_all(Store(tmp_path), [OTHER, WALLET], read)
    assert len(Store(tmp_path).bars(Source(positions.DATASET, WALLET))) == 1


def test_a_dropped_page_is_read_again_without_the_pages_before_it(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(pulled, "PAUSE", 0.0)
    more = {"pagination": {"has_more": True, "next_cursor": "two"}}
    seen: list[dict[str, Any]] = []
    good = _reader({("CLOSED", None): {"data": [_position(1)]} | more,
                    ("CLOSED", "two"): {"data": [_position(2)]}}, seen)  # fmt: skip
    drops = [OSError("dropped")]

    def read(url: str):
        if "cursor=two" in url and drops:
            raise drops.pop()
        return good(url)

    assert pulled.pull_all(Store(tmp_path), [WALLET], read) == 2
    assert [(q["status"], q.get("cursor")) for q in seen] == [
        ("CLOSED", None), ("CLOSED", "two"), ("REDEEMABLE", None)]  # fmt: skip
