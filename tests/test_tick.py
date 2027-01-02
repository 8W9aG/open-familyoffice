"""The hourly tick, end to end, on a small registry with fake fetchers and fake strategies."""

# Reads data: units, registry/corrections/equity-totals.json

import json
import re
import signal
import socket
import time
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import tick
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets.fetchers import FetchSkipped
from open_familyoffice.graph.graphs import Graph, Member
from open_familyoffice.storage.time_limit import SourceLimit
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source, load
from tests.test_units import _write, root  # noqa: F401  (a fixture)

T0 = datetime(2026, 1, 5, 10, 7, tzinfo=UTC)  # a Monday
T1 = datetime(2026, 1, 5, 11, 7, tzinfo=UTC)  # the next hour
T2 = datetime(2026, 1, 6, 10, 7, tzinfo=UTC)  # the next day


@pytest.fixture(autouse=True)
def no_graphs(monkeypatch):
    """These tests are of the strategies' series, so no dependency graph adds its members."""
    monkeypatch.setattr(tick, "graph", lambda _registry: Graph("none", ()))


def test_a_graph_s_members_are_pulled_daily_beside_the_strategies_series(root, monkeypatch):  # noqa: F811
    _status(root, "hold-a", "prelive", "hourly")
    shared, own = Source("prices", "AAA"), Source("fred", "GDP")
    g = Graph("g", (Member(shared, "daily"), Member(own, "quarterly")))
    wanted = tick.needs(load(root), [g])
    assert wanted[own, "daily"] == "daily"
    assert list(wanted)[-1] == (own, "daily")  # after the strategies' series
    # The strategy reads hourly bars, the graph daily ones: two series, each at its own.
    assert wanted[shared, "hourly"] == "hourly" and wanted[shared, "daily"] == "daily"
    assert (own, "daily") not in tick.needs(load(root), [])
    monkeypatch.setattr(tick, "graph", lambda _registry: g)  # None reads the one graph
    assert tick.needs(load(root))[own, "daily"] == "daily"


def _status(folder, strategy, status, horizon="daily", kind="strategies"):
    path = folder / kind / f"{strategy}.yaml"
    text = re.sub(r"(?m)^status: .*$", f"status: {status}", path.read_text())
    path.write_text(re.sub(r"(?m)^horizon: .*$", f"horizon: {horizon}", text))


class Fetchers(dict):
    """Fake fetchers that record each call and give each symbol one bar, priced by call."""

    def __init__(self, bar_time="2026-01-05T00:00:00+00:00"):
        super().__init__(prices=self._fetch, rates=self._fetch)
        self.bar_time = bar_time
        self.calls = []

    def _fetch(self, symbol, horizon, last):
        self.calls.append((symbol, horizon, last))
        return [Bar(self.bar_time, {"Close": 100.0 + len(self.calls)})]


def test_a_quarterly_strategy_s_tickers_are_fetched_and_stored_as_daily_bars(root, tmp_path):  # noqa: F811
    # Before #840 the tick fetched at the strategy's horizon, and 3-month bars went into the
    # daily file (#1548). Now it fetches daily bars, once a quarter, into that file only.
    _status(root, "pair", "prelive", "quarterly")
    store, fetchers = Store(tmp_path), Fetchers()
    assert tick.run(load(root), store, T0, fetchers).pulls["prices/AAA"] == "ok"
    assert {horizon for _, horizon, _ in fetchers.calls} == {"daily"}
    folder = tmp_path / "observations" / "prices"
    assert sorted(p.name for p in folder.iterdir()) == ["AAA.jsonl", "BBB.jsonl"]
    assert [b.time for b in store.bars(Source("prices", "AAA"))] == ["2026-01-05T00:00:00+00:00"]


def code(targets):
    """A fake implementation lookup: each strategy id maps to fixed targets, or no code."""
    return lambda strategy: (lambda data, now: targets[strategy]) if strategy in targets else None


def test_only_active_strategies_need_data_at_their_finest_horizon(root):  # noqa: F811
    _status(root, "hold-a", "prelive", "hourly")
    _status(root, "pair", "live", "daily")
    needs = tick.needs(load(root))
    # The hourly strategy reads AAA as hourly bars, the daily one as daily bars (#840).
    assert needs == {(Source("prices", "AAA"), "hourly"): "hourly",
                     (Source("rates", "DGS10"), "hourly"): "hourly",
                     (Source("prices", "AAA"), "daily"): "daily",
                     (Source("prices", "BBB"), "daily"): "daily"}  # fmt: skip
    _status(root, "mix", "retired", kind="portfolios")  # so it may hold a retired strategy
    _status(root, "hold-a", "retired", "hourly")
    assert tick.needs(load(root)) == {(Source("prices", "AAA"), "daily"): "daily",
                                      (Source("prices", "BBB"), "daily"): "daily"}  # fmt: skip
    _status(root, "pair", "live", "monthly")  # a monthly strategy still reads daily bars
    assert tick.needs(load(root)) == {(Source("prices", "AAA"), "daily"): "monthly",
                                      (Source("prices", "BBB"), "daily"): "monthly"}  # fmt: skip


def test_retired_strategies_need_no_data(root):  # noqa: F811
    _status(root, "mix", "retired", kind="portfolios")
    _status(root, "hold-a", "retired")
    _status(root, "pair", "retired")
    assert tick.needs(load(root)) == {}


def test_a_tick_pulls_due_series_and_the_next_pulls_only_what_is_due(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "prelive", "hourly")
    _status(root, "pair", "prelive", "daily")
    reg, store, fetchers = load(root), Store(tmp_path / "data"), Fetchers()
    report = tick.run(reg, store, T0, fetchers)
    assert report.pulls == {"prices/AAA@hourly": "ok", "rates/DGS10@hourly": "ok",
                            "prices/AAA": "ok", "prices/BBB": "ok"}  # fmt: skip
    assert fetchers.calls == [("AAA", "hourly", None), ("DGS10", "hourly", None),
                              ("AAA", "daily", None), ("BBB", "daily", None)]  # fmt: skip
    report = tick.run(reg, store, T1, fetchers)  # an hour later: only the hourly ones
    assert report.pulls == {"prices/AAA@hourly": "ok", "rates/DGS10@hourly": "ok",
                            "prices/AAA": "not due", "prices/BBB": "not due"}  # fmt: skip
    assert fetchers.calls[4] == ("AAA", "hourly", "2026-01-05T00:00:00+00:00")  # from the last
    assert [p["status"] for p in store.pulls()] == ["ok"] * 6
    assert store.pulls()[4]["revised"] == 1 and store.pulls()[0]["new"] == 1
    assert [p["horizon"] for p in store.pulls()[:4]] == ["hourly", "hourly", "daily", "daily"]
    # Each bars' series has its own file: the daily one never holds an hourly bar.
    aaa = Source("prices", "AAA")
    assert [b.values["Close"] for b in store.bars(aaa)] == [103.0]
    assert [b.values["Close"] for b in store.bars(aaa, "hourly")] == [105.0]


def test_a_failed_or_skipped_pull_is_logged_and_the_tick_goes_on(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "prelive")
    _status(root, "pair", "prelive")

    def broken(symbol, horizon, last):
        raise RuntimeError("the source is down")

    def no_key(symbol, horizon, last):
        raise FetchSkipped("no key: set FRED_API_KEY")

    store = Store(tmp_path)
    report = tick.run(load(root), store, T0, {"prices": broken, "rates": no_key})
    assert report.pulls == {"prices/AAA": "error: RuntimeError: the source is down",
                            "rates/DGS10": "no key: set FRED_API_KEY",
                            "prices/BBB": "error: RuntimeError: the source is down"}  # fmt: skip
    assert store.last_pull(Source("prices", "AAA")) is None  # so the next tick tries again
    with pytest.raises(ValueError, match=r"no fetcher for dataset\(s\): prices, rates"):
        tick.run(load(root), store, T1, {})
    # Direct tick.pull still logs missing fetchers for ad-hoc pulls.
    statuses = tick.pull(store, {}, {(Source("prices", "AAA"), "daily"): "daily"}, T1)
    assert statuses["prices/AAA"] == "no fetcher for prices"
    assert [p["status"] for p in store.pulls()] == [  # the log keeps each failure's status
        "error: RuntimeError: the source is down",
        "no key: set FRED_API_KEY",
        "error: RuntimeError: the source is down",
        "no fetcher for prices",
    ]


def test_a_first_pull_with_no_bars_reports_no_bars_and_retries_next_tick(tmp_path):
    store = Store(tmp_path)
    calls = 0

    def flaky(symbol, horizon, last):
        nonlocal calls
        if symbol == "BBB":
            return [Bar("2026-01-05T00:00:00+00:00", {"Close": 50.0})]
        calls += 1
        if calls == 1:
            return []
        if calls == 2:
            return [Bar("2026-01-05T00:00:00+00:00", {"Close": 100.0})]
        return []

    aaa, bbb = Source("prices", "AAA"), Source("prices", "BBB")
    needed = {(aaa, "daily"): "daily", (bbb, "daily"): "daily"}
    assert tick.pull(store, {"prices": flaky}, needed, T0) == {
        "prices/AAA": "no bars",
        "prices/BBB": "ok",
    }
    assert store.last_pull(aaa, "daily") is None
    assert store.last_pull(bbb, "daily") == T0
    assert store.pulls()[0] == {
        "dataset": "prices",
        "symbol": "AAA",
        "horizon": "daily",
        "at": T0.isoformat(),
        "status": "no bars",
        "new": 0,
        "revised": 0,
    }
    # Because last_pull stayed None, the next hour retries AAA while BBB stays not due.
    assert tick.pull(store, {"prices": flaky}, needed, T1) == {
        "prices/AAA": "ok",
        "prices/BBB": "not due",
    }
    assert store.last_pull(aaa, "daily") == T1
    # Once bars exist, a later pull with no new bars still reports ok.
    assert tick.pull(store, {"prices": flaky}, {(aaa, "daily"): "daily"}, T2) == {
        "prices/AAA": "ok"
    }
    assert store.last_pull(aaa, "daily") == T2


def test_a_long_error_is_cut_to_300_characters(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "prelive")
    _status(root, "pair", "prelive")

    def verbose(symbol, horizon, last):
        raise RuntimeError("x" * 400)

    report = tick.run(load(root), Store(tmp_path), T0, {"prices": verbose, "rates": verbose})
    assert {len(status) for status in report.pulls.values()} == {300}


def test_paper_trading_strategies_act_once_per_period_with_prices(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live", "daily")
    _status(root, "pair", "prelive", "daily")  # not live: never acts
    reg, store = load(root), Store(tmp_path)
    report = tick.run(reg, store, T0, Fetchers(), code({"hold-a": {"AAA": 1.0}}))
    assert report.actions["strategies/hold-a"] == "acted"
    assert "strategies/pair" not in report.actions
    assert store.ledger("strategies", "hold-a") == [
        {"at": "2026-01-05T00:00:00+00:00", "targets": {"AAA": 1.0}, "prices": {"AAA": 101.0}}
    ]
    # An hour later no new daily bar has closed, so hold-a records nothing (#1262).
    assert tick.run(reg, store, T1, Fetchers(), code({"hold-a": {}})).actions == {
        "strategies/hold-a": "no new bar"
    }
    next_day = Fetchers("2026-01-06T00:00:00+00:00")
    assert tick.run(reg, store, T2, next_day,
                    code({"hold-a": {}})).actions["strategies/hold-a"] == "acted"  # fmt: skip


def test_a_strategy_gets_its_tickers_and_series_and_nothing_more(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live")
    store = Store(tmp_path)
    prior = datetime(2026, 1, 4, 22, tzinfo=UTC)
    store.record(
        Source("prices", "AAA"), [Bar("2026-01-04T00:00:00+00:00", {"Close": 99.0})], prior
    )
    seen = {}

    def targets(data, now):
        seen.update(series=set(data.series), aaa=data.ticker("AAA"), now=now)
        return {"AAA": 1.0}

    tick.run(load(root), store, T0, Fetchers(), lambda s: targets)
    assert seen["series"] == {Source("prices", "AAA"), Source("rates", "DGS10")}
    # The decision at 2026-01-05 00:00 reads only the prior closed bar, and fills at 2026-01-05's.
    assert seen["aaa"] == [Bar("2026-01-04T00:00:00+00:00", {"Close": 99.0})]
    assert seen["now"] == datetime(2026, 1, 5, tzinfo=UTC)
    assert store.ledger("strategies", "hold-a") == [
        {"at": "2026-01-05T00:00:00+00:00", "targets": {"AAA": 1.0}, "prices": {"AAA": 101.0}}
    ]


def test_a_strategy_with_no_code_or_bad_targets_does_not_act(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _status(root, "mix", "live", kind="portfolios")
    store = Store(tmp_path)
    report = tick.run(load(root), store, T0, Fetchers(), code({"pair": {"AAA": 2.0}}))
    assert report.actions["strategies/hold-a"] == "no code"
    assert (
        report.actions["strategies/pair"]
        == "error: StrategyError: pair: the shares sum to more than 1"
    )
    assert (
        store.ledger("strategies", "pair") == [] and store.last_action("strategies", "pair") is None
    )
    assert report.actions["portfolios/mix"] == "hold-a has not acted yet"


def test_a_portfolio_combines_its_strategies_latest_targets_by_weight(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live", "daily")
    _status(root, "pair", "live", "hourly")
    _status(root, "mix", "live", kind="portfolios")
    store = Store(tmp_path)
    targets = {"hold-a": {"AAA": 1.0}, "pair": {"AAA": 0.5, "BBB": -0.5}}
    report = tick.run(load(root), store, T0, Fetchers(), code(targets))
    assert report.actions == {"strategies/hold-a": "acted", "strategies/pair": "acted",
                              "portfolios/mix": "acted"}  # fmt: skip
    entry = store.ledger("portfolios", "mix")[0]
    # 0.25 × hold-a + 0.75 × pair
    assert entry["targets"] == {"AAA": pytest.approx(0.625), "BBB": pytest.approx(-0.375)}
    # Finest horizon is hourly, so both AAA and BBB fill from their hourly bars (#1262).
    assert entry["prices"] == {"AAA": 103.0, "BBB": 104.0}
    # An hour later no new bar has closed, so neither the strategies nor the portfolio records.
    report = tick.run(load(root), store, T1, Fetchers(), code(targets))
    assert report.actions == {"strategies/hold-a": "no new bar", "strategies/pair": "no new bar",
                              "portfolios/mix": "no new bar"}  # fmt: skip


def test_a_portfolio_with_no_weights_gives_each_strategy_an_equal_share(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _write(root, "portfolios", "mix", "name: M\ndescription: D\nstatus: live\nstrategies:\n"
           "  - strategy: hold-a\n  - strategy: pair\n")  # fmt: skip
    store = Store(tmp_path)
    tick.run(
        load(root), store, T0, Fetchers(), code({"hold-a": {"AAA": 1.0}, "pair": {"BBB": 1.0}})
    )
    assert store.ledger("portfolios", "mix")[0]["targets"] == {"AAA": 0.5, "BBB": 0.5}
    report = tick.run(load(root), store, T1, Fetchers(), code({}))
    assert report.actions["portfolios/mix"] == "no new bar"


def test_the_price_is_the_last_bar_with_a_close_or_a_value():
    assert tick.price([]) is None
    assert tick.price([Bar("1", {"Close": 1.0}), Bar("2", {"Volume": 5.0})]) == 1.0
    assert tick.price([Bar("1", {"Close": 1.0}), Bar("2", {"value": 2.0})]) == 2.0
    assert tick.price([Bar("1", {"Volume": 5.0})]) is None


def test_a_ticker_with_no_price_is_left_out_of_the_prices(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live")
    store = Store(tmp_path)
    empty = {"prices": lambda _s, _h, _l: [], "rates": lambda _s, _h, _l: []}
    report = tick.run(load(root), store, T0, empty, code({"hold-a": {"AAA": 1.0}}))
    assert report.actions["strategies/hold-a"] == "no new bar"
    assert store.ledger("strategies", "hold-a") == []
    # A bar with no Close or value still marks a bar start, with no fill price for that ticker.
    no_close = {
        "prices": lambda _s, _h, _l: [Bar("2026-01-05T00:00:00+00:00", {"Volume": 10.0})],
        "rates": lambda _s, _h, _l: [],
    }
    report = tick.run(load(root), store, T0, no_close, code({"hold-a": {"AAA": 1.0}}))
    assert report.actions["strategies/hold-a"] == "acted"
    assert store.ledger("strategies", "hold-a")[0]["prices"] == {}


def test_main_runs_a_tick_on_the_projects_registry_and_prints_it(tmp_path, capsys, monkeypatch):
    def offline(symbol, horizon, last, **rooted):  # a rooted dataset's fetcher gets the root too
        raise FetchSkipped("offline in this test")

    looked_up = []  # a pull logs its error and the tick goes on, so record each host here

    def no_network(host, *_args, **_kwargs):
        looked_up.append(host)
        raise OSError("no network in this test")

    monkeypatch.setattr(socket, "getaddrinfo", no_network)
    for dataset in list(tick.FETCHERS):  # no network, whatever keys the environment holds
        monkeypatch.setitem(tick.FETCHERS, dataset, offline)
    monkeypatch.setattr(tick.snapshots, "pull", lambda *_: {})  # no order books either (#2648)
    monkeypatch.setattr(tick.binance, "pull", lambda *_: {})  # nor Binance's files (#4696)
    monkeypatch.setattr(tick.season_files, "pull", lambda *_: {})  # nor football seasons (#2612)
    monkeypatch.delenv(odds_api.KEY, raising=False)
    report = tick.main(tmp_path, T0)
    assert looked_up == []
    out = capsys.readouterr().out
    keyless = sorted(key for key in report.pulls if key.startswith("the-odds-api/")
                     and key.endswith("/events"))  # fmt: skip
    assert keyless  # a missing key is a hole, and no other skip is (#3596)
    assert json.loads(out) == {"pulls": report.pulls, "actions": report.actions, "stale": keyless}
    assert out.startswith('{"actions": ')  # keys in order, so logs compare line by line


def test_main_reports_a_series_whose_pulls_all_failed_for_two_days(tmp_path, capsys, monkeypatch):
    store = Store(tmp_path)
    store.log_pull(Source("sec-insiders", "320193"), T0 - timedelta(hours=1), "error: 403")
    planned = tick.Report(pulls={"sec-insiders/320193": "not due"})
    checkpoints = []
    keep = lambda: checkpoints.append("kept")  # noqa: E731
    monkeypatch.setattr(tick, "run", lambda reg, store, now, checkpoint: checkpoint() or planned)
    report = tick.main(tmp_path, T0, keep)
    assert checkpoints == ["kept"]  # main passes its checkpoint on (#3616)
    assert report.stale == ["sec-insiders/320193"]
    assert json.loads(capsys.readouterr().out)["stale"] == ["sec-insiders/320193"]


def _pull(dataset, status, hours, symbol="X", horizon="daily"):
    at = (T0 - timedelta(hours=hours)).isoformat()
    return {"at": at, "dataset": dataset, "symbol": symbol, "horizon": horizon, "status": status}


def test_stale_lists_each_series_that_failed_with_no_pass_in_two_days():
    pulls = [
        _pull("sec-insiders", "error: HTTPError: HTTP Error 403: Forbidden", 1),
        _pull("sec-insiders", "error: HTTPError: HTTP Error 403: Forbidden", 2),
        _pull("coinbase", "no fetcher for coinbase", 3, "BTC-USD", "hourly"),
        _pull("fred", "ok", 47.9),  # one pass in the window clears the failures
        _pull("fred", "error: timeout", 1),
        _pull("sec-xbrl", "no bars", 5),  # an empty first pull passes
        _pull("sec-xbrl", "error: IncompleteRead", 1),
        _pull("alpha-vantage", "no data: the quota is used up", 1),  # a skip doesn't fail
        _pull("sec-text", "ok", 48.1),  # a pass before the window doesn't count
        _pull("sec-text", "error: 403", 1),
        _pull("cot", "error: 500", 48.1),  # a failure before the window doesn't count
        _pull("cot", "error: 500", 48),  # the window's first instant counts
    ]
    planned = {f"{p['dataset']}/{p['symbol']}" + ("@hourly" if p["horizon"] == "hourly" else "")
               for p in pulls}  # fmt: skip
    assert tick.stale(pulls, T0, planned) == ["coinbase/BTC-USD@hourly", "cot/X",
                                              "sec-insiders/X", "sec-text/X"]  # fmt: skip
    assert tick.stale([], T0, planned) == []
    assert timedelta(hours=48) == tick.STALE_AFTER


def test_stale_lists_a_series_whose_key_or_contact_is_missing():
    # #3596: The Odds API had no key for weeks, and nothing reported it.
    pulls = [
        _pull("the-odds-api", "no key: set ODDS_API_KEY", 1, "P1/odds"),
        _pull("sec-text", "no contact: set SEC_USER_AGENT", 1),
        _pull("fred", "no key: set FRED_API_KEY", 1),
        _pull("fred", "ok", 2),  # a pass in the window clears it
    ]
    planned = {"the-odds-api/P1/odds", "sec-text/X", "fred/X"}
    assert tick.stale(pulls, T0, planned) == ["sec-text/X", "the-odds-api/P1/odds"]


def test_stale_leaves_out_a_series_that_the_tick_no_longer_plans():
    # #2649: a rename stops pulling the old key, whose failures stay in the log for two days.
    pulls = [
        _pull("sec-insiders", "error: HTTPError: HTTP Error 403: Forbidden", 2, "1770450"),
        _pull("sec-insiders", "error: HTTPError: HTTP Error 403: Forbidden", 1, "320193"),
        _pull("sec-insiders", "ok", 1, "1770450@2019-07-31.."),
    ]
    planned = {"sec-insiders/320193": "not due", "sec-insiders/1770450@2019-07-31..": "ok"}
    assert tick.stale(pulls, T0, planned) == ["sec-insiders/320193"]
    assert tick.stale(pulls, T0, {}) == []


def test_stale_reads_a_record_with_no_horizon_as_daily():
    record = _pull("fred", "error: 500", 1)
    del record["horizon"]
    assert tick.stale([record], T0, {"fred/X"}) == ["fred/X"]


def test_main_takes_the_clocks_time_by_default(tmp_path, monkeypatch):
    seen = {}

    def run(reg, store, now, checkpoint):
        seen.update(now=now, kept=checkpoint())  # by default the checkpoint keeps nothing
        return tick.Report()

    monkeypatch.setattr(tick, "run", run)
    before = datetime.now(UTC)
    tick.main(tmp_path)
    assert seen["kept"] is None
    assert seen["now"].tzinfo is UTC and before <= seen["now"] <= datetime.now(UTC)


def test_a_pull_s_status_never_shows_an_api_key(root, tmp_path, monkeypatch):  # noqa: F811
    monkeypatch.setenv("FRED_API_KEY", "abc123")
    _status(root, "hold-a", "prelive", "daily")

    def leaky(symbol, horizon, last):
        raise RuntimeError("GET https://api.example.org/?api_key=abc123 failed")

    def skipper(symbol, horizon, last):
        raise FetchSkipped("no data: key abc123 used up")

    # The skip comes first, so the tick must go on to the next series after it.
    report = tick.run(load(root), Store(tmp_path), T0, {"prices": skipper, "rates": leaky})
    assert "abc123" not in json.dumps(report.pulls)
    assert report.pulls["prices/AAA"] == "no data: key *** used up"
    assert (
        report.pulls["rates/DGS10"]
        == "error: RuntimeError: GET https://api.example.org/?api_key=*** failed"
    )


def test_a_live_hourly_strategy_reads_its_hourly_bars(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live", "hourly")
    _status(root, "mix", "retired", kind="portfolios")
    store = Store(tmp_path)
    aaa = Source("prices", "AAA")
    store.record(aaa, [Bar("2026-01-05T00:00:00+00:00", {"Close": 7.0})], T0)  # daily only
    # An hourly bar before the one that the tick pulls. The rule reads it. It fills at the
    # close of the pulled bar, and the start of that bar is the time of the decision (#1235).
    midnight = datetime(2026, 1, 5, tzinfo=UTC)  # the "prices" dataset has no back-fill delay
    store.record(aaa, [Bar("2026-01-04T23:00:00+00:00", {"Close": 9.0})], midnight, "hourly")
    seen = []

    def read(strategy):
        def targets(data, now):
            seen.append([b.values["Close"] for b in data.ticker("AAA")])
            return {"AAA": 1.0}

        return targets

    tick.run(load(root), store, T0, Fetchers(), read)
    assert seen == [[9.0]]  # its hourly bar, not the daily 7.0
    assert store.ledger("strategies", "hold-a") == [
        {"at": "2026-01-05T00:00:00+00:00", "targets": {"AAA": 1.0}, "prices": {"AAA": 101.0}}
    ]


def _spoil(store, source):
    """Add a stored line whose time can't be read, as a damaged file has."""
    path = store.root / store._series(source, "daily")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write('{"time": "soon", "values": {"Close": 1.0}, "seen_at": "2026-01-01T00:00+00:00"}\n')


def test_a_bad_stored_row_stops_only_the_units_that_read_it(root, tmp_path):  # noqa: F811  # #4522
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    _status(root, "mix", "live", kind="portfolios")
    store = Store(tmp_path)
    _spoil(store, Source("prices", "BBB"))  # pair and mix hold BBB, and hold-a doesn't
    report = tick.run(load(root), store, T0, Fetchers(), code({"hold-a": {"AAA": 1.0}, "pair": {}}))
    bad = "error: ValueError: Invalid isoformat string: 'soon'"
    assert report.actions["strategies/hold-a"] == "acted"
    assert report.actions["strategies/pair"] == bad
    assert report.actions["portfolios/mix"] == bad
    assert store.ledger("strategies", "pair") == [] == store.ledger("portfolios", "mix")


def test_a_series_that_can_t_be_read_fails_only_its_own_pull(tmp_path):  # #4522
    store, aaa, bbb = Store(tmp_path), Source("prices", "AAA"), Source("prices", "BBB")
    path = store.root / store._series(aaa, "daily")
    path.parent.mkdir(parents=True)
    path.write_text("{broken\n")
    needed = {(aaa, "daily"): "daily", (bbb, "daily"): "daily"}
    got = tick.pull(store, Fetchers(), needed, T0)
    assert got["prices/AAA"].startswith("error: ValueError: ") and got["prices/BBB"] == "ok"
    assert store.last_pull(aaa) is None


def test_a_strategy_s_long_error_is_cut_to_300_characters(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live")
    _status(root, "mix", "retired", kind="portfolios")

    def failing(strategy):
        def targets(data, now):
            raise RuntimeError("x" * 400)

        return targets

    report = tick.run(load(root), Store(tmp_path), T0, Fetchers(), failing)
    assert len(report.actions["strategies/hold-a"]) == 300


def test_hourly_pulls_read_hourly_last_time_and_log_their_horizon_on_failure(tmp_path):
    store = Store(tmp_path)
    aaa, bbb, rate = Source("prices", "AAA"), Source("prices", "BBB"), Source("rates", "DGS10")
    store.record(aaa, [Bar("2025-12-31T00:00:00+00:00", {"Close": 1.0})], T0)  # daily only
    seen: list[str | None] = []

    def hourly_ok(symbol, horizon, last):
        seen.append(last)
        return [Bar("2026-01-05T10:00:00+00:00", {"Close": 2.0})]

    needed = {(aaa, "hourly"): "hourly"}
    tick.pull(store, {"prices": hourly_ok}, needed, T0)
    tick.pull(store, {"prices": hourly_ok}, needed, T1)
    assert seen == [None, "2026-01-05T10:00:00+00:00"]  # hourly last bar, not the daily one

    def broken(symbol, horizon, last):
        raise RuntimeError("down")

    def skipped(symbol, horizon, last):
        raise FetchSkipped("no key")

    other = Source("other", "X")
    failed = {(bbb, "hourly"): "hourly", (rate, "hourly"): "hourly", (other, "hourly"): "hourly"}
    tick.pull(store, {"prices": broken, "rates": skipped}, failed, T0)
    assert [p["horizon"] for p in store.pulls()[-3:]] == ["hourly", "hourly", "hourly"]


def test_sec_insiders_is_pulled_once_a_day_and_clears_cache_between_ticks(root, tmp_path):  # noqa: F811
    from open_familyoffice.data.filings import insiders

    _write(root, "datasets", "sec-insiders", "name: Insiders\ndescription: D\nprovider: SEC\n"
           "url: https://sec.gov\naccess: free\nsurvivorship: free\npublish: raw\n"
           "frequencies: [daily]\n")  # fmt: skip
    _write(root, "tickers", "AAA", "name: A\nmarket: equities\nvenue: NYSE\nregulated: true\n"
           "currency: USD\nsources:\n  - dataset: prices\n    symbol: AAA\n"
           "  - dataset: sec-insiders\n    symbol: '320193'\n")  # fmt: skip
    _status(root, "hold-a", "prelive", "hourly")
    _status(root, "pair", "prelive", "quarterly")
    reg, store = load(root), Store(tmp_path)
    ins = Source("sec-insiders", "320193")
    # Both hourly and quarterly strategies pull sec-insiders once a day at daily bars (#908).
    assert tick.needs(reg)[ins, "daily"] == "daily"
    assert (ins, "hourly") not in tick.needs(reg)

    calls: list[tuple[str, str, str | None]] = []

    def fetch_insiders(symbol, horizon, last, root):
        calls.append((symbol, horizon, last))
        return [Bar("2026-01-05T00:00:00+00:00", {"buys": 100.0, "sells": 0.0})]

    fetchers = {**Fetchers(), "sec-insiders": fetch_insiders}
    insiders._read[(2026, 1)] = None
    assert tick.run(reg, store, T0, fetchers).pulls["sec-insiders/320193"] == "ok"
    assert (2026, 1) not in insiders._read  # cleared at the start of tick.pull
    assert tick.run(reg, store, T1, fetchers).pulls["sec-insiders/320193"] == "not due"
    assert tick.run(reg, store, T2, fetchers).pulls["sec-insiders/320193"] == "ok"
    assert calls == [("320193", "daily", None), ("320193", "daily", "2026-01-05T00:00:00+00:00")]


def test_a_painting_is_pulled_once_a_day_from_its_last_issuer(root):  # noqa: F811
    _write(root, "tickers", "MW-075", "name: M\nmarket: art\nvenue: Masterworks\n"
           "regulated: false\ncurrency: USD\ntradable: false\nsources:\n"
           "  - dataset: prices\n    symbol: '10'\n"
           "  - dataset: prices\n    symbol: '30.75'\n")  # fmt: skip
    needed = tick.needs(load(root))
    assert needed[Source("prices", "30.75"), "daily"] == "daily"
    assert (Source("prices", "10"), "daily") not in needed


def test_an_nft_collection_is_pulled_once_a_day(root):  # noqa: F811
    _write(root, "tickers", "NFT-X", "name: X\nmarket: nft\nvenue: Ethereum\n"
           "regulated: false\ncurrency: ETH\ntradable: false\nsources:\n"
           "  - dataset: prices\n    symbol: '0xab'\n")  # fmt: skip
    assert tick.needs(load(root))[Source("prices", "0xab"), "daily"] == "daily"


def test_hourly_strategy_reads_daily_sec_insiders_when_acting(root, tmp_path):  # noqa: F811
    _write(root, "datasets", "sec-insiders", "name: Insiders\ndescription: D\nprovider: SEC\n"
           "url: https://sec.gov\naccess: free\nsurvivorship: free\npublish: raw\n"
           "frequencies: [daily]\n")  # fmt: skip
    _write(root, "tickers", "AAA", "name: A\nmarket: equities\nvenue: NYSE\nregulated: true\n"
           "currency: USD\nsources:\n  - dataset: prices\n    symbol: AAA\n"
           "  - dataset: sec-insiders\n    symbol: '320193'\n")  # fmt: skip
    _write(root, "strategies", "hold-a", "name: H\ndescription: D\nstatus: live\n"
           "horizon: hourly\ntickers: [AAA]\nparameters: {w: 1}\n"
           "rule:\n  score:\n    sum:\n      of:\n        difference:\n"
           "          a: {insider: {field: buys}}\n          b: {insider: {field: sells}}\n"
           "      window: w\n  sizing: {weights: equal, side: long}\n")  # fmt: skip
    _status(root, "mix", "retired", kind="portfolios")
    store = Store(tmp_path)
    ins = Source("sec-insiders", "320193")
    fetchers = {
        **Fetchers(),
        "sec-insiders": lambda _s, _h, _l: [
            Bar("2026-01-05T00:00:00+00:00", {"buys": 50.0, "sells": 10.0})
        ],
    }
    # The decision is at the start of the newest hourly bar, 00:00, so it reads the insiders'
    # bar of the day before, pulled then. The bar pulled at T0 is not public at 00:00.
    early = datetime(2026, 1, 4, 1, tzinfo=UTC)
    store.record(ins, [Bar("2026-01-04T00:00:00+00:00", {"buys": 50.0, "sells": 10.0})], early)
    # A price bar that is public at 00:00, which the insiders' counts line up with.
    store.record(Source("prices", "AAA"), [Bar("2026-01-04T23:00:00+00:00", {"Close": 9.0})],
                 early, "hourly")  # fmt: skip
    report = tick.run(load(root), store, T0, fetchers)
    assert report.actions["strategies/hold-a"] == "acted"
    assert store.bars(ins, "daily") and not store.bars(ins, "hourly")
    assert store.ledger("strategies", "hold-a")[0]["targets"] == {"AAA": 1.0}


def test_a_portfolio_reads_only_the_bars_closed_by_the_tick(root, tmp_path):  # noqa: F811
    _status(root, "hold-a", "live", "hourly")
    _status(root, "pair", "live", "hourly")
    _status(root, "mix", "live", kind="portfolios")
    # The only bar starts after the tick, so it hasn't closed: nothing acts yet.
    report = tick.run(load(root), Store(tmp_path), T0, Fetchers("2026-01-05T11:00:00+00:00"))
    assert report.actions["portfolios/mix"] == "no new bar"


def test_a_tick_and_a_pull_write_the_state_once(root, tmp_path, monkeypatch):  # noqa: F811
    _status(root, "pair", "live")
    registry, folds, real = load(root), [], Store._fold
    monkeypatch.setattr(
        Store, "_fold", lambda self, updates: (folds.append(len(updates)), real(self, updates))
    )
    fetchers = dict.fromkeys(registry.datasets, lambda *_: [Bar(T0.isoformat(), {"Close": 1.0})])
    tick.pull(Store(tmp_path / "pull"), fetchers, tick.needs(registry), T0)
    pulled = len(tick.needs(registry))
    assert pulled > 1 and folds == [pulled]
    folds.clear()
    tick.run(registry, Store(tmp_path / "run"), T0, fetchers, lambda _: None)
    first, rest = tick.live_first(registry, tick.needs(registry))
    assert rest and folds == [len(first), len(rest)]  # one write before the checkpoint (#3616)


def test_an_hourly_series_is_not_due_again_in_the_hour_of_its_last_pull(tmp_path):
    store, needed = Store(tmp_path), {(Source("prices", "AAA"), "hourly"): "hourly"}
    assert tick.pull(store, Fetchers(), needed, T0) == {"prices/AAA@hourly": "ok"}
    assert tick.pull(store, Fetchers(), needed, T0) == {"prices/AAA@hourly": "not due"}


def test_a_tick_doesn_t_act_on_a_bar_that_has_not_closed_at_its_time(root, tmp_path):  # noqa: F811
    _status(root, "pair", "live")
    store, fetchers = Store(tmp_path), Fetchers(bar_time=T2.isoformat())
    report = tick.run(load(root), store, T0, fetchers, code({"pair": {"AAA": 0.5}}))
    assert report.actions["strategies/pair"] == "no new bar"
    assert store.ledger("strategies", "pair") == []


class Cutoff(BaseException):
    """The run is cut off, as at Modal's time limit, while a pull hangs."""


def test_a_hanging_source_that_no_live_unit_reads_doesn_t_stop_a_live_strategy(root, tmp_path):  # noqa: F811
    # #3616: hold-a is live and reads AAA and DGS10. pair is prelive and also reads BBB, whose
    # source hangs until the run is cut off. hold-a acts, and the tick keeps it, first.
    _status(root, "hold-a", "live")
    _status(root, "pair", "prelive")
    store, fetchers, events = Store(tmp_path), Fetchers(), []
    keep = lambda: events.append("checkpoint")  # noqa: E731

    def hangs(symbol, horizon, last):
        if symbol != "BBB":
            return fetchers._fetch(symbol, horizon, last)
        events.append(("BBB", store.ledger("strategies", "hold-a")))
        raise Cutoff

    with pytest.raises(Cutoff):
        tick.run(load(root), store, T0, {"prices": hangs, "rates": fetchers._fetch},
                 code({"hold-a": {"AAA": 1.0}}), checkpoint=keep)  # fmt: skip
    acted = [{"at": "2026-01-05T00:00:00+00:00", "targets": {"AAA": 1.0}, "prices": {"AAA": 101.0}}]
    assert events == ["checkpoint", ("BBB", acted)]
    assert Store(tmp_path).last_action("strategies", "hold-a") is not None  # the state has it


def test_a_live_unit_s_source_that_hangs_stops_at_its_limit_and_the_others_act(  # noqa: F811
    root,  # noqa: F811
    tmp_path,
    monkeypatch,
):
    # #3624: hold-a reads prices and rates, and pair reads prices only. Rates hang.
    _status(root, "hold-a", "live")
    _status(root, "pair", "live")
    monkeypatch.setattr(tick, "SourceLimit", lambda: SourceLimit(900))
    store, fetchers = Store(tmp_path), Fetchers()

    def hangs(symbol, horizon, last):
        # The limit's own timer, brought forward. The good source keeps its 900 s at any load.
        assert signal.getitimer(signal.ITIMER_REAL)[0] > 0
        signal.setitimer(signal.ITIMER_REAL, 0.01)
        time.sleep(3600)

    rules = code({"hold-a": {"AAA": 1.0}, "pair": {"AAA": 0.5}})
    report = tick.run(load(root), store, T0, {"prices": fetchers._fetch, "rates": hangs}, rules)
    assert report.pulls["rates/DGS10"] == "error: SourceHung: stopped after 900 s"
    assert report.pulls["prices/AAA"] == "ok"
    assert report.pulls["prices/BBB"] == "ok"  # pulled after the hang: each source has its own time
    assert report.actions["strategies/pair"] == "acted"
    assert store.last_pull(Source("rates", "DGS10")) is None  # so the next tick tries again


def test_the_odds_and_the_books_are_under_the_limit_of_their_source(root, tmp_path, monkeypatch):  # noqa: F811
    seen = {}

    class Limit:
        def guard(self, dataset, fetch):
            return fetch if callable(fetch) else (dataset, fetch)

    monkeypatch.setattr(tick, "SourceLimit", Limit)
    monkeypatch.setattr(tick.atp, "fetch", "get-season")
    monkeypatch.setattr(tick.afl, "season_rows", "get-page")
    monkeypatch.setattr(
        tick.betting_paper,
        "pull",
        lambda _r, _s, _n, odds, espn, pages, files: (
            seen.update(o=odds, e=espn, p=pages, f=files) or {}
        ),
    )
    monkeypatch.setattr(
        tick.kalshi_books, "pull", lambda _r, _s, _n, books: seen.update(b=books) or {}
    )
    tick.run(load(root), Store(tmp_path), T0, Fetchers(), odds="get-odds", books="get-books",
             files="get-file")  # fmt: skip
    assert seen == {"o": ("the-odds-api", "get-odds"), "b": ("kalshi", "get-books"),
                    "e": ("espn-tennis", "get-season"),
                    "p": ("afl-tables", "get-page"),
                    "f": ("football-data", "get-file")}  # fmt: skip


def test_the_order_books_are_read_once_the_live_units_work_is_kept(root, tmp_path, monkeypatch):  # noqa: F811
    # #2648: each venue has its own limit, and its status is in the report, so a hole is seen.
    order, guarded = [], []

    class Limit:
        def guard(self, dataset, fetch):
            guarded.append((dataset, fetch))
            return f"guarded {fetch}" if isinstance(fetch, str) else fetch

    def books(registry, store, now, reads):
        order.append((now, reads))
        return {"order-books/kalshi": "ok"}

    def files(registry, store, now, read):  # Binance's daily files come after them (#4696)
        assert store.root == tmp_path
        order.append((now, read))
        return {"binance-book-depth/BTC-USD": "ok"}

    monkeypatch.setattr(tick, "SourceLimit", Limit)
    monkeypatch.setattr(tick.betting_paper, "pull", lambda *_: {})
    monkeypatch.setattr(tick.snapshots, "pull", books)
    monkeypatch.setattr(tick.binance, "pull", files)
    report = tick.run(load(root), Store(tmp_path), T0, Fetchers(),
                      checkpoint=lambda: order.append("kept"), depth={"kalshi": "get"},
                      daily_depth="get-day")  # fmt: skip
    assert order == ["kept", (T0, {"kalshi": "guarded get"}), (T0, "guarded get-day")]
    assert ("binance-book-depth", "get-day") in guarded
    assert report.pulls["binance-book-depth/BTC-USD"] == "ok"
    assert ("order-books/kalshi", "get") in guarded
    assert report.pulls["order-books/kalshi"] == "ok"


def test_the_live_units_series_come_first_in_the_order_they_are_planned(root):  # noqa: F811
    _status(root, "hold-a", "prelive")
    _status(root, "pair", "live")
    registry = load(root)
    first, rest = tick.live_first(registry, tick.needs(registry))
    assert first == {(Source("prices", "AAA"), "daily"): "daily",
                     (Source("prices", "BBB"), "daily"): "daily"}  # fmt: skip
    assert rest == {(Source("rates", "DGS10"), "daily"): "daily"}
    # A traded series' event dates come first too: before #3616 only a graph pulled them.
    aaa = root / "tickers" / "AAA.yaml"
    aaa.write_text(aaa.read_text() + "events: DGS10\n")
    registry = load(root)
    first, rest = tick.live_first(registry, tick.needs(registry, []))
    assert first[Source("rates", "DGS10"), "daily"] == "daily" and rest == {}


def test_a_pull_that_stopped_part_way_keeps_its_bars_and_stays_due(tmp_path):  # #3846
    store, aaa = Store(tmp_path), Source("prices", "AAA")
    seen = []

    def in_parts(symbol, horizon, last):
        seen.append(last)
        if last is None:
            raise FetchSkipped(
                "partial: read 1", [Bar("2026-01-01T00:00:00+00:00", {"Close": 1.0})]
            )
        return [Bar("2026-01-02T00:00:00+00:00", {"Close": 2.0})]

    needed = {(aaa, "daily"): "daily"}
    assert tick.pull(store, {"prices": in_parts}, needed, T0) == {"prices/AAA": "partial: read 1"}
    assert store.last_pull(aaa) is None
    assert (store.pulls()[-1]["status"], store.pulls()[-1]["new"]) == ("partial: read 1", 1)
    # At the same time, the series is still due, and the pull goes on after the bars kept.
    assert tick.pull(store, {"prices": in_parts}, needed, T0) == {"prices/AAA": "ok"}
    assert seen == [None, "2026-01-01T00:00:00+00:00"]
    assert [b.values["Close"] for b in store.bars(aaa)] == [1.0, 2.0]
    assert store.last_pull(aaa) == T0
