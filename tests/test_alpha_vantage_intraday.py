"""Alpha Vantage's intraday bars, joined on Yahoo's hourly grid (#1360)."""

import io
import json
import urllib.parse
from datetime import UTC, date, datetime

import pytest

from open_familyoffice.data.markets import alpha_vantage_intraday as av
from open_familyoffice.data.markets.fetchers import FETCHERS, HOURLY_BACKFILL, FetchSkipped
from open_familyoffice.schedule import HOURLY


def _half(o, h, lo, c, v):
    return {"1. open": str(o), "2. high": str(h), "3. low": str(lo), "4. close": str(c),
            "5. volume": str(v)}  # fmt: skip


def _day(div="0.0000", split="1.0"):
    return {"7. dividend amount": div, "8. split coefficient": split}


class Fake:
    """Alpha Vantage: the daily rows, and each month's 30-minute rows. Records each query."""

    def __init__(self, days, months):
        self.days, self.months, self.queries = days, months, []

    def __call__(self, query):
        self.queries.append(query)
        if query["function"] == "TIME_SERIES_DAILY_ADJUSTED":
            return {"Time Series (Daily)": self.days}
        if query["month"] not in self.months:
            return {"Error Message": "Invalid API call."}
        return {"Meta Data": {}, av.SERIES: self.months[query["month"]]}


def test_slot_puts_each_half_hour_on_yahoos_grid():
    starts = ["09:30", "10:00", "10:30", "11:00", "14:30", "15:00", "15:30"]
    slots = [av.slot(datetime.fromisoformat(f"2015-03-02 {s}")).strftime("%H:%M") for s in starts]
    assert slots == ["09:30", "09:30", "10:30", "10:30", "14:30", "14:30", "15:30"]


def test_months_run_across_a_year_and_are_empty_when_reversed():
    assert av.months(date(2023, 12, 31), date(2024, 1, 1)) == ["2023-12", "2024-01"]
    assert av.months(date(2024, 3, 1), date(2024, 3, 31)) == ["2024-03"]
    assert av.months(date(2024, 3, 1), date(2024, 2, 28)) == []


def test_actions_divide_by_the_splits_after_each_day():
    days = {"2020-01-02": _day(div="0.5000"), "2020-01-03": _day(split="2.0"),
            "2020-01-06": _day(split="4.0"), "2020-01-07": _day(div="1.0000")}  # fmt: skip
    assert av.actions(days) == {
        "2020-01-07": (1.0, {"Dividends": 1.0}),
        "2020-01-06": (1.0, {"Stock Splits": 4.0}),  # its own split is in its prices already
        "2020-01-03": (4.0, {"Stock Splits": 2.0}),
        "2020-01-02": (8.0, {"Dividends": 0.0625}),
    }


def test_hourly_joins_half_hours_and_adjusts_them():
    rows = {"2015-03-02 09:30:00": _half(10, 12, 9, 11, 100),
            "2015-03-02 10:00:00": _half(11, 13, 8, 12, 50),
            "2015-03-02 10:30:00": _half(12, 12, 12, "nan", 5),  # not finite: left out
            "2015-03-02 11:00:00": _half(12, 14, 11, 13, 7),
            "2015-03-02 15:30:00": _half(13, 13, 13, 13, 1)}  # fmt: skip
    days = {"2015-03-02": (2.0, {"Dividends": 0.25})}
    bars = av.hourly(rows, days)
    assert [(b.time, b.values) for b in bars] == [
        ("2015-03-02T14:30:00+00:00",  # 9:30 in New York, in winter
         {"Open": 5.0, "High": 6.5, "Low": 4.0, "Close": 6.0, "Volume": 300.0,
          "Dividends": 0.25}),
        ("2015-03-02T15:30:00+00:00",
         {"Open": 6.0, "High": 7.0, "Low": 5.5, "Close": 6.5, "Volume": 14.0}),
        ("2015-03-02T20:30:00+00:00",
         {"Open": 6.5, "High": 6.5, "Low": 6.5, "Close": 6.5, "Volume": 2.0}),
    ]  # fmt: skip


def test_hourly_stamps_summer_bars_in_utc_and_needs_no_day_entry():
    bars = av.hourly({"2015-07-01 09:30:00": _half(1, 2, 1, 2, 3)}, {})
    assert [(b.time, b.values) for b in bars] == [
        ("2015-07-01T13:30:00+00:00", {"Open": 1.0, "High": 2.0, "Low": 1.0, "Close": 2.0,
                                       "Volume": 3.0})]  # fmt: skip


DAYS = {"1999-11-01": _day(), "2026-11-30": _day(), "2026-12-01": _day(div="1.0000")}
MONTHS = {"2026-11": {"2026-11-30 15:30:00": _half(5, 5, 5, 5, 1),
                      "2026-10-30 15:30:00": _half(6, 6, 6, 6, 1)},  # another month: left out
          "2026-12": {"2026-12-01 09:30:00": _half(7, 7, 7, 7, 1),
                      "2026-12-01 10:30:00": _half(8, 8, 8, 8, 1)}}  # fmt: skip


def test_a_later_pull_reads_the_months_from_a_week_back_and_drops_the_open_bar():
    fake = Fake(DAYS, MONTHS)
    now = datetime(2026, 12, 1, 15, 31, tzinfo=UTC)  # 10:31 in New York: 10:30 is still open
    bars = av.fetch("SPY", HOURLY, "2026-12-01T14:30:00+00:00", read=fake, now=now)
    assert [q.get("month") for q in fake.queries] == [None, "2026-11", "2026-12"]
    assert fake.queries[0] == {"function": "TIME_SERIES_DAILY_ADJUSTED", "symbol": "SPY",
                               "outputsize": "full"}  # fmt: skip
    assert fake.queries[1] == {"function": "TIME_SERIES_INTRADAY", "symbol": "SPY",
                               "interval": "30min", "month": "2026-11", "outputsize": "full",
                               "adjusted": "false", "extended_hours": "false"}  # fmt: skip
    assert [(b.time, b.values["Close"]) for b in bars] == [
        ("2026-11-30T20:30:00+00:00", 5.0),
        ("2026-12-01T14:30:00+00:00", 7.0),
    ]
    assert bars[1].values["Dividends"] == 1.0
    edge = datetime(2026, 12, 1, 15, 30, tzinfo=UTC)  # the 9:30 bar's start plus an hour
    again = av.fetch("SPY", HOURLY, "2026-12-01T00:00:00+00:00", read=Fake(DAYS, MONTHS), now=edge)
    assert [b.time for b in again if b.time.startswith("2026-12")] == ["2026-12-01T14:30:00+00:00"]


def test_a_first_pull_starts_at_the_first_daily_bar_or_at_2000():
    fake = Fake(DAYS, {})
    assert av.fetch("SPY", HOURLY, None, read=fake, now=datetime(2026, 12, 1, tzinfo=UTC)) == []
    assert fake.queries[1]["month"] == "2000-01"
    assert len(fake.queries) == 1 + len(av.months(date(2000, 1, 1), date(2026, 11, 30)))
    young = Fake({"2026-11-15": _day()}, MONTHS)
    bars = av.fetch("SPYD", HOURLY, None, read=young, now=datetime(2026, 12, 2, tzinfo=UTC))
    assert [q.get("month") for q in young.queries] == [None, "2026-11", "2026-12"]
    assert [b.time for b in bars] == ["2026-11-30T20:30:00+00:00", "2026-12-01T14:30:00+00:00",
                                      "2026-12-01T15:30:00+00:00"]  # fmt: skip
    # The first day bounds what is kept, at midnight in New York.
    early = Fake({"2026-11-30": _day()}, MONTHS)
    kept = av.fetch("X", HOURLY, None, read=early, now=datetime(2026, 12, 2, tzinfo=UTC))
    assert kept[0].time == "2026-11-30T20:30:00+00:00"
    late = Fake({"2026-12-01": _day()}, MONTHS)
    assert av.fetch("X", HOURLY, None, read=late, now=datetime(2026, 12, 2, tzinfo=UTC))[0].time \
        == "2026-12-01T14:30:00+00:00"  # fmt: skip


class Clock(datetime):
    """A clock that stands still, so the pull asks for no month after the fake's last one."""

    @classmethod
    def now(cls, tz=None):
        assert tz is UTC
        return cls(2026, 12, 4, 12, tzinfo=tz)


def test_a_pull_with_no_time_given_keeps_the_closed_bars_by_the_clock_in_utc(monkeypatch):
    monkeypatch.setattr(av, "datetime", Clock)
    bars = av.fetch("SPYD", HOURLY, None, read=Fake({"2026-11-15": _day()}, MONTHS))
    assert bars[0].time == "2026-11-30T20:30:00+00:00"


def test_a_pull_is_refused_off_hourly_and_skipped_with_no_series():
    with pytest.raises(ValueError, match="alpha-vantage-intraday gives hourly bars, not 'daily'"):
        av.fetch("SPY", "daily", None, read=Fake(DAYS, MONTHS))
    empty = Fake({}, {})
    with pytest.raises(FetchSkipped, match="^no series: ") as caught:
        av.fetch("SPY", HOURLY, None, read=lambda q: {"Information": "x" * 300})
    assert len(str(caught.value)) == len("no series: ") + 200
    with pytest.raises(FetchSkipped, match=r"^no series: \{\}$"):
        av.fetch("SPY", HOURLY, None, read=empty)
    # A month with an error after the first bars, or a note before them, fails the pull.
    later = Fake({"2026-11-01": _day()}, {"2026-11": MONTHS["2026-11"]})
    with pytest.raises(FetchSkipped, match="^2026-12: Invalid API call"):
        av.fetch("SPY", HOURLY, None, read=later, now=datetime(2026, 12, 2, tzinfo=UTC))
    with pytest.raises(FetchSkipped, match=r"^2026-12: \{'a': 1\}$"):
        replies = iter([{"Time Series (Daily)": {"2026-12-01": _day()}}, {"Note": {"a": 1}}])
        av.fetch("SPY", HOURLY, None, read=lambda q: next(replies),
                 now=datetime(2026, 12, 2, tzinfo=UTC))  # fmt: skip


@pytest.fixture
def web(monkeypatch):
    """A fake network for :func:`av.get`: the replies in order, each URL, and each pause."""
    state = {"replies": [], "urls": [], "sleeps": [], "timeouts": []}

    def urlopen(url, timeout):
        state["urls"].append(url)
        state["timeouts"].append(timeout)
        return io.BytesIO(json.dumps(state["replies"].pop(0)).encode())

    monkeypatch.setattr(av.urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(av.time, "sleep", state["sleeps"].append)
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "k")
    return state


def test_get_adds_the_key_and_retries_over_the_rate_limit(web):
    web["replies"] = [{"Note": "slow down"}, {"Information": "slow down"}, {"ok": 1}]
    assert av.get({"function": "F"}) == {"ok": 1}
    url = urllib.parse.urlparse(web["urls"][0])
    assert f"{url.scheme}://{url.netloc}{url.path}" == "https://www.alphavantage.co/query"
    assert urllib.parse.parse_qs(url.query) == {"function": ["F"], "apikey": ["k"]}
    assert web["sleeps"] == [av.GAP, av.WAIT, av.WAIT]
    assert web["timeouts"] == [60, 60, 60]


def test_get_gives_up_after_its_retries(web):
    web["replies"] = [{"Note": n} for n in range(av.RETRIES + 2)]
    assert av.get({"function": "F"}) == {"Note": av.RETRIES}
    assert len(web["urls"]) == av.RETRIES + 1


def test_get_needs_a_key_and_fetch_skips_without_one(web, monkeypatch):
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "")
    with pytest.raises(av.NoKey, match="^no key: set ALPHA_VANTAGE_API_KEY$"):
        av.get({"function": "F"})
    with pytest.raises(FetchSkipped, match="^no key: set ALPHA_VANTAGE_API_KEY$"):
        av.fetch("SPY", HOURLY, None)
    assert web["urls"] == []


def test_the_dataset_is_registered_with_an_hourly_delay():
    assert FETCHERS[av.DATASET] is av.fetch
    assert HOURLY_BACKFILL[av.DATASET] == av.HOUR
