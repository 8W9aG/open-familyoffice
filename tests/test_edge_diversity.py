"""Tests of the paper on graph edges between a portfolio's holdings (#2458)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import edge_diversity_model as em  # noqa: E402
import edge_diversity_study as es  # noqa: E402

from open_familyoffice.graph.graph import Edge  # noqa: E402
from open_familyoffice.portfolio_weights import hrp_from_covariance  # noqa: E402


def _edge(source: str, target: str, method: str = "granger", q: float = 0.01,
          held: bool = True) -> Edge:  # fmt: skip
    return Edge(source, target, method, 1, 1, 0.1, 0.01, 0.001, q, "daily", "2010-01-01",
                "2019-01-01", True, held)  # fmt: skip


def test_keys_keep_usable_edges_between_members_only():
    edges = [_edge("A", "B"), _edge("A", "X"), _edge("B", "A", q=0.5), _edge("B", "C", held=False)]
    assert em.keys(edges, {"A", "B", "C"}) == {("A", "B", "granger")}


def test_persistent_is_in_every_build_and_needs_one():
    one, two = {("A", "B", "granger"), ("B", "C", "pcmci")}, {("A", "B", "granger")}
    assert em.persistent([one, two]) == {("A", "B", "granger")}
    with pytest.raises(ValueError, match="at least one build"):
        em.persistent([])


def test_pairs_count_directions_and_filter_by_method():
    found = {("A", "B", "granger"), ("B", "A", "pcmci"), ("C", "D", "granger"), ("E", "E", "x")}
    assert em.pairs(found) == {frozenset("AB"): 2, frozenset("CD"): 1}
    assert em.pairs(found, "pcmci") == {frozenset("AB"): 1}


def test_correlation_uses_shared_dates_and_needs_spread():
    assert em.correlation([1.0, 2.0, None, 4.0], [2.0, 4.0, 5.0, 8.0], 3) == pytest.approx(1.0)
    assert em.correlation([1.0, 2.0, None], [2.0, 4.0, 5.0], 3) is None
    assert em.correlation([1.0, 1.0, 1.0], [2.0, 4.0, 5.0], 3) is None
    assert em.correlation([1.0, 2.0, 3.0], [1.0, 1.0, 1.0], 3) is None


def test_deciles_rank_into_equal_bins():
    assert em.deciles([5.0, 1.0, 3.0, 2.0], bins=2) == [1, 0, 1, 0]


def test_binned_gap_weights_by_linked_pairs_and_skips_one_sided_bins():
    after = [1.0, 0.0, 3.0, 1.0, 9.0]
    linked = [True, False, True, False, True]
    bins = [0, 0, 1, 1, 2]  # bin 2 has no unlinked pair
    got = em.binned_gap(np.array(after), np.array(linked), np.array(bins))
    assert got == pytest.approx((1.0 + 2.0) / 2)
    assert math.isnan(em.binned_gap(np.array([1.0]), np.array([True]), np.array([0])))


def test_permutation_finds_a_real_gap_and_not_a_null_one():
    rng = np.random.default_rng(0)
    pre = rng.normal(size=400)
    linked = rng.random(400) < 0.3
    bins = em.deciles(list(pre))
    real = list(pre + 0.5 * linked + rng.normal(0, 0.1, 400))
    got = em.permutation(real, list(linked), bins, 200, 1)
    assert got["gap"] == pytest.approx(0.5, abs=0.05) and got["p"] == pytest.approx(1 / 201)
    assert got["null_95"] < 0.1
    null = em.permutation(list(pre + rng.normal(0, 0.1, 400)), list(linked), bins, 200, 1)
    assert null["p"] > 0.05


def test_ols_recovers_coefficients_and_their_errors():
    rng = np.random.default_rng(1)
    x = rng.normal(size=500)
    y = 1.0 + 2.0 * x + rng.normal(0, 0.1, 500)
    got = em.ols(list(y), {"x": list(x)})
    assert got["n"] == 500 and got["const"] == pytest.approx(1.0, abs=0.02)
    assert got["x"] == pytest.approx(2.0, abs=0.02) and 0 < got["x_se"] < 0.01


def test_nearest_psd_lifts_negative_eigenvalues_only():
    bad = np.array([[1.0, 0.9, -0.9], [0.9, 1.0, 0.9], [-0.9, 0.9, 1.0]])
    assert np.linalg.eigvalsh(bad).min() < 0
    fixed = em.nearest_psd(bad)
    assert np.linalg.eigvalsh(fixed).min() > 0
    good = np.eye(2) * 2.0
    assert em.nearest_psd(good) == pytest.approx(good)


def test_raised_lifts_linked_correlations_up_to_the_cap():
    cov = np.array([[4.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    first = np.array([[False, True, False], [True, False, False], [False, False, False]])
    got = em.raised(cov, first, 0.3)
    sd = np.sqrt(np.diag(got))
    corr = got / np.outer(sd, sd)
    assert corr[0, 1] == pytest.approx(0.3, abs=1e-6)
    assert corr[0, 2] == pytest.approx(0.0, abs=1e-6)
    assert np.diag(got) == pytest.approx(np.diag(cov))
    near = cov.copy()
    near[1, 2] = near[2, 1] = 0.95
    second = np.array([[False, False, False], [False, False, True], [False, True, False]])
    capped = em.raised(near, second, 0.3)
    assert capped[1, 2] / math.sqrt(capped[1, 1] * capped[2, 2]) == pytest.approx(em.CAP)


def test_lagged_adds_half_the_lead_of_one_series_on_the_other():
    rng = np.random.default_rng(2)
    a = rng.normal(size=5001)
    mat = np.column_stack([a[1:], a[:-1]])  # the second column is the first a day later
    got = em.lagged(mat)
    plain = np.cov(mat, rowvar=False, ddof=1)
    assert abs(plain[0, 1]) < 0.05
    assert got[0, 1] == pytest.approx(0.5, abs=0.05)
    assert np.linalg.eigvalsh(got).min() > -1e-9
    assert np.allclose(em.lead(mat), got - plain)  # the lag term alone, for a shrunk base


def test_weighers_give_six_weightings_that_differ_only_where_they_should():
    rng = np.random.default_rng(3)
    r = rng.normal(0, 0.01, (300, 3))
    links = np.array([[False, True, False], [True, False, False], [False, False, False]])
    got = {n: w(r) for n, w in em.weighers(links, 0.4).items()}
    assert sorted(got) == ["hrp", "hrp_edges", "hrp_lag", "minvar", "minvar_edges", "minvar_lag"]
    for w in got.values():
        assert w.sum() == pytest.approx(1.0) and np.all(w >= -1e-12)
    assert got["hrp"] == pytest.approx(hrp_from_covariance(np.cov(r, rowvar=False, ddof=1)))
    assert got["hrp_edges"][2] > got["hrp"][2]  # the unlinked ticker gains
    unlinked = {n: w(r) for n, w in em.weighers(np.zeros((3, 3), bool), 0.4).items()}
    assert unlinked["hrp_edges"] == pytest.approx(unlinked["hrp"])


def test_book_holds_each_months_weights_and_counts_turnover():
    returns = np.log(np.array([[1.1, 1.0], [1.0, 1.2], [1.2, 1.0], [1.0, 1.1]]))
    flips = iter([np.array([1.0, 0.0]), np.array([0.0, 1.0])])
    got, turnover = em.book(returns, [2, 3], 2, lambda _r: next(flips))
    assert got == pytest.approx([0.2, 0.1])
    assert turnover == pytest.approx(2.0)
    one, none = em.book(returns, [2], 2, lambda _r: np.array([0.5, 0.5]))
    assert one == pytest.approx([0.1, 0.05]) and none == 0.0


def test_measures_read_weeks_days_and_the_drawdown():
    daily = np.array([0.1, -0.5, 0.2, 0.0])
    got = em.measures(daily, [1, 1, 2, 2])
    weekly = np.array([math.log(1.1) + math.log(0.5), math.log(1.2)])
    assert got["vol_weekly"] == pytest.approx(weekly.std(ddof=1) * math.sqrt(52))
    assert got["max_dd"] == pytest.approx(0.5)
    assert got["a_year"] == pytest.approx(math.exp(np.log1p(daily).mean() * 261) - 1)
    assert got["vol_daily"] > 0


def test_paired_summarises_differences():
    got = em.paired([-1.0, -2.0, 1.0, -3.0])
    assert got["n"] == 4 and got["mean"] == pytest.approx(-1.25) and got["below"] == 0.75
    assert got["median"] == pytest.approx(-1.5) and got["t"] < 0
    assert math.isnan(em.paired([1.0])["t"]) and math.isnan(em.paired([1.0, 1.0])["t"])


def test_cut_keeps_the_window():
    days = [date(2020, 1, d) for d in (1, 2, 3)]
    assert es.cut({"A": [1.0, 2.0, 3.0]}, days, date(2020, 1, 2), date(2020, 1, 3)) == {
        "A": [2.0, 3.0]
    }


def test_link_test_and_delta_on_pairs_where_links_add_to_the_earlier_correlation():
    rng = np.random.default_rng(4)
    rows, linked = [], set()
    for i in range(300):
        pair = frozenset((f"A{i}", f"B{i}"))
        pre = float(rng.uniform(0, 0.8))
        link = i % 3 == 0
        if link:
            linked.add(pair)
        bump = 0.2 if link else 0.0
        rows.append({"pair": pair, "pre_daily": pre, "pre_weekly": pre,
                     "after_daily": pre, "after_weekly": pre + bump,
                     "half1_daily": pre, "half1_weekly": pre + bump,
                     "half2_daily": pre, "half2_weekly": pre + bump})  # fmt: skip
    dropped = frozenset(("A1", "B1"))
    got = es.link_test(rows, linked, {dropped}, "after_weekly", "persistent")
    assert got["pairs"] == 299 and got["linked"] == 100
    assert got["gap"] == pytest.approx(0.2, abs=0.01) and got["fit"]["linked"] == pytest.approx(0.2)
    assert got["p"] < 0.01 and len(got["bins"]) == em.DECILES
    gap = es.link_test(rows, linked, set(), "gap", "persistent")
    assert gap["gap"] == pytest.approx(0.2, abs=0.01)
    assert es.delta_line(rows, linked, set())["delta"] == pytest.approx(0.2)
    flat = [{**r, "half1_weekly": r["half1_daily"] - (0.1 if r["pair"] in linked else 0)}
            for r in rows]  # fmt: skip
    assert es.delta_line(flat, linked, set())["delta"] == 0.0
    assert es._mean([]) is None


def test_link_lines_count_and_test_each_group():
    rng = np.random.default_rng(5)
    names = [f"T{i}" for i in range(12)]
    rows = []
    for a, b in __import__("itertools").combinations(names, 2):
        pre = float(rng.uniform(0, 0.8))
        rows.append(
            {
                "pair": frozenset((a, b)),
                "pre_daily": pre,
                "pre_weekly": pre,
                **{
                    f"{w}_{f}": pre + float(rng.normal(0, 0.05))
                    for w in ("after", "half1", "half2")
                    for f in ("daily", "weekly")
                },
            }
        )
    builds = {
        d: {("T0", "T1", "granger"), ("T1", "T0", "pcmci"), ("T2", "T3", "granger")}
        for d in es.BUILDS
    }
    builds[es.BUILDS[-1]] = builds[es.BUILDS[-1]] | {("T4", "T5", "granger")}
    lines, linked = es.link_lines(rows, builds)
    assert linked == {frozenset(("T0", "T1")), frozenset(("T2", "T3"))}
    counts = lines[0]
    assert counts["persistent"] == 3 and counts["pairs_linked"] == 2
    assert counts["pairs_two_way"] == 1 and counts["pairs_some_builds"] == 1
    groups = [x["group"] for x in lines[1:]]
    assert groups == ["persistent"] * 4 + ["persistent_granger", "persistent_pcmci", "two_way",
                                           "last_build_only"]  # fmt: skip


def test_basket_lines_compare_the_weightings_on_random_baskets(monkeypatch):
    monkeypatch.setattr(es, "BASKETS", 3)
    monkeypatch.setattr(es, "SIZE", 3)
    monkeypatch.setattr(es, "WINDOW", 20)
    monkeypatch.setattr(es, "TEST", date(2023, 2, 1))
    days = es.grid("daily", date(2022, 12, 1), date(2023, 4, 30))
    rng = np.random.default_rng(6)
    daily = {f"T{i}": [float(x) for x in rng.normal(0, 0.01, len(days))] for i in range(5)}
    daily["LATE"] = [None] * 40 + [0.0] * (len(days) - 40)  # too short for the test
    got = es.basket_lines(daily, days, {frozenset(("T0", "T1"))}, 0.3)[0]
    assert got["universe"] == 5 and got["rebalances"] == 3 and got["baskets"] == 3
    assert got["start"] == "2023-02-01" and set(got["means"]) == {
        "hrp",
        "hrp_edges",
        "hrp_lag",
        "minvar",
        "minvar_edges",
        "minvar_lag",
    }
    assert "hrp_edges-hrp:vol_weekly" in got["diffs"]
    assert got["diffs"]["hrp_edges-hrp:vol_weekly:linked"]["n"] == got["with_link"]
