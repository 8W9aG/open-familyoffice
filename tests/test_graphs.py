"""The dependency graphs to build, and how a graph is built from the store (#427)."""

# Reads data: registry/graphs, site, units

import json
import logging
import math
import random
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.evaluation.stats.haircut import bh
from open_familyoffice.evaluation.trials import Ledger
from open_familyoffice.graph import graphs
from open_familyoffice.graph.graphs import (
    FREQUENCIES,
    MACRO,
    TRANSFORMS,
    Graph,
    Member,
    build,
    changes,
    events,
    grid,
    save,
)
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source, load
from tests.test_units import root  # noqa: F401  (a fixture)

AS_OF = datetime(2026, 1, 1, tzinfo=UTC)


def _ts(*args):
    return datetime(*args, tzinfo=UTC).timestamp()


@pytest.fixture(autouse=True)
def short_history(monkeypatch):
    """These walks span a few years, so let them join a PCMCI run. The rule has its own tests."""
    monkeypatch.setattr(graphs, "MIN_YEARS", 1)


# The graphs


def test_the_macro_graph_has_the_post_s_33_members_in_registered_datasets():
    macro = MACRO
    assert macro.name == "macro"
    assert len(macro.members) == 33
    assert len({m.source for m in macro.members}) == 33
    datasets = load().datasets
    for m in macro.members:
        assert m.source.dataset in datasets
        assert m.frequency in FREQUENCIES
        assert m.transform in TRANSFORMS
    keys = {m.key for m in macro.members}
    assert {"fred/DGS10", "fred/GDP", "yahoo-finance/^IRX", "yahoo-finance/SPY"} <= keys
    by = {m.key: m for m in macro.members}
    assert by["fred/GDP"].frequency == "quarterly"
    assert by["fred/CPIAUCSL"].frequency == "monthly"
    assert by["yahoo-finance/CL=F"].transform == "diff"  # it went below 0 in 2020
    assert by["fred/DGS10"].transform == "diff"


# The grid


def test_the_daily_grid_is_every_weekday():
    days = grid("daily", date(2026, 1, 2), date(2026, 1, 6))  # a Friday to a Tuesday
    assert days == [date(2026, 1, 2), date(2026, 1, 5), date(2026, 1, 6)]


def test_the_monthly_and_quarterly_grids_are_the_period_ends():
    assert grid("monthly", date(2024, 1, 15), date(2024, 3, 31)) == [
        date(2024, 1, 31), date(2024, 2, 29), date(2024, 3, 31)]  # fmt: skip
    assert grid("quarterly", date(2023, 3, 31), date(2024, 6, 29)) == [
        date(2023, 3, 31), date(2023, 6, 30), date(2023, 9, 30), date(2023, 12, 31),
        date(2024, 3, 31)]  # fmt: skip


def test_the_weekly_grid_is_every_sunday():
    days = grid("weekly", date(2026, 1, 3), date(2026, 1, 18))  # a Saturday to a Sunday
    assert days == [date(2026, 1, 4), date(2026, 1, 11), date(2026, 1, 18)]


def test_the_grid_refuses_an_unknown_frequency():
    message = "^frequency 'hourly' is not one of quarterly, monthly, weekly, daily$"
    with pytest.raises(ValueError, match=message):
        grid("hourly", date(2026, 1, 1), date(2026, 2, 1))


# Changes, point-in-time


def test_a_date_is_read_at_its_end_from_the_values_public_by_then():
    found = [
        (_ts(2026, 1, 5, 15), "2026-01-05", 100.0),
        (_ts(2026, 1, 6, 0, 0, 1), "2026-01-06", 110.0),
        (_ts(2026, 1, 7, 0, 0, 1), "2026-01-07", 121.0),
    ]
    days = [date(2026, 1, 5), date(2026, 1, 6), date(2026, 1, 7), date(2026, 1, 8)]
    # A value public a second after a date's end waits for the next date.
    assert changes(found, days, "diff") == [None, 10.0, 11.0, 0.0]


def test_daily_bars_public_a_day_late_give_one_new_value_each_weekday():
    days = grid("daily", date(2026, 1, 5), date(2026, 1, 16))
    found = [(_ts(d.year, d.month, d.day, 4) + 86400, f"{d.isoformat()}T04:00:00+00:00",
              float(i + 1)) for i, d in enumerate(days)]  # fmt: skip
    out = changes(found, days, "diff")
    assert out[0] is None and out[1] is None  # the first bar is public on the 6th
    assert out[2:] == [1.0] * (len(days) - 2)  # Monday reads Friday's bar, Tuesday Monday's


def test_a_revision_is_read_in_the_vintage_known_then_not_as_a_change():
    found = [
        (_ts(2026, 2, 10), "2026-01-01", 100.0),
        (_ts(2026, 3, 10), "2026-02-01", 101.0),
        (_ts(2026, 3, 12), "2026-01-01", 99.0),
        (_ts(2026, 4, 10), "2026-03-01", 102.0),
    ]
    days = [date(2026, 2, 28), date(2026, 3, 31), date(2026, 4, 30)]
    out = changes(found, days, "log")
    # March reads February's 101 against January's revised 99, not the 100 known before.
    assert out[0] is None
    assert out[1] == pytest.approx(math.log(101 / 99))
    assert out[2] == pytest.approx(math.log(102 / 101))


def test_a_date_with_no_new_value_has_no_change():
    found = [(_ts(2026, 1, 1), "2025-12-31", 5.0), (_ts(2026, 1, 2), "2026-01-01", 6.0)]
    assert changes(found, [date(2026, 1, 2), date(2026, 1, 3), date(2026, 1, 4)], "diff") == [
        None, 0.0, 0.0]  # fmt: skip


def test_an_older_value_public_late_doesnt_move_the_latest():
    found = [(_ts(2026, 1, 2), "2026-01-01", 5.0), (_ts(2026, 1, 3), "2026-01-02", 7.0),
             (_ts(2026, 1, 4), "2025-12-01", 1.0)]  # fmt: skip
    assert changes(found, [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 3)], "diff") == [
        None, 2.0, 0.0]  # fmt: skip


def test_changes_refuse_an_unknown_transform_and_a_log_of_zero():
    with pytest.raises(ValueError, match="^transform 'pct' is not one of log, diff$"):
        changes([], [], "pct")
    found = [(_ts(2026, 1, 1), "2025-12-31", 5.0), (_ts(2026, 1, 2), "2026-01-01", -1.0)]
    with pytest.raises(ValueError, match="^a log change needs values above 0, not 5.0 and -1.0$"):
        changes(found, [date(2025, 12, 31), date(2026, 1, 1)], "log")
    zero = [(_ts(2026, 1, 1), "2025-12-31", 0.0), (_ts(2026, 1, 2), "2026-01-01", 1.0)]
    with pytest.raises(ValueError, match="needs values above 0, not 0.0 and 1.0$"):
        changes(zero, [date(2025, 12, 31), date(2026, 1, 1)], "log")


# Events from the store


# Building a graph


def _walks(store, n=700, seed=3, lead=0.6, start=date(2023, 1, 2)):
    """Two daily price series: B's return follows A's by a day. And an unrelated C."""
    r = random.Random(seed)
    a, b, c, ra = [100.0], [50.0], [10.0], 0.0
    for _ in range(n - 1):
        step = r.gauss(0, 0.01)
        b.append(b[-1] * math.exp(lead * ra + r.gauss(0, 0.005)))
        a.append(a[-1] * math.exp(step))
        c.append(c[-1] * math.exp(r.gauss(0, 0.01)))
        ra = step
    days = [d for d in (start + timedelta(days=i) for i in range(2 * n)) if d.weekday() < 5][:n]
    sources = {}
    for name, values in (("A", a), ("B", b), ("C", c)):
        src = Source("yahoo-finance", name)
        bars = [Bar(f"{d.isoformat()}T04:00:00+00:00", {"Close": v})
                for d, v in zip(days, values, strict=True)]  # fmt: skip
        store.record(src, bars, datetime(2025, 12, 1, tzinfo=UTC))
        sources[name] = src
    return sources


def test_a_planted_lead_is_found_point_in_time_and_q_spans_the_whole_graph(tmp_path):
    store = Store(tmp_path)
    s = _walks(store)
    g = Graph("g", tuple(Member(s[k], "daily") for k in "ABC"))
    built = build(store, g, AS_OF)
    assert built.skipped == []
    assert len(built.edges) == 3 * 2 * 5  # three pairs, both ways, five lags
    by = {(e.source[-1], e.target[-1], e.lag): e for e in built.edges}
    lead = by["A", "B", 1]
    assert lead.sign == 1 and lead.q < 0.01 and lead.frequency == "daily"
    assert lead.size == pytest.approx(0.6, abs=0.1)
    assert by["B", "A", 1].q > 0.1  # the lead runs one way only
    assert [e.q for e in built.edges] == pytest.approx(bh([e.p for e in built.edges]))


def _monthly(store, first_year):
    src = Source("fred", "M")
    r = random.Random(9)
    level, bars = 100.0, []
    for y in range(first_year, 2026):
        for m in range(1, 13):
            level *= math.exp(r.gauss(0, 0.01))
            public = datetime(y, m, 1, tzinfo=UTC) + timedelta(days=45)
            bars.append(Bar(f"{y}-{m:02d}-01T00:00:00+00:00",
                            {"value": level, KNOWN: public.timestamp()}))  # fmt: skip
    store.record(src, bars, datetime(2025, 12, 1, tzinfo=UTC))
    return src


def test_a_pair_is_tested_at_its_slower_frequency_on_the_dates_both_have(tmp_path):
    store = Store(tmp_path)
    s = _walks(store, n=5900, start=date(2003, 6, 2))
    monthly = _monthly(store, 2003)
    built = build(store, Graph("g", (Member(s["A"], "daily"), Member(monthly, "monthly"))), AS_OF)
    assert built.skipped == []
    assert len(built.edges) == 10
    assert {e.frequency for e in built.edges} == {"monthly"}
    # Month ends from when both have a change, with the last fifth held out.
    first = built.edges[0]
    assert first.start.endswith(("-30", "-31"))
    assert "2003-06-30" <= first.start <= "2003-08-31"
    assert first.end < "2023-12-31"


def test_a_pair_with_too_few_dates_is_skipped_and_said_why(tmp_path):
    store = Store(tmp_path)
    s = _walks(store, n=1300)
    monthly = _monthly(store, 2023)
    built = build(store, Graph("g", (Member(s["A"], "daily"), Member(monthly, "monthly"))), AS_OF)
    assert built.edges == []
    assert len(built.skipped) == 1
    assert built.skipped[0].startswith("yahoo-finance/A -> fred/M: each period has ")
    assert built.skipped[0].endswith(", too few for 5 lags")


def test_a_graph_with_no_values_skips_every_pair(tmp_path):
    g = Graph("g", (Member(Source("fred", "X"), "daily"), Member(Source("fred", "Y"), "daily")))
    assert build(Store(tmp_path), g, AS_OF) == graphs.Built([], ["fred/X -> fred/Y: no values"])


def test_save_counts_each_test_in_the_ledger_and_keeps_the_graph(tmp_path):
    store = Store(tmp_path)
    s = _walks(store)
    g = Graph("g", (Member(s["A"], "daily"), Member(s["B"], "daily")))
    built = save(store, g, AS_OF, agent="agent-x")
    trials = Ledger(tmp_path).trials("graph-g")
    assert len(trials) == len(built.edges) == 20  # 2 directions x 5 lags, for each method
    assert [e.method for e in built.edges] == ["granger"] * 10 + ["pcmci"] * 10
    assert trials[10].choices["method"] == "pcmci"
    first = trials[0]
    assert (first.strategy, first.agent, first.at) == ("graph-g", "agent-x", AS_OF.isoformat())
    assert first.choices == {
        "method": "granger",
        "source": "yahoo-finance/A",
        "target": "yahoo-finance/B",
        "lag": 1,
        "frequency": "daily",
    }
    as_of, edges = store.graph("g", AS_OF)
    assert as_of == AS_OF and edges == built.edges


def test_a_pcmci_failure_keeps_the_granger_build_in_the_store_the_ledger_and_the_page(
        tmp_path, monkeypatch, caplog):  # fmt: skip
    from labinacan.site import build as site_build

    from open_familyoffice.site import site
    from tests.test_site_units import TEMPLATES

    store = Store(tmp_path / "store")
    s = _walks(store)
    g = Graph(graphs.NAME, (Member(s["A"], "daily"), Member(s["B"], "daily")))

    def fail(*_a):
        raise MemoryError("pcmci ran out of memory")

    monkeypatch.setitem(graphs.BUILDERS, "pcmci", fail)
    caplog.set_level(logging.INFO, logger=graphs.log.name)
    with pytest.raises(MemoryError, match="^pcmci ran out of memory$"):
        save(store, g, AS_OF)
    kept = f"granger: kept 10 edges as of {AS_OF.isoformat()}"
    assert kept in [r.getMessage() for r in caplog.records if r.name == graphs.log.name]
    as_of, edges = store.graph(graphs.NAME, AS_OF)
    assert as_of == AS_OF and len(edges) == 10 and {e.method for e in edges} == {"granger"}
    assert store.builds(graphs.NAME, AS_OF).keys() == {"granger"}
    trials = Ledger(store.root).trials(f"graph-{graphs.NAME}")
    assert [t.choices["method"] for t in trials] == ["granger"] * 10
    monkeypatch.setattr(site, "graph", lambda _registry: g)
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES,
                     sections=(site.graphs_section(store=store.root, now=AS_OF),))  # fmt: skip
    page = (out / "graph" / "index.html").read_text()
    assert "Each method's latest build: Granger of 2026-01-01; PCMCI: no build yet." in page
    assert 'data-s="yahoo-finance/A" data-t="yahoo-finance/B" data-m="granger"' in page


# The ledger, in bulk


def test_add_all_numbers_after_the_family_s_last_trial_with_no_returns(tmp_path):
    ledger = Ledger(tmp_path)
    ledger.add("s", [("2026-01-01T00:00:00+00:00", 0.01)], AS_OF)
    out = ledger.add_all("graph-x", [{"lag": 1}, {"lag": 2}], AS_OF, family="s", agent="a")
    assert [t.number for t in out] == [2, 3]
    assert [t.choices for t in ledger.trials("s")] == [{}, {"lag": 1}, {"lag": 2}]
    assert ledger.trials("s")[2] == out[1]
    assert out[0].strategy == "graph-x" and out[0].returns == 0 and out[0].sharpe is None
    assert json.loads((tmp_path / "trials" / "s" / "3.json").read_text()) == []
    assert ledger.series("s", 3) == []
    alone = ledger.add_all("graph-y", [{}], AS_OF)
    assert [(t.family, t.agent) for t in alone] == [("graph-y", "")]


# The command line


def test_the_graph_command_builds_saves_and_reports(tmp_path, monkeypatch):
    from click.testing import CliRunner

    from open_familyoffice.cli import main

    store = Store(tmp_path)
    s = _walks(store)
    g = Graph("g", (Member(s["A"], "daily"), Member(s["B"], "daily")))
    monkeypatch.setattr(graphs, "graph", lambda _registry: g)
    monkeypatch.setattr(graphs, "NAME", "g")
    args = ["graph", "--store", str(tmp_path), "--as-of", AS_OF.isoformat()]
    result = CliRunner().invoke(main, args)
    assert result.exit_code == 0, result.output
    assert result.output.startswith(f"g as of {AS_OF.isoformat()}: 20 edges tested, ")
    assert ", 0 pairs skipped\n" in result.output
    assert "granger and pcmci: 1 pairs found by both (1 with the same sign, " in result.output
    assert store.graph("g", AS_OF)[0] == AS_OF
    later = datetime(2026, 2, 1, tzinfo=UTC)
    monkeypatch.setattr(graphs, "build", lambda *_a: graphs.Built([], ["x -> y: no values"]))
    out = CliRunner().invoke(main, ["graph", "--store", str(tmp_path), "--as-of",
                                    later.isoformat()]).output  # fmt: skip
    assert (
        "0 edges tested, 0 usable, 2 pairs skipped\n  skipped granger: x -> y: no values\n"
        "  skipped pcmci: x -> y: no values\n"
    ) in out


def test_the_graph_command_refuses_a_naive_time(tmp_path):
    from click.testing import CliRunner

    from open_familyoffice.cli import main

    naive = CliRunner().invoke(main, ["graph", "--store", str(tmp_path),
                                      "--as-of", "2026-01-01T00:00:00"])  # fmt: skip
    assert naive.exit_code != 0 and "--as-of 2026-01-01T00:00:00 needs a time zone" in naive.output


def test_the_graph_command_builds_as_of_now_by_default(tmp_path, monkeypatch):
    from click.testing import CliRunner

    from open_familyoffice.cli import main

    g = Graph("g", (Member(Source("fred", "X"), "daily"), Member(Source("fred", "Y"), "daily")))
    monkeypatch.setattr(graphs, "graph", lambda _registry: g)
    monkeypatch.setattr(graphs, "NAME", "g")
    before = datetime.now(UTC)
    result = CliRunner().invoke(main, ["graph", "--store", str(tmp_path)])
    assert result.exit_code == 0, result.output
    as_of, _ = Store(tmp_path).graph("g", datetime.now(UTC))
    assert as_of is None  # an empty graph keeps no line, but the build ran as of now
    stamp = datetime.fromisoformat(result.output.split(" as of ")[1].split(": ")[0])
    assert before <= stamp <= datetime.now(UTC)


def test_the_last_date_read_is_the_day_before_the_build(tmp_path, monkeypatch):
    store = Store(tmp_path)
    s = _walks(store)
    seen = []
    real = graphs.grid

    def spy(frequency, first, last):
        seen.append(last)
        return real(frequency, first, last)

    monkeypatch.setattr(graphs, "grid", spy)
    build(store, Graph("g", (Member(s["A"], "daily"), Member(s["B"], "daily"))),
          datetime(2026, 1, 1, 15, tzinfo=UTC))  # fmt: skip
    assert set(seen) == {date(2025, 12, 31)}


def test_a_log_change_works_below_one():
    found = [(_ts(2026, 1, 1), "2025-12-31", 0.5), (_ts(2026, 1, 2), "2026-01-01", 0.6)]
    out = changes(found, [date(2025, 12, 31), date(2026, 1, 1)], "log")
    assert out == [None, pytest.approx(math.log(0.6 / 0.5))]


def test_save_records_no_agent_by_default(tmp_path):
    store = Store(tmp_path)
    s = _walks(store)
    save(store, Graph("g", (Member(s["A"], "daily"), Member(s["B"], "daily"))), AS_OF)
    assert {t.agent for t in Ledger(tmp_path).trials("graph-g")} == {""}


@pytest.mark.filterwarnings("ignore")  # statsmodels warns of the rank-deficient fit
def test_a_pair_with_a_series_that_never_changes_is_skipped(tmp_path):
    store = Store(tmp_path)
    s = _walks(store)
    flat = Source("yahoo-finance", "FLAT")
    days = [line["time"] for line in store.records(s["A"])]
    store.record(flat, [Bar(t, {"Close": 5.0}) for t in days], datetime(2025, 12, 1, tzinfo=UTC))
    built = build(store, Graph("g", (Member(s["A"], "daily"), Member(flat, "daily"))), AS_OF)
    assert built.edges == []
    assert built.skipped == ["yahoo-finance/A -> yahoo-finance/FLAT: a p-value is outside [0, 1]"]


def test_a_log_change_into_zero_is_refused():
    found = [(_ts(2026, 1, 1), "2025-12-31", 5.0), (_ts(2026, 1, 2), "2026-01-01", 0.0)]
    with pytest.raises(ValueError, match="^a log change needs values above 0, not 5.0 and 0.0$"):
        changes(found, [date(2025, 12, 31), date(2026, 1, 1)], "log")


def test_a_daily_close_is_read_on_the_same_date_as_fred_s_value_for_that_day(tmp_path):
    store = Store(tmp_path)
    vix, qqq = Source("fred", "VIXCLS"), Source("yahoo-finance", "QQQ")
    days = ["2026-11-16", "2026-11-17", "2026-11-18"]
    # FRED dates VIXCLS's vintage the day of the value, so it is public at 00:00 the next day.
    seen = datetime(2026, 11, 27, tzinfo=UTC)
    store.record(vix, [Bar(f"{d}T00:00:00+00:00",
                           {"value": 20.0 + i, KNOWN: _ts(2026, 11, 17 + i)})
                       for i, d in enumerate(days)], seen)  # fmt: skip
    # Yahoo's bars carry 05:00 UTC, and these were back-filled after the fact.
    store.record(qqq, [Bar(f"{d}T05:00:00+00:00", {"Close": 100.0 + i})
                       for i, d in enumerate(days)], seen)  # fmt: skip
    dates = grid("daily", date(2026, 11, 16), date(2026, 11, 18))
    at = datetime(2026, 11, 28, tzinfo=UTC)
    fred = changes(events(store, Member(vix, "daily"), at), dates, "diff")
    close = changes(events(store, Member(qqq, "daily"), at), dates, "diff")
    assert fred == [None, 1.0, 1.0]
    assert close == [None, 1.0, 1.0]  # day D's close and day D's VIX on the same date


def test_a_value_public_at_the_build_s_time_counts(tmp_path):
    store, src = Store(tmp_path), Source("fred", "X")
    store.record(src, [Bar("2025-12-31T00:00:00+00:00", {"value": 1.0, KNOWN: AS_OF.timestamp()})],
                 datetime(2026, 1, 2, tzinfo=UTC))  # fmt: skip
    assert [v for _, _, v in events(store, Member(src, "daily"), AS_OF)] == [1.0]


# Events: each observation as first published, read at its own date


def test_fred_keeps_each_observation_s_first_vintage_read_at_its_own_date(tmp_path):
    store, src = Store(tmp_path), Source("fred", "GDP")
    q1, q2 = "2025-01-01T00:00:00+00:00", "2025-04-01T00:00:00+00:00"
    store.record(src, [Bar(q1, {"value": 1.0, KNOWN: _ts(2025, 4, 30)}),
                       Bar(q1, {"value": 1.1, KNOWN: _ts(2025, 5, 29)}),
                       Bar(q2, {"value": 2.0, KNOWN: _ts(2026, 7, 30)})],
                 datetime(2026, 8, 1, tzinfo=UTC))  # fmt: skip
    found = events(store, Member(src, "quarterly"), AS_OF)
    # The first quarter's revision is left out, and the second quarter was first published
    # after the build. The first quarter is read at the end of March.
    assert found == [(_ts(2025, 4, 1), q1, 1.0)]


def test_two_first_vintages_public_at_once_keep_the_first_written(tmp_path):
    store, src = Store(tmp_path), Source("fred", "X")
    at = _ts(2025, 3, 1)
    for value, seen in ((2.0, 2), (1.0, 3)):
        store.record(src, [Bar("2025-01-01T00:00:00+00:00", {"value": value, KNOWN: at})],
                     datetime(2025, 3, seen, tzinfo=UTC))  # fmt: skip
    assert [v for _, _, v in events(store, Member(src, "daily"), AS_OF)] == [2.0]


def test_a_value_first_published_at_the_build_s_time_counts(tmp_path):
    store, src = Store(tmp_path), Source("fred", "X")
    now = AS_OF.timestamp()
    store.record(src, [Bar("2025-12-31T00:00:00+00:00", {"value": 1.0, KNOWN: now}),
                       Bar("2025-12-30T00:00:00+00:00", {"value": 9.0, KNOWN: now + 1})],
                 datetime(2026, 1, 2, tzinfo=UTC))  # fmt: skip
    assert [v for _, _, v in events(store, Member(src, "daily"), AS_OF)] == [1.0]


def test_a_line_with_no_value_is_left_out(tmp_path):
    store, src = Store(tmp_path), Source("fred", "X")
    store.record(src, [Bar("2025-06-01T00:00:00+00:00", {"value": 1.0, KNOWN: _ts(2025, 6, 2)}),
                       Bar("2025-06-02T00:00:00+00:00", {KNOWN: _ts(2025, 6, 3)})],
                 datetime(2025, 7, 1, tzinfo=UTC))  # fmt: skip
    assert [t[:10] for _, t, _ in events(store, Member(src, "daily"), AS_OF)] == ["2025-06-01"]


def test_events_come_in_order_of_their_own_dates(tmp_path):
    store, src = Store(tmp_path), Source("fred", "CPI")
    jan, feb = "2025-01-01T00:00:00+00:00", "2025-02-01T00:00:00+00:00"
    store.record(src, [Bar(feb, {"value": 2.0, KNOWN: _ts(2025, 3, 10)}),
                       Bar(jan, {"value": 1.0, KNOWN: _ts(2025, 4, 5)})],
                 datetime(2025, 5, 1, tzinfo=UTC))  # fmt: skip
    found = events(store, Member(src, "monthly"), AS_OF)
    assert found == [(_ts(2025, 2, 1), jan, 1.0), (_ts(2025, 3, 1), feb, 2.0)]


def test_a_price_series_is_read_on_one_share_basis_at_its_own_dates(tmp_path):
    store, src = Store(tmp_path), Source("yahoo-finance", "XYZ")
    store.record(src, [Bar("2025-06-02T04:00:00+00:00", {"Close": 100.0})],
                 datetime(2025, 6, 2, 22, tzinfo=UTC))  # fmt: skip
    store.record(src, [Bar("2025-06-03T04:00:00+00:00", {"Close": 26.0, "Stock Splits": 4.0}),
                       Bar("2025-06-04T04:00:00+00:00", {"Dividends": 0.1})],
                 datetime(2025, 6, 3, 22, tzinfo=UTC))  # fmt: skip
    found = events(store, Member(src, "daily"), AS_OF)
    # Day 1 reads 25 on the split's basis, not 100. A bar with no close is left out.
    assert found == [(_ts(2025, 6, 3), "2025-06-02T04:00:00+00:00", 25.0),
                     (_ts(2025, 6, 4), "2025-06-03T04:00:00+00:00", 26.0)]  # fmt: skip
    assert changes(found, [date(2025, 6, 2), date(2025, 6, 3)], "log") == [
        None, pytest.approx(math.log(26 / 25))]  # fmt: skip


def test_a_back_filled_history_pulled_after_the_build_is_kept(tmp_path):
    store, src = Store(tmp_path), Source("yahoo-finance", "XYZ")
    store.record(src, [Bar("2025-06-02T04:00:00+00:00", {"Close": 10.0})],
                 datetime(2026, 3, 1, tzinfo=UTC))  # fmt: skip
    assert [v for _, _, v in events(store, Member(src, "daily"), AS_OF)] == [10.0]


def test_a_month_and_a_quarter_are_read_at_their_ends():
    assert graphs._end("2025-02-01T00:00:00+00:00", "monthly") == _ts(2025, 3, 1)
    for month, end in ((1, 4), (2, 4), (3, 4), (4, 7), (8, 10), (12, 13)):
        y, m = (2026, 1) if end == 13 else (2025, end)
        assert graphs._end(f"2025-{month:02d}-01T00:00:00+00:00", "quarterly") == _ts(y, m, 1)
    assert graphs._end("2025-06-02T23:30:00-05:00", "daily") == _ts(2025, 6, 4)  # 04:30 UTC
    # A weekly observation is dated on its week's last day, so it is read at that day's end.
    assert graphs._end("2025-06-07T00:00:00+00:00", "weekly") == _ts(2025, 6, 8)


def test_a_publication_lag_makes_no_lead(tmp_path):
    store = Store(tmp_path)
    tlt, dgs10 = Source("yahoo-finance", "TLT"), Source("fred", "DGS10")
    days = ["2026-11-16", "2026-11-17", "2026-11-18"]
    seen = datetime(2026, 11, 27, tzinfo=UTC)
    # FRED publishes DGS10 the day after; Yahoo's close is back-filled.
    store.record(dgs10, [Bar(f"{d}T00:00:00+00:00",
                             {"value": 4.0 + i, KNOWN: _ts(2026, 11, 18 + i)})
                         for i, d in enumerate(days)], seen)  # fmt: skip
    store.record(tlt, [Bar(f"{d}T05:00:00+00:00", {"Close": 90.0 + i})
                       for i, d in enumerate(days)], seen)  # fmt: skip
    dates = grid("daily", date(2026, 11, 16), date(2026, 11, 18))
    at = datetime(2026, 11, 28, tzinfo=UTC)
    assert changes(events(store, Member(dgs10, "daily"), at), dates, "diff") == [None, 1.0, 1.0]
    assert changes(events(store, Member(tlt, "daily"), at), dates, "diff") == [None, 1.0, 1.0]


@pytest.mark.filterwarnings("ignore")  # the two series are flat, so their fits are singular
def test_the_first_date_is_the_utc_date_of_the_first_value(tmp_path, monkeypatch):
    import time

    monkeypatch.setenv("TZ", "Pacific/Honolulu")  # UTC-10: 00:00 UTC is the day before there
    time.tzset()
    try:
        store = Store(tmp_path)
        for name in ("X", "Y"):
            bar = Bar("2025-06-01T00:00:00+00:00", {"value": 1.0, KNOWN: _ts(2025, 6, 2)})
            store.record(Source("fred", name), [bar], datetime(2025, 7, 1, tzinfo=UTC))
        seen = []
        real = graphs.grid
        monkeypatch.setattr(graphs, "grid", lambda f, a, b: seen.append(a) or real(f, a, b))
        build(store, Graph("g", tuple(Member(Source("fred", n), "daily") for n in "XY")), AS_OF)
        assert set(seen) == {date(2025, 6, 2)}  # read at 00:00 UTC on the 2nd
    finally:
        monkeypatch.undo()
        time.tzset()


def test_the_earliest_vintage_wins_whatever_order_it_was_written_in(tmp_path):
    store, src = Store(tmp_path), Source("fred", "X")
    jan = "2025-01-01T00:00:00+00:00"
    store.record(src, [Bar(jan, {"value": 2.0, KNOWN: _ts(2025, 3, 1)})],
                 datetime(2025, 3, 2, tzinfo=UTC))  # fmt: skip
    store.record(src, [Bar(jan, {"value": 1.0, KNOWN: _ts(2025, 2, 1)})],
                 datetime(2025, 3, 3, tzinfo=UTC))  # fmt: skip
    assert [v for _, _, v in events(store, Member(src, "monthly"), AS_OF)] == [1.0]


def test_a_member_with_no_values_has_no_changes():
    assert changes([], [date(2026, 1, 1), date(2026, 1, 2)], "diff") == [None, None]


def test_every_graph_member_is_a_registered_ticker_with_that_source():
    registry = load()
    sources = {s: t for t in registry.tickers.values() for s in t.sources}
    for member in MACRO.members:
        assert member.source in sources, f"{member.key} is not a registered ticker (#560)"
    fred = [sources[m.source] for m in MACRO.members if m.source.dataset == "fred"]
    assert len(fred) == 14 and not any(t.tradable for t in fred)


# One graph over every ticker (#572)


def test_the_members_come_from_the_registry_by_a_rule(root):  # noqa: F811
    registry = load(root)
    found, skipped = graphs.members(registry)
    assert {m.source.dataset for m in found} <= set(graphs.READ)
    assert all(m.frequency in graphs.FREQUENCIES and m.transform in graphs.TRANSFORMS
               for m in found)  # fmt: skip
    assert graphs.graph(registry) == Graph(graphs.NAME, found)


def test_a_yahoo_ticker_is_daily_and_a_fred_one_takes_its_table_entry(tmp_path):
    from types import SimpleNamespace

    def ticker(tid, dataset, symbol):
        return SimpleNamespace(id=tid, sources=(Source(dataset, symbol),))

    registry = SimpleNamespace(tickers={
        "SPY": ticker("SPY", "yahoo-finance", "SPY"), "CL": ticker("CL", "yahoo-finance", "CL=F"),
        "UNRATE": ticker("UNRATE", "fred", "UNRATE"), "NEW": ticker("NEW", "fred", "NEWSERIES"),
        "FOMC": ticker("FOMC", "macro-calendar", "fomc.ahead")})  # fmt: skip
    found, skipped = graphs.members(registry)
    assert [(m.source.symbol, m.frequency, m.transform) for m in found] == [
        ("SPY", "daily", "log"),
        ("CL=F", "daily", "diff"),
        ("UNRATE", "monthly", "diff"),
    ]
    assert skipped == ["NEW: no frequency for NEWSERIES in graphs.FRED",
                       "FOMC: macro-calendar isn't a series the graph reads"]  # fmt: skip


def test_every_registered_fred_ticker_has_a_frequency_and_every_ticker_joins():
    registry = load()
    fred = {t.sources[0].symbol for t in registry.tickers.values()
            if t.sources[0].dataset == "fred"}  # fmt: skip
    assert fred <= set(graphs.FRED), (
        f"no entry in graphs.FRED for {sorted(fred - set(graphs.FRED))}"
    )
    found, skipped = graphs.members(registry)
    assert all("graphs.FRED" not in s for s in skipped)
    assert len(found) + len(skipped) == len(registry.tickers)
    assert {m.source for m in MACRO.members} <= {m.source for m in found}  # the first graph's too


# Granger screen in front of PCMCI (#1511)


def test_pcmci_screen_leaves_out_members_without_a_granger_discovery_and_logs(tmp_path, caplog):
    store = Store(tmp_path)
    s = _walks(store)
    g = Graph("g", tuple(Member(s[k], "daily") for k in "ABC"))
    granger = build(store, g, AS_OF, "granger")
    assert build(store, g, AS_OF, "granger", screen=granger.edges) == granger
    caplog.set_level(logging.INFO, logger=graphs.log.name)
    pcmci = build(store, g, AS_OF, "pcmci", screen=granger.edges)
    assert {(e.source, e.target) for e in pcmci.edges} == {
        ("yahoo-finance/A", "yahoo-finance/B"),
        ("yahoo-finance/B", "yahoo-finance/A"),
    }
    why = "yahoo-finance/C has no Granger edge with q ≤ 0.1 at daily"
    assert pcmci.skipped == [f"yahoo-finance/A -> yahoo-finance/C: {why}",
                             f"yahoo-finance/B -> yahoo-finance/C: {why}"]  # fmt: skip
    lines = [r.getMessage() for r in caplog.records if r.name == graphs.log.name]
    assert "pcmci daily: screen kept 2 of 3 members" in lines
    assert not any("screen kept" in line and "daily" not in line for line in lines)


def test_pcmci_screen_checks_fdr_boundary_per_frequency_and_empty_screen(tmp_path):
    from open_familyoffice.graph.graph import FDR, Edge

    store = Store(tmp_path)
    s = _walks(store, n=5900, start=date(2003, 6, 2))
    monthly = _monthly(store, 2003)
    g = Graph("g", (Member(s["A"], "daily"), Member(s["B"], "daily"), Member(s["C"], "daily"),
                    Member(monthly, "monthly")))  # fmt: skip

    def fake(source, target, frequency, q):
        return Edge(source, target, "granger", 1, 1, 0.5, 0.1, 0.01, q, frequency,
                    "2003-06-30", "2023-01-01", True, True)  # fmt: skip

    # Exact q == FDR keeps A and B daily. A monthly discovery for C keeps C monthly only.
    screen = [
        fake("yahoo-finance/A", "yahoo-finance/B", "daily", FDR),
        fake("yahoo-finance/C", "yahoo-finance/A", "daily", FDR + 0.01),
        fake("yahoo-finance/C", "fred/M", "monthly", 0.01),
    ]
    pcmci = build(store, g, AS_OF, "pcmci", screen=screen)
    daily_pairs = {(e.source, e.target) for e in pcmci.edges if e.frequency == "daily"}
    monthly_pairs = {(e.source, e.target) for e in pcmci.edges if e.frequency == "monthly"}
    assert daily_pairs == {("yahoo-finance/A", "yahoo-finance/B"),
                           ("yahoo-finance/B", "yahoo-finance/A")}  # fmt: skip
    assert monthly_pairs == {("yahoo-finance/C", "fred/M"), ("fred/M", "yahoo-finance/C")}
    assert (
        "yahoo-finance/A -> yahoo-finance/C: yahoo-finance/C has no Granger edge with q ≤ 0.1"
        " at daily"
    ) in pcmci.skipped
    assert (
        "yahoo-finance/A -> fred/M: yahoo-finance/A has no Granger edge with q ≤ 0.1 at monthly"
    ) in pcmci.skipped

    empty = build(store, g, AS_OF, "pcmci", screen=[])
    assert empty.edges == []
    assert len(empty.skipped) == 6
    assert all("has no Granger edge with q ≤ 0.1 at " in line for line in empty.skipped)


def test_save_passes_granger_edges_to_pcmci_as_screen(tmp_path):
    store = Store(tmp_path)
    s = _walks(store)
    g = Graph("g", tuple(Member(s[k], "daily") for k in "ABC"))
    built = save(store, g, AS_OF)
    granger_edges = [e for e in built.edges if e.method == "granger"]
    pcmci_edges = [e for e in built.edges if e.method == "pcmci"]
    assert len(granger_edges) == 30
    assert {(e.source, e.target) for e in pcmci_edges} == {
        ("yahoo-finance/A", "yahoo-finance/B"),
        ("yahoo-finance/B", "yahoo-finance/A"),
    }
    why = "yahoo-finance/C has no Granger edge with q ≤ 0.1 at daily"
    assert built.skipped == [f"pcmci: yahoo-finance/A -> yahoo-finance/C: {why}",
                             f"pcmci: yahoo-finance/B -> yahoo-finance/C: {why}"]  # fmt: skip


def test_graph_record_read_write_and_save_updates_per_method(tmp_path, monkeypatch):
    """The repo record keeps as_of, members, and each method's counts and time (#1512)."""
    from datetime import timezone

    from click.testing import CliRunner

    from open_familyoffice.cli import main
    from open_familyoffice.graph import graph_versions

    record = tmp_path / "graphs" / "all.json"
    assert graph_versions.read_record(record) is None
    with pytest.raises(ValueError, match="^as_of needs a time zone$"):
        graph_versions.write_record(record, datetime(2026, 1, 1), ["fred/X"], {})

    # Non-UTC timestamp is normalized to UTC and formatted with sorted keys.
    plus2 = timezone(timedelta(hours=2))
    graph_versions.write_record(
        record,
        datetime(2026, 1, 1, 2, 0, tzinfo=plus2),
        ["fred/X"],
        {
            "pcmci": graph_versions.MethodBuild("2026-01-01T00:00:00+00:00", 4, 1, 0.4),
            "granger": graph_versions.MethodBuild("2026-01-01T00:00:00+00:00", 10, 2, 1.5),
        },
    )
    loaded = graph_versions.read_record(record)
    assert loaded == {
        "as_of": "2026-01-01T00:00:00+00:00",
        "members": ["fred/X"],
        "methods": {
            "granger": {
                "as_of": "2026-01-01T00:00:00+00:00",
                "edges": 10,
                "usable": 2,
                "seconds": 1.5,
            },
            "pcmci": {
                "as_of": "2026-01-01T00:00:00+00:00",
                "edges": 4,
                "usable": 1,
                "seconds": 0.4,
            },
        },
    }
    raw = record.read_text(encoding="utf-8")
    assert raw.endswith("\n") and '\n  "as_of":' in raw
    assert raw.index('"granger"') < raw.index('"pcmci"')

    # save(..., record=...) writes both methods with rounded elapsed seconds.
    store = Store(tmp_path / "store")
    s = _walks(store)
    g = Graph("g", (Member(s["A"], "daily"), Member(s["B"], "daily")))
    real_build = graphs.build
    clock_now = [0.0]

    def timed_build(st, gr, at, method="granger", screen=None, scores="none"):
        res = real_build(st, gr, at, method, screen, scores)
        clock_now[0] += 1.24 if method == "granger" else 3.46
        return res

    monkeypatch.setattr(graphs, "_clock", lambda: clock_now[0])
    monkeypatch.setattr(graphs, "build", timed_build)
    built_record = tmp_path / "built.json"
    built = save(store, g, AS_OF, record=built_record)
    data = graph_versions.read_record(built_record)
    assert data is not None
    assert data["as_of"] == AS_OF.isoformat()
    assert data["members"] == ["yahoo-finance/A", "yahoo-finance/B"]
    assert set(data["methods"]) == {"granger", "pcmci"}
    granger_edges = [e for e in built.edges if e.method == "granger"]
    pcmci_edges = [e for e in built.edges if e.method == "pcmci"]
    assert data["methods"]["granger"]["edges"] == len(granger_edges)
    assert data["methods"]["granger"]["usable"] == sum(e.usable for e in granger_edges)
    assert data["methods"]["granger"]["as_of"] == AS_OF.isoformat()
    assert data["methods"]["pcmci"]["edges"] == len(pcmci_edges)
    assert data["methods"]["pcmci"]["usable"] == sum(e.usable for e in pcmci_edges)
    assert data["methods"]["granger"]["seconds"] == 1.2
    assert data["methods"]["pcmci"]["seconds"] == 3.5

    # save_graph error messages for naive timestamp and duplicate version.
    import re

    with pytest.raises(ValueError, match="^as_of needs a time zone$"):
        store.save_graph("g", datetime(2026, 1, 1), granger_edges)
    with pytest.raises(
        ValueError,
        match=f"^g has a granger version as of {re.escape(AS_OF.isoformat())} already$",
    ):
        store.save_graph("g", AS_OF, granger_edges)

    # Empty add_all and empty save_graph keep nothing and leave no files.
    empty_store = Store(tmp_path / "empty")
    empty_store.save_graph("g", AS_OF, [])
    assert not (tmp_path / "empty" / "graphs" / "g.jsonl").exists()
    assert Ledger(tmp_path / "empty").add_all("graph-g", [], AS_OF) == []
    assert not (tmp_path / "empty" / "trials" / "graph-g.jsonl").exists()

    # CLI --record writes the repo record.
    cli_store = Store(tmp_path / "cli-store")
    s2 = _walks(cli_store)
    g2 = Graph("g", (Member(s2["A"], "daily"), Member(s2["B"], "daily")))
    monkeypatch.setattr(graphs, "graph", lambda _registry: g2)
    monkeypatch.setattr(graphs, "NAME", "g")
    cli_record = tmp_path / "cli.json"
    res = CliRunner().invoke(
        main,
        [
            "graph",
            "--store",
            str(cli_store.root),
            "--as-of",
            AS_OF.isoformat(),
            "--record",
            str(cli_record),
        ],
    )
    assert res.exit_code == 0, res.output
    cli_data = graph_versions.read_record(cli_record)
    assert cli_data is not None and cli_data["as_of"] == AS_OF.isoformat()
    assert set(cli_data["methods"]) == {"granger", "pcmci"}


def test_build_and_cli_accept_pcmci_scores_and_refuse_unknown(tmp_path, monkeypatch):
    from click.testing import CliRunner

    from open_familyoffice.cli import main

    store = Store(tmp_path / "store")
    s = _walks(store)
    g = Graph("g", (Member(s["A"], "daily"), Member(s["B"], "daily")))
    default = build(store, g, AS_OF, "pcmci")
    raw = build(store, g, AS_OF, "pcmci", scores="none")
    normal = build(store, g, AS_OF, "pcmci", scores="normal")
    assert len(normal.edges) == len(raw.edges)
    assert [e.size for e in normal.edges] != [e.size for e in raw.edges]
    # Normal scores are the default (#3059).
    assert [e.size for e in default.edges] == [e.size for e in normal.edges]
    with pytest.raises(ValueError, match="^scores 'bad' is not one of none, normal, winsorized$"):
        build(store, g, AS_OF, "pcmci", scores="bad")
    days = grid("daily", date(2023, 1, 2), (AS_OF - timedelta(days=1)).date())
    moved = {
        (m.key, "daily"): changes(events(store, m, AS_OF), days, m.transform) for m in g.members
    }
    assert len(graphs._pcmci(g, {"daily": days}, moved)[0]) == len(raw.edges)

    def cli_sizes(name, *flags):
        cli_store = Store(tmp_path / name)
        s2 = _walks(cli_store)
        g2 = Graph("g", (Member(s2["A"], "daily"), Member(s2["B"], "daily")))
        monkeypatch.setattr(graphs, "graph", lambda _registry: g2)
        monkeypatch.setattr(graphs, "NAME", "g")
        args = ["graph", "--store", str(cli_store.root), "--as-of", AS_OF.isoformat(), *flags]
        res = CliRunner().invoke(main, args)
        assert res.exit_code == 0, res.output
        _, stored = cli_store.graph("g", AS_OF)
        return [e.size for e in stored if e.method == "pcmci"]

    pcmci_raw = [e.size for e in raw.edges if e.method == "pcmci"]
    assert cli_sizes("cli-default") == [e.size for e in normal.edges if e.method == "pcmci"]
    assert cli_sizes("cli-none", "--pcmci-scores", "none") == pcmci_raw
    winsorized = cli_sizes("cli-winsorized", "--pcmci-scores", "winsorized")
    assert winsorized != pcmci_raw
    assert winsorized != [e.size for e in normal.edges if e.method == "pcmci"]


def test_build_logs_its_duration(tmp_path, monkeypatch, caplog):
    store = Store(tmp_path / "store")
    s = _walks(store)
    g = Graph("g", (Member(s["A"], "daily"), Member(s["B"], "daily")))
    reads = iter([10.0])  # the first read is the start; every later read is 7 seconds on
    monkeypatch.setattr(graphs, "_clock", lambda: next(reads, 17.0))
    with caplog.at_level("INFO", logger=graphs.log.name):
        built = build(store, g, AS_OF, "granger")
    line = f"granger: {len(built.edges)} edges and {len(built.skipped)} skipped pairs in 7s"
    assert line in caplog.messages
