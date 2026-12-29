"""What a strategy's page leads with, and how it shows its evidence (#960)."""

# Reads data: backtests/time-series-momentum-long-nofut.json, templates, units

import math
import random
import statistics
from dataclasses import replace
from types import SimpleNamespace

import pytest

from open_familyoffice.backtests import BENCHMARK, NET, Recorded
from open_familyoffice.evaluation.evaluation import WARNING, Check, Estimate, Evaluation
from open_familyoffice.evaluation.stats.metrics import eta, lag1
from open_familyoffice.overnight.opens import AT_CLOSE
from open_familyoffice.site import heat_table as h
from open_familyoffice.site import labels
from open_familyoffice.site import tearsheet_view as v
from open_familyoffice.site.tearsheet import CVAR, SORTINO, part
from tests.test_tearsheet import _record, _series

SIDE = {"total": 0.25, "a year": 0.1, "volatility": 0.2, "sharpe": 0.5, "max drawdown": -0.3}
HOLD = {"total": 0.5, "a year": 0.2, "volatility": 0.25, "sharpe": math.nan, "max drawdown": -0.4}


def _kept(verdict="rejected", metrics=None, current=True):
    return Recorded({"run": "2026-11-29T12:00:00+00:00", "start": "2020-01-02T05:00:00+00:00",
                     "end": "2026-11-27T05:00:00+00:00", "periods": 1740, "verdict": verdict,
                     "checks": [{"name": "StepM", "passed": False, "reason": "does not reject"}],
                     NET: SIDE, BENCHMARK: HOLD,
                     "metrics": {"dsr": 0.5, "costs": 0.0012} if metrics is None else metrics},
                    current)  # fmt: skip


RECORD = _record(_series([0.01, -0.02, 0.03, 0.01]))


def test_times_read_in_utc_to_the_minute_and_days_without_a_time():
    assert v.when("2026-11-30T06:30:35.795371+00:00") == "30 Nov 2026, 06:30 UTC"
    assert v.when("2026-12-01T01:00:00+05:00") == "30 Nov 2026, 20:00 UTC"
    assert v.day("2026-03-01T23:30:00-02:00") == "2 Mar 2026"


def test_the_evaluation_on_the_volume_counts_before_the_backtest_in_the_repo():
    assert v.chosen(None, None) is None
    assert v.chosen(None, _kept()) == v.Badge("rejected", v.REPO, "29 Nov 2026, 12:00 UTC")
    assert v.chosen(RECORD, _kept()) == v.Badge("candidate", v.VOLUME, "1 Mar 2026, 00:00 UTC")


def test_the_tiles_set_each_number_over_buy_and_hold_s():
    assert v.tiles(None, None) == []
    tiles = v.tiles(None, _kept())
    assert [t.label for t in tiles] == ["A year", "Volatility", "Sharpe ratio", "Sortino ratio",
                                        "Max drawdown", "Deflated Sharpe ratio"]  # fmt: skip
    assert tiles[0] == v.Tile("A year", "+10.0%", "Buy and hold: +20.0%")
    # No Sharpe ratio for a side with no spread. The record has no bills, so its ratios are raw.
    assert tiles[2].note == f"Buy and hold: — ({v.RAW})"
    assert tiles[3] == v.Tile("Sortino ratio", "—", f"Buy and hold: — ({v.RAW})")  # no series
    assert tiles[5] == v.Tile("Deflated Sharpe ratio", "0.50", "Over the trials of its own run")
    assert len(v.tiles(None, _kept(metrics={}))) == 5
    mine = v.tiles(RECORD, _kept())
    assert mine[6] == v.Tile("Deflated Sharpe ratio", "0.97", "Over 2 trial(s)")
    a_year = labels.summary([r[1] for r in RECORD.series], 3 / 365.25)["a year"]
    assert mine[0].value == f"{a_year:+.1%}"
    no_dsr = Evaluation("strategies", "s", RECORD.at, RECORD.start, RECORD.end, 1, {}, (),
                        "rejected", RECORD.series)  # fmt: skip
    assert [t.label for t in v.tiles(no_dsr, None)][-1] == "Beta"  # from its series


def _with_series(metrics=None, table=None):
    kept = _kept(metrics=metrics)
    series = [
        ["2020-01-02T05:00:00+00:00", 0.01, 0.02],
        ["2020-06-01T05:00:00+00:00", -0.02, -0.01],
        ["2021-01-01T05:00:00+00:00", 0.03, 0.01],
        ["2026-11-27T05:00:00+00:00", -0.01, 0.0],
    ]
    record = dict(kept.record) | {"series": series} | ({NET: table} if table else {})
    return Recorded(record, True), series


def test_an_older_backtest_takes_its_sortino_and_beta_from_its_series():
    from open_familyoffice.evaluation import betas

    kept, series = _with_series()
    tiles = {t.label: t for t in v.tiles(None, kept)}
    years = (6 * 365 + 330) / 365.25  # the record's start to its end, in days over a year
    mine = labels.summary([r[1] for r in series], years)["sortino"]
    hold = labels.summary([r[2] for r in series], years)["sortino"]
    assert tiles["Sortino ratio"] == v.Tile(
        "Sortino ratio", f"{mine:+.2f}", f"Buy and hold: {hold:+.2f} ({v.RAW})"
    )
    assert tiles["A year"].value == "+10.0%"  # the record's own table wins where it has a number
    fit = betas.beta([r[1] for r in series], [r[2] for r in series], 3)
    assert tiles["Beta"] == v.Tile("Beta", labels.text("beta, benchmark", fit.value, fit.se),
                                   "Beta to buy and hold")  # fmt: skip
    labels_in_order = [t.label for t in v.tiles(None, kept)]
    assert labels_in_order.index("Beta") == labels_in_order.index("Max drawdown") + 1
    short = Recorded(dict(kept.record) | {"series": series[:2]}, True)
    assert "Beta" not in [t.label for t in v.tiles(None, short)]  # two periods give no slope
    # A record with a table that keeps the Sortino ratio shows its own.
    own, _ = _with_series(table=SIDE | {"sortino": 0.75})
    assert {t.label: t for t in v.tiles(None, own)}["Sortino ratio"].value == "+0.75"


def test_the_beta_tile_shows_the_market_beta_first_with_its_fall():
    kept, _ = _with_series(metrics={"beta, benchmark": 0.4})
    assert {t.label: t for t in v.tiles(None, kept)}["Beta"] == v.Tile(
        "Beta", "0.40", "Beta to buy and hold"
    )  # kept as a value, with no error
    market = Evaluation("strategies", "s", RECORD.at, RECORD.start, RECORD.end, 1,
                        {"beta, benchmark": Estimate(0.4, 0.1),
                         "beta, market": Estimate(1.2, 0.1),
                         "beta, market down": Estimate(1.5, 0.2)},
                        (), "rejected", RECORD.series)  # fmt: skip
    assert {t.label: t for t in v.tiles(market, None)}["Beta"] == v.Tile(
        "Beta", "1.20 ± 0.10", "Beta to the market. When it falls: 1.50"
    )
    up_only = Evaluation("strategies", "s", RECORD.at, RECORD.start, RECORD.end, 1,
                         {"beta, benchmark": Estimate(0.4, 0.1),
                          "beta, market down": Estimate(1.5)},
                         (), "rejected", RECORD.series)  # fmt: skip
    assert {t.label: t for t in v.tiles(up_only, None)}["Beta"] == v.Tile(
        "Beta", "0.40 ± 0.10", "Beta to buy and hold"
    )  # the fall is the market's, not shown


def test_headline_tiles_show_time_in_market_capital_efficiency_and_legacy_fallback():
    full_metrics = {
        "dsr": 0.99,
        "mean gross exposure": 0.0306,
        "time in market": 0.0306,
        "capital efficiency": 0.384,
    }
    tiles = v.tiles(None, _kept(metrics=full_metrics))
    assert [t.label for t in tiles[-2:]] == ["Time in market", "Capital efficiency"]
    assert tiles[-2] == v.Tile("Time in market", "3.1%", "Mean gross exposure: 3.1%")
    assert tiles[-1] == v.Tile("Capital efficiency", "+38.4%", "Excess a year on capital locked")
    # Time in market without mean gross exposure notes buy and hold's 100%.
    tim_only = v.tiles(None, _kept(metrics={"time in market": 0.5}))
    assert tim_only[-1] == v.Tile("Time in market", "50.0%", "Buy and hold: 100.0%")
    # Older record with only mean gross exposure falls back cleanly.
    legacy = v.tiles(None, _kept(metrics={"dsr": 0.99, "mean gross exposure": 0.0306}))
    assert legacy[-1] == v.Tile("Mean gross exposure", "3.1%", "Buy and hold: 100.0%")
    # Volume Evaluation records work identically through Estimate values.
    ev = Evaluation(
        "strategies",
        "s",
        RECORD.at,
        RECORD.start,
        RECORD.end,
        2,
        {
            "dsr": Estimate(0.97),
            "mean gross exposure": Estimate(0.25),
            "time in market": Estimate(0.5),
            "capital efficiency": Estimate(-0.042),
        },
        (),
        "candidate",
        RECORD.series,
    )
    ev_tiles = v.tiles(ev, None)
    assert ev_tiles[-2] == v.Tile("Time in market", "50.0%", "Mean gross exposure: 25.0%")
    assert ev_tiles[-1] == v.Tile("Capital efficiency", "-4.2%", "Excess a year on capital locked")


def test_a_record_with_no_span_has_no_tiles():
    one_day = Evaluation("strategies", "s", RECORD.at, RECORD.start, RECORD.start, 1, {}, (),
                         "rejected", (RECORD.series[0], RECORD.series[0]))  # fmt: skip
    assert v.tiles(one_day, _kept()) == []
    empty = Evaluation("strategies", "s", RECORD.at, RECORD.start, RECORD.end, 1, {}, (),
                       "rejected")  # fmt: skip
    assert v.tiles(empty, None) == []


def test_two_records_are_set_side_by_side_and_each_difference_is_marked():
    assert v.compare(RECORD, None) == [] and v.compare(None, _kept()) == []
    rows = {r.label: r for r in v.compare(RECORD, _kept())}
    assert list(rows) == ["Verdict", "Run on", "Span", "Periods", "Trials",
                          "Deflated Sharpe ratio", "Costs, as a share of capital",
                          "Mean excess over buy and hold after tax, a period"]  # fmt: skip
    assert rows["Verdict"] == v.Row("Verdict", "rejected", "candidate") and rows["Verdict"].differs
    assert rows["Span"].repo == "2 Jan 2020 to 27 Nov 2026"
    assert rows["Span"].volume == f"{v.day(RECORD.start)} to {v.day(RECORD.end)}"
    assert rows["Periods"] == v.Row("Periods", "1,740", "4")
    assert rows["Trials"] == v.Row("Trials", "Its own run's", "2")
    assert rows["Costs, as a share of capital"] == v.Row(
        "Costs, as a share of capital", "0.1%", "1.0%"
    )
    assert rows["Mean excess over buy and hold after tax, a period"].repo == "—"
    same = {r.label: r for r in v.compare(RECORD, _kept("candidate", {"dsr": 0.97}))}
    assert not same["Verdict"].differs and not same["Deflated Sharpe ratio"].differs


def test_the_checks_split_into_the_verdict_s_and_the_warnings():
    found = [Check("StepM", False, "does not reject it"),
             Check("survivorship", False, f"{WARNING} (#231): it reads yahoo-finance"),
             Check("roll", True, f"{WARNING} (#900) prices adjusted"),
             Check("odd", False, f"{WARNING}: no issue"),
             Check("bare", False, f"{WARNING}plain"),
             {"name": "tax", "passed": True, "reason": "after tax"}]  # fmt: skip
    verdict, warnings = v.checks(found)
    assert verdict == [v.Shown("StepM", False, "Does not reject it", None),
                       v.Shown("tax", True, "After tax", None)]  # fmt: skip
    assert warnings == [v.Shown("survivorship", False, "It reads yahoo-finance", "#231"),
                        v.Shown("roll", True, "Prices adjusted", "#900"),
                        v.Shown("odd", False, "No issue", None),
                        v.Shown("bare", False, "Plain", None)]  # fmt: skip


def test_a_long_reason_has_a_short_summary_cut_at_a_word():
    shown = v.Shown("data quality", False, "word " * 30, "#441")
    assert shown.long and shown.short == ("word " * 24).strip() + " …"
    assert not v.Shown("x", True, "a" * v.LONG, None).long
    assert v.Shown("x", True, "a" * (v.LONG + 1), None).long


def test_the_metrics_have_labels_units_and_errors():
    assert v.metrics(None, None) == []
    assert v.metrics(None, _kept()) == [("Costs, as a share of capital", "0.1%"),
                                        ("Deflated Sharpe ratio", "0.50")]  # fmt: skip
    record = _record(_series([0.01, -0.02, 0.03, 0.01, -0.01]))
    costs = ("Costs, as a share of capital", "1.0% ± 0.2%")
    assert v.metrics(record, _kept()) == [("Deflated Sharpe ratio", "0.97"), costs]
    p = part("t", record.series)
    found = v.metrics(record, None, p)
    assert [name for name, _ in found[2:]] == [SORTINO, CVAR]


def test_a_month_is_filled_by_its_size_and_its_sign():
    assert h.cell(None) == h.Cell("", "")
    assert h.cell(0.0) == h.Cell("·", "text-slate-500")
    assert h.cell(0.004) == h.Cell("0.4%", f"{h.FLAT} {h.INK}")
    assert h.cell(0.005).style == f"{h.RISE[0]} {h.INK}"
    assert h.cell(0.02).style == f"{h.RISE[1]} {h.INK}"
    assert h.cell(0.05).style == f"{h.RISE[2]} {h.INK}"
    assert h.cell(-0.005).style == f"{h.FALL[0]} {h.INK}"
    assert h.cell(-0.0499).style == f"{h.FALL[1]} {h.INK}"
    assert h.cell(-0.2) == h.Cell("-20.0%", f"{h.FALL[2]} {h.INK}")


def test_the_heat_table_has_a_row_for_each_year():
    assert h.heat(None) == []
    p = part("t", _series([0.01, -0.02, 0.03, 0.01]))
    (year, cells, total), *_ = h.heat(p)
    assert year == p.years[0][0] and len(cells) == 12 and total == h.cell(p.years[0][2])


def test_the_view_gathers_every_part():
    page = v.view(RECORD, _kept(), None, None)
    assert page["badge"].source == v.VOLUME and len(page["rows"]) == 8
    assert page["verdict_checks"][0].name == "deflated Sharpe ratio" and page["warnings"] == []
    assert page["backtest_heat"] == [] and page["paper_heat"] == []
    assert v.view(None, _kept(), None, None)["verdict_checks"][0].name == "StepM"
    assert v.view(None, None, None, None)["verdict_checks"] == []
    p = part("t", RECORD.series)
    assert [name for name, _ in v.view(RECORD, None, p, None)["metrics"]][-2:] == [SORTINO, CVAR]
    traded = v.view(RECORD, None, None, p)
    assert traded["paper_heat"] == h.heat(p) != [] and traded["backtest_heat"] == []
    ran = v.view(RECORD, None, p, None)
    assert ran["backtest_heat"] == h.heat(p) != [] and ran["paper_heat"] == []
    kept_long, _, _ = _mostly_cash()
    assert v.view(None, kept_long, None, None)["monte_carlo"] is not None


def test_a_metric_has_one_label_and_one_format():
    assert labels.label("dsr") == "Deflated Sharpe ratio" and labels.label("odd one") == "Odd one"
    assert labels.text("costs", 0.0123, 0.001) == "1.2% ± 0.1%"
    assert (
        labels.text("odd", 1.234567) == "1.235"
        and labels.text("min track record", 1323.2) == "1,323"
    )
    assert labels.text("excess after tax", -0.000467) == "-0.047%"
    assert labels.text("LTCM and Russia: drawdown", 0.008095) == "0.8%"
    assert labels.text("Covid: mean return", 0.0001) == "0.010%"
    assert labels.text("x: share", 0.25) == "25.0%" and labels.text("x: Sortino", 1.234) == "1.23"
    assert labels.text("x: return", 0.1) == "10.0%" and labels.text("days to exit", 0.17) == "0.17"
    assert labels.text("days to exit", math.inf) == "∞" and labels.text("odd", -math.inf) == "−∞"
    assert labels.text("odd", math.nan) == "—"
    assert labels.label("time in market") == "Time in market"
    assert labels.text("time in market", 0.0306) == "3.1%"
    assert labels.label("capital efficiency") == "Capital efficiency"
    assert labels.text("capital efficiency", 0.384) == "+38.4%"
    assert labels.text("capital efficiency", -0.05) == "-5.0%"
    assert labels.text("capital efficiency", 0.384, 0.012) == "+38.4% ± 1.2%"
    rising = labels.summary([0.1, 0.1], 2.0)
    assert rising["max drawdown"] == 0.0 and rising["a year"] == pytest.approx(0.1)
    assert rising["total"] == pytest.approx(0.21)
    with pytest.raises(ValueError, match="at least one return over a positive span"):
        labels.summary([0.01], 0.0)


def test_the_summary_s_sortino_ratio_charges_only_the_losses():
    returns = [0.1, -0.05, 0.02, -0.01]
    down = math.sqrt((0.05**2 + 0.01**2) / 4)  # over all four periods
    got = labels.summary(returns, 2.0)
    assert got["sortino"] == pytest.approx(0.015 / down * eta(2, lag1(returns)))  # #2745
    assert got["volatility"] == pytest.approx(statistics.pstdev(returns) * math.sqrt(2))
    assert math.isnan(labels.summary([0.01, 0.02], 1.0)["sortino"])  # no loss, no ratio
    assert labels.summary([0.01, 0.02], 1.0)["max drawdown"] == 0.0  # no fall from a peak


def test_a_short_backtest_still_takes_its_sortino_ratio_from_its_series():
    kept, series = _with_series()
    half = Recorded(dict(kept.record) | {"end": "2020-07-02T05:00:00+00:00"}, True)
    years = 182 / 365.25
    mine = labels.summary([r[1] for r in series], years)["sortino"]
    assert {t.label: t for t in v.tiles(None, half)}["Sortino ratio"].value == f"{mine:+.2f}"
    no_span = Recorded(dict(kept.record) | {"end": kept.record["start"]}, True)
    assert {t.label: t for t in v.tiles(None, no_span)}["Sortino ratio"].value == "—"


def test_the_dsr_tile_shows_two_places():
    precise = Evaluation("strategies", "s", RECORD.at, RECORD.start, RECORD.end, 3,
                         {"dsr": Estimate(0.9712)}, (), "rejected", RECORD.series)  # fmt: skip
    assert {t.label: t for t in v.tiles(precise, None)}["Deflated Sharpe ratio"].value == "0.97"


def test_the_ratios_are_over_the_bills_and_cash_has_none():
    bills = [0.0002, 0.0001, 0.0003, 0.0002, 0.0001, 0.0002]
    assert math.isnan(labels.summary(bills, 1.0, bills)["sharpe"])  # cash over the bills: "—"
    assert math.isnan(labels.summary(bills, 1.0, bills)["sortino"])
    noise = [0.001, -0.002, 0.0015, -0.0005, 0.002, -0.001]
    paid = [b + 0.0004 + n for b, n in zip(bills, noise, strict=True)]
    excess = [0.0004 + n for n in noise]
    want = statistics.fmean(excess) / statistics.pstdev(excess) * eta(6, lag1(excess))
    assert labels.summary(paid, 1.0, bills)["sharpe"] == pytest.approx(want)
    assert labels.summary(paid, 1.0)["sharpe"] > want  # over 0, it counts the bills as edge
    assert labels.summary(paid, 1.0, bills)["volatility"] == pytest.approx(
        statistics.pstdev(paid) * math.sqrt(6)
    )  # the volatility stays the raw returns'


def test_the_benchmark_is_named_on_the_tiles_and_under_them():
    from types import SimpleNamespace

    assert v.benchmark(None)[0] == v.HOLD
    assert v.benchmark(SimpleNamespace(benchmark="cash")) == (
        "Cash",
        "Cash is the benchmark: three-month Treasury bills.",
    )
    assert v.benchmark(SimpleNamespace(benchmark="SPY")) == (
        "SPY",
        "SPY, bought and held, is the benchmark.",
    )
    tiles = v.tiles(None, _kept(), "Cash")
    assert tiles[0].note == "Cash: +20.0%"
    shown = v.view(None, _kept(), None, None, SimpleNamespace(benchmark="cash"))
    assert shown["benchmark_note"].startswith("Cash is the benchmark")
    assert shown["tiles"][0].note.startswith("Cash: ")
    assert v.view(None, _kept(), None, None)["tiles"][0].note.startswith("Buy and hold: ")


def test_a_per_period_ratio_is_shown_a_year():
    assert labels.periods_a_year(365, "2020-01-01T00:00:00+00:00", "2021-01-01T00:00:00+00:00") \
        == pytest.approx(365 / (366 / 365.25))  # fmt: skip
    assert (
        labels.periods_a_year(3, "2020-01-01T00:00:00+00:00", "2020-01-01T12:00:00+00:00") is None
    )
    assert labels.yearly("sharpe, excess", 0.05, 0.01, 100.0) == (
        "Sharpe ratio over the bill rate, a year",
        "0.50 ± 0.10",
    )
    assert labels.yearly("sharpe", 0.05, None, None) == ("Sharpe ratio, a period", "0.05")
    assert labels.yearly("costs", 0.01, None, 100.0) == ("Costs, as a share of capital", "1.0%")
    record = Evaluation("strategies", "s", RECORD.at, RECORD.start, RECORD.end, 2,
                        {"sharpe": Estimate(0.05, 0.01)}, (), "rejected",
                        RECORD.series)  # fmt: skip
    per_year = labels.periods_a_year(4, RECORD.start, RECORD.end)
    assert v.metrics(record, None)[0] == labels.yearly("sharpe", 0.05, 0.01, per_year)
    bare = Evaluation("strategies", "s", RECORD.at, RECORD.start, RECORD.end, 2,
                      {"sharpe": Estimate(0.05)}, (), "rejected")  # fmt: skip
    assert v.metrics(bare, None) == [("Sharpe ratio, a period", "0.05")]  # no series: no year


def test_a_cash_benchmark_s_strategy_shows_its_sharpe_ratio_over_the_bills():
    from open_familyoffice import backtests, units

    registry = units.load()
    unit = registry.strategies["time-series-momentum-long-nofut"]
    kept = backtests.load(unit, registry=registry)
    shown = {t.label: t for t in v.view(None, kept, None, None, unit)["tiles"]}
    # +0.79 before #1348, +0.45 before #2292, +0.46 before #2314, +0.50 before #2729,
    # +0.49 before #2745.
    # +0.51 before the family rerun of draw-1218233234 (#3569).
    # +0.52 before #4821: USDJPY's stray weekend bar moved the sizes of December 2026.
    assert shown["Sharpe ratio"].value == "+0.51"
    assert shown["Sharpe ratio"].note == "Cash: —"  # +14.43 before


def _mostly_cash(bills=True):
    """A record of a strategy that earns the bills and a little more, against cash (#1534)."""
    noise = random.Random(0)
    days = [f"2020-01-{1 + k:02d}T00:00:00+00:00" for k in range(28)]
    paid = [0.0002 + 0.00001 * (k % 3) for k in range(len(days))]  # the bills vary a little
    series = [[t, b + noise.gauss(0.00001, 0.0003), b] for t, b in zip(days, paid, strict=True)]
    raw = {"total": 0.05, "a year": 0.05, "volatility": 0.005, "sharpe": 9.9, "sortino": 9.9,
           "max drawdown": -0.01}  # fmt: skip
    record = {"run": "2026-11-29T12:00:00+00:00", "start": days[0], "end": days[-1],
              "periods": len(days), "verdict": "rejected", "checks": [], NET: raw,
              BENCHMARK: raw, "metrics": {}, "series": series}  # fmt: skip
    return Recorded(record | ({"bills": paid} if bills else {}), True), series, paid


def test_the_ratios_are_over_the_bills_not_the_table_s_raw_ones():
    kept, series, paid = _mostly_cash()
    years = 27 / 365.25
    want = labels.summary([r[1] for r in series], years, paid)
    shown = {t.label: t for t in v.tiles(None, kept, "Cash", cash=True)}
    # The stored table's raw ratios (+9.90) lose to the series' over the bills.
    assert shown["Sharpe ratio"] == v.Tile("Sharpe ratio", f"{want['sharpe']:+.2f}", "Cash: —")
    assert shown["Sortino ratio"].value == f"{want['sortino']:+.2f}"
    assert abs(want["sharpe"]) < 9.9 / 2  # far from the raw one
    assert shown["A year"].value == "+5.0%"  # the table's other numbers still win


def test_a_cash_benchmark_s_column_is_the_bills_when_the_record_has_none():
    kept, series, paid = _mostly_cash(bills=False)
    with_bills, _, _ = _mostly_cash()
    years = 27 / 365.25
    # A betting record keeps no bills, but its cash benchmark's returns are the bills.
    want = labels.summary([r[1] for r in series], years, [r[2] for r in series])
    shown = {t.label: t for t in v.tiles(None, kept, "Cash", cash=True)}
    assert shown["Sharpe ratio"] == v.Tile("Sharpe ratio", f"{want['sharpe']:+.2f}", "Cash: —")
    page = v.view(None, kept, None, None, SimpleNamespace(benchmark="cash"))
    assert page["over_bills"] is True
    assert page["tiles"] == v.tiles(None, with_bills, "Cash", cash=True)


def test_a_record_with_no_bills_says_its_ratios_are_raw():
    kept, series, _ = _mostly_cash(bills=False)
    shown = {t.label: t for t in v.tiles(None, kept)}
    years = 27 / 365.25
    raw = labels.summary([r[1] for r in series], years)
    assert shown["Sharpe ratio"].value == "+9.90"  # the table's own, raw
    assert shown["Sharpe ratio"].note.endswith(f" ({v.RAW})")
    assert shown["Sortino ratio"].note.endswith(f" ({v.RAW})")
    assert not shown["A year"].note.endswith(f" ({v.RAW})")
    assert raw["sharpe"] > 0
    assert v.view(None, kept, None, None)["over_bills"] is False
    assert v.view(None, None, None, None)["over_bills"] is False
    # A table with no series: its ratios are over the bills only when the record has bills.
    bare = Recorded({k: x for k, x in kept.record.items() if k != "series"}, True)
    assert v.view(None, bare, None, None)["over_bills"] is False
    paid = Recorded(bare.record | {"bills": [0.0001]}, True)  # written over its bills (#1348)
    assert v.view(None, paid, None, None)["over_bills"] is True


def test_an_evaluation_with_a_cash_benchmark_is_over_its_column():
    _, series, _ = _mostly_cash()
    rows = tuple((t, r, b) for t, r, b in series)
    ev = Evaluation("strategies", "s", RECORD.at, rows[0][0], rows[-1][0], 1, {}, (),
                    "rejected", rows)  # fmt: skip
    years = 27 / 365.25
    want = labels.summary([r[1] for r in rows], years, [r[2] for r in rows])
    page = v.view(ev, None, None, None, SimpleNamespace(benchmark="cash"))
    assert page["over_bills"] is True
    shown = {t.label: t for t in page["tiles"]}
    assert shown["Sharpe ratio"] == v.Tile("Sharpe ratio", f"{want['sharpe']:+.2f}", "Cash: —")
    raw = v.view(ev, None, None, None)
    assert raw["over_bills"] is False
    # An evaluation that keeps its bills is over them, whatever its benchmark (#1348).
    paid = v.view(replace(ev, bills=tuple(r[2] for r in rows)), None, None, None)
    assert paid["over_bills"] is True
    shown = {t.label: t for t in paid["tiles"]}
    assert shown["Sharpe ratio"] == v.Tile(
        "Sharpe ratio", f"{want['sharpe']:+.2f}", "Buy and hold: —"
    )
    assert {t.label: t for t in raw["tiles"]}["Sharpe ratio"].note.endswith(f" ({v.RAW})")


def test_in_market_serialization_view_and_site_rendering():
    from pathlib import Path

    from jinja2 import Environment, FileSystemLoader

    from open_familyoffice.evaluation import exposure_benchmark as eb
    from open_familyoffice.evaluation import in_market as im
    from open_familyoffice.site import tearsheet_members as tm

    assert tm.in_market_recorded({}) == {}
    assert tm.in_market_kept({}) == {}
    assert tm.in_market_of(None, None) == {}
    assert tm.in_market_view({}) is None
    assert tm.in_market_view({"periods": 0}) is None
    assert tm._fmt_pair(None, "{:.2f}") == "—"
    assert tm._fmt_pair([0.5, None], "{:.2f}") == "0.50"

    metrics = {
        im.IN_PERIODS: Estimate(40.0),
        im.IN_RETURN: Estimate(0.0045, 0.0012),
        im.IN_BENCH_RETURN: Estimate(0.0005, 0.0010),
        im.IN_EXCESS: Estimate(0.0040, 0.0009),
        im.IN_SHARPE: Estimate(0.32, 0.16),
        im.IN_BENCH_SHARPE: Estimate(0.05, 0.16),
        im.IN_SHARPE_DIFF: Estimate(0.27, 0.14),
        im.IN_PSR: Estimate(0.975),
        eb.NULL_PCT: Estimate(0.992),
        eb.NULL_P: Estimate(0.009),
    }
    pool_ok = Check(im.POOL_CHECK, True, "qualifies for the shared pool (40 in-market periods)")
    ev = Evaluation(
        "strategies", "s", RECORD.at, RECORD.start, RECORD.end, 1, metrics, (pool_ok,), "rejected"
    )
    # Volume Evaluation and JSON dict forms serialize identically.
    rec_ev = tm.in_market_of(ev, None)
    rec_dict = tm.in_market_kept(ev.to_dict()["metrics"], ev.to_dict()["checks"])
    assert rec_dict == {im.SECTION: rec_ev}
    saved = Recorded(rec_dict, True)
    assert tm.in_market_of(None, saved) == rec_ev

    shown = tm.in_market_view(rec_ev, "Buy and hold")
    assert shown is not None
    assert tm.in_market(ev, None, "Buy and hold") == shown
    assert tm.in_market(None, None, "Buy and hold") is None
    assert shown["periods"] == "40"
    assert shown["rows"][0]["strategy"] == "+0.450% ± 0.120%"
    assert shown["rows"][0]["benchmark"] == "+0.050% ± 0.100%"
    assert shown["rows"][0]["diff"] == "+0.400% ± 0.090%"
    assert shown["rows"][1]["label"] == "Sharpe ratio over bills (n = 40)"
    assert shown["rows"][1]["strategy"] == "+0.32 ± 0.16"
    assert shown["rows"][1]["benchmark"] == "+0.05 ± 0.16"
    assert shown["rows"][1]["diff"] == "+0.27 ± 0.14"
    assert shown["null"] == {"percentile": "99.2%", "p_value": "0.009"}
    assert shown["psr"] == "0.975"
    assert shown["line"] == (
        "In the market on 40 period(s). Exposure-matched null: 99.2% percentile (p = 0.009). "
        "Pool candidate."
    )

    # site._tearsheet passes the unit's benchmark name ("Cash") to in_market.
    from open_familyoffice.site import site

    cash_unit = SimpleNamespace(
        id="s", benchmark="cash", tickers=(), datasets=(), reads=(), horizon="daily",
        parameters={}, rule={}, leverage=1.0, model=None, passive=None, fill=AT_CLOSE,
    )  # fmt: skip
    page_parts = site._tearsheet("strategies", cash_unit, None, Path("/nonexistent"), None)
    assert page_parts["in_market"] is None
    import json
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        rec_file = Path(tmp) / "s.json"
        rec_file.write_text(
            json.dumps(
                {
                    "run": "2026-12-07T00:00:00+00:00",
                    "start": "2024-01-01T00:00:00+00:00",
                    "end": "2025-01-01T00:00:00+00:00",
                    "periods": 40,
                    "verdict": "rejected",
                    "checks": [],
                    NET: SIDE,
                    BENCHMARK: HOLD,
                    "metrics": {},
                    im.SECTION: rec_ev,
                }
            )
        )
        got_parts = site._tearsheet("strategies", cash_unit, None, Path(tmp), None)
        assert got_parts["in_market"] is not None
        assert got_parts["in_market"]["against"] == "Cash"

    # Non-qualifying run formats "Not a pool candidate." and renders without the badge.
    not_pool = tm.in_market_view(
        rec_ev | {"pool_candidate": {"passed": False, "reason": "does not qualify"}}, "Cash"
    )
    assert not_pool is not None and "Not a pool candidate." in not_pool["line"]
    # Minimal in-market data without null or pool-candidate fields omits both cleanly.
    minimal = tm.in_market_view({"periods": 5, "return": [0.01, 0.002]}, "Cash")
    assert minimal is not None
    assert minimal["null"] is None and minimal["pool_candidate"] is None
    assert minimal["line"] == "In the market on 5 period(s)."

    # Render the tearsheet template to verify the secondary badge and in-market section.
    env = Environment(
        loader=FileSystemLoader(Path(__file__).parents[1] / "templates"), autoescape=True
    )
    tmpl = env.from_string(
        '{% from "_tearsheet.html" import verdict_badge, stat_tiles with context %}'
        "{{ verdict_badge() }}{{ stat_tiles() }}"
    )
    base_ctx = {
        "badge": v.Badge("rejected", v.VOLUME, "7 Dec 2026, 00:00 UTC"),
        "recorded": None,
        "unit_paper": None,
        "failure": None,
        "tiles": [],
        "benchmark_note": "",
        "over_bills": True,
        "factors": None,
        "root": "../",
    }
    html_pass = tmpl.render(**base_ctx, in_market=shown)
    assert "Pool candidate</span>" in html_pass
    assert "In the market" in html_pass
    assert "Sharpe ratio over bills (n = 40)" in html_pass
    assert "+0.32 ± 0.16" in html_pass
    assert "99.2% percentile (p = 0.009)" in html_pass
    html_fail = tmpl.render(**base_ctx, in_market=not_pool)
    assert "Pool candidate</span>" not in html_fail
    assert "Not a pool candidate." in html_fail


def test_a_record_s_ratios_are_annualised_at_its_own_autocorrelation():
    """η(q) at the record's ρ̂₁, and √q for a record from before #2745 (#2745)."""
    per_year = labels.periods_a_year(4, RECORD.start, RECORD.end)
    with_rho = Evaluation("strategies", "s", RECORD.at, RECORD.start, RECORD.end, 2,
                          {"sharpe": Estimate(0.05, 0.01), "autocorrelation": Estimate(0.3)},
                          (), "rejected", RECORD.series)  # fmt: skip
    assert v.metrics(with_rho, None)[0] == labels.yearly("sharpe", 0.05, 0.01, per_year, 0.3)
    assert v.metrics(with_rho, None)[0] != labels.yearly("sharpe", 0.05, 0.01, per_year)
    assert labels.yearly("sharpe", 0.05, None, 252.0, 0.3)[1] == f"{0.05 * eta(252.0, 0.3):.2f}"


def test_group_warnings_separates_unique_and_repeated_warnings():
    assert v.group_warnings([]) == ([], [])
    only_one = [v.Shown("survivorship", True, "Keeps delisted", "#231")]
    assert v.group_warnings(only_one) == (only_one, [])

    items = [
        v.Shown("bad tick", False, "AAA bar 1 moved +5.0%", "#439"),
        v.Shown("survivorship", False, "Reads yahoo-finance", "#231"),
        v.Shown("data quality", True, "AAA clean", "#441"),
        v.Shown("bad tick", False, "AAA bar 2 moved -6.0%", "#439"),
        v.Shown("data quality", False, "BBB 1 suspect move", "#441"),
        v.Shown("data quality", True, "CCC clean", "#441"),
        v.Shown("trading speed", True, "Within limit", "#391"),
        v.Shown("clear group", True, "First clear", "#100"),
        v.Shown("clear group", True, "Second clear", "#100"),
        v.Shown("mixed issues", False, "First", "#10"),
        v.Shown("mixed issues", False, "Second", "#20"),
        v.Shown("no issue", False, "First none", None),
        v.Shown("no issue", False, "Second none", None),
    ]
    unique, groups = v.group_warnings(items)
    assert [w.name for w in unique] == ["survivorship", "trading speed"]
    assert [g.name for g in groups] == ["bad tick", "data quality", "clear group",
                                        "mixed issues", "no issue"]  # fmt: skip

    bt, dq, cg, mi, ni = groups
    assert bt.count == 2 and bt.flagged == 2 and bt.clear == 0 and bt.passed is False
    assert bt.issue == "#439" and bt.summary == "2 warnings"
    assert [i.reason for i in bt.items] == ["AAA bar 1 moved +5.0%", "AAA bar 2 moved -6.0%"]

    assert dq.count == 3 and dq.flagged == 1 and dq.clear == 2 and dq.passed is False
    assert dq.issue == "#441" and dq.summary == "1 warning, 2 clear (3 total)"

    assert cg.count == 2 and cg.flagged == 0 and cg.clear == 2 and cg.passed is True
    assert cg.issue == "#100" and cg.summary == "2 clear"

    assert mi.issue is None and mi.summary == "2 warnings"
    assert ni.issue is None

    two_bad = v.WarningGroup("dq", (v.Shown("dq", False, "A", "#441"),
                                    v.Shown("dq", False, "B", "#441"),
                                    v.Shown("dq", True, "C", "#441")), "#441")  # fmt: skip
    assert two_bad.summary == "2 warnings, 1 clear (3 total)"

    # Thousands separators apply across all three summary formats.
    many_bad = v.WarningGroup("bt", (v.Shown("bt", False, "X", "#439"),) * 1000, "#439")
    many_ok = v.WarningGroup("dq", (v.Shown("dq", True, "X", "#441"),) * 1000, "#441")
    many_mix = v.WarningGroup("dq", many_bad.items + many_ok.items, "#441")
    assert many_bad.summary == "1,000 warnings"
    assert many_ok.summary == "1,000 clear"
    assert many_mix.summary == "1,000 warnings, 1,000 clear (2,000 total)"


def test_view_exposes_grouped_warnings_and_renders_collapsible_controls():
    from pathlib import Path

    from jinja2 import Environment, FileSystemLoader

    ev_checks = (
        Check("StepM", False, "does not reject it"),
        Check("survivorship", False, f"{WARNING} (#231): reads yahoo-finance"),
        Check("bad tick", False, f"{WARNING} (#439): AAA bar 1 moved +5.0%"),
        Check("bad tick", False, f"{WARNING} (#439): AAA bar 2 moved -6.0%"),
        Check("data quality", True, f"{WARNING} (#441): AAA clean"),
        Check("data quality", True, f"{WARNING} (#441): BBB clean"),
    )
    ev = Evaluation(
        "strategies", "s", RECORD.at, RECORD.start, RECORD.end, 1, {}, ev_checks, "rejected"
    )
    page = v.view(ev, None, None, None)
    assert [c.name for c in page["verdict_checks"]] == ["StepM"]
    assert [w.name for w in page["warnings"]] == ["survivorship"]
    assert [g.name for g in page["warning_groups"]] == ["bad tick", "data quality"]
    assert v.view(None, None, None, None)["warning_groups"] == []

    env = Environment(
        loader=FileSystemLoader(Path(__file__).parents[1] / "templates"), autoescape=True
    )
    tmpl = env.from_string(
        '{% from "_tearsheet.html" import evidence with context %}{{ evidence() }}'
    )
    base = {"backtest": None, "recorded": None, "paper": None, "read_at": None, "root": "../"}
    html = tmpl.render(**(base | page))
    assert "The verdict's checks" in html and "StepM" in html
    assert "Survivorship" in html and "Reads yahoo-finance" in html
    assert html.index("Reads yahoo-finance") < html.index("<details")
    assert "Bad tick" in html and "2 warnings (#439)" in html
    assert "Data quality" in html and "2 clear (#441)" in html
    assert "Read more" in html and "Hide" in html
    assert "AAA bar 1 moved +5.0%" in html and "AAA bar 2 moved -6.0%" in html

    # A page with only repeated warnings still renders the Checks and Warnings headings.
    repeated_only = Evaluation(
        "strategies", "s", RECORD.at, RECORD.start, RECORD.end, 1, {}, ev_checks[2:4], "rejected"
    )
    only_html = tmpl.render(**(base | v.view(repeated_only, None, None, None)))
    assert ">Checks</h2>" in only_html and ">Warnings</h3>" in only_html
    assert "The verdict's checks" not in only_html
    assert "2 warnings (#439)" in only_html
