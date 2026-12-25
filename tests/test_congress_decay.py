"""Tests for the Congress trade-date and filing-delay decay study (#1766)."""

from __future__ import annotations

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import congress_buys as cb  # noqa: E402
import congress_decay as cd  # noqa: E402
import congress_decay_run as run  # noqa: E402

from open_familyoffice.data.filings import congress  # noqa: E402


def _trade(
    ticker: str = "AAA",
    traded: str = "2020-01-02",
    filed: str = "2020-01-20",
    side: str = "buy",
    kind: str = "stock",
    owner: str = "self",
    member: str = "M1",
    low: float = 1001.0,
    high: float = 15000.0,
    chamber: str = "house",
) -> congress.Trade:
    report = congress.Report(chamber, member, "1", filed)
    return congress.Trade(report, traded, owner, ticker, kind, side, low, high)


def _days(n: int, start: date = date(2020, 1, 1)) -> list[str]:
    return [(start + timedelta(days=i)).isoformat() for i in range(n)]


def _panel(n: int = 250, drift: float = 0.002) -> cb.Panel:
    days = _days(n)
    spy = {d: 100.0 * 1.001**i for i, d in enumerate(days)}
    series = {
        "SPY": spy,
        "AAA": {d: 50.0 * (1.001 + drift) ** i for i, d in enumerate(days)},
        "BBB": {d: 20.0 * 1.001**i for i, d in enumerate(days)},
    }
    return cb.panel(series)


def test_dated_events_filters_all_reasons_and_computes_delay():
    trades = [
        _trade(ticker=" brk.b ", traded="2020-01-05", filed="2020-01-20"),
        _trade(side="sell", traded="2020-01-10", filed="2020-01-10"),
        _trade(kind="option"),
        _trade(side="exchange"),
        _trade(traded="2013-11-01", filed="2013-12-01"),
        _trade(traded="2026-11-25", filed="2026-12-05"),
        _trade(ticker="   "),
        _trade(traded="2020-02-10", filed="2020-02-01"),
        _trade(traded="2018-01-01", filed="2020-02-01"),
    ]
    evs, dropped = cd.dated_events(trades)
    assert [(e.ticker, e.side, e.delay) for e in evs] == [("AAA", "sell", 0), ("BRK-B", "buy", 15)]
    assert dropped == {
        "not a stock": 1,
        "an exchange": 1,
        "filed before 2014-01-01": 1,
        "filed after 2026-11-29": 1,
        "no ticker": 1,
        "negative delay": 1,
        "delay > 400": 1,
    }


def test_entry_indices_for_trade_lag_and_fraction():
    # Trading days skip 2020-01-04 and 2020-01-05 (simulated weekend).
    days = [d for d in _days(40) if d not in ("2020-01-04", "2020-01-05")]
    p = cb.panel({"SPY": dict.fromkeys(days, 100.0), "AAA": dict.fromkeys(days, 50.0)})
    # Exact trading day hits that day; weekend advances to next trading day.
    assert p.days[cd.trade_entry(p, "2020-01-03")] == "2020-01-03"
    assert p.days[cd.trade_entry(p, "2020-01-04")] == "2020-01-06"
    # Calendar lag adds days before bisect_left.
    assert p.days[cd.lag_entry(p, "2020-01-01", 3)] == "2020-01-06"
    # Fraction interpolates between trade_entry and filing entry.
    t0 = cd.trade_entry(p, "2020-01-06")
    t1 = p.entry("2020-01-16")
    assert cd.fraction_entry(p, "2020-01-06", "2020-01-16", 0.0) == t0
    assert cd.fraction_entry(p, "2020-01-06", "2020-01-16", 1.0) == t1
    assert cd.fraction_entry(p, "2020-01-06", "2020-01-16", 0.5) == t0 + round(0.5 * (t1 - t0))
    # Degenerate case where t1 <= t0 returns t0 (e.g., both on same non-trading weekend).
    assert cd.fraction_entry(p, "2020-01-04", "2020-01-04", 0.5) == cd.trade_entry(p, "2020-01-04")


def test_two_sided_and_summarise_handle_valid_and_empty_inputs():
    assert cd.two_sided(0.0, 1.0) == pytest.approx(1.0)
    assert cd.two_sided(1.96, 1.0) == pytest.approx(0.05, abs=1e-3)
    assert math.isnan(cd.two_sided(1.0, 0.0))
    assert math.isnan(cd.two_sided(1.0, math.nan))

    p = _panel()
    ret = cb.Returns(p, 20, net=True)
    empty = cd.summarise(ret, [], "equal", lambda e: 0, lambda e: "w")
    assert empty["n"] == 0 and math.isnan(empty["mean"]) and math.isnan(empty["p"])

    evs = cd.dated_events(
        [
            _trade(traded="2020-01-05", filed="2020-01-20"),
            _trade(traded="2020-01-15", filed="2020-02-01"),
            _trade(ticker="ZZZ", traded="2020-01-05", filed="2020-01-20"),
        ]
    )[0]
    res = cd.summarise(ret, evs, "equal", lambda e: cd.trade_entry(p, e.traded),
                       lambda e: cb.week(e.traded))  # fmt: skip
    assert res["n"] == 2 and res["mean"] > 0 and res["se"] >= 0 and res["p"] < 0.5
    # Single cluster yields NaN se and p-values.
    one = cd.summarise(ret, evs[:1], "equal", lambda e: cd.trade_entry(p, e.traded),
                       lambda e: cb.week(e.traded))  # fmt: skip
    assert one["n"] == 1 and math.isnan(one["se"]) and math.isnan(one["p"])


def test_prefiling_returns_measures_trade_to_filing_abnormal_return():
    p = _panel(100, drift=0.002)
    p.prices[30, 0] = math.nan  # missing entry price on 2020-01-31
    evs = cd.dated_events(
        [
            _trade(ticker="AAA", traded="2020-01-05", filed="2020-01-14"),  # 10 trading days
            _trade(ticker="BBB", traded="2020-01-05", filed="2020-01-14"),
            _trade(ticker="ZZZ", traded="2020-01-05", filed="2020-01-14"),
            _trade(ticker="AAA", traded="2020-01-31", filed="2020-02-05"),  # NaN entry price
            _trade(ticker="AAA", traded="2020-04-05", filed="2020-04-20"),  # past panel end
        ]
    )[0]
    kept, r = cd.prefiling_returns(p, evs)
    assert [e.ticker for e in kept] == ["AAA", "BBB"]
    assert r[0] == pytest.approx(1.003**10 - 1.001**10)
    assert r[1] == pytest.approx(0.0)


def test_clustered_ols_matches_exact_slope_and_handles_edge_cases():
    # Exact linear relationship across 4 clusters with small noise.
    x = np.array([0.0, 1.0, 2.0, 3.0, 0.0, 1.0, 2.0, 3.0])
    y = 2.0 - 0.5 * x + np.array([0.1, -0.1, 0.1, -0.1, -0.1, 0.1, -0.1, 0.1])
    groups = ["w1", "w1", "w2", "w2", "w3", "w3", "w4", "w4"]
    fit = cd.clustered_ols(y, x, groups)
    assert fit["n"] == 8 and fit["clusters"] == 4
    assert fit["alpha"] == pytest.approx(2.0, abs=1e-6)
    assert fit["beta"] == pytest.approx(-0.5, abs=1e-6)
    assert fit["se_beta"] > 0 and fit["t"] < 0 and fit["p_less"] < 0.01 and fit["p_greater"] > 0.99
    assert 0.9 < fit["r2"] <= 1.0

    # Zero-variance y gives r2 == 0 and zero se_beta.
    flat = cd.clustered_ols(np.ones(4), np.array([0.0, 1.0, 2.0, 3.0]), ["a", "a", "b", "b"])
    assert flat["r2"] == 0.0 and flat["beta"] == pytest.approx(0.0) and math.isnan(flat["t"])

    # Degenerate inputs: too few rows, constant x, or single cluster.
    small = cd.clustered_ols(np.array([1.0, 2.0]), np.array([0.0, 1.0]), ["a", "b"])
    assert math.isnan(small["beta"])
    assert math.isnan(cd.clustered_ols(np.ones(4), np.ones(4), ["a", "a", "b", "b"])["beta"])
    one_g = cd.clustered_ols(y, x, ["w1"] * len(y))
    assert one_g["beta"] == pytest.approx(-0.5, abs=1e-6) and math.isnan(one_g["se_beta"])


def test_trade_path_bucket_split_and_prompt_test():
    p = _panel(200, drift=0.002)
    assert cd.trade_path(p, [], days=10) == []
    evs = cd.dated_events(
        [
            _trade(ticker="AAA", traded="2020-01-05", filed="2020-01-10"),  # delay 5, AAA gains
            _trade(ticker="AAA", traded="2020-01-12", filed="2020-01-17"),  # delay 5
            _trade(ticker="AAA", traded="2020-01-19", filed="2020-01-24"),  # delay 5
            _trade(ticker="BBB", traded="2020-01-05", filed="2020-02-05"),  # delay 31, BBB flat
            _trade(ticker="BBB", traded="2020-01-12", filed="2020-02-12"),  # delay 31
            _trade(ticker="BBB", traded="2020-01-19", filed="2020-02-19"),  # delay 31
        ]
    )[0]
    tp = cd.trade_path(p, [e for e in evs if e.ticker == "AAA"], days=10)
    assert len(tp) == 11 and tp[0] == 0.0 and tp[10] == pytest.approx(1.003**10 - 1.001**10)

    ret = cb.Returns(p, 20, net=True)
    buckets = cd.bucket_split(ret, evs)
    by_label = {b["label"]: b for b in buckets}
    assert by_label["0-7"]["n"] == 3 and by_label["31-45"]["n"] == 3 and by_label["8-15"]["n"] == 0
    assert by_label["0-7"]["mean"] > by_label["31-45"]["mean"]

    pt = cd.prompt_test(ret, evs, cutoff=7)
    assert pt["cutoff"] == 7 and pt["prompt"]["n"] == 3 and pt["slower"]["n"] == 3
    assert pt["difference"] == pytest.approx(pt["prompt"]["mean"] - pt["slower"]["mean"])
    assert pt["difference"] > 0 and pt["p_greater"] < 0.05


def test_runner_merges_and_replaces_only_decay_rows(tmp_path, monkeypatch):
    p = _panel(400, drift=0.002)
    series = {s: dict(zip(p.days, p.prices[:, j], strict=True)) for j, s in enumerate(p.tickers)}
    series["SPY"] = dict(zip(p.days, p.benchmark, strict=True))
    trades = []
    for i in range(40):
        tr = (date(2020, 1, 5) + timedelta(days=2 * i)).isoformat()
        delay = (5, 12, 22, 35, 60)[i % 5]
        fi = (date.fromisoformat(tr) + timedelta(days=delay)).isoformat()
        trades.append(
            _trade(
                ticker=("AAA", "BBB")[i % 2],
                traded=tr,
                filed=fi,
                side=("buy", "sell")[i % 4 == 0],
                member=f"M{i % 4}",
                chamber=("house", "senate")[i % 3 == 0],
            )
        )
    monkeypatch.setattr(run.congress, "kept", lambda _root: trades)
    monkeypatch.setattr(run.cbr, "prices", lambda _shared, _symbols, _now: series)
    monkeypatch.setattr(run.pullcache, "CACHE", tmp_path / "cache")

    out = tmp_path / "results.jsonl"
    # Pre-seed an existing main-study row plus a stale decay row and blank line.
    out.write_text(
        json.dumps({"kind": "sample", "events": 999})
        + "\n\n"
        + json.dumps({"kind": "decay-sample", "events": 1})
        + "\n",
        encoding="utf-8",
    )
    run.main.callback(tmp_path / "staging", out)
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert rows[0] == {"kind": "sample", "events": 999}
    kinds = {r["kind"] for r in rows[1:]}
    assert kinds == set(cd.KINDS)
    # Rerun is idempotent in row count (also tests the --no-pull path through cached_prices).
    first_len = len(rows)
    monkeypatch.setattr(run, "cached_prices", lambda _shared, _symbols: series)
    run.main.callback(tmp_path / "staging", out, pull=False)
    second_rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert len(second_rows) == first_len


def test_cached_prices_reads_adj_close_from_store(tmp_path):
    from datetime import UTC, datetime

    from open_familyoffice.store.store import Bar, Store
    from open_familyoffice.units import Source

    store = Store(tmp_path)
    now = datetime(2026, 12, 4, tzinfo=UTC)
    store.record(
        Source(run.cbr.DATASET, "AAA"),
        [
            Bar("2020-01-02T05:00:00+00:00", {"Adj Close": 12.5, "Close": 13.0}),
            Bar("2020-01-03T05:00:00+00:00", {"Close": 13.5}),
        ],
        now,
    )
    assert run.cached_prices(store, ["AAA", "MISSING"]) == {"AAA": {"2020-01-02": 12.5}}
    fresh = tmp_path / "new" / "results.jsonl"
    assert run.merge_results(fresh, [{"kind": "decay-sample", "n": 1}]) == [
        {"kind": "decay-sample", "n": 1}
    ]
