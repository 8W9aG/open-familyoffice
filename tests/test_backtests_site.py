"""Each strategy's backtest in the repo, on its page and in the strategies index (#874)."""

# Reads data: backtests, open_familyoffice, site, units

import hashlib
import json
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from labinacan.site import build as site_build

from open_familyoffice import backtests, units
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.verdict import PROTOCOL, PROTOCOL_VERSION
from open_familyoffice.phases import portfolio_backtests
from open_familyoffice.site import site
from open_familyoffice.site.labels import ANNUAL, label
from open_familyoffice.store.store import Store
from tests.test_tearsheet import _record, _series
from tests.test_units import root  # noqa: F401  (a fixture)

TEMPLATES = Path(__file__).parents[1] / "templates"
NET = {"total": 0.25, "a year": 0.1, "volatility": 0.2, "sharpe": 0.5, "max drawdown": -0.3}
HOLD = {"total": 0.5, "a year": 0.2, "volatility": 0.25, "sharpe": 0.8, "max drawdown": -0.4}
# A month of daily returns, for the record's charts and monthly table (#1059).
SERIES = [[f"2026-11-{d:02d}T05:00:00+00:00", 0.01 * (-1) ** d, 0.005] for d in range(2, 28)]


def _kept(root, folder, fingerprint=None, run="2026-11-29T12:00:00+00:00", context=None):  # noqa: F811
    """Write the strategy "pair"'s record into the folder, current unless hashes are given."""
    registry = units.load(root)
    unit = registry.strategies["pair"]
    checks = [{"name": "StepM", "passed": False, "reason": "does not reject it"},
              {"name": "look-ahead oracle", "passed": True, "reason": "caught"}]  # fmt: skip
    record = {"strategy": "pair", "fingerprint": fingerprint or backtests.fingerprint(unit),
              "context": context or backtests.context_fingerprint(registry, unit),
              "run": run, "start": "2020-01-02T05:00:00+00:00",
              "end": "2026-11-27T05:00:00+00:00", "periods": 1740, "verdict": "rejected",
              "checks": checks, backtests.NET: NET, backtests.BENCHMARK: HOLD,
              "metrics": {"turnover": 0.123456, "costs": 0.0012, "dsr": 0.5},
              backtests.SERIES: SERIES}  # fmt: skip
    folder.mkdir(exist_ok=True)
    (folder / "pair.json").write_text(json.dumps(record))


def _judged_now(record):
    """An evaluation under the current rule, later than _kept's backtest, so it counts (#3942)."""
    metrics = record.metrics | {PROTOCOL: Estimate(PROTOCOL_VERSION)}
    return replace(record, at="2026-12-01T00:00:00+00:00", metrics=metrics)


def _build(root, tmp_path, store=None):  # noqa: F811
    out = tmp_path / "dist"
    section = site.units_section(root, store, tmp_path / "backtests")
    site_build.build(out, templates=TEMPLATES, sections=(section,))
    return (out / "strategies" / "pair.html").read_text(), (
        out / "strategies" / "index.html"
    ).read_text()


def test_a_page_with_no_store_shows_its_backtest_in_the_repo(root, tmp_path):  # noqa: F811
    _kept(root, tmp_path / "backtests")
    page, index = _build(root, tmp_path)
    assert ">Rejected</span>" in page and "Backtest in the repo, 29 Nov 2026, 12:00 UTC" in page
    assert ">StepM</th>" in page and "Does not reject it" in page
    assert ">Look-ahead oracle</th>" in page
    assert "+10.0%" in page and "Buy and hold: +20.0%" in page and "+0.50" in page
    assert "-30.0%" in page and "Over the trials of its own run" in page
    costs, turnover = "Costs, as a share of capital", "Turnover, a rebalance"
    assert page.index(costs) < page.index(turnover)  # the KEPT order
    assert "12.3%" in page and "keeps its numbers but not its returns" not in page
    # The record's series draws equity, underwater, and Monte Carlo charts (#1059, #1350).
    assert page.count("<svg") == 4 and ">Returns by month</h2>" in page
    assert "Out of date" not in page and "No evaluation yet" not in page
    assert "Evaluation on the Volume" not in page and "The two records" not in page
    assert ">Rejected</span> <span" in index and "(backtest)" in index
    assert "+10.0%" in index and "+0.50" in index and "-30.0%" in index and ">0.50<" in index


def test_strategy_page_tiles_show_time_in_market_capital_efficiency_and_fallback(root, tmp_path):  # noqa: F811
    _kept(root, tmp_path / "backtests")
    path = tmp_path / "backtests" / "pair.json"
    rec = json.loads(path.read_text())
    rec["metrics"].update(
        {"mean gross exposure": 0.031, "time in market": 0.031, "capital efficiency": 0.384}
    )
    path.write_text(json.dumps(rec))
    page, _ = _build(root, tmp_path)
    assert "lg:grid-cols-4" in page
    assert ">Time in market</dt>" in page and "Mean gross exposure: 3.1%" in page
    assert ">Capital efficiency</dt>" in page and "+38.4%" in page
    # Older record with only mean gross exposure still renders cleanly at the top.
    del rec["metrics"]["time in market"]
    del rec["metrics"]["capital efficiency"]
    path.write_text(json.dumps(rec))
    legacy_page, _ = _build(root, tmp_path)
    assert ">Mean gross exposure</dt>" in legacy_page and "Buy and hold: 100.0%" in legacy_page


def test_a_stale_backtest_says_so(root, tmp_path):  # noqa: F811
    _kept(root, tmp_path / "backtests", fingerprint="0" * 64)
    page, _ = _build(root, tmp_path)
    assert "Out of date: the strategy changed since its backtest in the repo ran" in page
    _kept(root, tmp_path / "backtests", context="0" * 64)
    page, _ = _build(root, tmp_path)
    assert "Out of date: the strategy changed since its backtest in the repo ran" in page


def test_two_records_are_compared_and_the_evaluation_on_the_volume_counts(root, tmp_path):  # noqa: F811
    store = Store(tmp_path / "store")
    store.evaluate(_judged_now(_record(_series([0.01, -0.02, 0.03, 0.01]))))
    _kept(root, tmp_path / "backtests")
    page, index = _build(root, tmp_path, tmp_path / "store")
    assert ">Candidate</span>" in page and "Evaluation on the Volume, 1 Dec 2026, 00:00 UTC" in page
    assert "The two records" in page and "Rows marked ≠ differ." in page
    cells = '<td class="px-3 py-2 tabular-nums">{}</td><td class="px-3 py-2 tabular-nums">{}</td>'
    assert cells.format("rejected", "candidate") in page
    assert cells.format("29 Nov 2026", "1 Dec 2026") in page
    assert "candidate" in index and "(backtest)" not in index  # the evaluation's label wins


def test_a_strategy_with_no_backtest_shows_none(root, tmp_path):  # noqa: F811
    page, index = _build(root, tmp_path)
    assert "Backtest in the repo" not in page and "No evaluation yet, so no verdict." in page
    assert "not evaluated" in index
    assert backtests.load(units.load(root).strategies["pair"], tmp_path / "none") is None


def test_every_recorded_backtest_loads_as_current():
    registry = units.load()
    in_mutants = Path(__file__).parents[1].name == "mutants"
    for unit in registry.strategies.values():
        kept = backtests.load(unit, registry=registry)
        assert kept is not None, unit.id
        # mutmut rewrites mutated strategy modules in mutants/ with trampolines.
        if unit.rule is not None or not in_mutants:
            assert kept.current, unit.id
        net = kept.record[backtests.NET]  # an older record has no Sortino ratio (#1346)
        assert [row[0] for row in kept.table] == [
            shown for name, (shown, _) in backtests.SUMMARY.items() if name in net
        ]
        assert [name for name, _ in kept.metrics] == [
            ANNUAL.get(k, label(k)) for k in backtests.KEPT if k in kept.record["metrics"]
        ]


def test_a_portfolio_page_shows_no_strategy_backtest(root, tmp_path):  # noqa: F811
    (tmp_path / "backtests").mkdir()
    (tmp_path / "backtests" / "mix.json").write_text("{}")  # a portfolio has no strategy record
    _build(root, tmp_path)
    assert "Backtest in the repo" not in (tmp_path / "dist" / "portfolios" / "mix.html").read_text()


def test_a_portfolio_page_shows_recorded_backtest_and_writeup(root, tmp_path):  # noqa: F811
    registry = units.load(root)
    unit = registry.portfolios["mix"]
    fp = portfolio_backtests.portfolio_fingerprint(registry, unit)
    assert fp != portfolio_backtests.portfolio_fingerprint(
        registry, replace(unit, weighting="equal")
    )
    (root / "portfolios" / "mix.md").write_text("## Thesis\n\nOutperforms $1/N$.\n")
    pdir = tmp_path / "backtests" / "portfolios"
    pdir.mkdir(parents=True)
    rec = {
        "portfolio": "mix",
        "fingerprint": fp,
        "context": portfolio_backtests.portfolio_context(registry, unit),
        "run": "2026-12-01T12:00:00+00:00",
        "start": "2020-01-02T05:00:00+00:00",
        "end": "2026-11-27T05:00:00+00:00",
        "periods": 1000,
        "verdict": "candidate",
        "checks": [{"name": "look-ahead oracle", "passed": True, "reason": "caught"}],
        backtests.NET: NET,
        backtests.BENCHMARK: HOLD,
        "metrics": {"turnover": 0.15, "costs": 0.002},
    }
    (pdir / "mix.json").write_text(json.dumps(rec))
    assert portfolio_backtests.load_portfolio(unit, registry, pdir).current is True
    assert (
        portfolio_backtests.load_portfolio(replace(unit, weighting="equal"), registry, pdir).current
        is False
    )
    _build(root, tmp_path)
    page = (tmp_path / "dist" / "portfolios" / "mix.html").read_text()
    index = (tmp_path / "dist" / "portfolios" / "index.html").read_text()
    assert "Backtest in the repo, 1 Dec 2026, 12:00 UTC" in page
    assert "Thesis</h2>" in page and "<math" in page
    assert "candidate" in index and "(backtest)" in index
    # A stale portfolio fingerprint flags the recorded backtest on the rendered page.
    (pdir / "mix.json").write_text(json.dumps({**rec, "fingerprint": "stale"}))
    _build(root, tmp_path)
    stale_page = (tmp_path / "dist" / "portfolios" / "mix.html").read_text()
    assert "before a change" in stale_page or "stale" in stale_page or "changed" in stale_page


def test_a_coded_strategy_hashes_its_module(tmp_path):
    unit = replace(units.load().strategies["etf-momentum"], id="by-hand", rule=None)
    none = backtests.fingerprint(unit, tmp_path)
    (tmp_path / "by_hand.py").write_text("x = 1\n")
    one = backtests.fingerprint(unit, tmp_path)
    (tmp_path / "by_hand.py").write_text("x = 2\n")
    assert len({none, one, backtests.fingerprint(unit, tmp_path)}) == 3
    what = {
        "tickers": list(unit.tickers),
        "datasets": [f"{s.dataset}/{s.symbol}" for s in unit.datasets],
        "horizon": unit.horizon,
        "parameters": dict(unit.parameters),
        "rule": None,
        "code": "x = 2\n",
    }
    text = json.dumps(what, sort_keys=True, separators=(",", ":"))
    assert backtests.fingerprint(unit, tmp_path) == hashlib.sha256(text.encode()).hexdigest()


def test_the_rows_format_each_metric():
    assert backtests.rows(NET, HOLD) == [
        ("Total", "+25.0%", "+50.0%"),
        ("A year", "+10.0%", "+20.0%"),
        ("Volatility", "20.0%", "25.0%"),
        ("Sharpe ratio", "+0.50", "+0.80"),
        ("Max drawdown", "-30.0%", "-40.0%"),
    ]


def test_two_records_that_agree_on_the_verdict_leave_its_row_unmarked(root, tmp_path):  # noqa: F811
    store = Store(tmp_path / "store")
    store.evaluate(_record(_series([0.01, -0.02, 0.03, 0.01])))
    _kept(root, tmp_path / "backtests")
    path = tmp_path / "backtests" / "pair.json"
    path.write_text(path.read_text().replace('"verdict": "rejected"', '"verdict": "candidate"'))
    page, _ = _build(root, tmp_path, tmp_path / "store")
    verdict = page[page.index(">Verdict</th>") - 40 : page.index(">Verdict</th>")]
    assert '<tr class="font-semibold">' not in verdict and "The two records" in page


# The recorded series, and the charts drawn from it (#878, #1040)


def test_a_series_is_kept_rounded_and_written_one_row_to_a_line():
    rows = _series([0.012345678, -0.02, 0.0])
    kept = backtests.compact(rows)
    assert kept[0] == [rows[0][0], 0.0123457, 0.0]
    record = {"portfolio": "mix", "run": "x", backtests.SERIES: kept}
    text = backtests.dumps(record)
    assert json.loads(text) == record and text.endswith("]\n}\n")
    assert f"\n    {json.dumps(kept[1])},\n" in text  # one row to a line
    assert backtests.dumps({"portfolio": "mix"}) == '{\n  "portfolio": "mix"\n}\n'


def test_a_record_s_series_and_the_part_it_draws():
    from open_familyoffice.site import tearsheet

    rows = backtests.compact(_series([0.01, -0.02, 0.03, 0.0]))
    kept = backtests.Recorded({backtests.SERIES: rows}, True)
    assert kept.series == [tuple(r) for r in rows]
    assert backtests.Recorded({}, True).series == []  # a record from before #878
    part = tearsheet.recorded(kept)
    assert part is not None and (part.start, part.end) == (rows[0][0], rows[-1][0])
    assert "<title>In 2026: The backtest in the repo, net of costs. It ends" in str(part.equity)
    assert tearsheet.recorded(None) is None
    assert tearsheet.recorded(backtests.Recorded({backtests.SERIES: rows[:2]}, True)) is None


def _portfolio_record(root, tmp_path, members=None):  # noqa: F811
    registry = units.load(root)
    unit = registry.portfolios["mix"]
    rows = backtests.compact(_series([0.01 * ((-1) ** i) + 0.001 for i in range(60)]))
    rec = {**({backtests.MEMBERS: members} if members else {}),
           "portfolio": "mix",
           "fingerprint": portfolio_backtests.portfolio_fingerprint(registry, unit),
           "context": portfolio_backtests.portfolio_context(registry, unit),
           "run": "2026-12-01T12:00:00+00:00", "start": rows[0][0], "end": rows[-1][0],
           "periods": len(rows), "verdict": "candidate", "checks": [], backtests.NET: NET,
           backtests.BENCHMARK: HOLD, "metrics": {}, backtests.SERIES: rows}  # fmt: skip
    pdir = tmp_path / "backtests" / "portfolios"
    pdir.mkdir(parents=True)
    (pdir / "mix.json").write_text(backtests.dumps(rec))


def test_a_portfolio_page_draws_its_charts_from_the_recorded_series(root, tmp_path):  # noqa: F811
    _portfolio_record(root, tmp_path)
    for store in (None, tmp_path / "store"):  # with no store, and with one that has no record
        if store is not None:
            store.mkdir(exist_ok=True)
        section = site.units_section(root, store, tmp_path / "backtests")
        site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
        page = (tmp_path / "dist" / "portfolios" / "mix.html").read_text()
        assert "The backtest in the repo, net of costs" in page
        assert "No backtest with its returns yet." not in page


def test_a_portfolio_page_draws_and_tables_each_member(root, tmp_path):  # noqa: F811
    members = {"hold-a": [0.02 * ((-1) ** i) + 0.002 for i in range(60)],
               "pair": [0.005 * ((-1) ** (i // 2)) for i in range(60)]}  # fmt: skip
    _portfolio_record(root, tmp_path, members)
    kept = portfolio_backtests.load_portfolio(units.load(root).portfolios["mix"], units.load(root),
                                    tmp_path / "backtests" / "portfolios")  # fmt: skip
    assert kept.members == members
    section = site.units_section(root, None, tmp_path / "backtests")
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    page = (tmp_path / "dist" / "portfolios" / "mix.html").read_text()
    assert page.count('class="line member sm') == 2  # one line each in the chart (#1351)
    assert "Its best strategy alone, hold-a, ends at" in page
    assert 'href="../strategies/hold-a.html">hold-a</a>' in page  # the table is the key
    assert 'href="../strategies/pair.html">pair</a>' in page
    assert "This portfolio" in page and "25.0%" in page and "75.0%" in page
    assert "Contribution to return a year" in page
    assert "The record doesn't keep those weights yet" not in page  # fixed weights


def test_a_portfolio_whose_rule_sets_its_weights_shows_no_contribution(root, tmp_path):  # noqa: F811
    from dataclasses import replace

    members = {"hold-a": [0.01 * ((-1) ** i) for i in range(60)],
               "pair": [0.005 * ((-1) ** (i // 2)) for i in range(60)]}  # fmt: skip
    _portfolio_record(root, tmp_path, members)
    registry = units.load(root)
    for rule, varies in (("inverse_volatility", True), ("equal", False)):
        unit = replace(registry.portfolios["mix"], weighting=rule)
        shown = site._tearsheet("portfolios", unit, None, tmp_path / "backtests", registry)
        assert shown["backtest"].members.varies is varies


def test_the_recorded_series_and_the_paper_record_both_reach_the_page(root, tmp_path):  # noqa: F811
    from datetime import timedelta

    from tests.test_tearsheet import T0

    _portfolio_record(root, tmp_path)
    registry = units.load(root)
    store = Store(tmp_path / "store")
    for i, price in enumerate([100.0, 101.0, 99.0, 102.0, 103.0, 101.0]):
        store.act("portfolios", "mix", T0 + timedelta(days=i), {"AAA": 1.0}, {"AAA": price})
    shown = site._tearsheet("portfolios", registry.portfolios["mix"], tmp_path / "store",
                            tmp_path / "backtests", registry)  # fmt: skip
    assert shown["backtest"] is not None and shown["backtest_heat"]  # from the repo's series
    assert shown["paper"] is not None and shown["paper_heat"]  # from the store's ledger


def test_the_paper_record_earns_the_stored_bill_rate(root, tmp_path):  # noqa: F811
    from datetime import timedelta

    from open_familyoffice.costs.cash import RISK_FREE
    from open_familyoffice.store.store import Bar
    from tests.test_tearsheet import T0

    _portfolio_record(root, tmp_path)
    registry = units.load(root)
    store = Store(tmp_path / "store")
    rate = [Bar("2025-01-02T00:00:00+00:00", {"value": 4.0})]
    store.record(RISK_FREE, rate, T0 - timedelta(days=300))
    for i, price in enumerate([100.0, 101.0, 99.0, 102.0, 103.0, 101.0]):
        held = {"AAA": 0.5}  # half in cash, which earns the bill rate
        store.act("portfolios", "mix", T0 + timedelta(days=i), held, {"AAA": price})
    shown = site._tearsheet("portfolios", registry.portfolios["mix"], tmp_path / "store",
                            tmp_path / "backtests", registry)  # fmt: skip
    assert shown["paper"].numbers[0][0] == "Sharpe ratio over the bill rate, a year"


def test_the_rows_show_the_sortino_ratio_only_when_both_sides_have_it():
    shown = [r[0] for r in backtests.rows(NET | {"sortino": 0.7}, HOLD | {"sortino": 0.9})]
    assert shown[3:5] == ["Sharpe ratio", "Sortino ratio"]
    for net, hold in ((NET | {"sortino": 0.7}, HOLD), (NET, HOLD | {"sortino": 0.9})):
        assert "Sortino ratio" not in [r[0] for r in backtests.rows(net, hold)]


def test_a_strategy_s_page_names_its_cash_benchmark():
    registry = units.load()
    unit = registry.strategies["time-series-momentum-long-nofut"]  # benchmark: cash
    shown = site._tearsheet("strategies", unit, None, backtests.BACKTESTS, registry)
    assert shown["benchmark_note"].startswith("Cash is the benchmark")
    assert shown["tiles"][0].note.startswith("Cash: ")


def test_a_portfolio_s_evaluation_on_the_volume_draws_its_members(root, tmp_path):  # noqa: F811
    from open_familyoffice.evaluation.evaluation import Evaluation
    from open_familyoffice.store.store import Store

    registry = units.load(root)
    rows = tuple(tuple(r) for r in backtests.compact(_series([0.01, -0.02, 0.03, 0.01])))
    members = {"hold-a": (0.02, -0.01, 0.0, 0.01), "pair": (0.0, 0.01, -0.01, 0.02)}
    Store(tmp_path / "store").evaluate(Evaluation(
        "portfolios", "mix", "2026-12-01T00:00:00+00:00", rows[0][0], rows[-1][0], 1, {}, (),
        "candidate", rows, members=members))  # fmt: skip
    shown = site._tearsheet("portfolios", registry.portfolios["mix"], tmp_path / "store",
                            tmp_path / "backtests", registry)  # fmt: skip
    assert [m.weight for m in shown["backtest"].members.rows] == ["25.0%", "75.0%", "100.0%"]


def test_build_passes_root_to_facts_and_titles_wanted(root, tmp_path, monkeypatch):  # noqa: F811
    seen = []
    real = site.unit_index.facts

    def spy(kind, items, store, folder, registry, given):
        seen.append(given)
        return real(kind, items, store, folder, registry, given)

    monkeypatch.setattr(site.unit_index, "facts", spy)
    _build(root, tmp_path)
    assert seen and all(given == root for given in seen)  # the git dates come from this folder
    wanted_page = (tmp_path / "dist" / "datasets" / "wanted" / "index.html").read_text()
    assert "Wanted datasets · Datasets ·" in wanted_page


def test_a_record_s_factor_fits_show_under_the_tiles(root, tmp_path):  # noqa: F811
    from open_familyoffice.evaluation import factors

    _kept(root, tmp_path / "backtests")
    page, _ = _build(root, tmp_path)
    assert "After the factors" not in page  # no fit: no table (#1842)
    path = tmp_path / "backtests" / "pair.json"
    record = json.loads(path.read_text())
    record[factors.FACTORS] = {"Carhart": {
        "alpha": [0.012, 0.015], "r2": 0.7, "periods": 1700, "left out": 40,
        "loadings": {"Mkt-RF": [0.9, 0.05], "SMB": [0.1, 0.05], "HML": [0.0, 0.05],
                     "Mom": [0.3, 0.05]}}}  # fmt: skip
    path.write_text(json.dumps(record))
    page, _ = _build(root, tmp_path)
    assert "After the factors" in page and "These factors describe US stocks" in page
    assert "70% of the return&#39;s variance comes from the factors (Carhart)" in page
    assert ">0.90 ± 0.05</td>" in page and ">1,700 (40 left out)</td>" in page
    assert 'tabindex="0" role="region" aria-label="The fits on the factors' in page  # axe-core


def test_the_volume_s_evaluation_gives_the_page_its_factor_fits(root, tmp_path):  # noqa: F811
    from open_familyoffice.evaluation import factors
    from open_familyoffice.evaluation.evaluation import Estimate

    _kept(root, tmp_path / "backtests")  # a recorded backtest with no fit
    fits = {"Carhart: R²": Estimate(0.4), "Carhart: periods": Estimate(4),
            "Carhart: left out": Estimate(0), "Carhart alpha: a year": Estimate(0.03, 0.01),
            **{f"Carhart {c}: loading": Estimate(0.2, 0.1)
               for c in factors.MODELS["Carhart"]}}  # fmt: skip
    record = _judged_now(_record(_series([0.01, -0.02, 0.03, 0.01])))
    Store(tmp_path / "store").evaluate(replace(record, metrics={**record.metrics, **fits}))
    page, _ = _build(root, tmp_path, tmp_path / "store")
    assert "40% of the return&#39;s variance comes from the factors (Carhart)" in page
    assert "+3.0% a year (t 3.0)" in page


def test_the_capital_used_reads_the_recorded_backtest_s_metrics(root, tmp_path, monkeypatch):  # noqa: F811
    _kept(root, tmp_path / "backtests")
    registry = units.load(root)
    monkeypatch.setattr(site, "used_by", lambda _unit, metrics: dict(metrics))
    shown = site._tearsheet("strategies", registry.strategies["pair"], None,
                            tmp_path / "backtests", registry)  # fmt: skip
    assert shown["capital_used"] == {"turnover": 0.123456, "costs": 0.0012, "dsr": 0.5}


def test_strategy_and_portfolio_pages_collapse_repeated_warnings(root, tmp_path):  # noqa: F811
    from open_familyoffice.evaluation.evaluation import WARNING

    _kept(root, tmp_path / "backtests")
    path = tmp_path / "backtests" / "pair.json"
    rec = json.loads(path.read_text())
    rec["checks"].extend(
        [
            {"name": "survivorship", "passed": False, "reason": f"{WARNING} (#231): reads yahoo"},
            {
                "name": "bad tick",
                "passed": False,
                "reason": f"{WARNING} (#439): AAA bar 1 moved +5%",
            },
            {
                "name": "bad tick",
                "passed": False,
                "reason": f"{WARNING} (#439): AAA bar 2 moved -6%",
            },
            {"name": "data quality", "passed": False, "reason": f"{WARNING} (#441): AAA 1 gap"},
            {"name": "data quality", "passed": True, "reason": f"{WARNING} (#441): BBB clean"},
        ]
    )
    path.write_text(json.dumps(rec))

    _portfolio_record(root, tmp_path)
    ppath = tmp_path / "backtests" / "portfolios" / "mix.json"
    prec = json.loads(ppath.read_text())
    prec["checks"] = [
        {"name": "bad tick", "passed": False, "reason": f"{WARNING} (#439): AAA bar 1 moved +5%"},
        {"name": "bad tick", "passed": False, "reason": f"{WARNING} (#439): AAA bar 2 moved -6%"},
    ]
    ppath.write_text(json.dumps(prec))

    page, _ = _build(root, tmp_path)
    assert "Reads yahoo" in page and "2 warnings (#439)" in page
    assert "1 warning, 1 clear (2 total) (#441)" in page
    assert "Read more" in page and "AAA bar 1 moved +5%" in page
    assert page.index("Reads yahoo") < page.index("2 warnings (#439)")

    port_page = (tmp_path / "dist" / "portfolios" / "mix.html").read_text()
    assert ">Warnings</h3>" in port_page and "2 warnings (#439)" in port_page
    assert "Read more" in port_page and "AAA bar 2 moved -6%" in port_page


def test_a_build_from_the_memo_is_byte_identical_to_one_without_it(root, tmp_path):  # noqa: F811
    # #3353: the memo keeps the tearsheet's part, the summaries and the write-up's HTML.
    from open_familyoffice.site_cache import memo as site_memo

    _kept(root, tmp_path / "backtests")
    (root / "strategies" / "pair.md").write_text("## Thesis\n\nCall 555-0100 for $1/N$.\n")
    when = datetime(2026, 12, 1, tzinfo=UTC)  # the build reads the clock otherwise

    def build(name):
        out = tmp_path / name
        section = site.units_section(root, None, tmp_path / "backtests", now=when)
        site_build.build(out, templates=TEMPLATES, sections=(section,))
        return {p.relative_to(out): p.read_bytes() for p in sorted(out.rglob("*")) if p.is_file()}

    with site_memo.active(tmp_path / "cache"):
        cold = build("cold")
    for memo in site_memo._MEMOS:
        memo._folder = None  # as the next build's process: read the files again
    with site_memo.active(tmp_path / "cache"):
        warm = build("warm")
    plain = build("plain")
    assert warm == cold == plain
    assert b"<svg" in cold[Path("strategies/pair.html")]
    kept = {p.name.rsplit("-", 1)[0] for p in (tmp_path / "cache" / site_memo.FOLDER).iterdir()}
    assert {"open_familyoffice.site.tearsheet.part", "open_familyoffice.site.writeup.html"} <= kept
