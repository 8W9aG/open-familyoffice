"""Spun-off companies' Yahoo prices, keyed by CIK, for the survivors only (#889)."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from click.testing import CliRunner

from open_familyoffice.data.filings import spincos
from open_familyoffice.data.filings.spinoffs import DISTRIBUTION, REGISTRATION, SPINCO
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

DAY = datetime(2025, 2, 21, tzinfo=UTC)  # the distribution date
NOW = datetime(2026, 11, 30, tzinfo=UTC)
INLINE = (b'<ix:nonNumeric name="dei:TradingSymbol" contextRef="c-1">'
          b'<span style="x">sndk</span></ix:nonNumeric>')  # fmt: skip
INSTANCE = b"<xbrl><dei:TradingSymbol contextRef='D'> BRK.B </dei:TradingSymbol></xbrl>"


def _page(forms, xbrl=None):
    n = len(forms)
    return {"form": list(forms), "isXBRL": xbrl or [1] * n,
            "acceptanceDateTime": [f"2025-0{i + 3}-01T16:00:00.000Z" for i in range(n)],
            "accessionNumber": [f"0000000001-25-00000{i}" for i in range(n)],
            "primaryDocument": [f"doc{i}.htm" for i in range(n)]}  # fmt: skip


class FakeSec:
    """The SEC's files for a few spincos, by the end of each URL."""

    def __init__(self, files):
        self.files, self.asked = files, []

    def __call__(self, url):
        self.asked.append(url)
        found = [v for k, v in self.files.items() if url.endswith(k)]
        assert len(found) == 1, url
        return found[0] if isinstance(found[0], bytes) else found[0].encode()


def _filer(cik, page, documents, older=None):
    main = {"filings": {"recent": page}}
    files = {f"/CIK{cik:010d}.json": json.dumps(main)}
    if older:
        main["filings"]["files"] = [{"name": f"CIK{cik:010d}-1.json"}]
        files = {f"/CIK{cik:010d}.json": json.dumps(main),
                 f"/CIK{cik:010d}-1.json": json.dumps(older)}  # fmt: skip
    for name, body in documents.items():
        files[f"/{cik}/{name}"] = body
    return files


# Finding the ticker as filed


def test_the_periodic_filings_are_10_k_and_10_q_with_xbrl_in_time_order():
    page = _page(["10-Q", "8-K", "10-K", "10-Q"], xbrl=[1, 1, 1, 0])
    page["acceptanceDateTime"][0] = "2025-09-01T16:00:00.000Z"
    found = spincos.periodic([page])
    assert found == [("2025-05-01T16:00:00+00:00", "0000000001-25-000002", "doc2.htm"),
                     ("2025-09-01T16:00:00+00:00", "0000000001-25-000000", "doc0.htm")]  # fmt: skip


def test_a_ticker_is_read_from_inline_xbrl_or_an_instance_in_yahoo_s_form():
    assert spincos.ticker_in(INLINE) == "SNDK"
    assert spincos.ticker_in(INSTANCE) == "BRK-B"
    assert spincos.ticker_in(b"<p>No tag here.</p>") is None
    assert spincos.ticker_in(b"\xff\xfe" + INLINE) == "SNDK"  # bytes that aren't UTF-8


def test_the_instances_leave_out_linkbases_and_the_summary():
    names = ["a.htm", "a.xml", "a_cal.xml", "a_def.xml", "a_lab.xml", "a_pre.xml",
             "FilingSummary.xml", "a.xsd"]  # fmt: skip
    assert spincos.instances(names) == ["a.xml"]


def test_the_symbol_comes_from_the_first_filing_that_tags_one():
    page = _page(["10-Q", "10-K"])
    names = ["doc0.htm", "x_lab.xml", "w.xml", "x.xml"]
    listing = {"directory": {"item": [{"name": n} for n in names]}}
    sec = FakeSec(_filer(9, page, {"000000000125000000/doc0.htm": b"<p>untagged</p>",
                                   "000000000125000000/index.json": json.dumps(listing),
                                   "000000000125000000/w.xml": b"<xbrl/>",
                                   "000000000125000000/x.xml": INSTANCE}))  # fmt: skip
    assert spincos.symbol(9, sec) == "BRK-B"
    assert not any(u.endswith("x_lab.xml") for u in sec.asked)
    assert not any("000000000125000001" in u for u in sec.asked)  # found in the first


def test_the_symbol_reads_older_pages_and_stops_after_its_tries():
    page = _page(["8-K"])
    older = _page(["10-Q"] * 4)
    docs = {f"00000000012500000{i}/doc{i}.htm": b"<p>untagged</p>" for i in range(4)}
    docs |= {f"00000000012500000{i}/index.json": json.dumps({"directory": {"item": []}})
             for i in range(4)}  # fmt: skip
    docs["000000000125000003/doc3.htm"] = INLINE  # the fourth: past the tries
    sec = FakeSec(_filer(9, page, docs, older))
    assert spincos.symbol(9, sec) is None
    assert sum(u.endswith("index.json") for u in sec.asked) == spincos.TRIES
    docs["000000000125000001/doc1.htm"] = INLINE
    assert spincos.symbol(9, FakeSec(_filer(9, page, docs, older))) == "SNDK"


# The distribution dates and the prices


def _event(cik, when, **values):
    return Bar(when, {SPINCO: float(cik), REGISTRATION: 1.0, **values})


def test_each_spinco_s_distribution_date_is_its_latest_stated_one():
    day = DAY.timestamp()
    events = [_event(1, "2025-01-01T00:00:00+00:00", **{DISTRIBUTION: day - 86_400}),
              _event(1, "2025-01-02T00:00:00+00:00", **{DISTRIBUTION: day}),
              _event(1, "2025-01-03T00:00:00+00:00"),  # an amendment that states none
              _event(2, "2025-01-04T00:00:00+00:00")]  # fmt: skip
    assert spincos.distributions(events) == {1: day, 2: None}


def _bars(start, days=3):
    return [Bar((start + timedelta(days=i)).isoformat(), {"Close": 10.0 + i})
            for i in range(days)]  # fmt: skip


def test_prices_are_kept_only_when_they_start_near_the_distribution():
    near = _bars(DAY + spincos.WINDOW)
    assert spincos.prices("SNDK", DAY.timestamp(), lambda t: near) == (near, spincos.KEPT)
    early = _bars(DAY - spincos.WINDOW)
    assert spincos.prices("SNDK", DAY.timestamp(), lambda t: early) == (early, spincos.KEPT)
    late = _bars(DAY + spincos.WINDOW + timedelta(days=1))
    assert spincos.prices("SNDK", DAY.timestamp(), lambda t: late) == ([], spincos.MISMATCH)
    old = _bars(DAY - spincos.WINDOW - timedelta(days=1))
    assert spincos.prices("SNDK", DAY.timestamp(), lambda t: old) == ([], spincos.MISMATCH)
    assert spincos.prices("SNDK", DAY.timestamp(), lambda t: []) == ([], spincos.NO_PRICES)


# The pull


def _world(tmp_path):
    store = Store(tmp_path)
    day = DAY.timestamp()
    events = [
        _event(1, "2025-01-01T00:00:00+00:00", **{DISTRIBUTION: day}),  # kept
        _event(2, "2025-01-02T00:00:00+00:00"),  # no date
        _event(6, "2025-01-02T00:00:01+00:00"),  # no date
        _event(3, "2025-01-03T00:00:00+00:00", **{DISTRIBUTION: day}),  # no ticker
        _event(4, "2025-01-04T00:00:00+00:00", **{DISTRIBUTION: day}),  # no prices
        _event(5, "2025-01-05T00:00:00+00:00", **{DISTRIBUTION: day}),
    ]  # mismatch
    store.record(Source("sec-edgar", "spin-offs"), events, NOW)
    files = {}
    for cik, body in ((1, INLINE), (3, b"<p>untagged</p>"), (4, b"<p>A</p>"), (5, b"<p>B</p>")):
        tagged = body.replace(b"<p>A</p>", INLINE.replace(b"sndk", b"gone"))
        tagged = tagged.replace(b"<p>B</p>", INLINE.replace(b"sndk", b"reused"))
        files |= _filer(
            cik,
            _page(["10-K"]),
            {
                "000000000125000000/doc0.htm": tagged,
                "000000000125000000/index.json": json.dumps({"directory": {"item": []}}),
            },
        )
    yahoo = {"SNDK": _bars(DAY), "REUSED": _bars(DAY + timedelta(days=900))}
    return store, FakeSec(files), lambda t: yahoo.get(t, [])


def test_the_pull_records_the_survivors_by_cik_and_counts_each_outcome(tmp_path):
    store, sec, history = _world(tmp_path)
    outcomes = spincos.pull(store, sec, history, NOW)
    assert outcomes == {spincos.KEPT: 1, spincos.NO_DATE: 2, spincos.NO_TICKER: 1,
                        spincos.NO_PRICES: 1, spincos.MISMATCH: 1}  # fmt: skip
    assert store.bars(Source(spincos.DATASET, "1")) == _bars(DAY)
    for cik in "23456":
        assert store.bars(Source(spincos.DATASET, cik)) == []


def test_a_spinco_that_yahoo_drops_takes_alpha_vantage_s_bars(tmp_path):
    store, sec, history = _world(tmp_path)
    found = {"GONE": _bars(DAY), "REUSED": _bars(DAY + timedelta(days=900))}
    outcomes = spincos.pull(store, sec, history, NOW, lambda t: found.get(t, []))
    assert outcomes == {spincos.KEPT: 1, spincos.KEPT_DELISTED: 1, spincos.NO_DATE: 2,
                        spincos.NO_TICKER: 1, spincos.MISMATCH: 1}  # fmt: skip
    assert store.bars(Source(spincos.DATASET, "1")) == _bars(DAY)  # Yahoo's, where it has them
    assert store.bars(Source(spincos.DELISTED, "1")) == []
    assert store.bars(Source(spincos.DELISTED, "4")) == _bars(DAY)
    assert store.bars(Source(spincos.DATASET, "4")) == []
    none = spincos.pull(Store(tmp_path / "b"), *_world(tmp_path / "b")[1:], NOW, lambda t: [])
    assert none[spincos.NO_PRICES] == none[spincos.MISMATCH] == 1  # Yahoo's reasons stay


def test_the_command_pulls_through_the_sec_and_yahoo(tmp_path, monkeypatch):
    from open_familyoffice import cli
    from open_familyoffice.data.markets import fetchers

    store, sec, _ = _world(tmp_path)
    monkeypatch.setattr(fetchers, "_sec", sec)
    monkeypatch.setattr("open_familyoffice.data.filings.spinoffs.time.sleep", lambda _s: None)
    asked = []
    monkeypatch.setattr(fetchers, "yahoo", lambda t, h, last: asked.append((t, h, last)) or [])
    result = CliRunner().invoke(cli.main, ["spinco-prices", "--store", str(tmp_path)])
    assert result.exit_code == 0, result.output
    # Yahoo has nothing here, so every spinco with a ticker has no prices.
    assert result.output.splitlines() == ["no distribution date: 2", "no prices: 3",
                                          "no ticker: 1"]  # fmt: skip
    assert ("SNDK", "daily", None) in asked
    asked_av = []

    def skipped(t, h, last):
        asked_av.append(t)
        raise fetchers.FetchSkipped("no key")

    monkeypatch.setattr(fetchers, "alpha_vantage_prices", skipped)
    again = CliRunner().invoke(cli.main, ["spinco-prices", "--store", str(tmp_path)])
    assert again.output.splitlines() == result.output.splitlines()  # no key: as Yahoo alone
    assert "SNDK" in asked_av


def test_the_modal_function_runs_the_command_on_the_volume_then_commits(monkeypatch):
    from open_familyoffice import cli
    from tests.test_modal_app import _app

    modal_app, calls = _app(), []
    monkeypatch.setattr(cli.spinco_prices, "callback", lambda *a: calls.append(("run", a)))
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append(("commit",)))
    modal_app.tick.local("pull-spinco-prices")
    assert calls == [("run", (Path("/data"),)), ("commit",)]


def test_periodic_and_pull_skip_missing_timestamps_and_http_errors(tmp_path):
    import urllib.error

    from open_familyoffice.data.markets import fetchers

    assert fetchers.BACKFILL[spincos.DATASET] == timedelta(days=1)
    assert fetchers.BACKFILL["sec-edgar"] == timedelta(0)
    page = _page(["10-K", "10-Q"])
    page["acceptanceDateTime"][0] = ""
    assert len(spincos.periodic([page])) == 1

    store, sec, history = _world(tmp_path)

    def flaky(url):
        if "CIK0000000001" in url:
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        return sec(url)

    outcomes = spincos.pull(store, flaky, history, NOW)
    assert outcomes[spincos.NO_TICKER] == 2 and spincos.KEPT not in outcomes


def test_the_command_pulls_spin_offs_first_when_missing(tmp_path, monkeypatch):
    from open_familyoffice import cli
    from open_familyoffice.data.markets import fetchers

    pulled = []
    ev = _event(2, "2025-01-01T00:00:00+00:00")
    monkeypatch.setattr(
        fetchers, "sec_edgar", lambda sym, h, last: pulled.append((sym, h, last)) or [ev]
    )
    result = CliRunner().invoke(cli.main, ["spinco-prices", "--store", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert pulled == [("spin-offs", "daily", None)]
    assert "spin-offs: 1 new filings" in result.output
    assert "no distribution date: 1" in result.output


def _form10_world(cik, ticker_body, form10_docs, older_form10=None):
    """Build fake SEC submissions containing both 10-K (XBRL ticker) and Form 10 filings."""
    recent = {
        "form": ["10-12B", "10-12B/A", "10-K"],
        "isXBRL": [0, 0, 1],
        "acceptanceDateTime": [
            "2025-01-10T16:00:00.000Z",
            "2025-02-01T16:00:00.000Z",
            "2025-03-01T16:00:00.000Z",
        ],
        "accessionNumber": [
            "0000000001-25-000001",
            "0000000001-25-000002",
            "0000000001-25-000003",
        ],
        "primaryDocument": ["f10.htm", "f10a.htm", "k10.htm"],
    }
    docs = {
        "000000000125000003/k10.htm": ticker_body,
        "000000000125000003/index.json": json.dumps({"directory": {"item": []}}),
    }
    for acc_folder, body in form10_docs.items():
        docs[f"{acc_folder}/index.json"] = json.dumps(
            {"directory": {"item": [{"name": "ex99-1.htm"}]}}
        )
        docs[f"{acc_folder}/ex99-1.htm"] = body
    return FakeSec(_filer(cik, recent, docs, older_form10))


def test_fetch_reads_submissions_once_enforces_window_and_skips_form10_on_incremental():
    import urllib.error

    from open_familyoffice.data.markets import fetchers

    assert spincos.DATASET in fetchers.FETCHERS
    with pytest.raises(ValueError, match="numeric CIK"):
        spincos.fetch("AAPL", "daily", None, lambda _u: b"", lambda _t, _h, _l: [])

    spin_text = b"The spin-off distribution date will be February 21, 2025."
    sec = _form10_world(
        1,
        INLINE,
        {
            "000000000125000001": b"Earlier filing not needed.",
            "000000000125000002": spin_text,
        },
    )
    calls: list[tuple[str, str, str | None]] = []
    near = _bars(DAY)

    def history(ticker, horizon, last):
        calls.append((ticker, horizon, last))
        return near

    # Full pull reads CIK JSON once, checks newest Form 10 only, and keeps matching bars.
    assert spincos.fetch("1", "daily", None, sec, history) == near
    assert sum(u.endswith("CIK0000000001.json") for u in sec.asked) == 1
    assert not any("000000000125000001" in u for u in sec.asked)
    assert calls == [("SNDK", "daily", None)]

    # Reused symbol starting past the 45-day window is rejected.
    far = _bars(DAY + timedelta(days=90))
    assert spincos.fetch("1", "daily", None, sec, lambda _t, _h, _l: far) == []

    # Incremental pull skips Form 10 reads and forwards last to Yahoo.
    sec_inc = _form10_world(1, INLINE, {})
    inc_calls: list[tuple[str, str, str | None]] = []
    got = spincos.fetch(
        "1",
        "daily",
        "2025-02-22T00:00:00+00:00",
        sec_inc,
        lambda t, h, last: inc_calls.append((t, h, last)) or near[-1:],
    )
    assert got == near[-1:]
    assert inc_calls == [("SNDK", "daily", "2025-02-22T00:00:00+00:00")]
    assert not any("000000000125000002" in u for u in sec_inc.asked)

    # Amendment with date but no spin-off wording falls back to an earlier Form 10 to confirm.
    sec_split = _form10_world(
        1,
        INLINE,
        {
            "000000000125000001": b"This is a spin-off distribution.",
            "000000000125000002": b"The distribution date is February 21, 2025.",
        },
    )
    assert spincos.fetch("1", "daily", None, sec_split, lambda _t, _h, _l: near) == near

    # A Form 10 with a distribution date but no spin-off wording is ignored.
    sec_not_spin = _form10_world(
        1,
        INLINE,
        {
            "000000000125000001": b"Ordinary registration statement.",
            "000000000125000002": b"The distribution date is February 21, 2025.",
        },
    )
    assert spincos.fetch("1", "daily", None, sec_not_spin, history) == []

    # Malformed accession, primary document, and instance filenames are rejected.
    bad_acc = _page(["10-K"])
    bad_acc["accessionNumber"][0] = "../escape"
    with pytest.raises(ValueError, match="unexpected SEC accession"):
        spincos.symbol(9, FakeSec(_filer(9, bad_acc, {})))
    bad_doc = _page(["10-K"])
    bad_doc["primaryDocument"][0] = "../escape.htm"
    with pytest.raises(ValueError, match="unexpected SEC document"):
        spincos.symbol(9, FakeSec(_filer(9, bad_doc, {})))
    bad_inst = {"directory": {"item": [{"name": "../escape.xml"}]}}
    with pytest.raises(ValueError, match="unexpected SEC document"):
        spincos.symbol(
            9,
            FakeSec(
                _filer(
                    9,
                    _page(["10-K"]),
                    {
                        "000000000125000000/doc0.htm": b"<p>untagged</p>",
                        "000000000125000000/index.json": json.dumps(bad_inst),
                    },
                )
            ),
        )

    # Missing ticker, missing distribution date, and HTTP errors return [].
    sec_no_ticker = _form10_world(1, b"<p>no tag</p>", {"000000000125000002": spin_text})
    assert spincos.fetch("1", "daily", None, sec_no_ticker, history) == []
    sec_no_date = _form10_world(
        1, INLINE, {"000000000125000001": b"no date", "000000000125000002": b"still none"}
    )
    assert spincos.fetch("1", "daily", None, sec_no_date, history) == []

    def err_404(url):
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

    assert spincos.fetch("1", "daily", None, err_404, history) == []
