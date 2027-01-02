"""The Congress purchases' matched null (#1764): the measures, the cells, the draws and the run."""

# Reads data: registry/corrections/equity-totals.json

import json
import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import congress_buys as cb  # noqa: E402
import congress_matched as cm  # noqa: E402
import congress_matched_run as run  # noqa: E402

from open_familyoffice.data.filings import congress  # noqa: E402
from open_familyoffice.store.records import KNOWN  # noqa: E402
from open_familyoffice.store.store import Bar, Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

NOW = datetime(2026, 12, 3, tzinfo=UTC)


def _days(n, start=date(2020, 1, 1)):
    return [(start + timedelta(days=i)).isoformat() for i in range(n)]


def _trade(ticker="AAA", filed="2021-01-02", side="buy"):
    report = congress.Report("house", "M1", "1", filed)
    return congress.Trade(report, filed, "self", ticker, "stock", side, 1001.0, 15000.0)


def test_traded_multiplies_each_close_by_the_later_splits():
    closes = {"2020-01-01": 10.0, "2020-01-02": 11.0, "2020-01-03": 12.0, "2020-01-04": 13.0}
    found = cm.traded(closes, {"2020-01-02": 2.0, "2020-01-04": 3.0})
    assert found == {"2020-01-01": 60.0, "2020-01-02": 33.0, "2020-01-03": 36.0,
                     "2020-01-04": 13.0}  # fmt: skip
    assert cm.traded(closes, {}) == closes


def test_steps_keep_the_latest_period_known_and_its_restatements():
    vintages = [("2020-02-01", "2019-12-31", 5.0), ("2020-05-01", "2020-03-31", 6.0),
                ("2020-06-01", "2019-12-31", 99.0),  # a late value for an older period
                ("2020-07-01", "2020-03-31", 7.0),  # a restatement of the latest period
                ("2020-08-01", "2020-06-30", 8.0), ("2020-08-01", "2020-03-31", 70.0)]  # fmt: skip
    assert cm.steps(vintages) == [("2020-02-01", 5.0), ("2020-05-01", 6.0),
                                  ("2020-07-01", 7.0), ("2020-08-01", 8.0)]  # fmt: skip
    # Two periods made public on one day: the later period's value is the day's one change.
    same = [("2020-02-01", "2019-09-30", 1.0), ("2020-02-01", "2019-12-31", 2.0)]
    assert cm.steps(same) == [("2020-02-01", 2.0)]
    assert cm.steps([]) == []


def test_fill_holds_each_value_from_its_day_until_the_next():
    days = _days(6)
    found = cm.fill(days, [("2020-01-02", 1.0), ("2020-01-04", 2.0)])
    assert np.isnan(found[0])
    assert list(found[1:]) == [1.0, 1.0, 2.0, 2.0, 2.0]
    later = cm.fill(days, [("2019-12-01", 3.0), ("2020-01-03T", 4.0)])  # a change between days
    assert list(later) == [3.0, 3.0, 3.0, 4.0, 4.0, 4.0]
    assert np.isnan(cm.fill(days, [])).all()


def test_momentum_reads_the_window_back_from_entry():
    prices = np.column_stack([np.arange(1.0, 11.0), np.full(10, 5.0)])
    assert list(cm.momentum(prices, 6, (5, 2))) == [prices[4, 0] / prices[1, 0] - 1, 0.0]
    assert list(cm.momentum(prices, 5, (5, 2))) == [4 / 1 - 1, 0.0]  # the window starts at day 0
    assert np.isnan(cm.momentum(prices, 4, (5, 2))).all()


def test_groups_split_by_rank_into_equal_groups():
    assert list(cm.groups(np.array([5.0, 1.0, 4.0, 2.0, 3.0]), 5)) == [4, 0, 3, 1, 2]
    assert list(cm.groups(np.array([3.0, 1.0, 2.0, 4.0]), 2)) == [1, 0, 0, 1]
    assert list(cm.groups(np.array([1.0, 1.0, 1.0]), 3)) == [0, 1, 2]  # ties by order


def test_cells_sort_by_size_then_value_then_momentum():
    size = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, np.nan])
    value = np.array([2.0, 1.0, 2.0, 1.0, 1.0, 2.0, 1.0, 2.0, 1.0])
    past = np.array([1.0, 2.0, 2.0, 1.0, 2.0, 1.0, 1.0, 2.0, 1.0])
    found = cm.cells(size, value, past, n=2)
    # Size groups: the four smallest (0) and the four largest (1), as 0 or 4.
    # Within each, the lower book-to-market pair adds 0 and the higher adds 2.
    # Within each pair, the lower momentum adds 0 and the higher adds 1.
    assert list(found) == [2, 1, 3, 0, 5, 6, 4, 7, -1]
    assert len(set(found[:8])) == 8
    assert list(cm.cells(*(np.full(3, np.nan),) * 3, n=2)) == [-1, -1, -1]


def _panel(n=300):
    days = _days(n)
    series = {"SPY": {d: 100.0 for d in days}}
    for j, s in enumerate(("AAA", "BBB", "CCC", "DDD")):
        series[s] = {d: 10.0 * (1 + 0.001 * (j + 1)) ** i for i, d in enumerate(days)}
    return cb.panel(series)


def test_matched_draws_only_from_the_events_own_cell():
    p = _panel()
    returns = cb.Returns(p, 20, net=False)
    labels = np.array([0, 1, 0, -1])  # AAA and CCC share a cell, BBB is alone, DDD has none
    evs = cb.events([_trade("AAA", "2020-07-01"), _trade("BBB", "2020-07-01"),
                     _trade("DDD", "2020-07-01"), _trade("AAA", "2020-12-30")])[0]  # fmt: skip
    kept = cm.matchable(returns, evs, lambda _start: labels)
    assert [e.ticker for e in kept] == ["AAA", "BBB"]  # DDD has no cell; the last has no return
    drawn = cm.matched(returns, kept, lambda _start: labels, np.random.default_rng(1), draws=200)
    row = returns.row(p.entry("2020-07-01"))
    assert set(np.round(drawn[:, 0], 12)) == set(np.round(row[[0, 2]], 12))
    assert set(np.round(drawn[:, 1], 12)) == {round(row[1], 12)}


def test_matched_weights_draw_in_proportion_to_market_value():
    p = _panel()
    returns = cb.Returns(p, 20, net=False)
    labels = np.array([0, 1, 0, -1])  # AAA and CCC share cell 0; BBB is alone in cell 1
    evs = cb.events([_trade("AAA", "2020-07-01"), _trade("BBB", "2020-07-01")])[0]
    row = returns.row(p.entry("2020-07-01"))
    # CCC has 99x AAA's market value, so value-weighted draws should pick CCC ~99% of the time.
    sizes = np.array([1.0, 50.0, 99.0, np.nan])
    drawn = cm.matched(returns, evs, lambda _start: labels, np.random.default_rng(7), draws=1000,
                       weights=lambda _start: sizes)  # fmt: skip
    share_ccc = float(np.mean(np.isclose(drawn[:, 0], row[2])))
    assert share_ccc > 0.95
    assert np.allclose(drawn[:, 1], row[1])
    # Empty kept produces an empty (draws, 0) array.
    empty = cm.matched(returns, [], lambda _start: labels, np.random.default_rng(7), draws=10,
                       weights=lambda _start: sizes)  # fmt: skip
    assert empty.shape == (10, 0)


@pytest.mark.parametrize("bad", [0.0, -5.0, np.nan])
def test_matched_rejects_non_positive_or_missing_weights(bad):
    p = _panel()
    returns = cb.Returns(p, 20, net=False)
    labels = np.array([0, 1, 0, -1])
    evs = cb.events([_trade("AAA", "2020-07-01")])[0]
    sizes = np.array([1.0, 50.0, bad, np.nan])
    with pytest.raises(ValueError, match="non-positive or missing weight"):
        cm.matched(returns, evs, lambda _start: labels, np.random.default_rng(1), draws=10,
                   weights=lambda _start: sizes)  # fmt: skip


def test_ciks_read_the_list_once_and_key_it_by_symbol(tmp_path):
    calls = []

    def get(url):
        calls.append(url)
        return json.dumps(
            {
                "0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple"},
                "1": {"cik_str": 1067983, "ticker": "BRK.B", "title": "B"},
            }
        ).encode()

    path = tmp_path / "list" / "company_tickers.json"
    assert run.ciks(path, get) == {"AAPL": 320193, "BRK-B": 1067983}
    assert run.ciks(path, get) == {"AAPL": 320193, "BRK-B": 1067983}
    assert calls == [run.TICKERS_URL]


def test_fundamentals_pull_each_cik_once_and_read_its_vintages(tmp_path, monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(run.units, "load", lambda: SimpleNamespace(tickers={}))
    store = Store(tmp_path)
    known = datetime(2020, 2, 2, tzinfo=UTC).timestamp()
    bar = Bar("2019-12-31T00:00:00+00:00", {"value": 50.0, KNOWN: known})
    store.record(Source(run.XBRL, "7.equity"), [bar], NOW)
    asked = {}
    found = run.fundamentals(store, {"AAA": 7, "AAB": 7, "BBB": 8}, ["AAA", "AAB", "CCC"], NOW,
                             get=lambda _s, _f, needed, _n: asked.update(needed))  # fmt: skip
    assert sorted(s.symbol for s, _ in asked) == ["7.equity", "7.shares_outstanding"]
    assert set(found) == {"AAA", "AAB"}
    assert found["AAA"] == {"shares_outstanding": [],
                            "equity": [("2020-02-02", "2019-12-31", 50.0)]}  # fmt: skip
    # With get=None, cached vintages are read without pulling.
    cached = run.fundamentals(store, {"AAA": 7, "BBB": 8}, ["AAA", "CCC"], NOW, get=None)
    assert cached == {"AAA": found["AAA"]}


def test_cached_prices_reads_existing_adj_close_without_pulling(tmp_path):
    shared = Store(tmp_path)
    bars = [Bar("2020-01-02T05:00:00+00:00", {"Adj Close": 10.0}),
            Bar("2020-01-03T05:00:00+00:00", {"Volume": 100.0})]  # fmt: skip
    shared.record(Source("yahoo-finance", "AAA"), bars, NOW)
    shared.record(Source("yahoo-finance", "NOADJ"), [Bar("2020-01-02T05:00:00+00:00",
                                                         {"Close": 5.0})], NOW)  # fmt: skip
    assert run.cached_prices(shared, ["AAA", "NOADJ", "MISSING"]) == {"AAA": {"2020-01-02": 10.0}}
    assert run.cached_prices(shared, []) == {}


def test_closes_undo_the_splits_from_the_shared_store(tmp_path):
    shared = Store(tmp_path)
    bars = [Bar("2020-01-02T05:00:00+00:00", {"Close": 10.0}),
            Bar("2020-01-03T05:00:00+00:00", {"Close": 11.0, "Stock Splits": 2.0}),
            Bar("2020-01-06T05:00:00+00:00", {"Volume": 1.0})]  # fmt: skip
    shared.record(Source("yahoo-finance", "AAA"), bars, NOW)
    found = run.closes(shared, ["AAA", "NONE"], NOW)
    assert found == {"AAA": {"2020-01-02": 20.0, "2020-01-03": 11.0}, "NONE": {}}


def _facts(shares, equity):
    return {"shares_outstanding": [("2019-01-01", "2018-12-31", shares)],
            "equity": [("2019-01-01", "2018-12-31", equity)]}  # fmt: skip


def test_cells_of_a_day_need_a_positive_size_and_a_year_of_prices():
    p = _panel()
    raw = {t: dict(zip(p.days, p.prices[:, j], strict=True)) for j, t in enumerate(p.tickers)}
    facts = {"AAA": _facts(100.0, 5.0), "BBB": _facts(200.0, 5.0), "CCC": _facts(-1.0, 5.0)}
    cell = run.Cells(p, raw, facts)
    early, late = cell(100), cell(280)
    assert (early == -1).all()  # under a year of prices: no momentum yet
    assert late[2] == -1 and late[3] == -1  # CCC's shares aren't positive; DDD has no facts
    assert late[0] >= 0 and late[1] >= 0 and late[0] != late[1]
    assert cell(280) is late  # computed once a day
    sizes = cell.size(280)
    assert cell.size(280) is sizes  # market values are cached per day too
    assert sizes[0] == pytest.approx(p.prices[280, 0] * 100.0)
    assert sizes[1] == pytest.approx(p.prices[280, 1] * 200.0)
    assert np.isnan(sizes[2]) and np.isnan(sizes[3])
    raw["AAA"] = {d: -1.0 for d in p.days}
    assert run.Cells(p, raw, facts)(280)[0] == -1  # a size that isn't positive


def _run_inputs(n=520):
    p = _panel(n)
    series = {s: dict(zip(p.days, p.prices[:, j], strict=True)) for j, s in enumerate(p.tickers)}
    series["SPY"] = dict(zip(p.days, p.benchmark, strict=True))
    trades = [_trade(("AAA", "BBB", "CCC", "DDD")[i % 4], d, ("buy", "sell")[i % 5 == 0])
              for i, d in enumerate(_days(60, date(2020, 11, 1)))]  # fmt: skip
    trades.append(_trade("AAA", "2026-11-30"))  # after the paper's last day: left out
    facts = {t: _facts(100.0 * (k + 1), 5.0 * (k % 2 + 1)) for k, t in enumerate(p.tickers)}
    return series, trades, facts


def test_compare_gives_both_nulls_on_the_same_purchases():
    series, trades, facts = _run_inputs()
    p = cb.panel(series)
    cell = run.Cells(p, {t: series[t] for t in p.tickers}, facts)
    buys = [e for e in cb.events(trades)[0] if e.side == "buy"]
    rows = run.compare(p, buys, cell)
    assert [r["kind"] for r in rows] == ["matched"] * 9 + ["matched-tails"] * 3
    first = rows[0]
    assert first["buys"]["n"] == len(cm.matchable(cb.Returns(p, 20), buys, cell))
    assert first["all"]["n"] >= first["buys"]["n"]
    for name in ("unmatched", "matched"):
        assert 0 < first[name]["p"] <= 1 and math.isfinite(first[name]["mean"])
    assert "value_weighted" not in first
    assert set(rows[-1]["p95"]) == {"observed", "unmatched", "matched"}

    # With size passed, value_weighted is added without shifting unmatched or matched.
    vw_rows = run.compare(p, buys, cell, size=cell.size)
    assert [r["kind"] for r in vw_rows] == ["matched"] * 9 + ["matched-tails"] * 3
    for base, with_vw in zip(rows[:9], vw_rows[:9], strict=True):
        assert with_vw["unmatched"] == base["unmatched"]
        assert with_vw["matched"] == base["matched"]
        vw = with_vw["value_weighted"]
        assert 0 < vw["p"] <= 1 and math.isfinite(vw["mean"]) and vw["sd"] >= 0
    for base, with_vw in zip(rows[9:], vw_rows[9:], strict=True):
        for q in ("p95", "p99"):
            assert set(with_vw[q]) == {"observed", "unmatched", "matched", "value_weighted"}
            assert with_vw[q]["matched"] == base[q]["matched"]
            assert 0 < with_vw[q]["value_weighted"]["p"] <= 1


def test_the_run_writes_the_sample_and_every_comparison(tmp_path, monkeypatch):
    series, trades, facts = _run_inputs()
    monkeypatch.setattr(run.congress, "kept", lambda _root: trades)
    monkeypatch.setattr(run.cbr, "prices", lambda _shared, _symbols, _now: series)
    monkeypatch.setattr(run, "ciks", lambda _path: {"AAA": 1, "BBB": 2, "CCC": 3})
    monkeypatch.setattr(run, "fundamentals", lambda _s, found, tickers, _n, get=None: {
        t: facts[t] for t in tickers if t in found})  # fmt: skip
    monkeypatch.setattr(run, "closes", lambda _s, tickers, _n: {t: series[t] for t in tickers})
    monkeypatch.setattr(run, "STORE", tmp_path / "store")
    monkeypatch.setattr(cb, "DRAWS", 20)
    out = tmp_path / "matched.jsonl"
    run.main.callback(tmp_path / "staging", out)
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert [r["kind"] for r in rows] == ["matched-sample"] + ["matched"] * 9 + ["matched-tails"] * 3
    sample = rows[0]
    assert (sample["events"], sample["priced"], sample["with_cik"]) == (60, 4, 3)
    assert sample["filed"] == ["2020-11-01", "2020-12-30"] and sample["members"] == 1
    assert sample["buys"] == 48
    assert "value_weighted" in rows[1] and "value_weighted" in rows[-1]["p99"]


def test_the_run_no_pull_skips_remote_fetches(tmp_path, monkeypatch):
    series, trades, facts = _run_inputs()
    seen_get = []
    monkeypatch.setattr(run.congress, "kept", lambda _root: trades)
    monkeypatch.setattr(run.cbr, "prices", lambda *_a: pytest.fail("should not pull prices"))
    monkeypatch.setattr(run, "cached_prices", lambda _shared, _symbols: series)
    monkeypatch.setattr(run, "ciks", lambda _path: {"AAA": 1, "BBB": 2, "CCC": 3})

    def fake_fundamentals(_s, found, tickers, _n, get=None):
        seen_get.append(get)
        return {t: facts[t] for t in tickers if t in found}

    monkeypatch.setattr(run, "fundamentals", fake_fundamentals)
    monkeypatch.setattr(run, "closes", lambda _s, tickers, _n: {t: series[t] for t in tickers})
    monkeypatch.setattr(run, "STORE", tmp_path / "store")
    monkeypatch.setattr(cb, "DRAWS", 20)
    out = tmp_path / "matched.jsonl"
    run.main.callback(tmp_path / "staging", out, pull_data=False)
    assert seen_get == [None]
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert len(rows) == 13 and "value_weighted" in rows[1]


def test_vintages_date_each_value_by_its_public_day():
    known = datetime(2020, 2, 2, 0, 0, tzinfo=UTC).timestamp()
    records = [{"time": "2019-12-31T00:00:00+00:00", "values": {"value": 3.0, KNOWN: known}}]
    assert run.vintages(records) == [("2020-02-02", "2019-12-31", 3.0)]


def test_class_counts_follow_issuer_windows_and_keep_equity_unqualified(tmp_path, monkeypatch):
    from types import SimpleNamespace

    def issuer(*windows, code=None, count=None):
        return SimpleNamespace(
            sources=[Source(run.XBRL, w) for w in windows], share_class=code, share_count=count
        )

    registry = SimpleNamespace(
        tickers={
            "ABC": issuer("1@..2018-12-31", "2@2019-01-01..", code="A", count="ALL"),
            "XYZ": issuer("2", code="B"),
            "OLD": issuer("3", count="ALL"),
            "ONE": issuer("4"),
            "NONE": issuer(code="A"),
            "NEWS": issuer(),
            "SPINCO-7": issuer("7", count="ALL"),
            "SPINCO-8": issuer("8", count="A"),
        }
    )
    monkeypatch.setattr(run.units, "load", lambda: registry)
    store = Store(tmp_path)
    for symbol, year in [("1:ALL@..2018-12-31", 2018), ("2:ALL@2019-01-01..", 2019), ("2:B", 2019)]:
        bar = Bar(f"{year}-01-01T00:00:00+00:00", {"value": 5e6, KNOWN: NOW.timestamp()})
        store.record(Source(run.XBRL, f"{symbol}.shares_outstanding"), [bar], NOW)
    asked = {}
    ids = {"ABC": 2, "XYZ": 2, "OLD": 5, "ONE": 4, "NONE": 6}
    ids.update({"NEWS": 7, "OTHER": 8, "BRK-A": 1067983})
    result = run.fundamentals(
        store, ids, list(ids), NOW, get=lambda _s, _f, needed, _n: asked.update(needed)
    )
    assert {s.symbol for s, _ in asked} == {
        "7.equity",
        "8.equity",
        "1067983.equity",
        "7:ALL.shares_outstanding",
        "8.shares_outstanding",
        "1067983:A.shares_outstanding",
        "2.equity",
        "4.equity",
        "5.equity",
        "6.equity",
        "1:ALL@..2018-12-31.shares_outstanding",
        "2:ALL@2019-01-01...shares_outstanding",
        "2:B.shares_outstanding",
        "4.shares_outstanding",
        "5.shares_outstanding",
        "6.shares_outstanding",
    }
    assert [v[1] for v in result["ABC"]["shares_outstanding"]] == ["2018-01-01", "2019-01-01"]
    assert result["XYZ"]["shares_outstanding"] == result["ABC"]["shares_outstanding"][1:]
    assert run.fundamentals(store, ids, list(ids), NOW, get=None) == result
    assert run.fundamentals(store, {}, [], NOW, get=None) == {}
