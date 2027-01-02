"""Build each cohort of the study on thematic fund holdings from what was public (#5258).

A cohort is a 31 December. It reads only fund reports that were filed by that day. It joins a
CUSIP to a company only through files and filings with a date up to that day.
"""

# ruff: noqa: S608  # the queries hold only this file's constants and local paths

from __future__ import annotations

import re
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import duckdb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fund_theme_rules as rules  # noqa: E402  (a script beside this one)

COHORTS = tuple(date(y, 12, 31) for y in range(2020, 2025))
STALE = timedelta(days=200)  # a fund whose last report is older has closed or stopped
MARKET = "VANGUARD TOTAL STOCK MARKET INDEX FUND"  # the largest total-market fund
FEWEST = 10  # the fewest linked stocks of a fund that the vectors read
FOCUS = 0.30  # the least share in one industry, as in He, Hsu, Tamoni and Zhang (2026)
DOMESTIC = 0.50  # the least share of net assets in linked US stocks
_SUFFIX = re.compile(
    r"\b(?:inc|corp|corporation|co|company|ltd|limited|plc|llc|lp|the|class [a-c]|cl [a-c]|new|"
    r"holdings?|group|com|de)\b|[^a-z0-9 ]",
)


@dataclass(frozen=True)
class Cohort:
    """What was public on one day.

    Attributes:
        day: The day.
        ciks: The companies in the market fund that were linked, in order.
        names: Each company's name at the SEC.
        sic: Each company's industry code.
        market: Each company's weight in the market fund, which sum to one.
        funds: The name of each fund that the vectors read.
        weights: The funds' weights on the companies. Each row sums to one.
        assets: Each fund's net assets, in dollars.
        themes: Each fund's theme, or None.
        held: For each theme, whether any theme fund holds the company.
        dollars: For each theme, its funds' dollars in each company.
        audit: The counts for the page.
    """

    day: date
    ciks: list[int]
    names: list[str]
    sic: list[str]
    market: np.ndarray
    funds: list[str]
    weights: np.ndarray
    assets: np.ndarray
    themes: list[str | None]
    held: dict[str, np.ndarray]
    dollars: dict[str, np.ndarray]
    audit: dict[str, float]


def plain(name: str) -> str:
    """A company's name with its case, marks and legal form dropped.

    Args:
        name: The name.

    Returns:
        The name's own words.
    """
    return " ".join(_SUFFIX.sub(" ", name.lower().replace("&", " and ")).split())


def sector(sic: str) -> str:
    """The industry of an SIC code: its first two digits.

    Args:
        sic: The code.

    Returns:
        The two digits, or "00" with no code.
    """
    return sic.zfill(4)[:2] if sic else "00"


class Linker:
    """Joins a CUSIP to a company, from what was public on one day."""

    def __init__(
        self,
        tickers: Iterable[tuple[str, str, str]],
        companies: Iterable[tuple[int, str, str, str, str]],
    ) -> None:
        """Read the two tables, already cut to the day.

        Args:
            tickers: CUSIP, ticker and the first day that showed them, oldest first.
            companies: CIK, name, SIC code, ticker and the last day shown, oldest first.
        """
        self.ticker = {cusip: re.sub(r"[^A-Z]", "", t.upper()) for cusip, t, _ in tickers}
        self.by_ticker: dict[str, tuple[int, str, str]] = {}
        self.by_name: dict[str, tuple[int, str, str]] = {}
        for cik, name, sic, ticker, _ in companies:
            if ticker:
                self.by_ticker[re.sub(r"[^A-Z]", "", ticker)] = (cik, name, sic)
            self.by_name[plain(name)] = (cik, name, sic)

    def find(self, cusip: str, issuer: str) -> tuple[int, str, str] | None:
        """The company behind a CUSIP.

        Args:
            cusip: The CUSIP.
            issuer: The issuer's name in the fund's report.

        Returns:
            The CIK, name and SIC code, by ticker first and then by name, or None.
        """
        ticker = self.ticker.get(cusip, "")
        return self.by_ticker.get(ticker) or self.by_name.get(plain(issuer))

    def find_all(
        self, holdings: Iterable[tuple[str, str]]
    ) -> dict[str, tuple[int, str, str] | None]:
        """The company behind each CUSIP, trying each name that a fund gives it in turn.

        Args:
            holdings: Each holding's CUSIP and issuer.

        Returns:
            The company, or None, by CUSIP.
        """
        out: dict[str, tuple[int, str, str] | None] = {}
        for cusip, issuer in holdings:
            if out.get(cusip) is None:
                out[cusip] = self.find(cusip, issuer)
        return out


def joins(db: duckdb.DuckDBPyConnection, work: Path, day: date) -> Linker:
    """The join from a CUSIP to a company, as it stood on a day.

    Args:
        db: The database.
        work: The work folder of ``fund_theme_data.py``.
        day: The day.

    Returns:
        The join.
    """
    stamp = day.strftime("%Y%m%d")
    tickers = db.execute(
        f"select cusip, ticker, first from '{work}/tickers.parquet' where first <= ? "
        "order by first, ticker",
        [stamp],
    ).fetchall()
    companies = db.execute(
        f"select cik, name, sic, ticker, least(last, ?) seen from '{work}/companies.parquet' "
        "where first <= ? order by seen, first, cik",
        [stamp, stamp],
    ).fetchall()
    return Linker(tickers, companies)


def public(
    db: duckdb.DuckDBPyConnection, work: Path, day: date
) -> tuple[list[tuple[str, str, float]], list[tuple[str, str, str, float]]]:
    """Each fund's newest report that was filed by a day, and its stocks.

    Args:
        db: The database.
        work: The work folder of ``fund_theme_data.py``.
        day: The day.

    Returns:
        Each report's accession number, fund name and net assets. Then each holding's accession
        number, CUSIP, issuer and dollars.
    """
    # An amendment replaces its report, because it has the same period and a later filing.
    db.execute(
        f"""create table report as select *, rtrim(name) title
        from read_parquet('{work}/funds/*.funds.parquet')
        where filed <= ? and filed > ? and (named or coalesce(flagged <= ?, false) or name = ?)
        and regexp_full_match(series, 'S[0-9]+')
        qualify row_number() over (partition by series
            order by period desc, filed desc, accession desc) = 1""",
        [day, day - STALE, day.isoformat(), MARKET],
    )
    reports = db.execute(
        "select accession, title, greatest(assets, 0) from report order by 1"
    ).fetchall()
    lines = db.execute(
        f"""select h.accession, h.cusip, min(h.issuer), sum(h.value)
        from read_parquet('{work}/funds/*.holdings.parquet') h join report using (accession)
        where h.cusip is not null and h.value > 0 group by 1, 2 order by 1, 2"""
    ).fetchall()
    return reports, lines


def chosen(
    value: np.ndarray, assets: np.ndarray, industries: np.ndarray, themed: np.ndarray
) -> np.ndarray:
    """Which funds the vectors read: US stock funds with much in one industry, and the themes'.

    Args:
        value: The funds' dollars in each company.
        assets: The funds' net assets.
        industries: Each company's industry.
        themed: Whether each fund has a theme.

    Returns:
        True for each fund that counts.
    """
    total = value.sum(axis=1)
    enough = (value > 0).sum(axis=1) >= FEWEST
    by_industry = [value[:, industries == i].sum(axis=1) for i in sorted(set(industries))]
    focused = np.max(by_industry, axis=0) >= FOCUS * total
    # A theme's funds hold many foreign stocks, so they need not be domestic.
    out: np.ndarray = enough & (themed | (focused & (total >= DOMESTIC * assets)))
    return out


def build(work: Path, day: date) -> Cohort:
    """Build one cohort.

    Args:
        work: The work folder of ``fund_theme_data.py``.
        day: The cohort's day.

    Returns:
        The cohort.
    """
    db = duckdb.connect()
    linker = joins(db, work, day)
    reports, lines = public(db, work, day)
    found = linker.find_all((cusip, issuer) for _, cusip, issuer, _ in lines)
    yardstick = next(a for a, title, _ in reports if title == MARKET)
    yard = [(found[c], v) for a, c, _, v in lines if a == yardstick]
    firms = {c[0]: c[1:] for c, _ in yard if c is not None}
    ciks = sorted(firms)
    row = {a: n for n, (a, _, _) in enumerate(reports)}
    place = {cik: n for n, cik in enumerate(ciks)}
    value = np.zeros((len(reports), len(ciks)))
    for accession, cusip, _, dollars in lines:
        company = found[cusip]
        if company is not None and company[0] in place:
            value[row[accession], place[company[0]]] += dollars
    market = value[row[yardstick]].copy()
    value[row[yardstick]] = 0.0  # the yardstick is no fund of the study
    themes, assets = [rules.theme(t) for _, t, _ in reports], np.array([a for *_, a in reports])
    industries = np.array([sector(firms[c][1]) for c in ciks])
    keep = np.flatnonzero(
        chosen(value, assets, industries, np.array([t is not None for t in themes]))
    )
    dollars_in = {t: value[[x == t for x in themes]].sum(axis=0) for t in rules.THEMES}
    audit = {"etfs": len(reports) - 1, "market_lines": len(yard),
             "market_linked": sum(c is not None for c, _ in yard),
             "market_value": sum(v for _, v in yard), "market_value_linked": float(market.sum()),
             "companies": len(ciks), "vector_funds": len(keep)}  # fmt: skip
    for theme, dollars_held in dollars_in.items():
        mine = [x == theme for x in themes]
        audit |= {f"{theme}_funds": sum(mine), f"{theme}_fund_assets": float(assets[mine].sum()),
                  f"{theme}_linked_dollars": float(dollars_held.sum()),
                  f"{theme}_held": int((dollars_held > 0).sum())}  # fmt: skip
    return Cohort(
        day=day, ciks=ciks, names=[firms[c][0] for c in ciks], sic=[firms[c][1] for c in ciks],
        market=market / market.sum(), funds=[reports[n][1] for n in keep],
        weights=value[keep] / value[keep].sum(axis=1, keepdims=True), assets=assets[keep],
        themes=[themes[n] for n in keep], dollars=dollars_in, audit=audit,
        held={t: d > 0 for t, d in dollars_in.items()},
    )  # fmt: skip
