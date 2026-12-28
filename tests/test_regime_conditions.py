"""A strategy's recorded returns, split by the market's condition (#2345)."""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import regime_conditions as rc  # noqa: E402
import regime_study_stats as st  # noqa: E402


def _line(time: str, value: float | None) -> dict:
    values = {} if value is None else {"value": value}
    return {"time": f"{time}T00:00:00+00:00", "values": values}


def _t(day: str) -> float:
    return rc._seconds(f"{day}T00:00:00+00:00")


def test_a_row_needs_every_factor_and_is_visible_with_its_last_value():
    vix = [_line("2024-01-01", 12.0), _line("2024-01-02", 13.0), _line("2024-01-02", 99.0),
           _line("2024-01-03", None), _line("2024-01-04", 14.0)]  # fmt: skip
    spread = [_line("2024-01-02", 0.5), _line("2024-01-03", 0.6), _line("2024-01-04", 0.7)]
    released = [
        {_t("2024-01-02"): _t("2024-01-03"), _t("2024-01-04"): _t("2024-01-05")},
        {_t("2024-01-02"): _t("2024-01-04"), _t("2024-01-04"): _t("2024-01-05")},
    ]
    known, rows = rc.factor_rows([vix, spread], released)
    # The first line of a date is its value; a date without both factors has no row.
    assert rows == [[13.0, 0.5], [14.0, 0.7]]
    assert known == [_t("2024-01-04"), _t("2024-01-05")]


def test_a_late_row_starts_a_new_set_of_rows():
    # Row 1 is visible after rows 2 and 3, so it is late. Row 4 is visible after row 1, but
    # no later row comes before it, so it is not late: it is in the last set.
    known = [1.0, 9.0, 3.0, 4.0, 10.0]
    assert rc.row_sets(known) == [(-math.inf, [0, 2, 3]), (9.0, [0, 1, 2, 3, 4])]
    # Two late rows at one time start one set.
    assert rc.row_sets([5.0, 5.0, 1.0]) == [(-math.inf, [2]), (5.0, [0, 1, 2])]
    # In order, there is one set of every row; with none, one empty set.
    assert rc.row_sets([1.0, 2.0, 2.0]) == [(-math.inf, [0, 1, 2])]
    assert rc.row_sets([]) == [(-math.inf, [])]


def test_each_set_is_fitted_from_its_first_row():
    known = [1.0, 9.0, 3.0, 4.0]
    rows = [[10.0], [11.0], [12.0], [13.0]]
    # The fit labels each row with the sum of the rows up to it, as a filter would.
    fit = lambda kept: [sum(r[0] for r in kept[: i + 1]) for i in range(len(kept))]  # noqa: E731
    first, second = rc.readings(known, rows, fit)
    assert first[0] == -math.inf and first[1].tolist() == [1.0, 3.0, 4.0]
    assert first[2] == [10.0, 22.0, 35.0]
    assert second[0] == 9.0 and second[1].tolist() == [1.0, 9.0, 9.0, 9.0]
    assert second[2] == [10.0, 21.0, 33.0, 46.0]
    sets = [first, second]
    # Before any row; then rows 0, 2 and 3 as each is visible; from 9, the refit's last row.
    assert [rc.read_at(sets, t) for t in (0.5, 1.0, 3.5, 8.0, 9.0, 20.0)] == [
        None, 10.0, 22.0, 35.0, 46.0, 46.0]  # fmt: skip


def test_a_day_reads_the_last_row_that_the_rule_reads_at_its_start():
    known = [_t("2024-01-02"), _t("2024-01-05"), _t("2024-01-04")]
    sets = rc.readings(known, [[1.0], [2.0], [3.0]], lambda kept: [int(r[0]) for r in kept])
    days = ["2024-01-01", "2024-01-02", "2024-01-04", "2024-01-05", "2024-01-06"]
    got = rc.day_labels([f"{d}T00:00:00+00:00" for d in days], sets)
    # Before any row: None. The third row is read before the second, which is late (#2679).
    assert got == [None, 1, 3, 3, 3]


def test_the_split_gives_each_condition_and_the_days_with_none():
    series = [["2024-01-01T00:00:00+00:00", 0.003, 0.001],
              ["2024-01-02T00:00:00+00:00", 0.001, 0.001],
              ["2024-01-03T00:00:00+00:00", -0.001, 0.001],
              ["2024-01-04T00:00:00+00:00", 0.005, 0.001],
              ["2024-01-05T00:00:00+00:00", 0.002, 0.001]]  # fmt: skip
    out = rc.split(series, [0, 0, 2, 2, None], k=3)
    assert [r["condition"] for r in out] == [0, 1, 2, None]
    zero, one, two, none = out
    assert (zero["periods"], zero["held"]) == (2, 1)
    assert zero["mean excess"] == pytest.approx(0.001)
    assert zero["share"] == pytest.approx(0.002 / 0.005)
    rate = st.per_year([p[0] for p in series])
    assert zero["sharpe"] == pytest.approx(st.sharpe([0.003, 0.001], [0.001, 0.001], rate))
    assert one == {"condition": 1, "periods": 0, "held": 0, "mean excess": None,
                   "sharpe": None, "share": None}  # fmt: skip
    assert (two["periods"], two["held"]) == (2, 2)
    assert two["mean excess"] == pytest.approx(0.001)
    assert none["share"] == pytest.approx(0.001 / 0.005)
    # Without a day that has no condition there is no last row; no excess gives no share.
    flat = [[p[0], 0.001, 0.001] for p in series]
    out = rc.split(flat, [0] * 5, k=2)
    assert len(out) == 2 and out[0]["share"] is None and out[0]["held"] == 0


def test_shared_refits_refit_the_same_rows_once_with_the_same_probabilities(monkeypatch):
    calls = []
    real = rc.conditions.fit

    def fit(rows, k, memory, start=None):
        calls.append((len(rows), k, memory, start is None))
        return real(rows, k, memory, start)

    monkeypatch.setattr(rc.conditions, "fit", fit)
    rows = [[math.sin(i) * (1 + i % 7), math.cos(3 * i)] for i in range(40)]
    read = lambda rs, memory=True, k=2: rc.conditions.probabilities(rs, memory, k, 20, 10)  # noqa: E731
    alone = read(rows)
    assert calls == [(20, 2, True, True), (30, 2, True, False)]
    with rc.shared_refits():
        assert str(read(rows)) == str(alone) and len(calls) == 4
        assert str(read([list(r) for r in rows])) == str(alone) and len(calls) == 4
        # Another setting, or other rows, is another refit. The first refit's rows are the same.
        read(rows, memory=False)
        read(rows, k=3)
        assert len(calls) == 8
        read([*rows[:25], [9.0, 9.0], *rows[26:]])
        assert len(calls) == 9
    read(rows)
    assert len(calls) == 11  # outside the context, each run refits again


def test_shared_refits_give_the_real_refit_back_after_an_error():
    real = rc.conditions.Expanding._refit
    with pytest.raises(RuntimeError), rc.shared_refits():
        raise RuntimeError
    assert rc.conditions.Expanding._refit is real
