"""The study of supplier and customer industries (#3887): the map, the test and the funds."""

# Reads data: papers/industry-links-after-publication

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import industry_links_funds as funds  # noqa: E402
import industry_links_map as links  # noqa: E402
import industry_links_panel as panels  # noqa: E402
import industry_links_read as read  # noqa: E402
import industry_links_stats as stats  # noqa: E402
import industry_links_study as study  # noqa: E402

from open_familyoffice.store.store import Bar, Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

RANGES_TEXT = """ 1 Agric  Agriculture
          0100-0199 Agricultural production - crops

 2 Food   Food Products
          2000-2009 Food and kindred products

49 Other  Almost Nothing
          4950-4959 Sanitary services
"""
RANGES = [(100, 199, "Agric"), (2000, 2009, "Food"), (4950, 4959, "Other")]


def test_the_french_ranges_give_each_sic_code_one_portfolio():
    assert read.french_ranges(RANGES_TEXT) == (["Agric", "Food", "Other"], RANGES)
    assert [links.portfolio(c, RANGES) for c in (100, 199, 200, 2005)] == [
        "Agric",
        "Agric",
        "Other",
        "Food",
    ]


def test_a_list_of_codes_is_expanded_with_its_ranges_and_shared_marks():
    assert read.expand("0251-3, *019") == [
        ("0251", False),
        ("0252", False),
        ("0253", False),
        ("019", True),
    ]
    assert read.expand("111335, 111336*") == [("111335", False), ("111336", True)]
    assert read.expand("") == []


def test_the_sic_list_goes_on_over_lines_and_drops_its_notes():
    text = (
        "   1.0100 Dairy farm products              024,*019,\n"
        "                                           *0259\n"
        "\n"
        "  69.0200 Retail trade, except eating      52-7 (excl. *546), 59\n"
        "12.0215   Maintenance of petroleum and natural\n"
        "          gas wells                        *138\n"
        "13    Ordnance and accessories:\n"
    )
    found = read.sic_concordance(text)
    assert found["010100"] == [("024", False), ("019", True), ("0259", True)]
    assert found["690200"] == [(str(c), False) for c in (52, 53, 54, 55, 56, 57, 59)]
    assert found["120215"] == [("138", True)]
    assert read.sic_concordance("Dairy 024") == {}


def test_a_naics_list_is_read_from_the_row_of_its_industry():
    rows = [
        ["", 1110.0, "Crop production", ""],
        [None, "1111A0", "Oilseed farming", 11111.0, 11112.0],
        [None, 111200, "Vegetables", None, "1112"],
        ["1111A0", "again", "9"],
    ]
    assert read.naics_concordance(rows, ["1111A0", "111200", "999999"]) == {
        "1111A0": [("11111", False), ("11112", False)],
        "111200": [("1112", False)],
    }


def test_codes_go_back_through_each_concordance_to_sic():
    new = read.pairs([["2007", "t", "2002"], [111110.0, "a", 111120.0], [111110, "a", 111130]], 2)
    assert new == {"111110": ["111120", "111130"], "2007": ["2002"]}
    old = {"111120": ["0116"], "111130": ["0119", "0116"]}
    assert links.to_sic([("1111", True)], [new, old]) == [(116, True), (119, True)]
    assert links.to_sic([("1111", True), ("111110", False)], [new, old]) == [
        (116, False),
        (119, False),
    ]
    assert links.to_sic([("9", False)], [new, old]) == []


def test_the_majority_ignores_shared_codes_unless_there_are_no_others():
    assert links.majority([(100, False), (2000, True), (2001, True)], RANGES) == "Agric"
    assert links.majority([(100, True), (2000, True), (2001, True)], RANGES) == "Food"
    assert links.majority([(2000, False), (100, False)], RANGES) == "Food"  # a tie: the first
    assert links.majority([], RANGES) is None


@pytest.mark.parametrize(
    ("code", "year", "out"),
    [
        ("010100", 1987, False),
        ("770900", 1987, False),
        ("780100", 1987, True),
        ("710100", 1982, True),
        ("710202", 1992, True),
        ("F01000", 1987, True),
        ("1111A0", 2017, False),
        ("F01000", 2017, True),
        ("550000", 2012, True),
        ("491000", 2007, True),
        ("4200ID", 2017, True),
    ],
)
def test_accounts_without_an_industry_are_dropped(code, year, out):
    assert links.dropped(code, year) is out


def test_each_text_layout_gives_the_same_flow():
    wide = f"{'1111A0':100}{'1111B0':100}{'14.20':10}"
    assert read.use_text("010100020100       142         0", 1982) == {
        ("010100", "020100"): pytest.approx(14.2)
    }
    assert read.use_text("010100 020100 2     14.2      0.0", 1987) == {("010100", "020100"): 14.2}
    assert read.use_text("010100\t020100\t2\t14\t0", 1992) == {("010100", "020100"): 14.0}
    assert read.use_text('"1111A0 ","1111B0 ",1997,2,14.2,0\nend', 1997) == {
        ("1111A0", "1111B0"): 14.2
    }
    assert read.use_text(f"Commodity\n{wide}", 2002) == {("1111A0", "1111B0"): 14.2}


def test_a_workbook_gives_flows_only_below_its_codes():
    rows = [
        ["Use Table", None, None],
        [1, "no head yet", 5],
        ["Code", "Description", 111200, None],
        ["1111A0", "Oilseed farming", 7, 9],
        [None, None, 3],
        ["1111B0", "Grain", None, 1],
    ]
    assert read.use_rows(rows) == {("1111A0", "111200"): 7.0}


def test_flows_add_up_by_portfolio_without_negative_or_unmapped_ones():
    flows = {("a", "b"): 2.0, ("c", "b"): 3.0, ("a", "c"): -1.0, ("x", "b"): 9.0, ("a", "x"): 9.0}
    home = {"a": "Agric", "c": "Agric", "b": "Food"}
    assert links.aggregate(flows, home) == {("Agric", "Food"): 5.0}


def test_the_recorded_map_places_each_industry_once():
    rows = [json.loads(x) for x in (links.PAPER / "map.jsonl").read_text().splitlines()]
    assert {r["table"] for r in rows} == set(links.YEARS) == set(study.KNOWN) == set(study.RELEASED)
    for year in links.YEARS:
        codes = [c for r in rows if r["table"] == year for c in r["industries"]]
        assert len(codes) == len(set(codes)) > 350
        assert not any(links.dropped(c, year) for c in codes)
    home = {c: r["portfolio"] for r in rows if r["table"] == 2017 for c in r["industries"]}
    assert (home["445000"], home["336390"], home["721000"]) == ("Rtail", "Autos", "Meals")


def test_days_compound_into_months_and_a_missing_day_leaves_a_gap():
    days = ["2020-01-02", "2020-01-03", "2020-02-03"]
    values = np.array([[0.1, 0.1], [0.1, np.nan], [0.2, 0.2]])
    whole = panels.compound(days, values, ["2020-01", "2020-02"])
    np.testing.assert_allclose(whole, [[0.21, np.nan], [0.2, 0.2]])
    np.testing.assert_allclose(panels.compound(days, values, ["2020-01"], skip=1), [[0.1, np.nan]])


SIZES = """  Number of Firms in Portfolios
,A,B
202001,   2,   3
202002,   4,   0

  Average Firm Size
,A,B
202001,  10.0,  20.0
202002,  11.0, -99.99
"""


def test_a_section_of_the_monthly_file_ends_at_its_blank_line():
    assert panels.section(SIZES, "Number of Firms") == {
        "2020-01": [2.0, 3.0],
        "2020-02": [4.0, 0.0],
    }
    assert panels.section(SIZES, "Average Firm Size")["2020-02"] == [11.0, -99.99]


def test_weights_leave_out_flows_within_an_industry():
    rows = [
        {"table": 1987, "seller": "A", "sells_to": {"A": 9, "B": 1, "C": 3}},
        {"table": 1987, "seller": "B", "sells_to": {"C": 1}},
        {"table": 1987, "seller": "C", "sells_to": {}},
    ]
    supplier, customer = study.shares(rows, ["A", "B", "C"])[1987]
    np.testing.assert_allclose(supplier, [[0, 0, 0], [1, 0, 0], [0.75, 0.25, 0]])
    np.testing.assert_allclose(customer, [[0, 0.25, 0.75], [0, 0, 1], [0, 0, 0]])


def test_a_related_return_skips_missing_industries():
    weights = np.array([[0, 0.25, 0.75], [0, 0, 1], [0, 0, 0]])
    np.testing.assert_allclose(
        study.related(weights, np.array([0.5, 0.1, 0.2])), [0.175, 0.2, np.nan]
    )
    np.testing.assert_allclose(
        study.related(weights, np.array([0.5, 0.1, np.nan])), [0.1, np.nan, np.nan]
    )


def test_a_table_counts_from_its_own_month_end():
    assert [
        study.table_at(m, study.KNOWN) for m in ("1963-06", "1994-05", "1994-06", "2026-10")
    ] == [1982, 1982, 1987, 2017]


def panel(returns, months=None):
    returns = np.array(returns, dtype=float)
    months = months or [f"2020-{m:02}" for m in range(1, len(returns) + 1)]
    return panels.Panel(
        months,
        [str(i) for i in range(returns.shape[1])],
        returns,
        returns,
        np.ones_like(returns),
        np.zeros((len(returns), 4)),
    )


def test_an_industry_without_a_return_has_no_signal():
    ring = np.array([[0, 1.0], [1.0, 0]])
    made = study.signals(
        panel([[0.1, 0.3], [0.2, np.nan]]), {1982: (ring, ring)}, {1982: "1991-11"}
    )
    np.testing.assert_allclose(made["composite"], [[0.3, 0.1], [np.nan, np.nan]])
    np.testing.assert_allclose(made["own"], [[0.1, 0.3], [0.2, np.nan]])


def test_the_legs_buy_the_top_fifth_and_sell_the_bottom_fifth():
    signal = np.array([5, 1, 2, 3, 4, 6, 7, 8, 9, 10, np.nan])
    equal = study.legs(signal)
    np.testing.assert_allclose(
        equal, [0, -0.5, -0.5, 0, 0, 0, 0, 0, 0.5, 0.5, 0][:8] + [0.5, 0.5, 0]
    )
    sized = study.legs(signal, np.arange(1.0, 12.0))
    np.testing.assert_allclose(sized[[1, 2, 8, 9]], [-0.4, -0.6, 9 / 19, 10 / 19])


def test_turnover_counts_the_drift_and_a_missing_return_earns_nothing():
    signal = np.array([[1, 2, 3, 4, 5]] * 3, dtype=float)
    held = np.array([[0] * 5, [0.1, 0, 0, 0, 0.2], [np.nan, 0, 0, 0, 0.1]], dtype=float)
    spread, traded = study.run(signal, held)
    np.testing.assert_allclose(spread, [0.1, 0.1])
    np.testing.assert_allclose(traded, [2.0, 0.1 + 0.2])


def test_newey_west_matches_the_plain_t_without_lags():
    values = np.array([1.0, 2.0, 4.0, 5.0])
    beta, t = stats.newey_west(np.ones((4, 1)), values, lags=0)
    assert beta[0] == pytest.approx(3.0)
    assert t[0] == pytest.approx(3.0 / np.sqrt(((values - 3) ** 2).sum() / 16))
    _, wider = stats.newey_west(np.ones((4, 1)), values, lags=1)
    cross = 2 * 0.5 * (2 + -1 + 2)
    assert wider[0] == pytest.approx(3.0 / np.sqrt((10 + cross) / 16))


def test_holm_adjusts_in_order_of_size():
    assert stats.holm([0.04, 0.01, 0.9]) == pytest.approx([0.08, 0.03, 0.9])
    assert stats.holm([0.5, 0.5]) == [1.0, 1.0]
    assert stats.two_sided(1.959964) == pytest.approx(0.05, abs=1e-6)


def test_a_slope_is_the_return_for_one_deviation_of_the_signal():
    signal = {"a": np.array([[1.0, 2.0, 3.0, np.nan]] * 2)}
    returns = np.array([[0.0] * 4, [0.01, 0.02, 0.03, 9.0]])
    np.testing.assert_allclose(stats.slopes(signal, returns, ["a"]), [[0.01 * np.sqrt(2 / 3)]])


def test_the_unexplained_part_has_no_relation_to_the_own_return():
    own = np.array([[1.0, 2.0, 3.0, 4.0, np.nan]])
    signal = np.array([[2.0, 4.0, 6.0, 9.0, 1.0]])
    left = stats.unexplained(signal, own)
    assert np.isnan(left[0, 4])
    assert left[0, :4] @ own[0, :4] == pytest.approx(0, abs=1e-12)
    assert np.abs(left[0, :4]).max() > 0.1


@pytest.fixture
def small(tmp_path, monkeypatch):
    """A store, a size file and flows of six industries over six years of months."""
    names = list("ABCDEF")
    monkeypatch.setattr(
        study,
        "SPANS",
        {
            "draft": ("2020-02", "2023-12"),
            "before": ("2020-02", "2022-12"),
            "after": ("2023-01", "2025-12"),
        },
    )
    monkeypatch.setattr(stats, "DRAWS", 50)
    monkeypatch.setattr(study, "RELABELLED", 3)
    monkeypatch.setattr(study, "LEFT_OUT", ("F",))
    monkeypatch.setattr(study.relabelled, "__defaults__", (3, study.SEED))
    rng, store = np.random.default_rng(1), Store(tmp_path / "store")
    days = [
        f"{y}-{m:02}-{d:02}T00:00:00+00:00"
        for y in range(2020, 2026)
        for m in range(1, 13)
        for d in (5, 20)
    ]
    from datetime import UTC, datetime

    for symbol in [f"ind49.{n}" for n in names] + list(panels.FACTORS.values()):
        bars = [
            Bar(d, {"value": float(v)})
            for d, v in zip(days, rng.normal(0, 0.02, len(days)), strict=True)
        ]
        store.record(Source(panels.DATASET, symbol), bars, datetime.now(UTC))
    months = [f"{y}{m:02}" for y in range(2020, 2026) for m in range(1, 13)]
    text = "".join(
        f"{title}\n,{','.join(names)}\n"
        + "".join(f"{m},{','.join('123456')}\n" for m in months)
        + "\n"
        for title in ("Number of Firms in Portfolios", "Average Firm Size")
    )
    (tmp_path / "sizes.csv").write_text(text)
    flows = [
        {
            "table": y,
            "seller": s,
            "sells_to": {b: 1 + (i * j) % 5 for j, b in enumerate(names) if b != s},
        }
        for y in study.KNOWN
        for i, s in enumerate(names)
    ]
    (tmp_path / "flows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in flows))
    return tmp_path


def test_the_study_writes_every_row(small, capsys):
    study.main(
        [
            "--store",
            str(small / "store"),
            "--sizes",
            str(small / "sizes.csv"),
            "--paper",
            str(small),
        ]
    )
    rows = [json.loads(x) for x in (small / "results.jsonl").read_text().splitlines()]
    kinds = {
        k: [r for r in rows if r["row"] == k]
        for k in ("spread", "change", "slope", "null", "month")
    }
    assert {k: len(v) for k, v in kinds.items()} == {
        "spread": 27,
        "change": 9,
        "slope": 18,
        "null": 2,
        "month": 71,
    }
    held = [r["composite"] for r in kinds["month"] if "2023-01" <= r["month"] <= "2025-12"]
    after = next(
        r
        for r in kinds["spread"]
        if (r["span"], r["version"], r["sort"]) == ("after", "main", "composite")
    )
    assert after["months"] == len(held) == 36
    assert after["mean"] == pytest.approx(np.mean(held) * 12, abs=1e-5)
    assert after["low"] < after["mean"] < after["high"]
    assert after["break_even"] == pytest.approx(after["mean"] / after["traded"], abs=1e-6)
    assert after["holm"] >= after["p"]
    assert kinds["null"][1]["real"] == after["mean"]
    assert "after  main                    composite" in capsys.readouterr().out


def test_the_study_refuses_a_store_without_a_series(small):
    with pytest.raises(ValueError, match=r"^the store has no ind49\.Z$"):
        panels.load(Store(small / "store"), small / "sizes.csv", ["A", "Z"], "2020-02", "2025-12")


def test_a_fund_is_compared_over_the_months_that_both_have():
    prices = [("2020-01-31", 100.0), ("2020-02-28", 110.0), ("2020-03-31", 99.0)]
    assert funds.monthly(prices, True) == pytest.approx({"2020-02": 0.1, "2020-03": -0.1})
    assert funds.monthly([("2020-01-02", 0.1), ("2020-01-03", 0.1)], False) == pytest.approx(
        {"2020-01": 0.21}
    )
    months = [f"{y}-{m:02}" for y in (2010, 2011, 2012) for m in range(1, 13)]
    industry = {m: float(i % 5) for i, m in enumerate(months)}
    row = funds.matched("Oil", "XLE", industry, {m: 2 * v for m, v in industry.items()})
    assert row == {
        "row": "fund",
        "portfolio": "Oil",
        "fund": "XLE",
        "first": "2010-08",
        "months": 29,
        "correlation": 1.0,
    }
    assert funds.matched("Oil", "XLE", industry, {"2012-01": 1.0}) is None


def test_the_funds_replace_their_earlier_rows(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(funds, "FUNDS", {"Oil": "XLE", "Coal": "KOL"})
    days = [f"{y}-{m:02}-15T00:00:00+00:00" for y in range(2011, 2015) for m in range(1, 13)]
    values = [0.01 * (i % 7) for i in range(len(days))]
    from datetime import UTC, datetime

    store = Store(tmp_path / "store")
    store.record(
        Source("french-library", "ind49.Oil"),
        [Bar(d, {"value": v}) for d, v in zip(days, values, strict=True)],
        datetime.now(UTC),
    )
    levels = np.cumprod(1 + np.array(values))
    pulled = {
        "XLE": [Bar(d, {"Adj Close": float(v)}) for d, v in zip(days, levels, strict=True)],
        "KOL": [],
    }
    monkeypatch.setattr(funds, "yahoo", lambda symbol, horizon, last: pulled[symbol])
    (tmp_path / "results.jsonl").write_text('{"row": "month"}\n{"row": "fund", "fund": "OLD"}\n')
    base = ["--store", str(tmp_path / "store"), "--paper", str(tmp_path)]
    funds.main([*base, "--pull"])
    rows = [json.loads(x) for x in (tmp_path / "results.jsonl").read_text().splitlines()]
    assert rows == [
        {"row": "month"},
        {
            "row": "fund",
            "portfolio": "Oil",
            "fund": "XLE",
            "first": "2011-02",
            "months": 47,
            "correlation": 1.0,
        },
    ]
    funds.main(base)
    assert capsys.readouterr().out.count("Oil   XLE   1.00 from 2011-02") == 2
    assert len((tmp_path / "results.jsonl").read_text().splitlines()) == 2
