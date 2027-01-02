"""Tests for Piotroski's point-in-time F-score screen and CLI (#811)."""

# Reads data: registry/corrections/equity-totals.json

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, date, datetime

import pytest
from click.testing import CliRunner

from open_familyoffice.commands.piotroski import command as piotroski_command
from open_familyoffice.data.markets.actions import CLOSE, SPLIT
from open_familyoffice.rules import piotroski, piotroski_reads, piotroski_report
from open_familyoffice.storage.symbol_windows import clip
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Dataset, Registry, Source, Ticker
from tests.test_share_counts import millions


def _bar(day: str, value: float, known_day: str | None = None) -> Bar:
    kd = known_day or f"{int(day[:4]) + 1}-02-15"
    known = datetime.fromisoformat(f"{kd}T00:00:00+00:00").timestamp()
    return Bar(f"{day}T00:00:00+00:00", {"value": value, KNOWN: known})


def _price(day: str, close: float, split: float = 0.0) -> Bar:
    vals: dict[str, float] = {CLOSE: close}
    if split:
        vals[SPLIT] = split
    return Bar(f"{day}T00:00:00+00:00", vals)


def _perfect_fields() -> dict[str, list[Bar]]:
    """Three-year XBRL fixture where all nine Piotroski signals equal 1."""
    return {
        "assets": [
            _bar("2022-12-31", 1000.0),
            _bar("2023-12-31", 1000.0),
            _bar("2024-12-31", 1000.0),
        ],
        "net_income": [_bar("2023-12-31", 50.0), _bar("2024-12-31", 80.0)],
        "operating_cash_flow": [_bar("2023-12-31", 60.0), _bar("2024-12-31", 100.0)],
        "long_term_debt": [_bar("2023-12-31", 300.0), _bar("2024-12-31", 200.0)],
        "current_assets": [_bar("2023-12-31", 300.0), _bar("2024-12-31", 400.0)],
        "current_liabilities": [_bar("2023-12-31", 200.0), _bar("2024-12-31", 200.0)],
        "shares_outstanding": [
            _bar("2024-01-31", 100.0, "2024-02-15"),
            _bar("2025-01-31", 95.0, "2025-02-15"),
        ],
        "revenue": [_bar("2023-12-31", 1000.0), _bar("2024-12-31", 1200.0)],
        "cogs": [_bar("2023-12-31", 700.0), _bar("2024-12-31", 720.0)],
        "equity": [_bar("2023-12-31", 500.0), _bar("2024-12-31", 600.0)],
    }


def _zero_fields() -> dict[str, list[Bar]]:
    """Three-year XBRL fixture where all nine Piotroski signals equal 0."""
    return {
        "assets": [
            _bar("2022-12-31", 1000.0),
            _bar("2023-12-31", 1000.0),
            _bar("2024-12-31", 1000.0),
        ],
        "net_income": [_bar("2023-12-31", -10.0), _bar("2024-12-31", -20.0)],
        "operating_cash_flow": [_bar("2023-12-31", -5.0), _bar("2024-12-31", -30.0)],
        "long_term_debt": [_bar("2023-12-31", 200.0), _bar("2024-12-31", 300.0)],
        "current_assets": [_bar("2023-12-31", 400.0), _bar("2024-12-31", 300.0)],
        "current_liabilities": [_bar("2023-12-31", 200.0), _bar("2024-12-31", 200.0)],
        "shares_outstanding": [
            _bar("2024-01-31", 100.0, "2024-02-15"),
            _bar("2025-01-31", 110.0, "2025-02-15"),
        ],
        "revenue": [_bar("2023-12-31", 1000.0), _bar("2024-12-31", 900.0)],
        "cogs": [_bar("2023-12-31", 600.0), _bar("2024-12-31", 600.0)],
        "equity": [_bar("2023-12-31", 400.0), _bar("2024-12-31", 350.0)],
    }


def test_evaluate_all_nine_signals_high_and_low():
    high = piotroski.evaluate(_perfect_fields(), ticker="WIN", price=10.0)
    assert high is not None
    assert high.period_end == date(2024, 12, 31)
    assert (
        high.roa,
        high.cfo,
        high.delta_roa,
        high.accrual,
        high.delta_lever,
        high.delta_liquid,
        high.eq_offer,
        high.delta_margin,
        high.delta_turn,
    ) == (1, 1, 1, 1, 1, 1, 1, 1, 1)
    assert high.score == 9
    assert high.shares == pytest.approx(95.0)
    assert high.market_cap == pytest.approx(950.0)
    assert high.book_to_market == pytest.approx(600.0 / 950.0)

    low = piotroski.evaluate(_zero_fields(), ticker="LOS", price=10.0)
    assert low is not None
    assert (
        low.roa,
        low.cfo,
        low.delta_roa,
        low.accrual,
        low.delta_lever,
        low.delta_liquid,
        low.eq_offer,
        low.delta_margin,
        low.delta_turn,
    ) == (0, 0, 0, 0, 0, 0, 0, 0, 0)
    assert low.score == 0


def test_evaluate_boundary_ties_and_individual_signal_flips():
    # Equal year-over-year values: only eq_offer awards 1 on equality (shares unchanged).
    fields = _perfect_fields()
    fields["net_income"] = [_bar("2023-12-31", 0.0), _bar("2024-12-31", 0.0)]
    fields["operating_cash_flow"] = [_bar("2023-12-31", 0.0), _bar("2024-12-31", 0.0)]
    fields["long_term_debt"] = [_bar("2023-12-31", 200.0), _bar("2024-12-31", 200.0)]
    fields["current_assets"] = [_bar("2023-12-31", 300.0), _bar("2024-12-31", 300.0)]
    fields["shares_outstanding"] = [_bar("2024-01-31", 100.0), _bar("2025-01-31", 100.0)]
    fields["revenue"] = [_bar("2023-12-31", 1000.0), _bar("2024-12-31", 1000.0)]
    fields["cogs"] = [_bar("2023-12-31", 600.0), _bar("2024-12-31", 600.0)]
    res = piotroski.evaluate(fields, price=5.0)
    assert res is not None
    assert res.eq_offer == 1
    assert res.score == 1


def test_evaluate_balance_match_within_tolerance_and_split_adjusted_eq_offer():
    fields = _perfect_fields()
    # Balance date off by 3 days from flow period end still matches.
    fields["long_term_debt"] = [_bar("2023-12-28", 300.0), _bar("2024-12-29", 200.0)]
    # A 2-for-1 split in mid-2024 doubles the filed count from 100 to 200. Data.filed puts the
    # 2024 count on the closes' basis, 200, so no equity was issued (#2311).
    fields["shares_outstanding"] = [
        _bar("2024-01-31", 200.0, "2024-02-15"),
        _bar("2025-01-31", 200.0, "2025-02-15"),
    ]
    prices = [
        _price("2024-01-15", 20.0),
        _price("2024-06-10", 10.0, split=2.0),
        _price("2025-02-20", 12.0),
    ]
    res = piotroski.evaluate(fields, price_bars=prices)
    assert res is not None
    assert res.eq_offer == 1
    assert res.price == pytest.approx(12.0)

    # The split bar no longer changes the counts: 201 > 200 is an issuance (eq_offer = 0).
    fields["shares_outstanding"][1] = _bar("2025-01-31", 201.0, "2025-02-15")
    res_issued = piotroski.evaluate(fields, price_bars=prices)
    assert res_issued is not None
    assert res_issued.eq_offer == 0


def test_evaluate_falls_back_to_shares_diluted_and_handles_missing_or_bad_inputs():
    fields = _perfect_fields()
    del fields["shares_outstanding"]
    fields["shares_diluted"] = [_bar("2023-12-31", 100.0), _bar("2024-12-31", 98.0)]
    res = piotroski.evaluate(fields, price=10.0)
    assert res is not None
    assert res.eq_offer == 1
    assert res.shares == pytest.approx(98.0)

    # Missing required fields (key absent) return None.
    for key in (
        "net_income",
        "assets",
        "operating_cash_flow",
        "long_term_debt",
        "current_assets",
        "current_liabilities",
        "revenue",
        "cogs",
    ):
        broken = _perfect_fields()
        del broken[key]
        assert piotroski.evaluate(broken) is None

    # Missing current-year assets (a_t is None while a_1, a_2 exist) returns None.
    no_curr_assets = _perfect_fields()
    no_curr_assets["assets"] = no_curr_assets["assets"][:2]
    assert piotroski.evaluate(no_curr_assets) is None

    # Small positive assets and current liabilities (<= 1.0) are still scored.
    small = _perfect_fields()
    small["assets"] = [_bar("2022-12-31", 0.4), _bar("2023-12-31", 0.4), _bar("2024-12-31", 0.4)]
    small["current_liabilities"] = [_bar("2023-12-31", 0.5), _bar("2024-12-31", 0.5)]
    assert piotroski.evaluate(small, price=1.0) is not None

    # Only two asset dates (missing d_{t-2}) returns None.
    two_assets = _perfect_fields()
    two_assets["assets"] = two_assets["assets"][1:]
    assert piotroski.evaluate(two_assets) is None

    # Non-positive opening assets, avg assets, current liabilities, or revenue return None.
    bad_assets = _perfect_fields()
    bad_assets["assets"] = [
        _bar("2022-12-31", 0.0),
        _bar("2023-12-31", 1000.0),
        _bar("2024-12-31", 1000.0),
    ]
    assert piotroski.evaluate(bad_assets) is None

    bad_avg = _perfect_fields()
    bad_avg["assets"] = [
        _bar("2022-12-31", 100.0),
        _bar("2023-12-31", 100.0),
        _bar("2024-12-31", -200.0),
    ]
    assert piotroski.evaluate(bad_avg) is None

    bad_cl = _perfect_fields()
    bad_cl["current_liabilities"] = [_bar("2023-12-31", 0.0), _bar("2024-12-31", 100.0)]
    assert piotroski.evaluate(bad_cl) is None

    bad_rev = _perfect_fields()
    bad_rev["revenue"] = [_bar("2023-12-31", 0.0), _bar("2024-12-31", 1000.0)]
    assert piotroski.evaluate(bad_rev) is None
    bad_rev_curr = _perfect_fields()
    bad_rev_curr["revenue"] = [_bar("2023-12-31", 1000.0), _bar("2024-12-31", 0.0)]
    assert piotroski.evaluate(bad_rev_curr) is None

    # Non-consecutive years (2-year gap) returns None.
    gapped = _perfect_fields()
    gapped["net_income"] = [_bar("2021-12-31", 50.0), _bar("2024-12-31", 80.0)]
    assert piotroski.evaluate(gapped) is None

    # Shares separated by too short a gap (for example, 90 days) returns None.
    short_sh = _perfect_fields()
    short_sh["shares_outstanding"] = [_bar("2024-10-31", 100.0), _bar("2025-01-31", 95.0)]
    assert piotroski.evaluate(short_sh) is None

    # Missing equity or price leaves market_cap / book_to_market as None without dropping score.
    no_eq = _perfect_fields()
    no_eq["equity"] = [Bar("2024-12-31T00:00:00+00:00", {})]
    res_no_eq = piotroski.evaluate(
        no_eq,
        price_bars=[_price("2024-01-01", 10.0, split=3.0), Bar("2025-02-01T00:00:00+00:00", {})],
    )
    assert res_no_eq is not None
    assert res_no_eq.price == pytest.approx(10.0)
    assert res_no_eq.eq_offer == 1  # split before prev_day does not affect eq_offer
    assert res_no_eq.book_to_market is None
    assert piotroski._latest_shares({"shares_outstanding": [], "shares_diluted": []}) is None


def test_book_to_market_as_of_takes_the_newest_bars_and_the_close_of_the_cutoff():
    cutoff = datetime(2024, 3, 1, tzinfo=UTC)
    equity = [
        _bar("2022-12-31", 123.0, "2024-02-16"),
        _bar("2023-12-31", 500.0, "2024-02-15"),
        Bar("2024-01-01T00:00:00+00:00", {}),
    ]
    # 2-for-1 split in June 2024: backfilled close at Feb 2024 is halved (5.0 instead of 10.0).
    # Data.filed has put the filed 50 shares on that basis already: 100 (#2311).
    shares = [_bar("2024-01-31", 100.0, "2024-02-15")]
    prices = [
        _price("2024-02-28", 5.0),
        Bar("2024-02-29T00:00:00+00:00", {CLOSE: 0.0}),
        _price("2024-06-15", 6.0, split=2.0),
        _price("2025-02-28", 7.0),
    ]
    bm = piotroski.book_to_market_as_of(equity, shares, [], prices, cutoff)
    assert bm == pytest.approx(1.0)  # 500 / (5 * 100)

    # Negative equity or missing shares or missing price returns None.
    neg_eq = [_bar("2023-12-31", -100.0, "2024-02-15")]
    assert piotroski.book_to_market_as_of([], shares, [], prices, cutoff) is None
    assert piotroski.book_to_market_as_of(neg_eq, shares, [], prices, cutoff) is None
    assert piotroski.book_to_market_as_of(equity, [], [], prices, cutoff) is None
    assert piotroski.book_to_market_as_of(equity, shares, [], [], cutoff) is None

    # Falls back to shares_diluted when shares_outstanding is absent or not positive.
    diluted = [_bar("2023-12-31", 100.0, "2024-02-15")]
    none = [_bar("2024-01-31", 0.0, "2024-02-15")]
    price = [_price("2024-02-28", 10.0)]
    assert piotroski.book_to_market_as_of(none, shares, [], price, cutoff) is None
    for outstanding in ([], none):
        bm_dil = piotroski.book_to_market_as_of(equity, outstanding, diluted, price, cutoff)
        assert bm_dil == pytest.approx(0.5)
    assert piotroski.book_to_market_as_of(equity, none, none, price, cutoff) is None


@pytest.mark.parametrize(
    ("share_class", "share_count", "head"),
    [("A", None, "500:A"), (None, "ALL", "500:ALL"), ("A", "ALL", "500:ALL")],
)
def test_the_screen_reads_the_count_of_a_tickers_share_class(
    tmp_path, share_class, share_count, head
):
    store, registry = _make_store_and_registry(tmp_path)
    at = datetime(2025, 3, 1, tzinfo=UTC)
    for fld, bars in _perfect_fields().items():
        cik = head if fld == "shares_outstanding" else "500"
        store.record(Source("sec-xbrl", f"{cik}.{fld}"), millions(bars), at)
    plain = registry.tickers["CHEAP"]
    sources = (plain.sources[0], Source("sec-xbrl", "500"))
    registry.tickers["DUAL"] = replace(
        plain, id="DUAL", sources=sources, share_class=share_class, share_count=share_count
    )
    cache: piotroski_reads.RecordCache = {}
    (dual,), cutoff = piotroski_reads.screen(store, registry, ["DUAL"], at, cache=cache)
    assert {source.dataset for source in cache} == {"yahoo-finance", "sec-xbrl"}
    (single,), expected = piotroski_reads.screen(store, registry, ["CHEAP"], at)
    assert cutoff == pytest.approx(expected)
    assert replace(dual, ticker="CHEAP") == single


@pytest.mark.parametrize("field", ["equity", "shares_outstanding"])
def test_the_screens_cutoff_reads_a_restated_period_as_it_was_known_a_year_ago(tmp_path, field):
    store, registry = _make_store_and_registry(tmp_path)
    at = datetime(2025, 3, 1, tzinfo=UTC)
    _, before = piotroski_reads.screen(store, registry, ["CHEAP"], at)
    assert before is not None
    source = Source("sec-xbrl", f"100.{field}")
    bar = max((b for b in store.as_of(source, datetime(2024, 3, 1, tzinfo=UTC))),
              key=lambda b: b.time)  # fmt: skip
    restated = _bar(bar.time[:10], bar.values["value"] * 7, "2024-05-15")
    store.record(source, [restated], at)
    assert restated in store.as_of(source, at)
    assert piotroski_reads.screen(store, registry, ["CHEAP"], at)[1] == pytest.approx(before)


def test_quantile_and_size_terciles_and_field_value():
    assert piotroski.quantile([], 0.8) is None
    assert piotroski.quantile([1.0], 0.8) == pytest.approx(1.0)
    assert piotroski.quantile([1.0, 2.0, 3.0, 4.0, 5.0], 0.8) == pytest.approx(4.2)
    assert piotroski.quantile([1.0, 2.0, 3.0], 0.5) == pytest.approx(2.0)
    for bad in (0.0, 1.0, -0.5, float("nan")):
        with pytest.raises(ValueError, match="quantile must be in"):
            piotroski.quantile([1.0, 2.0], bad)

    # Size terciles across 3 stocks and empty/unsized stocks.
    rows = [
        piotroski.evaluate(_perfect_fields(), ticker="S", price=1.0),
        piotroski.evaluate(_perfect_fields(), ticker="M", price=10.0),
        piotroski.evaluate(_perfect_fields(), ticker="L", price=100.0),
    ]
    assert all(r is not None for r in rows)
    assigned = piotroski.assign_size_terciles([r for r in rows if r is not None])
    assert {r.ticker: r.size_tercile for r in assigned} == {
        "S": "small",
        "M": "medium",
        "L": "large",
    }

    unsized = piotroski.evaluate(_perfect_fields(), ticker="U")
    assert unsized is not None
    assert piotroski.assign_size_terciles([unsized])[0].size_tercile is None

    # field_value error on unknown field names every allowed field.
    with pytest.raises(
        ValueError,
        match="unknown piotroski field 'unknown': one of score, bm, bm_cutoff, cheap, market_cap",
    ):
        piotroski_reads.field_value(unsized, "unknown")


def _make_store_and_registry(tmp_path) -> tuple[Store, Registry]:
    datasets = {
        "yahoo-finance": Dataset(
            "yahoo-finance", "Y", "", "Y", "", "free", ("daily",), "biased", "none"
        ),
        "sec-xbrl": Dataset("sec-xbrl", "S", "", "S", "", "free", ("quarterly",), "free", "raw"),
    }
    tickers = {
        "CHEAP": Ticker(
            "CHEAP",
            "Cheap",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "CHEAP"), Source("sec-xbrl", "100")),
        ),
        "RICH": Ticker(
            "RICH",
            "Rich",
            "us_equities",
            "NYSE",
            True,
            "USD",
            (Source("yahoo-finance", "RICH"), Source("sec-xbrl", "200")),
        ),
        "NOXBRL": Ticker(
            "NOXBRL", "No", "us_equities", "NYSE", True, "USD", (Source("yahoo-finance", "NOXBRL"),)
        ),
    }
    registry = Registry(datasets, tickers, {}, {})
    store = Store(tmp_path)
    seen = datetime(2025, 3, 1, tzinfo=UTC)
    for cik, fields, px_prev, px_now in (
        ("100", _perfect_fields(), 4.0, 4.0),  # high BM (equity 600 / (4*95) = 1.58)
        ("200", _zero_fields(), 40.0, 40.0),  # low BM (equity 350 / (40*110) = 0.08)
    ):
        for fld, bars in fields.items():
            store.record(Source("sec-xbrl", f"{cik}.{fld}"), millions(bars), seen)
        t_id = "CHEAP" if cik == "100" else "RICH"
        store.record(
            Source("yahoo-finance", t_id),
            [
                Bar(
                    "2024-02-28T00:00:00+00:00",
                    {CLOSE: px_prev, KNOWN: datetime(2024, 2, 29, tzinfo=UTC).timestamp()},
                ),
                Bar(
                    "2025-02-28T00:00:00+00:00",
                    {CLOSE: px_now, KNOWN: datetime(2025, 3, 1, tzinfo=UTC).timestamp()},
                ),
            ],
            seen,
        )
    return store, registry


def test_screen_and_format_report_and_cli(tmp_path, monkeypatch):
    store, registry = _make_store_and_registry(tmp_path)
    at = datetime(2025, 3, 2, tzinfo=UTC)
    rows, cutoff = piotroski_reads.screen(
        store, registry, ["CHEAP", "RICH", "NOXBRL", "MISSING"], at, bm_quantile=0.5
    )
    assert [r.ticker for r in rows] == ["CHEAP", "RICH"]
    assert cutoff is not None
    by_t = {r.ticker: r for r in rows}
    assert by_t["CHEAP"].score == 9
    assert by_t["CHEAP"].cheap is True
    assert by_t["RICH"].score == 0
    assert by_t["RICH"].cheap is False

    report = piotroski_report.format_screen_report(rows, cutoff, bm_quantile=0.5)
    assert "Piotroski F-score screen: 2 stocks scored" in report
    assert "Cheap universe: 1 stocks; high (8-9)=1, low (0-1)=0." in report
    assert piotroski.SURVIVORSHIP_WARNING in report
    assert "| CHEAP |" in report
    # Exact boundary score == high_score (8) counts in high (8-9) and formats $B accurately.
    boundary_row = piotroski.Score(
        "BND",
        date(2024, 12, 31),
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        1,
        0,
        8,
        10.0,
        10.0,
        100.15e9,
        1.0,
        True,
        "small",
    )
    bnd_report = piotroski_report.format_screen_report([boundary_row], 0.5)
    assert "high (8-9)=1" in bnd_report
    assert "| 100.2 |" in bnd_report

    # A ticker missing equity gets book_to_market=None and cheap=None even when cutoff exists.
    no_eq_t = Ticker(
        "NOEQ",
        "NoEq",
        "us_equities",
        "NYSE",
        True,
        "USD",
        (Source("yahoo-finance", "NOEQ"), Source("sec-xbrl", "300")),
    )
    reg2 = Registry(registry.datasets, {**registry.tickers, "NOEQ": no_eq_t}, {}, {})
    fields_no_eq = {k: v for k, v in _perfect_fields().items() if k != "equity"}
    for fld, bars in fields_no_eq.items():
        store.record(
            Source("sec-xbrl", f"300.{fld}"), millions(bars), datetime(2025, 3, 1, tzinfo=UTC)
        )
    rows2, _ = piotroski_reads.screen(store, reg2, ["CHEAP", "NOEQ"], at, bm_quantile=0.5)
    assert {r.ticker: r.cheap for r in rows2}["NOEQ"] is None
    # Single-stock screen using shares_diluted fallback where current BM equals cutoff.
    eq_bm = _perfect_fields()
    eq_bm["equity"] = [_bar("2023-12-31", 500.0), _bar("2024-12-31", 500.0)]
    del eq_bm["shares_outstanding"]
    eq_bm["shares_diluted"] = [_bar("2023-12-31", 100.0), _bar("2024-12-31", 100.0)]
    eq_t = Ticker(
        "EQBM",
        "EqBm",
        "us_equities",
        "NYSE",
        True,
        "USD",
        (Source("yahoo-finance", "EQBM"), Source("sec-xbrl", "400")),
    )
    reg3 = Registry(registry.datasets, {**registry.tickers, "EQBM": eq_t}, {}, {})
    for fld, bars in eq_bm.items():
        store.record(
            Source("sec-xbrl", f"400.{fld}"), millions(bars), datetime(2025, 3, 1, tzinfo=UTC)
        )
    store.record(
        Source("yahoo-finance", "EQBM"),
        [
            Bar("2024-02-28T00:00:00+00:00", {CLOSE: 5.0}),
            Bar("2025-02-28T00:00:00+00:00", {CLOSE: 5.0}),
        ],
        datetime(2025, 3, 1, tzinfo=UTC),
    )
    rows3, cut3 = piotroski_reads.screen(store, reg3, ["EQBM"], at, bm_quantile=0.8)
    assert cut3 == pytest.approx(1.0)
    assert rows3[0].cheap is True

    # bars_as_of applies BACKFILL delays, caches timed records, and takes newer vintages.
    src = Source("yahoo-finance", "BF")
    store.record(
        src,
        [Bar("2020-01-02T00:00:00+00:00", {CLOSE: 10.0})],
        datetime(2026, 1, 1, tzinfo=UTC),
    )
    store.record(
        src,
        [Bar("2020-01-02T00:00:00+00:00", {CLOSE: 11.0})],
        datetime(2020, 6, 1, tzinfo=UTC),
    )
    store.record(
        src,
        [Bar("2020-01-02T00:00:00+00:00", {CLOSE: 11.5})],
        datetime(2020, 6, 1, tzinfo=UTC),
    )
    store.record(
        src,
        [
            Bar(
                "2020-01-02T00:00:00+00:00",
                {CLOSE: 9.0, KNOWN: datetime(2020, 2, 1, tzinfo=UTC).timestamp()},
            )
        ],
        datetime(2020, 8, 1, tzinfo=UTC),
    )
    cache: piotroski_reads.RecordCache = {}
    early_bars = piotroski_reads.bars_as_of(store, src, datetime(2020, 1, 5, tzinfo=UTC), cache)
    assert [b.values[CLOSE] for b in early_bars] == [pytest.approx(10.0)]
    exact_bars = piotroski_reads.bars_as_of(store, src, datetime(2020, 6, 1, tzinfo=UTC), cache)
    assert [b.values[CLOSE] for b in exact_bars] == [pytest.approx(11.5)]
    later_bars = piotroski_reads.bars_as_of(store, src, datetime(2020, 9, 1, tzinfo=UTC), cache)
    assert [b.values[CLOSE] for b in later_bars] == [pytest.approx(11.5)]

    # CLI execution and error handling.
    monkeypatch.setattr("open_familyoffice.units.load", lambda: registry)
    runner = CliRunner()
    res = runner.invoke(
        piotroski_command,
        [
            "--store",
            str(tmp_path),
            "--bm-quantile",
            "0.5",
            "--as-of",
            "2025-03-02T00:00:00+00:00",
            "--history",
            "--start",
            "2024-01-01T00:00:00+00:00",
        ],
    )
    assert res.exit_code == 0, res.output
    assert "Piotroski F-score screen: 2 stocks scored" in res.output
    assert "Piotroski F-score net-of-costs report by size tercile" in res.output

    # Default --as-of (now) without --history prints only the screen snapshot.
    res_default = runner.invoke(piotroski_command, ["--store", str(tmp_path), "CHEAP"])
    assert res_default.exit_code == 0, res_default.output
    assert "Piotroski F-score screen: 1 stocks scored" in res_default.output
    assert "net-of-costs report" not in res_default.output

    bad_iso = runner.invoke(piotroski_command, ["--store", str(tmp_path), "--as-of", "not-a-date"])
    assert bad_iso.exit_code != 0
    assert "not an ISO 8601 time" in bad_iso.output

    naive = runner.invoke(
        piotroski_command, ["--store", str(tmp_path), "--as-of", "2025-03-02T00:00:00"]
    )
    assert naive.exit_code != 0
    assert "time must include a time zone" in naive.output


def test_a_market_value_or_share_count_below_one_still_gives_book_to_market():
    # Data.filed can scale a count by a split, so a positive value under 1 is still a value.
    res = piotroski.evaluate(_perfect_fields(), price=0.001)
    assert res is not None
    assert res.market_cap is not None and 0.0 < res.market_cap < 1.0
    assert res.book_to_market == pytest.approx(600.0 / res.market_cap)
    cutoff = datetime(2024, 3, 1, tzinfo=UTC)
    equity = [_bar("2023-12-31", 5.0, "2024-02-15")]
    shares = [_bar("2024-01-31", 0.5, "2024-02-15")]
    bm = piotroski.book_to_market_as_of(equity, shares, [], [_price("2024-02-28", 2.0)], cutoff)
    assert bm == pytest.approx(5.0)
    small = [_bar("2023-12-31", 0.5, "2024-02-15")]
    bm = piotroski.book_to_market_as_of(small, shares, [], [_price("2024-02-28", 2.0)], cutoff)
    assert bm == pytest.approx(0.5)


def test_a_ticker_with_a_cik_for_each_window_screens_as_if_it_had_one(tmp_path):
    # A company that a new holding company took over files under two CIKs (#2531).
    store, registry = _make_store_and_registry(tmp_path)
    old, new = "100@..2024-06-30", "900@2024-07-01.."
    seen = datetime(2025, 3, 1, tzinfo=UTC)
    fields = _perfect_fields()
    assert clip(fields["revenue"], old) and clip(fields["revenue"], new)  # a year in each part
    for fld, bars in fields.items():
        store.record(Source("sec-xbrl", f"{old}.{fld}"), millions(clip(list(bars), old)), seen)
        store.record(Source("sec-xbrl", f"{new}.{fld}"), millions(clip(list(bars), new)), seen)
    cheap = registry.tickers["CHEAP"]
    registry.tickers["TWO"] = replace(cheap, id="TWO", sources=(
        cheap.sources[0], Source("sec-xbrl", new), Source("sec-xbrl", old)))  # fmt: skip
    at = datetime(2025, 3, 2, tzinfo=UTC)
    rows, _ = piotroski_reads.screen(store, registry, ["CHEAP", "TWO"], at, bm_quantile=0.5)
    assert [r.ticker for r in rows] == ["CHEAP", "TWO"]
    # The size tercile ranks the two equal companies apart, so it is left out.
    assert replace(rows[1], ticker="CHEAP", size_tercile=rows[0].size_tercile) == rows[0]


def test_score_expires_after_456_days_since_the_last_complete_year():
    fields = _perfect_fields()
    fields["assets"].append(_bar("2026-04-01", 1250.0))
    assert piotroski.evaluate(fields, ticker="WIN", price=10.0) is not None
    fields["assets"].append(_bar("2026-04-02", 1300.0))
    assert piotroski.evaluate(fields, ticker="WIN", price=10.0) is None
