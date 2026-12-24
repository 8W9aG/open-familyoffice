"""Each S&P 100 member's CIKs file XBRL for the whole time it was a member (#2531)."""

import importlib
import sys
from datetime import UTC, date, datetime
from pathlib import Path

from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Registry, Source, Ticker

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
coverage = importlib.import_module("check_cik_coverage")
TODAY = date(2026, 12, 10)


def _ticker(name, *ciks, index=True):
    sources = (Source("prices", name), *(Source("sec-xbrl", c) for c in ciks))
    return Ticker(name, name, "equities", "NYSE", True, "USD",
                  (*sources, *([Source("index-history", name)] if index else [])))  # fmt: skip


def _record(store, source, *bars):
    store.record(source, [Bar(f"{d}T00:00:00+00:00", v) for d, v in bars], datetime.now(UTC))


def _assets(store, cik, *days):
    _record(store, Source("sec-xbrl", f"{cik}.assets"), *((d, {"value": 1.0}) for d in days))


def _member(store, name, joined, left=None):
    bars = [(joined, {"member": 1.0}), *([(left, {"member": 0.0})] if left else [])]
    _record(store, Source("index-history", f"sp100.{name}"), *bars)


def test_a_ticker_whose_ciks_cover_its_membership_passes_and_a_gap_at_either_end_fails(tmp_path):
    store = Store(tmp_path)
    tickers = {
        "XOM": _ticker("XOM", "34088@..2026-06-30", "2115436@2026-07-01.."),  # both CIKs
        "NEW": _ticker("NEW", "2115436@2026-07-01.."),  # the new company only
        "OLD": _ticker("OLD", "34088@..2026-06-30"),  # the old company only, a member now
        "GONE": _ticker("GONE", "34088@..2026-06-30"),  # the old company, gone when it ends
        "LATE": _ticker("LATE", "777"),  # joined late, so its late filings are on time
        "NONE": _ticker("NONE", "888"),  # no filings in the store
        "NOIDX": _ticker("NOIDX", "34088@..2026-06-30", index=False),
        "OUT": _ticker("OUT", "34088@..2026-06-30"),  # never in the index here
    }
    _assets(store, "34088@..2026-06-30", "2008-12-31", "2025-12-31")
    _assets(store, "2115436@2026-07-01..", "2026-09-30")
    _assets(store, "777", "2016-12-31", "2025-12-31")
    for name in ("XOM", "NEW", "OLD", "NONE", "NOIDX"):
        _member(store, name, "2008-12-02")
    _member(store, "GONE", "2008-12-02", "2026-07-01")
    _member(store, "LATE", "2015-11-02")
    _record(store, Source("index-history", "sp100.OUT"), ("2008-12-02", {"member": 0.0}))
    found = coverage.problems(Registry({}, tickers, {}, {}), store, TODAY)
    assert found == [
        "NEW: starts late: first assets 2026-09-30, a member from 2008-12-02, "
        "under 2115436@2026-07-01..",
        "NONE: no assets under 888 in the store",
    ]
    # A year and a half without a period end, while a member, ends early.
    assert coverage.problems(
        Registry({}, {"OLD": tickers["OLD"]}, {}, {}), store, date(2027, 6, 1)
    ) == [  # fmt: skip
        "OLD: ends early: last assets 2025-12-31, a member to now, under 34088@..2026-06-30"
    ]
    _member(store, "GONE", "2008-12-02", "2028-01-01")
    assert coverage.problems(Registry({}, {"GONE": tickers["GONE"]}, {}, {}), store, TODAY) == [
        "GONE: ends early: last assets 2025-12-31, a member to 2028-01-01, "
        "under 34088@..2026-06-30"]  # fmt: skip


def test_two_tickers_that_share_an_index_symbol_each_check_their_own_window(tmp_path):
    from open_familyoffice.data.macro import membership

    # DuPont's DD: E. I. du Pont's to 2017, DuPont de Nemours' from 2019 (#2615).
    store = Store(tmp_path)
    changes = (("2008-12-02", 1.0), ("2017-09-05", 0.0), ("2019-06-05", 1.0), ("2022-09-19", 0.0))
    shared = [Bar(f"{d}T12:00:00+00:00", {"member": m, "known": 0.0}) for d, m in changes]
    old, new = "DD@..2017-09-05", "DD@2019-06-03.."
    for symbol in (old, new):
        store.record(Source("index-history", f"sp100.{symbol}"),
                     membership.within(shared, symbol), datetime.now(UTC))  # fmt: skip
    _assets(store, "30554", "2009-03-31", "2019-03-31")
    _assets(store, "1666700", "2015-12-31", "2022-09-30")
    tickers = {"DD.OLD": Ticker("DD.OLD", "DD.OLD", "equities", "NYSE", True, "USD",
                                (Source("prices", "DD.OLD"), Source("sec-xbrl", "30554"),
                                 Source("index-history", old))),
               "DD": Ticker("DD", "DD", "equities", "NYSE", True, "USD",
                            (Source("prices", "DD"), Source("sec-xbrl", "1666700"),
                             Source("index-history", new)))}  # fmt: skip
    assert coverage.problems(Registry({}, tickers, {}, {}), store, TODAY) == []
