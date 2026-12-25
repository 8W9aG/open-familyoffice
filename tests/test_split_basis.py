"""A filed per-share value on the share basis of the closes that a rule reads (#2311).

Yahoo divides a back-filled close by every split up to its pull. A filed EPS has only the
splits before its filing. So at a time before a later split, a price over a filed EPS read the
split early. These tests rebuild the issue's NVDA case and its parts.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import tick_reads
from open_familyoffice.rules import expr
from open_familyoffice.storage.split_basis import Carried, carried
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.strategies import Data
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

PRICES, XBRL = Source("yahoo-finance", "NVDA"), Source("sec-xbrl", "1045810")
DAY = timedelta(days=1)


def _t(day: str) -> datetime:
    return datetime.fromisoformat(f"{day}T04:00:00+00:00")


def _line(day: str, seen: str, close: float, split: float = 0.0) -> dict:
    values = {"Close": close, **({"Stock Splits": split} if split else {})}
    return {"time": _t(day).isoformat(), "seen_at": _t(seen).isoformat(), "values": values}


def _filed(end: str, filed: str, value: float) -> Bar:
    """A sec-xbrl bar at its period end, known the day after its filing (fetchers.sec_xbrl)."""
    known = datetime.fromisoformat(f"{filed}T00:00:00+00:00") + DAY
    return Bar(f"{end}T00:00:00+00:00", {"value": value, KNOWN: known.timestamp()})


# NVDA as one pull on 2024-07-01 gave it: every close on the basis after both splits.
BACKFILLED = [
    _line("2021-04-05", "2024-07-01", 13.81),
    _line("2021-07-20", "2024-07-01", 18.7, split=4.0),
    _line("2024-06-10", "2024-07-01", 121.79, split=10.0),
    _line("2024-06-28", "2024-07-01", 123.54),
]
SPLITS = ((_t("2021-07-20"), 4.0), (_t("2024-06-10"), 10.0))


def test_a_backfilled_close_carries_the_splits_up_to_its_pull():
    index = Carried(BACKFILLED, DAY)
    # On 2021-04-06 only the 2021-04-05 bar is public, and it was seen on 2024-07-01.
    assert index.at(_t("2021-04-06")) == SPLITS
    assert index.at(_t("2024-06-29")) == SPLITS
    # Before any bar is public, none.
    assert index.at(_t("2021-04-05")) == ()


def test_a_live_close_carries_only_the_splits_seen_by_then():
    live = [
        _line("2021-04-05", "2021-04-05", 551.0),
        _line("2021-07-20", "2021-07-20", 187.0, split=4.0),
        _line("2024-06-10", "2024-06-10", 121.79, split=10.0),
    ]
    index = Carried(live, None)
    assert index.at(_t("2021-04-06")) == ()
    assert index.at(_t("2021-07-21")) == SPLITS[:1]
    assert index.at(_t("2024-06-11")) == SPLITS


def test_the_last_bar_known_by_then_sets_the_basis():
    # The newest bar is not public yet at t (its back-fill delay), so the one before it counts.
    lines = [
        _line("2021-04-05", "2021-04-05", 551.0),
        _line("2021-04-06", "2024-07-01", 13.9),
        _line("2021-07-20", "2024-07-01", 18.7, split=4.0),
    ]
    index = Carried(lines, timedelta(days=5))
    assert index.at(_t("2021-04-07")) == ()
    # A later line of a bar wins: the 2021-04-05 bar seen again in the 2024 pull.
    again = Carried([*lines, _line("2021-04-05", "2024-07-01", 13.8)], timedelta(days=5))
    assert again.at(_t("2024-07-02")) == SPLITS[:1]
    # A series with no lines has none.
    assert Carried([], DAY).at(_t("2024-07-02")) == ()


def test_carried_indexes_each_series_once():
    reader = carried({PRICES: BACKFILLED}, {"yahoo-finance": DAY})
    assert reader(_t("2021-04-06"))(PRICES) == SPLITS
    assert reader(_t("2021-04-06"))(Source("yahoo-finance", "AMD")) == ()
    assert reader(_t("2024-06-29"))(PRICES) == SPLITS


def _registry() -> Registry:
    datasets = {name: Dataset(name, name, "d", "p", "u", "free", ("daily",), "free", "raw")
                for name in ("yahoo-finance", "sec-xbrl")}  # fmt: skip
    nvda = Ticker("NVDA", "Nvidia", "equities", "NASDAQ", True, "USD", (PRICES, XBRL))
    return Registry(datasets, {"NVDA": nvda}, {}, {})


def _data(field: str, bars: list[Bar], splits) -> Data:
    series = {PRICES: [], Source("sec-xbrl", f"1045810.{field}"): bars}
    return Data(_registry(), series, now=_t("2021-04-06"), splits=splits)


EPS = [_filed("2020-01-26", "2020-02-20", 1.67), _filed("2021-01-31", "2021-02-26", 1.73)]


def test_filed_puts_a_per_share_value_on_the_closes_basis():
    found = _data("eps_diluted", EPS, lambda src: SPLITS if src == PRICES else ()).filed(
        "NVDA", "eps_diluted"
    )
    assert [b.values["value"] for b in found] == pytest.approx([1.67 / 40, 1.73 / 40])
    assert [b.values[KNOWN] for b in found] == [b.values[KNOWN] for b in EPS]


def test_filed_multiplies_a_share_count_and_skips_a_split_before_the_filing():
    shares = [_filed("2021-01-31", "2021-02-26", 620e6), _filed("2021-08-01", "2021-08-20", 2.5e9)]
    found = _data("shares_outstanding", shares, lambda src: SPLITS).filed(
        "NVDA", "shares_outstanding"
    )
    # The second was filed after the 4-for-1 split, so only the 10-for-1 one applies.
    assert [b.values["value"] for b in found] == pytest.approx([620e6 * 40, 2.5e9 * 10])


def test_filed_leaves_other_fields_and_reads_with_no_splits_alone():
    revenue = [_filed("2021-01-31", "2021-02-26", 16.7e9)]
    assert _data("revenue", revenue, lambda src: SPLITS).filed("NVDA", "revenue") == revenue
    assert _data("eps_diluted", EPS, None).filed("NVDA", "eps_diluted") == EPS
    assert _data("eps_diluted", EPS, lambda src: ()).filed("NVDA", "eps_diluted") == EPS
    assert _data("eps_diluted", [], lambda src: SPLITS).filed("NVDA", "eps_diluted") == []
    # A filing after every split is already on the closes' basis: the same bar comes back.
    late = [_filed("2024-07-28", "2024-08-28", 0.25)]
    assert _data("eps_diluted", late, lambda src: SPLITS).filed("NVDA", "eps_diluted") == late


def test_filed_counts_a_bar_with_no_known_time_as_filed_at_its_own_time():
    bare = [Bar("2021-01-31T00:00:00+00:00", {"value": 1.73})]
    found = _data("eps_diluted", bare, lambda src: SPLITS).filed("NVDA", "eps_diluted")
    assert found[0].values["value"] == pytest.approx(1.73 / 40)


def test_data_at_reads_the_issues_nvda_pe_without_the_later_splits(tmp_path):
    """The issue's table: NVDA's P/E on 2021-04-05 read 2.3, and was about 40 times that."""
    store = Store(tmp_path / "store")
    pull = datetime(2024, 7, 1, 22, tzinfo=UTC)
    store.record(PRICES, [Bar(line["time"], line["values"]) for line in BACKFILLED], pull)
    eps = Source("sec-xbrl", "1045810.eps_diluted")
    store.record(eps, EPS, pull)
    rule = expr.compile_rule({"score": "ratio(price, filed(eps_diluted))",
                              "sizing": {"weights": "equal", "side": "long"}})  # fmt: skip
    s = Strategy("pe", "PE", "d", "prelive", "daily", ("NVDA",), (), {}, rule=rule)
    registry = _registry()
    registry.strategies["pe"] = s
    data = tick_reads.data_at(registry, store, s, _t("2021-04-06") + timedelta(hours=1))
    close = data.ticker("NVDA")[-1].values["Close"]
    latest = data.filed("NVDA", "eps_diluted")[-1].values["value"]
    assert close == pytest.approx(13.81)
    # The close and the EPS are both on the basis after the 40-for-1: the ratio is the true one.
    assert close / latest == pytest.approx(13.81 * 40 / 1.73)


def test_a_bar_after_the_read_known_early_gives_no_basis():
    # Its line is public before t, through its known time, but its bar comes after t.
    line = _line("2021-04-09", "2024-07-01", 13.9, split=4.0)
    line["values"][KNOWN] = _t("2021-04-01").timestamp()
    assert Carried([line], None).at(_t("2021-04-05")) == ()


def test_filed_reads_the_splits_of_the_hourly_series_that_the_run_read():
    hourly = Source("av-hourly", "NVDA")
    registry = _registry()
    registry.tickers["NVDA"] = replace(registry.tickers["NVDA"], hourly=hourly)
    series = {PRICES: [], hourly: [], Source("sec-xbrl", "1045810.eps_diluted"): EPS}
    data = Data(registry, series, now=_t("2021-04-06"),
                splits=lambda src: SPLITS if src == hourly else ())  # fmt: skip
    assert data.filed("NVDA", "eps_diluted")[0].values["value"] == pytest.approx(1.67 / 40)
