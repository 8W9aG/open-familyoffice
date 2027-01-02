"""Tests for the ``greenwald`` rule input in spec, expr, own.filed and interpreter (#806)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from open_familyoffice import strategies
from open_familyoffice.rules import expr, greenwald, interpreter, spec
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker


def _bar(day: str, value: float, known_day: str = "2025-02-01") -> Bar:
    known = datetime.fromisoformat(f"{known_day}T00:00:00+00:00").timestamp()
    return Bar(f"{day}T00:00:00+00:00", {"value": value, KNOWN: known})


def _registry() -> Registry:
    datasets = {
        "yahoo-finance": Dataset(
            "yahoo-finance", "Yahoo", "", "Yahoo", "", "free", ("daily",), "biased", "none"
        ),
        "sec-xbrl": Dataset(
            "sec-xbrl", "SEC", "", "SEC", "", "free", ("quarterly",), "free", "raw"
        ),
    }
    tickers = {
        "AAA": Ticker(
            "AAA",
            "Alpha",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "AAA"), Source("sec-xbrl", "100")),
        ),
        "BBB": Ticker(
            "BBB",
            "Beta",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "BBB"), Source("sec-xbrl", "200")),
        ),
    }
    return Registry(datasets, tickers, {}, {})


def _xbrl_series(
    cik: str, *, opinc: float, equity: float, include_ncav: bool = True
) -> dict[Source, list[Bar]]:
    days = ["2024-12-31", "2025-12-31"]
    fields: dict[str, list[Bar]] = {
        "operating_income": [_bar(d, opinc) for d in days],
        "pretax_income": [_bar(d, opinc) for d in days],
        "net_income": [_bar(d, opinc * 0.8) for d in days],
        "depreciation": [_bar(d, 10.0) for d in days],
        "capex": [_bar(d, 10.0) for d in days],
        "equity": [_bar(d, equity) for d in days],
        "cash": [_bar(d, 0.0) for d in days],
        "long_term_debt": [_bar(d, 0.0) for d in days],
        "shares_outstanding": [_bar("2025-12-31", 10.0)],
    }
    if include_ncav:
        fields["current_assets"] = [_bar("2025-12-31", 300.0)]
        fields["liabilities"] = [_bar("2025-12-31", 100.0)]
    return {Source("sec-xbrl", f"{cik}.{fld}"): bars for fld, bars in fields.items()}


def test_spec_validates_greenwald_field_and_parameters():
    rule = expr.compile_rule(
        {
            "score": "difference($one, ratio(price, greenwald(floor, cost, yrs)))",
            "when": "greenwald(franchise, cost, yrs) > $zero",
            "sizing": {"weights": "equal", "side": "long"},
        }
    )
    params = {"one": 1, "zero": 0, "cost": 0.08, "yrs": 2}
    assert spec.check(rule, params) == rule

    bad_field = expr.compile_rule(
        {"score": "greenwald(nope, cost, yrs)", "sizing": {"weights": "equal", "side": "long"}}
    )
    with pytest.raises(spec.SpecError, match=r"greenwald\.field: one of"):
        spec.check(bad_field, params)

    for bad_cost in (0.0, -0.1, float("nan")):
        with pytest.raises(
            spec.SpecError, match=r"greenwald\.cost_of_capital: cost must be positive"
        ):
            spec.check(rule, {**params, "cost": bad_cost})

    for bad_yrs in (0, -2, 2.5):
        with pytest.raises(spec.SpecError, match=r"greenwald\.years: yrs must be a whole number"):
            spec.check(rule, {**params, "yrs": bad_yrs})


def test_own_filed_includes_all_greenwald_xbrl_fields():
    reg = _registry()
    rule = expr.compile_rule(
        {
            "score": "greenwald(floor, cost, yrs)",
            "when": "filed(revenue) > $zero",
            "sizing": {"weights": "equal", "side": "long"},
        }
    )
    unit = Strategy(
        id="gw-test",
        name="GW",
        description="",
        horizon="quarterly",
        status="prelive",
        tickers=("AAA",),
        datasets=(),
        parameters={"cost": 0.08, "yrs": 2, "zero": 0},
        rule=rule,
    )
    sources = strategies.filed(reg, unit)
    symbols = {s.symbol for s in sources}
    # The assets date filed(revenue), and the estimate itself doesn't read them (#5136).
    expected = {f"100.{fld}" for fld in (*greenwald.XBRL_FIELDS, "revenue", "assets")}
    assert symbols == expected
    assert len(sources) == len(expected)  # no duplicates

    # Also verify strategies.own.filed includes sec-text when a rule uses text().
    text_rule = expr.compile_rule(
        {"score": "text(jaccard_full)", "sizing": {"weights": "equal", "side": "long"}}
    )
    text_unit = Strategy(
        id="txt-test",
        name="TXT",
        description="",
        horizon="quarterly",
        status="prelive",
        tickers=("AAA",),
        datasets=(),
        parameters={},
        rule=text_rule,
    )
    assert strategies.filed(reg, text_unit) == [Source("sec-text", "100")]


def test_interpreter_evaluates_greenwald_signal_and_handles_missing_fields():
    reg = _registry()
    # AAA: NOPAT = 80, EPV = 80/0.08 = 1000 ($100/sh), book = 400 ($40/sh), floor = $40/sh.
    # At price $25, price/floor = 0.625 <= 0.75 -> held.
    # BBB: NOPAT = 8, EPV = 100 ($10/sh), book = 400 ($40/sh), floor = $10/sh.
    # At price $12, price/floor = 1.20 > 0.75 -> skipped.
    series: dict[Source, list[Bar]] = {
        Source("yahoo-finance", "AAA"): [Bar("2026-03-31T00:00:00+00:00", {"Close": 25.0})],
        Source("yahoo-finance", "BBB"): [Bar("2026-03-31T00:00:00+00:00", {"Close": 12.0})],
        **_xbrl_series("100", opinc=100.0, equity=400.0, include_ncav=True),
        **_xbrl_series("200", opinc=10.0, equity=400.0, include_ncav=False),
    }
    data = strategies.Data(reg, series, now=datetime(2026, 4, 1, tzinfo=UTC))
    params = {"one": 1.0, "zero": 0.0, "cost": 0.08, "yrs": 2, "max_pf": 0.75}
    rule = expr.compile_rule(
        {
            "score": "difference($one, ratio(price, greenwald(floor, cost, yrs)))",
            "when": (
                "greenwald(floor, cost, yrs) > $zero and "
                "ratio(price, greenwald(floor, cost, yrs)) <= $max_pf"
            ),
            "sizing": {"weights": "equal", "side": "long"},
        }
    )
    spec.check(rule, params)
    targets = interpreter.interpret(rule, ("AAA", "BBB"), params)
    assert targets(data, datetime(2026, 4, 1, tzinfo=UTC)) == {"AAA": 1.0}

    # NCAV is missing for BBB (no current_assets), so a rule scoring ncav skips BBB and holds AAA.
    ncav_rule = expr.compile_rule(
        {"score": "greenwald(ncav, cost, yrs)", "sizing": {"weights": "equal", "side": "long"}}
    )
    assert interpreter.interpret(ncav_rule, ("AAA", "BBB"), params)(
        data, datetime(2026, 4, 1, tzinfo=UTC)
    ) == {"AAA": 1.0}

    # Missing all XBRL data yields empty targets without crashing.
    empty = strategies.Data(
        reg,
        {
            Source("yahoo-finance", "AAA"): [Bar("2026-03-31T00:00:00+00:00", {"Close": 25.0})],
            Source("yahoo-finance", "BBB"): [],
        },
        now=datetime(2026, 4, 1, tzinfo=UTC),
    )
    assert targets(empty, datetime(2026, 4, 1, tzinfo=UTC)) == {}
