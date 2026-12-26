"""Tests for quantitative ticker profile computation, formatting and CLI (#1706)."""

import fcntl
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import quote

import pytest

from open_familyoffice.costs import cash
from open_familyoffice.graph import graphs
from open_familyoffice.graph.graph import Edge
from open_familyoffice.research import profile as tp
from open_familyoffice.research import profile_format as pf
from open_familyoffice.schedule import DAILY
from open_familyoffice.store.store import KNOWN, Bar, Store, series_key
from open_familyoffice.units import Dataset, Registry, Source, Ticker

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ticker_profile as cli_script  # noqa: E402

AT = datetime(2026, 12, 7, 12, 0, tzinfo=UTC)


def _registry():
    ds_p = Dataset(
        "yahoo-finance", "Yahoo", "D", "P", "https://example.com", "free", ("daily",), "free", "raw"
    )
    ds_f = Dataset(
        "fred", "FRED", "D", "F", "https://example.com", "free", ("daily",), "free", "raw"
    )
    tickers = {
        "AAA": Ticker(
            "AAA", "Alpha", "equities", "X", True, "USD", (Source("yahoo-finance", "AAA"),)
        ),
        "SPY": Ticker(
            "SPY", "S&P", "equities", "X", True, "USD", (Source("yahoo-finance", "SPY"),)
        ),
        "AGG": Ticker("AGG", "Bonds", "bonds", "X", True, "USD", (Source("yahoo-finance", "AGG"),)),
        "CPI": Ticker(
            "CPI",
            "CPI",
            "economic",
            "FRED",
            False,
            "USD",
            (Source("fred", "CPIAUCSL"),),
            tradable=False,
        ),
        "FLAT": Ticker(
            "FLAT", "Flat", "equities", "X", True, "USD", (Source("yahoo-finance", "FLAT"),)
        ),
        "ONE": Ticker(
            "ONE", "One", "equities", "X", True, "USD", (Source("yahoo-finance", "ONE"),)
        ),
        "NONE": Ticker(
            "NONE", "None", "equities", "X", True, "USD", (Source("yahoo-finance", "NONE"),)
        ),
    }
    return Registry({"yahoo-finance": ds_p, "fred": ds_f}, tickers, {}, {})


def _days(n: int, gap_at: int | None = None, gap_days: int = 12) -> list[datetime]:
    start = datetime(2025, 1, 2, 21, 0, tzinfo=UTC)
    out = []
    cur = start
    for i in range(n):
        if gap_at is not None and i == gap_at:
            cur += timedelta(days=gap_days)
        else:
            cur += timedelta(days=1)
            while cur.weekday() >= 5:
                cur += timedelta(days=1)
        out.append(cur)
    return out


def _seed_store(tmp_path: Path) -> Store:
    store = Store(tmp_path / "store")
    dates = _days(60, gap_at=30, gap_days=14)
    # Deterministic price path with a clear drawdown and recovery, plus tail moves.
    moves = [
        0.01,
        -0.02,
        0.015,
        0.03,
        -0.04,
        0.02,
        -0.01,
        0.005,
        0.025,
        -0.03,
        0.01,
        -0.08,
        -0.06,
        -0.04,
        0.02,
        0.03,
        0.04,
        0.05,
        0.03,
        0.04,
        0.02,
        -0.015,
        0.01,
        -0.025,
        0.018,
        -0.005,
        0.012,
        -0.018,
        0.022,
        -0.011,
        0.015,
        -0.02,
        0.03,
        -0.01,
        0.008,
        -0.014,
        0.028,
        -0.007,
        0.016,
        -0.019,
        0.021,
        -0.013,
        0.009,
        -0.022,
        0.014,
        -0.008,
        0.019,
        -0.016,
        0.024,
        -0.006,
        0.011,
        -0.017,
        0.027,
        -0.009,
        0.013,
        -0.012,
        0.017,
        -0.004,
        0.02,
    ]
    price = 100.0
    aaa_bars = [Bar(dates[0].isoformat(), {"Close": price})]
    for dt, r in zip(dates[1:], moves, strict=True):
        price *= 1.0 + r
        aaa_bars.append(Bar(dt.isoformat(), {"Close": round(price, 6)}))
    store.record(Source("yahoo-finance", "AAA"), aaa_bars, AT, DAILY)

    spy_p = 400.0
    spy_bars = [Bar(dates[0].isoformat(), {"Close": spy_p})]
    for i, (dt, r) in enumerate(zip(dates[1:], moves, strict=True)):
        spy_p *= 1.0 + 0.5 * r + (0.002 if i % 2 == 0 else -0.001)
        spy_bars.append(Bar(dt.isoformat(), {"Close": round(spy_p, 6)}))
    store.record(Source("yahoo-finance", "SPY"), spy_bars, AT, DAILY)

    # Constant AGG benchmark (zero variance -> correlation None, skipped)
    store.record(
        Source("yahoo-finance", "AGG"),
        [Bar(dt.isoformat(), {"Close": 100.0}) for dt in dates],
        AT,
        DAILY,
    )

    # Bills (DTB3) and market-condition factors (VIXCLS, T10Y2Y)
    store.record(
        cash.RISK_FREE,
        [Bar(dt.isoformat(), {"value": 4.0, KNOWN: dt.timestamp()}) for dt in dates],
        AT,
        DAILY,
    )
    vix = [Bar(dt.isoformat(), {"value": 14.0 + (i % 7) * 3.0}) for i, dt in enumerate(dates)]
    spr = [Bar(dt.isoformat(), {"value": -0.2 + (i % 5) * 0.3}) for i, dt in enumerate(dates)]
    store.record(Source("fred", "VIXCLS"), vix, AT, DAILY)
    store.record(Source("fred", "T10Y2Y"), spr, AT, DAILY)

    # Untradable FRED series with negative and positive values and unrecovered drop
    cpi_vals = [1.0, 2.0, 2.5, 1.5, 0.5, -0.5, 0.0, 0.2, -1.0, -0.5]
    store.record(
        Source("fred", "CPIAUCSL"),
        [Bar(dt.isoformat(), {"value": v}) for dt, v in zip(dates[:10], cpi_vals, strict=True)],
        AT,
        DAILY,
    )

    # Flat tradable ticker and single-bar tradable ticker
    store.record(
        Source("yahoo-finance", "FLAT"),
        [Bar(dt.isoformat(), {"Close": 50.0}) for dt in dates[:6]],
        AT,
        DAILY,
    )
    store.record(
        Source("yahoo-finance", "ONE"), [Bar(dates[0].isoformat(), {"Close": 10.0})], AT, DAILY
    )

    # Dependency-graph edges
    store.save_graph(
        graphs.NAME,
        AT - timedelta(days=1),
        [
            Edge(
                "yahoo-finance/AAA",
                "yahoo-finance/SPY",
                "granger",
                1,
                1,
                0.2,
                0.05,
                0.001,
                0.002,
                "daily",
                "2025-01-01",
                "2026-01-01",
                True,
                True,
            ),
            Edge(
                "fred/CPIAUCSL",
                "yahoo-finance/AAA",
                "pcmci",
                2,
                -1,
                -0.1,
                0.03,
                0.003,
                0.005,
                "daily",
                "2025-01-01",
                "2026-01-01",
                True,
                True,
            ),
        ],
    )
    return store


def test_profile_compute_and_format_for_tradable_ticker(tmp_path):
    reg = _registry()
    store = _seed_store(tmp_path)
    ctx = tp.context(reg, store, AT, first=16, step=10)
    prof = tp.compute(reg.tickers["AAA"], ctx)
    assert prof is not None
    assert prof.ticker == "AAA" and prof.tradable is True and prof.series_kind == "returns"
    assert prof.bars == 60 and prof.periods == 59
    assert prof.gaps.gap_count == 1 and prof.gaps.max_gap_days == pytest.approx(14.0)
    assert prof.used_bills is True and prof.annual_return is not None
    assert prof.annual_volatility is not None and prof.sharpe_over_bills is not None
    assert prof.sharpe_over_bills.se is not None
    assert prof.drawdown is not None and prof.drawdown.max_loss > 0.15
    assert prof.drawdown.recovery_days is not None and prof.drawdown.recovery_days > 0
    assert prof.skew is not None and prof.kurtosis is not None
    assert prof.tail_lower is not None and prof.tail_upper is not None
    assert [a.lag for a in prof.autocorr] == [1, 5, 21]
    assert [b.label for b in prof.by_weekday] == ["Mon", "Tue", "Wed", "Thu", "Fri"]
    assert [b.label for b in prof.by_month] == ["Jan", "Feb", "Mar", "Apr"]
    assert prof.conditions and sum(c.share for c in prof.conditions) == pytest.approx(1.0)
    assert [b.ticker for b in prof.benchmarks] == ["SPY", "AGG"]
    assert prof.benchmarks[0].periods == 59 and prof.benchmarks[0].correlation > 0.9
    assert prof.benchmarks[0].beta.value > 1.0 and prof.benchmarks[0].beta.se is not None
    assert [(e.direction, e.other, e.sign) for e in prof.edges] == [
        ("out", "SPY", 1),
        ("in", "CPI", -1),
    ]

    md = pf.markdown(prof)
    ac0 = prof.autocorr[0]
    c0 = prof.conditions[0]
    for expected in (
        "### Profile numbers: `AAA`",
        "over DTB3",
        "recovered in",
        f"kurtosis {prof.kurtosis:.2f} (normal = 3)",
        "#### Autocorrelation",
        f"| 1 | {ac0.returns:.3f} | {ac0.absolute:.3f} |",
        "#### Day of week",
        "#### Month of year",
        "#### Market conditions (VIXCLS, T10Y2Y)",
        f"{c0.volatility * 100:.3f}% |",
        "#### Correlations and betas",
        "| SPY |",
        "#### Dependency graph edges",
        "Helps predict `SPY`",
        "Helped to predict by `CPI`",
    ):
        assert expected in md
    assert pf._unit_val(0.01, True, 2) == "1.00%" and pf._unit_val(0.01, False, 2) == "0.01"
    html = pf.render_html(prof)
    assert "<table>" in html and "Profile numbers" in html


def test_profile_handles_untradable_flat_single_and_missing(tmp_path):
    reg = _registry()
    store = _seed_store(tmp_path)
    ctx = tp.context(reg, store, AT, first=16, step=10)

    cpi = tp.compute(reg.tickers["CPI"], ctx)
    assert cpi is not None and cpi.series_kind == "changes" and cpi.tradable is False
    assert cpi.annual_return is None and cpi.sharpe_over_bills is None
    assert cpi.drawdown is not None and cpi.drawdown.max_loss == pytest.approx(3.5)
    assert cpi.drawdown.recovery_days is None
    cpi_md = pf.markdown(cpi)
    assert "untradable series" in cpi_md and "unrecovered" in cpi_md

    flat = tp.compute(reg.tickers["FLAT"], ctx)
    assert flat is not None and flat.skew is None and flat.kurtosis is None
    assert flat.tail_lower is None and flat.autocorr[0].returns is None
    assert flat.sharpe_over_bills is not None and flat.sharpe_over_bills.value < 0

    one = tp.compute(reg.tickers["ONE"], ctx)
    assert one is not None and one.periods == 0 and one.drawdown is None
    assert one.gaps.median_days is None and one.autocorr == ()
    one_md = pf.markdown(one)
    assert "single bar" in one_md and "No market-condition data" in one_md
    assert "No benchmark data" in one_md and "No usable edge" in one_md

    assert tp.compute(reg.tickers["NONE"], ctx) is None

    # SPY skips itself as a benchmark
    spy = tp.compute(reg.tickers["SPY"], ctx)
    assert spy is not None and all(b.ticker != "SPY" for b in spy.benchmarks)


def test_profile_without_bills_factors_or_sufficient_benchmark_overlap(tmp_path):
    reg = _registry()
    store = Store(tmp_path / "sparse")
    dates = _days(12)
    store.record(
        Source("yahoo-finance", "AAA"),
        [
            Bar(dt.isoformat(), {"Close": 100.0 + i * (1.0 if i % 2 else -0.5)})
            for i, dt in enumerate(dates)
        ],
        AT,
        DAILY,
    )
    store.record(
        Source("yahoo-finance", "SPY"),
        [Bar(dt.isoformat(), {"Close": 200.0 + i}) for i, dt in enumerate(dates[:3])],
        AT,
        DAILY,
    )
    # Constant AGG benchmark with no bills -> zero variance -> correlation None, skipped
    store.record(
        Source("yahoo-finance", "AGG"),
        [Bar(dt.isoformat(), {"Close": 100.0}) for dt in dates],
        AT,
        DAILY,
    )
    # Only VIXCLS without T10Y2Y -> no condition labels
    store.record(
        Source("fred", "VIXCLS"), [Bar(dt.isoformat(), {"value": 15.0}) for dt in dates], AT, DAILY
    )
    ctx = tp.context(reg, store, AT)
    assert ctx.condition_times == () and ctx.bills == ()
    prof = tp.compute(reg.tickers["AAA"], ctx)
    assert prof is not None and prof.used_bills is False
    assert prof.conditions == () and prof.benchmarks == ()
    assert "raw (DTB3 absent)" in pf.markdown(prof)
    assert prof.skew is not None and prof.tail_lower is None  # n=11 <= TAIL_MIN_K + 1

    # Also test when T10Y2Y exists but total rows < first
    store.record(
        Source("fred", "T10Y2Y"), [Bar(dt.isoformat(), {"value": 0.5}) for dt in dates], AT, DAILY
    )
    assert tp.context(reg, store, AT).condition_times == ()

    # Level drawdown with recovery
    from open_familyoffice.research import profile_stats as ps

    t0, t1, t2, t3 = dates[:4]
    dd_rec = ps.drawdown_levels([t0, t1, t2, t3], [10.0, 12.0, 8.0, 13.0])
    assert dd_rec.max_loss == pytest.approx(4.0) and dd_rec.recovery_days == (t3 - t2).days
    dd_up = ps.drawdown_returns([t0, t1, t2], [0.01, 0.01])
    assert dd_up.max_loss == 0.0 and dd_up.recovery_days == (t1 - t0).days

    # Empty usable bars (for example, non-positive close on tradable ticker with no "value")
    store.record(Source("yahoo-finance", "NONE"), [Bar(t0.isoformat(), {"Close": 0.0})], AT, DAILY)
    assert tp.compute(reg.tickers["NONE"], tp.context(reg, store, AT)) is None
    assert ps.corr([1.0], [1.0]) is None
    assert pf._est(None) == "—" and pf._est(tp.Estimate(1.5, None)) == "1.50"


def test_cli_plan_run_pull_and_main(tmp_path, monkeypatch, capsys):
    reg = _registry()
    store = _seed_store(tmp_path)
    plan = cli_script.plan_for(reg, reg.tickers["AAA"])
    assert (Source("yahoo-finance", "AAA"), DAILY) in plan
    assert (cash.RISK_FREE, DAILY) in plan
    assert (Source("fred", "VIXCLS"), DAILY) in plan
    assert (Source("yahoo-finance", "SPY"), DAILY) in plan

    out = cli_script.run("AAA", registry=reg, store=store, now=AT)
    assert "### Profile numbers: `AAA`" in out

    out_nopull = cli_script.run("AAA", registry=reg, root=store.root, no_pull=True, now=AT)
    assert "### Profile numbers: `AAA`" in out_nopull

    with pytest.raises(SystemExit, match="unknown ticker: NOPE"):
        cli_script.run("NOPE", registry=reg, store=store, now=AT)
    with pytest.raises(SystemExit, match="NONE: no usable bars"):
        cli_script.run("NONE", registry=reg, store=store, now=AT)

    # Pull path with fake fetcher and mocked volume_seed
    from open_familyoffice.store import volume_seed

    dates = _days(6)
    fake_fetchers = {
        "yahoo-finance": lambda sym, since, until: [
            Bar(dt.isoformat(), {"Close": 100.0 + i}) for i, dt in enumerate(dates)
        ],
        "fred": lambda sym, since, until: [Bar(dt.isoformat(), {"value": 4.0}) for dt in dates],
    }
    monkeypatch.setattr(volume_seed, "from_env", lambda: None)
    pulled_md = cli_script.run(
        "AAA", registry=reg, root=tmp_path / "cache", fresh=True, now=AT, fetchers=fake_fetchers
    )
    assert "### Profile numbers: `AAA`" in pulled_md

    # With Modal credentials present
    seeded = []

    def seed(shared, needed):
        """Check that this process holds the lock of each series."""
        for source, horizon in needed:
            name = quote(series_key(source, horizon), safe="")
            with (shared.root / "locks" / f"{name}.lock").open("a") as f, pytest.raises(OSError):
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            seeded.append(source)
        return {}

    monkeypatch.setattr(volume_seed, "from_env", lambda: object())
    monkeypatch.setattr(volume_seed, "seed_apart", seed)
    monkeypatch.setattr(volume_seed, "report", lambda r: "seeded 0")
    cli_script.pull_profile(reg, reg.tickers["AAA"], tmp_path / "cache2", fake_fetchers, AT)
    assert "seeded 0" in capsys.readouterr().err and seeded

    # CLI main
    monkeypatch.setattr(cli_script, "run", lambda ticker, **kw: f"OK {ticker}\n")
    assert cli_script.main(["AAA", "--no-pull", "--store", str(store.root)]) == 0
    assert capsys.readouterr().out == "OK AAA\n"


def test_profile_edge_cases_staggered_factors_two_bars_and_sparse_benchmarks(tmp_path):
    reg = _registry()
    store = Store(tmp_path / "edge")
    dates = _days(12)
    # Two-bar tradable ticker: 1 return, so annual_return exists but sharpe and ann_vol are None
    store.record(
        Source("yahoo-finance", "AAA"),
        [Bar(dates[0].isoformat(), {"Close": 100.0}), Bar(dates[1].isoformat(), {"Close": 105.0})],
        AT,
        DAILY,
    )
    # Single-bar SPY (total_returns empty -> skipped), and AGG absent (recs empty -> skipped)
    store.record(
        Source("yahoo-finance", "SPY"), [Bar(dates[0].isoformat(), {"Close": 400.0})], AT, DAILY
    )
    # Staggered factor start: VIXCLS starts at dates[0], T10Y2Y starts at dates[2]
    store.record(
        Source("fred", "VIXCLS"),
        [Bar(dt.isoformat(), {"value": 15.0 + i}) for i, dt in enumerate(dates)],
        AT,
        DAILY,
    )
    store.record(
        Source("fred", "T10Y2Y"),
        [Bar(dt.isoformat(), {"value": 0.1 * i}) for i, dt in enumerate(dates[2:])],
        AT,
        DAILY,
    )
    ctx = tp.context(reg, store, AT, first=6, step=4)
    assert len(ctx.condition_times) == 10
    assert ctx.benchmark_returns == {}
    prof = tp.compute(reg.tickers["AAA"], ctx)
    assert prof is not None and prof.periods == 1
    assert prof.annual_return is not None and prof.annual_volatility is None
    assert prof.sharpe_over_bills is None

    # Losing series spaced > 1 year apart: wealth < 1 and 0 < ppy < 1 -> negative ann_ret & Sharpe
    wide = [
        datetime(2020, 1, 2, 21, 0, tzinfo=UTC),
        datetime(2022, 1, 2, 21, 0, tzinfo=UTC),
        datetime(2024, 1, 2, 21, 0, tzinfo=UTC),
    ]
    store.record(
        Source("yahoo-finance", "FLAT"),
        [
            Bar(wide[0].isoformat(), {"Close": 100.0}),
            Bar(wide[1].isoformat(), {"Close": 90.0}),
            Bar(wide[2].isoformat(), {"Close": 85.0}),
        ],
        AT,
        DAILY,
    )
    loss_prof = tp.compute(reg.tickers["FLAT"], ctx)
    assert loss_prof is not None
    assert loss_prof.annual_return is not None and loss_prof.annual_return < 0
    assert loss_prof.sharpe_over_bills is not None and loss_prof.sharpe_over_bills.value < 0


def test_profile_format_exact_markdown_for_returns_and_changes():
    from open_familyoffice.evaluation.evaluation import Estimate
    from open_familyoffice.research import profile_types as pt

    ret_prof = pt.Profile(
        ticker="SPY",
        tradable=True,
        series_kind="returns",
        start="2025-01-02",
        end="2025-06-30",
        bars=120,
        periods=119,
        gaps=pt.GapStats(1.0, 7.0, 1, 10.0, "2025-02-01", "2025-02-11"),
        annual_return=0.1234,
        mean_period=0.0005,
        annual_volatility=0.185,
        sharpe_over_bills=Estimate(0.65, 0.25),
        used_bills=True,
        drawdown=pt.DrawdownStats(0.1125, "2025-03-01", "2025-04-01", 21),
        skew=-0.42,
        kurtosis=4.15,
        tail_lower=Estimate(3.2, 0.8),
        tail_upper=Estimate(3.9, 1.0),
        autocorr=(pt.Autocorr(1, -0.045, 0.213, 0.092),),
        by_weekday=(pt.BucketStat("Mon", 24, 0.0012, 0.0025),),
        by_month=(pt.BucketStat("Jan", 21, 0.002, 0.003),),
        conditions=(pt.ConditionStat(1, 80, 0.672, 0.0008, 0.001, 0.009),),
        benchmarks=(pt.BenchmarkStat("AGG", 119, 0.123, Estimate(0.45, 0.12)),),
        edges=(pt.GraphEdgeStat("out", "QQQ", "granger", 1, 1, 0.0025, "daily"),),
    )
    expected = (
        "\n".join(
            [
                "### Profile numbers: `SPY`",
                "",
                "- **History:** 2025-01-02 to 2025-06-30 (120 bars, 119 returns; "
                "median spacing 1.0d, 1 gap(s) > 7d (longest 10d, 2025-02-01 to 2025-02-11)).",
                "- **Return and risk:** annual return 12.34%, annual volatility 18.50%, "
                "Sharpe (over DTB3) 0.65 ± 0.25.",
                "- **Largest loss:** 11.25% (2025-03-01 to 2025-04-01, recovered in 21d).",
                "- **Distribution:** skew -0.42, kurtosis 4.15 (normal = 3), "
                "Hill tail α lower 3.20 ± 0.80, upper 3.90 ± 1.00.",
                "",
                "#### Autocorrelation",
                "",
                "Bartlett IID SE: 0.092.",
                "",
                "| Lag | Raw | Absolute |",
                "| ---: | ---: | ---: |",
                "| 1 | -0.045 | 0.213 |",
                "",
                "#### Day of week",
                "",
                "| Period | n | Mean | SE |",
                "| --- | ---: | ---: | ---: |",
                "| Mon | 24 | 0.120% | 0.250% |",
                "",
                "#### Month of year",
                "",
                "| Period | n | Mean | SE |",
                "| --- | ---: | ---: | ---: |",
                "| Jan | 21 | 0.200% | 0.300% |",
                "",
                "#### Market conditions (VIXCLS, T10Y2Y)",
                "",
                "| Condition | Share | n | Mean | SE | Period std |",
                "| ---: | ---: | ---: | ---: | ---: | ---: |",
                "| 1 | 67.2% | 80 | 0.080% | 0.100% | 0.900% |",
                "",
                "#### Correlations and betas",
                "",
                "| Benchmark | n | Corr | Beta (NW) |",
                "| --- | ---: | ---: | ---: |",
                "| AGG | 119 | 0.123 | 0.45 ± 0.12 |",
                "",
                "#### Dependency graph edges",
                "",
                "- Helps predict `QQQ`: granger, lag 1, sign +, q 0.0025, daily",
            ]
        )
        + "\n"
    )
    assert pf.markdown(ret_prof) == expected

    chg_prof = pt.Profile(
        ticker="CPI",
        tradable=False,
        series_kind="changes",
        start="2025-01-01",
        end="2025-06-01",
        bars=6,
        periods=5,
        gaps=pt.GapStats(30.0, 90.0, 0, 31.0, "2025-01-01", "2025-02-01"),
        annual_return=None,
        mean_period=0.1234,
        annual_volatility=0.4567,
        sharpe_over_bills=None,
        used_bills=False,
        drawdown=pt.DrawdownStats(1.2345, "2025-02-01", "2025-05-01", None),
        skew=None,
        kurtosis=None,
        tail_lower=None,
        tail_upper=None,
        autocorr=(),
        by_weekday=(pt.BucketStat("Wed", 1, 0.123, None),),
        by_month=(),
        conditions=(),
        benchmarks=(),
        edges=(pt.GraphEdgeStat("in", "SPY", "pcmci", 2, -1, 0.01, "monthly"),),
    )
    chg_expected = (
        "\n".join(
            [
                "### Profile numbers: `CPI`",
                "",
                "- **History:** 2025-01-01 to 2025-06-01 (6 bars, 5 changes; "
                "median spacing 30.0d, 0 gap(s) > 90d (longest 31d, 2025-01-01 to 2025-02-01)).",
                "- **Changes:** mean change 0.1234, period std 0.4567 (untradable series).",
                "- **Largest loss:** 1.2345 (2025-02-01 to 2025-05-01, unrecovered).",
                "- **Distribution:** skew —, kurtosis — (normal = 3), "
                "Hill tail α lower —, upper —.",
                "",
                "#### Day of week",
                "",
                "| Period | n | Mean | SE |",
                "| --- | ---: | ---: | ---: |",
                "| Wed | 1 | 0.123 | — |",
                "",
                "#### Market conditions (VIXCLS, T10Y2Y)",
                "",
                "No market-condition data in this store.",
                "",
                "#### Correlations and betas",
                "",
                "No benchmark data in this store.",
                "",
                "#### Dependency graph edges",
                "",
                "- Helped to predict by `SPY`: pcmci, lag 2, sign −, q 0.01, monthly",
            ]
        )
        + "\n"
    )
    assert pf.markdown(chg_prof) == chg_expected


def test_profile_reads_the_named_field_of_a_series_of_several_fields(tmp_path):
    """A COT report has no value: the ticker's value_field names the field to read (#2661)."""
    reg = _registry()
    store = _seed_store(tmp_path)
    cot = Source("cftc-cot", "legacy.LE")
    days = _days(4)
    nets = [10.0, 40.0, 25.0, 55.0]
    bars = [
        Bar(dt.isoformat(), {"noncomm_net": v, "comm_net": -v})
        for dt, v in zip(days, nets, strict=True)
    ]
    store.record(cot, bars, AT, DAILY)
    ctx = tp.context(reg, store, AT, first=16, step=10)
    named = Ticker("COT", "COT", "economic", "CFTC", False, "USD", (cot,), tradable=False,
                   value_field="noncomm_net")  # fmt: skip
    got = tp.compute(named, ctx)
    assert got is not None and got.periods == 3 and got.series_kind == "changes"
    assert got.history == tuple((f"{d:%Y-%m-%d}", v) for d, v in zip(days, nets, strict=True))
    assert got.drawdown is not None and got.drawdown.max_loss == pytest.approx(15.0)
    assert got.mean_period == pytest.approx(15.0)  # the changes 30, -15 and 30
    # A COT bar is known at its release, before the tick saw it: no back-fill delay (#1398)
    early = tp.context(reg, store, days[-1] + timedelta(hours=1), first=16, step=10)
    before = tp.compute(named, early)
    assert before is not None and before.periods == 3
    unnamed = Ticker("COT", "COT", "economic", "CFTC", False, "USD", (cot,), tradable=False)
    assert tp.compute(unnamed, ctx) is None  # no value field, and none named


def test_profile_reads_back_filled_prices_before_the_tick_saw_them(tmp_path):
    """Yahoo's bars count as known a day after their time, not when the tick saw them."""
    reg = _registry()
    store = _seed_store(tmp_path)
    last = _days(60, gap_at=30, gap_days=14)[-1]
    early = tp.context(reg, store, last + timedelta(days=2), first=16, step=10)
    got = tp.compute(reg.tickers["AAA"], early)
    assert got is not None and got.series_kind == "returns" and got.periods == 59


def test_profile_reads_a_ratio_future_back_adjusted_at_its_roll(tmp_path):
    """A future's roll gap is no return in its profile, as in the harness (#2836, #2910).

    Yahoo's ZB=F rose 10.4% on 2015-03-23, the first bar on the June 2015 contract. The gap was
    between two contracts, not a move that a holder earned.
    """
    from dataclasses import replace

    from open_familyoffice.costs.contracts import Contract, LastDay

    store, source = Store(tmp_path / "store"), Source("yahoo-finance", "HE=F")
    days = [datetime(2024, 1, 29, 5, tzinfo=UTC) + timedelta(days=i) for i in range(12)]
    days = [d for d in days if d.weekday() < 5]
    roll = [d.date() for d in days].index(datetime(2024, 2, 6).date())  # 3rd bar of February
    bars = []
    for i, d in enumerate(days):  # 100 before the roll, then 110 from its open on
        price = 100.0 if i < roll else 110.0
        bars.append(Bar(d.isoformat(), {"Open": price, "High": price, "Low": price,
                                        "Close": price, "Volume": 1.0}))  # fmt: skip
    store.record(source, bars, AT, DAILY)
    ctx = tp.context(_registry(), store, AT, first=16, step=10)
    hogs = Contract(400, ("G", "J"), "Yahoo's front month", "provider", "ratio",
                    LastDay(0, "start", 3))  # fmt: skip
    future = Ticker("HE", "Hogs", "futures", "CME", True, "USD", (source,), contract=hogs)
    got = tp.compute(future, ctx)
    assert got is not None and got.periods == len(days) - 2  # the newest isn't settled (#3741)
    assert got.mean_period == pytest.approx(0.0)  # the roll's 10% is gone
    assert got.history[-1][1] == pytest.approx(1.0)
    # The same series with no roll rule, or no contract, keeps the gap as a return.
    for contract in (replace(hogs, last_trading_day=None), replace(hogs, adjustment="none"), None):
        raw = tp.compute(replace(future, contract=contract), ctx)
        assert raw is not None and raw.history[-1][1] == pytest.approx(1.1)
    assert store.records(source)[0]["values"]["Close"] == 100.0  # the store is unchanged


def test_a_tradable_ticker_meets_its_benchmarks_over_bills(tmp_path):
    """Both sides of a benchmark's beta are over bills: a copy of SPY has a beta of exactly 1."""
    store, reg = Store(tmp_path / "store"), _registry()
    dates = _days(30)
    closes = [400.0]
    for i in range(1, len(dates)):
        closes.append(closes[-1] * (1.0 + (0.01 if i % 3 else -0.015)))
    for symbol in ("SPY", "AAA"):  # AAA moves exactly as SPY does
        bars = [Bar(d.isoformat(), {"Close": c}) for d, c in zip(dates, closes, strict=True)]
        store.record(Source("yahoo-finance", symbol), bars, AT, DAILY)
    rates = [Bar(d.isoformat(), {"value": 1.0 if i % 2 else 40.0, KNOWN: d.timestamp()})
             for i, d in enumerate(dates)]  # fmt: skip
    store.record(cash.RISK_FREE, rates, AT, DAILY)
    prof = tp.compute(reg.tickers["AAA"], tp.context(reg, store, AT, first=16, step=10))
    assert prof is not None and [b.ticker for b in prof.benchmarks] == ["SPY"]
    assert prof.benchmarks[0].correlation == pytest.approx(1.0)
    assert prof.benchmarks[0].beta.value == pytest.approx(1.0)


def test_run_reads_its_time_after_the_pull(tmp_path, monkeypatch):
    from open_familyoffice.store import volume_seed

    times, real = [], tp.context

    def context(registry, store, at):
        times.append(at)
        return real(registry, store, at)

    bars = [Bar((AT - timedelta(days=9 - i)).isoformat(), {"Close": 100.0 + i}) for i in range(6)]
    monkeypatch.setattr(volume_seed, "from_env", lambda: None)
    monkeypatch.setattr(cli_script.profile, "context", context)
    start = datetime.now(UTC)
    out = cli_script.run("AAA", registry=_registry(), root=tmp_path,  # no pinned time (#4390)
                         fetchers={"yahoo-finance": lambda *_: bars})  # fmt: skip
    assert "### Profile numbers: `AAA`" in out
    pulls = Store(tmp_path / "shared").pulls()
    assert pulls and all(start <= datetime.fromisoformat(p["at"]) <= times[0] for p in pulls)
