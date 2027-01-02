"""The tax on dividends, in the tax year they are paid, under each regime (#432).

``tax.py`` taxes trades and settled bets. This module adds each dividend in the tax year of
its pay day, at the regime's dividend rule. A credit for the foreign tax withheld comes off.
The credit is capped at the tax due on the dividends, as each regime's relief is.

**The tax withheld.** A ticker's dividends come from one country.
:mod:`open_familyoffice.withholding` gives the rate that a resident of each regime bears
there, after treaty relief (#2475). Where the relief comes as a refund, as in Switzerland, the
refund is taken as claimed and received on the pay day. The holder in fact receives it some
months later. A Swiss company's repayment of its capital contribution reserves bears no
withholding (Verrechnungssteuergesetz Art. 5 para. 1bis). The model doesn't know which
payments those are, so it withholds on every payment, which can overstate the tax.

- **UK** (2026/27): a GBP 500 dividend allowance, then 10.75%, 35.75% or 39.35% by the
  taxpayer's band ([gov.uk](https://www.gov.uk/tax-on-dividends)). Foreign Tax Credit Relief
  gives credit for the foreign tax withheld
  ([gov.uk](https://www.gov.uk/tax-foreign-income/taxed-twice)).
  A payout of a UK REIT is property income, and not a dividend (#4569). It is taxed at the
  taxpayer's income rate, with no allowance, less the 20% that the REIT withheld
  ([HMRC](https://www.gov.uk/hmrc-internal-manuals/investment-funds/ifm28005)). A REIT can also
  pay an ordinary dividend. The data doesn't say which payouts those are, so each one is
  taken as property income, which can overstate the tax.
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
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime

from open_familyoffice.costs.matching import Trade
from open_familyoffice.costs.tax import REGIMES, Profile, yearly_tax
from open_familyoffice.withholding import UK_PROPERTY, withheld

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
        source: The country the dividend comes from (``withholding.source_of``), or "" when it isn't
            known. Only a dividend from a country in ``withholding.WITHHOLDING`` is withheld.
    """

    ticker: str
    day: date
    net: float
    source: str = ""


def net_dividends(dividends: dict[str, dict[datetime, float]], sources: dict[str, str],
                  regime: str) -> dict[str, dict[datetime, float]]:  # fmt: skip
    """Each ticker's dividends net of the tax withheld under ``regime``.

    A ticker with no source country is left gross. ``withholding.withheld`` raises
    ValueError for an unknown regime, or for a source country with no rates.

    Args:
        dividends: Each ticker's dividends, by time.
        sources: The country each ticker's dividends come from (``withholding.source_of``).
        regime: The holder's regime.

    Returns:
        The dividends, net.
    """
    withheld("", regime)  # checks the regime, also when there are no dividends
    kept = {t: 1 - withheld(sources[t], regime) for t in dividends}
    return {t: {k: v * kept[t] for k, v in d.items()} for t, d in dividends.items()}


def kept_shares(sources: Mapping[str, str], regime: str) -> dict[str, float]:
    """The share of each ticker's dividends that a holder keeps after the tax withheld.

    Args:
        sources: The country each ticker's dividends come from (``withholding.source_of``).
        regime: The holder's regime.

    Returns:
        The share, by ticker, for each ticker that has tax withheld.
    """
    return {t: 1 - rate for t, s in sources.items() if (rate := withheld(s, regime))}


def for_side(dividends: Mapping[str, Mapping[datetime, float]], weights: Mapping[str, float],
             kept: Mapping[str, float]) -> dict[str, Mapping[datetime, float]]:  # fmt: skip
    """A period's dividends as each side has them: net for a holder, gross for a short (#5170).

    A short pays the lender the whole dividend. The tax withheld is the holder's alone.

    Args:
        dividends: Each ticker's dividends a unit, net of the tax withheld, by ex-date.
        weights: Each ticker's weight over the period. A weight below 0 is a short.
        kept: The share of a dividend that a holder keeps (:func:`kept_shares`).

    Returns:
        The dividends. Those of a short are before the tax.
    """
    short = {t for t, w in weights.items() if w < 0}
    return {t: {x: d / kept[t] for x, d in ds.items()} if t in short and t in kept else ds
            for t, ds in dividends.items()}  # fmt: skip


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
    payer = profile or REGIMES[regime].profile
    owed = 0.0
    for rent in (False, True):  # a UK holder's property income is taxed apart (#4569)
        parts = [gross_and_withheld(d, regime) for d in dividends
                 if (regime == "uk" and d.source == UK_PROPERTY) is rent]  # fmt: skip
        gross = sum(g for g, _ in parts)
        tax = gross * payer.income if rent else due(regime, payer, gross)
        owed += tax - min(sum(w for _, w in parts), tax)
    return owed


def yearly(
    regime: str,
    trades: Sequence[Trade],
    dividends: Sequence[Dividend],
    marks: Mapping[tuple[str, date], float] | None = None,
) -> dict[date, float]:
    """The tax on the trades (``tax.yearly_tax``) and on the dividends, by tax year.

    Args:
        regime: The regime's code.
        trades: Every fill.
        dividends: The dividends received.
        marks: The funds' prices for the UK's deemed-disposal election
            (``offshore_funds.marks``, #2915), or None for no election.

    Returns:
        The first day of each tax year with a trade or a dividend, and the tax of that year,
        in currency.
    """
    rules = REGIMES[regime]
    years: dict[date, list[Dividend]] = {}
    for d in dividends:
        years.setdefault(rules.year_of(d.day), []).append(d)
    taxes = yearly_tax(regime, trades, marks)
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
