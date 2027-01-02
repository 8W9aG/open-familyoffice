"""The study on thematic fund holdings and later disclosures (#5258)."""

# Reads data: docs/analyses

from __future__ import annotations

import gzip
import io
import json
import sys
import urllib.error
import zipfile
from datetime import date
from email.message import Message
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import fund_theme_cohorts as cohorts
import fund_theme_data as data
import fund_theme_fit as fit
import fund_theme_rules as rules
import fund_theme_study as study

DAY = date(2022, 12, 31)


@pytest.mark.parametrize(
    ("name", "theme"),
    [
        ("Global X Artificial Intelligence & Technology ETF", "ai"),
        ("ROBO Global Robotics and Automation Index ETF", "ai"),
        ("Roundhill Generative Ai & Technology ETF", "ai"),
        ("iShares Global Clean Energy ETF", "energy"),
        ("Invesco Solar ETF", "energy"),
        ("First Trust NASDAQ Clean Edge Green Energy Index Fund", "energy"),
        ("QRAFT AI-Enhanced U.S. Large Cap ETF", None),
        ("AI Powered Equity ETF", None),
        ("Merlyn.AI SectorSurfer Momentum ETF", None),
        ("Direxion Daily Global Clean Energy Bull 2X Shares", None),
        ("YieldMax AI Option Income Strategy ETF", None),
        ("iShares Core S&P 500 ETF", None),
        ("Green Century Equity Fund", None),
    ],
)
def test_a_funds_name_gives_its_theme(name: str, theme: str | None) -> None:
    """A name states a theme, unless a model runs the fund or derivatives shape it."""
    assert rules.theme(name) == theme


def test_a_cusip_comes_from_its_field_or_from_a_us_isin() -> None:
    """Zeros and "N/A" are no CUSIP, and a foreign ISIN has none."""
    assert rules.cusip("67066g104", "") == "67066G104"
    assert rules.cusip("N/A", "US67066G1040") == "67066G104"
    assert rules.cusip("000000000", "US67066G1040") == "67066G104"
    assert rules.cusip("000000000", "JP3633400001") is None


def test_item_1_is_the_section_and_not_a_reference_to_it() -> None:
    """The contents entry, a quoted reference and a split heading are told apart."""
    body = "We sell pumps. " * 200
    words = (
        "PART I Item 1. Business 3 Item 1A. Risk Factors 9 "
        f"PART I ITEM 1. B USINESS {body}as “Item 1A. Risk Factors” says, and see Item 1A. Risk "
        f"Factors for more. {body}ITEM 1A. RI SK FACTORS We may fail."
    )
    found = rules.business(words)
    assert found is not None
    assert found.startswith("ITEM 1. B USINESS We sell")
    assert found.endswith("We sell pumps.")
    assert len(found.split()) > 1200
    assert rules.business("Item 1. Business " + body) is None  # no next heading, so no end
    assert rules.business("Item 1. Business Short. Item 2. Properties None.") is None


def test_a_role_needs_two_sentences_in_which_the_firm_supplies_the_theme() -> None:
    """A risk, a competitor and one lone sentence are no role."""
    one = "We sell AI chips to data centers. "
    assert rules.role_sentences(one, "ai") == ["We sell AI chips to data centers."]
    assert len(rules.role_sentences(one, "ai")) < 2
    assert len(rules.role_sentences(one + one, "ai")) < 2  # the same sentence twice counts once
    assert (
        len(rules.role_sentences(one + "Our machine learning platform serves banks. ", "ai")) == 2
    )
    assert (
        len(rules.role_sentences("AI may harm us. We could provide AI late. Aim high. ", "ai")) < 2
    )
    assert rules.mentions("AI aids, and ai does not. Machine Learning does.", "ai") == 2


def test_a_firm_can_name_itself_as_the_subject() -> None:
    """Initials and the firm's first name count, but "AI" and "US" do not."""
    text = "NEER operates wind farms. Acme develops solar parks. "
    assert len(rules.role_sentences(text, "energy", "ACME CORP")) == 2
    assert len(rules.role_sentences(text, "energy")) == 1
    assert not rules.role_sentences("US utilities operate wind farms. ", "energy")
    assert not rules.role_sentences("Rivals of 3M build solar parks. ", "energy", "3M CO")


def test_active_weights_are_zero_where_a_fund_holds_nothing() -> None:
    """A fund's tilt is its weight minus the market's, on what it holds."""
    tilt = rules.active(np.array([[0.7, 0.3, 0.0]]), np.array([0.5, 0.4, 0.1]))
    assert tilt == pytest.approx(np.array([[0.2, -0.1, 0.0]]))


def test_vectors_rebuild_the_scaled_tilts_and_a_zero_fund_is_harmless() -> None:
    """With enough dimensions, the stocks' inner products match the decomposition's."""
    tilts = np.array([[3.0, 4.0, 0.0], [0.0, 0.0, 2.0], [0.0, 0.0, 0.0]])
    found = rules.vectors(tilts, 3)
    u, s, v = np.linalg.svd(np.array([[0.6, 0.8, 0.0], [0.0, 0.0, 1.0]]), full_matrices=False)
    assert found @ found.T == pytest.approx(v.T @ np.diag(s) @ v)
    assert rules.vectors(tilts, 1).shape == (3, 1)


def test_likeness_ranks_a_stock_that_shares_funds_with_the_theme() -> None:
    """A stock with no vector gets zero."""
    stocks = np.array([[1.0, 0.0], [1.0, 1.0], [0.0, 1.0], [0.0, 0.0]])
    found = rules.likeness(stocks, np.array([[1.0, 0, 0, 0]]), np.array([5.0]))
    assert found == pytest.approx([1.0, 2**-0.5, 0.0, 0.0])


def test_a_shuffle_stays_inside_industry_and_size() -> None:
    """Each group keeps each fund's weights, and groups cover every stock once."""
    industry = ["35", "35", "35", "35", "73", "73"]
    cells = rules.groups(industry, np.array([1.0, 2, 3, 4, 5, 6]), 2)
    assert sorted(np.concatenate(cells).tolist()) == list(range(6))
    assert sorted(c.tolist() for c in cells) == [[0, 1, 2], [3], [4, 5]]
    weights = np.array([[0.5, 0.2, 0.0, 0.1, 0.2, 0.0]])
    found = rules.shuffled(weights, cells, np.random.default_rng(1))
    for cell in cells:
        assert sorted(found[0, cell]) == sorted(weights[0, cell])
    assert weights[0, 0] == 0.5  # the input is unchanged


def test_auc_counts_ties_half_and_follows_the_bootstrap() -> None:
    """The area matches a count of pairs, with and without repeated firms."""
    truth = np.array([True, False, True, False])
    score = np.array([0.9, 0.5, 0.5, 0.1])
    assert rules.auc(truth, score) == pytest.approx(3.5 / 4)
    assert rules.auc(truth, score, np.array([0.0, 1, 1, 1])) == pytest.approx(0.75)
    assert np.isnan(rules.auc(np.array([True, True]), np.array([1.0, 2.0])))


def test_concentration_is_one_for_one_stock() -> None:
    """The index is the sum of squared shares."""
    assert rules.concentration({"a": 3.0}) == 1.0
    assert rules.concentration({"a": 1.0, "b": 1.0}) == pytest.approx(0.5)


def zipped(path: Path, tables: dict[str, list[list[str]]]) -> None:
    """Write a data set's zip file.

    Args:
        path: The file.
        tables: Each table's rows, the heading first.
    """
    with zipfile.ZipFile(path, "w") as archive:
        for name, lines in tables.items():
            archive.writestr(name, "".join("\t".join(x) + "\n" for x in lines))


HOLDING = ["ACCESSION_NUMBER", "HOLDING_ID", "ISSUER_NAME", "ISSUER_CUSIP", "BALANCE",
           "CURRENCY_VALUE", "PAYOFF_PROFILE", "ASSET_CAT", "INVESTMENT_COUNTRY"]  # fmt: skip


def test_the_fund_files_keep_only_etfs_and_their_long_stocks(tmp_path: Path) -> None:
    """A fund counts by its flag, its name or as the market fund. A bond and a short don't."""
    zipped(tmp_path / "1_ncen.zip", {
        "SUBMISSION.tsv": [["ACCESSION_NUMBER", "FILING_DATE"], ["n1", "10-JAN-2022"],
                           ["n2", "10-JAN-2021"]],
        "FUND_REPORTED_INFO.tsv": [["ACCESSION_NUMBER", "SERIES_ID", "IS_ETF"],
                                   ["n1", "S000000001", "Y"], ["n2", "S000000001", "Y"],
                                   ["n1", "S000000002", ""]],
    })  # fmt: skip
    flags = data.etf_flags(tmp_path)
    assert flags == {"S000000001": "2021-01-10"}
    zipped(tmp_path / "q.zip", {
        "SUBMISSION.tsv": [["ACCESSION_NUMBER", "FILING_DATE", "SUB_TYPE", "REPORT_DATE",
                            "IS_LAST_FILING"],
                           *[[a, "29-NOV-2022", "NPORT-P", "30-SEP-2022", "N"] for a in "abcd"]],
        "FUND_REPORTED_INFO.tsv": [["ACCESSION_NUMBER", "SERIES_NAME", "SERIES_ID", "NET_ASSETS"],
                                   ["a", "Flagged Fund", "S000000001", "10"],
                                   ["b", "Named ETF", "S000000003", ""],
                                   ["c", cohorts.MARKET, "S000000004", "9"],
                                   ["d", "Plain Fund", "S000000002", "9"]],
        "FUND_REPORTED_HOLDING.tsv": [
            HOLDING,
            ["a", "1", "Acme", "N/A", "2", "20", "Long", "EC", "US"],
            ["a", "2", "Acme", "111111111", "2", "20", "Short", "EC", "US"],
            ["b", "3", "Bond", "111111111", "2", "20", "Long", "DBT", "US"],
            ["d", "4", "Acme", "111111111", "2", "20", "Long", "EC", "US"],
        ],
        "IDENTIFIERS.tsv": [["HOLDING_ID", "IDENTIFIER_ISIN"], ["1", "US67066G1040"], ["4", "x"]],
    })  # fmt: skip
    assert data.funds(tmp_path / "q.zip", flags, tmp_path) == "q: 3 reports, 1 stock holdings"
    assert data.funds(tmp_path / "q.zip", flags, tmp_path) == "q: kept"
    kept = pq.read_table(tmp_path / "q.holdings.parquet").to_pylist()
    assert [(r["accession"], r["cusip"], r["value"]) for r in kept] == [("a", "67066G104", 20.0)]
    names = pq.read_table(tmp_path / "q.funds.parquet").to_pylist()
    assert [(r["name"], r["assets"], r["flagged"], r["filed"]) for r in names] == [
        ("Flagged Fund", 10.0, "2021-01-10", date(2022, 11, 29)),
        ("Named ETF", 0.0, None, date(2022, 11, 29)),
        (cohorts.MARKET, 9.0, None, date(2022, 11, 29)),
    ]


def test_the_dated_joins_keep_first_and_last_days(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A ticker comes from the fails file, and a company's from its XBRL file's name."""
    monkeypatch.setattr(data, "WORK", tmp_path)
    (tmp_path / "ftd").mkdir()
    (tmp_path / "fsds").mkdir()
    for n, when in enumerate(("20220105", "20220103")):
        with zipfile.ZipFile(tmp_path / "ftd" / f"{n}.zip", "w") as archive:
            archive.writestr(
                "f", f"DATE|CUSIP|SYMBOL|Q|NAME|PRICE\n{when}|67066G104|NVDA|1|N|2\nEnd 1\n"
            )
    zipped(tmp_path / "fsds" / "1.zip", {"sub.txt": [
        ["cik", "name", "sic", "instance", "filed"],
        ["1", "NVIDIA CORP", "3674", "nvda-20220130_htm.xml", "20220318"],
        ["1", "NVIDIA CORP", "3674", "nvda-20220501_htm.xml", "20220527"],
        ["2", "OTHER", "", "form10k_htm.xml", "20220401"],
    ]})  # fmt: skip
    data.links()
    assert "1 CUSIP and ticker pairs, 2 company names" in capsys.readouterr().out
    assert pq.read_table(tmp_path / "tickers.parquet").to_pylist() == [
        {"cusip": "67066G104", "ticker": "NVDA", "first": "20220103", "last": "20220105"}
    ]
    rows = pq.read_table(tmp_path / "companies.parquet").to_pylist()
    assert [(r["cik"], r["ticker"], r["first"], r["last"]) for r in rows] == [
        (1, "NVDA", "20220318", "20220527"), (2, "", "20220401", "20220401")]  # fmt: skip


def test_a_company_keeps_item_1_of_each_10k_once(tmp_path: Path) -> None:
    """An old 10-K, another form and a document that is gone are left out."""
    body = "Item 1. Business " + "We sell pumps. " * 200 + "Item 1A. Risk Factors None."
    recent = {
        "form": ["10-K", "10-K", "10-K", "10-Q"],
        "primaryDocument": ["a.htm", "gone.htm", "old.htm", "q.htm"],
        "acceptanceDateTime": ["2022-02-01T10:00:00.000Z", "2023-02-01T10:00:00.000Z",
                               "2019-02-01T10:00:00.000Z", "2022-05-01T10:00:00.000Z"],
        "accessionNumber": [f"0000000001-22-00000{n}" for n in range(4)],
    }  # fmt: skip
    asked = []

    def get(url: str) -> bytes:
        asked.append(url)
        if url.endswith(".json"):
            return json.dumps({"filings": {"recent": recent}}).encode()
        if url.endswith("gone.htm"):
            raise urllib.error.HTTPError(url, 404, "gone", Message(), io.BytesIO())
        return body.encode()

    assert data.company(7, get, tmp_path) == 1
    assert data.company(7, get, tmp_path) == 0
    assert len(asked) == 3
    (kept,) = json.loads(gzip.decompress((tmp_path / "7.json.gz").read_bytes()))
    assert kept["accepted"].startswith("2022-02-01")
    assert kept["business"].startswith("Item 1. Business")

    def down(url: str) -> bytes:
        if url.endswith(".json"):
            return json.dumps({"filings": {"recent": recent}}).encode()
        raise urllib.error.HTTPError(url, 403, "refused", Message(), io.BytesIO())

    with pytest.raises(urllib.error.HTTPError, match="refused"):
        data.company(8, down, tmp_path)
    assert not (tmp_path / "8.json.gz").exists()


def test_a_cusip_links_by_ticker_then_by_name() -> None:
    """The newest company of a ticker wins, and a class letter's mark is dropped."""
    linker = cohorts.Linker(
        [("A" * 9, "OLD", "1"), ("A" * 9, "BRK.B", "2")],
        [(1, "Was Corp", "10", "BRKB", "1"), (2, "Berkshire", "63", "BRKB", "2"),
         (3, "Acme Holdings, Inc.", "35", "", "2")],
    )  # fmt: skip
    assert linker.find("A" * 9, "x") == (2, "Berkshire", "63")
    assert linker.find("B" * 9, "ACME INC") == (3, "Acme Holdings, Inc.", "35")
    assert linker.find("B" * 9, "Nobody") is None
    both = [("B" * 9, "Nobody"), ("B" * 9, "Acme"), ("B" * 9, "Nobody"), ("C" * 9, "Nobody")]
    assert linker.find_all(both) == {"B" * 9: (3, "Acme Holdings, Inc.", "35"), "C" * 9: None}
    assert cohorts.sector("100") == "01"
    assert cohorts.sector("") == "00"


def world(tmp_path: Path) -> None:
    """Write a small world: a market fund, an AI fund, a bank fund, and reports too late.

    Args:
        tmp_path: The work folder.
    """
    (tmp_path / "funds").mkdir()
    stocks = [f"{n:09d}" for n in range(1, 41)]
    pq.write_table(pa.Table.from_pylist(
        [{"cusip": c, "ticker": "T" + chr(65 + n // 26) + chr(65 + n % 26), "first": "20220101",
          "last": "20221201"} for n, c in enumerate(stocks)]),
        tmp_path / "tickers.parquet")  # fmt: skip
    pq.write_table(pa.Table.from_pylist(
        [{"cik": n + 1, "name": f"Firm {n}", "sic": "3674" if n < 20 else "6022",
          "ticker": "T" + chr(65 + n // 26) + chr(65 + n % 26), "first": "20220101",
          "last": "20230601"} for n in range(39)]), tmp_path / "companies.parquet")  # fmt: skip
    base = {"period": date(2022, 9, 30), "form": "NPORT-P", "last": False, "flagged": None}
    seen, late = date(2022, 11, 29), date(2023, 1, 5)
    names = [("m", "S1", cohorts.MARKET, seen, False), ("a", "S2", "Robo AI ETF", seen, True),
             ("b", "S3", "Banks ETF", seen, True), ("late", "S2", "Robo AI ETF", late, True),
             ("old", "S4", "Solar ETF", date(2022, 1, 5), True),
             ("ce", "", "AI Fund ETF", seen, True)]  # fmt: skip
    pq.write_table(pa.Table.from_pylist(
        [{"accession": a, "series": s, "name": n, "filed": f, "named": e, "assets": 200.0, **base}
         for a, s, n, f, e in names], schema=pa.schema([
             ("accession", pa.string()), ("series", pa.string()), ("name", pa.string()),
             ("filed", pa.date32()), ("named", pa.bool_()), ("assets", pa.float64()),
             ("period", pa.date32()), ("form", pa.string()), ("last", pa.bool_()),
             ("flagged", pa.string())])), tmp_path / "funds" / "q.funds.parquet")  # fmt: skip
    held = [("m", c, 1.0 + n) for n, c in enumerate(stocks)]
    held += [("a", c, 10.0) for c in stocks[:12]] + [("late", stocks[30], 9.0)]
    held += [("b", c, 10.0) for c in stocks[20:34]] + [("ce", stocks[35], 9.0)]
    pq.write_table(pa.Table.from_pylist(
        [{"accession": a, "cusip": c, "issuer": "Unknown", "country": "US", "value": v,
          "shares": 1.0}
         for a, c, v in held]), tmp_path / "funds" / "q.holdings.parquet")  # fmt: skip


def test_a_cohort_reads_only_what_was_filed_by_its_day(tmp_path: Path) -> None:
    """A later report, a stale fund and a fund with no series are left out."""
    world(tmp_path)
    found = cohorts.build(tmp_path, DAY)
    assert found.funds == ["Robo AI ETF", "Banks ETF"]
    assert found.themes == ["ai", None]
    assert len(found.ciks) == 39  # the fortieth stock has no company
    assert found.held["ai"].sum() == 12
    assert not found.held["energy"].any()
    assert found.weights.sum(axis=1) == pytest.approx([1.0, 1.0])
    assert found.market.sum() == pytest.approx(1.0)
    assert found.audit["market_lines"] == 40
    assert found.audit["market_linked"] == 39
    assert found.audit["market_value_linked"] == found.audit["market_value"] - 40.0


def filing(when: str, role: bool = False, business: str | None = "x") -> dict[str, object]:
    """A 10-K as ``reading`` gives it.

    Args:
        when: Its acceptance time.
        role: Whether it has an AI role.
        business: Its Item 1.

    Returns:
        The filing.
    """
    return {"accepted": when, "business": business, "roles": {"ai": 3 * role},
            "mentions": {"ai": 1},
            "accession": when}  # fmt: skip


@pytest.mark.parametrize(
    ("filings", "expected"),
    [
        ([filing("2023-03-01", True)], "no earlier 10-K"),
        ([filing("2022-03-01", business=None), filing("2023-03-01", True)], "no earlier 10-K"),
        ([filing("2021-03-01", True), filing("2022-03-01"), filing("2023-03-01")], "role already"),
        ([filing("2022-03-01"), filing("2025-01-02", True)], "no later 10-K"),
        ([filing("2022-12-31T23:00:00"), filing("2024-12-31T23:00:00", True)], 3),
        ([filing("2022-03-01"), filing("2023-03-01")], 0),
    ],
)
def test_the_first_role_must_come_within_two_years(
    filings: list[dict[str, object]], expected: str | int
) -> None:
    """A firm with an earlier role, or with no 10-K on one side, isn't counted."""
    assert study.outcome(filings, DAY, "ai") == expected


def test_a_reading_labels_each_10k_in_order(tmp_path: Path) -> None:
    """A 10-K with no Item 1 gets no label."""
    (tmp_path / "texts").mkdir()
    said = "We sell AI chips. Our AI software is used by banks. "
    lines = [{"accepted": "2023", "business": said}, {"accepted": "2022", "business": None}]
    (tmp_path / "texts" / "5.json.gz").write_bytes(gzip.compress(json.dumps(lines).encode()))
    old, new = study.reading(tmp_path, 5, "Acme")
    assert "roles" not in old
    assert new["roles"] == {"ai": 2, "energy": 0}
    assert new["mentions"] == {"ai": 2, "energy": 0}


def test_percentiles_share_ties() -> None:
    """Equal values get their mean place, and one value gets zero."""
    assert study.percentile(np.array([3.0, 1.0, 1.0])) == pytest.approx([1.0, 0.25, 0.25])
    assert study.percentile(np.array([3.0])) == pytest.approx([0.0])


def test_text_likeness_leaves_a_held_firm_out_of_its_own_group() -> None:
    """A firm that writes like the held firms scores high, and one with no text scores zero."""
    chips, banks = "chips wafers fabs", "loans deposits branches"
    texts = [chips] * 6 + [banks] * 6 + [None]
    held = np.array([True] + [False] * 12)
    found = study.alike(texts, held)
    assert found[1] == pytest.approx(1.0, abs=1e-5)
    assert found[6] == pytest.approx(0.0, abs=1e-5)
    assert found[0] == 0.0  # the only held firm has no other firm to resemble
    assert found[12] == 0.0


def test_the_label_to_read_shows_the_first_role_or_the_last_mention() -> None:
    """A firm that isn't counted, or that never names the theme, has nothing to read."""
    early = {**filing("2022-03-01"), "business": "We sell pumps. "}
    role = {**filing("2023-03-01", True), "business": "We sell AI chips. Our AI software sells. "}
    named = {**filing("2024-03-01"), "business": "AI may hurt us. Pumps. "}
    found = study.first_role([early, role, named], "Acme", DAY, "ai")
    assert found is not None
    assert found["role"] is True
    assert found["accession"] == "2023-03-01"
    assert len(found["sentences"]) == 2
    found = study.first_role([early, named], "Acme", DAY, "ai")
    assert found is not None
    assert found["role"] is False
    assert found["sentences"] == ["AI may hurt us."]
    quiet = {**filing("2024-03-01"), "mentions": {"ai": 0}}
    assert study.first_role([early, quiet], "Acme", DAY, "ai") is None
    assert study.first_role([early], "Acme", DAY, "ai") is None
    assert study.first_role(None, "Acme", DAY, "ai") is None


def planted(signal: bool) -> fit.Ready:
    """Cohorts in which the same firms disclose, and co-holding foretells it or not.

    Args:
        signal: Whether an unheld firm that shares funds with the theme later discloses.

    Returns:
        The cohorts and their tables.
    """
    rng = np.random.default_rng(3)
    size = 400
    near = np.arange(size) % 4 == 0  # these share a fund with the theme's stocks
    weights = np.zeros((6, size))
    weights[0, :20] = 1.0  # the theme's fund
    weights[1, :20] = weights[2, :20] = 1.0
    weights[1, near] = weights[2, near] = 1.0
    for k in (3, 4, 5):
        weights[k, ~near & (rng.random(size) < 0.4)] = 1.0
    weights /= weights.sum(axis=1, keepdims=True)
    held = weights[0] > 0
    ready = {}
    for year in (2020, 2021, 2022, 2023, 2024):
        chance = np.where(near, 0.6, 0.05) if signal else np.full(size, 0.2)
        cohort = cohorts.Cohort(
            day=date(year, 12, 31), ciks=list(range(size)), names=["x"] * size,
            sic=["3674"] * size, market=np.full(size, 1 / size), funds=list("abcdef"),
            weights=weights, assets=np.ones(6), themes=["ai", *[None] * 5],
            held={"ai": held}, dollars={"ai": weights[0]}, audit={"etfs": 6},
        )  # fmt: skip
        table = study.Table(
            place=np.arange(size), firm=np.arange(size), truth=(truth := rng.random(size) < chance),
            strict=truth,
            held=held, base=rng.normal(size=(size, 2)), text=rng.normal(size=(size, 2)),
            counts={"companies": size},
        )  # fmt: skip
        ready[year] = (cohort, {"ai": table})
    return ready


def test_the_models_find_a_planted_signal_and_no_other(monkeypatch: pytest.MonkeyPatch) -> None:
    """Co-holding adds to text when it foretells roles. Shuffled holdings don't."""
    monkeypatch.setattr(fit, "BOOTSTRAPS", 50)
    monkeypatch.setattr(fit, "STRENGTHS", (0.1, 1.0))
    found = fit.run(planted(signal=True), "ai", number=4)
    gain = found["gains"]["co-holding over text"]
    assert gain["low"] > 0.1
    assert gain["low"] <= gain["gain"] <= gain["high"]
    assert found["shuffled"]["mean"] < gain["gain"] / 2
    assert found["shuffled"]["p"] == pytest.approx(1 / 5)
    assert [t["year"] for t in found["unheld"]] == [2022, 2023, 2024]
    assert all(t["firms"] == 400 - 20 for t in found["unheld"])
    assert all(t["firms"] == 400 for t in found["every"])
    assert found["cohorts"][0]["held_at_risk"] == 20
    assert found["cohorts"][0]["knows_held"] > 0.9
    assert found["shuffled_strict"]["p"] == found["shuffled"]["p"]  # the same roles here
    json.dumps(found)
    nothing = fit.run(planted(signal=False), "ai", number=2)
    assert abs(nothing["gains"]["co-holding over text"]["gain"]) < 0.06


def test_a_firm_in_no_fund_can_be_left_out() -> None:
    """The smaller table keeps every column in step."""
    cohort, tables = planted(signal=True)[2022]
    inside = (cohort.weights > 0).any(axis=0)
    found = fit.covered(cohort, tables["ai"])
    assert 0 < len(found.place) == inside.sum() < 400
    assert found.place.tolist() == np.flatnonzero(inside).tolist()
    assert found.truth.tolist() == tables["ai"].truth[inside].tolist()
    assert found.text.shape == (inside.sum(), 2)


def test_the_share_of_shuffles_counts_the_real_one() -> None:
    """The share is never zero."""
    assert fit.beaten([0.0, 0.2], 0.1) == pytest.approx({"mean": 0.1, "high": 0.19, "p": 2 / 3})


def test_dropping_a_company_removes_it_from_every_fund() -> None:
    """The theme's likeness no longer reads a dropped stock."""
    cohort = planted(signal=True)[2022][0]
    whole = fit.coholding(cohort, "ai")
    cut = fit.coholding(cohort, "ai", without=list(range(1, 20)))
    assert whole[5] > 0.5
    assert cut[5] < whole[5]


def test_training_years_end_before_each_test() -> None:
    """Each training cohort's two years are over by the test's day."""
    assert all(y + study.YEARS <= test for test, before in fit.TRAINING.items() for y in before)


def test_two_identical_funds_overlap_in_full() -> None:
    """Crowding reports the shared weight and the concentration of the dollars."""
    weights = np.array([[0.5, 0.5, 0, 0], [0.5, 0.5, 0, 0]])
    cohort = cohorts.Cohort(
        day=DAY, ciks=[1, 2, 3, 4], names=["x"] * 4, sic=["3674"] * 4, market=np.full(4, 0.25),
        funds=["a", "b"], weights=weights, assets=np.array([1.0, 3.0]), themes=["ai", "ai"],
        held={}, dollars={}, audit={},
    )  # fmt: skip
    found = fit.crowding(cohort, "ai", 20)
    assert found["overlap"] == pytest.approx(1.0)
    assert found["concentration"] == pytest.approx(0.5)
    assert found["overlap_shuffled"] <= 1.0


def test_results_are_cut_to_five_places() -> None:
    """Counts and words stay as they are."""
    assert study.rounded({"a": [0.1234567, 3, "x"]}) == {"a": [0.12346, 3, "x"]}


def test_the_page_gives_the_results_of_the_run() -> None:
    """Each gain, test and label share on the page is the one in the results."""
    folder = Path(__file__).resolve().parents[1] / "docs" / "analyses"
    page = (folder / "fund-theme-disclosure.md").read_text()
    found = [json.loads(x) for x in (folder / "fund-theme-disclosure.jsonl").open()]
    labels = [json.loads(x) for x in (folder / "fund-theme-disclosure-labels.jsonl").open()]

    def cell(result: dict, name: str) -> str:
        """A gain as the page writes it, with no minus sign before a zero."""
        gain = result["gains"][name]
        low, mid, high = (
            f"{gain[k]:.3f}".replace("-0.000", "0.000") for k in ("low", "gain", "high")
        )
        return f"{mid} ({low} to {high})"

    for name in found[0]["gains"]:
        assert all(cell(result, name) in page for result in found)
    for result in found:
        for test in result["unheld"]:
            a, b = test[fit.TEXT], test[fit.BOTH]
            assert (
                f"| {test['year']} | {test['firms']:,} | {test['roles']} | {a['auc']:.3f} | "
                f"{b['auc']:.3f} | {a['log_loss']:.3f} | {b['log_loss']:.3f} |"
            ) in page
        for crowd in result["crowding"]:
            assert f"{crowd['overlap']:.2f} | {crowd['overlap_shuffled']:.2f} |" in page
    for ai, energy in zip(found[0]["cohorts"], found[1]["cohorts"], strict=True):
        linked = ai["market_value_linked"] / ai["market_value"]
        assert (
            f"| {ai['year']} | {ai['etfs']:,} | {ai['companies']:,} | {linked:.2%} | "
            f"{ai['ai_funds']} | {ai['ai_held']} | {energy['energy_funds']} | "
            f"{energy['energy_held']} | {ai['in_no_fund']:,} |"
        ) in page
    for theme, share in (("ai", 18), ("energy", 22)):
        mine = [x for x in labels if x["theme"] == theme and x["rule"]]
        assert len(mine) == 30
        assert sum(x["read"] for x in mine) == share
    assert sum(x["read"] for x in labels if not x["rule"]) == 10
