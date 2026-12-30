"""Which of a unit's two records counts, and what its page then shows (#3942)."""

# Reads data: site

from dataclasses import replace
from types import SimpleNamespace

import pytest

from open_familyoffice import backtests, climb, units
from open_familyoffice.evaluation import verdict
from open_familyoffice.evaluation.evaluation import WARNING, Estimate
from open_familyoffice.phases import judged
from open_familyoffice.site import home, site, tearsheet_view, unit_index
from open_familyoffice.site_parts.checks import checks
from open_familyoffice.store.store import Store
from tests.test_backtests_site import NET, SERIES, _build, _kept
from tests.test_tearsheet import _record, _series
from tests.test_units import root  # noqa: F401  (a fixture)

NOW = verdict.PROTOCOL_VERSION
RUN = "2026-11-29T12:00:00+00:00"  # the ``run`` of the record that _kept writes


def _evaluation(protocol=None, at="2026-12-25T00:00:00+00:00", unit="pair"):
    """A "candidate" evaluation that ``protocol`` judged. The repo's record is "rejected"."""
    found = _record(_series([0.01, -0.02, 0.03, 0.01]), unit)
    stamp = {} if protocol is None else {verdict.PROTOCOL: Estimate(protocol)}
    return replace(found, at=at, metrics=found.metrics | stamp)


def _pair(root, tmp_path, **kwargs):  # noqa: F811
    """The registry, its strategy "pair" and that strategy's recorded backtest."""
    _kept(root, tmp_path / "backtests", **kwargs)
    registry = units.load(root)
    unit = registry.strategies["pair"]
    return registry, unit, backtests.load(unit, tmp_path / "backtests")


def _context(root, version):  # noqa: F811
    registry = units.load(root)
    return backtests.context_fingerprint(registry, registry.strategies["pair"], version)


# The choice


def test_an_evaluation_with_no_protocol_is_older_than_a_repo_record(root, tmp_path):  # noqa: F811
    registry, unit, kept = _pair(root, tmp_path)
    late = _evaluation()  # a month after the backtest, and still older by its rule
    assert judged.choose(late, kept, registry, unit) == judged.Choice(
        None, late, None, verdict.applies(False)
    )


def test_the_newer_protocol_counts_whatever_the_times(root, tmp_path):  # noqa: F811
    old = _context(root, 7)
    registry, unit, kept = _pair(root, tmp_path, context=old)
    early = _evaluation(NOW, at="2026-01-01T00:00:00+00:00")
    assert judged.choose(early, kept, registry, unit) == judged.Choice(
        early, None, verdict.applies(False), 7
    )
    late = _evaluation(6)
    assert judged.choose(late, kept, registry, unit) == judged.Choice(None, late, 6, 7)


def test_the_later_time_counts_with_the_same_protocol(root, tmp_path):  # noqa: F811
    registry, unit, kept = _pair(root, tmp_path)
    for at, counts in (("2026-11-29T11:59:59+00:00", False), (RUN, True),
                       ("2026-11-29T13:30:00+02:00", False),  # 11:30 UTC, though its text is later
                       ("2026-11-29T12:00:01+00:00", True)):  # fmt: skip
        found = _evaluation(NOW, at=at)
        choice = judged.choose(found, kept, registry, unit)
        assert (choice.record, choice.old) == ((found, None) if counts else (None, found)), at


def test_a_bump_that_did_not_change_the_rule_for_a_unit_is_no_newer(root, tmp_path):  # noqa: F811
    """Protocol 8 changed the rule only for edges, and 10 only for futures. "pair" has neither."""
    registry, unit, kept = _pair(root, tmp_path, context=_context(root, 7))
    early = _evaluation(8, at="2026-01-01T00:00:00+00:00")
    assert judged.choose(early, kept, registry, unit) == judged.Choice(None, early, 7, 7)
    edged = replace(unit, edges=(SimpleNamespace(),))  # protocol 8 did change the rule for it
    assert judged.choose(early, kept, registry, edged) == judged.Choice(early, None, 8, 7)


def test_with_one_record_or_none_that_one_counts(root, tmp_path):  # noqa: F811
    registry, unit, kept = _pair(root, tmp_path)
    found = _evaluation(NOW)
    now = verdict.applies(False)
    assert judged.choose(None, kept, registry, unit) == judged.Choice(None, None, None, now)
    assert judged.choose(found, None, registry, unit) == judged.Choice(found, None, now, None)
    assert judged.choose(None, None, registry, unit) == judged.Choice(None, None, None, None)


def test_with_no_registry_or_no_known_version_the_time_decides(root, tmp_path):  # noqa: F811
    registry, unit, kept = _pair(root, tmp_path, context="0" * 64)  # its costs changed since
    late, early = _evaluation(), _evaluation(at="2026-01-01T00:00:00+00:00")
    assert judged.choose(late, kept, registry, unit) == judged.Choice(late, None, None, None)
    assert judged.choose(early, kept, registry, unit) == judged.Choice(None, early, None, None)
    stamped = _evaluation(NOW, at="2026-01-01T00:00:00+00:00")
    assert judged.choose(stamped, kept, None, unit) == judged.Choice(None, stamped, None, None)


def test_a_portfolio_s_record_names_its_protocol(root):  # noqa: F811
    from datetime import date

    registry = units.load(root)
    mix = registry.portfolios["mix"]
    bare = backtests.Recorded({"run": RUN}, True)
    assert judged.repo_protocol(bare, registry, mix) is None  # a record from before #3942
    named = backtests.Recorded({"run": RUN, verdict.PROTOCOL: 8}, True)
    assert judged.repo_protocol(named, registry, mix) == 8  # not cut to a strategy's version
    found = _evaluation(8, at="2026-01-01T00:00:00+00:00", unit="mix")
    assert judged.choose(found, named, registry, mix) == judged.Choice(None, found, 8, 8)
    # Version 16 applies only to portfolios whose members were chosen by results (#4253).
    v10 = backtests.Recorded({"run": RUN, verdict.PROTOCOL: 10}, True)
    assert judged.repo_protocol(v10, registry, mix) == 10
    v16 = backtests.Recorded({"run": RUN, verdict.PROTOCOL: 16}, True)
    assert judged.repo_protocol(v16, registry, mix) == 15
    assert judged.repo_protocol(v16, registry, SimpleNamespace(holdings=())) == 15
    chosen = replace(mix, chosen_by_results=date(2026, 12, 25))
    assert judged.repo_protocol(v16, registry, chosen) == 16
    old_eval = _evaluation(15, at="2026-12-26T00:00:00+00:00", unit="mix")
    assert judged.choose(old_eval, v16, registry, chosen) == judged.Choice(None, old_eval, 15, 16)


def test_a_choice_without_rows_keeps_the_summary_and_drops_each_period_s_values():
    found = replace(_evaluation(14), bills=(0.0,) * 4, members={"a": (0.1,) * 4},
                    trades=((0, 1),), exposures=(1.0,) * 4)  # fmt: skip
    brief = judged.Choice(found, None, 14, 13).without_rows()
    empty = {"series": (), "bills": (), "members": {}, "trades": (), "exposures": ()}
    assert brief == judged.Choice(replace(found, **empty), None, 14, 13)
    assert brief.record.metrics == found.metrics and found.series  # the original keeps its rows
    assert judged.Choice(None, found, 13, 14).without_rows() == judged.Choice(
        None, replace(found, **empty), 13, 14)  # fmt: skip


# The guard


def test_the_guard_names_each_unit_that_would_show_an_older_verdict():
    found = _evaluation()
    fine = {"none": judged.Choice(None, None, None, None),
            "repo": judged.Choice(None, found, 12, 14),
            "same": judged.Choice(found, None, 14, 14),
            "alone": judged.Choice(found, None, None, None)}  # fmt: skip
    judged.check(fine)
    behind = {"b": judged.Choice(found, None, 13, 14), "a": judged.Choice(found, None, None, 1)}
    with pytest.raises(judged.StaleVerdictError) as error:
        judged.check(fine | behind)
    assert str(error.value) == (
        "the site would show an out-of-date verdict: a (protocol unknown, and 1 in the repo), "
        "b (protocol 13, and 14 in the repo)"
    )


def test_the_build_fails_when_a_page_would_show_an_older_verdict(root, tmp_path, monkeypatch):  # noqa: F811
    _kept(root, tmp_path / "backtests")
    stale = judged.Choice(_evaluation(), None, None, 14)
    monkeypatch.setattr(judged, "choose", lambda *args: stale)
    with pytest.raises(judged.StaleVerdictError, match="pair"):
        _build(root, tmp_path)


# The stamp


def test_each_verdict_records_its_protocol():
    rows = [[0.01, -0.02, 0.03, 0.01, 0.0, 0.02]]
    case = verdict.Case("strategies", "pair", RUN, RUN, RUN, rows, 0, 0.0, [0.0] * 6, 0.0, True)
    assert verdict.judge(case).metrics[verdict.PROTOCOL] == Estimate(NOW)
    flat = replace(case, rows=[[0.0] * 6])  # rejected with no Sharpe ratio to test
    assert verdict.judge(flat).metrics[verdict.PROTOCOL] == Estimate(NOW)


# The pages


def test_a_page_shows_the_repo_s_verdict_over_an_out_of_date_evaluation(root, tmp_path):  # noqa: F811
    Store(tmp_path / "store").evaluate(_evaluation())
    _kept(root, tmp_path / "backtests")
    page, index = _build(root, tmp_path, tmp_path / "store")
    assert ">Rejected</span>" in page and "Backtest in the repo, 29 Nov 2026, 12:00 UTC" in page
    assert "The evaluation on the Volume from 25 Dec 2026, 00:00 UTC is out of date" in page
    assert "Evaluation on the Volume (out of date)</th>" in page
    assert "The verdict above is the backtest in the repo's." in page
    row = '<td class="px-3 py-2 tabular-nums">{}</td><td class="px-3 py-2 tabular-nums">{}</td>'
    assert row.format("rejected", "candidate") in page and ">Decision rule</th>" in page
    assert row.format(f"Protocol {verdict.applies(False)}", "Not recorded") in page
    assert ">Rejected</span>" in index and "(backtest)" in index and "Candidate" not in index
    assert "+10.0%" in index  # the repo's return a year, from NET, not the evaluation's
    assert NET["a year"] == 0.1 and len(SERIES) == 26


def test_a_page_shows_a_newer_evaluation_and_marks_nothing(root, tmp_path):  # noqa: F811
    Store(tmp_path / "store").evaluate(_evaluation(NOW))
    _kept(root, tmp_path / "backtests")
    page, index = _build(root, tmp_path, tmp_path / "store")
    assert ">Candidate</span>" in page and "Evaluation on the Volume, 25 Dec 2026" in page
    assert "is out of date" not in page and "(out of date)" not in page
    assert "The verdict above is the evaluation on the Volume's." in page
    same = f"Protocol {verdict.applies(False)}"
    assert page.count(f">{same}</td>") == 2  # both records name the rule
    assert ">Protocol</" not in page  # the stamp isn't in the table of the metrics
    assert "Candidate" in index and "(backtest)" not in index


def test_a_portfolio_s_page_uses_the_same_rule(root, tmp_path):  # noqa: F811
    store = Store(tmp_path / "store")
    store.evaluate(replace(_evaluation(unit="mix"), kind="portfolios"))
    shown = site._tearsheet("portfolios", units.load(root).portfolios["mix"], tmp_path / "store",
                            tmp_path / "backtests", units.load(root))  # fmt: skip
    assert shown["badge"].verdict == "candidate" and shown["superseded"] is None  # its only record


# The other readers


def test_the_climb_labels_a_strategy_by_the_record_that_counts(root, tmp_path):  # noqa: F811
    registry, _, _ = _pair(root, tmp_path)
    folder, store = tmp_path / "backtests", Store(tmp_path / "store")
    assert climb.labels(store, ["pair", "hold-a"], registry, folder) == {
        "pair": "rejected",
        "hold-a": climb.UNEVALUATED,
    }
    store.evaluate(_evaluation())
    assert climb.labels(store, ["pair"], registry, folder) == {"pair": "rejected"}
    assert climb.labels(store, ["pair"], registry, tmp_path / "none") == {"pair": "candidate"}
    store.evaluate(_evaluation(NOW))
    assert climb.labels(store, ["pair"], registry, folder) == {"pair": "candidate"}


def test_an_out_of_date_evaluation_never_led_the_ranking(root, tmp_path, monkeypatch):  # noqa: F811
    """The lead starts when the repo's record began to count, not at the old evaluation."""
    registry = units.load(root)
    folder = tmp_path / "backtests"
    record = {"run": RUN, verdict.PROTOCOL: NOW, "verdict": "candidate"}
    monkeypatch.setattr(unit_index, "kept", lambda *args: backtests.Recorded(record, True))
    seen = {}
    monkeypatch.setattr(home, "led_since", lambda units, added, evaluations, kept, unit: (
        seen.update(evaluations)))  # fmt: skip
    store = Store(tmp_path / "store")
    old, new = _evaluation(unit="mix"), _evaluation(NOW, unit="mix")
    for found in (old, new):
        store.evaluate(replace(found, kind="portfolios"))
    row = SimpleNamespace(unit=registry.portfolios["mix"], verdict="candidate", sharpe=1.0,
                          added=None)  # fmt: skip
    now = site.datetime.fromisoformat("2026-12-26T00:00:00+00:00")
    home.judge(registry, [row], root, tmp_path / "store", folder, now)
    assert [e.metrics.get(verdict.PROTOCOL) for e in seen["mix"]] == [Estimate(NOW)]


def test_a_version_for_futures_or_from_the_first_rule_is_read(root, tmp_path, monkeypatch):  # noqa: F811
    registry, unit, kept = _pair(root, tmp_path, context=_context(root, 1))
    assert judged.repo_protocol(kept, registry, unit) == 1
    found = _evaluation(10)  # protocol 10 changed the rule only for futures
    assert judged.choose(found, None, registry, unit).protocol == 9
    monkeypatch.setattr(judged, "reads_future", lambda reg, u: (reg, u) == (registry, unit))
    assert judged.choose(found, None, registry, unit).protocol == 10
    # Protocol 18 changed it only for futures whose rolls can move, and for each portfolio (#4029).
    assert judged.applied(18, registry, unit) == 15
    monkeypatch.setattr(
        judged, "moving_rolls", lambda reg, u: ("HE",) if (reg, u) == (registry, unit) else ()
    )
    assert judged.applied(18, registry, unit) == 18
    assert judged.applied(18, None, registry.portfolios["mix"]) == 18


def test_each_page_gets_its_own_climb_links_and_news(root, tmp_path, monkeypatch):  # noqa: F811
    monkeypatch.setattr(site.climb_report, "published", lambda folder, unit: (folder, unit))
    monkeypatch.setattr(site.emotions, "news", lambda kind, unit, store: (kind, unit.id, store))
    monkeypatch.setattr(site.site_graph, "by_ticker", lambda found, edges: {"AAA": "its links"})
    pages, folder, store = {}, tmp_path / "backtests", tmp_path / "store"
    site.units_section(root, store, folder)(lambda page, template, **c: pages.update({page: c}))
    assert pages["portfolios/mix.html"]["pool_climb"] == (folder, "mix")
    assert pages["strategies/pair.html"]["pool_climb"] is None
    assert pages["tickers/AAA.html"]["links"] == "its links"
    assert pages["tickers/AAA.html"]["news"] == ("tickers", "AAA", store)


def test_the_monte_carlo_paths_come_from_the_record_that_counts(monkeypatch):
    monkeypatch.setattr(tearsheet_view, "monte_carlo", lambda record, kept: (record, kept))
    found = _evaluation(NOW)
    assert tearsheet_view.view(found, None, None, None)["monte_carlo"] == (found, None)


def test_a_warning_loses_only_its_own_words():
    reason = f"{WARNING} (#231): X-rays of the list"
    _, [shown] = checks([{"name": "list", "passed": False, "reason": reason}])
    assert (shown.reason, shown.issue) == ("X-rays of the list", "#231")


def test_applied_applies_protocol_17_only_to_hourly_futures_strategies(root):  # noqa: F811
    from open_familyoffice.costs.contracts import Contract

    reg = units.load(root)
    fut = replace(reg.tickers["AAA"], contract=Contract(100, ("H",), "roll", "provider", "ratio"))
    reg = replace(reg, tickers={**reg.tickers, "AAA": fut})
    daily_s = replace(reg.strategies["pair"], horizon="daily")
    hourly_s = replace(reg.strategies["pair"], horizon="hourly")
    assert judged.applied(17, reg, hourly_s) == 17
    assert judged.applied(17, reg, daily_s) == 15
