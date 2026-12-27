"""No strategy is posted without a backtest (scripts/backtest.py).

The maintainer decided on 2026-11-29 that a strategy can't be posted without its backtest. So
each strategy in the registry needs ``backtests/<id>.json``, written by the script, and the
strategy must not have changed since that run.
"""

# Reads data: backtests, open_familyoffice/strategies, registry/draws, units

import functools
import importlib
import json
import re
import statistics
import sys
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from open_familyoffice import backtests, draw, families, units
from open_familyoffice.costs.contracts import LastDay
from open_familyoffice.evaluation.evaluation import VERDICTS
from open_familyoffice.evaluation.stats.metrics import sharpe_ratio
from open_familyoffice.phases import portfolio_backtests
from open_familyoffice.site.labels import rounded
from open_familyoffice.units import Source

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
backtest = importlib.import_module("backtest")
REGISTRY = units.load()


@pytest.mark.parametrize("strategy", sorted(REGISTRY.strategies))
def test_every_strategy_has_a_backtest_of_its_current_rule(strategy):
    path = backtest.BACKTESTS / f"{strategy}.json"
    run = f"uv run python scripts/backtest.py {strategy} --store <a scratch folder>"
    assert path.exists(), f"{strategy} has no backtest: run `{run}` and commit {path.name}"
    kept = json.loads(path.read_text())
    unit = REGISTRY.strategies[strategy]
    # mutmut rewrites mutated files in mutants/ with trampolines, changing their text hash.
    expected = (
        backtest.fingerprint(unit, ROOT.parent / "open_familyoffice" / "strategies")
        if ROOT.name == "mutants" and unit.rule is None
        else backtest.fingerprint(unit)
    )
    assert kept["fingerprint"] == expected, (
        f"{strategy} changed since its backtest: run `{run}` again and commit {path.name}"
    )
    assert kept.get("context") == backtest.context_fingerprint(REGISTRY, unit), (
        f"{strategy}'s protocol or ticker spreads/contracts changed since its backtest: "
        f"run `{run}` again and commit {path.name}"
    )
    assert kept.get("family") == unit.family, (
        f"{strategy}'s family changed since its backtest: run `{run}` again and commit {path.name}"
    )
    assert kept["strategy"] == strategy
    assert kept["verdict"] in VERDICTS
    assert kept["periods"] > 0 and kept["checks"]
    series = kept.get("series")
    assert series and len(series) == kept["periods"], (
        f"{strategy}'s backtest has no return series, so its page has no charts (#1059): "
        f"run `{run}` again and commit {path.name}"
    )
    for side in ("strategy, net", "buy and hold"):
        summary = {"total", "a year", "volatility", "sharpe", "max drawdown"}
        assert summary <= set(kept[side]) <= summary | {"sortino"}  # Sortino from #1346 on


def test_every_backtest_belongs_to_a_registered_strategy():
    orphans = {p.stem for p in backtest.BACKTESTS.glob("*.json")} - set(REGISTRY.strategies)
    assert not orphans, f"remove the backtests of strategies that are gone: {sorted(orphans)}"


@pytest.mark.parametrize("portfolio", sorted(REGISTRY.portfolios))
def test_every_portfolio_has_a_current_recorded_backtest_and_writeup(portfolio):

    unit = REGISTRY.portfolios[portfolio]
    kept = portfolio_backtests.load_portfolio(unit, registry=REGISTRY)
    assert kept is not None and kept.current, f"{portfolio} needs a current portfolio backtest"
    assert kept.record["portfolio"] == portfolio
    assert kept.record["verdict"] in VERDICTS
    assert kept.record["periods"] > 0 and kept.record["checks"]
    series = kept.record.get("series")
    assert series and len(series) == kept.record["periods"], (
        f"{portfolio}'s backtest has no return series, so its page has no charts (#1059)"
    )
    assert (units.REGISTRY / "portfolios" / f"{portfolio}.md").is_file()


def test_the_fingerprint_changes_with_what_decides_the_result(tmp_path):
    unit = REGISTRY.strategies["spy-intraday-momentum"]
    base = backtest.fingerprint(unit)
    assert backtest.fingerprint(unit) == base  # the same strategy, the same hash
    changed = [
        replace(unit, parameters={**unit.parameters, "first_bar": 4}),
        replace(unit, tickers=("QQQ",)),
        replace(unit, horizon="daily"),
        replace(unit, datasets=(Source("fred", "VIXCLS"),)),
        replace(unit, rule={**unit.rule, "sizing": {"weights": "equal", "side": "long"}}),
        replace(unit, benchmark="cash"),
        replace(unit, benchmark="SPY"),
    ]
    assert len({base, *(backtest.fingerprint(u) for u in changed)}) == len(changed) + 1
    assert backtest.fingerprint(replace(unit, description="new words")) == base
    coded = replace(unit, id="by-hand", rule=None)
    no_module = backtest.fingerprint(coded, tmp_path)
    (tmp_path / "by_hand.py").write_text("def targets(data, now):\n    return {}\n")
    with_module = backtest.fingerprint(coded, tmp_path)
    (tmp_path / "by_hand.py").write_text("def targets(data, now):\n    return {'SPY': 1.0}\n")
    assert len({no_module, with_module, backtest.fingerprint(coded, tmp_path)}) == 3
    sub_coded = replace(unit, id="in-subpkg", rule=None)
    sub_missing = backtest.fingerprint(sub_coded, tmp_path)
    sub_dir = tmp_path / "kalshi" / "trading"
    sub_dir.mkdir(parents=True)
    (sub_dir / "in_subpkg.py").write_text("def step(*a):\n    return [], None\n")
    assert backtest.fingerprint(sub_coded, tmp_path) != sub_missing


def test_a_record_keeps_the_verdict_the_metrics_and_its_return_series():
    unit = REGISTRY.strategies["spy-intraday-momentum"]
    rows = [["2024-01-01T00:00:00+00:00", 0.1, 0.0], ["2025-01-01T00:00:00+00:00", -0.1, 0.2]]
    checks = [{"name": "look-ahead oracle", "passed": True, "reason": "caught"}]
    result = {"series": rows, "verdict": "rejected", "checks": checks,
              "metrics": {"costs": {"value": 0.01, "se": None}, "other": {"value": 9}}}  # fmt: skip
    when = datetime(2026, 11, 29, tzinfo=UTC)
    kept = backtest.record(unit, result, when)
    assert kept["fingerprint"] == backtest.fingerprint(unit)
    assert kept["run"] == when.isoformat()
    assert (kept["start"], kept["end"], kept["periods"]) == (rows[0][0], rows[-1][0], 2)
    assert kept["verdict"] == "rejected" and kept["checks"] == checks
    assert kept["strategy, net"]["total"] == pytest.approx(-0.01)
    assert kept["buy and hold"]["total"] == pytest.approx(0.2)
    assert kept["metrics"] == {"costs": 0.01}  # only the kept metrics
    # The returns, rounded, for the page's charts: derived results, never a price (#878).
    assert kept["series"] == [[t, round(r, 7), round(b, 7)] for t, r, b in rows]
    with_ctx = backtest.record(unit, result, when, REGISTRY)
    assert with_ctx["context"] == backtest.context_fingerprint(REGISTRY, unit)
    assert "1/N" not in kept  # no 1/N run: no key (#1184)
    result["metrics"]["1/N: a year"] = {"value": 0.05, "se": None}
    assert backtest.record(unit, result, when)["1/N"] == {"a year": 0.05}
    assert "bills" not in kept  # a result with no bills: none kept (#1348)
    assert "factors" not in kept  # no fit: no key (#1842)
    result["metrics"] |= {"Carhart: R²": {"value": 0.5, "se": None},
                          "Carhart: periods": {"value": 2, "se": None},
                          "Carhart: left out": {"value": 0, "se": None},
                          "Carhart alpha: a year": {"value": 0.01, "se": 0.02},
                          **{f"Carhart {c}: loading": {"value": 1.0, "se": 0.1}
                             for c in ("Mkt-RF", "SMB", "HML", "Mom")}}  # fmt: skip
    fits = backtest.record(unit, result, when)["factors"]
    assert fits["Carhart"]["alpha"] == [0.01, 0.02] and fits["Carhart"]["r2"] == 0.5
    assert "in_market" not in kept  # no in-market figures: no key (#1535)
    result["metrics"] |= {
        "in-market periods": {"value": 10.0, "se": None},
        "in-market return": {"value": 0.01, "se": 0.002},
        "in-market sharpe": {"value": 0.5, "se": 0.3},
    }
    in_mkt = backtest.record(unit, result, when)["in_market"]
    assert in_mkt["periods"] == 10 and in_mkt["sharpe"] == [0.5, 0.3]


def test_a_record_keeps_its_bills_and_its_ratios_are_over_them():
    from open_familyoffice import backtests
    from open_familyoffice.site.labels import summary

    unit = REGISTRY.strategies["spy-intraday-momentum"]
    rows = [["2024-01-01T00:00:00+00:00", 0.1, 0.0], ["2024-07-01T00:00:00+00:00", -0.05, 0.2],
            ["2025-01-01T00:00:00+00:00", 0.07, 0.1]]  # fmt: skip
    bills = [0.012345678, 0.01, 0.02]
    result = {"series": rows, "verdict": "rejected", "checks": [], "metrics": {}, "bills": bills}
    kept = backtest.record(unit, result, datetime(2026, 12, 2, tzinfo=UTC))
    assert kept["bills"] == [0.0123457, 0.01, 0.02]  # rounded as the series is
    years = 366 / 365.25
    assert kept["strategy, net"]["sharpe"] == pytest.approx(
        summary([0.1, -0.05, 0.07], years, bills)["sharpe"])  # fmt: skip
    assert kept["buy and hold"]["sortino"] == pytest.approx(
        summary([0.0, 0.2, 0.1], years, bills)["sortino"])  # fmt: skip
    table = backtest.table(rows, result)
    assert f"| Sharpe ratio | {kept['strategy, net']['sharpe']:+.2f} |" in table
    text = backtests.dumps(kept)
    assert '  "bills": [0.0123457, 0.01, 0.02],\n  "series": [' in text  # on one line
    assert json.loads(text) == rounded(kept)  # the file rounds each float (#3211)
    assert backtests.Recorded(json.loads(text), True).bills == [0.0123457, 0.01, 0.02]
    assert backtests.Recorded({}, True).bills == []
    assert backtests.TRADES not in kept and backtests.Recorded({}, True).trades == []  # #2757
    kept = backtest.record(unit, result | {"trades": [[0, 0], [2, 2]]}, datetime(2026, 12, 2,
                           tzinfo=UTC))  # fmt: skip
    text = backtests.dumps(kept)
    assert '  "bills": [0.0123457, 0.01, 0.02],\n  "trades": [[0, 0], [2, 2]],\n' in text
    assert json.loads(text) == rounded(kept)  # the file rounds each float (#3211)
    assert backtests.Recorded(json.loads(text), True).trades == [(0, 0), (2, 2)]
    assert "exposures" not in kept  # before #3483
    kept = backtest.record(unit, result | {"exposures": [1.0, 0.123456789, 0.0]},
                           datetime(2026, 12, 2, tzinfo=UTC))  # fmt: skip
    text = backtests.dumps(kept)
    assert '  "exposures": [1.0, 0.1234568, 0.0],\n' in text  # on one line, rounded (#3483)
    assert json.loads(text) == rounded(kept)


def test_a_portfolio_record_goes_stale_when_a_held_ticker_s_costs_change(tmp_path):
    """A held ticker's new spread, contract or hourly source makes the record stale (#3747)."""
    unit = REGISTRY.portfolios["eight-sources-equal-risk"]
    held = [REGISTRY.strategies[h.strategy] for h in unit.holdings]
    ticker = REGISTRY.tickers
    spread = next(t for s in held for t in s.tickers if ticker[t].spread is not None)
    future = next(t for s in held for t in s.tickers if ticker[t].contract is not None)
    hourly = next(t for s in held if s.horizon == "hourly" for t in s.tickers
                  if ticker[t].hourly is not None)  # fmt: skip
    rec = {"portfolio": unit.id,
           "fingerprint": portfolio_backtests.portfolio_fingerprint(REGISTRY, unit),
           "context": portfolio_backtests.portfolio_context(REGISTRY, unit)}  # fmt: skip
    (tmp_path / f"{unit.id}.json").write_text(json.dumps(rec))
    assert portfolio_backtests.load_portfolio(unit, REGISTRY, tmp_path).current
    s, c = ticker[spread].spread, ticker[future].contract
    for name, change in ((spread, {"spread": replace(s, bps=s.bps + 1)}),
                         (future, {"contract": replace(c, multiplier=c.multiplier * 2)}),
                         (hourly, {"hourly": Source("dukascopy", "OTHER")})):  # fmt: skip
        reg = replace(REGISTRY, tickers={**ticker, name: replace(ticker[name], **change)})
        assert portfolio_backtests.portfolio_fingerprint(reg, unit) == rec["fingerprint"]
        assert not portfolio_backtests.load_portfolio(unit, reg, tmp_path).current, name
    # A display field changes nothing, and a record from before #3747 has no context.
    named = replace(REGISTRY, tickers={**ticker, spread: replace(ticker[spread], name="Other")})
    assert portfolio_backtests.load_portfolio(unit, named, tmp_path).current
    (tmp_path / f"{unit.id}.json").write_text(json.dumps({**rec, "context": None}))
    assert not portfolio_backtests.load_portfolio(unit, REGISTRY, tmp_path).current
    assert portfolio_backtests.load_portfolio(unit, REGISTRY, tmp_path / "none") is None


def test_a_portfolio_context_is_the_simulation_cache_s_and_ignores_the_protocol(monkeypatch):
    """One hash keys the cache and the record, so a rejudge stamps a current context."""
    from open_familyoffice.phases import simulated

    unit = REGISTRY.portfolios["eight-sources-equal-risk"]
    context = portfolio_backtests.portfolio_context(REGISTRY, unit)
    assert simulated.unit_keys(REGISTRY, "portfolios", unit.id)[1] == context
    monkeypatch.setattr(backtests, "PROTOCOL_VERSION", 999)
    assert portfolio_backtests.portfolio_context(REGISTRY, unit) == context
    other = REGISTRY.portfolios["fx-hourly-event-clock-invvol"]
    assert portfolio_backtests.portfolio_context(REGISTRY, other) != context


def test_the_context_names_the_futures_whose_rolls_can_move():
    from open_familyoffice import backtests

    def context(registry, unit, version=None):
        return backtests.context_fingerprint(registry, unit, version)

    def still(ticker):
        """The registry with one more future whose rolls don't move."""
        tk = REGISTRY.tickers[ticker]
        day = replace(tk.contract.last_trading_day, moves=False)
        contract = replace(tk.contract, last_trading_day=day)
        return replace(
            REGISTRY, tickers={**REGISTRY.tickers, ticker: replace(tk, contract=contract)}
        )

    hogs = REGISTRY.strategies["hog-corn-ratio-low"]
    assert context(REGISTRY, hogs, 18) != context(REGISTRY, hogs, 17) == context(REGISTRY, hogs, 15)
    # One of its two futures still moves, so the version is 18, and only the names tell them apart.
    assert context(still("HE"), hogs, 18) != context(REGISTRY, hogs, 18)
    assert context(still("HE"), hogs, 17) == context(REGISTRY, hogs, 17)  # before the rule
    assert context(still("LE"), hogs, 18) == context(REGISTRY, hogs, 18)  # not its future
    # Hourly bars keep their stated rolls, and so does CL.
    hourly = replace(hogs, horizon="hourly")
    crude = replace(hogs, tickers=("CL",), reads=(), datasets=())
    for unit in (hourly, crude):
        assert context(REGISTRY, unit, 18) == context(REGISTRY, unit, 17)


def test_context_fingerprint_tracks_protocol_spreads_and_contracts(monkeypatch, tmp_path):
    from datetime import date

    from open_familyoffice import backtests

    spy_unit = REGISTRY.strategies["spy-intraday-momentum"]
    tsm_unit = REGISTRY.strategies["time-series-momentum"]
    base = backtests.context_fingerprint(REGISTRY, spy_unit)
    assert base == backtests.context_fingerprint(REGISTRY, spy_unit)

    # Protocol version bump changes the context hash.
    monkeypatch.setattr(backtests, "PROTOCOL_VERSION", 999)
    assert backtests.context_fingerprint(REGISTRY, spy_unit) != base
    monkeypatch.undo()

    # Versions 11 (#2948), 12 (#3123), 13 (#3118), 14 (#3583) and 15 (#3492) changed the rule
    # for every unit, as 9 did (#2745).
    v9 = backtests.context_fingerprint(REGISTRY, spy_unit, 9)
    v11 = backtests.context_fingerprint(REGISTRY, spy_unit, 11)
    v12 = backtests.context_fingerprint(REGISTRY, spy_unit, 12)
    v13 = backtests.context_fingerprint(REGISTRY, spy_unit, 13)
    v14 = backtests.context_fingerprint(REGISTRY, spy_unit, 14)
    assert backtests.context_fingerprint(REGISTRY, spy_unit, 15) == base
    assert base not in {v9, v11, v12, v13, v14}
    assert v11 != v9
    assert backtests.context_fingerprint(REGISTRY, tsm_unit, 11) != backtests.context_fingerprint(
        REGISTRY, tsm_unit, 10
    )
    assert backtests.context_fingerprint(REGISTRY, spy_unit, 8) != v9
    # Version 8 changed the rule only for a strategy on graph edges (#2744), so it changes
    # only that strategy's hash.
    edged = REGISTRY.strategies["vwehx-cpi-easing"]
    assert edged.edges and not spy_unit.edges
    v8 = backtests.context_fingerprint(REGISTRY, spy_unit, 8)
    assert backtests.context_fingerprint(REGISTRY, spy_unit, 7) == v8
    assert backtests.context_fingerprint(REGISTRY, spy_unit, 6) != v8
    assert backtests.context_fingerprint(REGISTRY, edged, 8) != backtests.context_fingerprint(
        REGISTRY, edged, 7
    )
    # Version 10 changed the rule only for a strategy that trades or reads a future (#2836).
    assert backtests.context_fingerprint(REGISTRY, spy_unit, 10) == v9
    assert backtests.context_fingerprint(REGISTRY, tsm_unit, 10) != backtests.context_fingerprint(
        REGISTRY, tsm_unit, 9
    )
    reader = REGISTRY.strategies["nasdaq-futures-after-oil-falls"]
    read = replace(reader, tickers=("SPY",), reads=reader.reads or ("CL",))
    assert backtests.context_fingerprint(REGISTRY, read, 10) != backtests.context_fingerprint(
        REGISTRY, read, 9
    )

    # A rule that reads a future only through a series: operand reads a future too (#3176).
    oil = REGISTRY.strategies["cad-oil-catch-up"]
    assert Source("yahoo-finance", "CL=F") in oil.datasets
    assert not any(REGISTRY.tickers[t].contract for t in (*oil.tickers, *oil.reads))
    v10, v9 = (backtests.context_fingerprint(REGISTRY, oil, v) for v in (10, 9))
    assert v10 != v9
    for other in ((), (Source("fred", "CPIAUCSL"),)):
        plain = replace(oil, datasets=other)
        assert backtests.context_fingerprint(REGISTRY, plain, 10) == (
            backtests.context_fingerprint(REGISTRY, plain, 9)
        )

    # Spread bps or since change flips the hash; ticker name / checked date does not.
    spy = REGISTRY.tickers["SPY"]
    assert spy.spread is not None
    same_name = replace(REGISTRY, tickers={**REGISTRY.tickers, "SPY": replace(spy, name="Other")})
    assert backtests.context_fingerprint(same_name, spy_unit) == base
    for bad in (
        None,
        replace(spy.spread, bps=spy.spread.bps + 1),
        replace(spy.spread, since=date(2005, 1, 1)),
    ):
        reg = replace(REGISTRY, tickers={**REGISTRY.tickers, "SPY": replace(spy, spread=bad)})
        assert backtests.context_fingerprint(reg, spy_unit) != base

    # Futures contract multiplier, months, trigger, and adjustment each flip the hash.
    base_tsm = backtests.context_fingerprint(REGISTRY, tsm_unit)
    fut_id = next(t for t in tsm_unit.tickers if REGISTRY.tickers[t].contract is not None)
    fut = REGISTRY.tickers[fut_id]
    assert fut.contract is not None
    for bad_contract in (
        None,
        replace(fut.contract, multiplier=fut.contract.multiplier * 2),
        replace(fut.contract, months=("H",)),
        replace(fut.contract, trigger="volume"),
        replace(fut.contract, adjustment="none"),
        replace(fut.contract, last_trading_day=None),
        replace(fut.contract, last_trading_day=LastDay(0, "end", 9)),
    ):
        reg = replace(
            REGISTRY, tickers={**REGISTRY.tickers, fut_id: replace(fut, contract=bad_contract)}
        )
        assert backtests.context_fingerprint(reg, tsm_unit) != base_tsm

    # A ticker's events flip the hash; only a ticker that names them hashes them (#2852).
    kx_unit = REGISTRY.strategies["kalshi-cpi-nowcast-value"]
    kx = REGISTRY.tickers["KALSHI-CPI"]
    assert kx.events == "CPI-RELEASE"
    reg = replace(REGISTRY, tickers={**REGISTRY.tickers, "KALSHI-CPI": replace(kx, events=None)})
    assert backtests.context_fingerprint(reg, kx_unit) != backtests.context_fingerprint(
        REGISTRY, kx_unit
    )

    # backtests.load checks context only when registry is supplied.
    rec = {
        "strategy": spy_unit.id,
        "fingerprint": backtests.fingerprint(spy_unit),
        "context": "stale",
        "run": "2026-11-30T00:00:00+00:00",
    }
    (tmp_path / f"{spy_unit.id}.json").write_text(json.dumps(rec))
    assert backtests.load(spy_unit, tmp_path).current is True
    assert backtests.load(spy_unit, tmp_path, REGISTRY).current is False
    rec["context"] = base
    (tmp_path / f"{spy_unit.id}.json").write_text(json.dumps(rec))
    assert backtests.load(spy_unit, tmp_path, REGISTRY).current is True


def test_pull_strategy_pulls_spinco_prices_and_fails_loudly_on_missing_fetcher(tmp_path):
    import functools

    from open_familyoffice.data.filings import spincos
    from open_familyoffice.store.store import Bar, Store
    from tests.test_spincos import DAY, INLINE, _bars, _form10_world

    # A strategy reading a dataset with no fetcher fails loudly naming the missing dataset (#1121).
    unit = REGISTRY.strategies["spin-offs"]
    with pytest.raises(SystemExit, match=r"spin-offs: no fetcher for dataset\(s\): spinco-prices"):
        backtest.pull_strategy(
            REGISTRY,
            unit,
            tmp_path,
            {"sec-edgar": lambda *_: [], "fred": lambda *_: []},
            datetime(2026, 12, 1, tzinfo=UTC),
        )

    # A strategy reading spinco-prices pulls its prices through spincos.fetch with fake readers.
    small = replace(unit, tickers=("SPINCO-1164863",))
    spin_text = b"The spin-off distribution date will be February 21, 2025."
    sec = _form10_world(
        1164863,
        INLINE,
        {"000000000125000002": spin_text},
    )
    near = _bars(DAY)
    fake_fetchers = {
        spincos.DATASET: functools.partial(spincos.fetch, get=sec, history=lambda _t, _h, _l: near),
        "sec-edgar": lambda _s, _h, _l: [Bar("2025-02-01T00:00:00+00:00", {"spinco": 1164863.0})],
        "fred": lambda _s, _h, _l: [Bar("2025-02-01T00:00:00+00:00", {"value": 4.0})],
        "french-library": lambda _s, _h, _l: [],  # the factors (#1842)
        "yahoo-finance": lambda _s, _h, _l: near,
        "alpha-vantage": lambda _s, _h, _l: [],
    }
    statuses = backtest.pull_strategy(
        REGISTRY, small, tmp_path, fake_fetchers, datetime(2026, 12, 1, tzinfo=UTC)
    )
    assert statuses["spinco-prices/1164863"] == "ok"
    assert Store(tmp_path / small.id).bars(Source(spincos.DATASET, "1164863")) == near


def test_pull_strategy_pulls_an_hourly_rule_s_page_views_as_daily_bars(tmp_path):
    from open_familyoffice.data.macro import wikipedia
    from open_familyoffice.store.store import Bar, Store

    rule = {"score": {"views": {}}, "sizing": {"weights": "equal", "side": "long"}}
    unit = units.Strategy("v", "V", "d", "hourly", "prelive", ("AAPL",), (), {}, rule=rule)
    views = [Bar("2026-11-30T00:00:00+00:00", {wikipedia.VIEWS: 5.0})]
    bar = [Bar("2026-11-30T15:00:00+00:00", {"Close": 1.0, "value": 4.0})]
    fetchers = {"yahoo-finance": lambda *_: bar, "alpha-vantage": lambda *_: [],
                "alpha-vantage-intraday": lambda *_: bar,  # the benchmark SPY's hourly bars
                "fred": lambda *_: bar, wikipedia.DATASET: lambda *_: views,
                "french-library": lambda *_: []}  # the factors (#1842)  # fmt: skip
    now = datetime(2026, 12, 1, tzinfo=UTC)
    statuses = backtest.pull_strategy(REGISTRY, unit, tmp_path, fetchers, now)
    article = Source(wikipedia.DATASET, "Apple_Inc.")
    assert statuses[f"{wikipedia.DATASET}/Apple_Inc."] == "ok"
    assert Store(tmp_path / unit.id).bars(article, "daily") == views
    assert Store(tmp_path / unit.id).bars(Source("yahoo-finance", "AAPL"), "hourly") == bar


# A write-up's opening names the unit it revises, in the words that the draws' steps use.
REVISES = re.compile(r"(?:revising|revise draw for|revision of) `([a-z0-9][a-z0-9._-]*)`")


@functools.cache  # a read of the ledger opens a file for each draw
def _draws():
    """Every draw of the ledger, by its id."""
    return {e["id"]: e for e in draw.entries(units.REGISTRY / "draws")}


def _revised(text):
    """The units that a write-up's opening paragraphs say that it revises (#1217)."""
    opening = text.split("\n## ")[0]
    draws = _draws()
    cited = [draws[i]["unit"] for i in re.findall(r"draw-\d+", opening)
             if i in draws and draws[i]["mode"] == "revise"]  # fmt: skip
    return {*REVISES.findall(opening), *cited}


def test_every_revision_names_the_root_of_its_family():
    def root(unit_id):
        return REGISTRY.strategies[unit_id].family or unit_id

    found = set()
    for strategy in REGISTRY.strategies:
        writeup = units.REGISTRY / "strategies" / f"{strategy}.md"
        if writeup.is_file():
            found |= {(strategy, old) for old in _revised(writeup.read_text(encoding="utf-8"))}
    assert len(found) >= 15  # the revisions on 2026-12-02: the patterns still match
    for strategy, old in sorted(found):
        assert root(strategy) == root(old), (
            f"{strategy} revises {old}: give it `family: {root(old)}` so its DSR counts "
            "its whole family (#1217)"
        )


def test_a_write_up_s_opening_names_what_it_revises():
    assert _revised("# T\n\nDraw `draw-1202045249`: a revise draw for `x`.\n\n## Claim\n") == {
        "treasury-month-end", "x"}  # fmt: skip
    assert _revised("# T\n\nA revision of `a-1`, revising `b`.\n") == {"a-1", "b"}
    assert _revised("# T\n\nDraw `draw-1202032647`: an explore draw.\n") == set()  # explore
    assert _revised("# T\n\nNew.\n\n## Later\n\nA revision of `a` would help.\n") == set()


def _counted(kept):
    """The trials that a record's DSR check counted, from its reason text."""
    reason = next(c["reason"] for c in kept["checks"] if c["name"] == "deflated Sharpe ratio")
    return int(re.search(r"over (\d+) trial", reason).group(1))


def test_dsr_reason_text_gives_the_trial_count():
    oracle = {"name": "look-ahead oracle", "reason": "over 9 trial(s)"}
    dsr = {"name": "deflated Sharpe ratio", "reason": "DSR 0.1, over 4 trial(s)"}
    kept = {"checks": [oracle, dsr]}
    assert _counted(kept) == 4


@pytest.mark.parametrize("strategy", sorted(REGISTRY.strategies))
def test_every_family_member_s_dsr_counts_the_whole_family(strategy):
    """A record made before a later revision counts too few trials, so its DSR is high (#1256)."""
    unit = REGISTRY.strategies[strategy]
    others = families.members(REGISTRY.strategies, unit)
    if not others:
        return
    kept = json.loads((backtest.BACKTESTS / f"{strategy}.json").read_text())
    if not any(c["name"] == "deflated Sharpe ratio" for c in kept["checks"]):
        # A flat run, such as one that earned only the bills, has no DSR to deflate (#1562)
        assert any(c["name"] == "returns vary" and not c["passed"] for c in kept["checks"])
        return
    assert _counted(kept) >= len(others) + 1, (
        f"{strategy}'s DSR counts {_counted(kept)} trial(s), but its family has "
        f"{len(others) + 1}: run `uv run python scripts/backtest.py {strategy}` again"
    )


def test_a_record_names_its_family_when_it_has_one():
    unit = REGISTRY.strategies["treasury-month-end-tlt"]
    rows = [["2024-01-01T00:00:00+00:00", 0.1, 0.0], ["2025-01-01T00:00:00+00:00", -0.1, 0.2]]
    result = {"series": rows, "verdict": "rejected", "checks": [], "metrics": {}}
    when = datetime(2026, 12, 2, tzinfo=UTC)
    assert backtest.record(unit, result, when)["family"] == "treasury-month-end"
    assert "family" not in backtest.record(replace(unit, family=None), result, when)


def _family_world(tmp_path):
    """A registry with a root, two revisions and an unrelated strategy, and their records."""
    base = REGISTRY.strategies["treasury-month-end"]
    root = replace(base, id="r", family=None)
    one, two = replace(base, id="r-one", family="r"), replace(base, id="r-two", family="r")
    other = replace(base, id="other", family=None)
    registry = replace(REGISTRY, strategies={u.id: u for u in (one, root, two, other)})
    times = [f"2026-01-0{d}T05:00:00+00:00" for d in range(1, 5)]
    for unit, returns in ((root, [0.01, 0.02, -0.01, 0.03]), (one, [0.0, 0.01, 0.01, 0.0])):
        result = {"series": [[t, r, 0.0] for t, r in zip(times, returns, strict=True)],
                  "verdict": "rejected", "checks": [], "metrics": {}}  # fmt: skip
        record = backtest.record(unit, result, datetime(2026, 12, 2, tzinfo=UTC), registry)
        (tmp_path / f"{unit.id}.json").write_text(backtests.dumps(record))
    return registry, (root, one, two, other), times


def test_a_family_is_its_root_and_every_unit_that_names_it(tmp_path):
    registry, (root, one, two, other), _ = _family_world(tmp_path)
    assert [u.id for u in families.members(registry.strategies, two)] == ["r-one", "r"]
    assert [u.id for u in families.members(registry.strategies, root)] == ["r-one", "r-two"]
    assert families.members(registry.strategies, other) == []


def test_aligned_compounds_each_return_into_the_run_s_period():
    times = ["2026-01-02T05:00:00+00:00", "2026-01-04T05:00:00+00:00", "2026-01-06T05:00:00+00:00"]
    series = [
        ("2026-01-01T05:00:00+00:00", 9.0),  # before the run: left out
        ("2026-01-02T05:00:00+00:00", 0.01),  # on the first end: in the first period
        ("2026-01-03T00:00:00+00:00", 0.1),  # another hour, and two in one period: compounded
        ("2026-01-04T05:00:00+00:00", 0.1),
        ("2026-01-07T05:00:00+00:00", 9.0),  # after the run: left out
    ]
    assert families.aligned(times, series) == pytest.approx([0.01, 1.1 * 1.1 - 1, 0.0])
    assert families.aligned(times, []) == [0.0, 0.0, 0.0]


def test_recorded_family_reads_the_members_records_onto_the_run(tmp_path):
    registry, (root, one, two, other), times = _family_world(tmp_path)
    assert backtests.recorded_family(registry, other, tmp_path) is None  # a family of one
    family = backtests.recorded_family(registry, two, tmp_path)
    with pytest.raises(ValueError, match=r"^r-one: r-two is in its family and has no current "):
        backtests.recorded_family(registry, one, tmp_path)  # r-two has no record
    rows, variance = family(times[1:], [0.02, 0.0, 0.01])
    assert [pytest.approx(r) for r in ([0.01, 0.01, 0.0], [0.02, -0.01, 0.03])] == rows  # r-one, r
    ratios = [sharpe_ratio(r) for r in [*rows, [0.02, 0.0, 0.01]]]
    assert variance == pytest.approx(statistics.variance(ratios))
    flat_run = family(times[1:], [0.01, 0.01, 0.01])  # a run with no ratio of its own
    assert flat_run[1] == pytest.approx(statistics.variance(ratios[:2]))
    single = replace(registry, strategies={u.id: u for u in (root, two)})
    flat = backtests.recorded_family(single, two, tmp_path)
    assert flat(times, [0.01, 0.01, 0.01, 0.01])[1] == 0.0  # one ratio: no spread


def test_spanned_is_the_run_s_periods_from_a_series_first_return_to_its_last():
    times = [f"2026-01-0{d}T05:00:00+00:00" for d in range(1, 7)]
    inside = [("2026-01-02T12:00:00+00:00", 0.1), ("2026-01-04T05:00:00+00:00", 0.1)]
    assert families.spanned(times, inside) == slice(2, 4)  # the periods ending 3 and 4 Jan
    around = [("2025-12-01T05:00:00+00:00", 0.1), ("2026-02-01T05:00:00+00:00", 0.1)]
    assert families.spanned(times, around) == slice(0, 6)  # it spans every period
    on_first = [("2026-01-01T05:00:00+00:00", 0.1)]
    assert families.spanned(times, on_first) == slice(0, 1)  # in the first period
    before = [("2025-12-01T05:00:00+00:00", 0.1), ("2026-01-01T04:00:00+00:00", 0.1)]
    after = [("2026-01-06T06:00:00+00:00", 0.1), ("2026-02-01T05:00:00+00:00", 0.1)]
    assert families.spanned(times, before) == slice(0, 0) == families.spanned(times, [])
    assert times[families.spanned(times, after)] == []
    assert families.spanned([], inside) == slice(0, 0)


def test_recorded_family_takes_a_member_s_ratio_only_over_its_span(tmp_path):
    registry, (root, one, two, _), _ = _family_world(tmp_path)
    late = [f"2025-12-{d}T05:00:00+00:00" for d in range(28, 32)]  # 4 days before r's record
    times = [*late, *(f"2026-01-0{d}T05:00:00+00:00" for d in range(1, 5))]
    run, bills = [0.01, -0.01] * 4, [0.001] * 8
    rows, variance = backtests.recorded_family(registry, two, tmp_path)(times, run, bills)
    over = [[r - b for r, b in zip(row, bills, strict=True)] for row in [*rows, run]]
    ratios = [sharpe_ratio(over[0][4:]), sharpe_ratio(over[1][4:]), sharpe_ratio(over[2])]
    assert variance == pytest.approx(statistics.variance(ratios))
    assert rows[0][:4] == [0.0] * 4  # the rows stay flat before the record (r-one)


def test_recorded_family_takes_the_ratios_over_the_run_s_bills(tmp_path):
    registry, (_, _, two, _), times = _family_world(tmp_path)
    family = backtests.recorded_family(registry, two, tmp_path)
    run, bills = [0.02, 0.0, 0.01], [0.001, 0.002, 0.004]
    rows, variance = family(times[1:], run, bills)
    over = [[r - b for r, b in zip(row, bills, strict=True)] for row in [*rows, run]]
    assert variance == pytest.approx(statistics.variance([sharpe_ratio(o) for o in over]))
    assert variance != pytest.approx(family(times[1:], run)[1])


def test_a_member_stale_only_by_the_protocol_still_gives_its_returns(tmp_path, monkeypatch):
    registry, (root, _, two, _), times = _family_world(tmp_path)
    monkeypatch.setattr(backtests, "PROTOCOL_VERSION", backtests.PROTOCOL_VERSION + 1)
    kept = backtests.load(root, tmp_path, registry)
    assert not kept.current  # its verdict is stale
    assert backtests.returns_current(kept, registry, root)  # but not its returns (#1562)
    assert backtests.recorded_family(registry, two, tmp_path)(times, [0.0, 0.01, 0.0, 0.02])
    newer = replace(root, parameters={"days": 4})
    assert not backtests.returns_current(kept, registry, newer)  # its rule changed
    ief = registry.tickers[root.tickers[0]]
    spread = registry.tickers["SPY"].spread
    wider = replace(registry, tickers={**registry.tickers, ief.id: replace(ief, spread=spread)})
    assert ief.spread is None and spread is not None
    assert not backtests.returns_current(kept, wider, root)  # its ticker's costs changed


def test_recorded_family_refuses_a_stale_or_seriesless_member(tmp_path):
    registry, (root, _, two, _), _ = _family_world(tmp_path)
    newer = replace(root, parameters={"days": 4})
    changed = replace(registry, strategies={**registry.strategies, "r": newer})
    with pytest.raises(ValueError, match=r"^r-two: r is in its family and has no current "
                                         r"backtest: run `uv run python scripts/backtest\.py r` "
                                         r"first$"):  # fmt: skip
        backtests.recorded_family(changed, two, tmp_path)
    old = json.loads((tmp_path / "r.json").read_text())
    del old["series"]  # a record from before #878
    (tmp_path / "r.json").write_text(json.dumps(old))
    with pytest.raises(ValueError, match=r"^r-two: r is in its family"):
        backtests.recorded_family(registry, two, tmp_path)


def test_a_portfolio_record_keeps_each_member_on_one_line():
    from open_familyoffice import backtests

    kept = {"portfolio": "p", backtests.BILLS: [0.0, 0.0],
            backtests.MEMBERS: {"a": [0.01, -0.02], "b": [0.0, 0.03]},
            backtests.SERIES: [["2024-01-01T00:00:00+00:00", 0.1, 0.0],
                               ["2024-01-02T00:00:00+00:00", 0.2, 0.0]]}  # fmt: skip
    text = backtests.dumps(kept)
    assert '  "members": {\n    "a": [0.01, -0.02],\n    "b": [0.0, 0.03]\n  },\n  "series"' in text
    assert json.loads(text) == rounded(kept)  # the file rounds each float (#3211)
    assert backtests.Recorded(json.loads(text), True).members == {
        "a": [0.01, -0.02],
        "b": [0.0, 0.03],
    }
    assert backtests.Recorded({}, True).members == {}  # a strategy's record, or one before #1351
    kept = backtests.Recorded({backtests.WEIGHTS: {"a": 0.25}, backtests.CONTRIBUTIONS: {"a": 1}},
                              True)  # fmt: skip
    assert (kept.weights, kept.contributions) == ({"a": 0.25}, {"a": 1.0})
    assert backtests.Recorded({}, True).weights == backtests.Recorded({}, True).contributions == {}
    assert json.loads(backtests.dumps({"portfolio": "p", backtests.MEMBERS: {"a": [1]}})) == {
        "portfolio": "p", backtests.MEMBERS: {"a": [1]}}  # fmt: skip


@pytest.mark.parametrize("portfolio", sorted(REGISTRY.portfolios))
def test_every_portfolio_record_keeps_its_members_on_its_times(portfolio):

    unit = REGISTRY.portfolios[portfolio]
    kept = portfolio_backtests.load_portfolio(unit, registry=REGISTRY)
    assert list(kept.members) == [h.strategy for h in unit.holdings], (
        f"{portfolio}'s backtest has no members' series: rerun backtest_portfolios.py (#1351)"
    )
    assert all(len(rs) == kept.record["periods"] for rs in kept.members.values())


def test_a_record_s_metrics_are_annualised_at_its_kept_autocorrelation():
    """A kept Sharpe ratio is shown a year by η(q) at the record's ρ̂₁ (#2745)."""
    from open_familyoffice.site.labels import periods_a_year, yearly

    base = {"periods": 500, "start": "2020-01-01T00:00:00+00:00",
            "end": "2021-12-31T00:00:00+00:00"}  # fmt: skip
    per_year = periods_a_year(500, base["start"], base["end"])
    kept = backtests.Recorded(base | {"metrics": {"sharpe": 0.05, "autocorrelation": 0.2}}, True)
    assert dict(kept.metrics)[yearly("sharpe", 0.05, None, per_year)[0]] == yearly(
        "sharpe", 0.05, None, per_year, 0.2)[1]  # fmt: skip
    old = backtests.Recorded(base | {"metrics": {"sharpe": 0.05}}, True)  # before #2745
    assert old.metrics == [yearly("sharpe", 0.05, None, per_year)]
