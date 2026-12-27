"""The tax that a dividend's source country withholds, by the holder's regime (#274, #2475).

A ticker's dividends come from one country (:func:`source_of`). Each country in
:data:`WITHHOLDING` gives its statutory rate. It also gives the rate that a resident of each
regime of :mod:`open_familyoffice.costs.tax` bears after treaty relief.
:mod:`open_familyoffice.costs.dividend_tax` nets the dividends of that rate, and credits it against
the regime's tax on them.
"""

from __future__ import annotations

from dataclasses import dataclass

from open_familyoffice.units import Ticker

# The codes of tax.REGIMES. tax.py imports this module, so it cannot import them from there.
REGIME_CODES = ("uk", "us", "au", "nz", "ae")


@dataclass(frozen=True)
class Withholding:
    """The tax that one country withholds on the dividends of its companies (#274, #2475).

    Attributes:
        country: The source country, as an ISO 3166 code, such as "US" or "CH", or
            :data:`UK_PROPERTY`.
        statutory: The rate that the country's law withholds when no treaty applies.
        borne: The rate that a resident of each regime bears after treaty relief, by regime
            code. A portfolio holder: an individual with less than 10% of the company.
        refund: True when the relief comes as a refund that the holder claims after the
            payment. False when the payer gives it at source.
        law: The URL of the statutory rate.
        treaties: The URL of the rate in ``borne``, by regime code.
    """

    country: str
    statutory: float
    borne: dict[str, float]
    refund: bool
    law: str
    treaties: dict[str, str]


IRS_TREATY_TABLE = "https://www.irs.gov/pub/irs-lbi/tax-treaty-table-1.pdf"
FEDLEX = "https://www.fedlex.admin.ch/eli/cc/"
US = "US"
SWITZERLAND = "CH"
CHINA = "CN"
# The payouts of a UK REIT, which are property income and not dividends (#4569).
UK_PROPERTY = "GB property income"
REIT_MANUAL = "https://www.gov.uk/hmrc-internal-manuals/investment-funds/ifm28005"
HMRC_DIGEST = (  # the "Property income dividends" column of its Table of Territories
    "https://assets.publishing.service.gov.uk/media/5b05425fed915d1317445ed2/"
    "DT_Digest_April_2018.pdf"
)
# A firm's note on Caishui [2014] No. 81: 10% on dividends paid through Stock Connect, and a
# resident of a country with a lower treaty rate can claim a refund.
STOCK_CONNECT = (
    "https://www.forvismazars.com/hk/en/insights/our-publications/tax-publications/"
    "hong-kong-tax-newsletters/shanghai-hong-kong-stock-connect-programme"
)

WITHHOLDING: dict[str, Withholding] = {
    w.country: w
    for w in (
        # IRS Tax Treaty Table 1 (Rev. May 2023), "Paid by U.S. Corporations—General": the
        # UK, Australia and New Zealand 15%. The UAE has no row, so "Other Countries", 30%.
        # A US resident has none withheld. Footnote mm applies the rate to RICs, such as an
        # ETF. The payer applies the treaty rate at source, on a Form W-8BEN.
        Withholding(
            US,
            0.30,
            {"uk": 0.15, "us": 0.0, "au": 0.15, "nz": 0.15, "ae": 0.30},
            False,
            IRS_TREATY_TABLE,
            dict.fromkeys(REGIME_CODES, IRS_TREATY_TABLE),
        ),  # fmt: skip
        # Switzerland withholds 35% (Verrechnungssteuergesetz, SR 642.21, Art. 13 para. 1
        # let. a). Art. 10 para. 2 of each treaty caps a portfolio holder's tax at 15%.
        # The URLs below are the treaties on fedlex. The holder reclaims the rest from the
        # Swiss Federal Tax Administration after the payment.
        Withholding(
            SWITZERLAND,
            0.35,
            dict.fromkeys(REGIME_CODES, 0.15),
            True,
            f"{FEDLEX}1966/371_385_384/de",
            {
                "uk": f"{FEDLEX}1978/1465_1465_1465/de",
                "us": f"{FEDLEX}1999/223/de",
                "au": f"{FEDLEX}2014/611/de",
                "nz": f"{FEDLEX}1981/1812_1812_1812/de",
                "ae": f"{FEDLEX}2012/736/de",
            },
        ),  # fmt: skip
        # China withholds 10% from each holder through Stock Connect, at source, whatever the
        # holder's country (#1547). PwC's table of treaties has 10% for the UK and the US, and
        # 15% for Australia and New Zealand, so no treaty lowers those. It has 7% for the UAE.
        # That refund needs a claim in China, so it isn't counted.
        Withholding(
            CHINA,
            0.10,
            dict.fromkeys(REGIME_CODES, 0.10),
            False,
            STOCK_CONNECT,
            dict.fromkeys(
                REGIME_CODES,
                "https://taxsummaries.pwc.com/peoples-republic-of-china/corporate/withholding-taxes",
            ),
        ),  # fmt: skip
        # A UK REIT pays property income less the basic rate of income tax, 20%. A UK holder's
        # own tax is less that 20% (``dividend_tax``). A holder in each other regime reclaims
        # the part above the treaty's 15% from HMRC.
        Withholding(
            UK_PROPERTY,
            0.20,
            {"uk": 0.20, "us": 0.15, "au": 0.15, "nz": 0.15, "ae": 0.15},
            True,
            REIT_MANUAL,
            {**dict.fromkeys(REGIME_CODES, HMRC_DIGEST), "uk": REIT_MANUAL},
        ),  # fmt: skip
    )
}
# The country a ticker's dividends come from when its registry entry names none, by the
# ticker's currency. A ticker in another currency has no source, and its dividends stay gross.
DEFAULT_SOURCES = {"USD": US, "CNY": CHINA}


def sources(code: str) -> tuple[str, ...]:
    """The URLs of the withholding rates that a regime's residents bear, without repeats.

    Args:
        code: The regime's code.

    Returns:
        Each source country's law and its treaty with the regime, in table order.
    """
    urls = (u for w in WITHHOLDING.values() for u in (w.law, w.treaties[code]))
    return tuple(dict.fromkeys(urls))


def source_of(ticker: Ticker) -> str:
    """The country that a ticker's dividends come from (#2475), or :data:`UK_PROPERTY`.

    Args:
        ticker: The ticker.

    Returns:
        :data:`UK_PROPERTY` for a UK REIT. Else its registry entry's ``dividend_source``, else
        the default for its currency (:data:`DEFAULT_SOURCES`), else "".
    """
    if ticker.uk_reit:
        return UK_PROPERTY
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
            :data:`WITHHOLDING`.
    """
    if regime not in REGIME_CODES:
        raise ValueError(f"no withholding for regime {regime!r}: one of {sorted(REGIME_CODES)}")
    if not source:
        return 0.0
    if source not in WITHHOLDING:
        raise ValueError(f"no withholding rates for dividends from {source!r}: one of "
                         f"{sorted(WITHHOLDING)}")  # fmt: skip
    return WITHHOLDING[source].borne[regime]
