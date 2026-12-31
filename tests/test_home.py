"""The home page: the newest units, the leader's time, the promotion rule and the page (#1708)."""

# Reads data: site

import subprocess
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from labinacan.site import build as site_build
from markupsafe import Markup

from open_familyoffice import units
from open_familyoffice.backtests import BENCHMARK, NET
from open_familyoffice.evaluation.out_of_sample import SELECTION
from open_familyoffice.site import home, site
from open_familyoffice.site import unit_index as si
from open_familyoffice.store.store import Store
from tests.test_backtests_site import _portfolio_record
from tests.test_tearsheet import _record, _series
from tests.test_unit_index import TEMPLATES, _git, _portfolios, _row
from tests.test_units import root  # noqa: F401  (a fixture)

NOW = datetime(2026, 12, 31, tzinfo=UTC)


def _kept(verdict, sharpe):
    """A recorded backtest with this verdict and net Sharpe ratio, and no series."""
    record = {"verdict": verdict, NET: {"sharpe": sharpe}, BENCHMARK: {}, "metrics": {}}
    return SimpleNamespace(record=record, run="2026-11-01T00:00:00+00:00", series=[], bills=[],
                           members={})  # fmt: skip


def _evaluation(at, verdict, sharpe):
    """A stand-in for a store evaluation at ``at``: what ``unit_index.standing`` reads."""
    return SimpleNamespace(at=at, verdict=verdict, sharpe=sharpe)


@pytest.fixture
def standings(monkeypatch):
    """Read a stand-in evaluation's verdict and Sharpe ratio straight from it."""
    real = si.standing

    def fake(unit, record, kept):
        if record is not None:
            return si.Standing(unit, record.verdict, record.sharpe)
        return real(unit, None, kept)

    monkeypatch.setattr(si, "standing", fake)


def _unit(id_, status="prelive"):
    return SimpleNamespace(id=id_, name=id_.title(), description=f"{id_} " * 80, status=status)


def test_newest_gives_at_most_five_newest_first_with_ties_by_id():
    rows = [
        _row(i, added=f"2026-11-{d:02d}T00:00:00+00:00")
        for i, d in [("a", 1), ("b", 2), ("c", 3), ("d", 3), ("e", 4), ("f", 5), ("g", 6)]
    ]
    assert [r.unit.id for r in home.newest(rows)] == ["g", "f", "e", "c", "d"]
    assert len(home.newest(rows)) == home.NEWEST
    assert [r.unit.id for r in home.newest(rows[:2])] == ["b", "a"]  # fewer: all of them
    assert home.newest([]) == []


def test_standing_reads_the_verdict_and_sharpe_ratio_as_the_row_does():
    unit = SimpleNamespace(id="p")
    found = si.standing(unit, None, _kept("candidate", 0.4))
    assert (found.unit, found.verdict, found.sharpe) == (unit, "candidate", 0.4)
    assert si.standing(unit, None, None) == si.Standing(unit, None, None)


def test_the_leader_s_time_is_from_its_last_change_of_lead(standings):
    units = [_unit("a"), _unit("b"), _unit("c")]
    added = {"a": "2026-10-01T00:00:00+00:00", "b": "2026-10-05T00:00:00+00:00",
             "c": "2026-10-09T00:00:00+00:00"}  # fmt: skip
    kept = {"a": _kept("candidate", 0.5), "b": _kept("candidate", 0.2)}  # c has no record
    evaluations = {
        "b": [_evaluation("2026-10-10T00:00:00+00:00", "candidate", 0.9),  # b leads
              _evaluation("2026-10-20T00:00:00+00:00", "candidate", 0.1),  # a leads again
              _evaluation("2026-11-02T01:00:00+01:00", "paper trade", 0.3)],  # b leads, in UTC
    }  # fmt: skip
    since = home.led_since(units, added, evaluations, kept, "b")
    assert since == "2026-11-02T00:00:00+00:00"
    assert home.led_since(units, added, evaluations, kept, "a") is None  # a doesn't lead now
    # a has led since it was added, the first change
    assert home.led_since(units, added, {}, kept, "a") == "2026-10-01T00:00:00+00:00"


def test_an_undated_leader_has_no_known_start_and_an_early_evaluation_stays(standings):
    units = [_unit("a"), _unit("b")]
    kept = {"a": _kept("candidate", 0.5), "b": _kept("candidate", 0.2)}
    assert home.led_since(units, {}, {}, kept, "a") is None  # led from the start
    # b's evaluation is older than its YAML's first commit: the commit doesn't undo it
    evaluations = {"b": [_evaluation("2026-10-01T00:00:00+00:00", "paper trade", 0.1)]}
    added = {"a": None, "b": "2026-10-02T00:00:00+00:00"}
    assert home.led_since(units, added, evaluations, kept, "b") == "2026-10-01T00:00:00+00:00"


def test_due_judges_a_time_in_another_zone_at_its_own_instant():
    east = datetime(2026, 12, 31, 5, tzinfo=timezone(timedelta(hours=5)))  # 00:00 in UTC
    best = _row("b", "paper trade", 1.0)
    assert not home.due(best, "a", "2026-12-03T01:00:00+00:00", east)  # an hour short
    assert home.due(best, "a", "2026-12-03T00:00:00+00:00", east)


def test_due_needs_a_new_best_with_the_verdict_that_led_four_weeks():
    best = _row("b", "paper trade", 1.0)
    lead = (NOW - home.LEAD).isoformat()
    assert home.due(best, None, lead, NOW)  # the first promotion: none is live
    assert home.due(best, "a", lead, NOW)
    assert not home.due(best, "b", lead, NOW)  # it is live already
    assert not home.due(_row("b", "candidate", 1.0), "a", lead, NOW)
    assert not home.due(best, "a", None, NOW)  # the lead's start is unknown
    assert not home.due(None, "a", lead, NOW)
    assert not home.due(best, "a", "2026-12-04T00:00:01+00:00", NOW)  # a second short
    assert home.due(best, "a", "2026-12-03T00:00:00+00:00", NOW.replace(tzinfo=None))  # no zone


def test_the_paper_trade_part_with_none_live_a_live_best_and_a_live_other():
    a = _row("a", "paper trade", 1.0)
    b = _row("b", "candidate", 0.5)
    for r in (a, b):
        r.unit.status = "prelive"
    none = home.paper_trade([b, a], {}, "2026-11-01T00:00:00+00:00", NOW)
    assert (none.live, none.best, none.same, none.due) == (None, a, False, True)
    assert none.until == "2026-11-29T00:00:00+00:00"
    a.unit.status = "live"
    same = home.paper_trade([a, b], {"a": "2026-10-01T00:00:00+00:00"}, None, NOW)
    assert (same.live, same.live_since, same.same, same.due, same.until) == (
        a,
        "2026-10-01T00:00:00+00:00",
        True,
        False,
        None,
    )
    a.unit.status, b.unit.status = "prelive", "live"
    other = home.paper_trade([a, b], {"b": None}, "2026-12-30T00:00:00+00:00", NOW)
    assert (other.live, other.best, other.same, other.due, other.live_since) == (
        b,
        a,
        False,
        False,
        None,
    )
    empty = home.paper_trade([], {}, None, NOW)
    assert (empty.live, empty.best, empty.same, empty.due) == (None, None, False, False)


def test_a_live_portfolio_that_only_its_choice_caps_keeps_its_place_against_a_weaker_best():
    live, weak = _row("live", "candidate", 1.4), _row("weak", "paper trade", 0.9)
    live.unit.status = "live"
    lead = "2026-11-01T00:00:00+00:00"  # more than 4 weeks before NOW

    def trade(best, capped=("live",)):
        found = home.paper_trade([live, best], {}, lead, NOW, capped)
        assert found.live is live and found.best is best
        return found.due, found.held

    assert trade(weak) == (False, True)
    assert trade(weak, capped=()) == (True, False)  # another check fails too: the usual rule
    assert trade(weak, capped=("other",)) == (True, False)
    assert trade(_row("equal", "paper trade", 1.4)) == (True, False)
    assert trade(_row("strong", "paper trade", 1.5)) == (True, False)
    assert trade(_row("bare", "paper trade", None)) == (True, False)  # nothing to compare


def test_a_live_portfolio_that_leads_is_never_due():
    live = _row("live", "paper trade", 1.0)
    live.unit.status = "live"
    found = home.paper_trade([live], {}, "2026-11-01T00:00:00+00:00", NOW)
    assert found.same and not found.due and not found.held


def test_the_decision_reads_the_live_portfolio_s_own_two_records(root, tmp_path, monkeypatch):  # noqa: F811
    store = _paper_trade_store(root, tmp_path)
    _portfolio_record(root, tmp_path)
    for path in [*(root / "strategies").glob("*.yaml"), root / "portfolios" / "mix.yaml"]:
        path.write_text(path.read_text().replace("status: prelive", "status: live"))
    registry, real, kinds, seen = units.load(root), Store.evaluations, [], []
    monkeypatch.setattr(
        Store, "evaluations", lambda self, kind, unit: kinds.append(kind) or real(self, kind, unit)
    )
    monkeypatch.setattr(home, "_capped", lambda *args: seen.append(args) or False)
    folder = tmp_path / "backtests"
    portfolios = list(registry.portfolios.values())
    facts = si.facts("portfolios", portfolios, store, folder, registry, root)
    home.judge(registry, [f["row"] for f in facts.values()], root, store, folder, NOW)
    ((unit, evaluations, kept, given),) = seen  # the live one only
    assert (unit.id, len(evaluations), given) == ("mix", 1, registry)
    assert kept.record["portfolio"] == "mix" and set(kinds) == {"portfolios"}


def test_the_place_is_judged_by_the_ratios_that_the_ranking_counts():
    live, best = _row("live", "candidate", 1.6), _row("best", "paper trade", 1.5)
    past = _row("past", "candidate", 1.4)
    assert home.kept_live(best, live, True, {})
    assert not home.kept_live(best, live, True, {"live": past})  # 1.4 without hindsight
    assert home.kept_live(best, live, True, {"best": past})
    assert not home.kept_live(best, live, True, {"live": None})  # no figure without hindsight
    assert not home.kept_live(best, live, True, {"best": None})
    assert not home.kept_live(best, _row("live", "candidate"), True, {})
    assert not home.kept_live(best, live, False, {})
    assert not home.kept_live(None, live, True, {}) and not home.kept_live(best, None, True, {})
    assert not home.kept_live(best, replace(best, sharpe=2.0), True, {})  # it is the best itself


def _checks(**failed):
    """A record's checks in the verdict's order. Each name in ``failed`` doesn't pass."""
    names = ("oracle", "dsr", "stepm", "excess", "drawdown", SELECTION)
    return [(n, n not in failed and n != SELECTION) for n in names]


def test_the_record_that_counts_says_whether_only_the_choice_caps(monkeypatch):
    def capped(evaluations, kept, counts=None):
        chosen = SimpleNamespace(record=counts)
        monkeypatch.setattr(home.judged, "choose", lambda *args: seen.append(args) or chosen)
        return home._capped(unit, evaluations, kept, registry)  # noqa: SLF001

    seen, unit, registry = [], _unit("p"), SimpleNamespace()
    kept = _kept("candidate", 1.0)
    assert not capped([], None)
    assert not capped([], kept)  # a record with no checks
    kept.record["checks"] = [{"name": n, "passed": ok} for n, ok in _checks()]
    assert capped([], kept)
    kept.record["checks"] = [{"name": n, "passed": ok} for n, ok in _checks(stepm=1)]
    assert not capped([], kept)
    good, bad = (SimpleNamespace(verdict="candidate",
                                 checks=[SimpleNamespace(name=n, passed=ok) for n, ok in found])
                 for found in (_checks(), _checks(excess=1)))  # fmt: skip
    assert seen == [(None, None, registry, unit), *[(None, kept, registry, unit)] * 3]
    assert capped([bad, good], kept, counts=good) and seen[-1][0] is good  # the latest one
    assert not capped([good, bad], kept, counts=bad) and seen[-1][0] is bad


def test_went_live_is_the_last_commit_that_changed_the_status_line(tmp_path):
    reg = tmp_path / "registry"
    (reg / "portfolios").mkdir(parents=True)
    _git(tmp_path, "init", "-q")
    path = reg / "portfolios" / "mix.yaml"
    path.write_text("name: Mix\nstatus: prelive\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "add", when="2026-10-01T00:00:00+00:00")
    assert home.went_live(reg, "mix") is None  # never live
    path.write_text("name: Mix\nstatus: live\n")
    _git(tmp_path, "commit", "-qam", "live", when="2026-11-01T12:00:00+02:00")
    path.write_text("name: Mixed\nstatus: live\n")
    _git(tmp_path, "commit", "-qam", "rename", when="2026-11-20T00:00:00+00:00")
    assert home.went_live(reg, "mix") == "2026-11-01T10:00:00+00:00"
    assert home.went_live(tmp_path / "nowhere", "mix") is None  # no checkout there


def _page(tmp_path, trade, parts, papers=None):
    """Build the site with a home page from this paper-trade part, and return its HTML."""
    rows = [_row(f"s{i}", "rejected", -0.5, f"2026-11-0{i + 1}T00:00:00+00:00") for i in range(6)]
    for r in rows:
        r.unit.description = "A rule. " * 40

    def section(render):
        render("index.html", "index.html", home=True, trade=trade, parts=parts, lead=4,
               described=home.DESCRIBED, shown=si.shown, papers=papers or {}, climbed=None,
               mapped=None, newest={"strategies": home.newest(rows), "portfolios": []})  # fmt: skip

    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(section,))
    return (out / "index.html").read_text()


def _parts(paper=None):
    tile = SimpleNamespace(label="Sharpe ratio", value="+1.23", note="Buy and hold: +0.40")
    ran = SimpleNamespace(
        start="2020-01-01", end="2026-12-01", equity=Markup("<svg id='growth'></svg>"), zoom=None
    )
    return {"tiles": [tile], "backtest": ran, "paper": paper}


def test_the_home_page_with_no_live_portfolio_shows_the_best_backtest(tmp_path):
    best = _row("best", "candidate", 1.0)
    best.unit.description = "The best."
    trade = home.PaperTrade(None, None, best, "2026-11-01T00:00:00+00:00", False)
    page = _page(tmp_path, trade, {"best": _parts()})
    assert "Not paper traded yet." in page and "+1.23" in page and "id='growth'" in page
    assert "led the ranking since 1 Nov 2026, but its verdict is not" in page
    assert 'href="../portfolios/best.html"' not in page  # the root is "" on the home page
    assert 'href="portfolios/best.html"' in page and "Paper trading" not in page
    # the newest strategies: five, newest first, with the badge, the ratio and the date
    assert page.count("Rejected") == home.NEWEST and "s0.html" not in page
    assert page.index("s5.html") < page.index("s1.html")
    assert "Sharpe -0.50" in page and "Added 6 Nov 2026" in page
    assert "All strategies" in page and "All portfolios" in page and "None yet." in page
    assert "A rule. " * 40 not in page and "..." in page  # the description is cut
    assert page.index("New strategies") < page.index("The portfolio we paper trade")
    assert page.index("The portfolio we paper trade") < page.index("the sources of prices")


def test_the_home_page_with_the_live_portfolio_as_the_best(tmp_path):
    live = _row("live", "paper trade", 1.0)
    live.unit.description = "Live."
    trade = home.PaperTrade(live, "2026-10-01T00:00:00+00:00", live, None, False)
    paper = SimpleNamespace(start="2026-10-01", end="2026-12-01", numbers=[("Return", "+2.0%")],
                            equity=Markup("<svg id='paper'></svg>"), zoom=None)  # fmt: skip
    page = _page(tmp_path, trade, {"live": _parts(paper)})
    assert "We paper trade Live, live since 1 Oct 2026." in page
    assert "The best backtest is" not in page and "Not paper traded yet." not in page
    assert "Paper trading" in page and "id='paper'" in page and "+2.0%" in page


def test_the_home_page_with_a_live_portfolio_that_is_not_the_best(tmp_path):
    live, best = _row("live", "paper trade", 0.5), _row("best", "paper trade", 1.0)
    live.unit.description = best.unit.description = "A pool."
    trade = home.PaperTrade(live, None, best, "2026-11-01T00:00:00+00:00", False)
    page = _page(tmp_path, trade, {"live": _parts(), "best": _parts()})
    assert 'The best backtest is <a class="' in page and ">Best</a>. We paper trade Live." in page
    assert "No paper record yet" in page
    assert "led the ranking since 1 Nov 2026: 4 weeks on 29 Nov 2026." in page
    due = home.PaperTrade(live, None, best, "2026-11-01T00:00:00+00:00", True)
    assert "and is due to be promoted." in _page(
        tmp_path, due, {"live": _parts(), "best": _parts()}
    )


def test_the_home_page_says_why_a_weaker_best_portfolio_waits(tmp_path):
    live, best = _row("live", "candidate", 1.5), _row("best", "paper trade", 1.0)
    live.unit.description = best.unit.description = "A pool."
    both = {"live": _parts(), "best": _parts()}
    since = "2026-11-01T00:00:00+00:00"
    page = _page(tmp_path, home.PaperTrade(live, None, best, since, False, True), both)
    assert "led the ranking since 1 Nov 2026. It doesn't replace Live, which has a higher" in page
    assert "4 weeks on" not in page and "due to be promoted" not in page
    page = _page(tmp_path, home.PaperTrade(live, None, best, None, False, True), both)
    assert "It doesn't replace Live" in page and "led the ranking since" not in page
    page = _page(tmp_path, home.PaperTrade(live, None, best, since, False), both)
    assert "It doesn't replace" not in page and "4 weeks on 29 Nov 2026." in page


def test_the_home_page_builds_with_no_store_and_shows_the_best_portfolio(root, tmp_path):  # noqa: F811
    _portfolio_record(root, tmp_path)  # mix is a candidate in the repo
    section = site.units_section(root, None, tmp_path / "backtests", now=NOW)
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    page = (tmp_path / "dist" / "index.html").read_text()
    assert "Not paper traded yet." in page and 'href="portfolios/mix.html"' in page
    assert "Read the paper on it" not in page  # mix has no paper
    assert "New strategies" in page and "New portfolios" in page
    assert "Candidate" in page and "(backtest)" in page


def test_the_home_page_with_no_portfolio_says_so(root, tmp_path):  # noqa: F811
    for path in (root / "portfolios").glob("*.yaml"):
        path.unlink()
    section = site.units_section(root, None, tmp_path / "backtests", now=NOW)
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    assert "No portfolio yet." in (tmp_path / "dist" / "index.html").read_text()


def test_the_home_page_reads_the_store_s_evaluations_and_live_dates(root, tmp_path, monkeypatch):  # noqa: F811
    for path in [*(root / "strategies").glob("*.yaml"), root / "portfolios" / "mix.yaml"]:
        path.write_text(path.read_text().replace("status: prelive", "status: live"))
    _portfolio_record(root, tmp_path)
    store = tmp_path / "store"
    store.mkdir()
    asked = {}
    monkeypatch.setattr(home, "went_live", lambda r, unit: asked.setdefault(unit, None))
    monkeypatch.setattr(
        home, "led_since", lambda *a: asked.update(led={k: list(v) for k, v in a[2].items()})
    )
    section = site.units_section(root, store, tmp_path / "backtests", now=NOW)
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    assert asked["led"] == {"mix": []} and "mix" in asked  # mix is live, with no evaluation
    assert "We paper trade A mix." in (tmp_path / "dist" / "index.html").read_text()


def test_as_of_is_the_store_s_copy_time_else_now(tmp_path):
    assert site._as_of(None, NOW) == NOW  # noqa: SLF001
    (tmp_path / site.STORE_READ_AT).write_text("2026-12-01T00:00:00+00:00\n")
    assert site._as_of(tmp_path, NOW) == datetime(2026, 12, 1, tzinfo=UTC)  # noqa: SLF001
    assert site._as_of(None, None).tzinfo is not None  # noqa: SLF001 (the clock, in UTC)


def test_the_home_page_is_listed_once_in_the_sitemap(root, tmp_path):  # noqa: F811
    section = site.units_section(root, None, tmp_path / "backtests", now=NOW)
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    sitemap = (tmp_path / "dist" / "sitemap.xml").read_text()
    assert sitemap.count("/</loc>") == 1  # labinacan's index.html and ours: one URL


def test_git_failure_gives_no_live_date(monkeypatch, tmp_path):
    def broken(*a, **k):
        raise subprocess.TimeoutExpired("git", 60)

    monkeypatch.setattr(subprocess, "run", broken)
    assert home.went_live(tmp_path, "mix") is None


def test_the_leader_s_time_comes_from_the_store_s_evaluations(root, tmp_path):  # noqa: F811
    _portfolios(root, 1)  # a-00, which leads by its id while neither has a record
    store = tmp_path / "store"
    store.mkdir()
    rows = _series([0.01 * ((-1) ** i) + 0.001 for i in range(60)])
    Store(store).evaluate(replace(_record(rows, unit="mix"), kind="portfolios"))  # 1 Mar 2026
    section = site.units_section(root, store, tmp_path / "backtests", now=NOW)
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    page = (tmp_path / "dist" / "index.html").read_text()
    assert "It has led the ranking since 1 Mar 2026, but its verdict is not" in page
    assert "ranking</a> for 4 weeks." in page


def test_the_section_writes_the_home_page_with_its_context(root, tmp_path):  # noqa: F811
    written = {}
    site.units_section(root, None, tmp_path / "backtests", now=NOW)(
        lambda rel, template, **context: written.setdefault(rel, (template, context))
    )
    template, context = written["index.html"]
    assert template == "index.html" and context["home"] is True and context["lead"] == 4
    assert "climbed" in context  # the chart of the best Sharpe ratio so far (#4978)


def _paper_trade_store(root, tmp_path, read_at=None):  # noqa: F811
    """A store where mix's one evaluation, on 1 Mar 2026, makes it a paper trade that leads."""
    _portfolios(root, 1)
    store = tmp_path / "store"
    store.mkdir()
    rows = _series([0.01 * ((-1) ** i) + 0.001 for i in range(60)])
    found = replace(_record(rows, unit="mix"), kind="portfolios", verdict="paper trade")
    Store(store).evaluate(found)
    if read_at:
        (store / site.STORE_READ_AT).write_text(read_at)
    return store


def _home_page(root, tmp_path, store, now):  # noqa: F811
    section = site.units_section(root, store, tmp_path / "backtests", now=now)
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    return (tmp_path / "dist" / "index.html").read_text()


def test_the_rule_is_judged_at_the_given_time_with_no_copy_time(root, tmp_path):  # noqa: F811
    store = _paper_trade_store(root, tmp_path)
    page = _home_page(root, tmp_path, store, datetime(2026, 3, 10, tzinfo=UTC))
    assert "since 1 Mar 2026: 4 weeks on 29 Mar 2026." in page and "due to be" not in page


def test_the_rule_is_judged_at_the_store_s_copy_time(root, tmp_path):  # noqa: F811
    store = _paper_trade_store(root, tmp_path, "2026-03-15T00:00:00+00:00")
    page = _home_page(root, tmp_path, store, NOW)  # NOW is months after the lead began
    assert "since 1 Mar 2026: 4 weeks on 29 Mar 2026." in page and "due to be" not in page
    store = tmp_path / "store"
    (store / site.STORE_READ_AT).write_text("2026-04-15T00:00:00+00:00")
    assert "and is due to be promoted." in _home_page(root, tmp_path, store, None)


def test_the_live_portfolio_s_date_comes_from_the_registry_s_history(root, tmp_path):  # noqa: F811
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "add", when="2026-10-01T00:00:00+00:00")
    for path in [*(root / "strategies").glob("*.yaml"), root / "portfolios" / "mix.yaml"]:
        path.write_text(path.read_text().replace("status: prelive", "status: live"))
    _git(root, "commit", "-qam", "live", when="2026-11-01T00:00:00+00:00")
    page = _home_page(root, tmp_path, None, NOW)
    assert "We paper trade A mix, live since 1 Nov 2026." in page


def test_a_cash_benchmark_s_standing_is_over_the_benchmark_column():
    returns = [0.01 * ((-1) ** i) + 0.002 for i in range(60)]
    record = _record(_series(returns, [0.001] * len(returns)))
    assert not record.bills  # so the bills come from the benchmark column only with cash
    cash = si.standing(SimpleNamespace(id="b", benchmark="cash"), record, None)
    raw = si.standing(SimpleNamespace(id="b"), record, None)
    assert cash.sharpe is not None and raw.sharpe is not None and cash.sharpe != raw.sharpe


def test_a_published_paper_is_linked_from_its_units_page_and_the_home_page(root, tmp_path):  # noqa: F811
    """A unit's published paper shows on its page and on the home page (#1846)."""
    _portfolio_record(root, tmp_path)
    paper = tmp_path / "papers" / "mix"
    paper.mkdir(parents=True)
    (paper / "README.md").write_text("# Mix\n\nIts page: portfolios/mix.html.\n")
    (paper / "paper.yml").write_text("title: Mix\n")
    section = site.units_section(root, None, tmp_path / "backtests", NOW, tmp_path / "papers")
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    link = 'href="research/mix/index.html">Read the paper on it</a>'
    assert link in (tmp_path / "dist" / "index.html").read_text()
    assert (
        'href="../research/mix/index.html">Read the paper on it</a>'
        in (tmp_path / "dist" / "portfolios" / "mix.html").read_text()
    )


def test_the_tickers_index_dates_each_ticker_from_the_registrys_git_history(root, tmp_path):  # noqa: F811
    _git(root, "init", "-q")
    _git(root, "add", ".")
    _git(root, "commit", "-qm", "add", when="2026-10-01T00:00:00+00:00")
    section = site.units_section(root, None, tmp_path / "backtests", NOW, tmp_path / "papers")
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(section,))
    assert (
        si.shown("2026-10-01T00:00:00+00:00")
        in (tmp_path / "dist" / "tickers" / "index.html").read_text()
    )


def test_the_page_s_tearsheet_parts_come_from_the_same_store_as_the_decision(root, tmp_path):  # noqa: F811
    store, folder = _paper_trade_store(root, tmp_path), tmp_path / "backtests"
    registry = units.load(root)
    rows = {kind: [f["row"] for f in si.facts(kind, list(getattr(registry, kind).values()), store,
                                              folder, registry, root).values()]
            for kind in si.KINDS}  # fmt: skip
    context = home.page(registry, rows, root, store, folder, NOW, lambda *args: {"args": args})
    asked = ("portfolios", registry.portfolios["mix"], store, folder, registry)
    assert context["trade"].due and context["parts"] == {"mix": {"args": asked}}


def test_replay_reads_the_standing_before_advancing_the_history(standings):
    def history():
        record = _evaluation("2026-10-01T00:00:00+00:00", "candidate", 0.9)
        yield record
        # A reader may release the evaluation as soon as the replay advances.
        del record.sharpe

    units = [_unit("a"), _unit("b")]
    kept = {"a": _kept("candidate", 0.5)}
    since = home.led_since(units, {}, {"b": history()}, kept, "b")
    assert since == "2026-10-01T00:00:00+00:00"


def test_ticker_links_request_only_usable_edges(root, tmp_path, monkeypatch):  # noqa: F811
    def builds(self, name, when, *, usable_only=False):
        assert (self.root, name, when, usable_only) == (tmp_path, site.NAME, NOW, True)
        return {"granger": (NOW, [link])}

    def collect(nodes, edges):
        assert set(nodes) == {"x", "y"}
        assert edges == [link]
        raise StopIteration

    link = SimpleNamespace(usable=True, source="x", target="y", q=0.01, method="granger", lag=1)
    monkeypatch.setattr(Store, "builds", builds)
    monkeypatch.setattr(site.site_graph, "nodes", lambda *args: {"x": None, "y": None})
    monkeypatch.setattr(site.site_graph, "by_ticker", collect)
    with pytest.raises(StopIteration):
        site.units_section(root, tmp_path, now=NOW)(None)


def test_judge_reads_each_portfolio_history_as_it_replays_it(tmp_path, monkeypatch, standings):
    units = [_unit("a"), _unit("b")]
    registry = SimpleNamespace(portfolios={u.id: u for u in units})
    rows = [_row("a", "candidate", 0.1), _row("b", "candidate", 0.8)]
    at = "2026-10-01T00:00:00+00:00"
    events = []
    records = {u.id: _kept("candidate", 0.1) for u in units}

    def evaluations(self, kind, key):
        assert kind == "portfolios"
        events.append(key)
        return [_evaluation(at, "candidate", 0.8)]

    def choose(record, saved, source, unit):
        assert source is registry and saved is records[unit.id]
        events.append(unit.id)
        return SimpleNamespace(record=record if unit.id == "b" else None)

    monkeypatch.setattr(Store, "evaluations", evaluations)
    monkeypatch.setattr(si, "kept", lambda kind, u, *args: records[u.id])
    monkeypatch.setattr(home.judged, "choose", choose)
    result = home.judge(registry, rows, tmp_path, tmp_path, tmp_path, NOW)
    assert events == ["a", "a", "b", "b"]
    assert result.since == at
