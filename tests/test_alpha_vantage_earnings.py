"""Alpha Vantage's quarterly EPS beside the consensus, stamped at the reacting close (#3333)."""

import math

import pytest

from open_familyoffice.data.markets import alpha_vantage_earnings as ae
from open_familyoffice.data.markets import alpha_vantage_intraday as intraday
from open_familyoffice.data.markets.fetchers import BACKFILL, FETCHERS, FetchSkipped
from open_familyoffice.store.store import Bar


def _row(reported="2026-04-30", when="post-market", eps="2.01", estimate="1.94"):
    return {"fiscalDateEnding": "2026-03-31", "reportedDate": reported, "reportedEPS": eps,
            "estimatedEPS": estimate, "surprise": "0.07", "surprisePercentage": "3.6082",
            "reportTime": when}  # fmt: skip


class Fake:
    """Alpha Vantage: one reply for every query. Records each query."""

    def __init__(self, reply):
        self.reply, self.queries = reply, []

    def __call__(self, query):
        self.queries.append(query)
        return self.reply


def test_fetch_reads_one_earnings_request_and_returns_its_quarters():
    read = Fake({"symbol": "AAPL", "annualEarnings": [], ae.QUARTERS: [_row()]})
    bars = ae.fetch("AAPL", "daily", "2026-01-01T00:00:00+00:00", read=read)
    assert read.queries == [{"function": "EARNINGS", "symbol": "AAPL"}]
    assert bars == [Bar("2026-05-01T20:00:00+00:00", {"eps": 2.01, "estimate": 1.94,
                                                      "surprise": 0.07,
                                                      "surprise_pct": 3.6082})]  # fmt: skip


@pytest.mark.parametrize("reply", [{}, {ae.QUARTERS: []}])
def test_fetch_skips_a_symbol_with_no_quarters(reply):
    with pytest.raises(FetchSkipped, match="^no quarters: "):
        ae.fetch("WBA", "daily", None, read=Fake(reply))


def test_fetch_gives_the_replys_note_when_it_has_no_quarters():
    note = {"Information": "x" * 300}
    with pytest.raises(FetchSkipped, match=r"^no quarters: x{200}$"):
        ae.fetch("AAPL", "daily", None, read=Fake(note))


def test_fetch_joins_each_value_of_the_note_with_a_space():
    note = Fake({"Note": "slow down", "Information": "try later"})
    with pytest.raises(FetchSkipped, match="^no quarters: slow down try later$"):
        ae.fetch("AAPL", "daily", None, read=note)


def test_fetch_skips_without_a_key(monkeypatch):
    monkeypatch.delenv("ALPHA_VANTAGE_API_KEY", raising=False)
    with pytest.raises(FetchSkipped, match="^no key: set ALPHA_VANTAGE_API_KEY$"):
        ae.fetch("AAPL", "daily", None)


def test_fetch_reads_through_the_paced_get_by_default(monkeypatch):
    queries = []
    monkeypatch.setattr(intraday, "get", lambda q: queries.append(q) or {ae.QUARTERS: [_row()]})
    assert len(ae.fetch("AAPL", "daily", None)) == 1
    assert queries == [{"function": "EARNINGS", "symbol": "AAPL"}]


@pytest.mark.parametrize(("reported", "when", "close"), [
    ("2026-04-30", "pre-market", "2026-04-30T20:00:00+00:00"),  # that day's close
    ("2026-04-30", "post-market", "2026-05-01T20:00:00+00:00"),  # the next day's
    ("2026-04-30", "", "2026-05-01T20:00:00+00:00"),  # no time: as late as post-market
    ("2026-05-01", "post-market", "2026-05-04T20:00:00+00:00"),  # Friday: on to Monday
    ("2026-05-02", "pre-market", "2026-05-04T20:00:00+00:00"),  # Saturday: on to Monday
    ("2026-01-15", "pre-market", "2026-01-15T21:00:00+00:00"),  # winter: 16:00 is 21:00 UTC
])  # fmt: skip
def test_reacting_close_is_the_first_close_after_the_report(reported, when, close):
    assert ae.reacting_close(reported, when) == close


def test_quarter_bars_keep_finite_fields_and_sort_by_time():
    rows = [_row(reported="2026-07-30"),
            _row(reported="1996-04-17", when="pre-market", estimate="None"),
            {**_row(reported="2026-01-29"), "surprise": "nan", "surprisePercentage": ""},
            {**_row(reported="2025-10-30"), "surprise": "inf",
             "surprisePercentage": "-"}]  # fmt: skip
    bars = ae.quarter_bars(rows)
    assert [b.time[:10] for b in bars] == ["1996-04-17", "2025-10-31", "2026-01-30",
                                           "2026-07-31"]  # fmt: skip
    assert bars[0].values == {"eps": 2.01, "surprise": 0.07, "surprise_pct": 3.6082}
    assert bars[1].values == bars[2].values == {"eps": 2.01, "estimate": 1.94}
    assert all(math.isfinite(v) for b in bars for v in b.values.values())


def test_quarter_bars_drop_a_quarter_with_no_day_or_no_number():
    empty = dict.fromkeys(ae.FIELDS.values(), "None")
    rows = [{**_row(), **empty}, _row(reported="None"), {k: v for k, v in _row().items()
                                                         if k != "reportedDate"}]  # fmt: skip
    assert ae.quarter_bars(rows) == []


def test_quarter_bars_read_a_quarter_with_no_report_time_as_post_market():
    row = {k: v for k, v in _row().items() if k != "reportTime"}
    assert [b.time for b in ae.quarter_bars([row])] == ["2026-05-01T20:00:00+00:00"]


def test_the_dataset_is_fetched_through_a_symbol_window_with_no_backfill(monkeypatch):
    assert FETCHERS[ae.DATASET].__wrapped__ is ae.fetch
    assert BACKFILL[ae.DATASET].total_seconds() == 0
    read = Fake({ae.QUARTERS: [_row(reported="1998-04-20"), _row()]})
    monkeypatch.setattr(intraday, "get", read)
    bars = FETCHERS[ae.DATASET]("DD@2019-06-03..", "daily", None)
    assert [b.time[:10] for b in bars] == ["2026-05-01"]
    assert read.queries == [{"function": "EARNINGS", "symbol": "DD"}]
