"""Splits and dividends applied at read time, from what was known then (#272)."""

from datetime import datetime

import pytest

from open_familyoffice.data.markets.actions import (
    Adjusted,
    basis,
    consistent,
    known_at,
    suspect_splits,
    total_returns,
)


def _t(day, hour=22):
    return datetime.fromisoformat(f"{day}T{hour:02d}:00:00+00:00")


def _line(day, seen, **values):
    """A stored line: the bar at 04:00 UTC on ``day``, seen at 22:00 on ``seen``."""
    fields = {"Close": "Close", "split": "Stock Splits", "dividend": "Dividends"}
    return {"time": _t(day, 4).isoformat(), "seen_at": _t(seen).isoformat(),
            "values": {fields[k]: v for k, v in values.items()}}  # fmt: skip


def _closes(lines, t):
    return [None if a.close is None else round(a.close, 4) for a in consistent(lines, t)]


# The issue's three splits, with the closes that traded (seen before) and Yahoo's after.
SPLITS = [
    ("AAPL", "2020-08-28", 499.23, "2020-08-31", 129.04, 4.0, 124.8075),
    ("NVDA", "2024-06-07", 1208.88, "2024-06-10", 121.79, 10.0, 120.888),
    ("TSLA", "2022-08-24", 891.29, "2022-08-25", 296.07, 3.0, 297.0967),
]


@pytest.mark.parametrize(("symbol", "before", "raw", "ex", "close", "ratio", "adjusted"), SPLITS)
def test_a_split_seen_after_the_old_closes_is_applied_to_them(
    symbol, before, raw, ex, close, ratio, adjusted
):
    lines = [_line(before, before, Close=raw), _line(ex, ex, Close=close, split=ratio)]
    assert _closes(lines, _t(ex, 23)) == [adjusted, close]
    assert suspect_splits(lines, _t(ex, 23)) == []
    # Before the split is seen, the old close stands.
    assert _closes(lines, _t(before, 23)) == [raw]


def test_a_split_inside_the_overlap_revises_some_bars_and_not_others():
    """A 2-for-1 split on the 10th. A pull on the 12th revises the 8th and 9th, not the 5th."""
    lines = [
        _line("2024-01-05", "2024-01-05", Close=100.0),
        _line("2024-01-08", "2024-01-08", Close=102.0),
        _line("2024-01-09", "2024-01-09", Close=104.0),
        _line("2024-01-08", "2024-01-12", Close=51.0),  # revised by Yahoo after the split
        _line("2024-01-09", "2024-01-12", Close=52.0),
        _line("2024-01-10", "2024-01-12", Close=53.0, split=2.0),
    ]
    t = _t("2024-01-13")
    assert _closes(lines, t) == [50.0, 51.0, 52.0, 53.0]
    assert [round(r, 6) for _, r in total_returns(lines, t)] == [0.02, round(52 / 51 - 1, 6),
                                                                 round(53 / 52 - 1, 6)]  # fmt: skip
    # Read on the 11th, before any of it was seen: the old basis throughout.
    assert _closes(lines, _t("2024-01-11")) == [100.0, 102.0, 104.0]


def test_a_reverse_split_multiplies_the_old_closes():
    lines = [_line("2024-03-01", "2024-03-01", Close=0.5),
             _line("2024-03-04", "2024-03-04", Close=5.2, split=0.1)]  # fmt: skip
    assert _closes(lines, _t("2024-03-05")) == [5.0, 5.2]


def test_a_dividend_counts_on_its_ex_date_in_the_total_return():
    lines = [_line("2020-08-06", "2020-08-06", Close=455.61),
             _line("2020-08-07", "2020-08-07", Close=444.45, dividend=0.82)]  # fmt: skip
    ((time, r),) = total_returns(lines, _t("2020-08-08"))
    assert time == _t("2020-08-07", 4) and r == pytest.approx((444.45 + 0.82) / 455.61 - 1)


def test_a_dividend_before_a_split_is_put_on_the_new_basis():
    lines = [
        _line("2020-08-07", "2020-08-07", Close=444.45, dividend=0.82),
        _line("2020-08-31", "2020-08-31", Close=129.04, split=4.0),
    ]
    first = consistent(lines, _t("2020-09-01"))[0]
    assert first == Adjusted(_t("2020-08-07", 4), pytest.approx(111.1125), pytest.approx(0.205))


def test_a_series_with_no_events_is_unchanged():
    lines = [_line("2024-01-02", "2024-01-02", Close=10.0), _line("2024-01-03", "2024-01-03")]
    assert consistent(lines, _t("2024-01-04")) == [
        Adjusted(_t("2024-01-02", 4), 10.0, 0.0),
        Adjusted(_t("2024-01-03", 4), None, 0.0),
    ]
    assert total_returns(lines, _t("2024-01-04")) == []


def test_a_bar_with_no_close_is_skipped_in_the_returns():
    lines = [_line("2024-01-02", "2024-01-02", Close=10.0), _line("2024-01-03", "2024-01-03"),
             _line("2024-01-04", "2024-01-04", Close=0.0),
             _line("2024-01-05", "2024-01-05", Close=11.0)]  # fmt: skip
    assert total_returns(lines, _t("2024-01-06")) == [(_t("2024-01-05", 4), pytest.approx(0.1))]


def test_known_at_takes_the_last_line_seen_by_then_and_no_later_bar():
    lines = [_line("2024-01-02", "2024-01-02", Close=10.0),
             _line("2024-01-02", "2024-01-04", Close=10.5),
             _line("2024-01-05", "2024-01-05", Close=11.0)]  # fmt: skip
    assert [b.values["Close"] for b in known_at(lines, _t("2024-01-03"))] == [10.0]
    assert [b.values["Close"] for b in known_at(lines, _t("2024-01-04"))] == [10.5]
    at_seen = known_at(lines, _t("2024-01-04"))[0]
    assert at_seen.seen_at == _t("2024-01-04") and at_seen.time == _t("2024-01-02", 4)
    # A bar whose own time is after the read is left out, even if seen earlier.
    early = [{"time": _t("2024-02-01").isoformat(), "seen_at": _t("2024-01-01").isoformat(),
              "values": {"Close": 1.0}}]  # fmt: skip
    assert known_at(early, _t("2024-01-15")) == []
    assert len(known_at(lines, _t("2024-01-02"))) == 1  # seen exactly at t counts
    at_time = [{"time": _t("2024-01-03").isoformat(), "seen_at": _t("2024-01-03").isoformat(),
                "values": {"Close": 1.0}}]  # fmt: skip
    assert len(known_at(at_time, _t("2024-01-03"))) == 1  # a bar at exactly t counts


@pytest.mark.parametrize(("ratio", "flagged"), [
    (0.5, True), (0.25, True), (1 / 3, True), (0.2, True), (0.1, True), (2.0, True),
    (10.0, True), (0.5 * 1.015, True), (0.5 * 1.017, False), (0.6, False), (1.01, False),
])  # fmt: skip
def test_the_guard_flags_a_move_near_a_split_ratio_with_no_event(ratio, flagged):
    lines = [_line("2024-01-02", "2024-01-02", Close=100.0),
             _line("2024-01-03", "2024-01-03", Close=100.0 * ratio)]  # fmt: skip
    expected = [_t("2024-01-03", 4)] if flagged else []
    assert suspect_splits(lines, _t("2024-01-04")) == expected


def test_the_guard_counts_a_move_exactly_at_its_tolerance():
    # 130/64 = 2 + 2/64, exactly 1/64 of 2 above it. 131/64 is just past it.
    for after, flagged in ((130.0, True), (131.0, False)):
        lines = [_line("2024-01-02", "2024-01-02", Close=64.0),
                 _line("2024-01-03", "2024-01-03", Close=after)]  # fmt: skip
        assert bool(suspect_splits(lines, _t("2024-01-04"))) is flagged


def test_the_guard_skips_a_zero_close():
    lines = [_line("2024-01-02", "2024-01-02", Close=0.0),
             _line("2024-01-03", "2024-01-03", Close=0.5)]  # fmt: skip
    assert suspect_splits(lines, _t("2024-01-04")) == []


def test_penny_prices_work_like_any_other():
    lines = [_line("2024-01-02", "2024-01-02", Close=0.5),
             _line("2024-01-03", "2024-01-03", Close=0.25)]  # fmt: skip
    assert total_returns(lines, _t("2024-01-04")) == [(_t("2024-01-03", 4), -0.5)]
    assert suspect_splits(lines, _t("2024-01-04")) == [_t("2024-01-03", 4)]


def test_a_value_seen_at_the_moment_of_the_split_is_already_adjusted():
    split = _line("2024-01-10", "2024-01-10", Close=50.0, split=2.0)
    same = {"time": _t("2024-01-09", 4).isoformat(), "seen_at": split["time"],
            "values": {"Close": 49.0}}  # fmt: skip
    assert _closes([same, split], _t("2024-01-11")) == [49.0, 50.0]


def test_the_guard_skips_bars_with_no_close():
    lines = [_line("2024-01-02", "2024-01-02", Close=100.0), _line("2024-01-03", "2024-01-03"),
             _line("2024-01-04", "2024-01-04", Close=50.0)]  # fmt: skip
    assert suspect_splits(lines, _t("2024-01-05")) == [_t("2024-01-04", 4)]


def test_basis_puts_every_per_share_field_and_the_volume_on_the_new_basis():
    lines = [
        _line("2020-08-28", "2020-08-28", Close=499.23),
        _line("2020-08-31", "2020-08-31", Close=129.04, split=4.0),
    ]
    lines[0]["values"].update({"High": 500.0, "Volume": 100.0, "Dividends": 0.82})
    first, second = basis(lines, _t("2020-09-01"))
    assert first.values == pytest.approx(
        {"Close": 124.8075, "High": 125.0, "Volume": 400.0, "Dividends": 0.205}
    )
    assert first.time == _t("2020-08-28", 4).isoformat()
    assert second.values == {"Close": 129.04, "Stock Splits": 4.0}  # already on the new basis


def test_the_guard_reads_a_back_filled_series_through_its_delay():
    from datetime import timedelta

    lines = [_line("2024-01-02", "2024-03-01", Close=100.0),
             _line("2024-01-03", "2024-03-01", Close=50.0)]  # fmt: skip
    t = _t("2024-01-10")
    assert suspect_splits(lines, t) == []  # unseen until March, with no delay
    assert suspect_splits(lines, t, timedelta(days=1)) == [_t("2024-01-03", 4)]
