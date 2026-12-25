"""The tearsheet on the strategy and portfolio pages (#236)."""

# Reads data: site, tests/fixtures

import json
import math
import re
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from labinacan.site import build as site_build

from open_familyoffice import backtests
from open_familyoffice.charts.trades import MARKED
from open_familyoffice.costs.costs import CHECKED, VENUES, CostModel
from open_familyoffice.evaluation.evaluation import Check, Estimate, Evaluation
from open_familyoffice.evaluation.harness import Settings, evaluate
from open_familyoffice.evaluation.stats.metrics import (
    cvar,
    eta,
    lag1,
    max_drawdown,
    psr,
    sharpe,
    sortino,
)
from open_familyoffice.site import site
from open_familyoffice.site.labels import periods_a_year
from open_familyoffice.site.tearsheet import (
    SORTINO,
    backtest,
    equity,
    numbers,
    paper,
    paper_benchmark,
    paper_market,
    part,
    recorded,
    underwater_chart,
    years,
)
from open_familyoffice.store.store import Store
from tests.test_harness import _hold, _registry, _walk
from tests.test_units import STRATEGY, _write, root  # noqa: F401  (root is a fixture)

TEMPLATES = Path(__file__).parents[1] / "templates"
FREE = CostModel("free", lambda _p, _q, _m: 0.0, "https://example.org/", "2026-01-01", CHECKED)
T0 = datetime(2026, 1, 30, tzinfo=UTC)


def equity_chart(*args, **kwargs):
    """The equity chart's SVG alone, without the data for the site's script (#2758)."""
    return equity(*args, **kwargs)[0]


def _series(returns, bench=None):
    bench = bench or [0.0] * len(returns)
    return [((T0 + timedelta(days=i)).isoformat(), r, b)
            for i, (r, b) in enumerate(zip(returns, bench, strict=True))]  # fmt: skip


def _record(series, unit="pair"):
    return Evaluation("strategies", unit, "2026-03-01T00:00:00+00:00", series[0][0],
                      series[-1][0], 2, {"dsr": Estimate(0.97), "costs": Estimate(0.01, 0.002)},
                      (Check("deflated Sharpe ratio", True, "DSR 0.970"),), "candidate",
                      tuple(series))  # fmt: skip


def _ledger(prices):
    return [{"at": (T0 + timedelta(days=i)).isoformat(), "targets": {"AAA": 1.0},
             "prices": {"AAA": p}} for i, p in enumerate(prices)]  # fmt: skip


def test_the_numbers_come_from_the_metrics():
    returns = [0.01, -0.02, 0.03, 0.01, 0.0, 0.02]
    rows = dict(numbers(returns))
    sr = sharpe(returns)
    assert rows["Sharpe ratio, a period"] == f"{sr.value:.3f} ± {sr.se:.3f}"
    assert rows["PSR, against 0"] == f"{psr(returns):.3f}"
    assert rows["Maximum drawdown"] == f"{max_drawdown(returns):.1%}"
    labels = [label for label, _ in numbers(returns)]
    dd_at = labels.index("Maximum drawdown")
    assert labels[dd_at + 1 : dd_at + 5] == [
        "Alternative paths: median drawdown",
        "Alternative paths: 5% worst drawdown",
        "Alternative paths: end below start",
        "Alternative paths: ruin (>50% drawdown)",
    ]
    assert rows["CVaR, worst 5% of periods"] == f"{cvar(returns):.2%}"
    so = sortino(returns)
    assert rows["Sortino ratio, a period"] == f"{so.value:.3f} ± {so.se:.3f}"
    assert int(rows["Returns needed to tell it from 0 (MinTRL)"]) > 0
    assert "Returns needed to tell it from 0 (MinTRL)" not in dict(numbers([-0.01, 0.0, -0.02]))


def test_years_compound_each_month_and_the_year():
    times = ["2025-12-31T00:00:00+00:00", "2026-01-02T00:00:00+00:00",
             "2026-01-05T00:00:00+00:00", "2026-03-01T00:00:00+00:00"]  # fmt: skip
    rows = years(times, [0.1, 0.1, -0.5, 0.2])
    assert rows[0] == (2025, (None,) * 11 + (pytest.approx(0.1),), pytest.approx(0.1))
    year, months, total = rows[1]
    assert year == 2026 and months[0] == pytest.approx(1.1 * 0.5 - 1) and months[1] is None
    assert months[2] == pytest.approx(0.2) and total == pytest.approx(1.1 * 0.5 * 1.2 - 1)


def test_a_part_needs_three_returns_and_draws_two_charts():
    assert part("T", _series([0.01, 0.02])) is None
    p = part("The backtest", _series([0.01, -0.02, 0.03], [0.0, 0.01, 0.0]))
    assert p.start == T0.isoformat() and p.end == (T0 + timedelta(days=2)).isoformat()
    assert p.equity.startswith("<svg")
    assert "<title>In 2026: The backtest. It ends at 1.02" in p.equity
    assert "<title>In 2026: Drawdown over time." in p.underwater
    assert "Deepest fall from a peak: 2.0%" in p.underwater
    flat = part("Flat", _series([0.0, 0.0, 0.0]))
    assert "ends at 1.00" in flat.equity
    assert flat.numbers == (("Every return", "0.00%: no spread, so no ratio"),)


def test_the_backtest_part_has_only_the_numbers_of_its_returns():
    assert backtest(None) is None
    no_series = Evaluation("strategies", "s", "2026-03-01T00:00:00+00:00",
                           "2026-01-01T00:00:00+00:00", "2026-02-01T00:00:00+00:00", 1, {}, (),
                           "rejected")  # fmt: skip
    assert backtest(no_series) is None
    p = backtest(_record(_series([0.01, -0.02, 0.03, 0.01])))
    assert p.numbers[0][0] == "Sharpe ratio, a year"
    assert not any("Record" in name for name, _ in p.numbers)
    assert "<title>In 2026: The backtest, net of costs." in p.equity


def test_the_paper_part_replays_the_ledger_through_the_harness():
    assert paper(_ledger([100.0]), FREE) is None
    p = paper(_ledger([100.0, 110.0, 99.0, 108.9]), FREE)
    assert p is not None and p.numbers[0][0] == "Sharpe ratio, a year"
    m, policy = paper_market(_ledger([100.0, 110.0]))
    assert m.closes["AAA"][T0] == 100.0 and policy(T0, {}) == {"AAA": 1.0}
    empty = [{"at": (T0 + timedelta(days=i)).isoformat(), "targets": {}, "prices": {}}
             for i in range(4)]  # fmt: skip
    assert paper(empty, FREE) is None


def _dtb3(percent):
    """A DTB3 line dated long before T0, public from then, at ``percent`` a year."""
    return [{"time": "2025-01-02T00:00:00+00:00", "values": {"value": percent},
             "seen_at": "2025-01-03T00:00:00+00:00"}]  # fmt: skip


def _flat(days):
    return [{"at": (T0 + timedelta(days=i)).isoformat(), "targets": {}, "prices": {}}
            for i in range(days)]  # fmt: skip


def test_a_ledger_in_cash_earns_the_bill_rate_and_shows_its_excess_ratio():
    p = paper(_flat(4), FREE, _dtb3(3.6))
    assert p is not None
    one_day = 3.6 / 100 / 360
    assert p.years[0][2] == pytest.approx((1 + one_day) ** 3 - 1)  # three days of bills
    assert p.numbers[0] == ("Sharpe ratio over the bill rate, a year", "0.00")
    assert p.numbers[1][0] == "Every return"  # a constant return: no ratio of its own


def test_with_no_bill_rate_idle_cash_earns_nothing_and_no_excess_row():
    assert paper(_flat(4), FREE) is None
    p = paper(_ledger([100.0, 110.0, 99.0, 108.9]), FREE)
    assert all(label != "Sharpe ratio over the bill rate, a year" for label, _ in p.numbers)


def test_a_held_position_earns_nothing_on_cash():
    prices = [100.0, 110.0, 99.0, 108.9]
    with_bills = paper(_ledger(prices), FREE, _dtb3(5.0))
    without = paper(_ledger(prices), FREE)
    assert with_bills.years == without.years  # fully invested: no idle share
    assert with_bills.numbers[0][0] == "Sharpe ratio over the bill rate, a year"
    assert with_bills.numbers[1:] == without.numbers
    assert with_bills.numbers[0][1] != without.numbers[0][1]  # less the bill rate, not raw


def test_the_paper_benchmark_buys_and_holds_the_ledger_s_tickers():
    m, _ = paper_market(_ledger([100.0, 110.0, 99.0]))
    assert paper_benchmark(m, FREE, 2) == pytest.approx([0.1, -0.1])
    empty, _ = paper_market(_flat(3))
    assert paper_benchmark(empty, FREE, 2) == [0.0, 0.0]


def test_a_ledger_action_without_a_price_is_refused():
    ledger = _ledger([100.0, 110.0])
    ledger[1]["prices"] = {}
    with pytest.raises(ValueError, match=re.escape("has no price for AAA")):
        paper_market(ledger)
    two = [{**line, "targets": {"AAA": 0.5, "BBB": 0.5}} for line in ledger]
    two[0]["prices"] = {"AAA": 100.0, "BBB": 10.0}
    with pytest.raises(ValueError, match=re.escape("has no price for AAA, BBB")):
        paper_market(two)


def _build(root, store, tmp_path):  # noqa: F811
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root, store),))
    return (out / "strategies" / "pair.html").read_text()


def test_a_unit_with_both_parts(root, tmp_path):  # noqa: F811
    store = Store(tmp_path / "store")
    store.evaluate(_record(_series([0.01, -0.02, 0.03, 0.01])))
    for line in _ledger([100.0, 110.0, 99.0, 108.9]):
        store.act("strategies", "pair", datetime.fromisoformat(line["at"]), line["targets"],
                  line["prices"])  # fmt: skip
    page = _build(root, tmp_path / "store", tmp_path)
    assert ">Candidate</span>" in page and "Evaluation on the Volume, 1 Mar 2026, 00:00 UTC" in page
    assert page.count("<svg") == 6 and ">Deflated Sharpe ratio</th>" in page
    assert '<span aria-hidden="true">✓</span> Passed' in page
    assert "No paper record yet" not in page and "No backtest" not in page


def test_a_unit_with_only_a_backtest_or_only_paper(root, tmp_path):  # noqa: F811
    store = Store(tmp_path / "store")
    store.evaluate(_record(_series([0.01, -0.02, 0.03, 0.01])))
    page = _build(root, tmp_path / "store", tmp_path)
    assert page.count("<svg") == 4 and "No paper record yet" in page
    other = Store(tmp_path / "other")
    for line in _ledger([100.0, 110.0, 99.0, 108.9]):
        other.act("strategies", "pair", datetime.fromisoformat(line["at"]), line["targets"],
                  line["prices"])  # fmt: skip
    page = _build(root, tmp_path / "other", tmp_path)
    assert page.count("<svg") == 2 and "No evaluation yet, so no verdict." in page
    assert "No backtest with its returns yet." in page


def test_a_unit_with_neither_or_with_no_store(root, tmp_path):  # noqa: F811
    for store in (None, tmp_path / "empty"):
        page = _build(root, store, tmp_path)
        assert "No evaluation yet" in page and "No paper record yet" in page
        assert "<svg" not in page and "were read from the store" not in page


def test_a_store_copied_from_the_volume_says_when_it_was_read(root, tmp_path):  # noqa: F811
    store = tmp_path / "copy"
    store.mkdir()
    (store / site.STORE_READ_AT).write_text("2026-11-28T14:00:00+00:00\n", encoding="utf-8")
    page = _build(root, store, tmp_path)
    assert "were read from the store on 28 Nov 2026, 14:00 UTC." in page
    assert site.STORE_READ_AT == "read_at.txt"


def test_a_malformed_record_stops_the_build(root, tmp_path):  # noqa: F811
    path = tmp_path / "store" / "evaluations" / "strategies" / "pair.jsonl"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"kind": "strategies"}) + "\n")
    with pytest.raises(ValueError, match="missing"):
        _build(root, tmp_path / "store", tmp_path)


def test_no_edge_looks_like_no_edge_on_the_page(root, tmp_path):  # noqa: F811
    """A random walk held through the harness: its page shows no paper-trade verdict."""
    reg, s = _registry(["AAA"])
    from open_familyoffice.units import Source

    e = evaluate(reg, {Source("prices", "AAA"): _walk(300, seed=4)}, s, _hold,
                 datetime(2022, 6, 1, tzinfo=UTC), Settings(VENUES["ibkr-us-stocks"]))  # fmt: skip
    store = Store(tmp_path / "store")
    from dataclasses import replace

    store.evaluate(replace(e, unit="pair"))
    page = _build(root, tmp_path / "store", tmp_path)
    assert ">Paper trade</span>" not in page and ">StepM</th>" in page
    assert '<span aria-hidden="true">✗</span> Failed' in page
    assert math.isfinite(e.metrics["sharpe"].value)


def test_the_build_reads_the_store_from_the_environment(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(site.build, "main", lambda argv, sections: seen.update(argv=argv))
    monkeypatch.setattr(site, "units_section", lambda store=None: seen.update(store=store))
    monkeypatch.setenv(site.STORE_ENV, str(tmp_path))
    site.main([])
    assert seen["store"] == tmp_path
    monkeypatch.delenv(site.STORE_ENV)
    site.main([])
    assert seen["store"] is None


FIXTURES = Path(__file__).parent / "fixtures" / "tearsheet"


@pytest.mark.parametrize(("name", "draw"), [
    ("equity.svg", lambda: equity_chart("A test", [0.1, -0.2, 0.05, 0.3], [0, 0.01, 0.02, -0.01])),
    ("equity-flat.svg", lambda: equity_chart("Flat", [0.0, 0.0, 0.0], [0.0, 0.0, 0.0])),
    ("underwater.svg", lambda: underwater_chart([0.1, -0.2, 0.05, 0.3])),
    ("underwater-flat.svg", lambda: underwater_chart([0.0, 0.0, 0.0])),
])  # fmt: skip
def test_the_charts_match_their_reviewed_drawings(name, draw):
    """The SVGs are stable text. Regenerate a fixture only after looking at the new drawing."""
    assert draw() == (FIXTURES / name).read_text()


def test_the_paper_part_is_titled_as_paper():
    p = paper(_ledger([100.0, 110.0, 99.0, 108.9]), FREE)
    assert "<title>In 2026: The paper record, net of costs." in p.equity


def test_a_chart_s_title_is_escaped_and_the_svg_is_markup():
    from markupsafe import Markup

    svg = equity_chart("<script>alert(1)</script>", [0.1, -0.2], [0.0, 0.01])
    assert isinstance(svg, Markup)
    assert "<script>" not in svg and "&lt;script&gt;" in svg
    assert isinstance(underwater_chart([0.1, -0.2]), Markup)
    template = Path(__file__).parents[1] / "templates" / "_tearsheet.html"
    assert "| safe" not in template.read_text()


def test_numbers_handles_a_varying_nonnegative_series_with_no_sortino():
    rows = dict(numbers([0.0, 0.0001, 0.0002, 0.0001, 0.0003]))
    assert rows["Sortino ratio, a period"] == "no return below 0"
    assert "Sharpe ratio, a period" in rows
    assert numbers([0.0]) == [("Every return", "0.00%: no spread, so no ratio")]


def test_the_ratios_are_a_year_s_and_over_the_bills():
    returns = [0.01, -0.02, 0.03, 0.01, 0.0, 0.02]
    bills = [0.001] * 6
    excess = [r - b for r, b in zip(returns, bills, strict=True)]
    rows = dict(numbers(returns, 252.0, bills))
    sr, so = sharpe(excess), sortino(excess)
    k = eta(252.0, lag1(excess))  # Lo's η(q), not √252 (#2745)
    assert k != pytest.approx(math.sqrt(252.0))
    assert rows["Sharpe ratio over the bill rate, a year"] == (
        f"{sr.value * k:.3f} ± {sr.se * k:.3f}")  # fmt: skip
    assert rows[SORTINO] == f"{so.value * k:.3f} ± {so.se * k:.3f}"
    assert rows["PSR, against 0"] == f"{psr(excess):.3f}"
    assert "Sharpe ratio, a year" in dict(numbers(returns, 252.0))  # no bills: over 0


def test_the_ratios_need_a_bill_for_each_return():
    with pytest.raises(ValueError):
        numbers([0.01, -0.02, 0.03], 252.0, [0.0, 0.0])


def test_the_paper_s_excess_ratio_is_a_year_s_over_its_whole_span():
    from open_familyoffice.costs import cash
    from open_familyoffice.site.labels import periods_a_year, yearly

    prices = [100.0, 101.0, 99.5, 102.0, 101.0, 103.5, 102.5, 104.0]
    p = paper(_ledger(prices), FREE, _dtb3(5.0))
    run_times = [(T0 + timedelta(days=i)).isoformat() for i in range(1, len(prices))]
    per_year = periods_a_year(len(run_times), run_times[0], run_times[-1])
    found = p.numbers[0]
    assert found[0] == "Sharpe ratio over the bill rate, a year"
    returns = [b / a - 1 for a, b in zip(prices, prices[1:], strict=False)]
    bills = [5.0 / 100 / 360] * len(returns)
    excess = cash.excess_sharpe(returns, bills)
    rho = lag1(cash.excess(returns, bills))
    assert rho != 0.0
    assert found == yearly("sharpe, excess", excess.value, excess.se, per_year, rho)


def test_a_series_that_earns_only_the_bills_has_no_ratio():
    bills = [0.0001, 0.0002, 0.0001, 0.0003, 0.0002]
    assert numbers(bills, 252.0, bills) == [
        ("Every return over the bills", "0.00%: no spread, so no ratio")
    ]
    shifted = [b + 2e-7 for b in bills]  # under the records' rounding: still none
    assert numbers(shifted, 252.0, bills)[0][0] == "Every return over the bills"


def test_each_member_keeps_its_colour_in_the_portfolio_s_order():
    from open_familyoffice.site.tearsheet_members import colours

    assert colours({"b": 2.0, "a": 0.5}) == {"b": "sm0", "a": "sm1"}  # the order, not the rank
    six = {f"s{i}": float(i) for i in range(6)}
    assert list(colours(six).values()) == [f"sm{i}" for i in range(6)]


def test_too_many_members_draw_grey_but_the_best_and_the_worst():
    from open_familyoffice.site.tearsheet_members import GREY, colours

    ends = {f"s{i}": e for i, e in enumerate([1.0, 3.0, 0.2, 1.1, 0.9, 1.2, 1.05])}
    found = colours(ends)
    assert (found["s1"], found["s2"]) == ("sm0", "sm1")
    assert [k for k, v in found.items() if v == GREY] == ["s0", "s3", "s4", "s5", "s6"]
    svg = equity_chart(
        "Many",
        [0.01, 0.02, -0.01],
        [0.0, 0.0, 0.0],
        {k: [e - 1, 0.0, 0.0] for k, e in ends.items()},
    )
    assert svg.count("line member swash") == 5 and svg.count("line member sm") == 2
    # The grey lines draw first, so that the coloured ones and the portfolio sit on top.
    assert svg.rindex("line member swash") < svg.index("line member sm") < svg.index("sc1 strong")


def test_a_portfolio_of_one_strategy_draws_one_member_line():
    svg = equity_chart("One", [0.1, -0.05, 0.02], [0.0, -0.5, 0.0], {"only": [0.2, -0.1, 0.1]})
    assert svg.count('class="line member') == 1 and "sm0" in svg
    assert '<circle class="fm0"' in svg
    assert "Its best strategy alone, only, ends at 1.19, and its worst, only, at 1.19." in svg
    assert "--m0:#f47230" in svg and "--m0:#e76624" in svg  # its light and dark colours
    # Benchmark below 1.0 moves downward on screen (not clamped at wealth=1).
    bench_path = re.search(r'<path class="line sneutral" d="([^"]+)"', svg).group(1)
    bench_ys = [float(p.split()[1]) for p in bench_path.lstrip("M").split("L")]
    assert bench_ys[2] > bench_ys[0]
    plain = equity_chart("None", [0.1, -0.05, 0.02], [0.0, 0.01, 0.0])
    assert "member" not in plain and "strong" not in plain and "--m0" not in plain
    ruined = equity_chart("Ruined", [-1.0, 0.0], [0.0, 0.0])
    assert "It ends at 0.00, and buy-and-hold at 1.00." in ruined


def test_a_long_legend_wraps_onto_more_rows():
    from open_familyoffice.site.tearsheet_members import legend_rows

    entries = [("fc1", "x" * 40)] * 4  # 290 pixels each
    assert [len(r) for r in legend_rows(entries)] == [2, 2]
    assert [len(r) for r in legend_rows([("fc1", "y" * 200)])] == [1]  # never an empty row
    exact = [("fc1", "z" * 10)] * 2  # 92 pixels each: they fill 184 exactly
    assert [len(r) for r in legend_rows(exact, width=184)] == [2]
    assert [len(r) for r in legend_rows(exact, width=183.9)] == [1, 1]
    names = {f"a-strategy-with-a-long-name-{i}": [0.01, 0.0, -0.01] for i in range(3)}
    one, two = (
        equity_chart("T", [0.0] * 3, [0.0] * 3),
        equity_chart("T", [0.0] * 3, [0.0] * 3, names),
    )
    assert _height(two) - _height(one) == 18  # one more legend row, and the panel moves down
    row_ys = sorted({float(y) for y in re.findall(r'<circle [^>]*cy="([0-9.]+)"', two)})
    assert row_ys == [82.0, 100.0]


def _height(svg):
    return int(re.search(r'height="(\d+)" role', svg).group(1))


def test_the_member_table_gives_each_member_s_numbers_then_the_portfolio_s():
    from open_familyoffice.site.tearsheet_members import table

    times = [(T0 + timedelta(days=i)).isoformat() for i in range(366)]
    a = [0.01 if i % 2 else -0.005 for i in range(366)]
    b = [0.002 if i % 3 else -0.003 for i in range(366)]
    mix = [0.5 * x + 0.5 * y for x, y in zip(a, b, strict=True)]
    found = table(times, mix, (), {"a": a, "b": b}, {"a": 0.5, "b": 0.5})
    first, second, whole = found.rows
    per_year = 366 / (365 / 365.25)
    assert (first.id, first.colour, first.swatch, whole.id, whole.swatch) == (
        "a",
        "sm0",
        "fm0",
        None,
        "fc1",
    )
    assert first.weight == "50.0%" and whole.weight == "100.0%"
    growth = math.prod(1 + r for r in a)
    assert first.a_year == f"{growth ** (per_year / 366) - 1:.1%}"
    assert first.sharpe == f"{sharpe(a).value * eta(per_year, lag1(a)):.2f}"
    assert first.drawdown == f"{max_drawdown(a):.1%}"
    import statistics

    assert first.correlation == second.correlation == f"{statistics.correlation(a, b):.2f}"
    assert whole.correlation == "—"
    assert first.contribution == f"{0.5 * statistics.fmean(a) * per_year:.1%}"
    assert whole.contribution == f"{statistics.fmean(mix) * per_year:.1%}"
    assert "--m0:#f47230" in found.css


def test_a_flat_member_has_no_ratio_and_no_correlation():
    from open_familyoffice.site.tearsheet_members import table

    times = [(T0 + timedelta(days=i)).isoformat() for i in range(10)]
    moving = [0.01, -0.01] * 5
    found = table(times, moving, (), {"flat": [0.0] * 10, "moving": moving},
                  {"flat": 0.5, "moving": 0.5})  # fmt: skip
    assert (found.rows[0].sharpe, found.rows[0].correlation) == ("—", "—")
    assert found.rows[1].correlation == "—"  # its only other member has no spread
    ruined = table(times, moving, (), {"gone": [-1.0] + [0.0] * 9}, {"gone": 1.0})
    assert ruined.rows[0].a_year == "-100.0%"


def test_no_member_table_without_members_a_year_or_today_s_holdings():
    from open_familyoffice.site.tearsheet_members import table

    times = [(T0 + timedelta(days=i)).isoformat() for i in range(3)]
    r = [0.01, -0.01, 0.02]
    assert table(times, r, (), {}, {}) is None
    assert table(times, r, (), {"a": r}, {"b": 1.0}) is None  # the holdings changed since
    assert table([T0.isoformat()] * 3, r, (), {"a": r}, {"a": 1.0}) is None  # no span
    assert table(times, r, (), {"a": r}, {"a": 1.0}) is not None


def test_the_backtest_part_draws_the_record_s_members():
    rows = _series([0.01, -0.02, 0.03, 0.01])
    record = replace(_record(rows), members={"a": (0.02, -0.01, 0.0, 0.01)})
    shown = backtest(record, {"a": 1.0})
    assert shown.members is not None and [m.id for m in shown.members.rows] == ["a", None]
    assert 'class="line member sm0"' in shown.equity
    assert backtest(_record(rows)).members is None  # a strategy's record has none


def test_a_weight_that_varies_has_no_contribution():
    from open_familyoffice.site.tearsheet_members import VARIES, table

    times = [(T0 + timedelta(days=i)).isoformat() for i in range(10)]
    a, b = [0.01, -0.01] * 5, [0.02, -0.005] * 5
    found = table(times, a, (), {"a": a, "b": b}, {"a": None, "b": None})
    assert [(m.weight, m.contribution) for m in found.rows[:2]] == [(VARIES, "—")] * 2
    assert found.rows[2].weight == "100.0%" and found.rows[2].contribution != "—"
    assert found.varies
    assert not table(times, a, (), {"a": a}, {"a": 1.0}).varies


def test_a_weight_that_varies_shows_its_mean_and_the_record_s_contribution():
    from open_familyoffice.site.tearsheet_members import table

    times = [(T0 + timedelta(days=i)).isoformat() for i in range(10)]
    a, b = [0.01, -0.01] * 5, [0.02, -0.005] * 5
    found = table(times, a, (), {"a": a, "b": b}, {"a": None, "b": None},
                  {"a": 0.25, "b": 0.75}, {"a": 0.001, "b": 0.002})  # fmt: skip
    per_year = periods_a_year(10, times[0], times[-1])
    assert [(m.weight, m.contribution) for m in found.rows[:2]] == [
        ("25.0%", f"{0.001 * per_year:.1%}"), ("75.0%", f"{0.002 * per_year:.1%}")]  # fmt: skip
    assert found.mean and not found.varies
    # A fixed weight takes the record's share too, and the mean doesn't replace it.
    fixed = table(times, a, (), {"a": a}, {"a": 1.0}, {"a": 0.5}, {"a": 0.003})
    shown = (fixed.rows[0].weight, fixed.rows[0].contribution)
    assert shown == ("100.0%", f"{0.003 * per_year:.1%}")
    assert not fixed.mean


def test_the_backtest_part_reads_the_record_s_weights_and_contributions():
    rows = _series([0.01, -0.02, 0.03, 0.01])
    metrics = {"contribution a return": Estimate(0.004)}
    record = replace(_record(rows), members={"a": (0.02, -0.01, 0.0, 0.01)}, weights={"a": 0.8},
                     metrics=metrics)  # fmt: skip
    shown = backtest(record, {"a": None}).members.rows[0]
    per_year = periods_a_year(4, rows[0][0], rows[-1][0])
    assert (shown.weight, shown.contribution) == ("80.0%", f"{0.004 * per_year:.1%}")
    kept = backtests.Recorded({"series": [list(r) for r in rows],
                               backtests.MEMBERS: {"a": [0.02, -0.01, 0.0, 0.01]},
                               backtests.WEIGHTS: {"a": 0.8},
                               backtests.CONTRIBUTIONS: {"a": 0.004}}, True)  # fmt: skip
    shown = recorded(kept, {"a": None}).members.rows[0]
    assert (shown.weight, shown.contribution) == ("80.0%", f"{0.004 * per_year:.1%}")


def _daily_times(start: datetime, days: int) -> list[str]:
    return [(start + timedelta(days=i)).isoformat() for i in range(days)]


def _monthly_times(start_year: int, start_month: int, count: int) -> list[str]:
    out = []
    y, m = start_year, start_month
    for _ in range(count):
        out.append(datetime(y, m, 15, tzinfo=UTC).isoformat())
        m += 1
        if m > 12:
            y, m = y + 1, 1
    return out


def test_time_ticks_handles_empty_and_short_month_spans():
    from open_familyoffice.charts.time_axis import span_prefix, time_ticks

    assert time_ticks([]) == []
    assert span_prefix([]) == ""
    # Single month: one tick at x=1.
    one_month = _daily_times(datetime(2026, 11, 2, tzinfo=UTC), 20)
    assert time_ticks(one_month) == [(1, "Nov 2026")]
    assert span_prefix(one_month) == "In 2026: "
    # 6 months: every month (step 1), up to 8 labels.
    eight_m = _monthly_times(2026, 1, 8)
    assert [label for _, label in time_ticks(eight_m)] == [
        "Jan 2026",
        "Feb 2026",
        "Mar 2026",
        "Apr 2026",
        "May 2026",
        "Jun 2026",
        "Jul 2026",
        "Aug 2026",
    ]
    # 10 months: step 2 (odd calendar months).
    ten_m = _monthly_times(2026, 1, 10)
    assert [label for _, label in time_ticks(ten_m)] == [
        "Jan 2026",
        "Mar 2026",
        "May 2026",
        "Jul 2026",
        "Sep 2026",
    ]
    # 21 months (under 2 years): step 3 (quarters).
    twenty_one_m = _monthly_times(2025, 3, 21)
    assert [label for _, label in time_ticks(twenty_one_m)] == [
        "Apr 2025",
        "Jul 2025",
        "Oct 2025",
        "Jan 2026",
        "Apr 2026",
        "Jul 2026",
        "Oct 2026",
    ]
    assert span_prefix(twenty_one_m) == "From 2025 to 2026: "
    # 729 days spanning Jan 2024..Jan 2026 (25 months): step 6 (Jan/Jul).
    just_under_two_years = _daily_times(datetime(2024, 1, 31, tzinfo=UTC), 730)
    assert [label for _, label in time_ticks(just_under_two_years)] == [
        "Jan 2024",
        "Jul 2024",
        "Jan 2025",
        "Jul 2025",
        "Jan 2026",
    ]


def test_time_ticks_switches_at_two_years_and_thins_long_spans():
    from open_familyoffice.charts.time_axis import time_ticks

    # Exact 730-day span switches from months to years.
    two_years = _daily_times(datetime(2024, 1, 1, tzinfo=UTC), 731)
    assert time_ticks(two_years) == [(1, "2024"), (367, "2025")]
    # 12 years: every year (step 1).
    twelve_y = _monthly_times(2015, 1, 12 * 12)
    assert [label for _, label in time_ticks(twelve_y)] == [str(y) for y in range(2015, 2027)]
    # 13 years: step 2 (even years).
    thirteen_y = _monthly_times(2014, 1, 13 * 12)
    assert [label for _, label in time_ticks(thirteen_y)] == [str(y) for y in range(2014, 2027, 2)]
    # 33 years (1994..2026, like pre-fomc-drift): step 5.
    thirty_three_y = _monthly_times(1994, 2, 33 * 12 - 1)
    ticks_33 = time_ticks(thirty_three_y)
    assert [label for _, label in ticks_33] == [
        "1995",
        "2000",
        "2005",
        "2010",
        "2015",
        "2020",
        "2025",
    ]
    assert ticks_33[0] == (12, "1995")  # 11 months of 1994 -> 1995 starts at index 11 -> x=12
    # 65 years (1962..2026): step 10.
    sixty_five_y = _monthly_times(1962, 1, 65 * 12)
    assert [label for _, label in time_ticks(sixty_five_y)] == [
        "1970",
        "1980",
        "1990",
        "2000",
        "2010",
        "2020",
    ]


def test_time_ticks_mid_year_and_late_year_starts_and_crowding():
    from open_familyoffice.charts.time_axis import _drop_crowded, time_ticks

    # Mid-year start with room: keeps opening year at x=1 and next year at its first period.
    mid_year = _daily_times(datetime(2021, 7, 2, tzinfo=UTC), 1981)
    mid_ticks = time_ticks(mid_year)
    assert [label for _, label in mid_ticks] == ["2021", "2022", "2023", "2024", "2025", "2026"]
    assert mid_ticks[0] == (1, "2021") and mid_ticks[1] == (184, "2022")
    # Late-year start (Nov 22): opening 2021 stub collides with Jan 2022, so 2021 is dropped.
    late_year = _daily_times(datetime(2021, 11, 22, tzinfo=UTC), 1838)
    late_ticks = time_ticks(late_year)
    assert [label for _, label in late_ticks] == ["2022", "2023", "2024", "2025", "2026"]
    assert late_ticks[0] == (41, "2022")
    # Opening partial month stub in a short span: dropped in favour of the next month boundary.
    late_month = _daily_times(datetime(2026, 2, 27, tzinfo=UTC), 63)
    assert [label for _, label in time_ticks(late_month)] == ["Mar 2026", "Apr 2026"]
    # Exact boundary cases on _drop_crowded:
    # - x=1 kept when gap == min_dx, dropped when gap < min_dx (even with only two ticks).
    assert _drop_crowded([(1, "A"), (11, "B"), (21, "C")], 10.0) == [(1, "A"), (11, "B"), (21, "C")]
    assert _drop_crowded([(1, "A"), (10, "B"), (20, "C")], 10.0) == [(10, "B"), (20, "C")]
    assert _drop_crowded([(1, "A"), (5, "B")], 10.0) == [(5, "B")]
    # - Interior tick (x != 1) kept when followed by a crowded tick; crowded later tick dropped.
    assert _drop_crowded([(5, "A"), (10, "B"), (15, "C")], 10.0) == [(5, "A"), (15, "C")]
    # - Narrow panel_width increases min_dx and thins ticks further.
    assert len(time_ticks(mid_year, panel_width=200.0)) < len(mid_ticks)


def test_equity_and_underwater_charts_share_aligned_x_axis_and_alt_span():
    times = _monthly_times(1994, 2, 33 * 12 - 1)
    returns = [0.01 if i % 2 == 0 else -0.005 for i in range(len(times))]
    bench = [0.004] * len(times)
    eq = equity_chart("Growth", returns, bench, times=times)
    uw = underwater_chart(returns, times=times)
    assert "<title>From 1994 to 2026: Growth. It ends at " in eq
    assert "<title>From 1994 to 2026: Drawdown over time. The deepest fall from a peak is " in uw

    label_re = re.compile(
        r'<text x="([0-9.]+)" y="([0-9.]+)" class="small" text-anchor="middle">([^<]+)</text>'
    )
    eq_labels = label_re.findall(eq)
    uw_labels = label_re.findall(uw)
    expected_years = ["1995", "2000", "2005", "2010", "2015", "2020", "2025"]
    assert [label for _, _, label in eq_labels] == expected_years
    assert [label for _, _, label in uw_labels] == expected_years
    # Identical x pixel coordinates in both charts, sitting 15px below each panel.
    assert [x for x, _, _ in eq_labels] == [x for x, _, _ in uw_labels]
    assert {y for _, y, _ in eq_labels} == {"333.0"}  # equity panel bottom 318 + 15
    assert {y for _, y, _ in uw_labels} == {"219.0"}  # underwater panel bottom 204 + 15
    # Vertical grid hairlines exist at those exact x positions and draw behind the curves.
    for x, _, _ in eq_labels:
        assert f'<path class="grid" d="M{x} 98.0L{x} 318.0"/>' in eq
        assert eq.index(f'd="M{x} 98.0L{x} 318.0"') < eq.index('<path class="line ')
        assert f'<path class="grid" d="M{x} 84.0L{x} 204.0"/>' in uw
        assert uw.index(f'd="M{x} 84.0L{x} 204.0"') < uw.index('<path class="line ')


BAND = 'fill-opacity="0.18"'  # a trade's band (#2757)


def test_each_trade_is_a_band_with_its_entry_and_exit_marked():
    returns = [0.0, 0.1, 0.1, 0.0, -0.1, 0.0, 0.05]
    svg = equity_chart("T", returns, [0.0] * 7, None, (), [(1, 2), (4, 4), (6, 6)])
    assert "It made 3 trade(s): 2 gained, shaded green, and 1 lost, shaded orange." in svg
    assert svg.count(BAND) == 3
    assert svg.count('class="fc3" fill-opacity') == 2 and svg.count('class="fc2" fill-opacity') == 1
    assert svg.count('class="fc1" cx=') - 1 == 3  # an entry dot each, beside the legend's dot
    assert svg.count('class="open sc1"') == 2  # the last trade is still open: no ring
    assert "Trade gained" in svg and "Trade lost" in svg
    # The first band runs from the start of period 1 to the end of period 2.
    x = [float(v) for v in re.findall(r'<path class="fc3" fill-opacity="0.18" d="M([\d.]+) ', svg)]
    assert x[0] == pytest.approx(60 + 660 * 1 / 7, abs=0.1)
    assert re.search(r'class="fc3" fill-opacity="0.18" d="M[\d.]+ [\d.]+L([\d.]+) ', svg)[1] == (
        f"{60 + 660 * 3 / 7:.1f}")  # fmt: skip


def test_a_trade_that_ends_flat_counts_as_gained():
    svg = equity_chart("T", [0.0, 0.0, 0.0], [0.0] * 3, None, (), [(1, 1)])
    assert "1 gained, shaded green, and 0 lost" in svg
    assert svg.count('class="open sc1"') == 1  # it closed before the end


def test_a_unit_always_in_the_market_draws_no_trade():
    svg = equity_chart("T", [0.01, 0.02, 0.0], [0.0] * 3, None, (), [(0, 2)])
    assert "It holds a position in every period." in svg
    assert BAND not in svg and "Trade gained" not in svg and "trade(s)" not in svg
    plain = equity_chart("T", [0.01, 0.02, 0.0], [0.0] * 3)
    assert "every period" not in plain and BAND not in plain


def test_too_many_trades_keep_their_bands_but_drop_their_marks():
    many = [(2 * i, 2 * i) for i in range(MARKED + 1)]
    svg = equity_chart("T", [0.01] * (2 * MARKED + 2), [0.0] * (2 * MARKED + 2), None, (), many)
    assert svg.count(BAND) == MARKED + 1
    assert 'class="open sc1"' not in svg and svg.count('class="fc1" cx=') == 1  # the legend's
    assert f"With more than {MARKED} trades, it marks no entry or exit on the line." in svg
    marked = equity_chart("T", [0.01] * (2 * MARKED), [0.0] * (2 * MARKED), None, (), many[:-1])
    assert marked.count('class="open sc1"') == MARKED and "marks no entry" not in marked


def test_each_part_draws_the_trades_of_its_record():
    rows = _series([0.01, 0.0, -0.02, 0.0])
    p = backtest(replace(_record(rows), trades=((0, 0), (2, 2))))
    assert "It made 2 trade(s): 1 gained" in p.equity and BAND in p.equity
    kept = backtests.Recorded({backtests.SERIES: [list(r) for r in rows],
                               backtests.TRADES: [[2, 3]]}, True)  # fmt: skip
    assert "It made 1 trade(s): 0 gained" in recorded(kept).equity
    p = paper(_ledger([100.0, 110.0, 99.0, 108.9]), FREE)  # always holds AAA
    assert "It holds a position in every period." in p.equity


def test_a_recorded_part_reads_its_bills_and_its_whole_span():
    times = [T0, T0 + timedelta(days=1), T0 + timedelta(days=30)]  # uneven, so the span counts
    rows = [[t.isoformat(), r, 0.0] for t, r in zip(times, [0.01, -0.02, 0.03], strict=True)]
    bills = [0.001, 0.002, 0.0005]
    kept = backtests.Recorded({backtests.SERIES: rows, backtests.BILLS: bills}, True)
    per_year = periods_a_year(3, rows[0][0], rows[-1][0])
    assert recorded(kept).numbers == tuple(numbers([0.01, -0.02, 0.03], per_year, bills))
