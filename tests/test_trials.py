"""The trial ledger (open_familyoffice/evaluation/trials.py)."""

import json
import math
import re
from datetime import UTC, datetime, timedelta, timezone

import pytest

from open_familyoffice.evaluation.trials import Ledger, Trial, TrialError

T0 = datetime(2026, 1, 5, 12, tzinfo=UTC)


def _days(*values, start=0):
    return [((T0 + timedelta(days=start + i)).isoformat(), v) for i, v in enumerate(values)]


def test_a_trial_is_written_with_its_row_and_its_returns(tmp_path):
    ledger = Ledger(tmp_path)
    choices = {"start": "2020-01-01", "cleaning": "drop gaps"}
    t = ledger.add("hold-a", _days(0.01, 0.03), T0, parameters={"lookback": 20},
                   choices=choices, agent="agent-1")  # fmt: skip
    assert t == Trial(1, "hold-a", "hold-a", T0.isoformat(), {"lookback": 20},
                      {"start": "2020-01-01", "cleaning": "drop gaps"}, "agent-1", False,
                      math.sqrt(2), 2)  # fmt: skip
    assert ledger.trials("hold-a") == [t]
    assert ledger.series("hold-a", 1) == _days(0.01, 0.03)
    row = json.loads((tmp_path / "trials" / "hold-a.jsonl").read_text())
    assert row["number"] == 1 and row["sharpe"] == pytest.approx(math.sqrt(2))
    assert json.loads((tmp_path / "trials" / "hold-a" / "1.json").read_text()) == [
        [T0.isoformat(), 0.01],
        [(T0 + timedelta(days=1)).isoformat(), 0.03],
    ]


def test_numbers_run_on_within_a_family_and_never_repeat(tmp_path):
    ledger = Ledger(tmp_path)
    first = ledger.add("hold-a", _days(0.01, 0.02), T0)
    planted = ledger.add("oracle", _days(0.5, 0.6), T0, family="hold-a", planted=True)
    third = ledger.add("hold-a", _days(0.02, 0.01), T0 + timedelta(hours=1))
    other = ledger.add("pair", _days(0.01, 0.02), T0)
    assert [t.number for t in (first, planted, third, other)] == [1, 2, 3, 1]
    assert (first.agent, first.parameters, first.choices, first.planted) == ("", {}, {}, False)
    assert planted.family == "hold-a" and planted.strategy == "oracle"
    assert [t.number for t in ledger.trials("hold-a")] == [1, 2, 3]


def test_the_count_and_the_sharpes_leave_out_planted_trials(tmp_path):
    ledger = Ledger(tmp_path)
    ledger.add("s", _days(0.01, 0.03), T0)
    ledger.add("s", _days(0.9, 1.0), T0, planted=True)
    ledger.add("s", _days(0.02, 0.02), T0)  # no Sharpe ratio: the returns don't differ
    ledger.add("s", _days(0.02, 0.06), T0)
    assert ledger.count("s") == 3
    assert ledger.sharpes("s") == [pytest.approx(math.sqrt(2)), pytest.approx(math.sqrt(2))]
    assert ledger.count("never-run") == 0 and ledger.sharpes("never-run") == []


def test_the_matrix_keeps_the_times_that_every_counted_trial_shares(tmp_path):
    ledger = Ledger(tmp_path)
    ledger.add("s", _days(1.0, 2.0, 3.0), T0)
    ledger.add("s", _days(20.0, 30.0, 40.0, start=1), T0)
    ledger.add("s", _days(9.0, 9.0, 9.0, 9.0, 9.0), T0, planted=True)  # not in the matrix
    times, rows = ledger.matrix("s")
    assert times == [(T0 + timedelta(days=d)).isoformat() for d in (1, 2)]
    assert rows == [[2.0, 3.0], [20.0, 30.0]]
    assert ledger.matrix("never-run") == ([], [])


def test_times_are_kept_in_utc(tmp_path):
    tokyo = timezone(timedelta(hours=9))
    when = datetime(2026, 1, 5, 21, tzinfo=tokyo)
    t = Ledger(tmp_path).add("s", [(when.isoformat(), 0.1)], when)
    assert t.at == "2026-01-05T12:00:00+00:00"
    assert Ledger(tmp_path).series("s", 1) == [("2026-01-05T12:00:00+00:00", 0.1)]
    assert t.sharpe is None and t.returns == 1


def test_an_integer_return_is_kept_as_a_number(tmp_path):
    Ledger(tmp_path).add("s", _days(0, 1), T0)
    assert Ledger(tmp_path).series("s", 1) == [
        (T0.isoformat(), 0.0),
        ((T0 + timedelta(days=1)).isoformat(), 1.0),
    ]


@pytest.mark.parametrize(
    ("strategy", "family", "returns", "message"),
    [
        ("../x", None, [], "family '../x' is not a registry id"),
        ("s", "a b", [], "family 'a b' is not a registry id"),
        ("../x", "s", [], "strategy '../x' is not a registry id"),
        ("s", None, [("today", 0.1)], "the time 'today' is not an ISO 8601 time"),
        ("s", None, [(None, 0.1)], "the time None is not an ISO 8601 time"),
        (
            "s",
            None,
            [("2026-01-05T12:00:00", 0.1)],
            "the time '2026-01-05T12:00:00' has no time zone",
        ),
        (
            "s",
            None,
            [(T0.isoformat(), float("nan"))],
            f"the return at {T0.isoformat()} is nan, not a finite number",
        ),
        (
            "s",
            None,
            [(T0.isoformat(), float("inf"))],
            f"the return at {T0.isoformat()} is inf, not",
        ),
        ("s", None, [(T0.isoformat(), "0.1")], f"the return at {T0.isoformat()} is '0.1', not"),
        ("s", None, [(T0.isoformat(), True)], f"the return at {T0.isoformat()} is True, not"),
        (
            "s",
            None,
            [(T0.isoformat(), 0.1), (T0.isoformat(), 0.2)],
            f"the time {T0.isoformat()} doesn't follow",
        ),
        ("s", None, _days(0.1, 0.2)[::-1], "doesn't follow"),
    ],
)
def test_a_bad_trial_is_refused_and_nothing_is_written(
    tmp_path, strategy, family, returns, message
):
    with pytest.raises(TrialError, match=re.escape(message)):
        Ledger(tmp_path).add(strategy, returns, T0, family=family)
    assert not (tmp_path / "trials").exists()


def test_reading_a_bad_family_is_refused(tmp_path):
    for read in (Ledger(tmp_path).trials, Ledger(tmp_path).count, Ledger(tmp_path).matrix):
        with pytest.raises(TrialError, match="^family '../x' is not a registry id$"):
            read("../x")
    with pytest.raises(TrialError, match="^family '../x' is not a registry id$"):
        Ledger(tmp_path).series("../x", 1)


def test_add_all_refuses_a_bad_family_or_strategy_id(tmp_path):
    ledger = Ledger(tmp_path)
    now = datetime(2026, 1, 1, tzinfo=UTC)
    with pytest.raises(TrialError, match="^family '/x' is not a registry id$"):
        ledger.add_all("ok", [{}], now, family="/x")
    with pytest.raises(TrialError, match="^strategy '/y' is not a registry id$"):
        ledger.add_all("/y", [{}], now, family="ok")


def test_a_second_run_of_a_version_replaces_its_trial_in_its_place(tmp_path):
    ledger = Ledger(tmp_path)
    ledger.add("s", _days(0.01, 0.03), T0, version="v1", choices={"start": "2020"})
    ledger.add("s-rev", _days(0.02, 0.05), T0, family="s", version="v1")  # another strategy
    ledger.add("s", _days(0.04, 0.01), T0, version="v2")
    ledger.add("s", _days(0.5, 0.6), T0, version="v1", planted=True)
    assert ledger.trials("s")[0].choices == {"start": "2020", "fingerprint": "v1"}
    again = ledger.add("s", _days(0.02, 0.03, 0.07), T0 + timedelta(days=1), version="v1")
    assert again.number == 1 and again.returns == 3
    assert [t.number for t in ledger.trials("s")] == [1, 2, 3, 4]
    assert ledger.trials("s")[0] == again and ledger.count("s") == 3
    assert ledger.series("s", 1) == _days(0.02, 0.03, 0.07)
    # Every run stays in the file, and the next new version gets a new number.
    assert len((tmp_path / "trials" / "s.jsonl").read_text().splitlines()) == 5
    assert ledger.add("s", _days(0.1, 0.2), T0, version="v3").number == 5
    assert ledger.add("s", _days(0.1, 0.2), T0).number == 6  # with no version, always a new trial


def test_the_number_of_a_version_is_its_newest_counted_trial(tmp_path):
    ledger = Ledger(tmp_path)
    for _ in range(2):  # two rows from before #3954
        ledger.add("s", _days(0.01, 0.03), T0, choices={"fingerprint": "v1"})
    ledger.add("s", _days(0.01, 0.03), T0, choices={"fingerprint": "v1"}, planted=True)
    assert ledger.number("s", "s", "v1") == 2
    assert ledger.number("s", "s", "v2") is None and ledger.number("s", "other", "v1") is None


def test_two_strategies_with_one_number_stay_two_trials(tmp_path):
    ledger = Ledger(tmp_path)
    ledger.add("s", _days(0.01, 0.03), T0)
    rows = tmp_path / "trials" / "s.jsonl"
    rows.write_text(rows.read_text() + rows.read_text().replace('"strategy": "s"',
                                                                '"strategy": "b"'))  # fmt: skip
    assert [t.strategy for t in ledger.trials("s")] == ["s", "b"]


def test_a_trial_can_be_left_out_of_the_rows_and_the_ratios(tmp_path):
    ledger = Ledger(tmp_path)
    ledger.add("s", _days(0.01, 0.03), T0)
    ledger.add("s", _days(0.02, 0.05), T0)
    times = [t for t, _ in _days(0, 0)]
    rows, ratios = ledger.on_times("s", times, 1)
    assert rows == [[0.02, 0.05]] and ratios == [ledger.trials("s")[1].sharpe]
    assert ledger.excess_sharpes("s", {}, 2) == [pytest.approx(math.sqrt(2))]
    assert len(ledger.excess_sharpes("s", {})) == 2
