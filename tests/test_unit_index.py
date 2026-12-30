"""The strategies' and portfolios' index pages: the best, the newest, and all (#1056, #1356)."""

# Reads data: backtests/football-relegation-sensitive-games-second-divisions.json
# Reads data: open_familyoffice/strategies, site, units

import json
import math
import os
import subprocess
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
from labinacan.site import build as site_build

from open_familyoffice.backtests import BENCHMARK, NET
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.phases import portfolio_backtests
from open_familyoffice.site import labels, site
from open_familyoffice.site import unit_index as si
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
    with pytest.raises(ValueError, match="unit can't be called newest, top"):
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
    kept = SimpleNamespace(
        record=record_, run="2026-11-29T12:00:00+00:00", series=[], bills=[], members={}
    )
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
    assert si.added(tmp_path / "registry", "portfolios") == {}  # no portfolio was added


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
    # Two strategies, no more than SHOWN: the index shows one table of them all, best first.
    assert "The 10 best performing" not in index and "The 10 newest" not in index
    assert "Ranked by the verdict first" in index and ">Strategy</th>" in index
    pair, bare = ('href="../strategies/pair.html"', 'href="../strategies/bare.html"')
    assert index.index(pair) < index.index(bare)
    assert 'href="../strategies/top.html"' in newest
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


def test_facts_date_each_strategy_and_each_portfolio_from_its_own_folder(tmp_path, monkeypatch):
    registry = tmp_path / "registry"  # the folder whose git history dates the units
    monkeypatch.setattr(si, "added", lambda found, kind: {"a": kind}
                        if found == registry else {})  # fmt: skip
    monkeypatch.setattr(si, "kept", lambda *_args: None)
    unit = SimpleNamespace(id="a")
    found = si.facts("strategies", [unit], None, tmp_path, None, registry)
    assert found["a"]["row"].added == "strategies"
    assert found["a"]["row"].verdict is None and found["a"]["row"].source == ""
    assert si.facts("portfolios", [unit], None, tmp_path, None, registry)["a"]["row"].added == (
        "portfolios"
    )
    assert si.facts("strategies", [unit], None, tmp_path, None, tmp_path)["a"]["row"].added is None
    assert si.facts("tickers", [unit], None, tmp_path, None, tmp_path) == {}


def test_an_evaluation_with_no_backtest_gives_the_row(tmp_path, monkeypatch):
    record = _record(_series([0.01, -0.02, 0.03, 0.01]))

    class Store:
        def __init__(self, _root):
            pass

        def scores(self):
            return {"a": 0.25}

        def evaluations(self, _kind, _id):
            return [record]

    monkeypatch.setattr(si, "Climbs", Store)
    monkeypatch.setattr(si, "kept", lambda *_args: None)
    monkeypatch.setattr(si, "added", lambda _root, _kind: {})
    found = si.facts("strategies", [SimpleNamespace(id="a")], tmp_path, tmp_path, None, tmp_path)
    assert found["a"]["row"].verdict == "candidate" and found["a"]["row"].score == 0.25
    kept = found["a"]["judged"].record  # the build holds it for every unit (#5018)
    assert kept.verdict == "candidate" and record.series and kept.series == ()


def test_a_time_is_put_in_utc_whatever_its_zone():
    assert si.utc("2026-11-20T10:00:00Z") == "2026-11-20T10:00:00+00:00"
    assert si.utc("2026-11-20T10:00:00-05:00") == "2026-11-20T15:00:00+00:00"


def test_a_sharpe_of_zero_ranks_below_a_positive_one():
    rows = [_row("zero", "candidate", 0.0), _row("half", "candidate", 0.5)]
    assert [r.unit.id for r in si.best(rows)] == ["half", "zero"]


def test_a_cash_benchmark_s_row_has_the_page_s_sharpe_ratio_over_the_bills():
    from open_familyoffice import backtests, units
    from open_familyoffice.site import tearsheet_view

    registry = units.load()
    unit = registry.strategies["football-relegation-sensitive-games-second-divisions"]
    kept = backtests.load(unit, registry=registry)
    found = si.row(unit, None, kept, None, None)
    tile = {t.label: t for t in tearsheet_view.view(None, kept, None, None, unit)["tiles"]}
    assert found.sharpe == pytest.approx(0.126, abs=0.01)  # +1.49 raw before #1534
    assert tile["Sharpe ratio"].value == f"{found.sharpe:+.2f}"
    assert tile["Sharpe ratio"].note == "Cash: —"


def test_the_index_shows_one_table_up_to_shown_and_two_sections_past_it():
    def built(n):
        units = [SimpleNamespace(id=f"p{i:02d}") for i in range(n)]
        found = {u.id: {"row": _row(u.id, "candidate", float(i))} for i, u in enumerate(units)}
        return si.pages(units, found)["index.html"]

    one = built(si.SHOWN)
    assert one["split"] is False and "recent" not in one
    assert [r.unit.id for r in one["rows"]] == [f"p{i:02d}" for i in reversed(range(si.SHOWN))]
    two = built(si.SHOWN + 1)
    assert two["split"] is True and len(two["rows"]) == len(two["recent"]) == si.SHOWN


def test_over_is_the_sharpe_ratio_less_the_best_member_s():
    row = replace(_row("p", "candidate", 0.5), best="a", best_sharpe=0.75)
    assert row.over == pytest.approx(-0.25)
    assert replace(row, sharpe=None).over is None
    assert replace(row, best_sharpe=None).over is None
    assert _row("s", "candidate", 0.5).best is None


def test_member_sharpes_are_over_the_portfolio_s_own_span_and_bills():
    from open_familyoffice.site import tearsheet_view as tv

    rows = [(f"2026-0{m}-01T00:00:00+00:00", 0.01 * m, 0.0) for m in range(1, 5)]
    members = {"up": (0.01, 0.03, 0.02, 0.04), "flat": (0.01, 0.01, 0.01, 0.01),
               "down": (-0.01, 0.0, -0.02, 0.01)}  # fmt: skip
    record = replace(_record(rows), members=members, bills=(0.001,) * 4)
    found = si.member_sharpes(record, None, False)
    years = 90 / tv.YEAR  # 1 Jan to 1 Apr 2026
    assert set(found) == {"up", "down"}  # a flat member has no ratio
    assert found["up"] == pytest.approx(labels.summary(list(members["up"]), years,
                                                       [0.001] * 4)["sharpe"])  # fmt: skip
    assert si.member_sharpes(None, None, False) == {}
    assert tv._years(None, None) == 0.0  # noqa: SLF001 (no record: no span)
    assert si.member_sharpes(replace(record, members={}), None, False) == {}
    assert si.member_sharpes(replace(record, series=()), None, False) == {}
    one_day = replace(record, series=tuple((rows[0][0], r, b) for _, r, b in rows))
    assert si.member_sharpes(one_day, None, False) == {}  # no span
    kept = SimpleNamespace(record={"start": rows[0][0], "end": rows[-1][0]}, series=rows,
                           bills=[], members={"up": list(members["up"])})  # fmt: skip
    assert si.member_sharpes(None, kept, False)["up"] == pytest.approx(
        labels.summary(list(members["up"]), years)["sharpe"]
    )
    # a cash benchmark's bills are its own returns, the series' third column
    cash = SimpleNamespace(**{**vars(kept), "series": [(t, r, 0.002) for t, r, _ in rows]})
    assert si.member_sharpes(None, cash, True)["up"] == pytest.approx(
        labels.summary(list(members["up"]), years, [0.002] * 4)["sharpe"]
    )


def _portfolios(root, n):  # noqa: F811
    """Add n portfolios with no record to the registry, each holding one strategy.

    The first has no weighting rule and no weight, so its weights are equal.
    """
    for i in range(n):
        rule = "weighting: inverse_volatility\nwindow: 63\n" if i else ""
        (root / "portfolios" / f"a-{i:02d}.yaml").write_text(
            f"name: A{i}\ndescription: D\nstatus: prelive\n{rule}strategies:\n  - strategy: pair\n"
        )


def test_a_portfolio_row_beats_or_trails_its_best_member(root, tmp_path):  # noqa: F811
    from tests.test_backtests_site import _portfolio_record

    members = {"hold-a": [0.02 * ((-1) ** i) + 0.004 for i in range(60)],
               "pair": [0.005 * ((-1) ** (i // 2)) for i in range(60)]}  # fmt: skip
    _portfolio_record(root, tmp_path, members)
    from open_familyoffice import units

    reg = units.load(root)
    kept = portfolio_backtests.load_portfolio(
        reg.portfolios["mix"], reg, tmp_path / "backtests" / "portfolios"
    )
    found = si.row(reg.portfolios["mix"], None, kept, None, None)
    assert found.best == "hold-a" and found.best_sharpe is not None and found.sharpe is not None
    assert found.over == pytest.approx(found.sharpe - found.best_sharpe)
    assert found.over < 0  # hold-a alone has the better ratio
    out = tmp_path / "dist"
    section = site.units_section(root, None, tmp_path / "backtests")
    site_build.build(out, templates=TEMPLATES, sections=(section,))
    index = (out / "portfolios" / "index.html").read_text()
    assert ">Over its best member</th>" in index and ">Portfolio</th>" in index
    assert f"{found.over:+.2f}" in index and "trails" in index
    assert f'href="../strategies/hold-a.html">hold-a</a> ({found.best_sharpe:+.2f})' in index
    assert ">fixed</span>" in index and "Candidate" in index and "(backtest)" in index
    assert "The 10 best performing" not in index  # one portfolio: one table


def test_past_shown_the_portfolios_index_has_both_sections_and_ranks_by_verdict(root, tmp_path):  # noqa: F811
    from tests.test_backtests_site import _portfolio_record

    _portfolios(root, si.SHOWN)  # with mix, one more than SHOWN
    _portfolio_record(root, tmp_path)  # mix is a candidate, with no members' returns
    out = tmp_path / "dist"
    section = site.units_section(root, None, tmp_path / "backtests")
    site_build.build(out, templates=TEMPLATES, sections=(section,))
    index, top, newest = ((out / "portfolios" / f"{p}.html").read_text()
                          for p in ("index", "top", "newest"))  # fmt: skip
    assert "The 10 best performing" in index and "The 10 newest" in index
    assert 'href="../portfolios/top.html"' in index and 'href="../portfolios/newest.html"' in index
    assert f"{si.SHOWN + 1} portfolios: 1 candidate, {si.SHOWN} not evaluated." in index
    assert "Every portfolio, best first" in top and "Every portfolio, newest first" in newest
    # the candidate ranks first, before the ids that sort ahead of it
    assert top.index('href="../portfolios/mix.html"') < top.index('href="../portfolios/a-00.html"')
    assert ">inverse_volatility (63)</span>" in top
    assert ">equal</span>" in top and ">fixed</span>" in top
    assert "not evaluated" in top and ">—<" in top  # a portfolio with no record
    assert "Over its best member: the portfolio" in top


def test_a_recorded_backtest_with_no_series_gives_no_member_ratios():
    span = {"start": "2026-01-01T00:00:00+00:00", "end": "2026-04-01T00:00:00+00:00"}
    kept = SimpleNamespace(record=span, series=[], bills=[], members={"up": [0.01, 0.03, 0.02]})
    assert si.member_sharpes(None, kept, False) == {}


def test_a_cash_benchmark_portfolio_s_members_are_over_the_series_bills():
    rows = [(f"2026-0{m}-01T00:00:00+00:00", 0.01 * m, 0.002) for m in range(1, 5)]
    up = [0.01, 0.03, 0.02, 0.04]
    kept = SimpleNamespace(
        record={"start": rows[0][0], "end": rows[-1][0], "verdict": "rejected",
                NET: {"sharpe": 0.1}, BENCHMARK: {}, "metrics": {}},
        run="2026-12-01T00:00:00+00:00", series=rows, bills=[], members={"up": up},
    )  # fmt: skip
    years = 90 / 365.25
    found = si.row(SimpleNamespace(id="p", benchmark="cash"), None, kept, None, None)
    assert found.best == "up"
    assert found.best_sharpe == pytest.approx(labels.summary(up, years, [0.002] * 4)["sharpe"])
    raw = si.row(SimpleNamespace(id="p"), None, kept, None, None)  # no cash: over nothing
    assert raw.best_sharpe == pytest.approx(labels.summary(up, years)["sharpe"])


def test_a_row_from_an_evaluation_names_its_best_member():
    returns = [0.01 * ((-1) ** i) + 0.002 for i in range(60)]
    record = replace(
        _record(_series(returns)), members={"x": tuple(returns), "y": tuple(r / 2 for r in returns)}
    )
    found = si.row(SimpleNamespace(id="mix"), record, None, None, None)
    assert found.best == "x" and found.best_sharpe is not None  # a tie goes to the first id
