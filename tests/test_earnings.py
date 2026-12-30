"""Earnings announcement dates from 8-K Item 2.02, and the close that can first react (#567)."""

import time
from datetime import UTC, datetime, timedelta

from open_familyoffice.data.filings import earnings
from open_familyoffice.data.markets.fetchers import EARNINGS_CLOSE, edgar_events


def _close(day: str) -> float:
    return datetime.fromisoformat(f"{day}T16:00:00").replace(tzinfo=earnings.NEW_YORK).timestamp()


def test_a_release_before_the_close_moves_that_day_s_close():
    before = datetime(2026, 1, 29, 20, 59, 59, tzinfo=UTC)  # 15:59:59 in New York (EST)
    assert earnings.first_close(before) == _close("2026-01-29")
    summer = datetime(2026, 7, 30, 19, 30, tzinfo=UTC)  # 15:30 in New York (EDT)
    assert earnings.first_close(summer) == _close("2026-07-30")


def test_a_release_at_or_after_the_close_moves_the_next_weekday_s():
    at = datetime(2026, 1, 29, 21, 0, tzinfo=UTC)  # 16:00 in New York: the close has passed
    assert earnings.first_close(at) == _close("2026-01-30")
    friday = datetime(2026, 7, 31, 20, 30, tzinfo=UTC)  # Friday, 16:30 in New York
    assert earnings.first_close(friday) == _close("2026-08-03")  # Monday
    sunday = datetime(2026, 8, 2, 12, 0, tzinfo=UTC)
    assert earnings.first_close(sunday) == _close("2026-08-03")
    saturday = datetime(2026, 8, 1, 3, 0, tzinfo=UTC)  # Friday 23:00 in New York
    assert earnings.first_close(saturday) == _close("2026-08-03")


# A submissions document with three earnings 8-Ks and an amended one.
RECENT = {
    "form": ["8-K", "8-K", "8-K/A", "8-K", "10-Q"],
    "items": ["2.02,9.01", "2.02,9.01", "2.02", "2.01,2.02", "2.02"],
    "acceptanceDateTime": ["2026-11-02T21:30:23.000Z", "2026-10-28T13:00:00.000Z",
                           "2026-11-03T12:00:00.000Z", "2026-07-31T20:30:00.000Z",
                           "2026-11-04T12:00:00.000Z"],
}  # fmt: skip


def test_edgar_events_date_each_earnings_8_k_with_the_close_that_can_react():
    bars = edgar_events({"filings": {"recent": RECENT}})
    assert [(b.time, b.values) for b in bars] == [
        (
            "2026-07-31T20:30:00+00:00",
            {"8-K 2.01": 1.0, "8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2026-08-03")},
        ),
        ("2026-10-28T13:00:00+00:00", {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2026-10-28")}),
        ("2026-11-02T21:30:23+00:00", {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2026-11-03")}),
    ]  # fmt: skip  (the 8-K/A and the 10-Q add no event)


def test_the_close_is_new_york_s_whatever_the_machine_s_zone(monkeypatch):
    monkeypatch.setenv("TZ", "Asia/Tokyo")
    time.tzset()
    try:
        before = datetime(2026, 1, 29, 20, 0, tzinfo=UTC)  # 15:00 in New York, 05:00 in Tokyo
        assert earnings.first_close(before) == _close("2026-01-29")
    finally:
        monkeypatch.undo()
        time.tzset()


def _quarter_series(values: list[float], start_year: int = 2021) -> list:
    """Build quarterly diluted EPS bars (end dates 03-31, 06-30, 09-30, 12-31)."""
    from open_familyoffice.store.store import KNOWN, Bar

    ends = ((3, 31), (6, 30), (9, 30), (12, 31))
    bars = []
    for idx, val in enumerate(values):
        year = start_year + idx // 4
        month, day = ends[idx % 4]
        q_end = datetime(year, month, day, tzinfo=UTC)
        # Filed 30 days after quarter end, known at 00:00 UTC next day.
        known = (q_end + timedelta(days=31)).timestamp()
        bars.append(Bar(q_end.isoformat(), {"value": val, KNOWN: known}))
    return bars


def test_seasonal_changes_and_bernard_thomas_sue_and_edge_cases():
    import statistics

    import pytest

    from open_familyoffice.store.store import Bar

    # 13 quarters give 9 seasonal changes. The prior 8 give sd; the 9th gives exact SUE.
    # Base year: [1.0, 1.0, 1.0, 1.0].
    # Year 2: [1.1, 1.3, 1.2, 1.5] gives +0.1, +0.3, +0.2, +0.5.
    # Year 3: [1.3, 1.7, 1.5, 2.1] gives +0.2, +0.4, +0.3, +0.6.
    # Q1 Year 4: [2.3] gives 2.3 - 1.3 = +1.0.
    eps = [1.0, 1.0, 1.0, 1.0, 1.1, 1.3, 1.2, 1.5, 1.3, 1.7, 1.5, 2.1, 2.3]
    bars = _quarter_series(eps)
    # Include a bar without "value" to confirm it is skipped cleanly.
    bars_with_blank = [Bar("2020-12-31T00:00:00+00:00", {}), *bars]
    changes = earnings.seasonal_changes(bars_with_blank)
    assert len(changes) == 9
    expected_prior = [0.1, 0.3, 0.2, 0.5, 0.2, 0.4, 0.3, 0.6]
    assert [round(c, 6) for _, c in changes[:-1]] == expected_prior
    assert changes[-1][1] == pytest.approx(1.0)

    got = earnings.surprise(bars)
    assert got is not None
    assert got["change"] == pytest.approx(1.0)
    assert got["sue"] == pytest.approx(1.0 / statistics.stdev(expected_prior))

    # Fewer than window+1 seasonal changes -> change only, no sue.
    short = earnings.surprise(bars[:-1])
    assert short is not None and "change" in short and "sue" not in short

    # Fewer than 5 quarters (no year-ago match) -> None.
    assert earnings.surprise(bars[:4]) is None

    # Zero variance across prior 8 seasonal changes -> change only, no sue.
    flat = _quarter_series([1.0] * 4 + [1.5] * 4 + [2.0] * 4 + [3.0])
    flat_s = earnings.surprise(flat)
    assert flat_s is not None and flat_s["change"] == pytest.approx(1.0) and "sue" not in flat_s

    # 52/53-week fiscal calendars (364 days and 371 days apart) still match year-ago quarter.
    fiscal = [
        Bar("2023-04-01T00:00:00+00:00", {"value": 1.50}),
        Bar("2024-03-30T00:00:00+00:00", {"value": 1.80}),  # 364 days later
        Bar("2025-04-05T00:00:00+00:00", {"value": 2.20}),  # 371 days later
    ]
    f_changes = earnings.seasonal_changes(fiscal)
    assert [round(c, 4) for _, c in f_changes] == [0.3, 0.4]

    # When multiple prior quarters sit in [350, 380], pick the one closest to 365 days.
    # Gaps to 2024-03-31: 355d (2023-04-11), 364d (2023-04-02), 367d (2023-03-30).
    multi = [
        Bar("2023-03-30T00:00:00+00:00", {"value": 10.0}),
        Bar("2023-04-02T00:00:00+00:00", {"value": 2.0}),
        Bar("2023-04-11T00:00:00+00:00", {"value": 20.0}),
        Bar("2024-03-31T00:00:00+00:00", {"value": 5.0}),
    ]
    assert earnings.seasonal_changes(multi) == [(datetime(2024, 3, 31, tzinfo=UTC).date(), 3.0)]

    with pytest.raises(ValueError, match="at least 2"):
        earnings.surprise(bars, window=1)


def test_at_release_and_release_bars_use_only_filings_known_at_the_event():
    import pytest

    from open_familyoffice.store.store import KNOWN, Bar

    eps_vals = [1.0, 1.0, 1.0, 1.0, 1.1, 1.3, 1.2, 1.5, 1.3, 1.7, 1.5, 2.1, 2.3]
    bars = _quarter_series(eps_vals)
    # Q1 2024 ends 2024-03-31; original filing KNOWN is 2024-05-01T00:00:00+00:00.
    # 8-K Item 2.02 accepted 2024-05-01 after close -> reacting close 2024-05-02 16:00 EDT.
    rel_time = datetime(2024, 5, 1, 20, 30, tzinfo=UTC)
    react_ts = earnings.first_close(rel_time)
    release = Bar(rel_time.isoformat(), {"8-K 2.02": 1.0, EARNINGS_CLOSE: react_ts})

    # Convert bars to raw records and add:
    # - a restatement of Q1 2023 filed in 2025 (MUST NOT leak into the May 2024 release!),
    # - a future Q2 2024 filing filed in Aug 2024 (MUST NOT leak into the May 2024 release!).
    records = [
        {"time": b.time, "values": b.values, "seen_at": "2026-01-01T00:00:00+00:00"} for b in bars
    ]
    records.append(
        {
            "time": "2023-03-31T00:00:00+00:00",
            "values": {"value": 99.0, KNOWN: datetime(2025, 5, 1, tzinfo=UTC).timestamp()},
            "seen_at": "2026-01-01T00:00:00+00:00",
        }
    )
    records.append(
        {
            "time": "2024-06-30T00:00:00+00:00",
            "values": {"value": 50.0, KNOWN: datetime(2024, 8, 1, tzinfo=UTC).timestamp()},
            "seen_at": "2026-01-01T00:00:00+00:00",
        }
    )

    pit = earnings.at_release(release, records)
    assert pit is not None and pit["change"] == pytest.approx(1.0)
    # Non-2.02 bar, missing close, empty records, or stale release (>120d) -> None.
    assert earnings.at_release(Bar(rel_time.isoformat(), {"8-K 2.01": 1.0}), records) is None
    assert earnings.at_release(Bar(rel_time.isoformat(), {"8-K 2.02": 1.0}), records) is None
    assert earnings.at_release(release, []) is None
    stale_rel = Bar(
        "2024-12-15T20:30:00+00:00",
        {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2024-12-16")},
    )
    assert earnings.at_release(stale_rel, records[:-1]) is None

    # release_bars:
    # - release with 10-Q already known -> stamped at reacting close.
    # - duplicate 8-K for same quarter -> ignored.
    # - release whose 10-Q is filed 2 days AFTER reacting close -> stamped at KNOWN (no backdate).
    q2_known = datetime(2024, 8, 5, tzinfo=UTC).timestamp()
    bars_plus = [*bars, Bar("2024-06-30T00:00:00+00:00", {"value": 2.7, KNOWN: q2_known})]
    rel_dup = Bar(
        "2024-05-03T12:00:00+00:00",
        {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2024-05-03")},
    )
    rel_q2 = Bar(
        "2024-08-01T20:30:00+00:00",
        {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2024-08-02")},
    )
    rel_old = Bar(
        "2021-05-01T20:30:00+00:00",
        {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2021-05-03")},
    )
    rel_no_close = Bar("2024-05-01T20:30:00+00:00", {"8-K 2.02": 1.0})
    rel_same_day = Bar(
        "2024-06-30T20:30:00+00:00",
        {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2024-07-01")},
    )
    # Same-day release on 2024-06-30 must not match Q2 2024 (0 days after quarter end).
    bars_no_q1 = [b for b in bars_plus if b.time[:10] != "2024-03-31"]
    assert earnings.release_bars([rel_same_day], bars_no_q1) == []
    got = earnings.release_bars([rel_no_close, rel_old, release, rel_dup, rel_q2], bars_plus)
    assert len(got) == 2
    assert got[0].time == datetime.fromtimestamp(react_ts, tz=UTC).isoformat()
    assert got[0].values["change"] == pytest.approx(1.0)
    assert got[1].time == datetime.fromtimestamp(q2_known, tz=UTC).isoformat()
    assert got[1].values["change"] == pytest.approx(1.0)  # 2.7 - 1.7


def _release(day: str):
    from open_familyoffice.store.store import Bar

    return Bar(f"{day}T13:00:00+00:00", {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close(day)})


def test_a_release_never_takes_the_quarter_before_the_one_it_reports():
    import pytest

    from open_familyoffice.store.store import KNOWN

    # Each 10-Q is known 31 days after its quarter, and each 8-K comes 20 days after it (#4916).
    # No release used Q4 2021, which ended 110 days before the first one.
    eps = _quarter_series([1.0, 1.0, 1.0, 1.0, 1.1, 1.3, 1.6, 2.0])
    chain = [_release(day) for day in ("2022-04-20", "2022-07-20", "2022-10-20", "2023-01-20")]
    got = earnings.release_bars(chain, eps)
    # Each release shows its own quarter's change, when that quarter's 10-Q is known.
    assert [b.time[:10] for b in got] == ["2022-05-01", "2022-07-31", "2022-10-31", "2023-01-31"]
    assert [b.values["change"] for b in got] == pytest.approx([0.1, 0.3, 0.6, 1.0])

    # The bars known on each day are the same ones: a release with no 10-Q yet has none.
    for k, release in enumerate(chain):
        react = release.values[EARNINGS_CLOSE]
        seen = [b for b in eps if b.values[KNOWN] <= react]
        assert earnings.release_bars(chain[: k + 1], seen) == got[:k]


def test_a_release_takes_the_latest_quarter_within_90_days():
    eps = _quarter_series([1.0, 1.0, 1.0, 1.0, 1.1])  # Q1 2022 ends on 2022-03-31
    assert len(earnings.release_bars([_release("2022-06-29")], eps)) == 1  # 90 days after it
    assert earnings.release_bars([_release("2022-06-30")], eps) == []  # 91 days after it

    # Two quarters are inside the 90 days when one is short. The later one is the one reported,
    # although only the earlier one is filed at the release.
    from open_familyoffice.store.store import KNOWN, Bar

    late = datetime(2022, 7, 20, tzinfo=UTC).timestamp()
    short = [
        Bar("2021-06-20T00:00:00+00:00", {"value": 1.0, KNOWN: 0.0}),
        *eps,
        Bar("2022-06-20T00:00:00+00:00", {"value": 3.0, KNOWN: late}),
    ]
    (bar,) = earnings.release_bars([_release("2022-06-28")], short)
    assert bar.time[:10] == "2022-07-20"
    assert bar.values["change"] == 2.0


def test_declarative_pead_rule_holds_extreme_sue_from_reacting_close(tmp_path):
    import pytest

    from open_familyoffice import strategies
    from open_familyoffice.data.markets.actions import basis
    from open_familyoffice.evaluation import harness
    from open_familyoffice.rules import expr, spec
    from open_familyoffice.store.store import Bar, Store
    from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

    rule = {
        "score": expr.parse("earnings(sue)"),
        "sizing": {"weights": "equal", "side": "long_short", "top": "top"},
    }
    params = {"top": 1}
    checked_rule = spec.check(rule, params)
    assert spec.earnings_fields(checked_rule) == {"sue"}
    with pytest.raises(spec.SpecError, match=r"earnings\.field: one of change, sue"):
        spec.node({"earnings": {"field": "bogus"}}, params, "score")

    ds = {
        k: Dataset(k, k, "D", "p", "https://example.org/", "free", ("daily",), "free", "raw")
        for k in ("prices", "sec-edgar", "sec-xbrl")
    }
    tickers = {
        "HI": Ticker(
            "HI",
            "HI",
            "equities",
            "X",
            True,
            "USD",
            (Source("prices", "HI"), Source("sec-edgar", "1"), Source("sec-xbrl", "1")),
        ),
        "LO": Ticker(
            "LO",
            "LO",
            "equities",
            "X",
            True,
            "USD",
            (Source("prices", "LO"), Source("sec-edgar", "2"), Source("sec-xbrl", "2")),
        ),
        "NO_SEC": Ticker("NO_SEC", "N", "equities", "X", True, "USD", (Source("prices", "N"),)),
    }
    s = Strategy("pead", "PEAD", "D", "daily", "live", ("HI", "LO", "NO_SEC"), (), params,
                 rule=checked_rule)  # fmt: skip
    reg = Registry(ds, tickers, {"pead": s}, {})

    # Verify strategies.filed pulls both sec-edgar/<cik> and sec-xbrl/<cik>.eps_diluted_q
    # without duplicating eps_diluted_q if the rule also references filed(eps_diluted_q).
    needed = strategies.filed(reg, s)
    assert Source("sec-edgar", "1") in needed and Source("sec-xbrl", "1.eps_diluted_q") in needed
    s_both = Strategy(
        "pead2",
        "P2",
        "D",
        "daily",
        "live",
        ("HI",),
        (),
        params,
        rule=spec.check(
            {
                "score": {
                    "difference": {
                        "a": {"earnings": {"field": "sue"}},
                        "b": {"filed": {"field": "eps_diluted_q"}},
                    }
                },
                "sizing": {"weights": "equal", "side": "long"},
            },
            params,
        ),
    )
    needed_both = strategies.filed(reg, s_both)
    assert needed_both.count(Source("sec-xbrl", "1.eps_diluted_q")) == 1

    store = Store(tmp_path)
    base_eps = [1.0, 1.0, 1.0, 1.0, 1.1, 1.3, 1.2, 1.5, 1.3, 1.7, 1.5, 2.1]
    hi_eps = _quarter_series([*base_eps, 3.0])  # big positive surprise (+1.7)
    lo_eps = _quarter_series([*base_eps, 0.3])  # big negative surprise (-1.0)
    # 8-K accepted 2024-05-01 20:30 UTC -> reacting close is 2024-05-02 16:00 EDT (20:00 UTC).
    rel_bar = Bar(
        "2024-05-01T20:30:00+00:00",
        {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2024-05-02")},
    )
    seen = datetime(2026, 1, 1, tzinfo=UTC)
    store.record(Source("sec-edgar", "1"), [rel_bar], datetime(2024, 5, 1, 20, 30, tzinfo=UTC))
    store.record(Source("sec-edgar", "2"), [rel_bar], datetime(2024, 5, 1, 20, 30, tzinfo=UTC))
    store.record(Source("sec-xbrl", "1.eps_diluted_q"), hi_eps, seen)
    store.record(Source("sec-xbrl", "2.eps_diluted_q"), lo_eps, seen)
    for sym in ("HI", "LO", "N"):
        px = [
            Bar("2024-05-01T04:00:00+00:00", {"Close": 100.0}),
            Bar("2024-05-02T04:00:00+00:00", {"Close": 102.0}),
        ]
        store.record(Source("prices", sym), px, datetime(2024, 5, 1, 0, tzinfo=UTC))

    records = strategies.records(reg, store, [s])
    targets = strategies.targets_for(s)
    assert targets is not None
    policy = harness.strategy_policy(reg, s, records, targets, feed=basis)

    # Before the 8-K acceptance (May 1 04:00 UTC): no release yet -> flat.
    assert policy(datetime(2024, 5, 1, 4, tzinfo=UTC), {}) == {}
    # At the reacting close day (May 2 04:00 UTC): 8-K and XBRL both known -> long HI, short LO!
    assert policy(datetime(2024, 5, 2, 4, tzinfo=UTC), {}) == {"HI": 0.5, "LO": -0.5}


def test_data_earnings_caches_and_invalidates_on_list_change(monkeypatch):
    from open_familyoffice import strategies
    from open_familyoffice.store.store import KNOWN, Bar
    from open_familyoffice.units import Dataset, Registry, Source, Ticker

    ds = {
        k: Dataset(k, k, "D", "p", "https://example.org/", "free", ("daily",), "free", "raw")
        for k in ("prices", "sec-edgar", "sec-xbrl")
    }
    tickers = {
        "HI": Ticker(
            "HI",
            "HI",
            "equities",
            "X",
            True,
            "USD",
            (Source("prices", "HI"), Source("sec-edgar", "1"), Source("sec-xbrl", "1")),
        ),
        "ONLY_EDGAR": Ticker(
            "ONLY_EDGAR",
            "OE",
            "equities",
            "X",
            True,
            "USD",
            (Source("prices", "HI"), Source("sec-edgar", "1")),
        ),
    }
    reg = Registry(ds, tickers, {}, {})
    edgar_src = Source("sec-edgar", "1")
    xbrl_src = Source("sec-xbrl", "1.eps_diluted_q")

    calls = 0
    real_release_bars = earnings.release_bars

    def counted(edgar_bars, eps_bars, window=earnings.SUE_WINDOW):
        nonlocal calls
        calls += 1
        return real_release_bars(edgar_bars, eps_bars, window)

    monkeypatch.setattr(earnings, "release_bars", counted)

    base_eps = [1.0, 1.0, 1.0, 1.0, 1.1, 1.3, 1.2, 1.5, 1.3, 1.7, 1.5, 2.1]
    eps_list = _quarter_series([*base_eps, 3.0])
    rel1 = Bar(
        "2024-05-01T20:30:00+00:00",
        {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2024-05-02")},
    )
    rel_list = [rel1]

    # Missing either SEC source, or empty releases/eps, short-circuits without calling release_bars.
    assert (
        strategies.Data(
            reg, {edgar_src: rel_list, Source("sec-xbrl", "None.eps_diluted_q"): eps_list}
        ).earnings("ONLY_EDGAR", "sue")
        == []
    )
    assert strategies.Data(reg, {edgar_src: [], xbrl_src: eps_list}).earnings("HI", "sue") == []
    assert strategies.Data(reg, {edgar_src: rel_list, xbrl_src: []}).earnings("HI", "sue") == []
    assert calls == 0

    # Cache hit across repeated reads of both fields on unchanged lists.
    cache: strategies.EarningsCache = {}
    series = {edgar_src: rel_list, xbrl_src: eps_list}
    data1 = strategies.Data(reg, series, _earnings=cache)
    sue1 = data1.earnings("HI", "sue")
    chg1 = data1.earnings("HI", "change")
    assert calls == 1
    assert len(sue1) == 1 and len(chg1) == 1
    assert sue1[0].time == datetime.fromtimestamp(_close("2024-05-02"), tz=UTC).isoformat()
    # Second Data instance sharing the cache reuses the exact cached list object.
    data2 = strategies.Data(reg, series, _earnings=cache)
    assert data2.earnings("HI", "sue") is sue1
    assert data2.earnings("HI", "change") is chg1
    assert calls == 1
    assert data1 == strategies.Data(reg, series)
    assert "_earnings" not in repr(data1)

    # Appending to releases in place invalidates by length.
    rel2 = Bar(
        "2024-08-01T20:30:00+00:00",
        {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2024-08-02")},
    )
    rel_list.append(rel2)
    assert data2.earnings("HI", "sue") is not sue1
    assert calls == 2

    # Replacing releases with a new list of the same length invalidates by identity.
    series[edgar_src] = list(rel_list)
    data2.earnings("HI", "sue")
    assert calls == 3

    # Appending to eps in place invalidates by length.
    q2_known = datetime(2024, 8, 5, tzinfo=UTC).timestamp()
    eps_list.append(Bar("2024-06-30T00:00:00+00:00", {"value": 2.7, KNOWN: q2_known}))
    sue4 = data2.earnings("HI", "sue")
    assert calls == 4
    assert len(sue4) == 2

    # Replacing eps with a new list of the same length (for example, a restatement) invalidates.
    revised = list(eps_list)
    revised[-1] = Bar("2024-06-30T00:00:00+00:00", {"value": 3.5, KNOWN: q2_known})
    series[xbrl_src] = revised
    sue5 = data2.earnings("HI", "sue")
    assert calls == 5
    assert sue5[-1].values["value"] > sue4[-1].values["value"]


def test_strategy_policy_reuses_earnings_cache_across_bars(tmp_path, monkeypatch):
    from open_familyoffice import strategies
    from open_familyoffice.data.markets.actions import basis
    from open_familyoffice.evaluation import harness
    from open_familyoffice.rules import expr, spec
    from open_familyoffice.store.store import Bar, Store
    from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

    rule = spec.check(
        {
            "score": expr.parse("earnings(sue)"),
            "sizing": {"weights": "equal", "side": "long", "top": "top"},
        },
        {"top": 1},
    )
    ds = {
        k: Dataset(k, k, "D", "p", "https://example.org/", "free", ("daily",), "free", "raw")
        for k in ("prices", "sec-edgar", "sec-xbrl")
    }
    tickers = {
        "HI": Ticker(
            "HI",
            "HI",
            "equities",
            "X",
            True,
            "USD",
            (Source("prices", "HI"), Source("sec-edgar", "1"), Source("sec-xbrl", "1")),
        ),
        "ONLY_EDGAR": Ticker(
            "ONLY_EDGAR",
            "OE",
            "equities",
            "X",
            True,
            "USD",
            (Source("prices", "HI"), Source("sec-edgar", "1")),
        ),
    }
    s = Strategy("pead", "PEAD", "D", "daily", "live", ("HI",), (), {"top": 1}, rule=rule)
    reg = Registry(ds, tickers, {"pead": s}, {})
    store = Store(tmp_path)
    base_eps = [1.0, 1.0, 1.0, 1.0, 1.1, 1.3, 1.2, 1.5, 1.3, 1.7, 1.5, 2.1]
    hi_eps = _quarter_series([*base_eps, 3.0])
    rel_bar = Bar(
        "2024-05-01T20:30:00+00:00",
        {"8-K 2.02": 1.0, EARNINGS_CLOSE: _close("2024-05-02")},
    )
    seen = datetime(2026, 1, 1, tzinfo=UTC)
    store.record(Source("sec-edgar", "1"), [rel_bar], datetime(2024, 5, 1, 20, 30, tzinfo=UTC))
    store.record(Source("sec-xbrl", "1.eps_diluted_q"), hi_eps, seen)
    store.record(
        Source("prices", "HI"),
        [
            Bar("2024-05-02T04:00:00+00:00", {"Close": 100.0}),
            Bar("2024-05-03T04:00:00+00:00", {"Close": 101.0}),
        ],
        datetime(2024, 5, 1, 0, tzinfo=UTC),
    )

    calls = 0
    real_release_bars = earnings.release_bars

    def counted(edgar_bars, eps_bars, window=earnings.SUE_WINDOW):
        nonlocal calls
        calls += 1
        return real_release_bars(edgar_bars, eps_bars, window)

    monkeypatch.setattr(earnings, "release_bars", counted)

    records = strategies.records(reg, store, [s])
    targets = strategies.targets_for(s)
    assert targets is not None
    policy = harness.strategy_policy(reg, s, records, targets, feed=basis)

    assert policy(datetime(2024, 5, 2, 4, tzinfo=UTC), {}) == {"HI": 1.0}
    assert policy(datetime(2024, 5, 3, 4, tzinfo=UTC), {}) == {"HI": 1.0}
    assert calls == 1
