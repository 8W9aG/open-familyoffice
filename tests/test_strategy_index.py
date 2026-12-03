"""The strategies' index pages: the best, the newest, and every strategy in each order (#1056)."""

import json
import math
import os
import subprocess
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
from labinacan.site import build as site_build

from open_familyoffice import labels, site
from open_familyoffice import strategy_index as si
from open_familyoffice.backtests import BENCHMARK, NET
from open_familyoffice.evaluation import Estimate
from tests.test_tearsheet import _record, _series
from tests.test_units import root  # noqa: F401  (a fixture)

TEMPLATES = Path(__file__).parents[1] / "templates"


def _row(id_, verdict=None, sharpe=None, added=None, time_in_market=None, capital_efficiency=None):
    unit = SimpleNamespace(id=id_, name=id_.title(), horizon="daily", status="prelive")
    return si.Row(
        unit,
        verdict,
        "",
        None,
        None,
        None,
        sharpe,
        None,
        time_in_market,
        capital_efficiency,
        None,
        added,
    )


def test_best_ranks_by_tier_then_sharpe_with_none_last():
    rows = [_row("a", "rejected", 2.0), _row("b", "candidate", 0.1), _row("c", None, 3.0),
            _row("d", "candidate", 0.5), _row("e", "candidate"), _row("f", "paper trade", -1.0),
            _row("g", "odd", 9.0), _row("h", "candidate", 0.5)]  # fmt: skip
    # an unknown verdict ranks with no verdict, after the tiers
    assert [r.unit.id for r in si.best(rows)] == ["f", "d", "h", "b", "e", "a", "g", "c"]


def test_newest_puts_the_latest_first_and_the_undated_last_by_id():
    rows = [_row("b", added="2026-11-01T09:00:00+00:00"), _row("z"),
            _row("a", added="2026-12-01T08:00:00+00:00"), _row("y"),
            _row("c", added="2026-11-01T09:00:00+00:00"),
            _row("d", added="2026-11-01T17:00:00+00:00")]  # fmt: skip
    assert [r.unit.id for r in si.newest(rows)] == ["a", "d", "b", "c", "y", "z"]


def test_a_date_is_shown_as_day_month_year():
    assert si.shown("2026-12-01") == "1 Dec 2026"
    assert si.shown("2026-01-31T05:00") == "31 Jan 2026"
    assert si.shown(None) == "—" and si.shown("") == "—"


def test_counts_put_the_tiers_first_and_leave_out_zeros():
    rows = [_row("a", "rejected"), _row("b"), _row("c", "rejected"), _row("d", "candidate")]
    assert list(si.counts(rows).items()) == [("candidate", 1), ("rejected", 2),
                                             ("not evaluated", 1)]  # fmt: skip


def test_pages_give_ten_of_each_on_the_index_and_every_one_elsewhere():
    units = [SimpleNamespace(id=f"s{i:02d}") for i in range(12)]
    found = {u.id: {"row": _row(u.id, "candidate", float(i), f"2026-11-{i + 1:02d}")}
             for i, u in enumerate(units)}  # fmt: skip
    pages = si.pages(units, found)
    assert list(pages) == ["index.html", "top.html", "newest.html"]
    index = pages["index.html"]
    assert len(index["rows"]) == 10 and len(index["recent"]) == 10
    assert index["rows"][0].unit.id == "s11" and index["recent"][0].unit.id == "s11"
    assert [len(pages[p]["rows"]) for p in ("top.html", "newest.html")] == [12, 12]
    assert pages["top.html"]["view"] == "top" and pages["newest.html"]["shown"] is si.shown
    assert pages["index.html"]["metric_label"] is labels.label
    assert pages["top.html"]["metric_text"] is si.metric_text
    assert si.metric_text("time in market", 0.456) == "45.6%"
    assert si.metric_text("capital efficiency", 0.123) == "+12.3%"
    assert si.metric_text("capital efficiency", -0.05) == "-5.0%"
    assert si.metric_text("time in market", None) == "—"
    with pytest.raises(ValueError, match="can't be called newest, top"):
        si.pages([SimpleNamespace(id="top"), SimpleNamespace(id="newest")], {})


def test_a_row_takes_the_numbers_from_the_evaluation_or_else_the_backtest():
    record = _record(_series([0.01, -0.02, 0.03, 0.01]))
    record = replace(
        record,
        metrics={
            **record.metrics,
            "time in market": Estimate(0.456),
            "capital efficiency": Estimate(0.123),
        },
    )
    found = si.row(SimpleNamespace(id="pair"), record, None, 0.5, "2026-12-01")
    assert (found.verdict, found.source, found.trials, found.dsr) == ("candidate", "", 2, 0.97)
    assert found.time_in_market == 0.456 and found.capital_efficiency == 0.123
    assert found.sharpe is not None and found.drawdown is not None and found.a_year is not None
    net = {"a year": 0.1, "sharpe": 0.5, "max drawdown": math.nan}
    record_ = {
        "verdict": "rejected",
        NET: net,
        BENCHMARK: {},
        "metrics": {"dsr": 0.2, "time in market": 0.35, "capital efficiency": math.nan},
    }
    kept = SimpleNamespace(record=record_, run="2026-11-29T12:00:00+00:00", series=[], bills=[])
    found = si.row(SimpleNamespace(id="pair"), None, kept, None, None)
    assert (found.verdict, found.source, found.a_year, found.sharpe) == ("rejected", "backtest",
                                                                         0.1, 0.5)  # fmt: skip
    assert found.drawdown is None and found.dsr == 0.2 and found.trials is None
    assert found.time_in_market == 0.35 and found.capital_efficiency is None
    kept.record["metrics"] = {}
    no_metrics = si.row(SimpleNamespace(id="pair"), None, kept, None, None)
    assert (no_metrics.dsr, no_metrics.time_in_market, no_metrics.capital_efficiency) == (
        None,
        None,
        None,
    )
    kept.record.pop("metrics")
    assert si.row(SimpleNamespace(id="pair"), None, kept, None, None).time_in_market is None
    bare = replace(record, metrics={})
    bare_row = si.row(SimpleNamespace(id="pair"), bare, None, None, None)
    assert (bare_row.dsr, bare_row.time_in_market, bare_row.capital_efficiency) == (
        None,
        None,
        None,
    )
    empty = si.row(SimpleNamespace(id="pair"), None, None, None, None)
    assert (empty.verdict, empty.source, empty.sharpe, empty.dsr) == (None, "", None, None)
    assert empty.time_in_market is None and empty.capital_efficiency is None


def _git(cwd, *args, when=None):
    env = dict(os.environ, GIT_AUTHOR_DATE=when or "", GIT_COMMITTER_DATE=when or "",
               GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@t")  # fmt: skip
    subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True)


def test_added_is_the_first_commit_of_each_strategy_yaml(tmp_path):
    folder = tmp_path / "registry" / "strategies"
    folder.mkdir(parents=True)
    _git(tmp_path, "init", "-q")
    (folder / "a.yaml").write_text("x")
    (folder / "a.md").write_text("x")  # not a strategy
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-q", "-m", "a", when="2026-11-01T10:00:00+00:00")
    (folder / "a.yaml").write_text("y")  # a change, not an addition
    (folder / "b.yaml").write_text("x")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-q", "-m", "b", when="2026-11-20T10:00:00-05:00")  # New York
    assert si.added(tmp_path / "registry") == {
        "a": "2026-11-01T10:00:00+00:00",
        "b": "2026-11-20T15:00:00+00:00",
    }
    assert si.added(tmp_path / "nowhere") == {}  # no folder: git can't run there


def test_the_three_pages_are_built_and_link_each_other(root, tmp_path):  # noqa: F811
    # Add a second strategy so one row has both metrics and one has neither.
    (root / "strategies" / "bare.yaml").write_text(
        (root / "strategies" / "pair.yaml").read_text().replace("Pair", "Bare")
    )
    bt_dir = tmp_path / "backtests"
    bt_dir.mkdir()
    from open_familyoffice import backtests as bt
    from open_familyoffice import units

    reg = units.load(root)
    pair_unit = reg.strategies["pair"]
    (bt_dir / "pair.json").write_text(
        json.dumps(
            {
                "strategy": "pair",
                "fingerprint": bt.fingerprint(pair_unit),
                "context": bt.context_fingerprint(reg, pair_unit),
                "run": "2026-12-01T00:00:00+00:00",
                "start": "2020-01-02T00:00:00+00:00",
                "end": "2025-12-31T00:00:00+00:00",
                "periods": 4,
                "verdict": "candidate",
                "checks": [],
                NET: {
                    "total": 0.1,
                    "a year": 0.05,
                    "volatility": 0.1,
                    "sharpe": 0.5,
                    "max drawdown": -0.04,
                },
                BENCHMARK: {
                    "total": 0.08,
                    "a year": 0.04,
                    "volatility": 0.1,
                    "sharpe": 0.4,
                    "max drawdown": -0.05,
                },
                "metrics": {
                    "dsr": 0.85,
                    "time in market": 0.456,
                    "capital efficiency": 0.123,
                },
                "series": [],
            }
        )
    )
    out = tmp_path / "dist"
    section = site.units_section(root, None, bt_dir)
    site_build.build(out, templates=TEMPLATES, sections=(section,))
    index, top, newest = ((out / "strategies" / f"{p}.html").read_text()
                          for p in ("index", "top", "newest"))  # fmt: skip
    assert "The 10 best performing" in index and "The 10 newest" in index
    assert 'href="../strategies/top.html"' in index
    assert 'href="../strategies/newest.html"' in index
    assert "Every strategy, best first" in top and 'aria-current="page">Best first' in top
    assert "Every strategy, newest first" in newest and 'href="../strategies/top.html"' in newest
    assert 'href="../strategies/pair.html"' in top and "not evaluated" in newest
    assert "strategies: " in index or "strategy: " in index
    assert "No strategies yet." not in index
    for html in (index, top, newest):
        assert labels.label("time in market") in html
        assert labels.label("capital efficiency") in html
        assert "45.6%" in html and "+12.3%" in html
        assert ">—<" in html
        assert "docs/soundness.md" in html and "(M10)" in html


def test_facts_date_each_strategy_but_not_a_portfolio(tmp_path, monkeypatch):
    registry = tmp_path / "registry"  # the folder whose git history dates the strategies
    monkeypatch.setattr(si, "added", lambda found: {"a": "2026-11-01T10:00:00+00:00"}
                        if found == registry else {})  # fmt: skip
    monkeypatch.setattr(si, "_kept", lambda *_args: None)
    unit = SimpleNamespace(id="a")
    found = si.facts("strategies", [unit], None, tmp_path, None, registry)
    assert found["a"]["row"].added == "2026-11-01T10:00:00+00:00"
    assert found["a"]["label"] is None and "source" not in found["a"]
    assert si.facts("portfolios", [unit], None, tmp_path, None, registry)["a"]["row"].added is None
    assert si.facts("tickers", [unit], None, tmp_path, None, tmp_path) == {}


def test_an_evaluation_wins_and_the_backtest_isnt_read(tmp_path, monkeypatch):
    record = _record(_series([0.01, -0.02, 0.03, 0.01]))

    class Store:
        def __init__(self, _root):
            pass

        def scores(self):
            return {"a": 0.25}

        def evaluations(self, _kind, _id):
            return [record]

    def unread(*_args):
        raise AssertionError("the backtest is read only when there is no evaluation")

    monkeypatch.setattr(si, "Climbs", Store)
    monkeypatch.setattr(si, "_kept", unread)
    monkeypatch.setattr(si, "added", lambda _root: {})
    found = si.facts("strategies", [SimpleNamespace(id="a")], tmp_path, tmp_path, None, tmp_path)
    assert found["a"]["label"] == "candidate" and found["a"]["row"].score == 0.25


def test_a_time_is_put_in_utc_whatever_its_zone():
    assert si.utc("2026-11-20T10:00:00Z") == "2026-11-20T10:00:00+00:00"
    assert si.utc("2026-11-20T10:00:00-05:00") == "2026-11-20T15:00:00+00:00"


def test_a_sharpe_of_zero_ranks_below_a_positive_one():
    rows = [_row("zero", "candidate", 0.0), _row("half", "candidate", 0.5)]
    assert [r.unit.id for r in si.best(rows)] == ["half", "zero"]


def test_a_cash_benchmark_s_row_has_the_page_s_sharpe_ratio_over_the_bills():
    from open_familyoffice import backtests, tearsheet_view, units

    registry = units.load()
    unit = registry.strategies["football-relegation-sensitive-games-second-divisions"]
    kept = backtests.load(unit, registry=registry)
    found = si.row(unit, None, kept, None, None)
    tile = {t.label: t for t in tearsheet_view.view(None, kept, None, None, unit)["tiles"]}
    assert found.sharpe == pytest.approx(0.126, abs=0.01)  # +1.49 raw before #1534
    assert tile["Sharpe ratio"].value == f"{found.sharpe:+.2f}"
    assert tile["Sharpe ratio"].note == "Cash: —"
