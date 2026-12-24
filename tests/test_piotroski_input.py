"""Tests for the ``piotroski`` rule input in spec, expr, own.filed and interpreter (#811)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from open_familyoffice import strategies
from open_familyoffice.data.markets.actions import CLOSE
from open_familyoffice.rules import expr, interpreter, piotroski, piotroski_reads, spec
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker


def _bar(day: str, value: float, known_day: str) -> Bar:
    known = datetime.fromisoformat(f"{known_day}T00:00:00+00:00").timestamp()
    return Bar(f"{day}T00:00:00+00:00", {"value": value, KNOWN: known})


def _registry() -> Registry:
    datasets = {
        "yahoo-finance": Dataset(
            "yahoo-finance", "Y", "", "Y", "", "free", ("daily",), "biased", "none"
        ),
        "sec-xbrl": Dataset("sec-xbrl", "S", "", "S", "", "free", ("quarterly",), "free", "raw"),
    }
    tickers = {
        "HIGH": Ticker(
            "HIGH",
            "High",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "HIGH"), Source("sec-xbrl", "100")),
        ),
        "LOW": Ticker(
            "LOW",
            "Low",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "LOW"), Source("sec-xbrl", "200")),
        ),
        "EXP": Ticker(
            "EXP",
            "Exp",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "EXP"), Source("sec-xbrl", "300")),
        ),
    }
    return Registry(datasets, tickers, {}, {})


def _xbrl_series(cik: str, *, strong: bool, equity: float) -> dict[Source, list[Bar]]:
    if strong:
        fields = {
            "assets": [
                _bar("2022-12-31", 1000.0, "2023-02-15"),
                _bar("2023-12-31", 1000.0, "2024-02-15"),
                _bar("2024-12-31", 1000.0, "2025-02-15"),
            ],
            "net_income": [
                _bar("2023-12-31", 50.0, "2024-02-15"),
                _bar("2024-12-31", 80.0, "2025-02-15"),
            ],
            "operating_cash_flow": [
                _bar("2023-12-31", 60.0, "2024-02-15"),
                _bar("2024-12-31", 100.0, "2025-02-15"),
            ],
            "long_term_debt": [
                _bar("2023-12-31", 300.0, "2024-02-15"),
                _bar("2024-12-31", 200.0, "2025-02-15"),
            ],
            "current_assets": [
                _bar("2023-12-31", 300.0, "2024-02-15"),
                _bar("2024-12-31", 400.0, "2025-02-15"),
            ],
            "current_liabilities": [
                _bar("2023-12-31", 200.0, "2024-02-15"),
                _bar("2024-12-31", 200.0, "2025-02-15"),
            ],
            "shares_outstanding": [
                _bar("2024-01-31", 100.0, "2024-02-15"),
                _bar("2025-01-31", 95.0, "2025-02-15"),
            ],
            "revenue": [
                _bar("2023-12-31", 1000.0, "2024-02-15"),
                _bar("2024-12-31", 1200.0, "2025-02-15"),
            ],
            "cogs": [
                _bar("2023-12-31", 700.0, "2024-02-15"),
                _bar("2024-12-31", 720.0, "2025-02-15"),
            ],
            "equity": [
                _bar("2023-12-31", equity, "2024-02-15"),
                _bar("2024-12-31", equity, "2025-02-15"),
            ],
        }
    else:
        fields = {
            "assets": [
                _bar("2022-12-31", 1000.0, "2023-02-15"),
                _bar("2023-12-31", 1000.0, "2024-02-15"),
                _bar("2024-12-31", 1000.0, "2025-02-15"),
            ],
            "net_income": [
                _bar("2023-12-31", -10.0, "2024-02-15"),
                _bar("2024-12-31", -20.0, "2025-02-15"),
            ],
            "operating_cash_flow": [
                _bar("2023-12-31", -5.0, "2024-02-15"),
                _bar("2024-12-31", -30.0, "2025-02-15"),
            ],
            "long_term_debt": [
                _bar("2023-12-31", 200.0, "2024-02-15"),
                _bar("2024-12-31", 300.0, "2025-02-15"),
            ],
            "current_assets": [
                _bar("2023-12-31", 400.0, "2024-02-15"),
                _bar("2024-12-31", 300.0, "2025-02-15"),
            ],
            "current_liabilities": [
                _bar("2023-12-31", 200.0, "2024-02-15"),
                _bar("2024-12-31", 200.0, "2025-02-15"),
            ],
            "shares_outstanding": [
                _bar("2024-01-31", 100.0, "2024-02-15"),
                _bar("2025-01-31", 110.0, "2025-02-15"),
            ],
            "revenue": [
                _bar("2023-12-31", 1000.0, "2024-02-15"),
                _bar("2024-12-31", 900.0, "2025-02-15"),
            ],
            "cogs": [
                _bar("2023-12-31", 600.0, "2024-02-15"),
                _bar("2024-12-31", 600.0, "2025-02-15"),
            ],
            "equity": [
                _bar("2023-12-31", equity, "2024-02-15"),
                _bar("2024-12-31", equity, "2025-02-15"),
            ],
        }
    return {Source("sec-xbrl", f"{cik}.{fld}"): bars for fld, bars in fields.items()}


def test_spec_validates_piotroski_field_and_quantile():
    rule = expr.compile_rule(
        {
            "score": "piotroski(score)",
            "when": "piotroski(cheap, bm_q) > $zero and piotroski(score) >= $high",
            "sizing": {"weights": "equal", "side": "long"},
        }
    )
    params = {"bm_q": 0.5, "zero": 0, "high": 8}
    assert spec.check(rule, params) == rule

    bad_field = expr.compile_rule(
        {"score": "piotroski(nope)", "sizing": {"weights": "equal", "side": "long"}}
    )
    with pytest.raises(spec.SpecError, match=r"piotroski\.field: one of"):
        spec.check(bad_field, params)

    missing_q = expr.compile_rule(
        {"score": "piotroski(cheap)", "sizing": {"weights": "equal", "side": "long"}}
    )
    with pytest.raises(spec.SpecError, match=r"cheap requires bm_quantile"):
        spec.check(missing_q, params)

    for bad_q in (0.0, 1.0, -0.2, float("nan")):
        with pytest.raises(spec.SpecError, match=r"bm_quantile: bm_q must be in \(0, 1\)"):
            spec.check(rule, {**params, "bm_q": bad_q})


def test_own_filed_includes_all_piotroski_xbrl_fields():
    reg = _registry()
    rule = expr.compile_rule(
        {
            "score": "piotroski(score)",
            "when": "piotroski(cheap, bm_q) > $zero",
            "sizing": {"weights": "equal", "side": "long"},
        }
    )
    strat = Strategy(
        id="p-test",
        name="Piotroski test",
        description="test",
        horizon="quarterly",
        status="prelive",
        tickers=("HIGH",),
        datasets=(),
        parameters={"bm_q": 0.8, "zero": 0},
        rule=rule,
    )
    sources = strategies.filed(reg, strat)
    fields = {s.symbol.split(".", 1)[1] for s in sources if s.dataset == "sec-xbrl"}
    assert fields == set(piotroski.XBRL_FIELDS)


def _make_data(reg: Registry, *, include_low: bool = True) -> strategies.Data:
    series: dict[Source, list[Bar]] = {}
    series.update(_xbrl_series("100", strong=True, equity=2000.0))  # cheap, F=9
    if include_low:
        series.update(_xbrl_series("200", strong=False, equity=2500.0))  # cheap, F=0
    series.update(_xbrl_series("300", strong=True, equity=100.0))  # expensive, F=9
    for ticker, px in (("HIGH", 10.0), ("LOW", 10.0), ("EXP", 10.0)):
        series[Source("yahoo-finance", ticker)] = [
            Bar("2024-02-28T00:00:00+00:00", {CLOSE: px}),
            Bar("2025-02-28T00:00:00+00:00", {CLOSE: px}),
        ]
    return strategies.Data(reg, series)


def test_interpreter_long_only_and_long_short_piotroski_rules():
    reg = _registry()
    data = _make_data(reg, include_low=True)
    now = datetime(2025, 3, 1, tzinfo=UTC)

    # Long-only high (8-9) among cheap stocks holds only HIGH (EXP is expensive, LOW has F=0).
    long_rule = expr.compile_rule(
        {
            "score": "piotroski(score)",
            "when": "piotroski(cheap, bm_q) > $zero and piotroski(score) >= $high",
            "sizing": {"weights": "equal", "side": "long"},
        }
    )
    params = {"bm_q": 0.5, "zero": 0, "high": 8, "low": 1}
    targets_long = interpreter.interpret(long_rule, ("HIGH", "LOW", "EXP"), params)
    assert targets_long(data, now) == {"HIGH": pytest.approx(1.0)}

    # Long-short high (8-9) vs low (0-1) holds +0.5 HIGH and -0.5 LOW.
    ls_rule = expr.compile_rule(
        {
            "score": "difference(piotroski(score) >= $high, piotroski(score) <= $low)",
            "when": (
                "piotroski(cheap, bm_q) > $zero "
                "and (piotroski(score) >= $high or piotroski(score) <= $low)"
            ),
            "sizing": {"weights": "equal", "side": "long_short"},
        }
    )
    targets_ls = interpreter.interpret(ls_rule, ("HIGH", "LOW", "EXP"), params)
    assert targets_ls(data, now) == {"HIGH": pytest.approx(0.5), "LOW": pytest.approx(-0.5)}

    # When no low-score cheap stock exists, long-short sits in cash (never goes unhedged).
    data_one_side = _make_data(reg, include_low=False)
    assert targets_ls(data_one_side, now) == {}


def test_piotroski_read_all_fields_and_missing_now():
    reg = _registry()
    data = _make_data(reg, include_low=True)
    ctx = interpreter.Context(data, ("HIGH", "LOW", "EXP"), {"bm_q": 0.5}, ticker="HIGH", now=None)
    assert piotroski_reads.read(ctx, {"field": "score"}) == [9.0]
    assert piotroski_reads.read(ctx, {"field": "bm"}) == [pytest.approx(2000.0 / 950.0)]
    assert piotroski_reads.read(ctx, {"field": "market_cap"}) == [pytest.approx(950.0)]
    assert piotroski_reads.read(ctx, {"field": "bm_cutoff", "bm_quantile": "bm_q"}) == [
        pytest.approx(2.0)
    ]
    assert piotroski_reads.read(ctx, {"field": "cheap", "bm_quantile": "bm_q"}) == [1.0]
    scored = ctx.arrays[("piotroski_score", "HIGH")]
    assert piotroski_reads.field_value(scored, "bm_cutoff", 1.75) == pytest.approx(1.75)
    assert piotroski_reads.field_value(scored, "cheap", None) is None
    zero_bm = piotroski.Score(
        "Z", scored.period_end, 1, 1, 1, 1, 1, 1, 1, 1, 1, 9, 10.0, 10.0, 100.0, 0.0
    )
    assert piotroski_reads.field_value(zero_bm, "cheap", 0.0) == 0.0

    # Empty data returns empty list for bm_cutoff and score.
    empty = strategies.Data(reg, {Source("yahoo-finance", "HIGH"): []})
    empty_ctx = interpreter.Context(empty, ("HIGH",), {"bm_q": 0.5}, ticker="HIGH", now=None)
    assert piotroski_reads.read(empty_ctx, {"field": "bm_cutoff", "bm_quantile": "bm_q"}) == []
    assert piotroski_reads.read(empty_ctx, {"field": "score"}) == []
