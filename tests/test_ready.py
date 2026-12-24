"""Tests for trimming pre-signal, pre-listing and warm-up periods (#1353)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import strategies
from open_familyoffice.costs import cash
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation import harness
from open_familyoffice.rules import ready
from open_familyoffice.rules.spec import check
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

START = datetime(2020, 1, 2, 21, 0, tzinfo=UTC)
AT = datetime(2026, 1, 1, tzinfo=UTC)
VENUE = VENUES["ibkr-us-stocks"]


def _line(day: int, values: dict[str, float], *, seen_offset: int = 0) -> dict:
    at = START + timedelta(days=day)
    return {
        "time": at.isoformat(),
        "seen_at": (at + timedelta(days=seen_offset)).isoformat(),
        "values": values,
    }


def _bars(
    days: range,
    start_price: float = 100.0,
    step: float = 1.0,
    *,
    field: str = "Close",
) -> list[dict]:
    return [_line(d, {field: start_price + i * step}) for i, d in enumerate(days)]


def _ticker(name: str, src: Source, market: str = "equities") -> Ticker:
    return Ticker(name, name, market, "NYSE", True, "USD", (src,))


def _registry(
    tickers: dict[str, Ticker],
    datasets: dict[str, Dataset] | None = None,
) -> Registry:
    ds = {
        "yahoo-finance": Dataset(
            "yahoo-finance", "Yahoo", "Yahoo", "https://x", "free", "d", ("daily",), False, False
        ),
        "fred": Dataset("fred", "FRED", "FRED", "https://x", "free", "d", ("daily",), False, False),
        **(datasets or {}),
    }
    return Registry(ds, tickers, {}, {})


def _strategy(
    rule: dict | None,
    tickers: tuple[str, ...] = ("A",),
    datasets: tuple[Source, ...] = (),
    parameters: dict[str, float] | None = None,
    horizon: str = "daily",
) -> Strategy:
    checked_rule = check(rule, parameters or {}, tickers) if rule is not None else None
    return Strategy(
        "s",
        "S",
        "desc",
        horizon,
        "prelive",
        tickers,
        datasets,
        parameters or {},
        rule=checked_rule,
    )


def test_trims_late_starting_signal_and_keeps_legitimate_cash_periods():
    """Pre-signal bills are trimmed, but when==0 after signal starts stays in the run."""
    src_a = Source("yahoo-finance", "A")
    src_sig = Source("fred", "SIG")
    reg = _registry({"A": _ticker("A", src_a)})
    # Rule requires SIG > 10; SIG starts on day 15 with value 5 (cash) and crosses 10 on day 18.
    rule = {
        "score": {"price": {}},
        "when": {
            "gt": {
                "a": {"series": {"dataset": "fred", "symbol": "SIG"}},
                "b": {"value": {"name": "k"}},
            }
        },
        "sizing": {"weights": "equal", "side": "long"},
    }
    strat = _strategy(rule, ("A",), (src_sig,), {"k": 10.0})
    sig_lines = [_line(d, {"value": 5.0 if d < 18 else 15.0}) for d in range(15, 25)]
    recs = {
        src_a: _bars(range(25)),
        src_sig: sig_lines,
        cash.RISK_FREE: [_line(0, {"value": 5.0})],
    }
    ev = harness.evaluate(
        reg, recs, strat, strategies.targets_for(strat), AT, harness.Settings(VENUE)
    )
    # Evaluation starts when SIG becomes evaluable (day 15, return ending day 16).
    # Days 15..17 where when==0 chose cash stay; days 0..14 are trimmed.
    assert ev.start == (START + timedelta(days=16)).isoformat()
    assert len(ev.series) == 9


def test_trims_late_listing_traded_ticker_beside_earlier_signal_ticker():
    """Covers the tlt-cross-asset-momentum pattern: traded ticker lists after signal ticker."""
    src_tlt = Source("yahoo-finance", "TLT")
    src_spy = Source("yahoo-finance", "SPY")
    reg = _registry(
        {
            "TLT": _ticker("TLT", src_tlt, "bonds"),
            "SPY": _ticker("SPY", src_spy),
        }
    )
    rule = {
        "score": {"price": {}},
        "when": {
            "and": {
                "of": [
                    {
                        "gt": {
                            "a": {"return": {"of": {"price": {}}, "window": "lb"}},
                            "b": {"return": {"of": {"ticker": {"id": "SPY"}}, "window": "lb"}},
                        }
                    },
                    {
                        "ge": {
                            "a": {"ratio": {"a": {"price": {}}, "b": {"ticker": {"id": "TLT"}}}},
                            "b": {"value": {"name": "one"}},
                        }
                    },
                ]
            }
        },
        "sizing": {"weights": "equal", "side": "long"},
    }
    strat = _strategy(rule, ("TLT", "SPY"), parameters={"lb": 2, "one": 1.0})
    recs = {
        src_spy: _bars(range(20), start_price=100.0, step=0.5),
        src_tlt: _bars(range(12, 20), start_price=50.0, step=1.0),
        cash.RISK_FREE: [_line(0, {"value": 5.0})],
    }
    ev = harness.evaluate(
        reg, recs, strat, strategies.targets_for(strat), AT, harness.Settings(VENUE)
    )
    # Before day 12 TLT has no bars, so ratio(price, ticker(TLT)) raises Short for both tickers.
    assert ev.start == (START + timedelta(days=13)).isoformat()
    assert len(ev.series) == 7


def test_long_short_needs_two_tradable_ready_tickers_and_vol_window_waits():
    """long_short requires 2 ready tickers; inverse_volatility/target_volatility wait for window."""
    src_a = Source("yahoo-finance", "A")
    src_b = Source("yahoo-finance", "B")
    reg = _registry(
        {
            "A": _ticker("A", src_a),
            "B": _ticker("B", src_b),
        }
    )
    ls_rule = {
        "score": {"price": {}},
        "sizing": {"weights": "equal", "side": "long_short"},
    }
    strat_ls = _strategy(ls_rule, ("A", "B"))
    recs = {src_a: _bars(range(12)), src_b: _bars(range(5, 12))}
    m = harness.market({"A": recs[src_a], "B": recs[src_b]}, AT)
    # Day 5 is the first bar where both A and B have positive closes.
    assert ready.first_ready(m.times, m.closes, reg, strat_ls, recs) == 5

    # Inverse-volatility sizing waits for window + 1 prices (window=3 -> index 3).
    vol_rule = {
        "score": {"price": {}},
        "sizing": {"weights": "inverse_volatility", "side": "long", "window": "w"},
    }
    strat_vol = _strategy(vol_rule, ("A",), parameters={"w": 3})
    m_a = harness.market({"A": recs[src_a]}, AT)
    assert ready.first_ready(m_a.times, m_a.closes, reg, strat_vol, recs) == 3

    # target_volatility also waits for window + 1 prices.
    tv_rule = {
        "score": {"price": {}},
        "sizing": {
            "weights": "equal",
            "side": "long",
            "target_volatility": "tv",
            "window": "w",
        },
    }
    strat_tv = _strategy(tv_rule, ("A",), parameters={"w": 4, "tv": 0.15})
    assert ready.first_ready(m_a.times, m_a.closes, reg, strat_tv, recs) == 4


def test_horizon_alignment_edge_cases_and_non_finite_scores():
    """Covers horizon schedule, coded strategies, never-ready, too-few-periods, and non-finite."""
    src_a = Source("yahoo-finance", "A")
    src_sig = Source("fred", "SIG")
    reg = _registry({"A": _ticker("A", src_a)})
    recs = {src_a: _bars(range(25)), src_sig: [_line(10, {"value": 1.0})]}
    m = harness.market({"A": recs[src_a]}, AT)

    # Coded strategy (rule=None) returns None without trimming.
    coded = _strategy(None, ("A",))
    assert ready.first_ready(m.times, m.closes, reg, coded, recs) is None

    # Already ready at bar 0 returns None (nothing to trim).
    always = _strategy({"score": {"price": {}}, "sizing": {"weights": "equal", "side": "long"}})
    assert ready.first_ready(m.times, m.closes, reg, always, recs) is None

    # Fewer than 3 market times returns None immediately.
    assert ready.first_ready(m.times[:2], m.closes, reg, always, recs) is None

    # Never-ready rule (missing series) returns None so verdict.judge rejects it cleanly.
    never_rule = {
        "score": {"series": {"dataset": "fred", "symbol": "MISSING"}},
        "sizing": {"weights": "equal", "side": "long"},
    }
    never = _strategy(never_rule, ("A",), (Source("fred", "MISSING"),))
    assert ready.first_ready(m.times, m.closes, reg, never, recs) is None

    # Ready too late (< 2 return periods left, that is, idx > len(times) - 3) returns None.
    late_rule = {
        "score": {"return": {"of": {"price": {}}, "window": "w"}},
        "sizing": {"weights": "equal", "side": "long"},
    }
    late = _strategy(late_rule, ("A",), parameters={"w": 23})
    assert ready.first_ready(m.times, m.closes, reg, late, recs) is None

    # Weekly horizon aligns start to the first weekly acting bar where the signal exists.
    weekly_rule = {
        "score": {"series": {"dataset": "fred", "symbol": "SIG"}},
        "sizing": {"weights": "equal", "side": "long"},
    }
    weekly = _strategy(weekly_rule, ("A",), (src_sig,), horizon="weekly")
    idx = ready.first_ready(m.times, m.closes, reg, weekly, recs)
    # Day 10 is Sunday 2020-01-12; first weekly acting bar on/after it is Monday 2020-01-13 (11).
    assert idx == 11

    # Non-positive close or non-finite score (division by zero -> Short, or inf) is skipped.
    bad_closes = {"A": {t: (0.0 if i < 4 else 100.0) for i, t in enumerate(m.times)}}
    assert ready.first_ready(m.times, bad_closes, reg, always, recs) == 4
    inf_recs = {
        src_a: _bars(range(10)),
        src_sig: [_line(d, {"value": float("inf") if d < 3 else 1.0}) for d in range(10)],
    }
    m10 = harness.market({"A": inf_recs[src_a]}, AT)
    daily_sig = _strategy(weekly_rule, ("A",), (src_sig,), horizon="daily")
    assert ready.first_ready(m10.times, m10.closes, reg, daily_sig, inf_recs) == 3

    # Non-basis feed path passes through directly without incremental().
    assert (
        ready.first_ready(m10.times, m10.closes, reg, daily_sig, inf_recs, feed=lambda ls, t, d: [])
        is None
    )


def test_point_in_time_hourly_events_earnings_and_ended_tickers():
    """Verify backfill(hourly), releases, events, earnings_cache, Data.now, and Context.now."""
    src_a = Source("yahoo-finance", "A")
    src_sig = Source("fred", "SIG")
    src_ev = Source("macro-calendar", "fomc.statement")
    src_edgar = Source("sec-edgar", "0001")
    src_xbrl = Source("sec-xbrl", "0001.eps_diluted_q")
    reg = _registry(
        {
            "A": Ticker(
                "A",
                "A",
                "equities",
                "NYSE",
                True,
                "USD",
                (src_a, Source("sec-edgar", "0001"), Source("sec-xbrl", "0001")),
            ),
            "OLD": _ticker("OLD", Source("yahoo-finance", "OLD")),
        },
        {
            "macro-calendar": Dataset(
                "macro-calendar", "Cal", "Cal", "https://x", "free", "d", ("daily",), False, False
            ),
            "sec-edgar": Dataset(
                "sec-edgar", "EDGAR", "SEC", "https://x", "free", "d", ("daily",), False, False
            ),
            "sec-xbrl": Dataset(
                "sec-xbrl", "XBRL", "SEC", "https://x", "free", "d", ("daily",), False, False
            ),
        },
    )

    # Hourly backfill (1h) makes backfilled bars visible after 1h, unlike daily backfill (1d).
    hourly_lines = [
        {
            "time": (START + timedelta(hours=h)).isoformat(),
            "seen_at": AT.isoformat(),
            "values": {"Close": 100.0 + h},
        }
        for h in range(8)
    ]
    m_hr = harness.market({"A": hourly_lines}, AT, {"A": timedelta(hours=1)})
    hr_strat = _strategy(
        {"score": {"price": {}}, "sizing": {"weights": "equal", "side": "long"}},
        ("A",),
        horizon="hourly",
    )
    assert ready.first_ready(m_hr.times, m_hr.closes, reg, hr_strat, {src_a: hourly_lines}) == 1

    # releases() enforces point-in-time visibility on lagged aligned series.
    aligned_rule = {
        "score": {
            "lag": {
                "of": {
                    "ratio": {
                        "a": {"price": {}},
                        "b": {"series": {"dataset": "fred", "symbol": "SIG"}},
                    }
                },
                "bars": "b",
            }
        },
        "sizing": {"weights": "equal", "side": "long"},
    }
    aligned_strat = _strategy(aligned_rule, ("A",), (src_sig,), {"b": 1})
    recs_rel = {
        src_a: _bars(range(12)),
        src_sig: [_line(0, {"value": 2.0}, seen_offset=5)],
    }
    m_rel = harness.market({"A": recs_rel[src_a]}, AT)
    # Bar 0 of SIG became public on day 5; lag(1) checks bar 4 on day 5 (not yet public) -> day 6.
    assert ready.first_ready(m_rel.times, m_rel.closes, reg, aligned_strat, recs_rel) == 6

    # Context.now governs before() when bar timestamp is earlier than now.
    ev_rule = {
        "score": {"price": {}},
        "when": {
            "before": {
                "dataset": "macro-calendar",
                "symbol": "fomc.statement",
                "hours": "h",
                "field": "scheduled",
            }
        },
        "sizing": {"weights": "equal", "side": "long"},
    }
    ev_strat = _strategy(ev_rule, ("A",), (src_ev,), {"h": 24})
    events_called = []

    def fake_events(lines, now, delay):
        events_called.append(now)
        return []

    ready.first_ready(
        m_rel.times[:5],
        m_rel.closes,
        reg,
        ev_strat,
        {src_a: recs_rel[src_a], src_ev: [_line(2, {"scheduled": START.isoformat()})]},
        feed=lambda ls, t, d: [],
        events=fake_events,
    )
    assert events_called
    # Direct evaluable() check: before() requires ctx.now when price bars are empty.
    from open_familyoffice.store.store import Bar

    class _OnlyEvents:
        series = {
            src_ev: [
                Bar(START.isoformat(), {"scheduled": (START + timedelta(hours=2)).isoformat()})
            ]
        }

        def ticker(self, _t):
            return []

    ev_only_rule = {
        "score": {
            "before": {
                "dataset": "macro-calendar",
                "symbol": "fomc.statement",
                "hours": "h",
                "field": "scheduled",
            }
        },
        "sizing": {"weights": "equal", "side": "long"},
    }
    assert ready.evaluable(
        ev_only_rule,
        ("A",),
        {"h": 24},
        _OnlyEvents(),
        START,
        {"A": {START: 100.0}},
        {},
        {},
    )

    # earnings_cache is passed as a dict to Data (earnings() calls .get() on it).
    earn_rule = {
        "score": {"earnings": {"field": "sue"}},
        "sizing": {"weights": "equal", "side": "long"},
    }
    earn_strat = _strategy(earn_rule, ("A",))
    earn_recs = {
        src_a: _bars(range(10)),
        src_edgar: [_line(1, {"value": 1.0})],
        src_xbrl: [_line(1, {"value": 2.0})],
    }
    m_earn = harness.market({"A": earn_recs[src_a]}, AT)
    assert ready.first_ready(m_earn.times, m_earn.closes, reg, earn_strat, earn_recs) is None

    # Data.now filters out tickers whose last bar ended > 31 days earlier (#1393).
    old_src = Source("yahoo-finance", "OLD")
    recs_ended = {
        old_src: [_line(0, {"Close": 50.0}), _line(1, {"Close": 51.0})],
        src_a: [_line(50 + d, {"Close": 100.0 + d}) for d in range(6)],
        src_sig: [_line(50 + d, {"value": 1.0}) for d in range(6)],
    }
    # At day 50+, OLD is carried forward in m.closes but ended > 31 days ago; only A is live.
    m_end = harness.market({"OLD": recs_ended[old_src], "A": recs_ended[src_a]}, AT)
    ls_end = _strategy(
        {
            "score": {"price": {}},
            "when": {
                "gt": {
                    "a": {"series": {"dataset": "fred", "symbol": "SIG"}},
                    "b": {"value": {"name": "z"}},
                }
            },
            "sizing": {"weights": "equal", "side": "long_short"},
        },
        ("OLD", "A"),
        (src_sig,),
        {"z": 0.0},
    )
    # With Data.now set, OLD ended > 31 days ago so Data.ticker("OLD") returns [] -> None.
    closes_end = {"OLD": {t: 50.0 for t in m_end.times}, "A": m_end.closes["A"]}
    assert ready.first_ready(m_end.times, closes_end, reg, ls_end, recs_ended) is None
