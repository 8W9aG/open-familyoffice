"""Insider sums kept across a run's reads equal the sums made from the start (#3494)."""

import bisect
import random
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.data.markets.actions import basis
from open_familyoffice.feed import incremental
from open_familyoffice.storage.insider_days import summed
from open_familyoffice.store import Bar
from open_familyoffice.strategies import Data
from open_familyoffice.units import Dataset, Registry, Source, Ticker

T0 = datetime(2024, 1, 1, 21, tzinfo=UTC)
FIELDS = ("buys", "sells")


def _reference(filings, prices, field):
    """The sums from the start, as ``Data.insider`` made them at each read before #3494."""
    closes = [b for b in prices if "Close" in b.values]
    if not filings or not closes:
        return []
    day0, n = closes[0].time[:10], len(filings)
    pos = bisect.bisect_left(filings, day0, key=lambda b: b.time[:10])
    if pos == n:
        return []
    first, bars = filings[pos].time[:10], []
    for bar in closes:
        day = bar.time[:10]
        if day < first:
            continue
        total = 0.0
        while pos < n and filings[pos].time[:10] <= day:
            total += filings[pos].values.get(field, 0.0)
            pos += 1
        bars.append(Bar(bar.time, {"value": total}))
    return bars


def _line(t, values, seen):
    return {"time": t.isoformat(), "values": values, "seen_at": seen.isoformat()}


def _prices(r, days=90, start=5):
    """Daily closes from day ``start``, some bars without a close, some revised later."""
    lines = []
    for d in range(start, days):
        t = T0 + timedelta(days=d)
        values = {"Close": 100.0 + d} if r.random() > 0.1 else {"Volume": 5.0}
        lines.append(_line(t, values, t + timedelta(hours=1)))
    for _ in range(4):  # a revised close, seen later, as a later pull gives
        t = T0 + timedelta(days=r.randrange(start, days))
        lines.append(_line(t, {"Close": 1.0}, t + timedelta(days=r.randrange(1, 9))))
    return lines


def _filings(r, days=90, n=60):
    """Filings at any hour, some before the first close, each seen up to five days late."""
    lines = []
    for _ in range(n):
        t = T0 + timedelta(days=r.randrange(0, days), hours=r.randrange(-20, 4))
        seen = t + timedelta(hours=r.choice([0, 0, 1, 30, 120]))
        lines.append(_line(t, {"buys": float(r.randrange(1, 9)), "sells": 1.0}, seen))
    return lines


def _check(cache, parts, prices, joined, kept):
    """Each field's sums equal the reference, and a kept list only grew at its end."""
    for field in FIELDS:
        got = summed(cache, "A", field, parts, prices)
        assert got == _reference(joined, prices, field)
        old = kept.get(field)
        if old is not None and got is old[0]:
            assert got[: len(old[1])] == old[1]  # the same list: only bars at its end are new
        kept[field] = (got, list(got))


@pytest.mark.parametrize("seed", range(30))
def test_every_read_matches_the_sums_from_the_start(seed):
    r = random.Random(seed)
    prices, filings = _prices(r), _filings(r)
    read, cache, kept = incremental(), {}, {}
    for hours in range(0, 100 * 24, 7):
        t = T0 + timedelta(hours=hours)
        bars, found = read(prices, t, None), read(filings, t, None)
        _check(cache, [found] if found else [], bars, found, kept)


@pytest.mark.parametrize("seed", range(10))
def test_two_windows_match_their_filings_one_after_the_other(seed):
    r = random.Random(seed)
    prices = _prices(r)
    early = [Bar((T0 + timedelta(days=d)).isoformat(), {"buys": 3.0}) for d in (4, 6, 6, 9)]
    later = [b for b in _filings(r) if b["time"] > early[-1].time]
    read, cache, kept = incremental(), {}, {}
    for hours in range(0, 100 * 24, 11):
        t = T0 + timedelta(hours=hours)
        found = read(later, t, None)
        _check(cache, [early, found] if found else [early], read(prices, t, None),
               early + found, kept)  # fmt: skip


def _bar(day, hour=21, **values):
    return Bar((T0 + timedelta(days=day, hours=hour - 21)).isoformat(), values)


def _closes(*days):
    return [_bar(d, Close=1.0) for d in days]


def test_a_filing_that_comes_late_for_a_summed_day_gives_a_new_list():
    prices, filings = _closes(1, 2, 3), [_bar(1, 10, buys=1.0)]
    cache = {}
    first = summed(cache, "A", "buys", [filings], prices)
    assert [b.values["value"] for b in first] == [1.0, 0.0, 0.0]
    filings.append(_bar(2, 23, buys=4.0))  # after the close of day 2, but on its day
    again = summed(cache, "A", "buys", [filings], prices)
    assert again is not first
    assert [b.values["value"] for b in again] == [1.0, 4.0, 0.0]
    prices.append(_bar(4, Close=1.0))
    assert summed(cache, "A", "buys", [filings], prices) is again  # grown in place


def test_a_filing_that_comes_late_before_the_first_close_never_counts():
    prices, filings = _closes(3, 4), [_bar(1, buys=9.0)]
    cache = {}
    assert summed(cache, "A", "buys", [filings], prices) == []  # waits for a later filing
    filings += [_bar(2, 23, buys=8.0), _bar(4, 10, buys=2.0)]
    got = summed(cache, "A", "buys", [filings], prices)
    assert [(b.time[:10], b.values["value"]) for b in got] == [("2024-01-05", 2.0)]
    assert got == _reference(filings, prices, "buys")


def test_a_new_price_list_with_the_same_closes_keeps_the_sums():
    prices, filings = _closes(1, 2, 3), [_bar(1, buys=1.0), _bar(3, buys=2.0)]
    cache = {}
    first = summed(cache, "A", "buys", [filings], prices)
    revised = [*prices[:2], _bar(3, Close=7.0), _bar(4, Close=1.0)]  # a revised close
    assert summed(cache, "A", "buys", [filings], revised) is first
    assert first == _reference(filings, revised, "buys")
    moved = [*revised[:1], _bar(2, Volume=1.0), *revised[2:]]  # a close removed: summed again
    again = summed(cache, "A", "buys", [filings], moved)
    assert again is not first
    assert again == _reference(filings, moved, "buys")


def test_new_filings_lists_sum_from_the_start():
    prices, cache = _closes(1, 2, 3), {}
    one, two = [_bar(1, buys=1.0)], [_bar(2, buys=2.0)]
    first = summed(cache, "A", "buys", [one], prices)
    assert summed(cache, "A", "buys", [list(one)], prices) is not first  # another list
    assert summed(cache, "A", "buys", [one, two], prices) == _reference(one + two, prices, "buys")
    shorter = summed(cache, "A", "buys", [one[:0] + one, two], prices)  # another early window
    assert shorter == _reference(one + two, prices, "buys")
    assert summed(cache, "A", "buys", [], prices) == []
    assert summed(cache, "A", "buys", [one], []) == []


def _registry():
    dataset = Dataset("x", "X", "d", "p", "u", "free", ("daily",), "free", "raw")
    px, ins = Source("yahoo-finance", "A"), Source("sec-insiders", "1")
    return (
        Registry(
            datasets={"yahoo-finance": dataset, "sec-insiders": dataset},
            tickers={"A": Ticker("A", "A", "equities", "NYSE", True, "USD", (px, ins))},
            strategies={},
            portfolios={},
        ),
        px,
        ins,
    )


@pytest.mark.parametrize("seed", range(5))
def test_data_keeps_the_sums_across_reads_of_one_run(seed):
    reg, px, ins = _registry()
    r = random.Random(seed)
    lines = {px: _prices(r), ins: _filings(r)}
    read, cache = incremental(), {}
    for d in range(0, 100, 2):
        t = T0 + timedelta(days=d)
        kept = Data(reg, {s: read(v, t, None) for s, v in lines.items()}, _insider=cache)
        fresh = Data(reg, {s: basis(v, t) for s, v in lines.items()})
        for field in FIELDS:
            assert kept.insider("A", field) == fresh.insider("A", field)
    assert cache  # the reads kept their sums
