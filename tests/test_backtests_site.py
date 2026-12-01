"""Each strategy's backtest in the repo, on its page and in the strategies index (#874)."""

import hashlib
import json
from dataclasses import replace
from pathlib import Path

from labinacan.site import build as site_build

from open_familyoffice import backtests, site, units
from open_familyoffice.store import Store
from tests.test_tearsheet import _record, _series
from tests.test_units import root  # noqa: F401  (a fixture)

TEMPLATES = Path(__file__).parents[1] / "templates"
NET = {"total": 0.25, "a year": 0.1, "volatility": 0.2, "sharpe": 0.5, "max drawdown": -0.3}
HOLD = {"total": 0.5, "a year": 0.2, "volatility": 0.25, "sharpe": 0.8, "max drawdown": -0.4}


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
              "metrics": {"turnover": 0.123456, "costs": 0.0012, "dsr": 0.5}}  # fmt: skip
    folder.mkdir(exist_ok=True)
    (folder / "pair.json").write_text(json.dumps(record))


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
    assert "Backtest in the repo (run on 2026-11-29)" in page
    assert 'Verdict: <span class="font-semibold">rejected</span>, from 2020-01-02 to' in page
    assert "2026-11-27, 1740 periods." in page
    assert "Failed: StepM. does not reject it" in page and "Passed: look-ahead oracle" in page
    assert "+25.0%" in page and "+50.0%" in page and "+0.50" in page and "-30.0%" in page
    assert page.index("<dt>costs</dt>") < page.index("<dt>turnover</dt>")  # the KEPT order
    assert "0.1235" in page and "scratch store" in page
    assert "Out of date" not in page and "No evaluation yet" not in page
    assert "Evaluation on the Volume" not in page and "newer" not in page
    assert "rejected <span" in index and "(backtest)" in index


def test_a_stale_backtest_says_so(root, tmp_path):  # noqa: F811
    _kept(root, tmp_path / "backtests", fingerprint="0" * 64)
    page, _ = _build(root, tmp_path)
    assert "Out of date: the strategy changed since this run" in page
    _kept(root, tmp_path / "backtests", context="0" * 64)
    page, _ = _build(root, tmp_path)
    assert "Out of date: the strategy changed since this run" in page


def test_a_backtest_and_an_evaluation_both_show_and_the_newer_is_named(root, tmp_path):  # noqa: F811
    store = Store(tmp_path / "store")
    store.evaluate(_record(_series([0.01, -0.02, 0.03, 0.01])))  # run on 2026-03-01
    _kept(root, tmp_path / "backtests")
    page, index = _build(root, tmp_path, tmp_path / "store")
    assert "Backtest in the repo" in page and "Evaluation on the Volume (run on 2026-03-01)" in page
    assert "This backtest is newer than the evaluation on the Volume." in page
    assert 'Verdict: <span class="font-semibold">candidate</span>' in page
    assert "candidate" in index and "(backtest)" not in index  # the evaluation's label wins
    _kept(root, tmp_path / "backtests", run="2026-01-01T00:00:00+00:00")
    page, _ = _build(root, tmp_path, tmp_path / "store")
    assert "The evaluation on the Volume is newer." in page


def test_a_strategy_with_no_backtest_shows_none(root, tmp_path):  # noqa: F811
    page, index = _build(root, tmp_path)
    assert "Backtest in the repo" not in page and "No evaluation yet, so no verdict." in page
    assert "not evaluated" in index
    assert backtests.load(units.load(root).strategies["pair"], tmp_path / "none") is None


def test_every_recorded_backtest_loads_as_current():
    registry = units.load()
    for unit in registry.strategies.values():
        kept = backtests.load(unit, registry=registry)
        assert kept is not None and kept.current, unit.id
        assert [row[0] for row in kept.table] == [label for label, _ in backtests.SUMMARY.values()]
        assert [name for name, _ in kept.metrics] == [
            k for k in backtests.KEPT if k in kept.record["metrics"]
        ]


def test_a_portfolio_page_shows_no_strategy_backtest(root, tmp_path):  # noqa: F811
    (tmp_path / "backtests").mkdir()
    (tmp_path / "backtests" / "mix.json").write_text("{}")  # a portfolio has no strategy record
    _build(root, tmp_path)
    assert "Backtest in the repo" not in (tmp_path / "dist" / "portfolios" / "mix.html").read_text()


def test_a_portfolio_page_shows_recorded_backtest_and_writeup(root, tmp_path):  # noqa: F811
    registry = units.load(root)
    unit = registry.portfolios["mix"]
    fp = backtests.portfolio_fingerprint(registry, unit)
    assert fp != backtests.portfolio_fingerprint(registry, replace(unit, weighting="equal"))
    (root / "portfolios" / "mix.md").write_text("## Thesis\n\nOutperforms $1/N$.\n")
    pdir = tmp_path / "backtests" / "portfolios"
    pdir.mkdir(parents=True)
    rec = {
        "portfolio": "mix",
        "fingerprint": fp,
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
    assert backtests.load_portfolio(unit, registry, pdir).current is True
    assert (
        backtests.load_portfolio(replace(unit, weighting="equal"), registry, pdir).current is False
    )
    _build(root, tmp_path)
    page = (tmp_path / "dist" / "portfolios" / "mix.html").read_text()
    index = (tmp_path / "dist" / "portfolios" / "index.html").read_text()
    assert "Backtest in the repo (run on 2026-12-01)" in page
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
        ("Volatility", "+20.0%", "+25.0%"),
        ("Sharpe ratio", "+0.50", "+0.80"),
        ("Max drawdown", "-30.0%", "-40.0%"),
    ]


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
    from open_familyoffice import tearsheet

    rows = backtests.compact(_series([0.01, -0.02, 0.03, 0.0]))
    kept = backtests.Recorded({backtests.SERIES: rows}, True)
    assert kept.series == [tuple(r) for r in rows]
    assert backtests.Recorded({}, True).series == []  # a record from before #878
    part = tearsheet.recorded(kept)
    assert part is not None and (part.start, part.end) == (rows[0][0], rows[-1][0])
    assert "The backtest in the repo, net of costs" in str(part.equity)  # the chart's title
    assert tearsheet.recorded(None) is None
    assert tearsheet.recorded(backtests.Recorded({backtests.SERIES: rows[:2]}, True)) is None


def _portfolio_record(root, tmp_path):  # noqa: F811
    registry = units.load(root)
    unit = registry.portfolios["mix"]
    rows = backtests.compact(_series([0.01 * ((-1) ** i) + 0.001 for i in range(60)]))
    rec = {"portfolio": "mix", "fingerprint": backtests.portfolio_fingerprint(registry, unit),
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
