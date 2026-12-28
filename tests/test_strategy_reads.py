"""Read-only signal tickers on strategy specs: the ``reads`` field (#1411)."""

# Reads data: site

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from labinacan.site import build as site_build

from open_familyoffice import backtests, portfolios, strategies, tick, tick_reads, units
from open_familyoffice.costs.quotes import Spread
from open_familyoffice.evaluation import harness
from open_familyoffice.evaluation.harness import Settings
from open_familyoffice.evaluation.stats import fragility
from open_familyoffice.fields import RegistryError
from open_familyoffice.rules import expr, ready, spec
from open_familyoffice.site import site
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import (
    Contract,
    Dataset,
    Holding,
    Portfolio,
    Registry,
    Source,
    Strategy,
    Ticker,
)
from tests.test_harness import FREE

TEMPLATES = Path(__file__).parents[1] / "templates"


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _mini_registry(root: Path, strategy_yaml: str, *, sig_tradable: bool = True) -> Path:
    """Write a minimal registry under ``root`` with datasets, tickers and one strategy."""
    _write(
        root / "datasets" / "prices.yaml",
        "name: Prices\ndescription: D\nprovider: P\nurl: https://example.com\n"
        "access: free\nfrequencies: [daily, hourly]\nsurvivorship: free\npublish: derived\n",
    )
    _write(
        root / "tickers" / "ZN.yaml",
        "name: Ten-Year\nmarket: equities\nvenue: NYSE\nregulated: true\ncurrency: USD\n"
        "sources:\n  - {dataset: prices, symbol: ZN}\n",
    )
    _write(
        root / "tickers" / "GC.yaml",
        f"name: Gold\nmarket: equities\nvenue: COMEX\nregulated: true\ncurrency: USD\n"
        f"tradable: {'true' if sig_tradable else 'false'}\n"
        f"sources:\n  - {{dataset: prices, symbol: GC}}\n",
    )
    _write(
        root / "tickers" / "HG.yaml",
        "name: Copper\nmarket: equities\nvenue: COMEX\nregulated: true\ncurrency: USD\n"
        "sources:\n  - {dataset: prices, symbol: HG}\n",
    )
    _write(root / "strategies" / "s.yaml", strategy_yaml)
    _write(
        root / "portfolios" / "p.yaml",
        "name: P\ndescription: D\nstatus: prelive\nstrategies:\n  - strategy: s\n",
    )
    return root


def _bars(
    start: datetime, closes: list[float], step: timedelta = timedelta(days=1)
) -> list[dict[str, Any]]:
    """Build stored daily bar records from ``start``."""
    out = []
    for i, c in enumerate(closes):
        t = start + i * step
        out.append(
            {
                "time": t.isoformat(),
                "seen_at": (t + timedelta(hours=1)).isoformat(),
                "values": {"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c, "Volume": 1e6},
            }
        )
    return out


def test_registry_loads_reads_allows_untradable_and_keeps_links_traded_only(tmp_path):
    root = _mini_registry(
        tmp_path,
        "name: Signal\ndescription: D\nhorizon: daily\nstatus: prelive\n"
        "tickers: [ZN]\nreads: [GC, HG]\nparameters:\n  w: 2\n"
        "rule:\n  score: return(ratio(ticker(GC), ticker(HG)), w)\n"
        "  sizing: {weights: equal, side: sign}\n",
        sig_tradable=False,
    )
    reg = units.load(root)
    s = reg.strategies["s"]
    assert s.tickers == ("ZN",)
    assert s.reads == ("GC", "HG")
    assert reg.tickers["ZN"].strategies == ["s"]
    assert reg.tickers["GC"].strategies == []
    assert reg.tickers["HG"].strategies == []
    assert reg.portfolios["p"].tickers == ["ZN"]
    assert reg.tickers["GC"].portfolios == []


def test_registry_empty_and_omitted_reads(tmp_path):
    root = _mini_registry(
        tmp_path,
        "name: Empty\ndescription: D\nhorizon: daily\nstatus: prelive\n"
        "tickers: [ZN]\nreads: []\n"
        "rule:\n  score: price\n  sizing: {weights: equal, side: long}\n",
    )
    reg = units.load(root)
    assert reg.strategies["s"].reads == ()


def test_registry_rejects_reads_overlap_unknown_duplicate_and_bad_type(tmp_path):
    overlap = _mini_registry(
        tmp_path / "overlap",
        "name: S\ndescription: D\nhorizon: daily\nstatus: prelive\n"
        "tickers: [ZN, GC]\nreads: [ZN, GC]\n",
    )
    repeated = r"reads repeats ticker\(s\) already in tickers: ZN, GC$"
    with pytest.raises(RegistryError, match=repeated):
        units.load(overlap)

    unknown = _mini_registry(
        tmp_path / "unknown",
        "name: S\ndescription: D\nhorizon: daily\nstatus: prelive\ntickers: [ZN]\nreads: [NOPE]\n",
    )
    with pytest.raises(
        RegistryError, match=r"strategies/s: read ticker 'NOPE' is not in the registry"
    ):
        units.load(unknown)

    dup = _mini_registry(
        tmp_path / "dup",
        "name: S\ndescription: D\nhorizon: daily\nstatus: prelive\n"
        "tickers: [ZN]\nreads: [GC, GC]\n",
    )
    with pytest.raises(RegistryError, match=r"reads names an id twice"):
        units.load(dup)

    bad = _mini_registry(
        tmp_path / "bad",
        "name: S\ndescription: D\nhorizon: daily\nstatus: prelive\ntickers: [ZN]\nreads: GC\n",
    )
    with pytest.raises(RegistryError, match=r"\.yaml: reads is not a list of ids"):
        units.load(bad)


def test_spec_check_accepts_reads_and_rejects_unlisted_tickers():
    rule = expr.compile_rule(
        {"score": "ratio(price, ticker(SLV))", "sizing": {"weights": "equal", "side": "long"}}
    )
    assert spec.check(rule, {}, ("GLD",), reads=("SLV",)) == rule
    with pytest.raises(
        spec.SpecError, match=r"^rule: ticker\(SLV\) isn't one of the strategy's tickers or reads$"
    ):
        spec.check(rule, {}, ("GLD",), reads=("PPLT",))
    # Leaving tickers=None keeps names unchecked even when reads is empty.
    assert spec.check(rule, {}, None, reads=()) == rule


def test_strategies_reads_records_and_visible_records_handle_read_only_tickers(tmp_path):
    ds = {
        "prices": Dataset(
            "prices", "P", "D", "P", "https://e.com", "free", ("daily", "hourly"), "free", "derived"
        ),
        "av-hourly": Dataset(
            "av-hourly", "AV", "D", "AV", "https://e.com", "free", ("hourly",), "free", "derived"
        ),
        "alpha-vantage": Dataset(
            "alpha-vantage",
            "AVD",
            "D",
            "AV",
            "https://e.com",
            "free",
            ("daily",),
            "free",
            "derived",
        ),
        "fred": Dataset(
            "fred", "FRED", "D", "FRED", "https://e.com", "free", ("daily",), "free", "raw"
        ),
    }
    tks = {
        "AAA": Ticker(
            "AAA",
            "A",
            "equities",
            "NYSE",
            True,
            "USD",
            (Source("prices", "AAA"), Source("alpha-vantage", "AAA")),
        ),
        "BBB": Ticker(
            "BBB",
            "B",
            "equities",
            "NYSE",
            True,
            "USD",
            (Source("prices", "BBB"),),
        ),
        "SIG": Ticker(
            "SIG",
            "Sig",
            "equities",
            "NYSE",
            True,
            "USD",
            (Source("prices", "SIG"), Source("alpha-vantage", "SIG")),
            hourly=Source("av-hourly", "SIG"),
        ),
        "SIG2": Ticker(
            "SIG2",
            "Sig2",
            "equities",
            "NYSE",
            True,
            "USD",
            (Source("prices", "SIG2"),),
            hourly=Source("av-hourly", "SIG2"),
        ),
        "RATE": Ticker(
            "RATE",
            "Rate",
            "economic",
            "FRED",
            False,
            "USD",
            (Source("fred", "DTB3"),),
            tradable=False,
        ),
    }
    daily_s = Strategy(
        "d", "D", "D", "daily", "live", ("AAA",), (), {}, benchmark="SIG", reads=("SIG", "RATE")
    )
    hourly_s = Strategy("h", "H", "D", "hourly", "live", ("AAA",), (), {}, reads=("SIG",))
    reg = Registry(ds, tks, {"d": daily_s, "h": hourly_s}, {})

    # Non-benchmark read-only tickers pull prices, not Alpha Vantage dividend pay dates.
    no_bench = replace(daily_s, benchmark=None)
    pulled = strategies.reads(reg, no_bench)
    assert Source("prices", "AAA") in pulled
    assert Source("prices", "SIG") in pulled
    assert Source("fred", "DTB3") in pulled
    assert Source("alpha-vantage", "AAA") in pulled
    assert (
        Source("alpha-vantage", "SIG") not in pulled
    )  # read-only ticker needs no dividend pay dates

    # Deduplication when a read-only ticker is also the benchmark.
    pulled_with_bench = strategies.reads(reg, daily_s)
    assert pulled_with_bench.count(Source("prices", "SIG")) == 1

    # Hourly strategy reads SIG's hourly source.
    assert Source("av-hourly", "SIG") in strategies.reads(reg, hourly_s)

    # Hourly and daily reads of a ticker with an hourly source load both sources (#2614).
    store = Store(tmp_path / "store")
    both = strategies.records(reg, store, [hourly_s, no_bench])
    assert Source("av-hourly", "SIG") in both and Source("prices", "SIG") in both

    # Different hourly-capable tickers read at different horizons do not collide.
    other_daily = Strategy("d2", "D2", "D", "daily", "live", ("BBB",), (), {}, reads=("SIG2",))
    loaded = strategies.records(reg, store, [hourly_s, other_daily])
    assert Source("av-hourly", "SIG") in loaded
    assert Source("prices", "SIG2") in loaded

    # visible_records keeps RATE (fred/DTB3) visible because it is in strategy.reads.
    recs = {
        Source("prices", "AAA"): [],
        Source("prices", "SIG"): [],
        Source("fred", "DTB3"): [
            {
                "time": "2024-01-02T00:00:00+00:00",
                "seen_at": "2024-01-02T01:00:00+00:00",
                "values": {"value": 5.0},
            }
        ],
    }
    wanted, shown = ready.visible_records(reg, no_bench, recs)
    assert Source("fred", "DTB3") in wanted
    assert Source("fred", "DTB3") in shown


def test_tick_active_needs_and_data_at_include_reads(tmp_path):
    ds = {
        "prices": Dataset(
            "prices", "P", "D", "P", "https://e.com", "free", ("daily", "hourly"), "free", "derived"
        ),
        "av-hourly": Dataset(
            "av-hourly", "AV", "D", "AV", "https://e.com", "free", ("hourly",), "free", "derived"
        ),
    }
    tks = {
        "AAA": Ticker("AAA", "A", "equities", "NYSE", True, "USD", (Source("prices", "AAA"),)),
        "SIG": Ticker(
            "SIG",
            "Sig",
            "equities",
            "NYSE",
            True,
            "USD",
            (Source("prices", "SIG"),),
            hourly=Source("av-hourly", "SIG"),
        ),
    }
    rule = expr.compile_rule(
        {"score": "ticker(SIG)", "sizing": {"weights": "equal", "side": "long"}}
    )
    daily_s = Strategy("d", "D", "D", "daily", "live", ("AAA",), (), {}, rule=rule, reads=("SIG",))
    hourly_s = Strategy(
        "h", "H", "D", "hourly", "prelive", ("AAA",), (), {}, rule=rule, reads=("SIG",)
    )
    reg = Registry(ds, tks, {"d": daily_s, "h": hourly_s}, {})

    needs = tick._active_needs(reg)
    assert (Source("prices", "SIG"), "daily") in needs
    assert (Source("av-hourly", "SIG"), "hourly") in needs

    # Paper-trading data_at loads SIG bars for daily_s so targets() reads ticker(SIG).
    store = Store(tmp_path / "store")
    t0 = datetime(2024, 1, 2, 0, tzinfo=UTC)
    store.record(Source("prices", "AAA"), [Bar(t0.isoformat(), {"Close": 100.0})], t0)
    store.record(Source("prices", "SIG"), [Bar(t0.isoformat(), {"Close": 50.0})], t0)
    at = t0 + timedelta(days=1)
    data = tick_reads.data_at(reg, store, daily_s, at)
    targets = strategies.targets_for(daily_s)
    assert targets is not None
    assert targets(data, at) == {"AAA": 1.0}


def test_backtest_fingerprints_and_missing_tickers_track_reads():
    import scripts.backtest as backtest_script

    ds = {
        "prices": Dataset(
            "prices", "P", "D", "P", "https://e.com", "free", ("daily", "hourly"), "free", "derived"
        ),
        "av": Dataset(
            "av", "AV", "D", "AV", "https://e.com", "free", ("hourly",), "free", "derived"
        ),
    }
    sig_plain = Ticker("SIG", "Sig", "equities", "NYSE", True, "USD", (Source("prices", "SIG"),))
    sig_costed = replace(
        sig_plain,
        spread=Spread(5.0, date(2020, 1, 1), "https://e.com", date(2026, 1, 1)),
        contract=Contract(100.0, ("H", "M"), "roll", "open", "none"),
    )
    sig_hourly = replace(sig_plain, hourly=Source("av", "SIG"))
    sig_hourly_alt = replace(sig_plain, hourly=Source("av", "SIG2"))
    aaa = Ticker("AAA", "A", "equities", "NYSE", True, "USD", (Source("prices", "AAA"),))

    rule = expr.compile_rule({"score": "price", "sizing": {"weights": "equal", "side": "long"}})
    base_s = Strategy("s", "S", "D", "daily", "prelive", ("AAA",), (), {}, rule=rule)
    read_s = replace(base_s, reads=("SIG",))
    hourly_s = replace(base_s, horizon="hourly", reads=("SIG",))
    hourly_no_reads = replace(base_s, horizon="hourly")

    # fingerprint: changes when reads is set or altered, unchanged when reads == ().
    assert backtests.fingerprint(base_s) != backtests.fingerprint(read_s)
    assert backtests.fingerprint(read_s) != backtests.fingerprint(
        replace(base_s, reads=("SIG", "AAA"))
    )

    reg_plain = Registry(ds, {"AAA": aaa, "SIG": sig_plain}, {"s": read_s}, {})
    reg_costed = Registry(ds, {"AAA": aaa, "SIG": sig_costed}, {"s": read_s}, {})
    reg_hourly = Registry(ds, {"AAA": aaa, "SIG": sig_hourly}, {"h": hourly_s}, {})
    reg_hourly_alt = Registry(ds, {"AAA": aaa, "SIG": sig_hourly_alt}, {"h": hourly_s}, {})

    # Daily context_fingerprint ignores spread/contract on read-only tickers (never traded/costed).
    assert backtests.context_fingerprint(reg_plain, read_s, 9) == backtests.context_fingerprint(
        reg_costed, read_s, 9
    )
    # Reading a future puts a unit under protocol 10, which adjusts its rolls (#2836).
    # Protocol 11 applies to every unit (#2948), so the test is at 10.
    assert backtests.context_fingerprint(reg_plain, read_s, 10) != backtests.context_fingerprint(
        reg_costed, read_s, 10
    )
    assert backtests.context_fingerprint(reg_plain, read_s, 10) == backtests.context_fingerprint(
        reg_plain, base_s, 10
    )

    # Hourly context_fingerprint tracks a read-only ticker's hourly source (and skips when None).
    assert backtests.context_fingerprint(reg_plain, hourly_s) == backtests.context_fingerprint(
        reg_plain, hourly_no_reads
    )
    assert backtests.context_fingerprint(reg_hourly, hourly_s) != backtests.context_fingerprint(
        reg_plain, hourly_s
    )
    assert backtests.context_fingerprint(reg_hourly, hourly_s) != backtests.context_fingerprint(
        reg_hourly_alt, hourly_s
    )

    # missing_tickers flags missing read-only tickers (using hourly source for hourly strategies).
    bar = [{"time": "2024-01-02T00:00:00+00:00"}]
    assert backtest_script.missing_tickers(reg_plain, read_s, {Source("prices", "AAA"): bar}) == [
        "SIG"
    ]
    assert (
        backtest_script.missing_tickers(
            reg_plain, read_s, {Source("prices", "AAA"): bar, Source("prices", "SIG"): bar}
        )
        == []
    )
    assert backtest_script.missing_tickers(
        reg_hourly, hourly_s, {Source("prices", "AAA"): bar, Source("prices", "SIG"): bar}
    ) == ["SIG"]
    assert (
        backtest_script.missing_tickers(
            reg_hourly, hourly_s, {Source("prices", "AAA"): bar, Source("av", "SIG"): bar}
        )
        == []
    )


def test_harness_evaluates_reads_without_holding_costing_or_benchmarking_them():
    ds = {
        "prices": Dataset(
            "prices", "P", "D", "P", "https://e.com", "free", ("daily",), "free", "derived"
        ),
    }
    zn = Ticker("ZN", "Treasury", "equities", "NYSE", True, "USD", (Source("prices", "ZN"),))
    # Read-only futures tickers on an unregulated venue with unadjusted rolls.
    gc = Ticker(
        "GC",
        "Gold",
        "futures",
        "Unregulated",
        False,
        "USD",
        (Source("prices", "GC"),),
        contract=Contract(100.0, ("G", "J"), "roll", "open", "none"),
    )
    hg = Ticker(
        "HG",
        "Copper",
        "futures",
        "Unregulated",
        False,
        "USD",
        (Source("prices", "HG"),),
        contract=Contract(25000.0, ("H", "K"), "roll", "open", "none"),
    )
    rule = expr.compile_rule(
        {
            "score": "return(ratio(ticker(GC), ticker(HG)), lookback)",
            "sizing": {"weights": "equal", "side": "sign"},
        }
    )
    s = Strategy(
        "cgt",
        "Copper-Gold",
        "D",
        "daily",
        "prelive",
        ("ZN",),
        (),
        {"lookback": 2},
        rule=rule,
        reads=("GC", "HG"),
    )
    reg = Registry(ds, {"ZN": zn, "GC": gc, "HG": hg}, {"cgt": s}, {})
    start = datetime(2024, 1, 2, 0, tzinfo=UTC)
    n = 40
    # GC rises faster than HG so score > 0 and ZN is held long; ZN trends steadily upward.
    records = {
        Source("prices", "ZN"): _bars(start, [100.0 + 0.5 * i for i in range(n)]),
        Source("prices", "GC"): _bars(start, [2000.0 + 20.0 * i for i in range(n)]),
        Source("prices", "HG"): _bars(start, [4.0 + 0.01 * i for i in range(n)]),
    }
    at = start + timedelta(days=n + 1)
    targets = strategies.targets_for(s)
    assert targets is not None

    # Confirm policy holds only ZN and never GC or HG.
    ev = harness.evaluate(reg, records, s, targets, at, Settings(FREE))
    checks = {c.name: c for c in ev.checks}
    # Venue and futures-roll checks must inspect ZN only, never GC or HG.
    assert checks["regulated venues"].passed
    assert "futures roll" not in checks
    # Only data quality names them, once each, because a hole in one stops the rule (#2219).
    named = [c for c in ev.checks if "GC" in c.reason or "HG" in c.reason]
    assert [c.name for c in named] == ["data quality", "data quality"]
    assert ["GC (read, not held)" in c.reason for c in named] == [True, False]
    assert ["HG (read, not held)" in c.reason for c in named] == [False, True]
    # Default benchmark has only 1 traded ticker (ZN), so no 1/N benchmark metric exists.
    assert "1/N" not in ev.metrics
    # ZN was actively held throughout (exposure near 1.0).
    assert ev.metrics["mean gross exposure"].value > 0.8


def test_fragility_scales_read_only_ticker_records_for_strategy_and_portfolio():
    ds = {
        "prices": Dataset(
            "prices", "P", "D", "P", "https://e.com", "free", ("daily",), "free", "derived"
        ),
    }
    aaa = Ticker("AAA", "A", "equities", "NYSE", True, "USD", (Source("prices", "AAA"),))
    sig = Ticker("SIG", "Sig", "equities", "NYSE", True, "USD", (Source("prices", "SIG"),))
    s = Strategy("s", "S", "D", "daily", "prelive", ("AAA",), (), {}, reads=("SIG",))
    p = Portfolio("p", "P", "D", "prelive", (Holding("s", None),), tickers=["AAA"])
    reg = Registry(ds, {"AAA": aaa, "SIG": sig}, {"s": s}, {"p": p})

    # Span the 2008 financial crisis (2008-08-01 to 2008-11-30).
    start = datetime(2008, 7, 25, 21, tzinfo=UTC)
    n = 140
    records = {
        Source("prices", "AAA"): _bars(start, [100.0 * (0.997**i) for i in range(n)]),
        Source("prices", "SIG"): _bars(start, [50.0 * (0.995**i) for i in range(n)]),
    }
    at = start + timedelta(days=n + 1)
    seen_sig_closes: dict[datetime, set[float]] = {}

    def spy_targets(data: strategies.Data, now: datetime) -> dict[str, float]:
        bars = data.ticker("SIG")
        if bars:
            seen_sig_closes.setdefault(now, set()).add(round(bars[-1].values["Close"], 6))
        return {"AAA": 1.0}

    harness.evaluate(reg, records, s, spy_targets, at, Settings(FREE))
    # Under scaled crisis probes (1 - Δ, 1, 1 + Δ), SIG closes must vary at crisis timestamps.
    assert any(len(vals) > 1 for vals in seen_sig_closes.values())

    seen_sig_closes.clear()
    portfolios.evaluate_portfolio(reg, records, p, {"s": spy_targets}, at, Settings(FREE))
    assert any(len(vals) > 1 for vals in seen_sig_closes.values())
    assert fragility is not None


def test_schema_and_strategy_page_render_reads(tmp_path):
    props = expr.schema()["properties"]
    assert props["reads"] == {"type": "array", "items": {"type": "string", "minLength": 1}}

    root = _mini_registry(
        tmp_path / "reg",
        "name: Signal\ndescription: D\nhorizon: daily\nstatus: prelive\n"
        "tickers: [ZN]\nreads: [GC, HG]\n"
        "rule:\n  score: ticker(GC)\n  sizing: {weights: equal, side: long}\n",
    )
    out_with = tmp_path / "out_with"
    site_build.build(out_with, templates=TEMPLATES, sections=(site.units_section(root),))
    html_with = (out_with / "strategies" / "s.html").read_text(encoding="utf-8")
    assert "Read-only tickers" in html_with
    assert "tickers/GC.html" in html_with
    assert "tickers/HG.html" in html_with

    root_plain = _mini_registry(
        tmp_path / "reg_plain",
        "name: Plain\ndescription: D\nhorizon: daily\nstatus: prelive\n"
        "tickers: [ZN]\n"
        "rule:\n  score: price\n  sizing: {weights: equal, side: long}\n",
    )
    out_plain = tmp_path / "out_plain"
    site_build.build(out_plain, templates=TEMPLATES, sections=(site.units_section(root_plain),))
    html_plain = (out_plain / "strategies" / "s.html").read_text(encoding="utf-8")
    assert "Read-only tickers" not in html_plain
