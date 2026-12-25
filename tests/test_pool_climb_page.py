"""A climbed pool's page: each step of each climb, and the pool as it grows (#3485)."""

# Reads data: site

import json
import math

import pytest
from labinacan.site import build as site_build

from open_familyoffice.pooling import climb_report
from open_familyoffice.pooling.climb_pool import calendar_of, summary
from open_familyoffice.site import site
from tests.test_climb import TEMPLATES
from tests.test_climb_pool import DAYS, RISK, _sleeve, _world
from tests.test_units import root  # noqa: F401  (root is a fixture)


def _quiet(_line):
    """Say nothing."""


def test_each_step_gives_the_pool_s_figures_once_its_choice_is_in():
    report = climb_report.run("p", _world(), DAYS, 0.10, (1.0,), 40, 0, _quiet)
    cal = calendar_of(_world(), DAYS, RISK)
    (found,) = report["climbs"]
    assert math.isclose(report["per_year"], cal.per_year)
    for k, step in enumerate(found["steps"]):
        want = summary(cal, found["members"][: k + 1], RISK, 1.0)
        assert step["after"] == pytest.approx(
            {"sharpe": want.sharpe, "excess": want.excess, "use": want.mean_use * want.scale}
        )
        assert step["pool"] == k and step["candidates"] == len(_world()) - k
        assert [b["label"] for b in step["best"]] == [
            _world()[b["strategy"]].label for b in step["best"]]  # fmt: skip
    last = found["steps"][-1]  # its best few add nothing, so the pool stays as it was
    assert last["chosen"] is None
    assert last["after"]["sharpe"] == pytest.approx(found["sharpe"])


def test_a_pool_with_no_committed_report_has_none(tmp_path):
    assert climb_report.published(tmp_path, "mix") is None


def _pages(root, folder, out):  # noqa: F811
    """The pages of the fixture's units, with the recorded backtests of ``folder``."""
    site_build.build(out, templates=TEMPLATES,
                     sections=(site.units_section(root, None, backtests=folder),))  # fmt: skip
    return out


def test_the_page_shows_each_step_and_the_pool_as_it_grows(root, tmp_path):  # noqa: F811
    gated = _sleeve(0.0, 0.01, seed=2, label="rejected")
    world = {"pair": _sleeve(0.0006, 0.01, seed=1), "hold-a@calm": gated}
    report = climb_report.run("mix", world, DAYS, 0.10, (1.0, 3.0), 40, 0, _quiet)
    folder = tmp_path / "backtests"
    (folder / climb_report.CLIMBS).mkdir(parents=True)
    (folder / climb_report.CLIMBS / "mix.json").write_text(climb_report.dumps(report))
    assert climb_report.published(folder, "mix") == json.loads(climb_report.dumps(report))
    page = (_pages(root, folder, tmp_path / "dist") / "portfolios" / "mix.html").read_text()
    assert "up to 1× the capital" in page and "up to 3× the capital" in page
    first = report["climbs"][0]["steps"][0]
    assert first["chosen"] == "pair"
    assert f">{first['after']['sharpe']:.2f}<" in page and f">{first['after']['use']:.0%}<" in page
    lead = first["best"][0]
    assert f">{lead['score'] * report['per_year']:+.2%}<" in page
    assert 'href="../strategies/hold-a.html"' in page and "only in calm" in page
    assert ">rejected<" in page and ">yes<" in page and ">no<" in page
    assert f"{report['search']['trials']:,} trials" in page and "No climb yet." not in page


def test_the_page_says_how_many_trials_the_verdict_counts(root, tmp_path):  # noqa: F811
    (root / "portfolios" / "mix.yaml").write_text(
        "name: M\ndescription: D\nstatus: prelive\nweighting: shared_pool\n"
        "strategies:\n  - strategy: pair\n"
        "pool:\n  search: {trials: 98765, variance: 2.5}\n")  # fmt: skip
    report = climb_report.run("mix", _world(), DAYS, 0.10, (1.0,), 20, 0, _quiet)
    folder = tmp_path / "backtests"
    (folder / climb_report.CLIMBS).mkdir(parents=True)
    (folder / climb_report.CLIMBS / "mix.json").write_text(climb_report.dumps(report))
    page = (_pages(root, folder, tmp_path / "dist") / "portfolios" / "mix.html").read_text()
    assert f"These climbs made {report['search']['trials']:,} trials." in page
    assert "The pool's verdict counts 98,765, with every earlier climb for it." in page


def test_only_a_portfolio_s_page_looks_for_a_climbed_pool(root, tmp_path, monkeypatch):  # noqa: F811
    asked = []
    monkeypatch.setattr(climb_report, "published", lambda _f, uid: asked.append(uid))
    _pages(root, tmp_path / "backtests", tmp_path / "dist")
    assert asked == ["mix"]
