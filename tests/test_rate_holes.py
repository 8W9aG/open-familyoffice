"""A value in a hole of ALFRED's record of an interbank rate gets its usual release (#2764)."""

# Reads data: units

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.costs import cash
from open_familyoffice.storage import rate_holes
from open_familyoffice.store import vintages
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source, load

EURO = Source("fred", "IR3TIB01EZM156N")
NOW = datetime(2026, 12, 9, 0, 7, tzinfo=UTC)
LAG = timedelta(days=40)


def _month(i):
    """The first day of the month ``i`` months after January 2013."""
    return datetime(2013 + i // 12, i % 12 + 1, 1, tzinfo=UTC)


def _bar(i, known, value=None):
    """Month ``i``'s bar, whose value is ``i`` unless it is given."""
    values = {"value": float(i) if value is None else value, KNOWN: known.timestamp()}
    return Bar(_month(i).isoformat(), values)


def _bars(hole):
    """Months 0 to 5 in the first vintage, 6 to 11 on time, ``hole`` months at once, 5 on time."""
    end = 12 + hole
    late = _month(end - 1) + timedelta(days=50)
    return [*(_bar(i, _month(6)) for i in range(6)),
            *(_bar(i, _month(i) + LAG) for i in range(6, 12)),
            *(_bar(i, late) for i in range(12, end)),
            *(_bar(i, _month(i) + LAG) for i in range(end, end + 5))]  # fmt: skip


def _store(tmp_path, bars, source=EURO):
    store = Store(tmp_path)
    store.record(source, bars, NOW)
    return store


def _known(lines):
    return [line["values"][KNOWN] for line in lines]


def test_each_value_in_a_hole_is_known_after_the_usual_lag(tmp_path):
    hole = rate_holes.MOST + 1
    store = _store(tmp_path, _bars(hole))
    got, raw = _known(store.records(EURO)), _known(store.raw_records(EURO))
    months = range(12, 12 + hole)
    assert [got[i] for i in months] == [(_month(i) + LAG).timestamp() for i in months]
    # The first vintage's months and the ones on time don't move, and nor does the file.
    others = [i for i in range(len(raw)) if i not in months]
    assert [got[i] for i in others] == [raw[i] for i in others]
    assert raw[12] == (_month(11 + hole) + timedelta(days=50)).timestamp()


def test_a_late_post_of_a_few_months_was_a_real_delay_and_stays(tmp_path):
    store = _store(tmp_path, _bars(rate_holes.MOST))
    assert store.records(EURO) == store.raw_records(EURO)


def test_a_value_is_never_known_later_than_its_vintage(tmp_path):
    bars = _bars(4)
    early = _month(15) + timedelta(days=10)  # the hole's last month comes sooner than usual
    bars[12:16] = [_bar(i, early) for i in range(12, 16)]
    got = _known(_store(tmp_path, bars).records(EURO))
    assert got[12] == (_month(12) + LAG).timestamp()
    assert got[15] == early.timestamp()


def test_the_usual_lag_is_the_median_outside_the_holes_and_the_first_vintage(tmp_path):
    bars = _bars(30)  # more months in the hole than outside it
    bars[6] = _bar(6, _month(6) + timedelta(days=300))  # one late post doesn't move the median
    got = _known(_store(tmp_path, bars).records(EURO))
    assert got[12] == (_month(12) + LAG).timestamp()


def test_a_revision_keeps_its_own_vintage(tmp_path):
    bars, hole = _bars(4), _month(15) + timedelta(days=50)
    later = hole + timedelta(days=90)
    # Month 13's revision, and month 8's revision in the vintage that ends the hole.
    store = _store(tmp_path, bars)
    store.record(EURO, [_bar(13, later, 99.0), _bar(8, hole, 98.0)], NOW)
    lines = store.records(EURO)
    known = {line["values"]["value"]: line["values"][KNOWN] for line in lines}
    assert known[99.0] == later.timestamp() and known[98.0] == hole.timestamp()
    assert known[13.0] == (_month(13) + LAG).timestamp()


def test_two_holes_are_each_filled(tmp_path):
    bars = _bars(4)
    late = _month(24) + timedelta(days=50)
    bars += [_bar(i, late) for i in range(21, 25)]
    got = _known(_store(tmp_path, bars).records(EURO))
    for i in (12, 21, 24):
        assert got[i] == (_month(i) + LAG).timestamp()


def test_a_month_from_before_the_first_vintage_is_left_to_the_estimate(tmp_path):
    # As the UK's months from 1957 on, which a later vintage was the first to hold.
    later = _month(40)
    old = [_bar(i, later) for i in range(-24, 0)]
    store = _store(tmp_path, [*old, *_bars(4)])
    lines = store.records(EURO)
    assert _known(lines[:24]) == [later.timestamp()] * 24
    assert lines[24 + 12]["values"][KNOWN] == (_month(12) + LAG).timestamp()
    # So the series still starts at its first vintage, and each old month gets the usual lag.
    dated = vintages.estimate(lines)
    assert _known(dated[:24]) == [(_month(i) + LAG).timestamp() for i in range(-24, 0)]


def test_a_month_dated_at_the_first_vintage_counts_in_a_hole(tmp_path):
    late = _month(9) + timedelta(days=50)
    bars = [*(_bar(i, _month(6)) for i in range(6)), *(_bar(i, late) for i in range(6, 10)),
            *(_bar(i, _month(i) + LAG) for i in range(10, 15))]  # fmt: skip
    got = _known(_store(tmp_path, bars).records(EURO))
    assert got[6:10] == [(_month(i) + LAG).timestamp() for i in range(6, 10)]


@pytest.mark.parametrize("source", [Source("fred", "PAYEMS"), Source("other", EURO.symbol)])
def test_another_series_keeps_its_times(tmp_path, source):
    # A statistic can really come out late, and nobody knew it before then.
    store = _store(tmp_path, _bars(12), source)
    assert store.records(source) == store.raw_records(source)


def test_a_series_with_no_usual_lag_or_no_vintage_keeps_its_times(tmp_path):
    first, late = _month(6), _month(20)
    only = [*(_bar(i, first) for i in range(6)), *(_bar(i, late) for i in range(6, 12))]
    store = _store(tmp_path / "hole", only)
    assert store.records(EURO) == store.raw_records(EURO)
    seen = _store(tmp_path / "seen", [Bar(_month(1).isoformat(), {"value": 1.0})])
    assert seen.records(EURO) == seen.raw_records(EURO)
    assert rate_holes.corrected(EURO, []) == []


def test_a_line_with_no_vintage_stays_beside_a_hole(tmp_path):
    store = _store(tmp_path, _bars(4))
    store.record(EURO, [Bar(_month(13).isoformat(), {"value": 50.0})], NOW)
    lines = store.records(EURO)
    assert lines[-1]["values"] == {"value": 50.0}
    assert lines[13]["values"][KNOWN] == (_month(13) + LAG).timestamp()


def test_the_carry_reads_no_stale_rate_in_a_hole(tmp_path):
    store = _store(tmp_path, _bars(30))
    times = [_month(i) + timedelta(days=15) for i in range(12, 45)]
    rates = cash.known_rates(store.records(EURO), times)
    # At the middle of each month, the newest known value is the last month's.
    assert list(rates.values()) == [float(i - 1) for i in range(12, 44)]
    stale = cash.known_rates(store.raw_records(EURO), times)
    assert stale[times[25]] == 11.0


def test_each_interbank_rate_of_the_registry_is_corrected():
    found = [t for t in load().tickers if t.startswith(rate_holes.PREFIX)]
    assert EURO.symbol in found and len(found) >= 10
