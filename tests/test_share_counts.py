"""A share count in thousands or millions, or a placeholder, is left out (#2532)."""

from datetime import UTC, datetime

import pytest

from open_familyoffice.data.filings import xbrl
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

NOW = datetime(2026, 12, 10, tzinfo=UTC)


def millions(bars):
    """Bars with each value in millions, so a share count is not below ``xbrl.MIN_SHARES``.

    A test that stores a share count of 10 or 100 reads it back as a million times that.
    A per-share value, such as book value per share, is the same when every value scales.
    """
    return [Bar(b.time, {**b.values, "value": b.values["value"] * 1e6}) for b in bars]


def _bar(day, value):
    return Bar(f"{day}T00:00:00+00:00", {"value": value})


def _fact(end, filed, val, start=None):
    fact = {"end": end, "filed": filed, "val": val, "accn": "x", "form": "10-K"}
    return fact | ({"start": start} if start else {})


# McDonald's diluted shares: a true count for 2023, and a count in millions for 2024.
# The cover page has a placeholder of 100, and then a count of exactly one million.
SMALL = {"facts": {
    "dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": [
        _fact("2023-01-31", "2023-02-20", 100.0), _fact("2024-01-31", "2024-02-20", 1e6)]}}},
    "us-gaap": {"WeightedAverageNumberOfDilutedSharesOutstanding": {"units": {"shares": [
        _fact("2023-12-31", "2024-02-20", 731_400_000.0, "2023-01-01"),
        _fact("2024-12-31", "2025-02-20", 721.9, "2024-01-01")]}}},
}}  # fmt: skip


def test_the_fetcher_leaves_out_a_count_below_one_million():
    assert xbrl.facts(SMALL, "shares_outstanding") == [("2024-01-31", "2024-02-20", 1e6)]
    assert xbrl.facts(SMALL, "shares_diluted") == [("2023-12-31", "2024-02-20", 731_400_000.0)]


@pytest.mark.parametrize("symbol", ["63908.shares_diluted",
                                    "34088@..2026-06-30.shares_outstanding"])  # fmt: skip
def test_a_read_leaves_out_a_stored_count_below_one_million(tmp_path, symbol):
    store, source = Store(tmp_path), Source("sec-xbrl", symbol)
    bars = [_bar("2023-12-31", 731_400_000.0), _bar("2024-12-31", 721.9),
            _bar("2025-12-31", 1e6)]  # fmt: skip
    store.record(source, bars, NOW)
    assert store.bars(source) == [bars[0], bars[2]]
    assert len(store.raw_records(source)) == 3  # the file keeps it


@pytest.mark.parametrize("source", [Source("sec-xbrl", "63908.eps_diluted"),
                                    Source("fred", "63908.shares_diluted")])  # fmt: skip
def test_another_series_keeps_a_small_value(tmp_path, source):
    store, bar = Store(tmp_path), _bar("2024-12-31", 721.9)
    store.record(source, [bar], NOW)
    assert store.bars(source) == [bar]


@pytest.mark.parametrize(
    ("issuer", "expected"),
    [("1067983:A", [100_000, 510_000, 1e6]), ("1067983:B", [1e6]), ("123:A", [1e6])],
)
def test_only_berkshire_a_cover_counts_have_a_lower_floor(monkeypatch, tmp_path, issuer, expected):
    from open_familyoffice.data.markets import fetchers

    counts = [510, 99_999, 100_000, 510_000, 1e6]
    rows = [_fact(f"2024-01-0{i}", "2024-02-20", n) for i, n in enumerate(counts, 1)]
    doc = {"facts": {"dei": {"EntityCommonStockSharesOutstanding": {"units": {"shares": rows}}}}}
    monkeypatch.setattr(fetchers.xbrl_class, "cached_document", lambda *args: doc)
    symbol = f"{issuer}.shares_outstanding"
    bars = fetchers.sec_xbrl(symbol, "daily", None)
    assert [bar.values["value"] for bar in bars] == expected

    store = Store(tmp_path)
    for window in ("", "@2024-01-01.."):
        source = Source("sec-xbrl", f"{issuer}{window}.shares_outstanding")
        store.record(source, [_bar(row["end"], row["val"]) for row in rows], NOW)
        assert [bar.values["value"] for bar in store.bars(source)] == expected
    assert xbrl.share_floor(issuer, "shares_diluted") == 1e6
