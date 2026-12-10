"""The tax on dividends, in the tax year they are paid, under each regime (#432).

``tax.py`` taxes trades and settled bets. This module adds each dividend in the tax year of
its pay day, at the regime's dividend rule. A credit for the foreign tax withheld comes off.
The credit is capped at the tax due on the dividends, as each regime's relief is.

**The tax withheld.** A ticker's dividends come from one country (:func:`source_of`), and
``tax.WITHHOLDING`` gives the rate that each regime's resident bears there, after treaty
relief (#2475). Where the relief comes as a refund, as in Switzerland, the refund is taken
as claimed and received on the pay day. The holder in fact receives it some months later.
A Swiss company's repayment of its capital contribution reserves bears no withholding
(Verrechnungssteuergesetz Art. 5 para. 1bis). The model doesn't know which payments those
are, so it withholds on every payment, which can overstate the tax.

- **UK** (2026/27): a GBP 500 dividend allowance, then 10.75%, 35.75% or 39.35% by the
  taxpayer's band ([gov.uk](https://www.gov.uk/tax-on-dividends)). Foreign Tax Credit Relief
  gives credit for the foreign tax withheld
  ([gov.uk](https://www.gov.uk/tax-foreign-income/taxed-twice)).
- **US**: qualified dividends take the long-term capital-gain rate (IRS Publication 550,
  2025). A dividend qualifies only when the stock was held more than 60 days of the 121 days
  around its ex-date. The harness doesn't check that, so every dividend is taken as
  qualified, and the notes say so.
- **Australia**: dividends are income. The foreign income tax offset gives credit for the
  foreign tax withheld. The ATO's page refused automated requests, so this rule is an extract.
- **New Zealand**: dividends from foreign companies are taxable income, with a foreign tax
  credit ([ird.govt.nz](https://www.ird.govt.nz/income-tax/income-tax-for-individuals/
  types-of-individual-income/share-investments)). This holds below NZD 50,000 of foreign
  shares at cost. Above it the FIF rules apply, which aren't modelled.
- **UAE**: none, as for its other income (``tax.py``).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime

from open_familyoffice.matching import Trade
from open_familyoffice.tax import (
    DEFAULT_SOURCES,
    REGIMES,
    WITHHOLDING,
    Profile,
    yearly_tax,
)
from open_familyoffice.units import Ticker

UK_ALLOWANCE = 500.0  # GBP of dividends a year that bear no tax (2026/27)
# The UK's dividend rate for each band, keyed by the band's income rate (2026/27).
UK_RATES = {0.20: 0.1075, 0.40: 0.3575, 0.45: 0.3935}


@dataclass(frozen=True)
class Dividend:
    """A dividend paid on a long position, as the holder receives it.

    Attributes:
        ticker: The ticker.
        day: Its pay day, or its ex-date when the pay date isn't known.
        net: The cash received, in currency, after any tax withheld.
        source: The country the dividend comes from (:func:`source_of`), or "" when it isn't
            known. Only a dividend from a country in ``tax.WITHHOLDING`` is withheld.
    """

    ticker: str
    day: date
    net: float
    source: str = ""


def source_of(ticker: Ticker) -> str:
    """The country that a ticker's dividends come from (#2475).

    Args:
        ticker: The ticker.

    Returns:
        Its registry entry's ``dividend_source``, else the default for its currency
        (``tax.DEFAULT_SOURCES``), else "".
    """
    return ticker.dividend_source or DEFAULT_SOURCES.get(ticker.currency, "")


def withheld(source: str, regime: str) -> float:
    """The rate of tax that a resident of a regime bears on a dividend from a country.

    Args:
        source: The country the dividend comes from, or "" when it isn't known.
        regime: The holder's regime.

    Returns:
        The rate after treaty relief, as a fraction. 0 when the source is "".

    Raises:
        ValueError: An unknown regime, or a source country with no rates in
            ``tax.WITHHOLDING``.
    """
    if regime not in REGIMES:
        raise ValueError(f"no withholding for regime {regime!r}: one of {sorted(REGIMES)}")
    if not source:
        return 0.0
    if source not in WITHHOLDING:
        raise ValueError(f"no withholding rates for dividends from {source!r}: one of "
                         f"{sorted(WITHHOLDING)}")  # fmt: skip
    return WITHHOLDING[source].borne[regime]


def net_dividends(dividends: dict[str, dict[datetime, float]], sources: dict[str, str],
                  regime: str) -> dict[str, dict[datetime, float]]:  # fmt: skip
    """Each ticker's dividends net of the tax withheld under ``regime``.

    A ticker with no source country is left gross.

    Args:
        dividends: Each ticker's dividends, by time.
        sources: The country each ticker's dividends come from (:func:`source_of`).
        regime: The holder's regime.

    Returns:
        The dividends, net.

    Raises:
        ValueError: An unknown regime, or a source with no rates (:func:`withheld`).
    """
    withheld("", regime)  # checks the regime, also when there are no dividends
    kept = {t: 1 - withheld(sources[t], regime) for t in dividends}
    return {t: {k: v * kept[t] for k, v in d.items()} for t, d in dividends.items()}


def gross_and_withheld(d: Dividend, regime: str) -> tuple[float, float]:
    """A dividend's gross amount and the tax withheld from it, under a regime.

    Args:
        d: The dividend.
        regime: The holder's regime.

    Returns:
        The gross amount and the tax withheld, in currency.
    """
    rate = withheld(d.source, regime)
    gross = d.net / (1 - rate)
    return gross, gross - d.net


def due(regime: str, profile: Profile, gross: float) -> float:
    """The tax due on a year's gross dividends, before any credit.

    Args:
        regime: The regime's code.
        profile: The taxpayer's rates.
        gross: The year's gross dividends.

    Returns:
        The tax.
    """
    if regime == "uk":
        return max(gross - UK_ALLOWANCE, 0.0) * UK_RATES[profile.income]
    if regime == "us":
        return gross * (profile.income if profile.gains is None else profile.gains)
    return gross * profile.income  # Australia and New Zealand tax it as income; the UAE at 0


def year_tax(regime: str, dividends: Sequence[Dividend], profile: Profile | None = None) -> float:
    """One tax year's tax on its dividends, less the credit for the tax withheld.

    Args:
        regime: The regime's code.
        dividends: The year's dividends.
        profile: The taxpayer, by default the regime's.

    Returns:
        The tax, never below 0: the credit is capped at the tax due.
    """
    parts = [gross_and_withheld(d, regime) for d in dividends]
    tax = due(regime, profile or REGIMES[regime].profile, sum(g for g, _ in parts))
    return tax - min(sum(w for _, w in parts), tax)


def yearly(
    regime: str, trades: Sequence[Trade], dividends: Sequence[Dividend]
) -> dict[date, float]:
    """The tax on the trades (``tax.yearly_tax``) and on the dividends, by tax year.

    Args:
        regime: The regime's code.
        trades: Every fill.
        dividends: The dividends received.

    Returns:
        The first day of each tax year with a trade or a dividend, and the tax of that year,
        in currency.
    """
    rules = REGIMES[regime]
    years: dict[date, list[Dividend]] = {}
    for d in dividends:
        years.setdefault(rules.year_of(d.day), []).append(d)
    taxes = yearly_tax(regime, trades)
    for start, found in years.items():
        taxes[start] = taxes.get(start, 0.0) + year_tax(regime, found)
    return taxes


def total(regime: str, trades: Sequence[Trade], dividends: Sequence[Dividend]) -> float:
    """The tax on the trades and on the dividends, each by its tax year (:func:`yearly`).

    Args:
        regime: The regime's code.
        trades: Every fill.
        dividends: The dividends received.

    Returns:
        The tax, in currency.
    """
    return math.fsum(yearly(regime, trades, dividends).values())
