"""A net income vintage from a proxy statement is left out of each read (#2695)."""

from datetime import UTC, datetime

import pytest

from open_familyoffice.data.markets.fetchers import fred_known
from open_familyoffice.storage import proxy_facts
from open_familyoffice.store.records import KNOWN
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

NOW = datetime(2026, 12, 11, tzinfo=UTC)


def _bar(end, filed, value):
    return Bar(f"{end}T00:00:00+00:00", {"value": value, KNOWN: fred_known(filed)})


# Schwab's net income: the 10-K's values, the DEF 14A's in thousands, and a later restatement.
SCHWAB = [_bar("2024-12-31", "2025-02-27", 5_942e6), _bar("2024-12-31", "2026-04-06", 5_942e3),
          _bar("2025-12-31", "2026-02-26", 8_852e6), _bar("2025-12-31", "2026-04-06", 8_852e3),
          _bar("2025-12-31", "2026-04-07", 8_850e6)]  # fmt: skip


@pytest.mark.parametrize("symbol", ["316709.net_income", "316709@..2027-01-01.net_income"])
def test_a_read_leaves_out_the_proxy_s_vintages(tmp_path, symbol):
    store, source = Store(tmp_path), Source("sec-xbrl", symbol)
    store.record(source, SCHWAB, NOW)
    assert [line["values"] for line in store.records(source)] == [
        SCHWAB[i].values for i in (0, 2, 4)]  # fmt: skip
    assert len(store.raw_records(source)) == 5  # the file keeps them


@pytest.mark.parametrize("source", [Source("sec-xbrl", "316709.revenue"),
                                    Source("sec-xbrl", "320193.net_income"),
                                    Source("fred", "316709.net_income")])  # fmt: skip
def test_another_series_keeps_every_vintage(tmp_path, source):
    store = Store(tmp_path)
    store.record(source, SCHWAB, NOW)
    assert len(store.records(source)) == 5


def test_each_proxy_is_known_as_the_fetcher_makes_it_known():
    assert all(proxy_facts._known(filed) == fred_known(filed)
               for filed in proxy_facts.PROXIES.values())  # fmt: skip
    schwab = proxy_facts._known(proxy_facts.PROXIES["316709"])
    assert schwab == datetime(2026, 4, 7, tzinfo=UTC).timestamp()
