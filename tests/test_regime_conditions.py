"""A strategy's recorded returns, split by the market's condition (#2345)."""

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


def test_a_day_reads_the_last_row_visible_at_its_start():
    known = [_t("2024-01-02"), _t("2024-01-05"), _t("2024-01-04")]
    labels = [None, 2, 1]
    days = ["2024-01-01", "2024-01-02", "2024-01-04", "2024-01-05", "2024-01-06"]
    got = rc.day_labels([f"{d}T00:00:00+00:00" for d in days], known, labels)
    # Before any row: None. The third row waits for the second, which is visible later.
    assert got == [None, None, None, 1, 1]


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
