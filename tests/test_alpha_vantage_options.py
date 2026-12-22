"""Unit tests for ``open_familyoffice.data.markets.options.alpha_vantage`` (#3798)."""

from __future__ import annotations

import io
import json
import time
import urllib.request
from datetime import date

import pytest

from open_familyoffice.data.markets.fetchers import BACKFILL, FETCHERS, FetchSkipped
from open_familyoffice.data.markets.options import alpha_vantage as avo


def _contract(
    side: str,
    exp: str,
    strike: str,
    iv: str,
    delta: str,
    bid: str = "4.80",
    ask: str = "5.20",
    mark: str = "5.00",
    vol: str = "10",
    oi: str = "100",
) -> dict[str, str]:
    return {
        "type": side,
        "expiration": exp,
        "strike": strike,
        "implied_volatility": iv,
        "delta": delta,
        "bid": bid,
        "ask": ask,
        "mark": mark,
        "volume": vol,
        "open_interest": oi,
    }


def test_registered_in_fetchers_and_backfill():
    assert avo.DATASET in FETCHERS
    assert avo.DATASET in BACKFILL


def test_summarize_computes_iv_spread_term_slope_and_flow():
    day = date(2026, 12, 18)
    contracts = [
        # Invalid / filtered rows
        {"type": "other", "expiration": "2027-01-15", "strike": "100", "volume": "5"},
        {
            "type": "call",
            "expiration": "",
            "strike": "100",
            "implied_volatility": "0.5",
            "delta": "0.5",
            "bid": "1",
            "ask": "2",
        },
        {"type": "call", "expiration": "bad-date", "strike": "100"},
        {"type": "call", "expiration": "2027-01-15", "strike": ""},
        _contract("call", "2026-12-20", "120", "0.80", "0.50", vol="1", oi="2"),  # DTE too short
        _contract("call", "2027-02-19", "14", "9.99", "0.99", vol="1", oi="2"),  # IV >= MAX_IV
        _contract("call", "2027-02-19", "110", "0.80", "0.50", bid="-1", ask="1", vol="0", oi="0"),
        _contract("call", "2027-02-19", "115", "0.80", "0.50", bid="5", ask="4", vol="0", oi="0"),
        _contract("call", "2027-02-19", "105", "not-a-num", "0.50", vol="0", oi="0"),
        _contract("call", "2027-02-19", "106", "", "0.50", vol="0", oi="0"),
        # Front expiry (28 DTE): 2027-01-15
        _contract("call", "2027-01-15", "120", "1.1000004", "0.51", vol="25", oi="200"),
        _contract("put", "2027-01-15", "120", "1.0000002", "-0.49", vol="15", oi="150"),
        # ATM 30-90 DTE (63 DTE): 2027-02-19 — better, tie, and worse strikes
        _contract("call", "2027-02-19", "100", "0.90", "0.70", vol="5", oi="50"),
        _contract("put", "2027-02-19", "100", "0.85", "-0.30", vol="5", oi="50"),
        _contract(
            "call",
            "2027-02-19",
            "120",
            "0.84",
            "0.52",
            bid="1.0",
            ask="2.0",
            mark="1.2",
            vol="10",
            oi="100",
        ),
        _contract(
            "put",
            "2027-02-19",
            "120",
            "0.78",
            "-0.48",
            bid="1.0",
            ask="2.0",
            mark="1.2",
            vol="10",
            oi="100",
        ),
        # Equal rank tie (delta=0.48 -> |delta-0.5|=0.02, same dte=63): first pair must win
        _contract("call", "2027-02-19", "121", "0.99", "0.48", vol="0", oi="0"),
        _contract("put", "2027-02-19", "121", "0.99", "-0.52", vol="0", oi="0"),
        _contract("call", "2027-02-19", "125", "0.86", "0.35", vol="3", oi="20"),
        _contract("put", "2027-02-19", "125", "0.82", "-0.65", vol="3", oi="20"),
        # Unmatched call & out-of-delta-band call
        _contract("call", "2027-02-19", "130", "0.80", "0.45", vol="0", oi="0"),
        _contract("call", "2027-02-19", "150", "0.80", "0.10", vol="0", oi="0"),
        _contract("put", "2027-02-19", "150", "0.80", "-0.90", vol="0", oi="0"),
        # Back expiry (91 DTE): 2027-03-19
        _contract("call", "2027-03-19", "120", "0.7500001", "0.50", vol="10", oi="80"),
        _contract("put", "2027-03-19", "120", "0.7500001", "-0.50", vol="10", oi="80"),
    ]
    out = avo.summarize(contracts, day)
    assert out is not None
    assert out["call_iv"] == 0.84
    assert out["put_iv"] == 0.78
    assert out["iv_spread"] == 0.06
    assert out["atm_iv"] == 0.81
    assert out["front_iv"] == 1.05
    assert out["back_iv"] == 0.75
    assert out["term_slope"] == 0.300000
    assert out["atm_spread_bps"] == round(2.0 / 2.4 * 10000.0, 2)
    assert out["call_vol"] == 55.0
    assert out["put_vol"] == 43.0
    assert out["call_oi"] == 454.0
    assert out["put_oi"] == 400.0
    assert out["cp_vol_ratio"] == round(55.0 / 98.0, 6)


def test_summarize_boundary_dte_and_small_mark():
    day = date(2026, 12, 18)
    # Exactly 30 DTE (2027-01-17), small mark (total_mark=0.40), and total_vol=1.0
    contracts = [
        _contract(
            "call", "2027-01-17", "10", "0.80", "0.50", bid="0.15", ask="0.25", mark="0", vol="1"
        ),
        _contract(
            "put", "2027-01-17", "10", "0.75", "-0.50", bid="0.15", ask="0.25", mark="0", vol="0"
        ),
    ]
    out = avo.summarize(contracts, day)
    assert out is not None
    assert out["atm_spread_bps"] == 5000.0
    assert out["cp_vol_ratio"] == 1.0
    assert "term_slope" not in out

    # Tie-breaker on target_dte=45: 44 DTE (2027-01-31) beats 47 DTE (2027-02-03)
    tie_contracts = [
        _contract("call", "2027-02-03", "10", "0.90", "0.50", vol="0"),
        _contract("put", "2027-02-03", "10", "0.90", "-0.50", vol="0"),
        _contract("call", "2027-01-31", "10", "0.70", "0.50", vol="0"),
        _contract("put", "2027-01-31", "10", "0.70", "-0.50", vol="0"),
    ]
    tie_out = avo.summarize(tie_contracts, day)
    assert tie_out is not None and tie_out["call_iv"] == 0.70
    assert "cp_vol_ratio" not in tie_out


def test_summarize_returns_none_and_zero_mark():
    assert avo.summarize([], date(2026, 12, 18)) is None
    day = date(2026, 12, 18)
    contracts = [
        _contract("call", "2027-02-19", "120", "0.80", "0.50", bid="0", ask="0", mark="0", vol="0"),
        _contract("put", "2027-02-19", "120", "0.75", "-0.50", bid="0", ask="0", mark="0", vol="0"),
    ]
    out = avo.summarize(contracts, day)
    assert out is not None
    assert "atm_spread_bps" not in out


def test_pull_dates_weekly_vs_daily():
    weekly = avo.pull_dates(date(2026, 12, 14), date(2026, 12, 20), "weekly")
    daily = avo.pull_dates(date(2026, 12, 14), date(2026, 12, 20), "daily")
    assert weekly == [date(2026, 12, 18)]
    assert len(daily) == 5


def test_fetch_requires_key(monkeypatch):
    monkeypatch.delenv("ALPHA_VANTAGE_API_KEY", raising=False)
    with pytest.raises(FetchSkipped, match="no key: set ALPHA_VANTAGE_API_KEY"):
        avo.fetch("KOD", "weekly", None)


def test_default_get_sleeps_and_reads(monkeypatch):
    slept = []
    monkeypatch.setattr(time, "sleep", slept.append)

    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

    seen_urls = []
    seen_sources = []

    def fake_open(url, timeout=0):
        seen_urls.append((url, timeout))
        return FakeResp(b'{"data": []}')

    def fake_read(resp, source):
        seen_sources.append(source)
        return resp.read()

    monkeypatch.setattr(urllib.request, "urlopen", fake_open)
    monkeypatch.setattr(avo.web, "read", fake_read)
    assert avo._default_get("https://example.com/test") == b'{"data": []}'
    assert slept == [avo.GAP]
    assert seen_urls == [("https://example.com/test", 60)]
    assert seen_sources == [avo.DATASET]


def test_fetch_parses_bars_and_stops_on_rate_limit(monkeypatch):
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", "test-key")
    good_day = date(2026, 12, 11)
    bad_day = date(2026, 12, 18)
    payload = {
        "data": [
            _contract("call", "2027-01-22", "120", "0.82", "0.50"),
            _contract("put", "2027-01-22", "120", "0.78", "-0.50"),
        ]
    }
    calls = []

    def fake_get(url: str) -> bytes:
        calls.append(url)
        if "date=2026-12-11" in url:
            return json.dumps(payload).encode()
        return json.dumps({"Information": "rate limit"}).encode()

    bars = avo.fetch("KOD", "weekly", None, get=fake_get, dates=[good_day, bad_day])
    assert len(bars) == 1
    assert bars[0].time == "2026-12-11T05:00:00+00:00"
    assert bars[0].values["iv_spread"] == 0.04
    assert "function=HISTORICAL_OPTIONS" in calls[0]
    assert "date=2026-12-11" in calls[0]

    # Explicit today + last builds incremental daily dates (last + 1 day) and stops at today
    calls.clear()
    inc = avo.fetch(
        "KOD",
        "daily",
        "2026-12-10T05:00:00+00:00",
        get=fake_get,
        today=date(2026, 12, 11),
    )
    assert len(inc) == 1 and inc[0].time == "2026-12-11T05:00:00+00:00"
    assert len(calls) == 1

    # Default today uses datetime.now(UTC).date() - 1 day (Mon 14th -> Sun 13th -> Fri 11th).
    seen_tz = []

    class FakeDT(avo.datetime):
        @classmethod
        def now(cls, tz=None):
            seen_tz.append(tz)
            return avo.datetime(2026, 12, 14, 12, 0, tzinfo=avo.UTC)

    monkeypatch.setattr(avo, "datetime", FakeDT)
    calls.clear()
    inc_default = avo.fetch("KOD", "daily", "2026-12-10T05:00:00+00:00", get=fake_get)
    assert len(inc_default) == 1 and inc_default[0].time == "2026-12-11T05:00:00+00:00"
    assert len(calls) == 1
    assert seen_tz == [avo.UTC]

    # First-day failure raises FetchSkipped with space-joined note
    with pytest.raises(FetchSkipped, match="no chain: one two"):
        avo.fetch(
            "KOD", "weekly", None, get=lambda _u: b'{"a": "one", "b": "two"}', dates=[bad_day]
        )

    # Incremental last >= today returns empty without calling network
    assert avo.fetch("KOD", "weekly", "2026-12-18T05:00:00+00:00", today=date(2026, 12, 18)) == []

    # Empty data day is skipped cleanly
    empty_bars = avo.fetch("KOD", "weekly", None, get=lambda _u: b'{"data": []}', dates=[good_day])
    assert empty_bars == []
