"""Tests for the historical size-tercile net-of-costs Piotroski report (#811)."""

# Reads data: registry/corrections/equity-totals.json

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.data.markets.actions import CLOSE, DIVIDEND
from open_familyoffice.rules import piotroski, piotroski_report
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Dataset, Registry, Source, Ticker
from tests.test_share_counts import millions


def _bar(day: str, value: float, known_day: str) -> Bar:
    known = datetime.fromisoformat(f"{known_day}T00:00:00+00:00").timestamp()
    return Bar(f"{day}T00:00:00+00:00", {"value": value, KNOWN: known})


def _daily_bars(
    start_day: str, days: int, start_px: float, daily_ret: float, div_day: int = -1
) -> list[Bar]:
    t0 = datetime.fromisoformat(f"{start_day}T00:00:00+00:00")
    out: list[Bar] = []
    px = start_px
    for i in range(days):
        t = t0 + timedelta(days=i)
        if t.weekday() >= 5:
            continue
        px *= 1.0 + daily_ret
        vals: dict[str, float] = {
            CLOSE: px,
            "High": px * 1.01,
            "Low": px * 0.99,
            KNOWN: (t + timedelta(days=1)).timestamp(),
        }
        if i == div_day:
            vals[DIVIDEND] = 0.5
        out.append(Bar(t.isoformat(), vals))
    return out


def _xbrl_history(strong: bool, equity: float, shares: float) -> dict[str, list[Bar]]:
    years = [2010, 2011, 2012, 2013, 2014]
    out: dict[str, list[Bar]] = {
        "assets": [_bar(f"{y}-12-31", 1000.0, f"{y + 1}-02-15") for y in years],
        "equity": [_bar(f"{y}-12-31", equity, f"{y + 1}-02-15") for y in years],
        "current_liabilities": [_bar(f"{y}-12-31", 200.0, f"{y + 1}-02-15") for y in years],
    }
    if strong:
        out["net_income"] = [
            _bar(f"{y}-12-31", 40.0 + 10.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["operating_cash_flow"] = [
            _bar(f"{y}-12-31", 60.0 + 15.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["long_term_debt"] = [
            _bar(f"{y}-12-31", 400.0 - 40.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["current_assets"] = [
            _bar(f"{y}-12-31", 250.0 + 30.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["shares_outstanding"] = [
            _bar(f"{y + 1}-01-31", shares - i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["revenue"] = [
            _bar(f"{y}-12-31", 900.0 + 100.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["cogs"] = [
            _bar(f"{y}-12-31", 650.0 + 50.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
    else:
        out["net_income"] = [
            _bar(f"{y}-12-31", -10.0 - 10.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["operating_cash_flow"] = [
            _bar(f"{y}-12-31", -20.0 - 15.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["long_term_debt"] = [
            _bar(f"{y}-12-31", 200.0 + 40.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["current_assets"] = [
            _bar(f"{y}-12-31", 400.0 - 30.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["shares_outstanding"] = [
            _bar(f"{y + 1}-01-31", shares + 5.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["revenue"] = [
            _bar(f"{y}-12-31", 1200.0 - 100.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
        out["cogs"] = [
            _bar(f"{y}-12-31", 700.0 - 20.0 * i, f"{y + 1}-02-15") for i, y in enumerate(years)
        ]
    return out


def test_quarter_starts_and_short_range(tmp_path):
    start = datetime(2013, 1, 1, tzinfo=UTC)
    end = datetime(2014, 1, 1, tzinfo=UTC)
    qs = piotroski_report.quarter_starts(start, end)
    assert qs == [
        datetime(2013, 1, 1, tzinfo=UTC),
        datetime(2013, 4, 1, tzinfo=UTC),
        datetime(2013, 7, 1, tzinfo=UTC),
        datetime(2013, 10, 1, tzinfo=UTC),
        datetime(2014, 1, 1, tzinfo=UTC),
    ]
    # Mid-quarter start skips the earlier quarter-start.
    assert piotroski_report.quarter_starts(datetime(2013, 2, 15, tzinfo=UTC), end) == qs[1:]
    # Dividend on start_ts is excluded; dividend-only and zero-close bars do not break exit_px.
    ret = piotroski_report._period_return(
        [
            Bar("2013-01-01T00:00:00+00:00", {CLOSE: 10.0, DIVIDEND: 0.25}),
            Bar("2013-01-01T00:00:00+00:00", {CLOSE: 0.0, DIVIDEND: 0.25}),
            Bar("2013-02-01T00:00:00+00:00", {DIVIDEND: 0.5}),
            Bar("2013-03-31T00:00:00+00:00", {CLOSE: 11.0}),
            Bar("2013-04-01T00:00:00+00:00", {CLOSE: 0.0}),
        ],
        datetime(2013, 1, 1, tzinfo=UTC),
        datetime(2013, 4, 1, tzinfo=UTC),
    )
    assert ret == (pytest.approx(0.15), pytest.approx(11.0))
    # Future membership bar or bar missing member key is False in _is_member.
    assert not piotroski_report._is_member(
        [
            Bar("2013-01-01T00:00:00+00:00", {}),
            Bar("2014-01-01T00:00:00+00:00", {"member": 1.0}),
        ],
        datetime(2013, 4, 1, tzinfo=UTC),
    )
    # Exact long_short weights (+0.5 / -0.5), pure short borrow cost, and zero-sd t_stat.
    hi_row = piotroski.Score(
        "H", datetime(2013, 1, 1, tzinfo=UTC).date(), 1, 1, 1, 1, 1, 1, 1, 1, 1, 9
    )
    lo_row = piotroski.Score(
        "L", datetime(2013, 1, 1, tzinfo=UTC).date(), 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
    )
    assert piotroski_report._weights([hi_row, lo_row], "long_short", 8, 1) == {"H": 0.5, "L": -0.5}
    borrow_only = piotroski_report._trade_cost(
        {"L": -0.5}, {"L": -0.5}, {"L": 10.0}, {}, "2013-04", 90
    )
    assert borrow_only == pytest.approx(0.5 * 90 * 0.002 / 360)
    # Entry cost charges IBKR commission (no spread) plus half-spread when spread is present.
    no_spread = piotroski_report._trade_cost({}, {"H": 1.0}, {"H": 100.0}, {}, "2013-04", 90)
    assert no_spread == pytest.approx(5.0 / 100_000.0)
    with_spread = piotroski_report._trade_cost(
        {}, {"H": 1.0}, {"H": 100.0}, {"H": {"2013-04": 0.01}}, "2013-04", 90
    )
    assert with_spread == pytest.approx(5.0 / 100_000.0 + 0.005)
    # Summarize: empty returns -> 0.0 monthly; non-zero returns -> monthly=mean/3 and exact t_stat.
    assert piotroski_report._summarize("high_8_9", "all", [], [], 0.0, 0.0).monthly_return == 0.0
    assert (
        piotroski_report._summarize("high_8_9", "all", [0.0, 0.0], [0, 0], 0.0, 0.5).t_stat == 0.0
    )
    non_zero = piotroski_report._summarize("high_8_9", "all", [0.03, 0.09], [1, 1], 0.0, 0.5)
    assert non_zero.monthly_return == pytest.approx(0.02)
    assert non_zero.t_stat == pytest.approx(2.0)
    # Empty report formatting and partial formatting without long_short.
    assert "Comparison" not in piotroski_report.format_historical_report([], start=start, end=end)
    partial = [
        piotroski_report.PortfolioStats("all_cheap", "all", 4, 4, 2.0, 0.05, 0.004, 1.0, 0.01),
        piotroski_report.PortfolioStats("high_8_9", "all", 4, 4, 1.0, 0.10, 0.008, 1.5, 0.01),
    ]
    partial_text = piotroski_report.format_historical_report(partial, start=start, end=end)
    assert "Comparison (all cheap):" in partial_text
    assert "Comparison (long-short" not in partial_text
    # Fewer than 2 quarter starts returns empty list.
    reg = Registry({}, {}, {}, {})
    assert (
        piotroski_report.historical_report(Store(tmp_path), reg, [], start=start, end=start) == []
    )


def test_historical_report_net_of_spreads_and_borrow_by_size_tercile(tmp_path):
    datasets = {
        "yahoo-finance": Dataset(
            "yahoo-finance", "Y", "", "Y", "", "free", ("daily",), "biased", "none"
        ),
        "sec-xbrl": Dataset("sec-xbrl", "S", "", "S", "", "free", ("quarterly",), "free", "raw"),
        "index-history": Dataset(
            "index-history", "I", "", "I", "", "free", ("daily",), "free", "raw"
        ),
    }
    specs = [
        ("SM_HI", "101", True, 500.0, 20.0, 10.0, 0.001),
        ("SM_LO", "102", False, 500.0, 20.0, 10.0, -0.001),
        ("LG_HI", "103", True, 5000.0, 200.0, 10.0, 0.0005),
        ("LG_LO", "104", False, 5000.0, 200.0, 10.0, -0.0005),
        ("EXP_1", "105", True, 50.0, 200.0, 20.0, 0.0002),
        ("NO_MEM", "106", True, 10000.0, 200.0, 10.0, 0.0002),
    ]
    tickers = {
        tid: Ticker(
            tid,
            tid,
            "us_equities",
            "NYSE",
            True,
            "USD",
            (
                Source("yahoo-finance", tid),
                Source("sec-xbrl", cik),
                Source("index-history", f"IDX_{tid}"),
            ),
        )
        for tid, cik, *_ in specs
    }
    reg = Registry(datasets, tickers, {}, {})
    store = Store(tmp_path)
    seen = datetime(2015, 6, 1, tzinfo=UTC)
    for tid, cik, strong, eq, sh, px, ret in specs:
        for fld, bars in _xbrl_history(strong, eq, sh).items():
            store.record(Source("sec-xbrl", f"{cik}.{fld}"), millions(bars), seen)
        store.record(
            Source("yahoo-finance", tid),
            _daily_bars("2011-01-03", 1450, px, ret, div_day=900),
            seen,
        )
        if tid != "NO_MEM":
            store.record(
                Source("index-history", f"sp100.IDX_{tid}"),
                [
                    Bar(
                        "2010-01-01T00:00:00+00:00",
                        {"member": 1.0, KNOWN: datetime(2010, 1, 1, tzinfo=UTC).timestamp()},
                    )
                ],
                seen,
            )

    start = datetime(2013, 4, 1, tzinfo=UTC)
    end = datetime(2014, 10, 1, tzinfo=UTC)
    stats = piotroski_report.historical_report(
        store, reg, ["UNKNOWN", *tickers], start=start, end=end, bm_quantile=0.2
    )
    by_key = {(s.tercile, s.portfolio): s for s in stats}
    assert len(stats) == len(piotroski_report.BUCKETS) * len(piotroski_report.PORTFOLIOS)
    # High F-score outperforms Low F-score and long-short pays positive borrow + spread costs.
    assert by_key[("all", "high_8_9")].active_periods == 6
    assert by_key[("all", "high_8_9")].mean_holdings == pytest.approx(2.0)
    assert by_key[("all", "low_0_1")].active_periods == 6
    assert by_key[("all", "high_8_9")].annual_return == pytest.approx(0.2411795, rel=1e-4)
    assert by_key[("all", "high_8_9")].annual_return > by_key[("all", "low_0_1")].annual_return
    assert by_key[("all", "high_8_9")].total_cost > 0.0
    assert 0.0 < by_key[("all", "long_short")].annual_return < 0.5
    assert 0.0 < by_key[("all", "long_short")].total_cost < 0.2

    text = piotroski_report.format_historical_report(stats, start=start, end=end)
    assert "Comparison (all cheap):" in text
    assert "Comparison (long-short 8-9 vs 0-1):" in text
    assert "spreads.py" in text
    assert "0.20%/yr short borrow" in text
    assert "Piotroski's (2000) publication (post-publication-decay.md).\n" in text
    assert "Survivorship warning:" in text

    # Exactly two quarter starts runs one holding period (16 bucket x portfolio rows).
    one_qtr = piotroski_report.historical_report(
        store,
        reg,
        list(tickers),
        start=datetime(2013, 4, 1, tzinfo=UTC),
        end=datetime(2013, 7, 1, tzinfo=UTC),
        bm_quantile=0.2,
    )
    assert len(one_qtr) == len(stats)
    one_qtr_by_key = {(s.tercile, s.portfolio): s for s in one_qtr}
    assert one_qtr_by_key[("all", "all_cheap")].annual_return > -0.5

    # Running with index=None disables index-history gating and includes cheap NO_MEM.
    no_idx = piotroski_report.historical_report(
        store, reg, list(tickers), start=start, end=end, bm_quantile=0.1, index=None
    )
    assert len(no_idx) == len(stats)
    no_idx_by_key = {(s.tercile, s.portfolio): s for s in no_idx}
    assert no_idx_by_key[("all", "high_8_9")].mean_holdings == pytest.approx(3.0)
