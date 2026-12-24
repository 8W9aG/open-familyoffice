"""The evaluation unit (open_familyoffice/evaluation/evaluation.py) and where the store keeps it."""

import copy
import json
import math
import re
from dataclasses import replace

import pytest

from open_familyoffice.evaluation.evaluation import Check, Estimate, Evaluation, EvaluationError
from open_familyoffice.store.store import Store

GOOD = {
    "kind": "strategies",
    "unit": "hold-a",
    "at": "2026-01-02T00:00:00+00:00",
    "start": "2025-01-01T00:00:00+00:00",
    "end": "2025-12-31T00:00:00+00:00",
    "trials": 12,
    "metrics": {"sharpe": {"value": 0.8, "se": 0.3}, "pbo": {"value": 0.2, "se": None}},
    "checks": [
        {"name": "dsr", "passed": True, "reason": "0.97 against 0.95"},
        {"name": "costs", "passed": False, "reason": "the edge is within the round trip"},
    ],
    "verdict": "rejected",
}


def _with(**changes):
    data = copy.deepcopy(GOOD)
    data.update(changes)
    return data


def test_a_record_is_read_into_its_parts():
    e = Evaluation.from_dict(GOOD)
    assert (e.kind, e.unit, e.trials, e.verdict) == ("strategies", "hold-a", 12, "rejected")
    assert (e.start, e.end) == ("2025-01-01T00:00:00+00:00", "2025-12-31T00:00:00+00:00")
    assert e.metrics == {"sharpe": Estimate(0.8, 0.3), "pbo": Estimate(0.2, None)}
    assert e.checks == (
        Check("dsr", True, "0.97 against 0.95"),
        Check("costs", False, "the edge is within the round trip"),
    )


def test_a_record_reads_back_what_it_wrote():
    e = Evaluation.from_dict(GOOD)
    assert e.to_dict() == GOOD
    assert Evaluation.from_dict(e.to_dict()) == e


def test_times_are_kept_in_utc():
    e = Evaluation.from_dict(_with(start="2025-01-01T09:00:00+09:00"))
    assert e.start == "2025-01-01T00:00:00+00:00"
    # In UTC, a period that looks reversed in local times is the right way round.
    e = Evaluation.from_dict(
        _with(start="2025-06-01T08:00:00+09:00", end="2025-05-31T23:30:00+00:00")
    )
    assert e.start < e.end


def test_an_integer_metric_and_a_zero_error_are_fine():
    e = Evaluation.from_dict(_with(metrics={"trades": {"value": 3, "se": 0}}, checks=[]))
    assert e.metrics == {"trades": Estimate(3.0, 0.0)} and e.checks == ()
    assert isinstance(e.metrics["trades"].value, float)


def test_a_period_of_one_instant_is_fine():
    e = Evaluation.from_dict(_with(end=GOOD["start"]))
    assert e.start == e.end


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ([], "the record is not a mapping"),
        ({k: v for k, v in GOOD.items() if k != "trials"}, "the record is missing trials"),
        (_with(colour="red"), "the record has unknown colour"),
        (_with(kind="tickers"), "kind 'tickers' is not one of strategies, portfolios"),
        (_with(verdict="maybe"), "verdict 'maybe' is not one of rejected, candidate, paper trade"),
        (_with(unit="../x"), "unit '../x' is not a registry id"),
        (_with(unit=7), "unit 7 is not a registry id"),
        (_with(at="yesterday"), "at 'yesterday' is not an ISO 8601 time"),
        (_with(at=None), "at None is not an ISO 8601 time"),
        (_with(start="2025-01-01T00:00:00"), "start '2025-01-01T00:00:00' has no time zone"),
        (
            _with(end="2024-12-31T00:00:00+00:00"),
            "the period ends (2024-12-31T00:00:00+00:00) before",
        ),
        (_with(trials=0), "trials 0 is not a whole number of at least 1"),
        (_with(trials=2.0), "trials 2.0 is not a whole number of at least 1"),
        (_with(trials=True), "trials True is not a whole number of at least 1"),
        (_with(metrics=[]), "metrics is not a mapping of names to estimates"),
        (_with(checks={}), "checks is not a list"),
        (_with(metrics={"m": 1.0}), "metric m is not a mapping"),
        (_with(metrics={"m": {"value": 1.0}}), "metric m is missing se"),
        (
            _with(metrics={"m": {"value": "1", "se": None}}),
            "the value of m '1' is not a finite number",
        ),
        (_with(metrics={"m": {"value": float("nan"), "se": None}}), "the value of m nan is not"),
        (_with(metrics={"m": {"value": float("inf"), "se": None}}), "the value of m inf is not"),
        (_with(metrics={"m": {"value": True, "se": None}}), "the value of m True is not"),
        (_with(metrics={"m": {"value": 1.0, "se": -0.1}}), "the error of m is negative: -0.1"),
        (_with(metrics={"m": {"value": 1.0, "se": "x"}}), "the error of m 'x' is not a finite"),
        (_with(checks=["x"]), "a check is not a mapping"),
        (_with(checks=[{"name": "c", "passed": True}]), "a check is missing reason"),
        (
            _with(checks=[{"name": 1, "passed": True, "reason": "r"}]),
            "the check 1 needs a name and",
        ),
        (
            _with(checks=[{"name": "c", "passed": True, "reason": 2}]),
            "the check 'c' needs a name and",
        ),
        (
            _with(checks=[{"name": "c", "passed": "yes", "reason": "r"}]),
            "the check 'c' has passed 'yes',",
        ),
    ],
)
def test_a_malformed_record_is_refused(data, message):
    with pytest.raises(EvaluationError, match="^" + re.escape(message)):
        Evaluation.from_dict(data)


def test_the_store_keeps_each_evaluation_beside_the_ledger(tmp_path):
    store = Store(tmp_path)
    assert store.evaluations("strategies", "hold-a") == []
    first = Evaluation.from_dict(GOOD)
    second = Evaluation.from_dict(_with(at="2026-02-02T00:00:00+00:00", verdict="candidate"))
    store.evaluate(first)
    store.evaluate(second)
    assert store.evaluations("strategies", "hold-a") == [first, second]  # oldest first
    assert (tmp_path / "evaluations" / "strategies" / "hold-a.jsonl").is_file()
    assert store.evaluations("portfolios", "hold-a") == []


SERIES = [["2025-06-01T00:00:00+00:00", 0.01, 0.005], ["2025-06-02T09:00:00+09:00", -0.02, 0.0]]


def test_a_record_carries_its_series_and_reads_it_back():
    e = Evaluation.from_dict(_with(series=SERIES))
    assert e.series == (("2025-06-01T00:00:00+00:00", 0.01, 0.005),
                        ("2025-06-02T00:00:00+00:00", -0.02, 0.0))  # fmt: skip
    assert Evaluation.from_dict(e.to_dict()) == e
    assert e.to_dict()["series"][1] == ["2025-06-02T00:00:00+00:00", -0.02, 0.0]
    assert "series" not in Evaluation.from_dict(GOOD).to_dict()


@pytest.mark.parametrize(("series", "message"), [
    ("x", "series is not a list"),
    ([[1, 2]], "series row [1, 2] is not [time, return, benchmark]"),
    (["abc"], "series row 'abc' is not [time, return, benchmark]"),
    ([["nope", 0.0, 0.0]], "a series time 'nope' is not an ISO 8601 time"),
    ([["2025-06-01T00:00:00+00:00", "x", 0.0]], "a series return 'x' is not a finite number"),
    ([["2025-06-01T00:00:00+00:00", 0.0, math.inf]], "a series return inf is not a finite number"),
    (SERIES[::-1], "the series' times aren't increasing inside the period"),
    ([SERIES[0], SERIES[0]], "the series' times aren't increasing inside the period"),
    ([["2024-01-01T00:00:00+00:00", 0.0, 0.0]],
     "the series' times aren't increasing inside the period"),
    ([["2026-12-01T00:00:00+00:00", 0.0, 0.0]],
     "the series' times aren't increasing inside the period"),
])  # fmt: skip
def test_a_bad_series_is_refused(series, message):
    with pytest.raises(EvaluationError, match="^" + re.escape(message) + "$"):
        Evaluation.from_dict(_with(series=series))


def test_a_record_keeps_its_fingerprint_and_refuses_one_that_isnt_a_sha256():
    e = Evaluation("strategies", "s", "2026-01-02T00:00:00+00:00", "2025-01-01T00:00:00+00:00",
                   "2025-12-31T00:00:00+00:00", 3, {}, (), "candidate",
                   fingerprint="a" * 64)  # fmt: skip
    assert e.to_dict()["fingerprint"] == "a" * 64
    assert Evaluation.from_dict(e.to_dict()) == e
    assert "fingerprint" not in replace(e, fingerprint=None).to_dict()  # as before #876
    with pytest.raises(EvaluationError, match="^fingerprint 'xyz' is not a SHA-256 in hex$"):
        Evaluation.from_dict({**e.to_dict(), "fingerprint": "xyz"})


@pytest.mark.parametrize("data", [None, 5, "a record"])
def test_a_record_that_isnt_a_mapping_is_refused(data):
    with pytest.raises(EvaluationError):
        Evaluation.from_dict(data)


def test_unbounded_liquidity_metrics_accept_positive_infinity_only(tmp_path):
    metrics = {
        "max share of daily volume": {"value": math.inf, "se": None},
        "days to exit": {"value": math.inf, "se": 0.5},
    }
    e = Evaluation.from_dict(_with(metrics=metrics))
    assert e.metrics["days to exit"] == Estimate(math.inf, 0.5)
    assert e.metrics["max share of daily volume"] == Estimate(math.inf, None)
    encoded = e.to_dict()
    assert encoded["metrics"]["days to exit"] == {"value": "inf", "se": 0.5}
    assert encoded["metrics"]["max share of daily volume"] == {"value": "inf", "se": None}
    assert Evaluation.from_dict(json.loads(json.dumps(encoded, allow_nan=False))) == e
    store = Store(tmp_path)
    store.evaluate(e)
    assert store.evaluations(e.kind, e.unit) == [e]
    finite = Evaluation.from_dict(_with(metrics={"days to exit": {"value": 1.5, "se": None}}))
    assert finite.metrics["days to exit"] == Estimate(1.5, None)
    assert finite.to_dict()["metrics"]["days to exit"]["value"] == 1.5
    bad_bounded = replace(e, metrics={"sharpe": Estimate(math.inf, None)})
    assert bad_bounded.to_dict()["metrics"]["sharpe"]["value"] == math.inf
    with pytest.raises(EvaluationError, match="the value of sharpe"):
        Evaluation.from_dict(_with(metrics={"sharpe": {"value": "inf", "se": None}}))
    for bad in (-math.inf, math.nan, "-inf", "nan"):
        with pytest.raises(EvaluationError, match="the value of days to exit"):
            Evaluation.from_dict(_with(metrics={"days to exit": {"value": bad, "se": None}}))


def test_a_record_carries_its_bills_and_reads_them_back():
    e = Evaluation.from_dict(_with(series=SERIES, bills=[0.0001, 0.0002]))
    assert e.bills == (0.0001, 0.0002)
    assert Evaluation.from_dict(e.to_dict()) == e
    assert e.to_dict()["bills"] == [0.0001, 0.0002]
    assert "bills" not in Evaluation.from_dict(_with(series=SERIES)).to_dict()  # before #1348
    assert Evaluation.from_dict(_with(series=SERIES)).bills == ()


@pytest.mark.parametrize(("bills", "message"), [
    ("x", "bills is not a list"),
    ([0.0001], "bills has 1 rows, and the series 2"),
    ([0.0001, math.inf], "a bill return inf is not a finite number"),
])  # fmt: skip
def test_bad_bills_are_refused(bills, message):
    with pytest.raises(EvaluationError, match="^" + re.escape(message) + "$"):
        Evaluation.from_dict(_with(series=SERIES, bills=bills))


def test_a_record_carries_its_exposures_and_reads_them_back():
    e = Evaluation.from_dict(_with(series=SERIES, exposures=[0.5, 0.0]))
    assert e.exposures == (0.5, 0.0)
    assert Evaluation.from_dict(e.to_dict()) == e
    assert e.to_dict()["exposures"] == [0.5, 0.0]
    assert "exposures" not in Evaluation.from_dict(_with(series=SERIES)).to_dict()  # before #3483
    with pytest.raises(EvaluationError, match="^exposures has 1 rows, and the series 2$"):
        Evaluation.from_dict(_with(series=SERIES, exposures=[0.5]))
    with pytest.raises(EvaluationError, match="^an exposure nan is not a finite number$"):
        Evaluation.from_dict(_with(series=SERIES, exposures=[0.5, math.nan]))


def test_a_record_carries_its_members_and_reads_them_back():
    e = Evaluation.from_dict(_with(series=SERIES, members={"a": [0.01, -0.01], "b": [0, 0.02]}))
    assert e.members == {"a": (0.01, -0.01), "b": (0.0, 0.02)}
    assert Evaluation.from_dict(e.to_dict()) == e
    assert e.to_dict()["members"] == {"a": [0.01, -0.01], "b": [0.0, 0.02]}
    assert "members" not in Evaluation.from_dict(_with(series=SERIES)).to_dict()  # before #1351
    assert Evaluation.from_dict(_with(series=SERIES)).members == {}


def test_a_record_carries_its_mean_weights_and_reads_them_back():
    e = Evaluation.from_dict(_with(weights={"a": 0.25, "b": 1}))
    assert e.weights == {"a": 0.25, "b": 1.0}
    assert Evaluation.from_dict(e.to_dict()) == e
    assert "weights" not in Evaluation.from_dict(_with()).to_dict()  # before #1519


@pytest.mark.parametrize(("weights", "message"), [
    ([0.5], "weights is not a mapping of strategy ids to weights"),
    ({"Not An Id": 0.5}, "weight of 'Not An Id': not a registry id"),
    ({"a": math.inf}, "the weight of a inf is not a finite number"),
    ({"a": "half"}, "the weight of a 'half' is not a finite number"),
])  # fmt: skip
def test_bad_weights_are_refused(weights, message):
    with pytest.raises(EvaluationError, match="^" + re.escape(message) + "$"):
        Evaluation.from_dict(_with(weights=weights))


@pytest.mark.parametrize(("members", "message"), [
    ([], "members is not a mapping of strategy ids to returns"),
    ({"Not An Id": [0.0, 0.0]}, "member 'Not An Id' is not a registry id"),
    ({"a": [0.0]}, "member a doesn't have one return for each of 2 rows"),
    ({"a": "xy"}, "member a doesn't have one return for each of 2 rows"),
    ({"a": [0.0, math.nan]}, "a return of member a nan is not a finite number"),
])  # fmt: skip
def test_bad_members_are_refused(members, message):
    with pytest.raises(EvaluationError, match="^" + re.escape(message) + "$"):
        Evaluation.from_dict(_with(series=SERIES, members=members))


ROWS = [[f"2025-0{m}-01T00:00:00+00:00", 0.01, 0.0] for m in range(1, 6)]  # five rows


def test_a_record_carries_its_trades_and_reads_them_back():
    e = Evaluation.from_dict(_with(series=ROWS, trades=[[0, 1], [3, 4]]))
    assert e.trades == ((0, 1), (3, 4))
    assert Evaluation.from_dict(e.to_dict()) == e
    assert e.to_dict()["trades"] == [[0, 1], [3, 4]]
    assert "trades" not in Evaluation.from_dict(_with(series=ROWS)).to_dict()  # before #2757
    assert Evaluation.from_dict(_with(series=ROWS)).trades == ()
    assert Evaluation.from_dict(_with(series=ROWS, trades=[[4, 4]])).trades == ((4, 4),)


@pytest.mark.parametrize(("trades", "message"), [
    ("x", "trades is not a list of [first row, last row]"),
    ([[0]], "trade [0] is not [first row, last row]"),
    ([(0, 1)], "trade (0, 1) is not [first row, last row]"),
    ([[True, 1]], "trade [True, 1] is not [first row, last row]"),
    ([[0, 1.0]], "trade [0, 1.0] is not [first row, last row]"),
    ([[-1, 0]], "trade [-1, 0] is not in order inside the 5 rows"),
    ([[2, 1]], "trade [2, 1] is not in order inside the 5 rows"),
    ([[0, 5]], "trade [0, 5] is not in order inside the 5 rows"),
    ([[0, 1], [2, 3]], "trade [2, 3] is not in order inside the 5 rows"),  # they touch
    ([[3, 4], [0, 1]], "trade [0, 1] is not in order inside the 5 rows"),
])  # fmt: skip
def test_bad_trades_are_refused(trades, message):
    with pytest.raises(EvaluationError, match="^" + re.escape(message) + "$"):
        Evaluation.from_dict(_with(series=ROWS, trades=trades))
