"""The Congress purchases test (#976): the events, the measure, the statistics and the run."""

import json
import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import congress_buys as cb  # noqa: E402
import congress_buys_run as run  # noqa: E402

from open_familyoffice.data.filings import congress  # noqa: E402
from open_familyoffice.evaluation.trials import Ledger  # noqa: E402


def _trade(ticker="AAA", filed="2020-01-02", side="buy", kind="stock", owner="self",
           member="M1", low=1001.0, high=15000.0, chamber="house"):  # fmt: skip
    report = congress.Report(chamber, member, "1", filed)
    return congress.Trade(report, filed, owner, ticker, kind, side, low, high)


def _days(n, start=date(2020, 1, 1)):
    return [(start + timedelta(days=i)).isoformat() for i in range(n)]


def _panel(n=200, drift=None):
    """A panel where AAA gains ``drift`` a day over SPY, and BBB and CCC track SPY."""
    days = _days(n)
    spy = {d: 100.0 * 1.001**i for i, d in enumerate(days)}
    gain = drift if drift is not None else 0.002
    series = {"SPY": spy, "AAA": {d: 50.0 * (1.001 + gain) ** i for i, d in enumerate(days)}}
    for s in ("BBB", "CCC"):
        series[s] = {d: 20.0 * 1.001**i for i, d in enumerate(days)}
    return cb.panel(series)


def test_the_grid_is_three_holds_by_three_weights_in_order():
    assert cb.TRIALS[0] == (20, "equal") and cb.TRIALS[-1] == (120, "member")
    assert len(cb.TRIALS) == 9 and len(set(cb.TRIALS)) == 9


def test_events_keep_stock_buys_and_sells_filed_from_the_first_day():
    trades = [_trade(), _trade(side="sell", ticker=" brk.b "), _trade(kind="option"),
              _trade(side="exchange"), _trade(filed="2017-12-01"), _trade(ticker="  ")]  # fmt: skip
    evs, dropped = cb.events(trades, first="2018-04-18")
    assert [(e.ticker, e.side) for e in evs] == [("AAA", "buy"), ("BRK-B", "sell")]
    assert {e.chamber for e in evs} == {"house"}
    assert evs[0].amount == pytest.approx(8000.5)
    assert dropped == {"not a stock": 1, "an exchange": 1, "filed before 2018-04-18": 1,
                       "no ticker": 1}  # fmt: skip
    assert cb.symbol("rds/a") == "RDS-A"


def test_the_panel_drops_closes_at_or_below_the_floor():
    days = _days(3)
    series = {"SPY": dict.fromkeys(days, 100.0),
              "AAA": dict(zip(days, (-7e-24, cb.FLOOR, cb.FLOOR * 2), strict=True))}  # fmt: skip
    p = cb.panel(series)
    assert np.isnan(p.prices[:2, 0]).all() and p.prices[2, 0] == cb.FLOOR * 2


def test_entry_is_the_first_trading_day_after_the_filing():
    p = _panel()
    assert p.days[p.entry("2020-01-05")] == "2020-01-06"
    assert p.entry("2019-12-31") == 0 and p.entry("2030-01-01") == len(p.days)
    assert p.tickers == ["AAA", "BBB", "CCC"]


def test_abnormal_is_the_return_over_the_benchmark_less_the_round_trip():
    p = _panel()
    gross = cb.abnormal(p, 10, 20, net=False)
    assert gross[1] == pytest.approx(0.0) and gross[0] == pytest.approx(1.003**20 - 1.001**20)
    net = cb.abnormal(p, 10, 20)
    assert net[1] == pytest.approx(-float(cb.cost(p.prices[10, 1])))
    assert np.isnan(cb.abnormal(p, 190, 10)).all()  # the hold runs past the last day
    assert np.isnan(cb.abnormal(p, 189, 10)).sum() == 0


def test_the_cost_is_two_commissions_and_two_half_spreads():
    # 10,000 at $100 is 100 shares: $0.50, so the $1 minimum each way
    assert cb.cost(100.0) == pytest.approx(2 * 1.0 / cb.ORDER + 2 * cb.SPREAD)
    # at $1, 10,000 shares: $50 each way
    assert cb.cost(1.0) == pytest.approx(2 * 50.0 / cb.ORDER + 2 * cb.SPREAD)
    # at $0.001 the 1% cap binds
    assert cb.cost(0.001) == pytest.approx(2 * 0.01 + 2 * cb.SPREAD)


def test_weights_each_kind_and_reject_an_unknown_one():
    evs = cb.events([_trade(member="A", low=1.0, high=3.0), _trade(member="A", ticker="BBB"),
                     _trade(member="B", ticker="CCC")])[0]  # fmt: skip
    assert list(cb.weights(evs, "equal")) == [1, 1, 1]
    assert list(cb.weights(evs, "amount")) == [2.0, 8000.5, 8000.5]
    assert list(cb.weights(evs, "member")) == [0.5, 0.5, 1.0]
    with pytest.raises(ValueError, match="no weight 'size'"):
        cb.weights(evs, "size")


def test_the_clustered_error_and_the_p_values():
    r, w = np.array([1.0, 3.0, 2.0, 4.0]), np.ones(4)
    mean, se = cb.clustered(r, w, ["a", "a", "b", "b"])
    # residual sums per cluster: (-1.5 + 0.5) / 4 and (-0.5 + 1.5) / 4, then times G/(G-1) = 2
    assert mean == 2.5 and se == pytest.approx(math.sqrt(2 * (0.0625 + 0.0625)))
    assert math.isnan(cb.clustered(r, w, ["a"] * 4)[1])
    assert cb.clustered(r, np.array([1.0, 0, 0, 0]), list("abcd"))[0] == 1.0
    assert cb.one_sided(0.0, 1.0) == pytest.approx(0.5)
    assert cb.one_sided(1.645, 1.0) == pytest.approx(0.05, abs=1e-4)
    assert cb.week("2020-01-02") == "2020-W01" and cb.week("2021-01-01") == "2020-W53"


def test_holm_steps_down_and_stops_at_the_first_failure():
    assert cb.holm([0.01, 0.04, 0.03]) == [True, False, False]  # 0.03 > 0.05 / 2
    assert cb.holm([0.01, 0.02, 0.04]) == [True, True, True]
    assert cb.holm([0.2, 0.001]) == [False, True]


def test_the_difference_is_two_sided():
    d = cb.difference({"mean": 1.0, "se": 3.0}, {"mean": 0.0, "se": 4.0})
    assert d["mean"] == 1.0 and d["se"] == 5.0
    assert d["p"] == pytest.approx(math.erfc(0.2 / math.sqrt(2)))
    assert cb.difference({"mean": -1.0, "se": 3.0}, {"mean": 0.0, "se": 4.0})["p"] == d["p"]


def test_returns_keep_only_events_with_a_price_and_side_tests_them():
    p = _panel()
    evs = cb.events([_trade(filed=d) for d in _days(5, date(2020, 1, 10))]
                    + [_trade(ticker="ZZZ"), _trade(filed="2020-07-10")])[0]  # fmt: skip
    kept, r = cb.Returns(p, 20).of(evs)
    assert len(kept) == 5 and all(e.ticker == "AAA" for e in kept)
    assert r == pytest.approx(cb.Returns(p, 20).of(kept[:1])[1][0], rel=0.05)
    result = cb.side(cb.Returns(p, 20), evs, "equal")
    assert result["n"] == 5 and result["mean"] > 0 and result["p"] < 0.5


def test_the_null_draws_from_the_tickers_priced_on_each_day():
    p = _panel()
    returns = cb.Returns(p, 20)
    kept, _ = returns.of(cb.events([_trade(filed="2020-01-10"), _trade(filed="2020-02-10")])[0])
    drawn = cb.null(returns, kept, np.random.default_rng(1), draws=50)
    assert drawn.shape == (50, 2)
    first = returns.row(p.entry("2020-01-10"))
    assert set(np.round(drawn[:, 0], 12)) <= set(np.round(first, 12))
    assert cb.against(1.0, np.array([0.0, 2.0, 3.0])) == pytest.approx(3 / 4)
    assert cb.against(5.0, np.array([0.0, 2.0, 3.0])) == pytest.approx(1 / 4)


def test_the_path_starts_at_zero_and_follows_the_drift():
    p = _panel()
    mean = cb.path(p, cb.events([_trade(filed="2020-01-10")])[0], days=10)
    assert len(mean) == 11 and mean[0] == 0.0
    assert mean[10] == pytest.approx(1.003**10 - 1.001**10)


def test_the_run_writes_every_row_and_records_nine_trials(tmp_path, monkeypatch):
    p = _panel(400)
    series = {s: dict(zip(p.days, p.prices[:, j], strict=True)) for j, s in enumerate(p.tickers)}
    series["SPY"] = dict(zip(p.days, p.benchmark, strict=True))
    trades = [_trade(filed=d, member=f"M{i % 3}", owner=("self", "spouse")[i % 2],
                     ticker=("AAA", "BBB")[i % 2], side=("buy", "sell")[i % 3 == 0],
                     chamber=("house", "senate")[i % 4 == 1])
              for i, d in enumerate(_days(60, date(2020, 2, 1)))]  # fmt: skip
    monkeypatch.setattr(run.congress, "kept", lambda _root: trades)
    monkeypatch.setattr(run, "prices", lambda _shared, _symbols, _now: series)
    monkeypatch.setattr(run.pullcache, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(cb, "DRAWS", 20)
    out = tmp_path / "results.jsonl"
    run.main.callback(tmp_path / "staging", out)
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    kinds = [r["kind"] for r in rows]
    assert kinds[:14] == ["sample"] + ["trial"] * 9 + ["tails"] * 3 + ["owner"]
    assert kinds[14:] == ["chamber"] * 3 + ["path", "path"]
    assert rows[0]["chambers"] == {"house": 45, "senate": 15}
    split = rows[14]
    assert split["hold"] == 20 and split["house"]["n"] and split["senate"]["n"]
    assert split["member"]["senate"]["n"] == split["senate"]["n"]
    assert split["difference"]["mean"] == pytest.approx(split["house"]["mean"]
                                                        - split["senate"]["mean"])  # fmt: skip
    assert rows[0]["events"] == 60 and rows[0]["priced"] == 3
    assert (rows[0]["trades"], rows[0]["members"], rows[0]["buys"] + rows[0]["sells"]) == (
        60,
        3,
        60,
    )
    assert (
        rows[0]["filed"] == ["2020-02-01", "2020-03-31"] and rows[0]["weeks"] == 10
    )  # 2020-W05 to W14
    assert rows[1]["buys"]["mean"] > 0 and isinstance(rows[1]["holm"], bool)
    ledger = Ledger(tmp_path / "cache" / "congress-buys").trials(run.FAMILY)
    assert [t.choices for t in ledger] == [{"hold": h, "weight": w} for h, w in cb.TRIALS]


def test_by_day_gives_each_filing_day_its_weighted_mean():
    evs = cb.events([_trade(filed="2020-01-02"), _trade(filed="2020-01-02", ticker="B"),
                     _trade(filed="2020-01-03")])[0]  # fmt: skip
    series = run.by_day(evs, np.array([1.0, 3.0, 5.0]), np.array([1.0, 3.0, 1.0]))
    assert series == [("2020-01-02T00:00:00+00:00", 2.5), ("2020-01-03T00:00:00+00:00", 5.0)]


def test_prices_read_the_adjusted_close_of_each_pulled_symbol(tmp_path, monkeypatch):
    from open_familyoffice.store.store import Bar, Store
    from open_familyoffice.units import Source

    shared = Store(tmp_path)
    now = datetime(2026, 12, 2, tzinfo=UTC)
    bars = [Bar("2020-01-02T05:00:00+00:00", {"Adj Close": 10.0, "Close": 11.0}),
            Bar("2020-01-03T05:00:00+00:00", {"Close": 12.0})]  # fmt: skip
    shared.record(Source(run.DATASET, "AAA"), bars, now)
    asked = {}
    monkeypatch.setattr(run, "pull", lambda _s, _f, needed, _n: asked.update(needed))
    found = run.prices(shared, ["AAA", "NONE"], now)
    assert found == {"AAA": {"2020-01-02": 10.0}}
    assert len(asked) == 2


def test_the_delay_counts_purchases_with_a_plausible_gap():
    trades = [_trade(filed="2020-01-31"), _trade(filed="2020-02-10"), _trade(filed="2020-03-01"),
              _trade(filed="2020-01-31", side="sell"), _trade(filed="2017-01-31"),
              _trade(filed="2022-01-31")]  # fmt: skip
    found = cb.delay([congress.Trade(t.report, "2020-01-01", *[getattr(t, f) for f in
                      ("owner", "ticker", "kind", "side", "low", "high")]) for t in trades],
                     first="2018-04-18")  # fmt: skip
    assert found == {"q1": 35.0, "median": 40.0, "q3": 50.0}  # 30, 40 and 60 days; 761 is out
