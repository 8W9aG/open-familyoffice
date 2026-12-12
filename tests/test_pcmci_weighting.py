"""Tests of the paper on a weighting from PCMCI edges alone (#2817)."""

from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import edge_diversity_model as em  # noqa: E402
import edge_strategy_study as ss  # noqa: E402
import pcmci_weighting_model as pm  # noqa: E402
import pcmci_weighting_study as ps  # noqa: E402

P = frozenset


def test_exposure_shares_each_strategys_weight_equally_among_its_tickers():
    tickers = {"A": ["x"], "B": ["y"], "C": ["x", "z"], "D": ["w"]}
    linked = {P(("x", "y")), P(("y", "z"))}
    got = pm.exposure(tickers, linked)
    assert got[P(("A", "B"))] == 1.0  # one ticker each, linked
    assert got[P(("B", "C"))] == pytest.approx(1.0)  # y-x and y-z: 2 / (1 * 2)
    assert P(("A", "C")) not in got  # x and x share a ticker; x-z has no edge
    assert P(("A", "D")) not in got and P(("C", "D")) not in got
    half = pm.exposure({"A": ["x"], "C": ["x", "z"], "E": ["y", "q"]}, linked)
    assert half[P(("A", "E"))] == pytest.approx(0.5)  # x-y of 1 * 2
    assert half[P(("C", "E"))] == pytest.approx(0.5)  # x-y and z-y of 2 * 2


def test_weights_is_symmetric_with_a_zero_diagonal():
    got = pm.weights({P(("A", "B")): 0.5}, ["A", "B", "C"])
    assert got.tolist() == [[0.0, 0.5, 0.0], [0.5, 0.0, 0.0], [0.0, 0.0, 0.0]]


def test_rise_matches_the_boolean_rise_of_2458_and_scales_by_weight():
    rng = np.random.default_rng(3)
    cov = np.cov(rng.normal(size=(200, 3)), rowvar=False)
    link = np.array([[False, True, False], [True, False, False], [False, False, False]])
    assert np.allclose(pm.rise(cov, link, 0.1), em.raised(cov, link, 0.1))
    sd = np.sqrt(np.diag(cov))
    corr = cov / np.outer(sd, sd)
    half = pm.rise(cov, link * 0.5, 0.2)
    got = half / np.outer(np.sqrt(np.diag(half)), np.sqrt(np.diag(half)))
    assert got[0, 1] == pytest.approx(corr[0, 1] + 0.1, abs=1e-6)
    assert got[0, 2] == pytest.approx(corr[0, 2], abs=1e-6)  # a scale of 0 keeps it
    assert np.allclose(pm.rise(cov, link, 0.0), em.nearest_psd(cov))
    capped = pm.rise(cov, link, 5.0)
    top = capped[0, 1] / np.sqrt(capped[0, 0] * capped[1, 1])
    assert top <= em.CAP + 1e-6


def _rows(effect: float, seed: int = 1) -> tuple[list[dict], set, dict]:
    rng = np.random.default_rng(seed)
    rows, linked, weight = [], set(), {}
    for i in range(400):
        pair = P((f"a{i}", f"b{i}"))
        flag = i % 4 == 0
        share = 0.5 if flag and i % 8 == 0 else (1.0 if flag else 0.0)
        if flag:
            linked.add(pair)
            weight[pair] = share
        pre = float(rng.normal(0.05, 0.1))
        weekly = 0.6 * pre + effect * share + float(rng.normal(0, 0.01))
        rows.append(
            {
                "pair": pair,
                "pre_weekly": pre,
                "half1_weekly": weekly,
                "half1_daily": weekly - effect * flag - float(rng.normal(0, 0.005)),
            }
        )
    return rows, linked, weight


def test_fit_rises_recovers_each_rise_and_floors_a_fall_at_zero():
    rows, linked, weight = _rows(0.04)
    got = pm.fit_rises(rows, linked, weight)
    assert got["fits"]["level"]["linked"] == pytest.approx(got["deltas"]["level"])
    assert 0.025 < got["deltas"]["level"] < 0.04  # the halves at 0.5 dilute a binary link
    assert got["deltas"]["exposure"] == pytest.approx(0.04, abs=0.005)
    assert got["deltas"]["gap"] == pytest.approx(0.04, abs=0.005)
    down = pm.fit_rises(*_rows(-0.04))
    assert down["deltas"] == {"gap": 0.0, "level": 0.0, "exposure": 0.0}
    assert down["fits"]["level"]["linked"] < 0


def test_weighers_name_each_base_and_variant_and_give_weights():
    rng = np.random.default_rng(5)
    r = rng.normal(0, 0.01, size=(120, 3))
    link = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
    got = pm.weighers({"pcmci_level": (link, 0.3), "pcmci_none": (link, 0.0)})
    assert set(got) == {
        "hrp",
        "hrp_lag",
        "minvar",
        "minvar_lag",
        "hrp_pcmci_level",
        "minvar_pcmci_level",
        "hrp_pcmci_none",
        "minvar_pcmci_none",
    }
    for w in got.values():
        weights = w(r)
        assert weights.sum() == pytest.approx(1.0) and (weights >= -1e-9).all()
    assert np.allclose(got["minvar_pcmci_none"](r), got["minvar"](r), atol=1e-6)
    assert not np.allclose(got["hrp_pcmci_level"](r), got["hrp"](r))


def _builds() -> dict[str, set]:
    stay = {("x", "y", "pcmci"), ("y", "z", "granger"), ("x", "q", "pcmci")}
    return {"d1": stay | {("w", "z", "granger")}, "d2": set(stay), "d3": set(stay)}


def test_groups_sort_the_pairs_as_2599_did():
    tickers = {"A": ["x"], "B": ["y"], "C": ["z"], "D": ["w"], "E": ["x", "q"]}
    got = ps.groups(_builds(), tickers)
    assert got["persistent"] == 3 and got["persistent_pcmci"] == 2
    assert got["ticker_pairs_pcmci"] == 2
    assert got["pcmci"] == {P(("A", "B")), P(("B", "E")), P(("A", "E"))}
    assert got["shared"] == {P(("A", "E"))}
    assert P(("B", "C")) in got["drop"]  # a Granger edge alone
    assert P(("C", "D")) in got["drop"]  # an edge in one build only
    assert P(("A", "E")) in got["drop"]  # a common ticker
    assert P(("A", "B")) not in got["drop"] and P(("A", "C")) not in got["drop"]
    assert got["weight"][P(("A", "B"))] == 1.0
    assert got["weight"][P(("B", "E"))] == pytest.approx(0.5)


def test_link_lines_test_each_window(monkeypatch):
    monkeypatch.setattr(ss, "DRAWS", 20)
    rng = np.random.default_rng(2)
    rows, pcmci = [], set()
    for i in range(60):
        pair = P((f"a{i}", f"b{i}"))
        if i % 3 == 0:
            pcmci.add(pair)
        row = {"pair": pair, "pre_weekly": float(rng.normal())}
        for w in ("after", "half1", "half2"):
            row[f"{w}_weekly"] = float(rng.normal()) + (i % 3 == 0)
            row[f"{w}_daily"] = float(rng.normal())
        rows.append(row)
    found = {"pcmci": pcmci, "shared": set(), "drop": set()}
    lines = ps.link_lines(rows, found)
    assert [x["outcome"] for x in lines] == ["after_weekly", "half1_weekly", "half2_weekly",
                                             "gap"]  # fmt: skip
    assert all(x["group"] == "persistent_pcmci" and x["linked"] == 20 for x in lines)
    assert lines[0]["gap"] > 0.5


def _books(monkeypatch) -> tuple[dict, list[date]]:
    monkeypatch.setattr(ss, "WINDOW", 20)
    monkeypatch.setattr(ss, "TEST", date(2023, 2, 1))
    first, last = date(2022, 12, 1), date(2023, 4, 28)
    days = [first + timedelta(days=i) for i in range((last - first).days + 1)]
    days = [d for d in days if d.weekday() <= 4]
    rng = np.random.default_rng(6)
    common = rng.normal(0, 0.01, len(days))
    daily = {f"T{i}": [float(x) for x in rng.normal(0, 0.01, len(days)) + common]
             for i in range(5)}  # fmt: skip
    daily["LATE"] = [None] * 40 + [0.01] * (len(days) - 40)  # too short for the books
    return daily, days


def _found() -> dict:
    pair = P(("T0", "T1"))
    return {"pcmci": {pair}, "weight": {pair: 0.5}}


DELTAS = {"gap": 0.0, "level": 0.2, "exposure": 0.3}


def test_variants_for_gives_each_scale_and_rise():
    got = ps.variants_for(_found(), DELTAS)(["T0", "T1", "T2"])
    assert set(got) == {"pcmci_gap", "pcmci_level", "pcmci_exposure"}
    assert got["pcmci_gap"][1] == 0.0 and got["pcmci_level"][1] == 0.2
    assert got["pcmci_level"][0][0, 1] == 1.0 and got["pcmci_exposure"][0][1, 0] == 0.5
    assert got["pcmci_exposure"][1] == 0.3 and got["pcmci_level"][0][0, 2] == 0.0


def test_means_average_all_books_or_the_kept_ones():
    rs = {"hrp": [{m: 1.0 for m in ps.MEASURES}, {m: 3.0 for m in ps.MEASURES}]}
    assert ps.means(rs)["hrp"]["vol_weekly"] == 2.0
    assert ps.means(rs, [False, True])["hrp"]["turnover"] == 3.0


def test_basket_line_compares_each_variant(monkeypatch):
    daily, days = _books(monkeypatch)
    monkeypatch.setattr(ss, "BASKETS", 6)
    monkeypatch.setattr(ss, "SIZE", 3)
    got = ps.basket_line(daily, days, _found(), DELTAS)
    assert got["universe"] == 5 and got["rebalances"] == 3 and got["baskets"] == 6
    assert got["start"] == "2023-02-01" and got["end"] == "2023-04-28"
    assert len(got["means"]) == 10 and "minvar_pcmci_exposure" in got["means"]
    assert got["with_link"] == got["linked_pairs"] > 0  # one linked pair at most a basket
    assert got["diffs"]["hrp_pcmci_level-hrp:vol_weekly"]["n"] == 6
    gap = got["diffs"]["minvar_pcmci_gap-minvar:vol_weekly"]["mean"]
    assert abs(gap) < 1e-6  # a rise of 0 changes only the move to the nearest matrix
    if got["with_link"] > 1:
        assert got["diffs"]["hrp_lag-hrp:vol_weekly:linked"]["n"] == got["with_link"]


def test_registry_lines_weigh_each_portfolio_of_two_or_more(monkeypatch):
    daily, days = _books(monkeypatch)
    reg = SimpleNamespace(portfolios={
        p: SimpleNamespace(id=p, weighting="hrp" if p == "P1" else None,
                           holdings=[SimpleNamespace(strategy=h) for h in hs])
        for p, hs in {"P2": ["T2", "T3", "LATE"], "P1": ["T0", "T1", "T2"],
                      "P3": ["T0", "LATE"]}.items()})  # fmt: skip
    lines = ps.registry_lines(reg, daily, days, _found(), DELTAS)
    books = lines[:-1]
    assert [x["portfolio"] for x in books] == ["P1", "P2"]
    assert books[0]["linked_pairs"] == 1 and books[0]["weighting"] == "hrp"
    assert books[1]["linked_pairs"] == 0 and books[1]["weighting"] == "fixed or equal"
    assert books[1]["strategies"] == 2 and books[1]["held"] == 3
    assert set(books[0]["measures"]["minvar_pcmci_level"]) == set(ps.MEASURES)
    total = lines[-1]
    assert total["portfolios"] == 2 and total["with_link"] == 1
    assert total["diffs"]["minvar_pcmci_level-minvar:vol_weekly"]["n"] == 2
