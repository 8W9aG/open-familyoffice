"""PCMCI, the dependency graph's second method, and its comparison with Granger (#428)."""

import os
import sys
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pytest
import threadpoolctl
from scipy.stats import norm

from open_familyoffice.evaluation.stats.haircut import bh
from open_familyoffice.graph import graph as g
from open_familyoffice.graph import graphs
from open_familyoffice.graph.graphs import BUILDERS, Graph, Member, build
from open_familyoffice.research.graph_compare import compare
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source
from tests.test_graph import TIMES, N, edge, led
from tests.test_graphs import AS_OF, _monthly, _walks


def chain(seed=0):
    """X moves y at lag 1, and y moves z at lag 1, so x reaches z only through y."""
    rng = np.random.default_rng(seed)
    x, y, z = rng.standard_normal(N), np.zeros(N), np.zeros(N)
    for t in range(1, N):
        y[t] = 0.7 * x[t - 1] + rng.standard_normal()
        z[t] = 0.7 * y[t - 1] + rng.standard_normal()
    return {"x": list(x), "y": list(y), "z": list(z)}


def usable(edges):
    return {(e.source, e.target, e.lag) for e in edges if e.usable}


@pytest.fixture(autouse=True)
def short_history(monkeypatch):
    """These walks span a few years, so let them join a PCMCI run. The rule has its own tests."""
    monkeypatch.setattr(graphs, "MIN_YEARS", 1)


# The links that conditioning removes


def test_a_link_through_another_series_is_not_found_but_granger_finds_it():
    data = chain()
    assert usable(g.pcmci_edges(data, TIMES, "daily", lags=3)) == {("x", "y", 1), ("y", "z", 1)}
    assert ("x", "z", 2) in usable(g.granger_edges(data, TIMES, "daily", lags=3))


def test_a_common_driver_explains_the_lead_of_one_follower_over_the_other():
    rng = np.random.default_rng(1)
    d, a, b = np.zeros(N), np.zeros(N), np.zeros(N)
    for t in range(2, N):
        d[t] = 0.8 * d[t - 1] + rng.standard_normal()
        a[t] = d[t - 1] + rng.standard_normal()
        b[t] = d[t - 2] + rng.standard_normal()
    data = {"d": list(d), "a": list(a), "b": list(b)}
    found = usable(g.pcmci_edges(data, TIMES, "daily", lags=2))
    assert ("d", "a", 1) in found and ("d", "b", 2) in found
    assert not any(s == "a" and t == "b" for s, t, _ in found)
    pair = {"a": data["a"], "b": data["b"]}  # Granger sees only the pair
    assert any(
        s == "a" and t == "b" for s, t, _ in usable(g.granger_edges(pair, TIMES, "daily", 2))
    )


def test_independent_series_give_few_discoveries():
    found = 0
    for seed in range(5):
        data = {k: list(np.random.default_rng([seed, i]).standard_normal(N))
                for i, k in enumerate("abc")}  # fmt: skip
        found += len(usable(g.pcmci_edges(data, TIMES, "daily", lags=2)))
    assert found <= 2  # 60 tests at a 10% FDR, each also needing a stable, held sign


# Each edge's fields


def test_an_edge_records_the_partial_correlation_its_interval_and_the_fit_s_dates():
    edges = g.pcmci_edges(led(), TIMES, "daily", lags=3)
    assert len(edges) == 3 * 2 * 3  # every ordered pair at every lag: the whole search
    assert [(e.source, e.target, e.lag) for e in edges][:4] == [
        ("x", "y", 1), ("x", "y", 2), ("x", "y", 3), ("x", "z", 1)]  # fmt: skip
    best = next(e for e in edges if (e.source, e.target, e.lag) == ("x", "y", 2))
    assert best.usable and best.sign == 1 and 0.3 < best.size < 0.6
    assert (best.kind, best.method, best.frequency) == ("predictive", "pcmci", "daily")
    assert (best.start, best.end) == (TIMES[0], TIMES[479])  # the held-out fifth is not in it
    fit, _ = g._mci(np.array([led()[k] for k in "xyz"]).T[:480], list("xyz"), 3)
    low, high = fit["conf_matrix"][0, 1, 2]
    assert best.error == pytest.approx((high - low) / (2 * norm.ppf(0.95)))
    assert best.p == pytest.approx(fit["p_matrix"][0, 1, 2]) and best.p < 1e-10
    assert [e.q for e in edges] == pytest.approx(bh([e.p for e in edges]))


def test_pairs_limit_the_edges_and_q_is_over_them_alone():
    edges = g.pcmci_edges(chain(), TIMES, "daily", {("x", "y"), ("z", "x")}, lags=2)
    assert [(e.source, e.target, e.lag) for e in edges] == [
        ("x", "y", 1), ("x", "y", 2), ("z", "x", 1), ("z", "x", 2)]  # fmt: skip
    assert [e.q for e in edges] == pytest.approx(bh([e.p for e in edges]))
    assert g.pcmci_edges(chain(), TIMES, "daily", set(), lags=2) == []


def test_a_sign_that_flips_in_one_period_is_not_stable():
    edges = g.pcmci_edges(led(flip=True, beta=0.8), TIMES, "daily", lags=2)
    lead = next(e for e in edges if (e.source, e.target, e.lag) == ("x", "y", 2))
    assert lead.sign == 1 and not lead.stable and not lead.usable
    assert isinstance(lead.error, float) and isinstance(lead.size, float)


# Missing values and series with no spread


def test_a_missing_stretch_drops_only_the_tests_that_use_it():
    data = chain()
    data["w"] = [None] * 200 + list(np.random.default_rng(5).standard_normal(N - 200))
    edges = g.pcmci_edges(data, TIMES, "daily", lags=2)
    assert {("x", "y", 1), ("y", "z", 1)} <= usable(edges)
    w = [e for e in edges if "w" in (e.source, e.target)]
    assert w and not any(e.stable for e in w)  # w has no values in the first period


def test_a_series_missing_from_a_period_or_the_holdout_has_no_stable_or_held_link():
    data = chain()
    data["v"] = list(np.random.default_rng(6).standard_normal(400)) + [None] * (N - 400)
    v = [e for e in g.pcmci_edges(data, TIMES, "daily", lags=2) if "v" in (e.source, e.target)]
    assert v and not any(e.held for e in v)  # v has no values after the fit


def test_a_stretch_with_one_series_or_with_series_that_share_no_dates_tests_nothing():
    names, parents = ["a", "b"], {0: [], 1: []}
    one = np.column_stack([np.arange(20.0), np.full(20, g.MISSING)])
    assert np.isnan(g._stretch(one, names, 2, parents)).all()
    apart = np.full((40, 2), g.MISSING)
    apart[:20, 0], apart[20:, 1] = np.arange(20.0), np.arange(20.0)
    assert np.isnan(g._stretch(apart, names, 2, parents)).all()
    assert not g._agrees(float("nan"), -1) and g._agrees(-0.2, -1) and not g._agrees(0.2, -1)


def test_a_stretch_conditions_on_the_parents_it_is_given_and_alpha_reaches_pc1():
    data = np.array([chain()[k] for k in "xyz"]).T
    given = g._stretch(data, list("xyz"), 2, {0: [], 1: [], 2: []})
    assert abs(given[0, 2, 2]) > 0.2  # x -> z at lag 2, with y not conditioned on
    fit, _ = g._mci(data, list("xyz"), 2)
    assert abs(fit["val_matrix"][0, 2, 2]) < 0.1  # PC1 finds y, which explains it
    loose = g.pcmci_edges(chain(), TIMES, "daily", lags=2, alpha=0.9)
    strict = g.pcmci_edges(chain(), TIMES, "daily", lags=2)
    assert [e.p for e in loose] != pytest.approx([e.p for e in strict])


def test_a_series_with_no_spread_in_the_fit_is_refused_by_name():
    data = chain()
    data["flat"] = [1.0] * 480 + list(range(120))  # it varies only in the holdout
    with pytest.raises(g.NoSpread, match="flat has no spread") as caught:
        g.pcmci_edges(data, TIMES, "daily", lags=2)
    assert caught.value.name == "flat" and isinstance(caught.value, ValueError)
    with pytest.raises(ValueError, match="too few for 5 lags"):
        g.pcmci_edges({k: v[:60] for k, v in chain().items()}, TIMES[:60], "daily")  # _split
    with pytest.raises(ValueError, match="no spread"):
        g.pcmci_edges({"a": [None] * N, "b": chain()["x"]}, TIMES, "daily")


# The comparison of two methods


def test_the_comparison_reports_both_each_alone_and_the_agreement():
    granger = [edge(source="a", target="b", lag=1, p=1e-6), edge(source="a", target="b", lag=3,
               p=1e-3), edge(source="c", target="d", sign=-1), edge(source="e", target="f"),
               edge(source="x", target="y", q=0.5)]  # fmt: skip
    pcmci = [edge(source="a", target="b", lag=1, method="pcmci"),
             edge(source="c", target="d", lag=2, method="pcmci"),
             edge(source="g", target="h", method="pcmci"),
             edge(source="x", target="y", method="pcmci", stable=False)]  # fmt: skip
    c = compare(granger, pcmci)
    tie = [edge(source="a", target="b", lag=1, p=1e-3), edge(source="a", target="b", lag=2, p=1e-3)]
    assert compare(tie, [edge(source="a", target="b", lag=1)]).same_lag == [("a", "b")]
    assert c.both == [("a", "b"), ("c", "d")]
    assert c.only_first == [("e", "f")] and c.only_second == [("g", "h")]
    assert c.same_sign == [("a", "b")]  # c -> d has opposite signs
    assert c.same_lag == [("a", "b")]  # the strongest a -> b edge is at lag 1 in both


# Building the graph


def test_build_with_pcmci_finds_the_planted_lead_and_q_spans_the_whole_graph(tmp_path):
    store = Store(tmp_path)
    s = _walks(store)
    built = build(store, Graph("g", tuple(Member(s[k], "daily") for k in "ABC")), AS_OF, "pcmci")
    assert built.skipped == [] and len(built.edges) == 3 * 2 * 5
    assert {e.method for e in built.edges} == {"pcmci"}
    by = {(e.source[-1], e.target[-1], e.lag): e for e in built.edges}
    assert by["A", "B", 1].sign == 1 and by["A", "B", 1].q < 0.01
    assert by["B", "A", 1].q > 0.1
    assert [e.q for e in built.edges] == pytest.approx(bh([e.p for e in built.edges]))


def test_build_with_pcmci_tests_each_pair_at_its_slower_frequency(tmp_path):
    store = Store(tmp_path)
    s = _walks(store, n=5900, start=date(2003, 6, 2))
    monthly = _monthly(store, 2003)
    members = (Member(s["A"], "daily"), Member(s["B"], "daily"), Member(monthly, "monthly"))
    built = build(store, Graph("g", members), AS_OF, "pcmci")
    assert built.skipped == []
    pairs = {(e.source[-1], e.target[-1], e.frequency) for e in built.edges}
    daily = {("A", "B", "daily"), ("B", "A", "daily")}
    monthly = {(a, b, "monthly") for a, b in ("AM", "MA", "BM", "MB")}
    assert pairs == daily | monthly


def test_build_with_pcmci_leaves_out_a_member_with_no_spread_and_tests_the_rest(tmp_path):
    store = Store(tmp_path)
    s = _walks(store)
    flat = Source("yahoo-finance", "F")
    days = [date(2020, 1, 6) + timedelta(days=i) for i in range(3000)]
    bars = [Bar(f"{d.isoformat()}T04:00:00+00:00", {"Close": 5.0}) for d in days if d.weekday() < 5]
    store.record(flat, bars, datetime(2025, 12, 1, tzinfo=UTC))
    built = build(store, Graph("g", (Member(s["A"], "daily"), Member(flat, "daily"),
                                     Member(s["B"], "daily"))), AS_OF, "pcmci")  # fmt: skip
    assert built.skipped == [
        "yahoo-finance/A -> yahoo-finance/F: yahoo-finance/F has no spread",
        "yahoo-finance/F -> yahoo-finance/B: yahoo-finance/F has no spread"]  # fmt: skip
    assert {(e.source[-1], e.target[-1]) for e in built.edges} == {("A", "B"), ("B", "A")}


def test_build_with_pcmci_skips_every_pair_of_a_run_with_too_few_dates(tmp_path):
    store = Store(tmp_path)
    s = _walks(store, n=1300)
    monthly = _monthly(store, 2023)
    built = build(store, Graph("g", (Member(s["A"], "daily"), Member(monthly, "monthly"))),
                  AS_OF, "pcmci")  # fmt: skip
    assert built.edges == [] and len(built.skipped) == 1
    assert built.skipped[0].startswith("yahoo-finance/A -> fred/M: each period has ")


def test_build_refuses_an_unknown_method_and_every_builder_is_a_method(tmp_path):
    with pytest.raises(ValueError, match="method 'lasso' is not one of granger, pcmci"):
        build(Store(tmp_path), Graph("g", ()), AS_OF, "lasso")
    assert set(BUILDERS) <= set(g.METHODS)


# The joint run's sample (#559)


def _daily(store, name, start, n, seed):
    """A daily random-walk close from ``start``, for ``n`` weekdays."""
    rng, days, value, bars = np.random.default_rng(seed), [], 100.0, []
    d = start
    while len(days) < n:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    for day in days:
        value *= float(np.exp(rng.normal(0, 0.01)))
        bars.append(Bar(f"{day.isoformat()}T04:00:00+00:00", {"Close": value}))
    src = Source("yahoo-finance", name)
    store.record(src, bars, datetime(2025, 12, 1, tzinfo=UTC))
    return src


def test_a_member_with_too_little_history_is_left_out_and_the_rest_share_one_window(monkeypatch):
    monkeypatch.setattr(graphs, "MIN_YEARS", 10)
    days = [date(2000, 1, 1) + timedelta(days=365 * i) for i in range(16)]
    full = [float(i) for i in range(16)]
    late = [None] * 2 + [float(i) for i in range(13)] + [None]  # 2002 to 2014
    short = [None] * 12 + [1.0, 2.0, 3.0, 4.0]  # three years
    kept, window, out = graphs._window({"a": full, "b": late, "c": short, "d": [None] * 16}, days)
    assert out == {"c": "c has 3.0 years, fewer than 10 for a joint run",
                   "d": "d has 0.0 years, fewer than 10 for a joint run"}  # fmt: skip
    assert window == days[2:15] and kept == {"a": full[2:15], "b": late[2:15]}


def test_a_long_member_no_longer_empties_the_others_early_periods(tmp_path):
    store = Store(tmp_path)
    s = _walks(store)  # A leads B, from 2023
    old = _daily(store, "L", date(2013, 1, 2), 3400, seed=8)  # from 2013: the calendar grid
    built = build(store, Graph("g", (Member(s["A"], "daily"), Member(s["B"], "daily"),
                                     Member(old, "daily"))), AS_OF, "pcmci")  # fmt: skip
    lead = next(e for e in built.edges if (e.source[-1], e.target[-1], e.lag) == ("A", "B", 1))
    assert lead.usable  # each period of the fit has the members' data
    assert lead.start >= "2023-01-02"  # the window starts where every member has values


def test_a_member_that_stopped_before_another_started_has_no_spread_in_the_window(tmp_path):
    store = Store(tmp_path)
    a = _daily(store, "A", date(2010, 1, 4), 600, seed=1)
    b = _daily(store, "B", date(2020, 1, 6), 600, seed=2)
    built = build(store, Graph("g", (Member(a, "daily"), Member(b, "daily"))), AS_OF, "pcmci")
    assert built.edges == [] and len(built.skipped) == 1
    # After its last bar A's changes are 0, so the window from B's start finds it flat.
    assert built.skipped == ["yahoo-finance/A -> yahoo-finance/B: yahoo-finance/A has no spread"]


def test_the_build_says_which_members_have_too_little_history(tmp_path, monkeypatch):
    monkeypatch.setattr(graphs, "MIN_YEARS", 10)
    store = Store(tmp_path)
    s = _walks(store)
    built = build(store, Graph("g", tuple(Member(s[k], "daily") for k in "AB")), AS_OF, "pcmci")
    assert built.edges == []
    assert built.skipped == ["yahoo-finance/A -> yahoo-finance/B: yahoo-finance/A has 3.0 years,"
                             " fewer than 10 for a joint run"]  # fmt: skip


def test_four_years_of_history_meets_a_four_year_rule(monkeypatch):
    monkeypatch.setattr(graphs, "MIN_YEARS", 4)
    days = [date(2000, 1, 1) + timedelta(days=i) for i in range(1462)]  # 1,461 days: 4.0 years
    four, short = [1.0] * 1462, [None] + [1.0] * 1461
    kept, _, out = graphs._window({"four": four, "short": short}, days)
    assert list(kept) == ["four"] and out == {
        "short": "short has 4.0 years, fewer than 4 for a joint run"
    }
    assert graphs._window({"short": short}, days) == ({}, [], {"short": out["short"]})


def _monthly_named(store, name, first, last):
    """A FRED-like monthly level from the year ``first`` to ``last``, each public 45 days on."""
    rng, level, bars = np.random.default_rng(len(name)), 100.0, []
    for y in range(first[0], last[0] + 1):
        for m in range(1, 13):
            if (y, m) < first or (y, m) > last:
                continue
            level *= float(np.exp(rng.normal(0, 0.01)))
            public = datetime(y, m, 1, tzinfo=UTC) + timedelta(days=45)
            bars.append(
                Bar(f"{y}-{m:02d}-01T00:00:00+00:00", {"value": level, KNOWN: public.timestamp()})
            )
    src = Source("fred", name)
    store.record(src, bars, datetime(2025, 12, 1, tzinfo=UTC))
    return src


def test_a_member_left_out_keeps_its_reason_when_the_rest_cant_run(tmp_path):
    store = Store(tmp_path)
    m1, m2 = (_monthly_named(store, n, (2023, 1), (2025, 10)) for n in ("M1", "M2"))
    late = _monthly_named(store, "LATE", (2025, 9), (2025, 10))
    built = build(store, Graph("g", (Member(m1, "monthly"), Member(late, "monthly"),
                                     Member(m2, "monthly"))), AS_OF, "pcmci")  # fmt: skip
    assert built.edges == []
    assert built.skipped[:2] == [
        "fred/M1 -> fred/LATE: fred/LATE has 0.2 years, fewer than 1 for a joint run",
        "fred/LATE -> fred/M2: fred/LATE has 0.2 years, fewer than 1 for a joint run"]  # fmt: skip
    assert len(built.skipped) == 3 and " -> fred/M2: each period has " in built.skipped[2]


def test_only_the_pairs_of_a_member_left_out_are_skipped(tmp_path, monkeypatch):
    monkeypatch.setattr(graphs, "MIN_YEARS", 10)
    store = Store(tmp_path)
    old = _daily(store, "L", date(2013, 1, 2), 3400, seed=8)
    flat = Source("yahoo-finance", "F")
    days = [date(2013, 1, 2) + timedelta(days=i) for i in range(4800)]
    bars = [Bar(f"{d.isoformat()}T04:00:00+00:00", {"Close": 5.0}) for d in days if d.weekday() < 5]
    store.record(flat, bars, datetime(2025, 12, 1, tzinfo=UTC))
    s = _walks(store)
    built = build(store, Graph("g", (Member(old, "daily"), Member(s["A"], "daily"),
                                     Member(flat, "daily"))), AS_OF, "pcmci")  # fmt: skip
    short = "yahoo-finance/A has 3.0 years, fewer than 10 for a joint run"
    assert built.skipped == [
        f"yahoo-finance/L -> yahoo-finance/A: {short}",
        f"yahoo-finance/A -> yahoo-finance/F: {short}",
        "yahoo-finance/L -> yahoo-finance/F: yahoo-finance/F has no spread"]  # fmt: skip


def test_parallel_pcmci_matches_single_process_bit_for_bit(monkeypatch):
    from open_familyoffice.graph import pcmci_parallel

    # Worker resolution bounds: below PARALLEL_MIN stays 1; at/above or negative uses cpu_count.
    monkeypatch.setattr(pcmci_parallel.os, "cpu_count", lambda: 4)
    assert pcmci_parallel.workers(3, None) == 1
    assert pcmci_parallel.workers(pcmci_parallel.PARALLEL_MIN, None) == 4
    assert pcmci_parallel.workers(2, -1) == 2
    assert pcmci_parallel.workers(10, -1) == 4
    assert pcmci_parallel.workers(5, 2) == 2
    assert pcmci_parallel.workers(3, 10) == 3
    monkeypatch.setattr(pcmci_parallel.os, "cpu_count", lambda: None)
    assert pcmci_parallel.workers(10, -1) == 1
    assert pcmci_parallel.workers(10, None) == 1
    with pytest.raises(ValueError, match="^jobs must not be 0$"):
        pcmci_parallel.workers(3, 0)

    # Multi-series fixture with a missing prefix: jobs=2 must match jobs=1 identically.
    data = chain(seed=2)
    data["w"] = [None] * 100 + list(np.random.default_rng(9).standard_normal(N - 100))
    seq = g.pcmci_edges(data, TIMES, "daily", lags=2, jobs=1)
    par = g.pcmci_edges(data, TIMES, "daily", lags=2, jobs=2)
    assert par == seq

    # Direct in-process calls to chunk helpers verify val_only=False and val_only=True too.
    names = list(data)
    arr = np.array([[g.MISSING if v is None else v for v in data[n]] for n in names]).T[:480]
    ref_res, ref_parents = pcmci_parallel.run_mci(
        arr, names, 2, alpha=g.PC_ALPHA, missing=g.MISSING, level=g.LEVEL, jobs=1, scores="none"
    )  # the chunk helpers take data as given, so the reference must not transform it
    chunks = [[0, 2], [1, 3]]
    joined = {}
    for c in chunks:
        joined.update(pcmci_parallel._pc1_chunk(arr, names, 2, g.PC_ALPHA, g.MISSING, g.LEVEL, c))
    assert joined == ref_parents

    full_parts = [
        pcmci_parallel._mci_chunk(arr, names, 2, joined, g.MISSING, g.LEVEL, c, False)
        for c in chunks
    ]
    full = pcmci_parallel._assemble(len(names), 2, full_parts, False)
    np.testing.assert_allclose(full["val_matrix"][:, :, 1:], ref_res["val_matrix"][:, :, 1:])
    np.testing.assert_allclose(full["p_matrix"][:, :, 1:], ref_res["p_matrix"][:, :, 1:])
    np.testing.assert_allclose(
        full["conf_matrix"][:, :, 1:, :], ref_res["conf_matrix"][:, :, 1:, :]
    )

    val_parts = [
        pcmci_parallel._mci_chunk(arr, names, 2, joined, g.MISSING, g.LEVEL, c, True)
        for c in chunks
    ]
    val_only = pcmci_parallel._assemble(len(names), 2, val_parts, True)
    assert set(val_only) == {"val_matrix"}
    np.testing.assert_allclose(val_only["val_matrix"][:, :, 1:], ref_res["val_matrix"][:, :, 1:])

    # Standalone run_mci with jobs=2 and pool=None opens its own pool cleanly.
    solo, solo_parents = pcmci_parallel.run_mci(
        arr, names, 2, alpha=g.PC_ALPHA, missing=g.MISSING, level=g.LEVEL, jobs=2, scores="none"
    )
    assert solo_parents == ref_parents
    np.testing.assert_allclose(solo["p_matrix"][:, :, 1:], ref_res["p_matrix"][:, :, 1:])

    # Verify tau_min=1 (lag 0 untested), var_names, verbosity=0, and spawn pool config.
    assert ref_res["val_matrix"][0, 1, 0] == 0.0
    runner = pcmci_parallel._pcmci(arr, names, g.MISSING, g.LEVEL)
    assert runner.dataframe.var_names == names and runner.verbosity == 0
    with pcmci_parallel.make_pool(2) as pool:
        assert pool._max_workers == 2
        assert pool._mp_context.get_start_method() == "spawn"

    # Verify _mci_chunk forwards val_only to Tigramite.
    seen_val_only: list[bool] = []
    orig_tigramite_mci = pcmci_parallel.PCMCI.run_mci

    def spy_tigramite_mci(self, *args, **kwargs):
        seen_val_only.append(kwargs.get("val_only"))
        return orig_tigramite_mci(self, *args, **kwargs)

    monkeypatch.setattr(pcmci_parallel.PCMCI, "run_mci", spy_tigramite_mci)
    pcmci_parallel._mci_chunk(arr, names, 2, ref_parents, g.MISSING, g.LEVEL, [0], True)
    assert seen_val_only == [True]
    monkeypatch.setattr(pcmci_parallel.PCMCI, "run_mci", orig_tigramite_mci)

    # Verify pcmci_edges reuses one pool for jobs=2, none for jobs=1, and val_only on stretches.
    created: list[int] = []
    calls: list[tuple[int | None, bool, object]] = []
    orig_make_pool = pcmci_parallel.make_pool
    orig_run_mci = pcmci_parallel.run_mci

    def spy_make_pool(count):
        created.append(count)
        return orig_make_pool(count)

    def spy_run_mci(*args, **kwargs):
        calls.append((kwargs.get("jobs"), kwargs.get("val_only"), kwargs.get("pool")))
        return orig_run_mci(*args, **kwargs)

    monkeypatch.setattr(pcmci_parallel, "make_pool", spy_make_pool)
    monkeypatch.setattr(pcmci_parallel, "run_mci", spy_run_mci)
    g.pcmci_edges(chain(seed=3), TIMES, "daily", lags=2, jobs=2)
    assert created == [2]
    assert len(calls) == 5
    shared_pool = calls[0][2]
    assert shared_pool is not None
    assert [c[0] for c in calls] == [2, 2, 2, 2, 2]
    assert [c[1] for c in calls] == [False, True, True, True, True]
    assert all(c[2] is shared_pool for c in calls)

    created.clear()
    calls.clear()
    g.pcmci_edges(chain(seed=3), TIMES, "daily", lags=2, jobs=1)
    assert created == []
    assert all(c[2] is None for c in calls)


# On macOS numpy uses Apple's Accelerate, which threadpoolctl doesn't find, so the workers report
# no BLAS pool at all. The Linux runners use OpenBLAS, which it finds.
@pytest.mark.skipif(sys.platform == "darwin", reason="threadpoolctl can't see Accelerate's threads")
def test_each_pool_worker_uses_one_blas_thread_and_still_runs_the_caller_s_initializer(tmp_path):
    """Workers start one BLAS thread, not one for each core, and the initializer runs (#2720)."""
    from open_familyoffice.graph import pcmci_parallel

    with pcmci_parallel.make_pool(1, os.chdir, (str(tmp_path),)) as pool:
        info = pool.submit(threadpoolctl.threadpool_info).result()
        names = pcmci_parallel.THREAD_VARIABLES
        values = [pool.submit(os.getenv, name).result() for name in names]
        where = pool.submit(os.getcwd).result()
    assert info and {pool_["num_threads"] for pool_ in info} == {1}
    assert values == ["1"] * len(names)
    assert where == str(tmp_path)
    with pcmci_parallel.make_pool(1) as pool:
        info = pool.submit(threadpoolctl.threadpool_info).result()
    assert {pool_["num_threads"] for pool_ in info} == {1}


def test_one_thread_sets_each_variable_limits_blas_to_one_and_calls_the_initializer(monkeypatch):
    """The worker initializer runs in this process too, so mutation testing sees it (#2720)."""
    from open_familyoffice.graph import pcmci_parallel

    for name in pcmci_parallel.THREAD_VARIABLES:
        monkeypatch.setenv(name, "24")
    limits: list[object] = []
    monkeypatch.setattr(pcmci_parallel, "threadpool_limits", lambda **kw: limits.append(kw))
    calls: list[tuple[object, ...]] = []
    pcmci_parallel._one_thread(lambda *args: calls.append(args), (3, "x"))
    assert [os.environ[name] for name in pcmci_parallel.THREAD_VARIABLES] == ["1"] * 5
    assert limits == [{"limits": 1}] and calls == [(3, "x")]
    pcmci_parallel._one_thread(None, ())
    assert limits == [{"limits": 1}] * 2 and calls == [(3, "x")]
    assert pcmci_parallel.THREAD_VARIABLES[:3] == (
        "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")  # fmt: skip


# The progress of a run (#2662)


def _panel(n=4):
    """``n`` series: a chain of three and independent noise, as Tigramite's array."""
    data = chain(seed=2)
    rng = np.random.default_rng(9)
    data.update({f"w{i}": list(rng.standard_normal(N)) for i in range(n - 3)})
    return np.array(list(data.values())).T, list(data)


@pytest.fixture
def every_step(monkeypatch):
    """Each target prints a line, not one a minute."""
    from open_familyoffice.graph import pcmci_parallel

    make = pcmci_parallel.Progress
    monkeypatch.setattr(pcmci_parallel, "Progress",
                        lambda what, total: make(what, total, interval=0, tty=False))  # fmt: skip


def _counts(text):
    return [line.split(",")[0] for line in text.splitlines()]


@pytest.mark.parametrize("jobs", [1, 2])
def test_a_run_counts_each_target_of_pc1_and_of_mci(jobs, every_step, capsys):
    from open_familyoffice.graph import pcmci_parallel

    arr, names = _panel()
    given = {"alpha": g.PC_ALPHA, "missing": g.MISSING, "level": g.LEVEL, "jobs": jobs}
    _, parents = pcmci_parallel.run_mci(arr, names, 2, **given)
    pc1 = [f"pcmci: PC1 targets: {i}/4" for i in range(1, 5)]
    mci = [f"pcmci: MCI targets: {i}/4" for i in range(1, 5)]
    lines = capsys.readouterr().err
    assert _counts(lines) == pc1 + mci
    assert " left" in lines.splitlines()[0]
    # Given the parents, PC1 doesn't run, and the caller's name leads the line.
    pcmci_parallel.run_mci(arr, names, 2, parents=parents, what="again", **given)
    assert _counts(capsys.readouterr().err) == [f"again: MCI targets: {i}/4" for i in range(1, 5)]


def test_each_pass_of_a_build_s_run_has_its_own_name_and_count(every_step, capsys):
    g.pcmci_edges(chain(), TIMES, "daily", lags=2, periods=2)
    passes = ["fit: PC1", "fit: MCI", "part 1 of 2: MCI", "part 2 of 2: MCI", "holdout: MCI"]
    assert _counts(capsys.readouterr().err) == [
        f"pcmci daily {p} targets: {i}/3" for p in passes for i in range(1, 4)]  # fmt: skip


def test_the_private_passes_have_a_name_of_their_own_by_default(every_step, capsys):
    arr, names = _panel(3)
    _, parents = g._mci(arr, names, 2)
    g._stretch(arr, names, 2, parents)
    lines = _counts(capsys.readouterr().err)
    assert len(lines) == 9 and all(line.startswith("pcmci: ") for line in lines)


@pytest.mark.parametrize("val_only", [False, True])
def test_a_run_target_by_target_equals_tigramite_on_every_target_at_once(val_only):
    from open_familyoffice.graph import pcmci_parallel

    arr, names = _panel(5)
    whole = pcmci_parallel._pcmci(arr, names, g.MISSING, g.LEVEL)
    parents = whole.run_pc_stable(tau_min=1, tau_max=2, pc_alpha=g.PC_ALPHA)
    want = whole.run_mci(tau_min=1, tau_max=2, parents=parents, val_only=val_only)
    got, found = pcmci_parallel.run_mci(arr, names, 2, alpha=g.PC_ALPHA, missing=g.MISSING,
                                        level=g.LEVEL, jobs=1, val_only=val_only,
                                        scores="none")  # fmt: skip
    assert found == dict(parents)
    assert set(got) == ({"val_matrix"} if val_only else {"val_matrix", "p_matrix", "conf_matrix"})
    for key, matrix in got.items():
        np.testing.assert_array_equal(matrix, want[key])


class _Future:
    """A future that gives a value or raises, and records whether it was cancelled."""

    def __init__(self, value):
        self.value, self.cancelled = value, False

    def result(self):
        if isinstance(self.value, Exception):
            raise self.value
        return self.value

    def cancel(self):
        self.cancelled = True


def test_a_failed_target_raises_the_first_error_and_cancels_the_rest():
    from open_familyoffice.graph import pcmci_parallel

    made = []

    class Pool:
        def submit(self, task, *args):
            made.append(_Future(task(*args)))
            return made[-1]

    values = [1, ValueError("first"), ValueError("second"), 4]
    with pytest.raises(ValueError, match="^first$"):
        pcmci_parallel._each(Pool(), "x", lambda v: v, [(v,) for v in values])
    assert all(f.cancelled for f in made) and len(made) == 4
    assert pcmci_parallel._each(Pool(), "x", lambda a, b: a + b, [(1, 2), (3, 4)]) == [3, 7]
    assert pcmci_parallel._each(None, "x", lambda a, b: a + b, [(1, 2), (3, 4)]) == [3, 7]


def test_a_run_gives_its_targets_to_the_caller_s_pool_when_it_has_two_workers_or_more():
    from open_familyoffice.graph import pcmci_parallel

    made = []

    class Pool:
        def submit(self, task, *args):
            made.append(task.__name__)
            return _Future(task(*args))

    arr, names = _panel()
    given = {"alpha": g.PC_ALPHA, "missing": g.MISSING, "level": g.LEVEL, "pool": Pool()}
    pooled, _ = pcmci_parallel.run_mci(arr, names, 2, jobs=2, **given)
    assert made == ["_pc1_chunk"] * 4 + ["_mci_chunk"] * 4
    made.clear()
    alone, _ = pcmci_parallel.run_mci(arr, names, 2, jobs=1, **given)
    assert made == []
    np.testing.assert_array_equal(pooled["val_matrix"], alone["val_matrix"])


def test_every_pass_of_a_run_uses_the_same_score_transform(monkeypatch):
    from open_familyoffice.graph import pcmci_parallel

    seen = []
    run = pcmci_parallel.run_mci

    def spy(*args, **kwargs):
        seen.append(kwargs["scores"])
        return run(*args, **kwargs)

    monkeypatch.setattr(pcmci_parallel, "run_mci", spy)
    g.pcmci_edges(chain(), TIMES, "daily", lags=2, periods=2, scores="winsorized")
    assert seen == ["winsorized"] * 4


def test_a_run_with_no_pool_opens_one_with_as_many_workers_as_its_jobs(monkeypatch):
    from open_familyoffice.graph import pcmci_parallel

    asked = []
    make = pcmci_parallel.make_pool

    def spy(count):
        asked.append(count)
        return make(count)

    monkeypatch.setattr(pcmci_parallel, "make_pool", spy)
    arr, names = _panel()
    pcmci_parallel.run_mci(arr, names, 2, alpha=g.PC_ALPHA, missing=g.MISSING, level=g.LEVEL,
                           jobs=2)  # fmt: skip
    assert asked == [2]
