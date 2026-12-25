"""Tests of the paper on graph edges between strategies (#2599)."""

# Reads data: papers/graph-edges-portfolio-diversity

from __future__ import annotations

import json
import math
import sys
from datetime import date, timedelta
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import edge_diversity_model as em  # noqa: E402
import edge_strategy_model as sm  # noqa: E402
import edge_strategy_study as ss  # noqa: E402


def _weekdays(first: date, last: date) -> list[date]:
    days = [first + timedelta(days=i) for i in range((last - first).days + 1)]
    return [d for d in days if d.weekday() <= sm.FRIDAY]


def test_weekday_moves_a_weekend_to_the_next_monday():
    assert sm.weekday(date(2024, 1, 5)) == date(2024, 1, 5)  # a Friday stays
    assert sm.weekday(date(2024, 1, 6)) == date(2024, 1, 8)  # a Saturday
    assert sm.weekday(date(2024, 1, 7)) == date(2024, 1, 8)  # a Sunday
    assert sm.weekday(date(2024, 1, 1)) == date(2024, 1, 1)  # a Monday stays


def test_daily_sums_log_returns_by_weekday():
    series = [["2024-01-05T15:00:00+00:00", 0.01, 0.0],
              ["2024-01-05T16:00:00+00:00", 0.02, 0.0],
              ["2024-01-06T00:00:00+00:00", -0.01, 0.0],
              ["2024-01-08T00:00:00+00:00", 0.03, 0.0]]  # fmt: skip
    got = sm.daily(series)
    assert set(got) == {date(2024, 1, 5), date(2024, 1, 8)}
    assert got[date(2024, 1, 5)] == pytest.approx(math.log1p(0.01) + math.log1p(0.02))
    assert got[date(2024, 1, 8)] == pytest.approx(math.log1p(-0.01) + math.log1p(0.03))


def test_on_days_is_zero_inside_the_span_and_none_outside():
    days = _weekdays(date(2024, 1, 1), date(2024, 1, 5))
    got = sm.on_days({date(2024, 1, 2): 0.1, date(2024, 1, 4): 0.2}, days)
    assert got == [None, 0.1, 0.0, 0.2, None]
    assert sm.on_days({}, days) == [None] * 5


def test_weekly_sums_each_iso_week_and_drops_a_part_week():
    days = _weekdays(date(2024, 1, 1), date(2024, 1, 12))
    values: list[float | None] = [0.1] * 10
    assert sm.weekly(values, days) == pytest.approx([0.5, 0.5])
    values[7] = None
    got = sm.weekly(values, days)
    assert got[0] == pytest.approx(0.5) and got[1] is None
    values = [None] + [0.1] * 9  # None first, then values: the week stays None
    assert sm.weekly(values, days)[0] is None


def test_links_join_strategies_through_different_tickers_only():
    tickers = {"A": ["x", "y"], "B": ["z"], "C": ["x"], "D": ["w"]}
    linked = {frozenset(("y", "z")), frozenset(("x", "x2"))}
    joined, shared = sm.links(tickers, linked)
    assert joined == {frozenset(("A", "B"))}
    assert shared == {frozenset(("A", "C"))}
    # A common ticker is not an edge: an edge needs two different tickers.
    joined, _ = sm.links({"A": ["x"], "C": ["x"]}, {frozenset(("x",))})
    assert joined == set()


def test_matrix_marks_pairs_and_not_the_diagonal():
    got = sm.matrix({frozenset(("A", "B"))}, ["A", "B", "C"])
    assert got.tolist() == [[False, True, False], [True, False, False], [False, False, False]]


def test_varied_needs_a_spread_in_every_window():
    r = np.random.default_rng(1).normal(0, 0.01, (30, 2))
    assert sm.varied(r, [10, 20], 10)
    r[10:20, 1] = 0.0
    assert not sm.varied(r, [10, 20], 10)
    assert sm.varied(r, [10], 10)


def test_ticker_delta_reads_the_earlier_paper(tmp_path, monkeypatch):
    assert ss.ticker_delta() > 0
    (tmp_path / "results.jsonl").write_text(json.dumps({"experiment": "run"}) + "\n")
    monkeypatch.setattr(ss, "TICKER_PAPER", tmp_path)
    with pytest.raises(SystemExit):
        ss.ticker_delta()


def _record(path: Path, sid: str, start: str, end: str, series: list | None = None) -> None:
    rows = series or [[f"{start}T00:00:00+00:00", 0.0, 0.0], [f"{end}T00:00:00+00:00", 0.0, 0.0]]
    path.joinpath(f"{sid}.json").write_text(json.dumps({"start": f"{start}T00:00:00+00:00",
                                                        "end": f"{end}T00:00:00+00:00",
                                                        "series": rows}))  # fmt: skip


def _registry(strategies: dict[str, list[str]], portfolios: dict[str, list[str]]) -> object:
    names = {t for ts in strategies.values() for t in ts}
    return SimpleNamespace(
        tickers={t: SimpleNamespace(id=t, sources=[SimpleNamespace(dataset="yahoo-finance",
                                                                   symbol=t)])
                 for t in names},
        strategies={s: SimpleNamespace(tickers=ts) for s, ts in strategies.items()},
        portfolios={p: SimpleNamespace(id=p, weighting="hrp" if p == "P1" else None,
                                       holdings=[SimpleNamespace(strategy=h) for h in hs])
                    for p, hs in portfolios.items()},
    )  # fmt: skip


def test_chosen_keeps_strategies_on_graph_tickers_with_a_long_record(tmp_path, monkeypatch):
    monkeypatch.setattr(ss, "RECORDS", tmp_path)
    reg = _registry({"OK": ["SPY", "TLT"], "OFF": ["SPY", "BTC"], "SHORT": ["SPY"],
                     "LATE": ["TLT"], "NONE": ["SPY"], "EMPTY": []}, {})  # fmt: skip
    for sid in ("OK", "OFF", "EMPTY"):
        _record(tmp_path, sid, "2010-01-01", "2026-12-09")
    _record(tmp_path, "SHORT", "2010-01-01", "2026-12-03")
    _record(tmp_path, "LATE", "2017-01-02", "2026-12-09")
    keys = {"yahoo-finance/SPY", "yahoo-finance/TLT"}
    assert ss.chosen(reg, keys) == {"OK": ["yahoo-finance/SPY", "yahoo-finance/TLT"]}
    _record(tmp_path, "EDGE", "2017-01-01", "2026-12-04")
    reg.strategies["EDGE"] = SimpleNamespace(tickers=["SPY"])
    assert set(ss.chosen(reg, keys)) == {"OK", "EDGE"}


def test_read_returns_and_window(tmp_path, monkeypatch):
    monkeypatch.setattr(ss, "RECORDS", tmp_path)
    days = _weekdays(date(2024, 1, 1), date(2024, 1, 12))
    series = [[f"{d}T00:00:00+00:00", 0.01, 0.0] for d in days[1:]]
    _record(tmp_path, "A", str(days[1]), str(days[-1]), series)
    got = ss.read_returns(["A"], days)
    assert got["A"][0] is None and got["A"][1] == pytest.approx(math.log1p(0.01))
    part = ss.window(got, days, date(2024, 1, 8), date(2024, 1, 12))
    assert len(part["daily"]["A"]) == 5
    assert part["weekly"]["A"] == pytest.approx([5 * math.log1p(0.01)])
    assert ss.window(got, days, date(2024, 1, 1), date(2024, 1, 5))["weekly"]["A"] == [None]


def _rows(names: list[str], linked: set, bump: float, seed: int) -> list[dict]:
    rng = np.random.default_rng(seed)
    rows = []
    for a, b in combinations(names, 2):
        pair = frozenset((a, b))
        pre = float(rng.uniform(0, 0.8))
        up = bump if pair in linked else 0.0
        rows.append({"pair": pair, "pre_daily": pre, "pre_weekly": pre,
                     **{f"{w}_daily": pre for w in ("after", "half1", "half2")},
                     **{f"{w}_weekly": pre + up for w in ("after", "half1", "half2")}})  # fmt: skip
    return rows


def test_pair_rows_keep_pairs_with_every_correlation(monkeypatch):
    monkeypatch.setattr(ss, "LEAST", {"daily": 5, "weekly": 2})
    monkeypatch.setattr(ss, "LEAST_AFTER", {"daily": 5, "weekly": 2})
    rng = np.random.default_rng(2)

    def part(names: list[str]) -> dict:
        out: dict = {"daily": {}, "weekly": {}}
        for n in names:
            out["daily"][n] = [float(x) for x in rng.normal(0, 1, 10)]
            out["weekly"][n] = [float(x) for x in rng.normal(0, 1, 4)]
        out["daily"]["C"] = [None] * 10
        return out

    names = ["A", "B", "C"]
    before, after = part(names), {"after": part(names)}
    rows = ss.pair_rows(before, after)
    assert [r["pair"] for r in rows] == [frozenset(("A", "B"))]
    assert set(rows[0]) == {"pair", "pre_daily", "pre_weekly", "after_daily", "after_weekly"}


def test_value_reads_a_column_or_the_gap():
    row = {"after_weekly": 0.5, "after_daily": 0.2, "half1_weekly": 0.4, "half1_daily": 0.3}
    assert ss._value(row, "after_weekly") == 0.5
    assert ss._value(row, "gap") == pytest.approx(0.3)
    assert ss._value(row, "gap", "half1") == pytest.approx(0.1)
    assert ss._mean([]) is None and ss._mean([1.0, 3.0]) == 2.0


def test_link_test_finds_a_gap_and_skips_a_group_too_small():
    names = [f"S{i}" for i in range(25)]
    pairs = [frozenset(p) for p in combinations(names, 2)]
    linked = set(pairs[::3])
    rows = _rows(names, linked, 0.2, 3)
    got = ss.link_test(rows, linked, {pairs[1]}, "after_weekly", "g")
    assert got["pairs"] == len(rows) - 1 and got["linked"] == len(linked)
    assert got["gap"] == pytest.approx(0.2, abs=0.01) and got["p"] < 0.01
    assert got["fit"]["linked"] == pytest.approx(0.2) and len(got["bins"]) == em.DECILES
    assert got["mean_linked"] > got["mean_unlinked"] and got["pre_linked"] is not None
    gap = ss.link_test(rows, linked, set(), "gap", "g")
    assert gap["gap"] == pytest.approx(0.2, abs=0.01)
    small = ss.link_test(rows, {pairs[0]}, set(), "after_weekly", "one")
    assert small == {"experiment": "links", "group": "one", "outcome": "after_weekly",
                     "pairs": len(rows), "linked": 1}  # fmt: skip
    assert ss.link_test(rows, set(pairs[:2]), set(), "after_weekly", "two")["linked"] == 2


def test_link_lines_count_and_test_each_group():
    tickers = {"A": ["a"], "B": ["b"], "C": ["c"], "D": ["d"], "E": ["a", "e"],
               **{f"N{i}": [f"n{i}", f"m{i}", f"k{i}"] for i in range(8)}}  # fmt: skip
    lasting = {("a", "b", "granger"), ("c", "d", "pcmci"), ("b", "c", "pcmci")}
    lasting |= {(f"n{i}", f"n{i + 1}", "granger") for i in range(7)}
    builds = {d: set(lasting) for d in ss.BUILDS}
    builds[ss.BUILDS[-1]] = builds[ss.BUILDS[-1]] | {("d", "e", "granger")}
    linked_ok = {frozenset(("A", "B")), frozenset(("C", "D")), frozenset(("B", "C"))}
    rows = _rows(sorted(tickers), linked_ok, 0.1, 4)
    lines, linked, drop = ss.link_lines(rows, builds, tickers)
    assert frozenset(("A", "B")) in linked and frozenset(("B", "E")) in linked
    assert frozenset(("A", "E")) in drop  # they share the ticker a
    assert frozenset(("D", "E")) in drop  # linked in the last build only
    counts = lines[0]
    assert counts["strategies"] == 13 and counts["persistent"] == len(lasting)
    assert counts["pairs_shared"] == 1 and counts["pairs_some_builds"] == 1
    assert counts["narrow_strategies"] == 5 and counts["pairs_tested"] == len(rows)
    assert counts["ticker_pairs_linked"] == len(lasting)
    groups = [(x["group"], x["outcome"]) for x in lines[1:]]
    assert groups == [("persistent", o) for o in ("after_weekly", "half1_weekly",
                                                  "half2_weekly", "gap")] + [
        ("narrow", "after_weekly"), ("narrow", "gap"), ("persistent_pcmci", "after_weekly"),
        ("shared", "after_weekly")]  # fmt: skip
    narrow = lines[5]
    assert narrow["linked"] == 4 and narrow["pairs"] == 8  # A to E, less A-E and D-E
    assert lines[7]["linked"] == 2  # C-D and B-C, by PCMCI
    assert lines[8]["linked"] == 1  # A-E share a ticker and no edge


def test_delta_line_fits_the_first_half_and_floors_at_zero():
    names = [f"S{i}" for i in range(20)]
    linked = {frozenset(p) for p in list(combinations(names, 2))[::4]}
    rows = _rows(names, linked, 0.15, 5)
    assert ss.delta_line(rows, linked, set())["delta"] == pytest.approx(0.15)
    drop = {next(iter(linked))}
    assert ss.delta_line(rows, linked, drop)["fit"]["n"] == len(rows) - 1
    flat = [{**r, "half1_weekly": r["half1_daily"] - (0.1 if r["pair"] in linked else 0)}
            for r in rows]  # fmt: skip
    assert ss.delta_line(flat, linked, set())["delta"] == 0.0


def test_weighers_change_only_their_own_base():
    rng = np.random.default_rng(7)
    r = rng.normal(0, 0.01, (300, 3)) + rng.normal(0, 0.01, (300, 1))
    links = sm.matrix({frozenset(("A", "B"))}, ["A", "B", "C"])
    got = {n: w(r) for n, w in sm.weighers(links, {"edges": 0.3, "small": 0.0}).items()}
    assert set(got) == {"hrp", "hrp_lag", "hrp_edges", "hrp_small", "minvar", "minvar_lag",
                        "minvar_edges", "minvar_small"}  # fmt: skip
    for w in got.values():
        assert w.sum() == pytest.approx(1.0) and (w >= -1e-12).all()
    assert got["hrp_small"] == pytest.approx(got["hrp"])
    assert got["minvar_small"] == pytest.approx(got["minvar"], abs=1e-6)
    assert not np.allclose(got["hrp_edges"], got["hrp"])
    assert not np.allclose(got["minvar_edges"], got["minvar"], atol=1e-4)
    assert not np.allclose(got["hrp_lag"], got["hrp"])
    assert not np.allclose(got["minvar_lag"], got["minvar"], atol=1e-6)
    # Raising A-B moves weight from A and B to C.
    assert got["hrp_edges"][2] > got["hrp"][2] and got["minvar_edges"][2] > got["minvar"][2]


def test_diffs_pair_each_variant_with_its_base():
    results = {n: [{m: v + k for m in ("vol_weekly", "vol_daily", "max_dd", "a_year",
                                        "turnover")} for k in range(3)]
               for n, v in (("hrp", 1.0), ("hrp_edges", 1.5), ("minvar", 2.0),
                            ("minvar_edges", 1.0))}  # fmt: skip
    got = sm.diffs(results, ["edges"], [True, False, True])
    assert got["hrp_edges-hrp:vol_weekly"]["mean"] == pytest.approx(0.5)
    assert got["minvar_edges-minvar:turnover"]["mean"] == pytest.approx(-1.0)
    assert got["hrp_edges-hrp:a_year:linked"]["n"] == 2
    assert "hrp_edges-hrp:a_year:linked" not in sm.diffs(results, ["edges"], [True, False, False])
    assert len(got) == 2 * 5 * 2


def _books(monkeypatch) -> tuple[dict, list[date]]:
    monkeypatch.setattr(ss, "WINDOW", 20)
    monkeypatch.setattr(ss, "TEST", date(2023, 2, 1))
    days = _weekdays(date(2022, 12, 1), date(2023, 4, 28))
    rng = np.random.default_rng(6)
    common = rng.normal(0, 0.01, len(days))
    daily = {f"T{i}": [float(x) for x in rng.normal(0, 0.01, len(days)) + common]
             for i in range(5)}  # fmt: skip
    daily["LATE"] = [None] * 40 + [0.01] * (len(days) - 40)  # too short for the books
    daily["FLAT"] = [0.0] * len(days)  # no spread
    return daily, days


def test_book_setup_finds_the_rebalances_and_the_strategies(monkeypatch):
    daily, days = _books(monkeypatch)
    first, starts, weeks, full = ss.book_setup(daily, days)
    assert days[first + starts[0]] == date(2023, 2, 1) and starts[0] == 20
    assert [days[first + s] for s in starts] == [date(2023, 2, 1), date(2023, 3, 1),
                                                 date(2023, 4, 3)]  # fmt: skip
    assert full == [f"T{i}" for i in range(5)]
    assert len(weeks) == len(days) - first - starts[0] and weeks[0] == 202305


def test_basket_line_compares_the_weightings(monkeypatch):
    daily, days = _books(monkeypatch)
    monkeypatch.setattr(ss, "BASKETS", 4)
    monkeypatch.setattr(ss, "SIZE", 3)
    got = ss.basket_line(daily, days, {frozenset(("T0", "T1"))}, {"edges": 0.3})
    assert got["universe"] == 5 and got["rebalances"] == 3 and got["baskets"] == 4
    assert got["start"] == "2023-02-01" and got["end"] == "2023-04-28"
    assert set(got["means"]) == {"hrp", "hrp_edges", "hrp_lag", "minvar", "minvar_edges",
                                 "minvar_lag"}  # fmt: skip
    assert 0 <= got["linked_share"] <= 1 and got["deltas"] == {"edges": 0.3}
    assert got["diffs"]["hrp_lag-hrp:vol_weekly"]["n"] == 4
    if got["with_link"] > 1:
        assert got["diffs"]["hrp_edges-hrp:vol_weekly:linked"]["n"] == got["with_link"]


def test_registry_lines_weigh_each_portfolio(monkeypatch):
    daily, days = _books(monkeypatch)
    reg = _registry({}, {"P1": ["T0", "T1", "T2"], "P2": ["T3", "T4", "LATE"],
                         "P3": ["T0", "FLAT"], "P4": ["T1", "T3"]})  # fmt: skip
    lines = ss.registry_lines(reg, daily, days, {frozenset(("T0", "T1"))}, {"edges": 0.3})
    books = lines[:-1]
    assert [x["portfolio"] for x in books] == ["P1", "P2", "P4"]
    assert books[0]["linked_pairs"] == 1 and books[0]["weighting"] == "hrp"
    assert books[1]["strategies"] == 2 and books[1]["held"] == 3
    assert books[1]["weighting"] == "fixed or equal" and books[1]["linked_pairs"] == 0
    assert set(books[0]["measures"]["minvar_edges"]) == {"vol_weekly", "vol_daily", "a_year",
                                                         "max_dd", "turnover"}  # fmt: skip
    total = lines[-1]
    assert total["portfolios"] == 3 and total["with_link"] == 1
    assert total["diffs"]["minvar_edges-minvar:vol_weekly"]["n"] == 3
