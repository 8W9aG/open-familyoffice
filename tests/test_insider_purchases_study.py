"""The study of copying insiders by their purchases alone (#3538)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import insider_purchases_study as study  # noqa: E402

# Insider 9 trades each March from 2017, and once in May 2020. Insider 10 buys in 2020 only.
DAYS = [(1.0, 9, 5.0, (2017, 3)), (2.0, 9, -5.0, (2018, 3)), (3.0, 9, 5.0, (2019, 3)),
        (5.0, 9, 7.0, (2020, 3)), (4.0, 10, 2.0, (2020, 3)), (6.0, 9, 8.0, (2020, 5)),
        (7.0, 9, -1.0, (2021, 3))]  # fmt: skip


def _closes(n=140, stocks=2):
    dates = [f"2020-{1 + i // 28:02d}-{1 + i % 28:02d}" for i in range(n)]
    return {chr(65 + s): (dates, [100.0 + s * i for i in range(n)]) for s in range(stocks)}


def test_trades_are_classed_on_the_insider_s_own_earlier_years():
    assert study.classed(DAYS) == ["unclassified", "unclassified", "unclassified", "routine",
                                   "unclassified", "opportunistic", "routine"]  # fmt: skip


def test_kept_days_follow_the_rule_s_choice_in_the_order_they_were_public():
    buys = [(1.0, 9, 5.0), (3.0, 9, 5.0), (4.0, 10, 2.0), (5.0, 9, 7.0), (6.0, 9, 8.0)]
    assert study.kept(DAYS, "purchases") == buys
    assert study.kept(DAYS, "opportunistic") == [b for b in buys if b[0] != 5.0]
    assert len(study.kept(DAYS, "all")) == 7


def test_the_universe_starts_once_it_is_broad():
    closes_by = {"A": (["d1", "d2", "d3"], []), "B": (["d2", "d3"], [])}
    assert study.broad(closes_by, 2) == "d2"
    with pytest.raises(ValueError, match="no date has 3 stocks"):
        study.broad(closes_by, 3)


def test_outcomes_are_over_the_universe_and_none_when_the_data_end_or_start_too_late():
    closes_by = _closes()
    dates = closes_by["A"][0]
    index = {d: 1.0 + 0.01 * i for i, d in enumerate(dates)}
    row = study.outcomes("B", 10, closes_by, index, dates[10])
    assert (row["ticker"], row["bar"], row["date"], row["month"]) == ("B", 10, dates[10], "2020-01")
    assert row["x5"] == pytest.approx(115 / 110 - 1.15 / 1.10)
    assert row["x126"] == pytest.approx(236 / 110 - 2.36 / 1.10)
    assert study.outcomes("B", 14, closes_by, index, dates[0])["x126"] is None
    assert study.outcomes("B", 10, closes_by, index, dates[11])["x5"] is None


def _row(month, x, **more):
    return {"ticker": "A", "month": month, "owner": 9, "n": 3, "t": 1.0, "skilled": False,
            "hashed": False, **dict.fromkeys(study.EXCESS, x), **more}  # fmt: skip


def test_experiments_group_purchases_by_the_choice_of_the_insider():
    rows = [_row("2020-01", 0.04, skilled=True), _row("2020-01", 0.01, hashed=True, owner=10),
            _row("2020-02", 0.02, skilled=True, ticker="B"), _row("2020-02", 0.0, hashed=True),
            _row("2020-02", 0.5, n=2, owner=11), _row("2020-03", None, x5=0.1),
            _row("2020-03", None, x5=0.1, ticker="B"), _row("2020-03", None)]  # fmt: skip
    lines = study.experiments(rows, 3, {"A": "2020-04-01", "B": "2020-05-01"}, "2020-05-01")
    sample = lines[0]
    assert sample["purchases"] == 8 and sample["lost"] == 1  # A ended early; B's data are open
    assert sample["eligible purchases"] == 7 and sample["skilled purchases"] == 2
    assert sample["all insiders"] == 3 and sample["skilled companies"] == 2
    by = {(x["experiment"], x.get("group"), x.get("less")): x for x in lines}
    assert by["follow", "skilled", None]["x126"]["mean"] == pytest.approx(0.03)
    assert by["follow", "all", None]["x126"]["purchases"] == 5
    assert by["gap", "skilled", "hashed"]["x126"]["mean"] == pytest.approx(0.025)
    assert by["gap", "skilled", "all"]["x126"]["n"] == 2
    assert by["persistence", None, None]["spread"]["n"] == 0  # no month has five


def test_classes_split_purchases_from_sales():
    rows = [_row("2020-01", 0.04, net=1.0) | {"class": "opportunistic"},
            _row("2020-01", 0.01, net=1.0) | {"class": "routine"},
            _row("2020-01", -0.02, net=-1.0) | {"class": "opportunistic"},
            _row("2020-01", 0.03, net=-1.0) | {"class": "routine"},
            _row("2020-01", 9.0, net=0.0) | {"class": "routine"}]  # fmt: skip
    lines = study.by_class(rows)
    gaps = {x["side"]: x["x126"]["mean"] for x in lines if x["experiment"] == "class gap"}
    assert gaps == {"purchases": pytest.approx(0.03), "sales": pytest.approx(-0.05)}
    assert [x["trades"] for x in lines[:3]] == [1, 1, 0]
    assert [x["class"] for x in lines[:3]] == ["routine", "opportunistic", "unclassified"]


def test_the_typical_stock_s_dollars_a_day():
    got = study.typical({"A": [1.0, 3.0, 2.0], "B": [4.0], "C": [6.0], "D": []})
    assert got == {"stocks": 3, "lower quartile": 2.0, "median": 4.0, "upper quartile": 6.0}


def test_only_the_checks_that_decide_the_verdict_are_kept():
    dsr = {"name": "deflated Sharpe ratio", "passed": False, "reason": "DSR 0.5"}
    warned = {"name": "data quality", "passed": False,
              "reason": "a warning that doesn't change the verdict (#441): A"}  # fmt: skip
    assert study.deciding([warned, dsr]) == [dsr]


def test_growth_is_counted_from_the_first_holding():
    days = [["2020-01-01T21", 0.5, 0.5], ["2020-01-02T21", 0.1, 0.2], ["2020-01-03T21", 0.1, 0.0]]
    got = study.since_held(days, [0.0, 0.004, 0.0])
    assert got == {"first": "2020-01-02", "rule": pytest.approx(1.21),
                   "benchmark": pytest.approx(1.2)}  # fmt: skip
    with pytest.raises(ValueError, match="never held"):
        study.since_held(days, [0.0, 0.0, 0.0])
