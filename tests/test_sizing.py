"""Continuous sizing: scale-up vol target, Carver forecasts, Baker-McHale Kelly, buffers (#1429)."""

import math
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import numpy as np
import pytest

from open_familyoffice import tick, units
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Market, simulate, strategy_policy
from open_familyoffice.rules import spec
from open_familyoffice.rules.interpreter import interpret
from open_familyoffice.sizing import rules as sizing_rules
from open_familyoffice.sizing import weights as sizing_weights
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Dataset, Registry, RegistryError, Source, Strategy, Ticker
from tests.test_harness import FREE
from tests.test_units import TICKER, _write

T0 = datetime(2024, 1, 2, 21, tzinfo=UTC)
SRC_A = Source("prices", "AAA")
SRC_B = Source("prices", "BBB")


class _Feed:
    """Minimal point-in-time feed over fixed ticker bars for sizing unit tests."""

    def __init__(self, bars: dict[str, list[Bar]]):
        self._bars = bars

    def ticker(self, ticker: str) -> list[Bar]:
        return self._bars[ticker]


def _bars(prices: list[float]) -> list[Bar]:
    return [Bar((T0 + timedelta(days=i)).isoformat(), {"Close": p}) for i, p in enumerate(prices)]


def _rule(sizing_block: dict, score: dict | None = None) -> dict:
    return {"score": score or {"price": {}}, "sizing": sizing_block}


# Validation rules and venue margin caps


def test_margin_limit_and_sizing_validation():
    assert sizing_rules.margin_limit([]) == 1.0
    assert sizing_rules.margin_limit(["futures", "fx"]) == 10.0
    assert sizing_rules.margin_limit(["futures", "equities"]) == 2.0
    assert sizing_rules.margin_limit(["equities", "crypto"]) == 1.0

    params = {
        "w": 5,
        "zero": 0.0,
        "neg": -1.0,
        "half": 0.5,
        "one": 1.0,
        "two": 2.0,
        "eleven": 11.0,
        "tv": 0.10,
    }
    bad = [
        (
            {
                "weights": "equal",
                "side": "long",
                "leverage": "zero",
                "target_volatility": "tv",
                "window": "w",
            },
            r"rule\.sizing\.leverage: zero must be in \(0, 10\]",
        ),
        (
            {
                "weights": "equal",
                "side": "long",
                "leverage": "eleven",
                "target_volatility": "tv",
                "window": "w",
            },
            r"rule\.sizing\.leverage: eleven must be in \(0, 10\]",
        ),
        (
            {"weights": "equal", "side": "long", "leverage": "two"},
            r"rule\.sizing\.leverage: requires a volatility target, kelly or forecast weights",
        ),
        (
            {"weights": "equal", "side": "long", "buffer": "zero"},
            r"rule\.sizing\.buffer: zero must be in \(0, 1\]",
        ),
        (
            {"weights": "equal", "side": "long", "buffer": "two"},
            r"rule\.sizing\.buffer: two must be in \(0, 1\]",
        ),
        (
            {"weights": "equal", "side": "long", "kelly": "zero", "window": "w"},
            r"rule\.sizing\.kelly: zero must be in \(0, 1\]",
        ),
        (
            {"weights": "equal", "side": "long", "kelly": "two", "window": "w"},
            r"rule\.sizing\.kelly: two must be in \(0, 1\]",
        ),
        (
            {
                "weights": "equal",
                "side": "long",
                "kelly": "half",
                "target_volatility": "tv",
                "window": "w",
            },
            r"rule\.sizing: kelly can't be combined with a volatility or variance target",
        ),
        (
            {"weights": "equal", "side": "long", "kelly": "half"},
            r"need a window$",
        ),
        (
            {"weights": "forecast", "side": "long"},
            r"need a window$",
        ),
        (
            {"weights": "forecast", "side": "long", "window": "w", "forecast_cap": "zero"},
            r"rule\.sizing\.forecast_cap: zero must be positive",
        ),
        (
            {"weights": "equal", "side": "long", "forecast_cap": "two"},
            r"rule\.sizing\.forecast_cap: requires weights: forecast",
        ),
    ]
    for s_block, match in bad:
        with pytest.raises(spec.SpecError, match=match):
            spec.check(_rule(s_block), params)

    # The strategy's gross cap bounds the sizing's scale-up cap too.
    valid = spec.check(
        _rule(
            {
                "weights": "equal",
                "side": "long",
                "window": "w",
                "target_volatility": "tv",
                "leverage": "two",
            }
        ),
        params,
    )
    assert spec.leverage(2.0, valid, params) == 2.0
    with pytest.raises(spec.SpecError, match="rule.sizing.leverage exceeds leverage 1.5"):
        spec.leverage(1.5, valid, params)
    with pytest.raises(spec.SpecError, match=r"leverage must be a number in \[1, 10\]"):
        spec.leverage(True, valid, params)


def test_registry_load_rejects_sizing_leverage_above_venue_margin(tmp_path):
    _write(
        tmp_path,
        "datasets",
        "prices",
        "name: P\ndescription: D\nprovider: p\nurl: https://example.org/\n"
        "access: free\nfrequencies: [daily]\nsurvivorship: free\npublish: raw\n",
    )
    _write(tmp_path, "tickers", "AAA", TICKER.format(symbol="A"))
    strat = (
        "name: S\ndescription: D\nhorizon: daily\nstatus: prelive\ntickers: [AAA]\n"
        "leverage: 3.0\nparameters:\n  w: 5\n  tv: 0.15\n  lev: 3.0\n"
        "rule:\n  score: {price: {}}\n  sizing:\n    weights: equal\n    side: long\n"
        "    window: w\n    target_volatility: tv\n    leverage: lev\n"
    )
    _write(tmp_path, "strategies", "s", strat)
    with pytest.raises(
        RegistryError, match=r"strategies/s: rule\.sizing\.leverage 3 exceeds venue margin limit 2"
    ):
        units.load(tmp_path)
    # Within Reg-T 2x equity margin limit loads cleanly.
    _write(tmp_path, "strategies", "s", strat.replace("3.0", "2.0"))
    assert units.load(tmp_path).strategies["s"].leverage == 2.0


# Volatility targeting that scales up


def test_volatility_target_scales_up_when_sizing_leverage_is_set():
    # Low-volatility rising series (~0.5% daily alternating moves, ~8% annual vol).
    prices = [100.0]
    for i in range(1, 25):
        prices.append(prices[-1] * (1.006 if i % 2 else 0.996))
    feed = _Feed({"AAA": _bars(prices)})
    params = {"w": 20, "tv": 0.20, "lev": 2.0}
    no_lev = interpret(
        spec.check(
            _rule({"weights": "equal", "side": "long", "window": "w", "target_volatility": "tv"}),
            params,
        ),
        ["AAA"],
        params,
    )
    with_lev = interpret(
        spec.check(
            _rule(
                {
                    "weights": "equal",
                    "side": "long",
                    "window": "w",
                    "target_volatility": "tv",
                    "leverage": "lev",
                }
            ),
            params,
        ),
        ["AAA"],
        params,
    )
    now = T0 + timedelta(days=24)
    # With no scale-up cap the scale stops at 1.0; with a cap of 2.0 it scales up.
    assert no_lev(feed, now)["AAA"] == pytest.approx(1.0)
    assert 1.5 < with_lev(feed, now)["AAA"] <= 2.0
    # A very high target hits the cap of 2.0 exactly.
    capped = interpret(
        spec.check(
            _rule(
                {
                    "weights": "equal",
                    "side": "long",
                    "window": "w",
                    "target_volatility": "high_tv",
                    "leverage": "lev",
                }
            ),
            {**params, "high_tv": 5.0},
        ),
        ["AAA"],
        {**params, "high_tv": 5.0},
    )
    assert capped(feed, now)["AAA"] == pytest.approx(2.0)


# Carver forecast-scaled sizing


def test_forecast_sizing_scales_one_ticker_by_signal_strength_and_vol():
    # Trend accelerates at the end so latest 3-bar return exceeds its trailing average magnitude.
    prices = [100.0]
    for i in range(1, 20):
        step = (1.004 if i % 2 else 1.000) if i < 16 else (1.017 if i % 2 else 1.013)
        prices.append(prices[-1] * step)
    feed = _Feed({"AAA": _bars(prices)})
    params = {"lb": 3, "w": 10, "tv": 0.04, "lev": 2.0, "fcap": 1.5}
    rule = spec.check(
        _rule(
            {
                "weights": "forecast",
                "side": "long",
                "window": "w",
                "target_volatility": "tv",
                "leverage": "lev",
                "forecast_cap": "fcap",
            },
            score={"return": {"of": {"price": {}}, "window": "lb"}},
        ),
        params,
    )
    # Compare signal strength directly (no vol target) and with vol targeting.
    plain_rule = spec.check(
        _rule(
            {
                "weights": "forecast",
                "side": "long",
                "window": "w",
                "leverage": "lev",
                "forecast_cap": "fcap",
            },
            score={"return": {"of": {"price": {}}, "window": "lb"}},
        ),
        params,
    )
    plain_fn = interpret(plain_rule, ["AAA"], params)
    early_plain = plain_fn(_Feed({"AAA": _bars(prices[:15])}), T0 + timedelta(days=14))
    late_plain = plain_fn(feed, T0 + timedelta(days=19))
    assert 0.0 < early_plain["AAA"] < late_plain["AAA"] <= 1.5
    fn = interpret(rule, ["AAA"], params)
    # Vol targeting scales down when realized volatility rises in the accelerating leg.
    early = fn(_Feed({"AAA": _bars(prices[:15])}), T0 + timedelta(days=14))
    late = fn(feed, T0 + timedelta(days=19))
    assert 0.0 < late["AAA"] < early["AAA"] <= 2.0

    # Sign side supports negative forecasts, cap limits per-ticker share, and gross cap binds.
    falling = [100.0 * (0.99**i) for i in range(15)]
    sign_params = {"lb": 2, "w": 8, "cap": 0.4, "lev": 0.6}
    sign_rule = spec.check(
        _rule(
            {"weights": "forecast", "side": "sign", "window": "w", "cap": "cap", "leverage": "lev"},
            score={"return": {"of": {"price": {}}, "window": "lb"}},
        ),
        sign_params,
    )
    sign_fn = interpret(sign_rule, ["AAA", "BBB"], sign_params)
    out = sign_fn(
        _Feed({"AAA": _bars(prices[:15]), "BBB": _bars(falling)}), T0 + timedelta(days=14)
    )
    assert out["AAA"] > 0 and out["BBB"] < 0
    assert abs(out["AAA"]) <= 0.4 and abs(out["BBB"]) <= 0.4
    assert sum(abs(v) for v in out.values()) <= 0.6 + 1e-9

    # Edge cases: non-positive long score, flat prices, short history, missing eval_node.
    flat = _Feed({"AAA": _bars([100.0] * 15)})
    assert fn(flat, T0 + timedelta(days=14)) == {}
    neg_fn = interpret(
        spec.check(
            _rule(
                {"weights": "forecast", "side": "long", "window": "w"},
                score={"return": {"of": {"price": {}}, "window": "lb"}},
            ),
            params,
        ),
        ["AAA"],
        params,
    )
    assert neg_fn(_Feed({"AAA": _bars(falling)}), T0 + timedelta(days=14)) == {}
    assert neg_fn(_Feed({"AAA": _bars(prices[:4])}), T0 + timedelta(days=3)) == {}
    with pytest.raises(ValueError, match="weights: forecast requires score_node and eval_node"):
        sizing_weights.size(
            {"AAA": 1.0}, None, {"weights": "forecast", "side": "long", "window": "w"}
        )  # type: ignore[arg-type]


def test_forecast_sizing_handles_zero_vol_and_short_vol_window():
    # Score uses constant positive price (avg_abs > 0) while volatility is 0 -> skipped.
    flat = _Feed({"AAA": _bars([100.0] * 12)})
    params = {"w": 8, "tv": 0.15}
    rule = spec.check(
        _rule({"weights": "forecast", "side": "long", "window": "w", "target_volatility": "tv"}),
        params,
    )
    assert interpret(rule, ["AAA"], params)(flat, T0 + timedelta(days=11)) == {}
    # Short price window triggers Short inside _forecast_unit and skips ticker cleanly.
    short_feed = _Feed({"AAA": _bars([100.0, 101.0, 102.0])})
    assert interpret(rule, ["AAA"], params)(short_feed, T0 + timedelta(days=2)) == {}
    # Zero price in trailing volatility window raises Short and returns empty book.
    zero_feed = _Feed({"AAA": _bars([100.0, 0.0, 101.0, 102.0, 103.0, 104.0, 105.0, 106.0, 107.0])})
    assert interpret(rule, ["AAA"], params)(zero_feed, T0 + timedelta(days=8)) == {}
    # Non-finite past score values are skipped when averaging absolute forecasts.
    from open_familyoffice.rules.interpreter_context import Context

    ctx = Context(_Feed({"AAA": _bars([100.0 + i for i in range(10)])}), ["AAA"], {"w": 4})
    vals = iter([1.0, math.nan, 3.0, 2.0])
    assert sizing_weights._avg_abs_score(
        "AAA", {"price": {}}, 4, ctx, lambda _n, _c, _b: next(vals)
    ) == pytest.approx(2.0)


# Baker & McHale shrunk fractional Kelly


def test_baker_mchale_fractional_kelly_scales_by_shrunk_edge_over_variance():
    # Positive drift with small noise: exact hand-checked Baker & McHale Eq. 5 formula.
    rets = [0.004, 0.001, 0.003, 0.002, 0.005, 0.001, 0.004, 0.002, 0.003, 0.002]
    prices = [100.0]
    for r in rets:
        prices.append(prices[-1] * (1 + r))
    mu = float(np.mean(rets))
    var = float(np.var(rets, ddof=1))
    shrink = (mu * mu) / (mu * mu + var / len(rets))
    expected = min(2.0, 0.5 * shrink * (mu / var))
    params = {"w": 10, "k": 0.5, "lev": 2.0}
    rule = spec.check(
        _rule({"weights": "equal", "side": "long", "window": "w", "kelly": "k", "leverage": "lev"}),
        params,
    )
    fn = interpret(rule, ["AAA"], params)
    assert fn(_Feed({"AAA": _bars(prices)}), T0 + timedelta(days=10))["AAA"] == pytest.approx(
        expected
    )
    # Negative drift or flat series or short history returns empty book (0 exposure).
    down = [100.0 * (0.995**i) for i in range(12)]
    assert fn(_Feed({"AAA": _bars(down)}), T0 + timedelta(days=11)) == {}
    assert fn(_Feed({"AAA": _bars([100.0] * 12)}), T0 + timedelta(days=11)) == {}
    assert fn(_Feed({"AAA": _bars(prices[:5])}), T0 + timedelta(days=4)) == {}
    # Forecast weights + kelly composes cleanly.
    fk_rule = spec.check(
        _rule(
            {"weights": "forecast", "side": "long", "window": "w", "kelly": "k", "leverage": "lev"}
        ),
        params,
    )
    assert interpret(fk_rule, ["AAA"], params)(
        _Feed({"AAA": _bars(prices)}), T0 + timedelta(days=10)
    )


# Trading buffer in harness.strategy_policy and tick.act_strategy


def test_apply_buffer_holds_small_changes_and_trades_large_ones():
    # Within 10% of held 0.80 -> keep 0.80; above 10% -> trade to target.
    assert sizing_weights.apply_buffer({"AAA": 0.85}, {"AAA": 0.80}, 0.10, 1.0) == {"AAA": 0.80}
    assert sizing_weights.apply_buffer({"AAA": 0.92}, {"AAA": 0.80}, 0.10, 1.0) == {"AAA": 0.92}
    # Full exit and fresh entry always execute.
    assert sizing_weights.apply_buffer({}, {"AAA": 0.80}, 0.10, 1.0) == {}
    assert sizing_weights.apply_buffer({"AAA": 0.05}, {}, 0.10, 1.0) == {"AAA": 0.05}
    # If holding drifted weight would breach max_gross, fall back to unbuffered target.
    assert sizing_weights.apply_buffer(
        {"AAA": 0.50, "BBB": 0.50}, {"AAA": 0.54, "BBB": 0.40}, 0.10, 1.0
    ) == {"AAA": 0.50, "BBB": 0.50}


def test_buffer_cuts_turnover_in_simulate_and_applies_in_tick(tmp_path):
    ds = [T0 + timedelta(days=i) for i in range(5)]
    recs = [
        {
            "time": t.isoformat(),
            "seen_at": (t + timedelta(hours=1)).isoformat(),
            "values": {"Close": 100.0},
        }
        for t in ds
    ]
    datasets = {
        "prices": Dataset(
            "prices", "P", "D", "p", "https://example.org/", "free", ("daily",), "free", "raw"
        )
    }
    tickers = {"AAA": Ticker("AAA", "A", "equities", "X", True, "USD", (SRC_A,))}
    base_rule = spec.check(_rule({"weights": "equal", "side": "long"}), {})
    buf_rule = spec.check(_rule({"weights": "equal", "side": "long", "buffer": "b"}), {"b": 0.10})
    s_plain = Strategy("plain", "P", "D", "daily", "live", ("AAA",), (), {}, rule=base_rule)
    s_buf = Strategy("buf", "B", "D", "daily", "live", ("AAA",), (), {"b": 0.10}, rule=buf_rule)
    reg = Registry(datasets, tickers, {"plain": s_plain, "buf": s_buf}, {})
    assert sizing_weights.buffer_of(s_plain) is None and sizing_weights.buffer_of(s_buf) == 0.10

    # Target wiggles between 0.80 and 0.84 (5% move <= 10% buffer): buffered run trades only once.
    steps = iter([0.80, 0.84, 0.81, 0.83])
    m = Market(ds, {"AAA": dict.fromkeys(ds, 100.0)}, {"AAA": {}}, {"AAA": {}})
    pol_plain = strategy_policy(reg, s_plain, {SRC_A: recs}, lambda _d, _n: {"AAA": next(steps)})
    run_plain = simulate(m, pol_plain, VENUES["ibkr-us-stocks"], 100_000.0)
    steps2 = iter([0.80, 0.84, 0.81, 0.83])
    pol_buf = strategy_policy(reg, s_buf, {SRC_A: recs}, lambda _d, _n: {"AAA": next(steps2)})
    run_buf = simulate(m, pol_buf, VENUES["ibkr-us-stocks"], 100_000.0)
    assert len(run_plain.trades) == 4 and len(run_buf.trades) == 1
    assert run_buf.turnover < run_plain.turnover

    # Live tick.act_strategy applies the same buffer against the ledger's drifted weights.
    store = Store(tmp_path)
    store.record(SRC_A, [Bar(r["time"], r["values"]) for r in recs[:2]], ds[1], "daily")
    store.act("strategies", "buf", ds[0], {"AAA": 0.95}, {"AAA": 100.0})
    store.acted("strategies", "buf", ds[0])
    status = tick.act_strategy(
        reg,
        store,
        replace(s_buf, rule=buf_rule),
        ds[1] + timedelta(hours=1),
        lambda _id: None,
    )
    assert status == "acted"
    assert store.ledger("strategies", "buf")[-1]["targets"] == {"AAA": 0.95}
    # Code strategy with rule=None has no buffer.
    assert sizing_weights.buffer_of(replace(s_buf, rule=None)) is None
    assert math.isfinite(run_buf.costs) and FREE.margin_spread == 0.0


# Mutation-killing checks of exact values (#1429)


def test_leverage_bound_is_inclusive_and_basis_needs_exactly_window_plus_one_prices():
    params = {"w": 3, "tv": 0.1, "ten": 10.0}
    block = {"weights": "equal", "side": "long", "window": "w", "target_volatility": "tv"}
    assert spec.check(_rule({**block, "leverage": "ten"}), params)
    # Inverse volatility reads exactly window + 1 closes, so 4 bars are enough for a window of 3.
    feed = _Feed(
        {"AAA": _bars([100.0, 101.0, 100.0, 102.0]), "BBB": _bars([50.0, 52.0, 50.0, 53.0])}
    )
    iv = spec.check(_rule({"weights": "inverse_volatility", "side": "long", "window": "w"}), params)
    out = interpret(iv, ["AAA", "BBB"], params)(feed, T0 + timedelta(days=3))
    assert set(out) == {"AAA", "BBB"} and sum(out.values()) == pytest.approx(1.0)


def _unit_ctx(prices: list[float], params: dict):
    from open_familyoffice.rules.interpreter_context import Context

    return Context(_Feed({"AAA": _bars(prices)}), ["AAA", "BBB"], params, ticker="AAA")


def test_forecast_unit_uses_variance_power_two_and_the_gross_parameter():
    prices = [100.0, 101.0, 99.5, 102.0, 100.5, 103.0]
    params = {"w": 4, "tv": 0.02, "g": 0.6}
    ctx = _unit_ctx(prices, params)
    vol = sizing_weights._volatility(ctx, {"AAA": 1.0}, 4)
    var_unit = sizing_weights._forecast_unit(
        "AAA", ctx, {"weights": "forecast", "window": "w", "target_variance": "tv"}, 2
    )
    assert var_unit == pytest.approx(0.02 / vol**2 / 2)
    gross_unit = sizing_weights._forecast_unit("AAA", ctx, {"window": "w", "gross": "g"}, 2)
    assert gross_unit == pytest.approx(0.3)


def test_forecast_long_short_measures_the_score_from_the_centre():
    # Both rise, so both scores are above 0, but BBB's is below their mean and is shorted.
    fast = _bars([100.0 * 1.02**i for i in range(12)])
    slow = _bars([100.0 * 1.01**i for i in range(12)])
    params = {"lb": 2, "w": 6}
    rule = spec.check(
        _rule(
            {"weights": "forecast", "side": "long_short", "window": "w"},
            score={"return": {"of": {"price": {}}, "window": "lb"}},
        ),
        params,
    )
    feed = _Feed({"AAA": fast, "BBB": slow})
    out = interpret(rule, ["AAA", "BBB"], params)(feed, T0 + timedelta(days=11))
    assert out["AAA"] > 0 and out["BBB"] < 0


def test_kelly_cap_is_the_scale_up_cap_over_the_current_gross():
    rets = [0.004, 0.003, 0.005, 0.004, 0.003, 0.005, 0.004, 0.003, 0.005, 0.004]
    prices = [100.0]
    for r in rets:
        prices.append(prices[-1] * (1 + r))
    params = {"w": 10, "k": 1.0, "lev": 2.0, "g": 0.5}
    rule = spec.check(
        _rule(
            {
                "weights": "equal",
                "side": "long",
                "window": "w",
                "kelly": "k",
                "leverage": "lev",
                "gross": "g",
            }
        ),
        params,
    )
    out = interpret(rule, ["AAA"], params)(_Feed({"AAA": _bars(prices)}), T0 + timedelta(days=10))
    assert out["AAA"] == pytest.approx(2.0)  # 0.5 scaled by 2.0 / 0.5, not by 2.0 * 0.5


def test_tick_prices_an_unclosed_bar_at_its_previous_close(tmp_path):
    t0 = datetime(2024, 1, 2, 5, tzinfo=UTC)  # Yahoo stamps a daily bar at midnight New York
    t1 = t0 + timedelta(days=1)
    yahoo = Source("yahoo-finance", "BBB")
    datasets = {
        d: Dataset(d, d, "D", "p", "https://example.org/", "free", ("daily",), "free", "raw")
        for d in ("prices", "yahoo-finance")
    }
    tickers = {
        "AAA": Ticker("AAA", "A", "equities", "X", True, "USD", (SRC_A,)),
        "BBB": Ticker("BBB", "B", "equities", "X", True, "USD", (yahoo,)),
    }
    s = Strategy("s", "S", "D", "daily", "live", ("AAA", "BBB"), (), {})
    reg = Registry(datasets, tickers, {"s": s}, {})
    store = Store(tmp_path)
    now = t1 + timedelta(hours=1)
    bars = [Bar(t0.isoformat(), {"Close": 10.0}), Bar(t1.isoformat(), {"Close": 11.0})]
    store.record(SRC_A, bars, now, "daily")
    bars = [Bar(t0.isoformat(), {"Close": 50.0}), Bar(t1.isoformat(), {"Close": 60.0})]
    store.record(yahoo, bars, now, "daily")
    status = tick.act_strategy(reg, store, s, now, lambda _id: lambda _d, _n: {"AAA": 0.5})
    assert status == "acted"
    # BBB's bar at t1 closes a day later, so the tick prices BBB at its close of t0.
    assert store.ledger("strategies", "s")[-1]["prices"]["BBB"] == 50.0


def test_kelly_shrinks_an_uncapped_bet_and_forecast_reads_gross_and_needs_its_nodes():
    # Noisy returns: mu / var is small, so the Kelly scale stays below the cap of 2.
    rets = [0.05, -0.04, 0.06, -0.03, 0.04, -0.02, 0.05, -0.04, 0.03, 0.01]
    prices = [100.0]
    for r in rets:
        prices.append(prices[-1] * (1 + r))
    mu, var = float(np.mean(rets)), float(np.var(rets, ddof=1))
    shrink = (mu * mu) / (mu * mu + var / len(rets))
    expected = 0.5 * shrink * (mu / var)
    assert expected < 2.0
    params = {"w": 10, "k": 0.5, "lev": 2.0, "g": 0.5}
    rule = spec.check(
        _rule({"weights": "equal", "side": "long", "window": "w", "kelly": "k", "leverage": "lev"}),
        params,
    )
    out = interpret(rule, ["AAA"], params)(_Feed({"AAA": _bars(prices)}), T0 + timedelta(days=10))
    assert out["AAA"] == pytest.approx(expected)
    # A zero price inside the window, not only the first, leaves the volatility unknown.
    vol_rule = spec.check(
        _rule({"weights": "equal", "side": "long", "window": "w", "target_volatility": "g"}),
        params,
    )
    gap = [*prices[:5], 0.0, *prices[6:]]
    held = interpret(vol_rule, ["AAA"], params)
    assert held(_Feed({"AAA": _bars(gap)}), T0 + timedelta(days=10)) == {}
    # Forecast weights read the gross: one ticker at a forecast above the cap holds the gross.
    rising = _bars([100.0 * 1.01**i for i in range(12)])
    f_rule = spec.check(
        _rule({"weights": "forecast", "side": "long", "window": "w", "gross": "g"}),
        params,
    )
    shares = interpret(f_rule, ["AAA"], params)(_Feed({"AAA": rising}), T0 + timedelta(days=11))
    assert sum(abs(w) for w in shares.values()) == pytest.approx(0.5)
    # size() refuses forecast weights with no score node to scale by.
    with pytest.raises(ValueError, match="^weights: forecast requires score_node and eval_node$"):
        sizing_weights.size({"AAA": 1.0}, None, {"weights": "forecast", "side": "long"})
