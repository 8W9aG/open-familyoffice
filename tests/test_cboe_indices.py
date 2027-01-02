"""Cboe's options strategy indices: the fetcher, the tickers and their roll costs (#3925).

Cboe's terms forbid publishing its values, so each price here is made up.
"""

# Reads data: units

import random
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import backtests, units
from open_familyoffice import draw as drawing
from open_familyoffice.costs import contracts
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.data.markets import fetchers, web
from open_familyoffice.data.markets.options import cboe_indices
from open_familyoffice.evaluation.harness import Market, simulate
from open_familyoffice.fees import rolls
from open_familyoffice.fees import venues as fee_venues
from open_familyoffice.research.markets import priced
from open_familyoffice.store.store import Bar

REGISTRY = units.load()
INDICES = ("BXM", "BXMD", "PUT", "CLL", "PPUT", "CNDR", "BFLY", "VXTH")
STOCKS = VENUES["ibkr-us-stocks"]
# A sparse early row, then the first daily rows. The values are made up.
SPARSE = "DATE,PUT\n03/16/2004,90.000000\n01/03/2007,100.500000\n01/04/2007,101.000000\n"


def test_a_pull_leaves_out_the_sparse_early_rows_and_stamps_each_day():
    asked = []

    def get(url):
        asked.append(url)
        return SPARSE.encode()

    found = cboe_indices.fetch("PUT", "daily", "2007-01-04T00:00:00+00:00", get)
    assert found == [Bar("2007-01-03T00:00:00+00:00", {"Close": 100.5}),
                     Bar("2007-01-04T00:00:00+00:00", {"Close": 101.0})]  # fmt: skip
    # The host that cdn.cboe.com redirects to: a pull refuses a redirect to another host.
    assert asked == [
        "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/PUT_History.csv"
    ]  # fmt: skip


def test_an_index_with_no_first_day_keeps_every_row():
    text = "DATE,BXM\n06/20/1986,100.0\n02/28/2020,99.0\n"
    assert [b.time[:10] for b in cboe_indices.bars(text, "BXM")] == ["1986-06-20", "2020-02-28"]


def test_the_collar_s_false_row_and_its_rows_on_another_basis_are_left_out():
    days = ("10/15/2009", "10/16/2009", "02/27/2020", "02/28/2020", "03/02/2020")
    text = "DATE,CLL\n" + "".join(f"{d},100.0\n" for d in days)
    kept = [b.time[:10] for b in cboe_indices.bars(text, "CLL")]
    assert kept == ["2009-10-16", "2020-02-27", "2020-03-02"]


def test_the_vvix_starts_at_its_first_full_year():
    days = ("03/15/2006", "12/29/2006", "01/03/2007", "01/04/2007")
    text = "DATE,VVIX\n" + "".join(f"{d},80.0\n" for d in days)
    kept = [b.time[:10] for b in cboe_indices.bars(text, "VVIX")]
    assert kept == ["2007-01-03", "2007-01-04"]


@pytest.mark.parametrize("value", ["0.0", "-1.0", "nan", "inf"])
def test_a_close_that_is_no_price_is_refused(value):
    with pytest.raises(ValueError, match=f"^BXM: the close of 01/03/2007 is {value}$"):
        cboe_indices.bars(f"DATE,BXM\n01/03/2007,{value}\n", "BXM")


@pytest.mark.parametrize("text", ["", "DATE,PUT\n01/03/2007,1.0\n"])
def test_a_file_of_another_index_is_refused(text):
    with pytest.raises(ValueError, match=r"^BXM: the header is \[.*\], not DATE and BXM$"):
        cboe_indices.bars(text, "BXM")


def test_a_read_names_the_project_and_caps_the_file(monkeypatch):
    seen = {}

    class Reply:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

        def read(self, size):
            return b"x" * min(size, 10)

    def urlopen(request, timeout):
        seen.update(url=request.full_url, agent=request.get_header("User-agent"), timeout=timeout)
        return Reply()

    monkeypatch.setattr(cboe_indices.urllib.request, "urlopen", urlopen)
    assert cboe_indices.read("https://cdn-api.cboe.com/a") == b"x" * 10
    assert seen == {"url": "https://cdn-api.cboe.com/a", "agent": web.AGENT, "timeout": 60}
    monkeypatch.setattr(cboe_indices, "MAX", 9)
    with pytest.raises(ValueError, match="^https://cdn-api.cboe.com/a: the reply is over 9 bytes$"):
        cboe_indices.read("https://cdn-api.cboe.com/a")


def test_the_dataset_has_its_fetcher_its_delay_and_private_values():
    assert fetchers.FETCHERS["cboe-indices"] is cboe_indices.fetch
    assert fetchers.BACKFILL["cboe-indices"] == timedelta(days=1)
    assert REGISTRY.datasets["cboe-indices"].publish == "derived"


@pytest.mark.parametrize("index", INDICES)
def test_each_index_is_a_tradable_options_ticker_with_its_costs(index):
    ticker = REGISTRY.tickers[f"CBOE-{index}"]
    assert ticker.market == units.OPTIONS and ticker.tradable and ticker.chain is None
    assert ticker.sources == (units.Source("cboe-indices", index),)
    # An entry or an exit pays half the spread. That is the roll's cost, and half of SPY's 1 bp
    # for an index that holds the stocks. VXTH's roll is at the ask, so its spread is its own.
    if index != "VXTH":
        stock = 0 if index in ("PUT", "CNDR", "BFLY") else 1
        assert ticker.spread.bps == pytest.approx(2 * ticker.replication.roll_bps + stock)


def test_a_spread_holds_from_its_series_first_day():
    for symbol in INDICES:
        if first := cboe_indices.FIRST.get(symbol):
            assert REGISTRY.tickers[f"CBOE-{symbol}"].spread.since == first


def test_the_vvix_is_a_signal_that_no_strategy_can_hold():
    ticker = REGISTRY.tickers["CBOE-VVIX"]
    assert not ticker.tradable and ticker.replication is None and ticker.spread is None
    assert ticker.sources == (units.Source("cboe-indices", "VVIX"),)


def test_the_options_market_is_priced_up_to_daily_and_a_draw_lands_on_it():
    assert priced(REGISTRY)[units.OPTIONS] == {"quarterly", "monthly", "weekly", "daily"}
    drawn = []
    for seed in range(200):
        stub = drawing.Draw("x", "t", seed, "strategies")
        drawing._market(random.Random(seed), REGISTRY, stub, [], set())
        drawn.append(stub.market)
    assert units.OPTIONS in drawn


def _market(days, **more):
    """A market of BXM and SPY at a flat price, on some days of 2024."""
    times = [datetime(2024, *d, 5, tzinfo=UTC) for d in days]
    closes = {t: dict.fromkeys(times, 100.0) for t in ("CBOE-BXM", "SPY")}
    none = {t: {} for t in closes}
    return Market(times, closes, none, none, **more)


JANUARY = [(1, 18), (1, 19), (1, 22)]  # the 19th is the third Friday


@pytest.mark.parametrize(("start", "end", "count"), [
    (date(2024, 1, 18), date(2024, 1, 19), 1),  # the third Friday itself
    (date(2024, 1, 19), date(2024, 1, 22), 0),  # entered at its close: the entry's fill paid
    (date(2024, 1, 18), date(2024, 1, 22), 1),
    (date(2023, 12, 14), date(2024, 2, 16), 3),  # over a year's end: December to February
    (date(2024, 1, 22), date(2024, 2, 15), 0),
])  # fmt: skip
def test_a_held_index_pays_for_each_third_friday_of_the_period(start, end, count):
    m = _market(JANUARY, replications={"CBOE-BXM": 0.001})
    at = [datetime(d.year, d.month, d.day, 5, tzinfo=UTC) for d in (start, end)]
    got = rolls.replicated({"CBOE-BXM": -0.5, "SPY": 0.5}, m, *at)
    assert got == pytest.approx(count * 0.0005)
    assert rolls.replicated({"SPY": 1.0}, m, *at) == 0.0


def test_a_run_pays_the_roll_of_the_capital_it_holds():
    def costs(m):
        return simulate(m, lambda _n, _d: {"CBOE-BXM": 0.5}, STOCKS, 100_000.0).costs

    plain = _market(JANUARY)
    copied = replace(plain, replications={"CBOE-BXM": 0.001})
    assert costs(copied) - costs(plain) == pytest.approx(50.0, rel=1e-3)


def test_venued_reads_each_index_s_roll_cost_from_the_registry():
    flat = _market(JANUARY)
    coin = replace(flat, closes=flat.closes | {"BTC-USD": flat.closes["SPY"]})
    m = fee_venues.venued(coin, REGISTRY)
    assert m.fees == {"BTC-USD": "coinbase-advanced-us"}  # the venues are still named
    bps = REGISTRY.tickers["CBOE-BXM"].replication.roll_bps
    assert m.replications == {"CBOE-BXM": pytest.approx(bps / 10_000)}


def test_a_changed_roll_cost_changes_a_backtest_s_context(monkeypatch):
    ticker = REGISTRY.tickers["CBOE-BXM"]
    unit = replace(REGISTRY.strategies["spy-intraday-momentum"], tickers=("CBOE-BXM",),
                   benchmark=None)  # fmt: skip
    dearer = replace(ticker, replication=replace(ticker.replication, roll_bps=9.0))
    other = replace(REGISTRY, tickers={**REGISTRY.tickers, "CBOE-BXM": dearer})
    assert backtests.context_fingerprint(REGISTRY, unit) != backtests.context_fingerprint(
        other, unit
    )
    hashed = []
    real = backtests.json.dumps
    monkeypatch.setattr(
        backtests.json, "dumps", lambda what, **kw: hashed.append(what) or real(what, **kw)
    )
    backtests.context_fingerprint(other, unit)
    # Each record keeps this hash, so the key's name is fixed.
    assert hashed[0]["tickers"]["CBOE-BXM"]["roll_bps"] == 9.0


BLOCK = {"roll_bps": 1.5, "source": "https://example.com/a.pdf", "checked": date(2026, 12, 24)}


def test_a_replication_block_is_read(tmp_path):
    got = contracts.replication(tmp_path, BLOCK)
    assert got == contracts.Replication(1.5, "https://example.com/a.pdf", date(2026, 12, 24))
    assert contracts.replication(tmp_path, None) is None


@pytest.mark.parametrize(("change", "message"), [
    ({"checked": "today"}, "x.yaml: replication.checked 'today' is not a date"),
    ({"roll_bps": 0}, "x.yaml: replication.roll_bps"),
    ({"source": "http://example.com"}, "x.yaml: .*https"),
])  # fmt: skip
def test_a_bad_replication_block_is_refused(tmp_path, change, message):
    with pytest.raises(units.RegistryError, match=message):
        contracts.replication(tmp_path / "x.yaml", BLOCK | change)


def test_a_ticker_s_file_gives_its_replication_and_its_other_blocks(tmp_path):
    fields = {"name": "N", "market": "options", "venue": "V", "regulated": True, "currency": "USD",
              "sources": [{"dataset": "cboe-indices", "symbol": "BXM"}], "replication": BLOCK,
              "spread": {"bps": 4, "since": date(2002, 3, 22), "source": "https://example.com",
                         "checked": date(2026, 12, 24)},
              "wikipedia": "BXM", "aliases": ["buywrite"], "title_names": ["bxm"],
              "fees": "ibkr-us-stocks", "events": "CPI-RELEASE", "team": "Norway",
              "hourly": {"dataset": "yahoo-finance", "symbol": "H"}, "dividend_source": "CH",
              "value_field": "net"}  # fmt: skip
    path = tmp_path / "x.yaml"
    got = units._ticker(path, fields)
    assert got.replication == contracts.replication(path, BLOCK)
    assert got.spread.bps == 4 and got.wikipedia == "BXM"
    assert (got.aliases, got.title_names) == (("buywrite",), ("bxm",))
    assert (got.fees, got.events, got.team) == ("ibkr-us-stocks", "CPI-RELEASE", "Norway")
    assert got.hourly == units.Source("yahoo-finance", "H")
    assert (got.dividend_source, got.value_field) == ("CH", "net")
    pair = {k: v for k, v in fields.items() if k != "replication"} | {
        "market": "fx", "rates": {"base": "A", "quote": "B"}}  # fmt: skip
    assert (units._ticker(path, pair).rates.base, units._ticker(path, pair).replication) == (
        "A", None)  # fmt: skip
    with pytest.raises(units.RegistryError, match=r"x.yaml: replication.roll_bps"):
        units._ticker(path, fields | {"replication": BLOCK | {"roll_bps": 0}})


@pytest.mark.parametrize(("market", "wants", "given"), [
    ("equities", None, {"replication"}),
    ("futures options", "chain", {"replication"}),
    ("options", "chain", {"replication", "chain"}),
])  # fmt: skip
def test_only_an_options_ticker_with_no_chain_has_a_replication(tmp_path, market, wants, given):
    message = "x: replication is for a ticker in options with no chain$"
    with pytest.raises(units.RegistryError, match=message):
        contracts.check_blocks(tmp_path / "x", market, wants, given)
    contracts.check_blocks(tmp_path / "x", "options", "chain", {"replication"})


def test_an_options_index_with_a_contract_is_refused(tmp_path):
    with pytest.raises(units.RegistryError, match="a ticker in options has no contract block$"):
        contracts.check_blocks(tmp_path, "options", "chain", {"replication", "contract"})
