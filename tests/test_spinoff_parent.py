"""Parent CIK, parent 8-K events and spinco relative size (#880), offline on real excerpts."""

import json
import urllib.error
from datetime import UTC, date, datetime

import pytest

from open_familyoffice.data.filings import spinoffs
from open_familyoffice.data.filings.spinoffs import (
    AMENDMENT,
    ANNOUNCEMENT,
    COMPLETED,
    DISTRIBUTED,
    DISTRIBUTION,
    PARENT,
    RATIO,
    RECORD,
    REGISTRATION,
    RELATIVE_SIZE,
    SPINCO,
)
from open_familyoffice.spinoff import parent as spinoff_parent
from open_familyoffice.spinoff import size as spinoff_size
from open_familyoffice.store.store import Bar


def _day(text: str) -> float:
    return datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=UTC).timestamp()


# Real excerpts of the three cases named in #880.
SANDISK_F10 = (
    "Dear Western Digital Corporation Stockholder: In October 2023, we announced our plan to "
    "separate Western Digital Corporation’s (“WDC”) flash business pursuant to a spin-off "
    "transaction. The spin-off will be effected through a pro rata distribution of 80.1% of "
    "the outstanding shares of Spinco common stock to holders of WDC common stock. Each WDC "
    "stockholder will receive one-third (1/3) of one share of Spinco common stock for each "
    "share of WDC common stock held as of February 12, 2025, the record date for the "
    "distribution. We expect our common stock will be distributed by WDC to you on or about "
    "February 21, 2025, the distribution date. Unaudited Pro Forma Condensed Combined Balance "
    "Sheet (in millions) Total assets $ 13,890 $ 1,022 $ 235 $ 24 $ 15,171 LIABILITIES"
)
WDC_ANNOUNCE_8K = (
    "ITEM 7.01 Regulation FD On October 30, 2023, Western Digital Corporation issued a press "
    "release announcing that its board of directors authorized management to pursue a plan to "
    "spin-off the Company’s flash-based product segment from the remaining HDD business."
)
WDC_COMPLETE_8K = (
    "Item 2.01 Completion of Acquisition or Disposition of Assets. Effective as of 11:59 p.m. "
    "Pacific time on February 21, 2025 (the “Distribution Date”), the Company completed the "
    "Spin-Off through a pro rata distribution to holders of record as of February 12, 2025 "
    "(the “Record Date”), of one-third (1/3) of one share of Sandisk’s common stock, par value "
    "$0.01 per share (“Sandisk Common Stock”), for every one share of the Company Common Stock "
    "held by such Company stockholders."
)

HPE_F10 = (
    "Dear Hewlett-Packard Company Stockholder: In October 2014, Hewlett-Packard Company "
    "(“HP Co.”) announced plans to separate into two independent companies. HP Co. will "
    "distribute all of the shares of Hewlett Packard Enterprise common stock to HP Co. "
    "stockholders. Each HP Co. stockholder will receive one share of Hewlett Packard Enterprise "
    "common stock for every one share of HP Co. common stock held on October 21, 2015, the "
    "record date for the distribution. The distribution is expected to occur on November 1, 2015. "
    "Unaudited Pro Forma Combined Balance Sheet (in millions) Total assets $ 68,308 $ 11,084 "
    "$ 79,392 LIABILITIES AND EQUITY"
)
HP_ANNOUNCE_8K = (
    "Item 7.01 Regulation FD Disclosure. On October 6, 2014, Hewlett-Packard Company (“HP”) "
    "announced plans to separate into two new publicly traded companies, one doing business as "
    "Hewlett-Packard Enterprise."
)
HP_COMPLETE_8K = (
    "Item 2.01. Completion of the Acquisition or Disposition of Assets. Effective as of 12:01 "
    "a.m. Eastern time on November 1, 2015, pursuant to the SDA, HP Inc. completed the "
    "previously announced separation, accomplished by the distribution of the outstanding common "
    "stock of Hewlett Packard Enterprise to HP Inc. stockholders as of October 21, 2015, the "
    "record date for the distribution. HP Inc. stockholders received one share of Hewlett "
    "Packard Enterprise common stock for every one share of HP Inc. common stock held."
)

PROMUS_F10 = (
    "The Proxy Statement, dated April 25, 1995, of The Promus Companies Incorporated included "
    "herewith as Exhibit 99.1. Meeting of Stockholders of The Promus Companies Incorporated "
    '("Promus"). Each stockholder will receive one share of PHC Common Stock for every two '
    "shares of Promus Common Stock held. It is anticipated that the Promus Board will set a "
    "record date of approximately June 12, 1995. Spin-off distribution. On January 31, 1995, "
    "shares of PHC Common Stock will be issued to Embassy, distributed later. "
    "Summary Historical Financial Data (IN MILLIONS, EXCEPT PER SHARE AMOUNTS) "
    "Financial position Total assets(b)............................. 1,738.0 1,528.0 "
    "Total assets of continuing operations 1,595.0. "
    "Pro Forma Financial Data of PHC (IN MILLIONS) Average shares (in thousands) 51,405 "
    "Financial position Total assets.................................. $ 442.7 Long-term debt."
)
PROMUS_ANNOUNCE_8K = (
    'ITEM 5. Other Events. The Promus Companies Incorporated ("Promus") intends to distribute '
    "all outstanding shares of common stock of Promus Hotel Corporation on a one-for-two basis."
)
PROMUS_COMPLETE_8K = (
    "Item 2. Acquisition or Disposition of Assets. On June 30, 1995, The Promus Companies "
    "Incorporated distributed to the holders of Common Stock of record on June 21, 1995 "
    '(the "Record Date"), all of the outstanding common stock of its indirect wholly-owned '
    'subsidiary, Promus Hotel Corporation ("PHC"). The distribution was made in the form of '
    "a dividend of one share of the common stock of PHC for every two shares of Promus Common "
    "Stock held on the Record Date."
)


def _lookup_text() -> bytes:
    return (
        b"WESTERN DIGITAL CORP:0000106040:\n"
        b"HEWLETT PACKARD CO:0000047217:\n"
        b"PROMUS COMPANIES INC:0000858339:\n"
        b"GENERAL ELECTRIC CO:0000040545:\n"
        b"ENSIGN GROUP, INC:0001125376:\n"
        b"DUPLICATE CORP:0000000100:\n"
        b"DUPLICATE CORP:0000000200:\n"
        b"BAD LINE WITHOUT COLONS\n"
        b"NONNUMERIC:abc:\n"
        b":0000000999:\n"
    )


def _tickers_json() -> bytes:
    return json.dumps(
        {
            "0": {"cik_str": 106040, "ticker": "wdc", "title": "Western Digital Corp"},
            "1": {"cik_str": 200, "ticker": "DUP", "title": "Duplicate Corp"},
            "2": {"cik_str": 999999, "ticker": "ONLY", "title": "Ticker Only Co"},
            "3": {"cik_str": None, "ticker": "BAD"},
            "4": {"cik_str": 555, "ticker": ""},
        }
    ).encode()


def _page(*rows):
    return {
        "form": [r[0] for r in rows],
        "acceptanceDateTime": [r[1] for r in rows],
        "accessionNumber": [r[2] for r in rows],
        "primaryDocument": [r[3] for r in rows],
        "items": [r[4] for r in rows],
    }


def _facts(entries: list[dict]) -> dict:
    return {"facts": {"us-gaap": {"Assets": {"units": {"USD": entries}}}}}


def test_normalize_and_parse_edgar_lookup_tables():
    assert (
        spinoff_parent.normalize_name("The Promus Companies Incorporated") == "promus companies inc"
    )
    assert spinoff_parent.normalize_name("Hewlett-Packard Company") == "hewlett packard co"
    assert spinoff_parent.normalize_name("Acme Limited") == "acme ltd"
    assert spinoff_parent.normalize_name("Western Digital Corporation") == "western digital corp"
    assert spinoff_parent.normalize_name("   ---   ") == ""

    names = spinoff_parent.parse_cik_lookup(_lookup_text())
    assert names["western digital corp"] == {106040}
    assert names["hewlett packard co"] == {47217}
    assert names["promus companies inc"] == {858339}
    assert names["duplicate corp"] == {100, 200}
    assert "" not in names

    tickers = spinoff_parent.parse_tickers(_tickers_json())
    assert tickers == {"WDC": 106040, "DUP": 200, "ONLY": 999999}


def test_resolve_parent_on_three_known_cases_aliases_duplicates_and_tickers():
    names = spinoff_parent.parse_cik_lookup(_lookup_text())
    tickers = spinoff_parent.parse_tickers(_tickers_json())

    assert spinoff_parent.resolve_parent(SANDISK_F10, 2023554, names, tickers) == 106040
    assert spinoff_parent.resolve_parent(HPE_F10, 1645590, names, tickers) == 47217
    assert spinoff_parent.resolve_parent(PROMUS_F10, 944647, names, tickers) == 858339

    # Alias expansion (GE -> General Electric Company) and "Dear Stockholder of <Parent>".
    ge_text = "Dear GE Shareholders: General Electric Company (“GE”) will spin off GE Vernova."
    assert spinoff_parent.resolve_parent(ge_text, 1996810, names) == 40545
    ensign = "Dear Stockholder of The Ensign Group, Inc.: wholly-owned subsidiary of Ensign."
    assert spinoff_parent.resolve_parent(ensign, 1766400, names) == 1125376

    # Duplicate normalized name prefers the active CIK in tickers, else min(matches).
    dup = "Dear Duplicate Corporation Stockholder:"
    assert spinoff_parent.resolve_parent(dup, 999, names, tickers) == 200
    assert spinoff_parent.resolve_parent(dup, 999, names) == 100
    # Spinco's own CIK is excluded from matches.
    assert spinoff_parent.resolve_parent(dup, 200, names, tickers) == 100

    # Ticker fallback when legal name is absent; excludes spinco's own CIK.
    ticker_only = (
        "Each ONLY stockholder will receive one share for each share of ONLY common stock."
    )
    assert spinoff_parent.resolve_parent(ticker_only, 123, names, tickers) == 999999
    assert spinoff_parent.resolve_parent(ticker_only, 999999, names, tickers) is None
    assert spinoff_parent.resolve_parent(ticker_only, 123, names) is None
    assert spinoff_parent.resolve_parent("No parent named here.", 123, names, tickers) is None


def test_completed_8k_terms_for_three_known_cases_and_false_date_guard():
    wdc = spinoffs.terms(WDC_COMPLETE_8K)
    assert wdc == pytest.approx(
        {RATIO: 1 / 3, RECORD: _day("2025-02-12"), DISTRIBUTION: _day("2025-02-21")}
    )

    hp = spinoffs.terms(HP_COMPLETE_8K)
    assert hp == pytest.approx(
        {
            RATIO: 1.0,
            RECORD: _day("2015-10-21"),
            DISTRIBUTION: _day("2015-11-01"),
            DISTRIBUTED: 1.0,
        }
    )

    promus_8k = spinoffs.terms(PROMUS_COMPLETE_8K)
    assert promus_8k == pytest.approx(
        {
            RATIO: 0.5,
            RECORD: _day("1995-06-21"),
            DISTRIBUTION: _day("1995-06-30"),
            DISTRIBUTED: 1.0,
        }
    )

    # Promus Form 10's "On January 31, 1995, ... issued ... distributed" is NOT a distribution date.
    promus_f10 = spinoffs.terms(PROMUS_F10)
    assert DISTRIBUTION not in promus_f10
    assert promus_f10[RATIO] == pytest.approx(0.5)
    assert promus_f10[RECORD] == _day("1995-06-12")


def test_pro_forma_assets_parent_xbrl_and_relative_size():
    # Horizontal pro forma balance sheet takes the final (Pro Forma) column.
    assert spinoff_size.pro_forma_assets(SANDISK_F10) == (15_171e6, None)
    assert spinoff_size.pro_forma_assets(HPE_F10) == (79_392e6, None)

    # Combined Form 10 / Proxy (Promus, 1995): captures both spinco pro forma and parent historical,
    # ignoring the per-line "shares (in thousands)" note.
    assert spinoff_size.pro_forma_assets(PROMUS_F10) == (442.7e6, 1_738.0e6)

    # Scales: billions, thousands, unstated, and prose without numbers.
    assert spinoff_size.pro_forma_assets(
        "Pro Forma (in billions) Total assets $ 2.5 Long-term debt 1.0"
    ) == (2.5e9, None)
    assert spinoff_size.pro_forma_assets(
        "Pro Forma ($ in thousands) Total assets 403,168 Total debt 10"
    ) == (403_168e3, None)
    assert spinoff_size.pro_forma_assets("Pro Forma Total assets 500") == (500.0, None)
    assert spinoff_size.pro_forma_assets("Total assets are defined as fair value.") == (
        None,
        None,
    )
    assert spinoff_size.pro_forma_assets("Total assets (bad) 100") == (None, None)

    # Historical table smaller than pro forma is NOT treated as parent assets.
    smaller = (
        "Historical (in millions) Total assets 100. "
        "Pro Forma Balance Sheet (in millions) Total assets 100 150 Liabilities"
    )
    assert spinoff_size.pro_forma_assets(smaller) == (150e6, None)

    # First pro forma summary wins over a later one, and a later historical table is ignored.
    repeated = (
        "Pro Forma Summary (in millions) Total assets 200 Total debt 10. "
        "Pro Forma Note (in millions) Total assets 999 Total debt 20. "
        + ("x" * 2000)
        + " Historical Balance Sheet (in millions) Total assets 500 Liabilities"
    )
    assert spinoff_size.pro_forma_assets(repeated) == (200e6, None)

    # Horizontal pro forma balance sheet stops at Liabilities so later numbers don't bleed in.
    assert spinoff_size.pro_forma_assets(
        "Pro Forma Balance Sheet (in millions) Total assets $ 100 $ 120 Liabilities $ 999"
    ) == (120e6, None)

    # Multi-column pro forma summary (not a balance sheet) takes the first column, not the last.
    assert spinoff_size.pro_forma_assets(
        "Pro Forma Summary (in millions) Total assets 400 350 Total debt 10"
    ) == (400e6, None)

    # XBRL point-in-time parent assets: strictly filed <= as_of, 10-K/10-Q only, positive val.
    # Latest `end` wins even when an older period was restated later with a larger value.
    # Among equal `end` dates, latest `filed` wins even when its value is smaller.
    facts = _facts(
        [
            {"form": "10-Q", "end": "2024-06-28", "filed": "2024-08-01", "val": 24_000e6},
            {"form": "10-Q", "end": "2024-06-28", "filed": "2024-11-20", "val": 99_000e6},
            {"form": "10-Q", "end": "2024-09-27", "filed": "2024-10-31", "val": 24_771e6},
            {"form": "10-Q", "end": "2024-09-27", "filed": "2024-11-15", "val": 24_500e6},
            {"form": "10-Q", "end": "2024-12-27", "filed": "2025-02-01", "val": 26_000e6},
            {"form": "8-K", "end": "2024-12-31", "filed": "2025-01-10", "val": 99_000e6},
            {"form": "10-K", "end": "2024-12-31", "filed": "2025-01-10", "val": -5.0},
            {"form": "10-K", "end": "2024-12-31", "filed": "", "val": 50_000e6},
        ]
    )
    assert spinoff_size.parent_assets_as_of(facts, date(2025, 1, 27)) == 24_500e6
    assert spinoff_size.parent_assets_as_of(facts, date(2024, 11, 1)) == 24_771e6
    assert spinoff_size.parent_assets_as_of(facts, date(2024, 9, 1)) == 24_000e6
    assert spinoff_size.parent_assets_as_of(facts, date(2024, 1, 1)) is None

    # relative_size bounds.
    assert spinoff_size.relative_size(15_171e6, 24_771e6) == pytest.approx(15_171 / 24_771)
    assert spinoff_size.relative_size(79_392e6, 107_033e6) == pytest.approx(79_392 / 107_033)
    assert spinoff_size.relative_size(442.7e6, 1_738.0e6) == pytest.approx(442.7 / 1_738.0)
    assert spinoff_size.relative_size(None, 100.0) is None
    assert spinoff_size.relative_size(100.0, None) is None
    assert spinoff_size.relative_size(0.0, 100.0) is None
    assert spinoff_size.relative_size(-1.0, 100.0) is None
    assert spinoff_size.relative_size(100.0, 0.0) is None
    assert spinoff_size.relative_size(100.0, -10.0) is None
    assert spinoff_size.relative_size(0.5, 1.0) == pytest.approx(0.5)
    assert spinoff_size.relative_size(200.0, 100.0) is None  # > MAX_RELATIVE_SIZE (1.5)
    assert spinoff_size.relative_size(150.0, 100.0) == pytest.approx(1.5)


def test_size_from_prices_uses_ratio_distributed_and_window():
    dist = _day("2025-02-21")
    spinco_bars = [
        Bar("2025-02-20T00:00:00+00:00", {"Close": 99.0}),  # before distribution
        Bar("2025-02-21T00:00:00+00:00", {"Volume": 10.0}),  # missing Close
        Bar("2025-02-22T00:00:00+00:00", {"Close": 0.0}),  # non-positive Close
        Bar("2025-02-23T00:00:00+00:00", {"Close": 45.0}),  # parent missing on this day
        Bar("2025-02-24T00:00:00+00:00", {"Close": 48.0}),  # first valid shared day
        Bar("2025-02-25T00:00:00+00:00", {"Close": 55.0}),
    ]
    parent_bars = [
        Bar("2025-02-20T00:00:00+00:00", {"Close": 60.0}),
        Bar("2025-02-22T00:00:00+00:00", {"Close": 50.0}),
        Bar("2025-02-23T00:00:00+00:00", {"Close": 0.0}),  # non-positive parent Close skipped
        Bar("2025-02-24T00:00:00+00:00", {"Close": 50.0}),
        Bar("2025-02-25T00:00:00+00:00", {"Close": 52.0}),
    ]
    # Sandisk: ratio=1/3, distributed=0.801 -> (1/3 / 0.801) * (48 / 50).
    got = spinoffs.size_from_prices(spinco_bars, parent_bars, dist, 1 / 3, 0.801)
    assert got == pytest.approx((1 / 3 / 0.801) * (48.0 / 50.0))

    # Default distributed=1.0 and unsorted inputs.
    got_default = spinoffs.size_from_prices(reversed(spinco_bars), parent_bars, dist, 0.5)
    assert got_default == pytest.approx(0.5 * 48.0 / 50.0)

    # Sub-dollar spinco close and exact PRICE_WINDOW_DAYS boundary both match.
    penny_s = [Bar("2025-04-07T00:00:00+00:00", {"Close": 0.5})]
    penny_p = [Bar("2025-04-07T00:00:00+00:00", {"Close": 10.0})]
    assert spinoffs.size_from_prices(penny_s, penny_p, dist, 1.0) == pytest.approx(0.05)

    # Beyond PRICE_WINDOW_DAYS or invalid ratio/distributed returns None.
    late_s = [Bar("2025-05-01T00:00:00+00:00", {"Close": 48.0})]
    late_p = [Bar("2025-05-01T00:00:00+00:00", {"Close": 50.0})]
    assert spinoffs.size_from_prices(late_s, late_p, dist, 0.5) is None
    assert spinoffs.size_from_prices(spinco_bars, parent_bars, dist, 0.0) is None
    assert spinoffs.size_from_prices(spinco_bars, parent_bars, dist, 0.5, 0.0) is None


def test_parent_events_handles_modern_pre2004_multi_spin_and_errors():
    assert spinoff_parent.parent_events(106040, "Sandisk Corp", [], None, lambda _u: b"") == []

    # Promus (1995): archive page selected by overlap, pre-2004 items "2,5,7", empty primary doc.
    recent = _page(("8-K", "2020-01-01T00:00:00.000Z", "0000858339-20-000001", "a.htm", ["8.01"]))
    arch_1995 = _page(
        ("8-K", "1995-05-19T04:00:00.000Z", "0000950112-95-001374", "", "5,7"),  # unrelated
        ("8-K", "1995-06-15T04:00:00.000Z", "0000950112-95-001668", "", "5,7"),  # announce
        ("8-K", "1995-07-07T04:00:00.000Z", "0000950112-95-001847", "", "2,5,7"),  # complete
        ("8-K", "", "0000950112-95-001000", "", "5"),  # missing timestamp
        ("8-K", "1995-06-01T04:00:00.000Z", "0000950112-95-001500", "", "2.02"),  # ignored item
        ("10-Q", "1995-05-15T04:00:00.000Z", "0000950112-95-001300", "", ""),  # non-8-K
    )
    files = {
        "/CIK0000858339.json": json.dumps(
            {
                "filings": {
                    "recent": recent,
                    "files": [
                        {
                            "name": "CIK0000858339-submissions-001.json",
                            "filingFrom": "1994-01-01",
                            "filingTo": "1996-12-31",
                        },
                        {
                            "name": "CIK0000858339-submissions-002.json",
                            "filingFrom": "2010-01-01",
                            "filingTo": "2015-12-31",
                        },
                    ],
                }
            }
        ),
        "/CIK0000858339-submissions-001.json": json.dumps(arch_1995),
        "/858339/000095011295001374/0000950112-95-001374.txt": "Consent solicitation notes.",
        "/858339/000095011295001668/0000950112-95-001668.txt": PROMUS_ANNOUNCE_8K,
        "/858339/000095011295001847/0000950112-95-001847.txt": PROMUS_COMPLETE_8K,
    }
    asked: list[str] = []

    def get(url: str) -> bytes:
        asked.append(url)
        for suffix, body in files.items():
            if url.endswith(suffix):
                return body.encode()
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

    events = spinoff_parent.parent_events(
        858339, "PROMUS HOTEL CORP/OLD", ["1995-05-03T04:00:00+00:00"], None, get
    )
    assert not any("submissions-002" in u for u in asked)
    assert [(t, k) for t, k, _ in events] == [
        ("1995-06-15T04:00:00+00:00", ANNOUNCEMENT),
        ("1995-07-07T04:00:00+00:00", COMPLETED),
    ]
    assert events[1][2][DISTRIBUTION] == _day("1995-06-30")
    assert events[1][2][RECORD] == _day("1995-06-21")

    # Multi-spin parent prefers 8-K naming the spinco, skips 404 8-K, ignores spin-off boilerplate
    # that is neither announcement nor completion.
    multi_page = _page(
        ("8-K", "2023-05-01T12:00:00.000Z", "0000000001-23-000001", "err.htm", ["7.01"]),
        ("8-K", "2023-06-01T12:00:00.000Z", "0000000001-23-000002", "other.htm", ["7.01"]),
        ("8-K", "2023-07-01T12:00:00.000Z", "0000000001-23-000003", "mine.htm", ["7.01"]),
        ("8-K", "2023-08-01T12:00:00.000Z", "0000000001-23-000004", "mid.htm", ["8.01"]),
        ("8-K", "2025-02-24T21:10:41.000Z", "0000000001-25-000005", "done.htm", ["2.01"]),
    )
    m_files = {
        "/CIK0000000001.json": json.dumps({"filings": {"recent": multi_page}}),
        "/1/000000000123000002/other.htm": "Announced plans to spin-off Alpha Widget.",
        "/1/000000000123000003/mine.htm": "Announced plans to spin-off Sandisk business.",
        "/1/000000000123000004/mid.htm": "Spin-off update with no announcement or completion.",
        "/1/000000000125000005/done.htm": WDC_COMPLETE_8K,
    }

    def m_get(url: str) -> bytes:
        for suffix, body in m_files.items():
            if url.endswith(suffix):
                return body.encode()
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

    m_events = spinoff_parent.parent_events(
        1,
        "Sandisk Corp",
        ["2024-11-23T02:25:04+00:00"],
        _day("2025-02-21"),
        m_get,
    )
    assert [(t, k) for t, k, _ in m_events] == [
        ("2023-07-01T12:00:00+00:00", ANNOUNCEMENT),
        ("2025-02-24T21:10:41+00:00", COMPLETED),
    ]

    # Archive overlap is inclusive on both endpoints (filingTo == start, filingFrom == end).
    boundary_main = json.dumps(
        {
            "filings": {
                "recent": _page(),
                "files": [
                    {
                        "name": "CIK0000000001-1.json",
                        "filingFrom": "2020-01-01",
                        "filingTo": "2024-01-01",
                    },
                    {
                        "name": "CIK0000000001-2.json",
                        "filingFrom": "2024-12-31",
                        "filingTo": "2025-12-31",
                    },
                ],
            }
        }
    ).encode()
    b_asked: list[str] = []

    def b_get(url: str) -> bytes:
        b_asked.append(url)
        if url.endswith("/CIK0000000001.json"):
            return boundary_main
        return json.dumps(_page()).encode()

    pages = spinoff_parent._parent_pages(1, date(2024, 1, 1), date(2024, 12, 31), b_get)
    assert len(pages) == 3
    assert any("CIK0000000001-1.json" in u for u in b_asked)
    assert any("CIK0000000001-2.json" in u for u in b_asked)

    # _pick_parent_events falls back to unnamed completion and drops announcements after completion.
    picked = spinoff_parent._pick_parent_events(
        [
            ("2025-02-24T21:00:00+00:00", COMPLETED, False, {}),
            ("2025-02-25T21:00:00+00:00", ANNOUNCEMENT, True, {}),
        ],
        date(2024, 11, 1),
        None,
    )
    assert picked == [("2025-02-24T21:00:00+00:00", COMPLETED, {})]


def test_bars_emits_parent_cik_8ks_and_relative_size_end_to_end():
    sandisk_page = _page(
        ("10-12B", "2024-11-23T02:25:04.000Z", "0001193125-24-264578", "d.htm", ""),
        ("10-12B/A", "2025-01-27T21:02:52.000Z", "0001193125-25-013282", "d.htm", ""),
    )
    wdc_page = _page(
        ("8-K", "2023-10-30T12:20:33.000Z", "0001193125-23-265708", "a.htm", ["7.01", "9.01"]),
        ("8-K", "2025-02-24T21:10:41.000Z", "0001193125-25-033383", "c.htm", ["2.01", "8.01"]),
    )
    wdc_facts = _facts(
        [{"form": "10-Q", "end": "2024-09-27", "filed": "2024-10-31", "val": 24_771e6}]
    )
    files: dict[str, bytes] = {
        "/cik-lookup-data.txt": _lookup_text(),
        "/company_tickers.json": _tickers_json(),
        "/CIK0002023554.json": json.dumps(
            {"name": "Sandisk Corp", "filings": {"recent": sandisk_page}}
        ).encode(),
        "/2023554/000119312524264578/index.json": json.dumps(
            {"directory": {"item": [{"name": "dex991.htm"}]}}
        ).encode(),
        "/2023554/000119312524264578/dex991.htm": SANDISK_F10.replace(
            "February 12, 2025", "[•]"
        ).encode(),
        "/2023554/000119312525013282/index.json": json.dumps(
            {"directory": {"item": [{"name": "dex991.htm"}]}}
        ).encode(),
        "/2023554/000119312525013282/dex991.htm": SANDISK_F10.encode(),
        "/submissions/CIK0000106040.json": json.dumps({"filings": {"recent": wdc_page}}).encode(),
        "/106040/000119312523265708/a.htm": WDC_ANNOUNCE_8K.encode(),
        "/106040/000119312525033383/c.htm": WDC_COMPLETE_8K.encode(),
        "/companyfacts/CIK0000106040.json": json.dumps(wdc_facts).encode(),
    }
    asked: list[str] = []

    def get(url: str) -> bytes:
        asked.append(url)
        if url.startswith(spinoffs.EFTS_URL):
            hits = [{"_source": {"ciks": ["0002023554"]}}]
            return json.dumps({"hits": {"total": {"value": 1}, "hits": hits}}).encode()
        for suffix, body in files.items():
            if url.endswith(suffix):
                return body
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

    got = spinoffs.bars(get, date(2023, 1, 1), date(2025, 3, 1))
    assert [b.time for b in got] == [
        "2023-10-30T12:20:33+00:00",
        "2024-11-23T02:25:04+00:00",
        "2025-01-27T21:02:52+00:00",
        "2025-02-24T21:10:41+00:00",
    ]
    ann, reg, amd, done = (b.values for b in got)
    assert ann == {SPINCO: 2023554.0, PARENT: 106040.0, ANNOUNCEMENT: 1.0}
    assert reg[PARENT] == 106040.0 and reg[REGISTRATION] == 1.0
    assert reg[RELATIVE_SIZE] == pytest.approx(15_171 / 24_771)
    assert amd[PARENT] == 106040.0 and amd[AMENDMENT] == 1.0
    assert amd[RELATIVE_SIZE] == pytest.approx(15_171 / 24_771)
    assert done[PARENT] == 106040.0 and done[COMPLETED] == 1.0
    assert done[DISTRIBUTION] == _day("2025-02-21") and done[RATIO] == pytest.approx(1 / 3)
    # Parent XBRL facts are cached and fetched only once across both Form 10 filings.
    assert sum("companyfacts" in u for u in asked) == 1


def test_a_distribution_date_past_the_calendar_keeps_the_form_10s(monkeypatch):
    asked = []

    def resolve(*args):
        asked.append(args)
        return 858339

    def overflow(parent, name, times, distribution, get):
        asked.append(distribution)
        raise OverflowError("date value out of range")

    monkeypatch.setattr(spinoff_size, "resolve_parent", resolve)
    monkeypatch.setattr(spinoff_size, "parent_events", overflow)
    lookup = ({"promus": {858339}}, {"PRI": 858339})
    far = "The distribution date is December 31, 9999."
    events: dict = {}
    docs = [("1995-05-03T04:00:00+00:00", "10-12B", far),
            ("1995-05-04T04:00:00+00:00", "10-12B/A", "No date.")]  # fmt: skip
    spinoff_size.add_spinco_events(944647, "PROMUS", docs, date(1995, 4, 1), lambda u: b"{}",
                                   lookup, {858339: None}, events, ("s", "r", "a"))  # fmt: skip
    assert [v[PARENT] for v in events.values()] == [858339.0] * 2
    # The second filing states no date, so the first one's still counts.
    last_day = datetime(9999, 12, 31, tzinfo=UTC).timestamp()
    assert asked == [(far, 944647, *lookup), last_day]


def test_only_the_first_rows_of_total_assets_are_read():
    row = "Pro Forma Total assets 500 "
    skipped = "Total assets are "  # a row with no number still counts
    assert spinoff_size.pro_forma_assets(skipped * 499 + row) == (500.0, None)
    assert spinoff_size.pro_forma_assets(skipped * 500 + row) == (None, None)


def test_a_legal_name_has_words_of_at_most_41_characters():
    name = "A" + "b" * 40
    assert spinoff_parent._aliases(f"{name} Corp. (“AB”)") == {"AB": f"{name} Corp."}
    assert spinoff_parent._aliases(f"{name}b Corp. (“AB”)") == {}


def test_bars_degrades_gracefully_when_lookup_facts_or_parent_8k_fail():
    promus_page = _page(
        ("10-12B/A", "1995-05-03T04:00:00.000Z", "0000950112-95-001229", "", ""),
    )
    files: dict[str, bytes] = {
        "/full-index/1995/QTR2/form.gz": (
            b"10-12B/A         PROMUS HOTEL CORP  944647  1995-05-03  edgar/data/944647/0.txt\n"
        ),
        "/cik-lookup-data.txt": _lookup_text(),
        "/CIK0000944647.json": json.dumps(
            {"name": "PROMUS HOTEL CORP", "filings": {"recent": promus_page}}
        ).encode(),
        "/944647/000095011295001229/index.json": json.dumps({"directory": {"item": []}}).encode(),
        "/944647/000095011295001229/0000950112-95-001229.txt": PROMUS_F10.encode(),
    }

    def get_missing_parent(url: str) -> bytes:
        for suffix, body in files.items():
            if url.endswith(suffix):
                return body
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

    # company_tickers.json, companyfacts, and parent submissions all 404: Form 10 bar still
    # carries PARENT and in-document pro forma RELATIVE_SIZE.
    got = spinoffs.bars(get_missing_parent, date(1995, 4, 1), date(1995, 6, 1))
    assert len(got) == 1
    assert got[0].values[SPINCO] == 944647.0
    assert got[0].values[PARENT] == 858339.0
    assert got[0].values[RELATIVE_SIZE] == pytest.approx(442.7 / 1_738.0)

    # load_lookup handles errors on both endpoints cleanly.
    def fail(url: str) -> bytes:
        raise urllib.error.HTTPError(url, 503, "Unavailable", {}, None)

    assert spinoff_parent.load_lookup(fail) == ({}, {})

    # Direct spinoffs.spinco() returns time-ordered Form 10 terms and _spinco_docs returns name.
    name, docs = spinoffs._spinco_docs(944647, get_missing_parent)
    assert name == "PROMUS HOTEL CORP" and len(docs) == 1
    direct = spinoffs.spinco(944647, get_missing_parent)
    assert len(direct) == 1 and direct[0][1] == "10-12B/A"
    empty_page = json.dumps({"name": "PLAIN CORP", "filings": {"recent": _page()}}).encode()
    assert spinoffs._spinco_docs(1, lambda _u: empty_page) == ("", [])
    assert direct[0][2][RATIO] == pytest.approx(0.5)
