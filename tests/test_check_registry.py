"""The registry check: the real registry passes, and a bad unit or failing code fails."""

# Reads data: units, registry/corrections/equity-totals.json

import importlib.util
import re
import socket
from pathlib import Path

import pytest

from open_familyoffice.data.markets import coinbase
from open_familyoffice.order_books import snapshots
from tests.test_units import _write, root  # noqa: F401  (a fixture)

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_registry.py"
spec = importlib.util.spec_from_file_location("check_registry", SCRIPT)
check_registry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_registry)


def _live(folder, strategy):
    path = folder / "strategies" / f"{strategy}.yaml"
    path.write_text(re.sub(r"(?m)^status: .*$", "status: live", path.read_text()))


@pytest.fixture
def attempts(monkeypatch):
    """Block the network, and list each try to use it: the tick hides a failed request."""
    found = []

    def blocked(*args, **kwargs):
        found.append(args)
        raise OSError("the network is off")

    monkeypatch.setattr(socket, "getaddrinfo", blocked)
    monkeypatch.setattr(socket.socket, "connect", blocked)
    coinbase.clear()  # another test's product list would hide the request for it
    yield found
    coinbase.clear()


def test_the_real_registry_passes(capsys, attempts):
    assert check_registry.main() == 0
    assert attempts == []
    captured = capsys.readouterr()
    lines = captured.out.strip().splitlines()
    assert len(lines) == 1 and "registry ok" in lines[0]
    assert captured.err == ""


def test_a_bad_unit_fails_with_its_file(root, capsys):  # noqa: F811
    _write(root, "tickers", "CCC", "name: No market\n")
    assert check_registry.main(root) == 1
    assert "CCC.yaml: missing" in capsys.readouterr().err


def test_a_strategy_whose_code_fails_fails_the_check(root):  # noqa: F811
    _live(root, "pair")

    def broken(data, now):
        raise RuntimeError("bad code")

    problems = check_registry.check(root, lambda s: broken if s == "pair" else None)
    assert problems == ["strategies/pair: error: RuntimeError: bad code"]


def test_every_dataset_gets_a_fetcher_and_the_tick_pulls_with_it(root):  # noqa: F811
    _live(root, "pair")
    registry = check_registry.load(root)
    fetchers = check_registry.fake_fetchers(registry)
    assert set(fetchers) == {"prices", "rates"}
    assert fetchers["prices"]("AAA", "daily", None) == [check_registry.BAR]
    working = check_registry.check(root, lambda s: lambda data, now: {"AAA": 0.5})
    assert working == []


def test_errors_lists_only_failed_pulls_and_actions():
    report = check_registry.tick.Report(
        pulls={"prices/AAA": "ok", "rates/X": "error: boom", "prices/B": "not due"},
        actions={"strategies/s": "acted", "strategies/t": "error: bad"},
    )
    assert check_registry.errors(report) == ["rates/X: error: boom", "strategies/t: error: bad"]


def test_the_fake_fetcher_takes_a_rooted_dataset_s_root(tmp_path):
    assert check_registry.fetch("320193", "daily", None, root=tmp_path) == [check_registry.BAR]
    assert check_registry.fetch("SPY", "daily", None) == [check_registry.BAR]


@pytest.mark.parametrize(
    ("venue", "symbol", "books"),
    [("coinbase", "BTC-USD", 1), ("kalshi", "KXFED", 0), ("polymarket", "series:btc", 0)],
)
def test_each_venue_s_reader_accepts_the_fake_books(venue, symbol, books, attempts):
    found = list(snapshots.BOOKS[venue]([symbol], check_registry.no_books, snapshots._utc))
    assert [(name, row["bids"], row["asks"]) for name, row in found] == [(symbol, [], [])] * books
    assert attempts == []


def test_the_fake_books_cover_every_venue_and_the_paper_trade_s_read():
    assert set(snapshots.READS) == {"coinbase", "kalshi", "polymarket"}
    assert check_registry.tick.kalshi_books.raw_books(["KXFED-1"], check_registry.no_books) == {}
