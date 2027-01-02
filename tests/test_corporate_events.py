"""A company's whole history of EDGAR events, which the older pages hold (#2762)."""

import json
import urllib.error
from datetime import UTC, datetime

import pytest

from open_familyoffice import tick
from open_familyoffice.data.filings import corporate_events, spinoffs
from open_familyoffice.data.markets import fetchers
from open_familyoffice.storage import edgar_pages
from open_familyoffice.storage.state import HISTORY
from open_familyoffice.store import volume_seed
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

BANK = Source("sec-edgar", "19617")
KEY = "sec-edgar/19617"
MAIN = "https://data.sec.gov/submissions/CIK0000019617.json"
PAGES = [f"CIK0000019617-submissions-00{n}.json" for n in (1, 2)]
T0 = datetime(2026, 12, 31, 0, 7, tzinfo=UTC)
T1 = datetime(2027, 1, 1, 0, 7, tzinfo=UTC)  # the next day's pull
NEW, OLD, OLDEST = ("2026-10-13T10:45:00+00:00", "2012-07-13T11:00:00+00:00",
                    "2004-10-20T11:00:00+00:00")  # fmt: skip


def _columns(*filings):
    """A page's columns, from ``(form, items, time)`` rows."""
    forms, items, times = zip(*filings, strict=True)
    return {"form": list(forms), "items": list(items),
            "acceptanceDateTime": [t.replace("+00:00", ".000Z") for t in times]}  # fmt: skip


DOCUMENTS = {
    MAIN: {
        "formerNames": [{"to": "2001-01-02T00:00:00.000Z"}],
        "filings": {
            "recent": _columns(("424B2", "", NEW), ("8-K", "2.02,9.01", NEW)),
            "files": [{"name": PAGES[0], "filingTo": "2026-01-02"},
                      {"name": PAGES[1], "filingTo": "2005-01-03"}],
        },
    },
    spinoffs.SUBMISSIONS_URL.format(name=PAGES[0]): _columns(
        ("8-K", "2.02", OLD), ("8-K", "8.01", OLD), ("25-NSE", "", OLD)),
    spinoffs.SUBMISSIONS_URL.format(name=PAGES[1]): _columns(("8-K", "2.02,9.01", OLDEST)),
}  # fmt: skip


@pytest.fixture
def edgar(monkeypatch):
    """A fake EDGAR with two older pages, which records each URL, and each pause."""
    urls, pauses = [], []

    def sec(url):
        urls.append(url)
        return json.dumps(DOCUMENTS[url]).encode()

    monkeypatch.setattr(fetchers, "_sec", sec)
    monkeypatch.setattr(spinoffs.time, "sleep", pauses.append)
    return urls, pauses


def _days(bars):
    return [b.time[:10] for b in bars]


def test_a_first_pull_reads_every_page_and_a_later_one_only_the_document(edgar):
    urls, pauses = edgar
    first = fetchers.sec_edgar("19617", "daily", None)
    assert _days(first) == ["2001-01-02", "2004-10-20", "2012-07-13", "2026-10-13"]
    assert urls == list(DOCUMENTS)
    assert pauses == [spinoffs.GAP] * 2  # each older page waits for the SEC's limit
    assert first[2].values == {
        "8-K 2.02": 1.0, "25-NSE": 1.0,
        "8-K 2.02 close": datetime(2012, 7, 13, 20, tzinfo=UTC).timestamp(),
    }  # fmt: skip
    urls.clear()
    assert _days(fetchers.sec_edgar("19617", "daily", NEW)) == ["2001-01-02", "2026-10-13"]
    assert urls == [MAIN]


def test_pages_older_than_the_earliest_day_are_not_read(edgar):
    filings = DOCUMENTS[MAIN]["filings"]
    assert len(edgar_pages.older(filings, "2005-01-03", fetchers._sec)) == 2  # that day counts
    assert len(edgar_pages.older(filings, "2005-01-04", fetchers._sec)) == 1
    assert edgar_pages.older({"recent": {}}, "", fetchers._sec) == []  # a small company


def test_a_filer_s_pages_start_with_the_recent_block_and_a_missing_filer_has_none(edgar):
    urls, _ = edgar
    found = edgar_pages.pages(19617, "2005-01-04", fetchers._sec)
    assert found == [DOCUMENTS[MAIN]["filings"]["recent"], DOCUMENTS[urls[1]]]
    assert urls == list(DOCUMENTS)[:2]

    def refused(code):
        def get(url):
            raise urllib.error.HTTPError(url, code, "no", {}, None)

        return get

    assert edgar_pages.pages(1, "", refused(404)) == []
    with pytest.raises(urllib.error.HTTPError, match="500"):
        edgar_pages.pages(1, "", refused(500))


def _pull(store, now, fetch=fetchers.FETCHERS["sec-edgar"], source=BANK):
    return tick.pull(store, {source.dataset: fetch}, {(source, "daily"): "daily"}, now)


def test_a_series_with_a_short_history_reads_the_older_pages_once(edgar, tmp_path):
    urls, _ = edgar
    store = Store(tmp_path)
    short = Bar(NEW, {"8-K 2.02": 1.0})  # held before #2762, with no note
    store.record(BANK, [short], datetime(2026, 12, 1, tzinfo=UTC))
    assert _pull(store, T0) == {KEY: "ok"}
    assert _days(store.bars(BANK)) == ["2001-01-02", "2004-10-20", "2012-07-13", "2026-10-13"]
    assert store.last_action(HISTORY, KEY) == T0
    urls.clear()
    assert _pull(store, T1) == {KEY: "ok"}
    assert urls == [MAIN]
    assert store.last_action(HISTORY, KEY) == T0  # noted once


def test_a_failed_read_of_an_older_page_leaves_no_note(edgar, monkeypatch, tmp_path):
    good = fetchers._sec

    def cut(url):
        if url.endswith(PAGES[1]):
            raise OSError("gone")
        return good(url)

    monkeypatch.setattr(fetchers, "_sec", cut)
    store = Store(tmp_path)
    assert _pull(store, T0) == {KEY: "error: OSError: gone"}
    assert store.last_action(HISTORY, KEY) is None and store.bars(BANK) == []
    monkeypatch.setattr(fetchers, "_sec", good)
    assert _pull(store, T0) == {KEY: "ok"}  # still due, and it reads them all
    assert len(store.bars(BANK)) == 4


OTHERS = [Source("sec-edgar", "spin-offs"), Source("sec-xbrl", "19617.eps_diluted")]


@pytest.mark.parametrize("source", OTHERS)
def test_other_series_read_on_from_their_last_value(source, tmp_path):
    store, lasts = Store(tmp_path), []
    store.record(source, [Bar(OLD, {"value": 1.0})], datetime(2026, 12, 1, tzinfo=UTC))

    def fetch(symbol, horizon, last):
        lasts.append(last)
        return []

    assert set(_pull(store, T0, fetch, source).values()) == {"ok"}
    assert lasts == [OLD]
    assert store._state()["actions"] == {}


def test_a_window_of_a_cik_is_a_company_too(tmp_path):
    store = Store(tmp_path)
    part = Source("sec-edgar", "34088@..2026-06-30")
    assert corporate_events.start(store, part, OLD) is None
    corporate_events.noted(store, part, T0)
    assert corporate_events.start(store, part, OLD) == OLD
    assert corporate_events.start(store, BANK, OLD) is None  # each series has its own note


class _Volume:
    def __init__(self, root):
        self.root = root

    def read_file(self, path):
        return [(self.root / path).read_bytes()]


def test_a_local_copy_takes_the_volume_s_note(tmp_path):
    held, shared = Store(tmp_path / "volume"), Store(tmp_path / "shared")
    held.record(BANK, [Bar(OLD, {"8-K 2.02": 1.0})], T0)
    held.pulled(BANK, T0)
    volume = _Volume(held.root)
    assert volume_seed.seed(volume, shared, [(BANK, "daily")], T1) == {KEY: "seeded"}
    assert shared.last_action(HISTORY, KEY) is None  # the Volume has not read the pages yet
    held.record(BANK, [Bar(OLDEST, {"8-K 2.02": 1.0})], T1)
    held.pulled(BANK, T1)
    held.acted(HISTORY, KEY, T1)
    later = datetime(2027, 1, 2, 0, 7, tzinfo=UTC)
    assert volume_seed.seed(volume, shared, [(BANK, "daily")], later) == {KEY: "refreshed"}
    assert shared.last_action(HISTORY, KEY) == T1
    assert corporate_events.start(shared, BANK, OLD) == OLD
    assert _days(shared.bars(BANK)) == ["2004-10-20", "2012-07-13"]
