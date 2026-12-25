"""Tests of the measures, the data pull and the runs of the Filecoin overnight paper (#1542)."""

from __future__ import annotations

import json
import math
import random
import sys
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fil_overnight_data as fd  # noqa: E402
import fil_overnight_experiments as fe  # noqa: E402
import fil_overnight_model as fm  # noqa: E402

from open_familyoffice.data.macro.market_calendar import moment  # noqa: E402
from open_familyoffice.data.markets import coinbase  # noqa: E402
from open_familyoffice.store.store import Bar  # noqa: E402

ET_MIDNIGHT = "T05:00:00+00:00"  # Yahoo's daily bar time in winter


def _spy(day, open_, close, adj):
    return Bar(f"{day}{ET_MIDNIGHT}", {"Open": open_, "Close": close, "Adj Close": adj})


def test_sessions_read_returns_and_early_closes():
    bars = [_spy("2025-11-26", 100, 101, 100), _spy("2025-11-28", 100, 99, 102)]
    found = fm.sessions(bars, {date(2025, 11, 28): time(13)})
    assert found[0].close_close is None and found[0].gap is None
    assert found[0].close_at == datetime(2025, 11, 26, 21, tzinfo=UTC)
    assert found[1].close_at == datetime(2025, 11, 28, 18, tzinfo=UTC)
    assert found[1].open_close == pytest.approx(-0.01)
    assert found[1].close_close == pytest.approx(0.02)
    assert found[1].gap == pytest.approx(1.02 / 0.99 - 1)


def test_nights_run_from_the_close_to_nine_and_mark_weekends():
    bars = [_spy("2025-01-09", 1, 1, 1), _spy("2025-01-10", 1, 1, 1), _spy("2025-01-13", 1, 1, 1)]
    weekday, weekend = fm.nights(fm.sessions(bars, {}))
    assert weekday.start == datetime(2025, 1, 9, 21, tzinfo=UTC)
    assert weekday.end == datetime(2025, 1, 10, 14, tzinfo=UTC)
    assert not weekday.weekend and weekend.weekend and weekend.day == date(2025, 1, 13)


def _hourly(start, prices):
    t0 = datetime.fromisoformat(start)
    return [Bar((t0 + timedelta(hours=i)).isoformat(), {"Close": p}) for i, p in enumerate(prices)]


def test_closes_stamp_each_bar_at_its_end_and_price_at_falls_back():
    found = fm.closes(_hourly("2025-01-01T00:00:00+00:00", [1.0, 2.0]))
    t = datetime(2025, 1, 1, 2, tzinfo=UTC)
    assert fm.price_at(found, t) == 2.0
    assert fm.price_at(found, t + timedelta(hours=fm.FALLBACK)) == 2.0
    assert fm.price_at(found, t + timedelta(hours=fm.FALLBACK + 1)) is None


def test_overnight_needs_a_price_at_both_ends():
    night = fm.Night(date(2025, 1, 10), datetime(2025, 1, 9, 21, tzinfo=UTC),
                     datetime(2025, 1, 10, 14, tzinfo=UTC), False)  # fmt: skip
    bars = _hourly("2025-01-09T20:00:00+00:00", [10.0] + [11.0] * 16 + [12.0])
    assert fm.overnight(fm.closes(bars), [night]) == {date(2025, 1, 10): pytest.approx(0.2)}
    assert fm.overnight(fm.closes(bars[:1]), [night]) == {}
    assert fm.overnight({}, [night]) == {}


def test_hac_recovers_a_known_slope():
    rng = random.Random(1)
    x = [rng.gauss(0, 1) for _ in range(400)]
    y = [0.5 + 2 * v + rng.gauss(0, 0.1) for v in x]
    fit = fm.hac(y, {"x": x})
    assert fit["n"] == 400 and fit["x"]["coef"] == pytest.approx(2, abs=0.02)
    assert fit["const"]["coef"] == pytest.approx(0.5, abs=0.02) and fit["x"]["t"] > 100
    assert 0.99 < fit["r2"] <= 1


def test_mean_test_handles_a_flat_series():
    flat = fm.mean_test([0.1, 0.1, 0.1])
    assert flat["mean"] == pytest.approx(0.1) and math.isnan(flat["t"]) and math.isnan(flat["p"])
    moving = fm.mean_test([0.1, 0.2, 0.3, 0.2])
    assert moving["n"] == 4 and moving["t"] > 0 and moving["p"] < 1


def test_sign_of_each_case():
    assert (fm.sign(2.0), fm.sign(-0.1), fm.sign(0.0)) == (1, -1, 0)


def test_gated_signs_the_session_by_the_move():
    x = [0.06, -0.07, 0.01, -0.02, 0.05, 0.0]
    y = [0.01, -0.02, 0.003, -0.001, -0.004, 0.002]
    g = fm.gated(x, y, 0.05)
    assert (g["up"], g["down"], g["nights"]) == (2, 1, 6)
    assert g["signed"]["n"] == 3
    assert g["signed"]["mean"] == pytest.approx((0.01 + 0.02 - 0.004) / 3)
    assert g["hit"] == pytest.approx(2 / 3)
    assert g["up_mean"] == pytest.approx(0.003) and g["down_mean"] == pytest.approx(-0.02)
    assert g["other_mean"] == pytest.approx((0.003 - 0.001 + 0.002) / 3)
    assert g["up_t"] is not None and g["down_t"] is None


def test_gated_with_no_gated_night():
    g = fm.gated([0.01, 0.02], [0.1, 0.2], 0.05)
    assert g["signed"] is None and g["hit"] is None and g["up_mean"] is None
    empty = fm.gated([0.1], [0.1], 0.05)
    assert empty["other_mean"] is None and empty["signed"] is None


def test_deciles_split_by_the_move():
    x = list(range(20))
    y = [1.0 if v >= 10 else -1.0 for v in x]
    rows = fm.deciles([float(v) for v in x], y)
    assert len(rows) == 10 and all(r["nights"] == 2 for r in rows)
    assert rows[0]["x"] == 0.5 and rows[0]["rose"] == 0 and rows[-1]["rose"] == 1


def test_big_days_count_the_two_by_two():
    out = fm.big_days([0.06, 0.06, 0.0, 0.0], [0.02, 0.0, 0.0, -0.02], 0.05)
    assert out["table"] == [[1, 1], [1, 1]]
    assert out["gated_share"] == 0.5 and out["other_share"] == 0.5 and out["p"] == 1.0
    assert fm.big_days([0.0], [0.0], 0.05)["gated_share"] is None


def test_trailing_vol_reads_only_past_nights():
    x = [0.01 * ((-1) ** i) for i in range(fm.VOL_MIN + 2)]
    vols = fm.trailing_vol(x)
    assert vols[fm.VOL_MIN - 1] is None and vols[fm.VOL_MIN] is not None
    x[fm.VOL_MIN] = 5.0  # a night's own move must not change its volatility
    assert fm.trailing_vol(x)[fm.VOL_MIN] == vols[fm.VOL_MIN]


def test_trailing_vol_window_drops_old_nights():
    x = [1.0, -1.0] * 10 + [0.01, -0.01] * (fm.VOL_WINDOW // 2)
    assert fm.trailing_vol(x + [0.0])[-1] == pytest.approx(0.01, rel=0.01)


def test_vol_multiple_and_vol_gated():
    rng = random.Random(2)
    x = [rng.gauss(0, 0.02) for _ in range(400)]
    k = fm.vol_multiple(x)
    assert k == pytest.approx(2.5, rel=0.15)
    out = fm.vol_gated(x, [0.0] * 400, k)
    assert out["k"] == k and out["nights"] == 400 - fm.VOL_MIN


def test_signed_series_is_zero_off_the_gate():
    days = [date(2025, 1, d) for d in (1, 2, 3)]
    x = {days[0]: 0.06, days[1]: 0.01}
    y = {d: 0.01 for d in days}
    assert fm.signed_series(x, y, days, 0.05) == [0.01, 0.0, 0.0]


def test_holm_steps_down_and_keeps_order():
    assert fm.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert fm.holm([0.5, 0.9]) == [1.0, 1.0]


def test_rank_counts_larger_members():
    assert fm.rank({"a": 3.0, "b": 1.0, "c": 2.0}, "c") == 2


# The data pull.


def test_candidates_keep_usd_coins_only():
    products = [{"id": "FIL-USD", "quote_currency": "USD", "base_currency": "FIL"},
                {"id": "USDT-USD", "quote_currency": "USD", "base_currency": "USDT"},
                {"id": "FIL-EUR", "quote_currency": "EUR", "base_currency": "FIL"}]  # fmt: skip
    assert fd.candidates(products) == ["FIL-USD"]


def test_screen_keeps_coins_that_traded_by_the_cutoff():
    urls = []

    def read(url):
        urls.append(url)
        if url.endswith("/products"):
            return [{"id": s, "quote_currency": "USD", "base_currency": s[:-4]}
                    for s in ("AAA-USD", "BBB-USD", "CCC-USD")]  # fmt: skip
        if "AAA-USD" in url:
            return [[0, 1, 1, 1, 1, 5.0]]
        if "BBB-USD" in url:
            return [[0, 1, 1, 1, 1, 0.0]]
        return []

    assert fd.screen(read) == ["AAA-USD"]
    assert "granularity=86400" in urls[1] and "end=2021-12-31T00:00:00Z" in urls[1]
    assert "start=2021-03-07T00:00:00Z" in urls[1]


def test_needed_lists_each_series():
    series = fd.needed(["FIL-USD"])
    keys = {(s.dataset, s.symbol, b) for s, b in series}
    yahoo = "yahoo-finance"
    assert keys == {(coinbase.DATASET, "FIL-USD", "hourly"), (yahoo, "SPY", "daily"),
                    (yahoo, "ES=F", "hourly"), (yahoo, "NQ=F", "hourly")}  # fmt: skip


def test_data_main_screens_once_then_pulls(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(fd, "screen", lambda read: ["FIL-USD"])
    seen = []

    def fetch(symbol, horizon, last):
        seen.append((symbol, horizon))
        return [Bar("2025-01-01T00:00:00+00:00", {"Close": 1.0})]

    fetchers = {coinbase.DATASET: fetch, "yahoo-finance": fetch}
    assert fd.main(["--root", str(tmp_path)], fetchers=fetchers) == 0
    assert json.loads((tmp_path / fd.FAMILY).read_text()) == ["FIL-USD"]
    assert ("FIL-USD", "hourly") in seen and ("SPY", "daily") in seen
    monkeypatch.setattr(fd, "screen", lambda read: pytest.fail("screened twice"))
    again = tmp_path / "again"
    again.mkdir()
    (again / fd.FAMILY).write_text('["FIL-USD"]')

    def broken(symbol, horizon, last):
        raise OSError("down")

    assert fd.main(["--root", str(again)], fetchers={coinbase.DATASET: broken,
                                                     "yahoo-finance": fetch}) == 1  # fmt: skip


# The runs, on a synthetic store.


def _synthetic(root, coins, days=700, seed=3):
    """Write SPY, coins and futures bars where FIL's big nights predict SPY's session."""
    from open_familyoffice.store.store import Store
    from open_familyoffice.units import Source

    rng = random.Random(seed)
    store = Store(root)
    now = datetime(2026, 12, 3, tzinfo=UTC)
    day, spy, hourly = date(2023, 1, 2), [], {c: [] for c in [*coins, *fd.FUTURES]}
    price = {c: 100.0 for c in hourly}
    adj = 100.0
    while len(spy) < days:
        if day.weekday() < 5:
            start = datetime(day.year, day.month, day.day, tzinfo=UTC)
            move = rng.gauss(0, 0.04)
            signal = moment(day, fm.SIGNAL_AT).astimezone(UTC).hour - 1  # closes at 09:00 ET
            for c in hourly:
                for h in range(24):
                    if h == signal:
                        price[c] *= 1 + (move if c == "FIL-USD" else rng.gauss(0, 0.02))
                    hourly[c].append(Bar((start + timedelta(hours=h)).isoformat(),
                                         {"Close": price[c]}))  # fmt: skip
            oc = (
                0.01 * fm.sign(move) + rng.gauss(0, 0.002)
                if abs(move) >= fm.GATE
                else rng.gauss(0, 0.005)
            )
            adj *= 1 + oc
            spy.append(Bar(f"{day}{ET_MIDNIGHT}", {"Open": 100.0, "Close": 100 * (1 + oc),
                                                   "Adj Close": adj}))  # fmt: skip
        day += timedelta(days=1)
    store.record(Source(fd.YAHOO, fd.SPY), spy, now, "daily")
    for c, bars in hourly.items():
        dataset = fd.YAHOO if c in fd.FUTURES else coinbase.DATASET
        store.record(Source(dataset, c), bars, now, "hourly")
    (root / fd.FAMILY).write_text(json.dumps(coins))


def test_experiments_find_a_planted_effect(tmp_path):
    coins = ["BTC-USD", "ETH-USD", "FIL-USD"]
    _synthetic(tmp_path, coins)
    out = tmp_path / "results.jsonl"
    assert fe.main(["--root", str(tmp_path), "--out", str(out)]) == 0
    lines = [json.loads(line) for line in out.read_text().splitlines()]
    kinds = {line["kind"] for line in lines}
    assert {"holdout", "counts", "regression", "gate", "close-close", "deciles", "big-days",
            "thresholds", "vol-gate", "cumulative", "futures", "family"} <= kinds  # fmt: skip
    main = next(x for x in lines if x["kind"] == "gate" and x["coin"] == "FIL-USD"
                and x["sample"] == "main")  # fmt: skip
    assert main["signed"]["mean"] == pytest.approx(0.01, abs=0.001) and main["signed"]["t"] > 10
    cum = next(x for x in lines if x["kind"] == "cumulative" and x["coin"] == "FIL-USD")
    assert len(cum["points"]) == main["signed"]["n"]
    assert cum["points"][-1][1] == pytest.approx(main["signed"]["n"] * main["signed"]["mean"],
                                                 abs=1e-4)  # fmt: skip
    family = next(x for x in lines if x["kind"] == "family")
    assert family["fil_rank"] == 1 and family["coins"] == 3
    fil = next(r for r in family["rows"] if r["coin"] == "FIL-USD")
    assert fil["stepm"] == "long" and fil["q"] < 0.05
    assert all("stepm" not in r for r in family["rows"] if r["coin"] != "FIL-USD")


def test_aligned_and_counts():
    days = [date(2025, 1, 6), date(2025, 1, 7), date(2025, 1, 8)]
    kept, xs, ys = fe.aligned({days[0]: 0.06, days[2]: -0.01}, {d: 0.0 for d in days}, days)
    assert kept == [days[0], days[2]] and xs == [0.06, -0.01] and ys == [0.0, 0.0]
    c = fe.counts(kept, {days[0]: 0.06, days[2]: -0.01}, {days[0]})
    assert c["gated"] == 1 and c["weekend"] == {"nights": 1, "gated": 1}
    assert c["years"] == [{"year": 2025, "nights": 2, "up": 1, "down": 0}]
