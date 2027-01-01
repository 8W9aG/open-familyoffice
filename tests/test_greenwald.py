"""Tests for Greenwald's EPV against asset value screen and CLI command (#806)."""

# Reads data: registry/corrections/equity-totals.json

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
from click.testing import CliRunner

from open_familyoffice.cli import main
from open_familyoffice.rules import greenwald
from open_familyoffice.storage.symbol_windows import clip
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Dataset, Registry, Source, Ticker
from tests.test_share_counts import millions

AT = datetime(2026, 6, 1, tzinfo=UTC)


def _bar(day: str, value: float, known_day: str | None = None) -> Bar:
    vals: dict[str, float] = {"value": value}
    if known_day is not None:
        vals[KNOWN] = datetime.fromisoformat(f"{known_day}T00:00:00+00:00").timestamp()
    return Bar(f"{day}T00:00:00+00:00", vals)


def _sample_bars(
    *,
    years: int = 5,
    opinc: float = 100.0,
    pretax: float = 100.0,
    net: float = 80.0,
    dep: float = 15.0,
    capex: float = 10.0,
    equity: float = 400.0,
    cash: float = 50.0,
    st_inv: float = 10.0,
    lt_debt: float = 100.0,
    st_debt: float = 20.0,
    pref: float = 5.0,
    minor: float = 3.0,
    ca: float = 200.0,
    liab: float = 150.0,
    shares: float = 10.0,
) -> dict[str, list[Bar]]:
    days = [f"{2021 + i}-12-31" for i in range(years)]
    return {
        "operating_income": [_bar(d, opinc) for d in days],
        "pretax_income": [_bar(d, pretax) for d in days],
        "net_income": [_bar(d, net) for d in days],
        "depreciation": [_bar(d, dep) for d in days],
        "capex": [_bar(d, capex) for d in days],
        "equity": [_bar(d, equity) for d in days],
        "cash": [_bar(d, cash) for d in days],
        "short_term_investments": [_bar(d, st_inv) for d in days],
        "long_term_debt": [_bar(d, lt_debt) for d in days],
        "short_term_debt": [_bar(d, st_debt) for d in days],
        "preferred_stock": [_bar(d, pref) for d in days],
        "minority_interest": [_bar(d, minor) for d in days],
        "current_assets": [_bar(d, ca) for d in days],
        "liabilities": [_bar(d, liab) for d in days],
        "shares_outstanding": [_bar(days[-1], shares)],
    }


def test_tax_rate_bounds_and_fallbacks():
    assert greenwald.tax_rate(100.0, 75.0) == pytest.approx(0.25)
    assert greenwald.tax_rate(100.0, 120.0) == 0.0  # tax benefit clamps to 0
    assert greenwald.tax_rate(100.0, 20.0) == greenwald.MAX_TAX_RATE  # spike clamps to 50%
    assert greenwald.tax_rate(0.0, -5.0) == greenwald.DEFAULT_TAX_RATE
    assert greenwald.tax_rate(-10.0, -8.0) == greenwald.DEFAULT_TAX_RATE
    assert greenwald.tax_rate(None, 50.0) == greenwald.DEFAULT_TAX_RATE
    assert greenwald.tax_rate(100.0, None) == greenwald.DEFAULT_TAX_RATE


def test_classify_cases_boundaries_and_errors():
    assert greenwald.classify(84.9, 100.0, near=0.15) == "below"
    assert greenwald.classify(85.0, 100.0, near=0.15) == "near"
    assert greenwald.classify(115.0, 100.0, near=0.15) == "near"
    assert greenwald.classify(115.1, 100.0, near=0.15) == "above"
    assert greenwald.classify(100.0, 100.0, near=0.0) == "near"
    assert greenwald.classify(99.9, 100.0, near=0.0) == "below"
    assert greenwald.classify(10.0, 0.0) == "above"
    assert greenwald.classify(0.0, 0.0) == "below"
    assert greenwald.classify(5.0, -20.0) == "above"
    assert greenwald.classify(-5.0, -20.0) == "below"
    for bad in (-0.01, 1.0, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="near band must be in"):
            greenwald.classify(100.0, 100.0, near=bad)


def test_evaluate_exact_math_epv_asset_value_and_franchise():
    bars = _sample_bars()
    val = greenwald.evaluate(bars, cost_of_capital=0.08, years=5, ticker="AAA", price=30.0)
    assert val is not None
    # NOPAT = 80, adj = 85, EPV_ops = 1062.5, bridge = -68 -> EPV_eq = 994.5 ($99.45/sh).
    assert val.shares == pytest.approx(10.0)
    assert val.epv_per_share == pytest.approx(99.45)
    assert val.book_per_share == pytest.approx(40.0)
    # NCAV = 200 - 150 - 5 = 45 -> 4.5 / share.
    assert val.ncav_per_share == pytest.approx(4.5)
    assert val.floor_per_share == pytest.approx(40.0)
    assert val.epv_to_book == pytest.approx(994.5 / 400.0)
    assert val.case == "above"
    # Invested capital = 400 + 120 + 8 - 60 = 468 -> ROC = 80 / 468 = 17.09% > 8% all 5 years.
    assert len(val.rocs) == 5
    assert all(r == pytest.approx(80.0 / 468.0) for r in val.rocs)
    assert val.franchise is True
    assert val.price_to_floor == pytest.approx(30.0 / 40.0)
    # Default arguments: 5-year window, 8% cost of capital, empty ticker.
    default_val = greenwald.evaluate(_sample_bars(years=5, shares=1.0))
    assert default_val is not None
    assert default_val.ticker == ""
    assert default_val.shares == pytest.approx(1.0)
    assert default_val.book_per_share == pytest.approx(400.0)


def test_a_stale_asset_counts_for_nothing_and_a_stale_debt_still_counts():  # #5132
    now = greenwald.evaluate(_sample_bars())
    old = [_bar("2023-12-31", 1000.0)]  # two years before the newest filing
    # The bridge loses the 10 of investments, but it takes the old debt of 1,000 for the 100.
    invested = greenwald.evaluate(_sample_bars() | {"short_term_investments": old})
    owed = greenwald.evaluate(_sample_bars() | {"long_term_debt": old})
    assert invested.epv_per_share == pytest.approx(now.epv_per_share - 1.0)
    assert owed.epv_per_share == pytest.approx(now.epv_per_share - 90.0)
    # The return on capital still reads the old balance, for its own year.
    assert len(invested.rocs) == 4  # 2023 has more investments than capital, so no return
    # A stale liability gives no net current assets, and stale equity gives no valuation.
    assert greenwald.evaluate(_sample_bars() | {"liabilities": old}).ncav_per_share is None
    assert greenwald.evaluate(_sample_bars() | {"equity": old}) is None
    never = {field: bars for field, bars in _sample_bars().items() if field != "equity"}
    assert greenwald.evaluate(never) is None


@pytest.mark.parametrize("field", greenwald.EARNINGS_FIELDS)
def test_a_company_whose_earnings_stop_years_ago_has_no_valuation(field):  # #5132
    bars = _sample_bars(years=7)
    assert greenwald.evaluate(bars) is not None
    assert greenwald.evaluate(bars | {field: bars[field][:-1]}) is not None  # one year late
    assert greenwald.evaluate(bars | {field: bars[field][:-2]}) is None


def test_evaluate_below_case_optional_fields_and_diluted_shares_fallback():
    bars = {
        "operating_income": [_bar("2024-12-31", 10.0), _bar("2025-12-31", 20.0)],
        "depreciation": [_bar("2024-12-31", 5.0), _bar("2025-12-31", 5.0)],
        "capex": [_bar("2024-12-31", 10.0), _bar("2025-12-31", 10.0)],
        "equity": [_bar("2024-12-31", 500.0), _bar("2025-12-31", 500.0)],
        "shares_outstanding": [_bar("2025-12-31", 0.0)],  # non-positive falls back to diluted
        "shares_diluted": [_bar("2025-12-31", 20.0)],
    }
    val = greenwald.evaluate(bars, cost_of_capital=0.08, years=2, price=5.0)
    assert val is not None
    # Default tax 25%: year1 adj = 2.5, year2 adj = 10 -> mean = 6.25 -> EPV = 78.125 ($3.90625/sh).
    assert val.epv_per_share == pytest.approx(78.125 / 20.0)
    assert val.ncav_per_share is None
    assert val.case == "below"
    assert val.floor_per_share == pytest.approx(78.125 / 20.0)
    assert val.price_to_floor == pytest.approx(5.0 / (78.125 / 20.0))
    # ROCs are 7.5/500=1.5% and 15/500=3.0%, both <= 8% -> not a franchise.
    assert val.rocs == pytest.approx((0.015, 0.03))
    assert val.franchise is False


def test_evaluate_balance_date_tolerance_and_franchise_boundary():
    # Balance dated 5 days before annual flow still matches; 15 days away does not.
    bars = _sample_bars(years=2, opinc=100.0, pretax=100.0, net=75.0, dep=0.0, capex=0.0)
    bars["equity"] = [_bar("2021-12-26", 500.0), _bar("2022-12-31", 500.0)]
    bars["cash"] = [_bar("2021-12-28", 100.0), _bar("2022-12-28", 100.0)]
    bars["long_term_debt"] = []
    bars["short_term_debt"] = []
    bars["preferred_stock"] = []
    bars["minority_interest"] = []
    bars["short_term_investments"] = []
    val = greenwald.evaluate(bars, cost_of_capital=0.10, years=2)
    assert val is not None
    # Invested = 500 - 100 = 400; NOPAT = 75 -> ROC = 18.75% > 10%.
    assert val.rocs == pytest.approx((0.1875, 0.1875))
    assert val.franchise is True

    # Boundary: ROC == cost_of_capital is NOT strictly above, so franchise is False.
    val_eq = greenwald.evaluate(bars, cost_of_capital=0.1875, years=2)
    assert val_eq is not None and val_eq.franchise is False

    # Balance dated 11 days away fails to match, leaving len(rocs) < years -> franchise False.
    bars["equity"] = [_bar("2021-12-20", 500.0), _bar("2022-12-31", 500.0)]
    val_far = greenwald.evaluate(bars, cost_of_capital=0.10, years=2)
    assert val_far is not None
    assert len(val_far.rocs) == 1
    assert val_far.franchise is False


def test_evaluate_nonpositive_invested_capital_and_book_and_missing_inputs():
    # Negative book equity: epv_to_book is None, floor_per_share <= 0 -> price_to_floor is None.
    bars = _sample_bars(
        years=1, equity=-100.0, cash=50.0, lt_debt=0.0, st_debt=0.0, pref=0.0, minor=0.0, st_inv=0.0
    )
    val = greenwald.evaluate(bars, cost_of_capital=0.08, years=1, price=10.0)
    assert val is not None
    assert val.epv_to_book is None
    assert val.case == "above"
    assert val.rocs == ()
    assert val.franchise is False
    assert val.price_to_floor is None

    # Fewer years than requested -> None.
    assert greenwald.evaluate(_sample_bars(years=2), cost_of_capital=0.08, years=3) is None
    # Missing equity or shares -> None.
    no_eq = _sample_bars(years=1)
    no_eq["equity"] = [Bar("2021-12-31T00:00:00+00:00", {})]  # bar without "value"
    assert greenwald.evaluate(no_eq, cost_of_capital=0.08, years=1) is None
    no_sh = _sample_bars(years=1)
    no_sh["shares_outstanding"] = []
    assert greenwald.evaluate(no_sh, cost_of_capital=0.08, years=1) is None


def test_evaluate_rejects_bad_parameters():
    bars = _sample_bars(years=1)
    for bad_cost in (0.0, -0.05, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="cost_of_capital must be positive"):
            greenwald.evaluate(bars, cost_of_capital=bad_cost, years=1)
    with pytest.raises(ValueError, match="years must be at least 1"):
        greenwald.evaluate(bars, cost_of_capital=0.08, years=0)
    with pytest.raises(ValueError, match="near band must be in"):
        greenwald.evaluate({}, cost_of_capital=0.08, years=1, near=1.5)


def test_field_value_all_fields_and_unknown():
    val = greenwald.evaluate(_sample_bars(years=2), cost_of_capital=0.08, years=2)
    assert val is not None
    assert greenwald.field_value(val, "epv") == val.epv_per_share
    assert greenwald.field_value(val, "book") == val.book_per_share
    assert greenwald.field_value(val, "ncav") == val.ncav_per_share
    assert greenwald.field_value(val, "floor") == val.floor_per_share
    assert greenwald.field_value(val, "epv_to_book") == val.epv_to_book
    assert greenwald.field_value(val, "franchise") == 1.0
    msg = "unknown greenwald field 'bogus': one of epv, book, ncav, floor, epv_to_book, franchise"
    with pytest.raises(ValueError, match=msg):
        greenwald.field_value(val, "bogus")


def test_match_balance_prefers_earlier_on_tie():
    balances = {
        datetime(2024, 12, 29, tzinfo=UTC).date(): 100.0,
        datetime(2025, 1, 2, tzinfo=UTC).date(): 200.0,
    }
    target = datetime(2024, 12, 31, tzinfo=UTC).date()
    assert greenwald._match_balance(balances, target) == 100.0


def _mini_registry() -> Registry:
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
        "NOXBRL": Ticker(
            "NOXBRL",
            "No XBRL",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "N"),),
        ),
        "BANK": Ticker(
            "BANK",
            "Bank",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "BANK"), Source("sec-xbrl", "200")),
        ),
        "THIN": Ticker(
            "THIN",
            "Thin",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "THIN"), Source("sec-xbrl", "300")),
        ),
    }
    return Registry(datasets, tickers, {}, {})


def _populate_store(root: Path) -> None:
    store = Store(root)
    seen = datetime(2026, 2, 1, tzinfo=UTC)
    for fld, bars in _sample_bars(years=2).items():
        store.record(Source("sec-xbrl", f"100.{fld}"), millions(bars), seen)
    # BANK has no current_assets / liabilities -> NCAV is None.
    bank_bars = _sample_bars(years=2, opinc=10.0, pretax=10.0, net=8.0, dep=0.0, capex=0.0)
    del bank_bars["current_assets"]
    del bank_bars["liabilities"]
    for fld, bars in bank_bars.items():
        store.record(Source("sec-xbrl", f"200.{fld}"), millions(bars), seen)
    store.record(
        Source("yahoo-finance", "AAA"),
        [Bar("2026-05-29T00:00:00+00:00", {"Close": 30.0})],
        seen,
    )


def test_screen_and_format_report(tmp_path):
    _populate_store(tmp_path)
    reg = _mini_registry()
    rows = greenwald.screen(
        Store(tmp_path),
        reg,
        ["AAA", "BANK", "NOXBRL", "THIN", "UNKNOWN"],
        AT,
        cost_of_capital=0.08,
        years=2,
    )
    assert [r.ticker for r in rows] == ["AAA", "BANK"]
    assert rows[0].price == 30.0 and rows[0].case == "above"
    assert rows[1].price is None and rows[1].ncav_per_share is None and rows[1].case == "below"

    report = greenwald.format_report(rows, cost_of_capital=0.08, years=2, near=0.15)
    assert "Greenwald EPV screen: 2 stocks (R=8%, 2y window, near ±15%)." in report
    assert "Cases: below=1, near=0, above=1; franchise (2y ROC > R)=1." in report
    assert greenwald.NOTE in report
    assert (
        "| Ticker | Price | Book/sh | NCAV/sh | EPV/sh | EPV/Book | Case | Franchise | P/Floor |"
        in report
    )
    assert "| AAA | 30.00 | 40.00 | 4.50 | 99.45 | 2.49x | above | yes | 0.75x |" in report
    assert "| BANK | - | 40.00 | - | 3.20 | 0.08x | below | no | - |" in report


def test_cli_greenwald_command(tmp_path, monkeypatch):
    _populate_store(tmp_path)
    monkeypatch.setattr("open_familyoffice.units.load", _mini_registry)
    runner = CliRunner()
    res = runner.invoke(
        main,
        ["greenwald", "--store", str(tmp_path), "--years", "2", "--as-of", "2026-06-01T00:00:00Z"],
    )
    assert res.exit_code == 0, res.output
    assert "Greenwald EPV screen: 2 stocks" in res.output
    assert "| AAA |" in res.output and "| BANK |" in res.output

    # Filtering to one ticker works and default as-of (now) works.
    one = runner.invoke(main, ["greenwald", "--store", str(tmp_path), "--years", "2", "AAA"])
    assert one.exit_code == 0 and "| AAA |" in one.output and "| BANK |" not in one.output

    # Bad --as-of values produce helpful Click errors.
    bad_iso = runner.invoke(main, ["greenwald", "--store", str(tmp_path), "--as-of", "not-a-date"])
    assert bad_iso.exit_code != 0 and "not an ISO 8601 time" in bad_iso.output
    no_tz = runner.invoke(main, ["greenwald", "--store", str(tmp_path), "--as-of", "2026-06-01"])
    assert no_tz.exit_code != 0 and "time zone" in no_tz.output


def test_a_ticker_with_a_cik_for_each_window_screens_as_if_it_had_one(tmp_path):
    # A company that a new holding company took over files under two CIKs (#2531).
    _populate_store(tmp_path)
    store, reg = Store(tmp_path), _mini_registry()
    old, new = "100@..2022-06-30", "900@2022-07-01.."
    seen = datetime(2026, 2, 1, tzinfo=UTC)
    sample = _sample_bars(years=2)
    income = sample["operating_income"]
    assert clip(income, old) and clip(income, new)  # a year in each part
    for fld, bars in sample.items():
        store.record(Source("sec-xbrl", f"{old}.{fld}"), millions(clip(bars, old)), seen)
        store.record(Source("sec-xbrl", f"{new}.{fld}"), millions(clip(bars, new)), seen)
    aaa = reg.tickers["AAA"]
    reg.tickers["TWO"] = replace(aaa, id="TWO", sources=(
        aaa.sources[0], Source("sec-xbrl", new), Source("sec-xbrl", old)))  # fmt: skip
    rows = greenwald.screen(store, reg, ["AAA", "TWO"], AT, cost_of_capital=0.08, years=2)
    assert [r.ticker for r in rows] == ["AAA", "TWO"]
    assert replace(rows[1], ticker="AAA") == rows[0]
