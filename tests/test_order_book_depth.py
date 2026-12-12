"""Tests of the study behind the paper on order-book depth (#2436)."""

from __future__ import annotations

import json
import math
import sys
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import order_book_depth_study as obd  # noqa: E402


def _strategy(sid: str, tickers: tuple[str, ...], horizon: str = "daily") -> SimpleNamespace:
    return SimpleNamespace(id=sid, tickers=tickers, horizon=horizon)


def _evaluation(sid: str, share: float | None, capped: float = 0.0, unvolumed: float = 0.0,
                at: str = "2026-12-09T00:00:00+00:00") -> dict:  # fmt: skip
    metrics = {obd.CAPPED: {"value": capped, "se": None},
               obd.UNVOLUMED: {"value": unvolumed, "se": None},
               obd.BAR_SHARE: {"value": 0.2, "se": None}}  # fmt: skip
    if share is not None:
        metrics[obd.SHARE] = {"value": share, "se": None}
    return {"unit": sid, "at": at, "metrics": metrics}


def test_latest_reads_the_last_line_or_none(tmp_path):
    path = tmp_path / "s.jsonl"
    path.write_text("")
    assert obd.latest(path) is None
    path.write_text('{"a": 1}\n{"a": 2}\n')
    assert obd.latest(path) == {"a": 2}


def test_value_is_none_when_missing_or_empty():
    assert obd.value({}, "x") is None
    assert obd.value({"x": {"value": None}}, "x") is None
    assert obd.value({"x": {"value": 3}}, "x") == 3.0


def test_capacity_scales_the_capital_by_the_cap_over_the_share():
    assert obd.capacity(0.05) == pytest.approx(obd.CAPITAL * obd.PARTICIPATION / 0.05)
    assert obd.capacity(None) is None
    assert obd.capacity(0.0) is None
    assert obd.capacity(math.inf) is None


def test_row_keeps_an_infinite_share_as_text_with_no_capacity():
    got = obd.row(_strategy("s", ("A", "B")), {"A": "fx", "B": "fx"},
                  _evaluation("s", math.inf, unvolumed=4))  # fmt: skip
    assert got["market"] == "fx"
    assert got["share"] == "inf"
    assert got["capacity"] is None
    assert got["unvolumed"] == 4


def test_row_names_a_strategy_of_two_markets_mixed():
    got = obd.row(_strategy("s", ("A", "B", "Z")), {"A": "fx", "B": "crypto"},
                  _evaluation("s", 0.2, capped=3))  # fmt: skip
    assert got["market"] == obd.MIXED
    assert got["capped"] == 3
    assert got["capacity"] == pytest.approx(obd.CAPITAL / 2)


def test_group_counts_and_medians_only_the_sized_rows():
    rows = [{"capped": 1, "unvolumed": 0, "capacity": 1.0, "share": 0.2},
            {"capped": 0, "unvolumed": 2, "capacity": 3.0, "share": 0.05},
            {"capped": 0, "unvolumed": 5, "capacity": None, "share": "inf"}]  # fmt: skip
    got = obd.group(rows, "m", "all")
    assert (got["n"], got["capped"], got["unvolumed"], got["no_volume"]) == (3, 1, 2, 1)
    assert got["median_capacity"] == 2.0
    assert got["median_share"] == pytest.approx(0.125)
    assert got["past_cap"] == 1
    empty = obd.group(rows[2:], "m", "all")
    assert empty["median_share"] is None and empty["median_capacity"] is None


def test_horizon_group_splits_hourly_from_the_rest():
    assert obd.horizon_group("hourly") == obd.HOURLY
    assert obd.horizon_group("monthly") == obd.SLOWER


def test_curve_counts_the_capacities_below_each_capital():
    rows = [{"capacity": 2e4}, {"capacity": 2e6}, {"capacity": None}]
    got = {line["capital"]: line["past"] for line in obd.curve(rows, "all")}
    assert got[1e4] == 0
    assert got[1e5] == 1
    assert got[1e10] == 2
    assert {line["n"] for line in obd.curve(rows, "all")} == {2}


def test_newest_keeps_the_latest_line_of_each_strategy():
    rows = [{"id": "b", "at": "1"}, {"id": "a", "at": "1"}, {"id": "a", "at": "2"},
            {"id": "a", "at": "0"}]  # fmt: skip
    assert obd.newest(rows) == [{"id": "a", "at": "2"}, {"id": "b", "at": "1"}]


def _market() -> SimpleNamespace:
    times = [datetime(2020, 12, 30, tzinfo=UTC), datetime(2020, 12, 31, tzinfo=UTC),
             datetime(2021, 1, 1, tzinfo=UTC), datetime(2021, 1, 2, tzinfo=UTC)]  # fmt: skip
    return SimpleNamespace(
        times=times,
        volumes={
            "A": {times[0]: 100.0, times[1]: 100.0, times[2]: 0.0},
            "B": {times[1]: 200.0},
            "C": {},
        },  # fmt: skip
        closes={"A": dict.fromkeys(times, 10.0), "B": dict.fromkeys(times, 10.0)},
        multipliers={},
    )


def test_yearly_shares_keeps_each_years_worst_at_both_wealths():
    m = _market()
    # The run doubles in its first bar, so later shares at compounded wealth are twice the flat.
    run = SimpleNamespace(held=[{"A": 1.0, "C": 1.0}, {"A": 0.5, "B": 0.5}, {"A": 1.0}, {}],
                          returns=[1.0, 0.0, 0.0, 0.0])  # fmt: skip
    got = obd.yearly_shares(run, m, 1000.0)
    # 2020: A held at 1.0 on a mean of 100 is 100 / 100 = 1.0; then 0.5 of wealth 2000 is 1.0.
    assert got[2020]["share"] == pytest.approx(1.0)
    assert got[2020]["ticker"] == "A"
    assert got[2020]["flat"] == pytest.approx(1.0)
    # 2021: A's mean over its three bars is 200 / 3, at wealth 2000: 200 / (200 / 3) = 3.
    assert got[2021]["share"] == pytest.approx(3.0)
    assert got[2021]["flat"] == pytest.approx(1.5)


def test_yearly_shares_skips_a_ticker_before_its_first_volume_and_a_zero_mean():
    m = _market()
    m.volumes["A"] = {m.times[2]: 0.0}
    run = SimpleNamespace(held=[{"A": 1.0}, {"A": 0.0}, {"A": 1.0}, {}], returns=[0.0] * 4)
    got = obd.yearly_shares(run, m, 1000.0)
    assert 2020 not in got
    assert math.isinf(got[2021]["share"]) and math.isinf(got[2021]["flat"])


def test_today_takes_the_last_year():
    rows = {"s": {"market": "crypto", "horizon": "daily", "capacity": 50.0}}
    line = {"id": "s", "years": {"2025": {"flat": 0.5}, "2026": {"flat": 0.01}}}
    got = obd.today(line, rows)
    assert got["year"] == 2026
    assert got["capacity"] == pytest.approx(obd.CAPITAL * obd.PARTICIPATION / 0.01)
    assert got["whole"] == 50.0
    gone = obd.today({"id": "s", "years": {"2026": {"flat": "inf"}}}, rows)
    assert gone["flat"] == "inf" and gone["capacity"] is None


def test_study_reads_the_stores_and_adds_the_reruns(tmp_path):
    def put(folder: str, evaluations: list[dict]) -> None:
        path = tmp_path / folder / "evaluations" / "strategies" / f"{folder}.jsonl"
        path.parent.mkdir(parents=True)
        path.write_text("".join(json.dumps(e) + "\n" for e in evaluations))

    put("a", [_evaluation("a", 0.2, capped=1, at="2026-12-08T00:00:00+00:00")])
    put("b", [_evaluation("b", 0.01, unvolumed=2)])
    put("gone", [_evaluation("gone", 0.3)])
    put("bet", [{"unit": "bet", "at": "x", "metrics": {}}])
    put("empty", [])
    registry = SimpleNamespace(
        tickers={
            "A": SimpleNamespace(id="A", market="crypto"),
            "B": SimpleNamespace(id="B", market="equities"),
        },  # fmt: skip
        strategies={
            "a": _strategy("a", ("A",), "hourly"),
            "b": _strategy("b", ("B",)),
            "bet": _strategy("bet", ()),
        },  # fmt: skip
    )
    years = [{"kind": "years", "id": "a", "years": {"2026": {"flat": 0.001}}},
             {"kind": "years", "id": "other", "years": {}}]  # fmt: skip
    lines = obd.study(registry, tmp_path, years)
    summary = lines[0]
    assert (summary["strategies"], summary["dropped"]) == (2, 1)
    assert summary["first"].startswith("2026-12-08")
    kinds = [line["kind"] for line in lines]
    assert kinds.count("strategy") == 2
    assert kinds.count("today") == 1 and kinds.count("years") == 1
    groups = {(g["market"], g["horizon"]) for g in lines if g["kind"] == "group"}
    assert ("crypto", obd.HOURLY) in groups and ("crypto", obd.SLOWER) not in groups
    assert ("all", "all") in groups
    assert {c["market"] for c in lines if c["kind"] == "curve"} == {"crypto", "equities", "all"}
