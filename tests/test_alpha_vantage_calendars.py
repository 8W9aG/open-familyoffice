"""Alpha Vantage's earnings and IPO calendars, with a copy kept each day (#1406)."""

# Reads data: units

import gzip
import io
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import tick
from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.calendars import alpha_vantage as av
from open_familyoffice.data.markets.fetchers import BACKFILL, FETCHERS, ROOTED, FetchSkipped
from open_familyoffice.store.store import Store
from open_familyoffice.units import Source, load

HEAD = "symbol,name,reportDate,fiscalDateEnding,estimate,currency,timeOfTheDay\r\n"
IPO_HEAD = "symbol,name,ipoDate,priceRangeLow,priceRangeHigh,currency,exchange\r\n"
NOW = datetime(2026, 12, 28, 0, 7, 5, tzinfo=UTC)  # still the 27th in New York


@pytest.fixture(autouse=True)
def pauses(monkeypatch):
    """Record each pause and don't wait."""
    seen = []
    monkeypatch.setattr(av.time, "sleep", seen.append)
    return seen


def _csv(*rows):
    """An earnings calendar of (symbol, expected date, fiscal period) rows."""
    return HEAD + "".join(f"{s},{s} INC,{d},{f},0.5,USD,\r\n" for s, d, f in rows)


class Fake:
    """Alpha Vantage: gives each reply in turn, and then the last again. Records each query."""

    def __init__(self, *replies):
        self.replies, self.queries = replies, []

    def __call__(self, query):
        self.queries.append(query)
        return self.replies[min(len(self.queries), len(self.replies)) - 1]


def _pull(root, text, now=NOW, symbol="earnings"):
    (bar,) = av.fetch(symbol, "daily", None, root=root, read=Fake(text), now=now)
    return bar


# The copies


def test_a_pull_saves_the_whole_reply_unchanged_under_its_time(tmp_path):
    text = _csv(("ABC", "2026-12-30", "2026-11-30"))
    _pull(tmp_path, text)
    (path,) = (tmp_path / "calendars").rglob("*.*")
    assert path == tmp_path / "calendars/alpha-vantage/earnings/2026-12-28T000705Z.csv.gz"
    assert gzip.decompress(path.read_bytes()).decode() == text
    assert path.read_bytes()[4:8] == bytes(4)  # no clock time, so equal replies are equal files


def test_a_later_pull_keeps_the_copy_before(tmp_path):
    old, new = _csv(("A", "2026-12-30", "p")), _csv(("A", "2026-12-31", "p"))
    _pull(tmp_path, old)
    _pull(tmp_path, new, NOW + timedelta(days=1))
    copies = sorted((tmp_path / av.FOLDER / "earnings").iterdir())
    assert [gzip.decompress(p.read_bytes()).decode() for p in copies] == [old, new]


def test_expected_gives_only_what_was_known_at_the_time(tmp_path):
    later = NOW + timedelta(days=1)
    _pull(tmp_path, _csv(("A", "2026-12-30", "p")))
    _pull(tmp_path, _csv(("A", "2026-12-31", "p")), later)

    def date_at(when):
        return av.expected(tmp_path, "earnings", when)[0]["reportDate"]

    assert av.expected(tmp_path, "earnings", NOW - timedelta(seconds=1)) is None
    assert date_at(NOW) == "2026-12-30"
    assert date_at(later - timedelta(seconds=1)) == "2026-12-30"
    assert date_at(later) == "2026-12-31"
    new_york = later.astimezone(av.NEW_YORK)  # the same time in another zone
    assert date_at(new_york) == "2026-12-31"
    assert av.expected(tmp_path, "ipo", later) is None  # another calendar's copies


def test_expected_refuses_a_copy_that_grows_too_large(tmp_path, monkeypatch):
    _pull(tmp_path, _csv(("A", "2026-12-30", "p")))
    monkeypatch.setattr(web, "MAX_BYTES", 10)
    with pytest.raises(ValueError, match="alpha-vantage-calendars is over 10 bytes"):
        av.expected(tmp_path, "earnings", NOW)


# The bar


def test_the_bar_counts_the_events_and_the_week_from_the_day_in_new_york(tmp_path):
    # Two on the first day and one past the last, so a week from the 28th gives another count.
    days = ["2026-12-26", "2026-12-27", "2026-12-27", "2027-01-02", "2027-01-03", ""]
    bar = _pull(tmp_path, _csv(*[(f"S{i}", d, "p") for i, d in enumerate(days)]))
    assert bar.time == "2026-12-28T00:07:05+00:00"
    assert bar.values == {"companies": 6.0, "week": 3.0}  # the first copy has no moved


def test_moved_counts_a_changed_date_of_the_same_period_only(tmp_path):
    before = [("A", "2027-01-05", "q3"), ("B", "2027-01-06", "q3"), ("C", "2027-01-07", "q3"),
              ("D", "2027-01-08", "q3")]  # fmt: skip
    after = [("A", "2027-01-12", "q3"),  # moved
             ("B", "2027-01-06", "q3"),  # the same
             ("C", "2027-04-07", "q4"),  # the next period, so another event
             ("E", "2027-01-09", "q3")]  # new, and D left  # fmt: skip
    _pull(tmp_path, _csv(*before))
    assert _pull(tmp_path, _csv(*after), NOW + timedelta(days=1)).values["moved"] == 1.0


def test_an_ipo_is_one_event_by_its_symbol(tmp_path):
    def ipo(day):
        return IPO_HEAD + f"NEW,NEW INC,{day},10,12,USD,NYSE\r\n"

    assert _pull(tmp_path, ipo("2027-01-02"), symbol="ipo").values == {"companies": 1.0,
                                                                       "week": 1.0}  # fmt: skip
    bar = _pull(tmp_path, ipo("2027-01-20"), NOW + timedelta(days=1), "ipo")
    assert bar.values == {"companies": 1.0, "week": 0.0, "moved": 1.0}


def test_a_short_row_has_empty_ends():
    (row,) = av.events(av.CALENDARS["earnings"], HEAD + "A,A INC\r\n")
    assert row["reportDate"] == "" and row["fiscalDateEnding"] == ""


# The requests


def test_a_good_reply_takes_one_request(tmp_path, pauses):
    read = Fake(_csv(("A", "2026-12-30", "p")))
    av.fetch("earnings", "daily", None, root=tmp_path, read=read, now=NOW)
    assert read.queries == [{"function": "EARNINGS_CALENDAR", "horizon": "12month"}]
    assert pauses == [av.GAP]


@pytest.mark.parametrize("bad", [HEAD, '{"Information": "slow down"}', "", "a,b\r\n1,2\r\n"])
def test_a_pull_asks_again_after_a_reply_with_no_event(tmp_path, pauses, bad):
    read = Fake(bad, bad, _csv(("A", "2026-12-30", "p")))
    (bar,) = av.fetch("earnings", "daily", None, root=tmp_path, read=read, now=NOW)
    assert bar.values["companies"] == 1.0
    assert pauses == [av.GAP, av.WAIT, av.WAIT]


@pytest.mark.parametrize(("bad", "message"), [
    (HEAD, "^the calendar has no event in 3 replies$"),
    ('{"Information": "slow down"}', "^no calendar: slow down$"),
    ("symbol,name\r\nA,B\r\n", "^the calendar has no column fiscalDateEnding, reportDate$"),
    ("", "^the calendar has no column fiscalDateEnding, reportDate, symbol$"),
])  # fmt: skip
def test_a_pull_with_no_calendar_fails_and_saves_nothing(tmp_path, bad, message):
    read = Fake(bad)
    with pytest.raises(ValueError, match=message):
        av.fetch("earnings", "daily", None, root=tmp_path, read=read, now=NOW)
    assert len(read.queries) == 3
    assert not list(tmp_path.iterdir())


def test_an_empty_ipo_calendar_is_saved_after_three_replies(tmp_path):
    read = Fake(IPO_HEAD)
    (bar,) = av.fetch("ipo", "daily", None, root=tmp_path, read=read, now=NOW)
    assert read.queries == [{"function": "IPO_CALENDAR"}] * 3
    assert bar.values == {"companies": 0.0, "week": 0.0}
    assert av.expected(tmp_path, "ipo", NOW) == []


def test_an_ipo_reply_with_a_note_is_not_an_empty_calendar(tmp_path):
    with pytest.raises(ValueError, match="^no calendar: slow down$"):
        av.fetch("ipo", "daily", None, root=tmp_path, read=Fake('{"Note": "slow down"}'))


def test_get_asks_with_the_key(monkeypatch):
    seen = []
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "k&y")

    def urlopen(url, timeout):
        seen.append((url, timeout))
        return io.BytesIO(b"a,b")

    monkeypatch.setattr(av.urllib.request, "urlopen", urlopen)
    assert av.get({"function": "IPO_CALENDAR"}) == "a,b"
    assert seen == [(f"{av.URL}?function=IPO_CALENDAR&apikey=k%26y", 60)]
    monkeypatch.setattr(web, "MAX_BYTES", 2)
    with pytest.raises(ValueError, match="^alpha-vantage-calendars: the reply is over 2 bytes$"):
        av.get({"function": "IPO_CALENDAR"})


def test_a_pull_with_no_key_is_skipped(tmp_path, monkeypatch):
    monkeypatch.delenv("ALPHA_VANTAGE_API_KEY", raising=False)
    with pytest.raises(FetchSkipped, match="^no key: set ALPHA_VANTAGE_API_KEY$"):
        av.fetch("ipo", "daily", None, root=tmp_path)


def test_a_wrong_symbol_or_no_root_is_refused(tmp_path):
    with pytest.raises(ValueError, match="^'splits' is not one of earnings, ipo$"):
        av.fetch("splits", "daily", None, root=tmp_path)
    with pytest.raises(ValueError, match="^no store root: alpha-vantage-calendars keeps"):
        av.fetch("ipo", "daily", None)


# The tick


def test_the_tick_plans_each_calendar_daily_with_no_unit_that_reads_it():
    needed = tick.needs(load(), graphs=[])
    planned = {s.symbol: (bars, h) for (s, bars), h in needed.items() if s.dataset == av.DATASET}
    assert planned == dict.fromkeys(av.CALENDARS, ("daily", "daily"))


def test_the_tick_keeps_a_copy_and_a_bar_once_a_day(tmp_path, monkeypatch):
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "k")
    text = _csv(("A", "2026-12-30", "p")).encode()
    monkeypatch.setattr(av.urllib.request, "urlopen", lambda *_, **__: io.BytesIO(text))
    store, source = Store(tmp_path), Source(av.DATASET, "earnings")
    needed, before = {(source, "daily"): "daily"}, datetime.now(UTC)
    assert tick.pull(store, FETCHERS, needed, before) == {f"{av.DATASET}/earnings": "ok"}
    again = tick.pull(store, FETCHERS, needed, before)
    assert again == {f"{av.DATASET}/earnings": "not due"}
    (bar,) = store.bars(source, "daily")
    assert before <= datetime.fromisoformat(bar.time) <= datetime.now(UTC)
    assert len(list((tmp_path / av.FOLDER / "earnings").iterdir())) == 1
    assert av.DATASET in ROOTED and BACKFILL[av.DATASET] == timedelta(0)
