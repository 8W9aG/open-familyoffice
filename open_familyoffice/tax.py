"""The tax on a strategy's results under five regimes (#9).

The regimes are those of the UK, the USA, Australia, New Zealand and the UAE.

Every evaluation reports its result after tax under a named regime. :func:`after_tax`
takes a year's trades and settled bets, and gives the tax and the result after it.

**Who pays.** An individual who is resident for tax, not a company and not a trader by
profession. The :class:`Profile` gives the taxpayer's marginal rates. Each :class:`Regime`
has a default profile, which its docstring states.

**What each regime states.**

- The tax year, and how gains are matched to purchases. The US, Australia and New Zealand
  match first in, first out. The UK matches same-day buys first, then buys in the next 30
  days, then the average cost of the Section 104 pool.
- The holding-period rules: the US long-term rate after more than a year, and Australia's
  50% discount after at least 12 months.
- The losses: what they offset, and what carries forward.
- The wash-sale rule. The US defers a loss when the same asset is bought within 30 days
  before or after. The UK's 30-day matching is that rule. Australia has no mechanical rule,
  only Part IVA, so the result notes it.
- Betting winnings, and prediction-market contracts. No government has guidance on
  prediction markets, so each regime takes the reading that charges tax, and says so.

**Checked or extract.** A regime's ``sourcing`` works as in :mod:`open_familyoffice.costs`.
It says whether the rules were read on the government's pages or in search extracts.

The rules are those of the tax year that :attr:`Regime.year` names. Rates change, so a
result names its regime and year.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from datetime import date

from open_familyoffice.costs import CHECKED, EXTRACT
from open_familyoffice.matching import (
    BET,
    FUTURE,
    PREDICTION,
    SPREAD_BET,
    Gain,
    Payoff,
    Trade,
    first_in,
    uk_matching,
)


@dataclass(frozen=True)
class Profile:
    """The taxpayer's marginal rates.

    Attributes:
        income: The marginal rate on ordinary income, as a fraction.
        gains: The rate on gains where the regime has its own: the UK's capital gains rate,
            or the US long-term rate. None where gains are taxed as income.
        itemizes: US only: whether the taxpayer itemizes, without which gambling losses
            give no deduction.
    """

    income: float
    gains: float | None = None
    itemizes: bool = True


@dataclass(frozen=True)
class Result:
    """A year's tax under one regime.

    Attributes:
        regime: The regime's code.
        year: The tax year's first day.
        pretax: The year's net result before tax: the gains less the losses, and the bets.
        tax: The tax, negative when a loss reduces the tax on other income.
        carried: The capital losses carried to the next year.
        notes: The rules the result rests on that a reader should check.
    """

    regime: str
    year: date
    pretax: float
    tax: float
    carried: float
    notes: tuple[str, ...] = ()

    @property
    def after_tax(self) -> float:
        """The year's result after tax."""
        return self.pretax - self.tax


@dataclass(frozen=True)
class Regime:
    """One country's rules for an individual investor.

    Attributes:
        code: The regime's code, a key of :data:`REGIMES`.
        name: The country.
        year: The tax year whose rules these are, such as "2026/27".
        start: The month and day the tax year starts, such as (4, 6) for the UK.
        profile: The default taxpayer.
        tax: The rule: from the year's gains and payoffs, the profile and the losses
            carried in, the tax, the losses carried out and the notes.
        matching: How sells are matched with buys: :func:`first_in` or :func:`uk_matching`.
        sources: The URLs of the rules.
        sourcing: :data:`CHECKED` or :data:`EXTRACT`.
    """

    code: str
    name: str
    year: str
    start: tuple[int, int]
    profile: Profile
    tax: Callable[[list[Gain], list[Payoff], Profile, float],
                  tuple[float, float, tuple[str, ...]]]  # fmt: skip
    matching: Callable[[Sequence[Trade]], list[Gain]]
    sources: tuple[str, ...]
    sourcing: str = CHECKED

    def year_of(self, day: date) -> date:
        """The first day of the tax year that ``day`` falls in.

        Args:
            day: Any day.

        Returns:
            The first day of its tax year.
        """
        start = date(day.year, *self.start)
        return start if day >= start else date(day.year - 1, *self.start)


def _us(gains: list[Gain], payoffs: list[Payoff], p: Profile,
        carried: float) -> tuple[float, float, tuple[str, ...]]:  # fmt: skip
    """US federal: short-term gains as income, long-term at the gains rate, §1256 at 60/40.

    Short- and long-term results net against each other, after the losses carried in (taken
    as short-term). A net loss offsets up to USD 3,000 of other income, and the rest carries
    forward. Betting and prediction-market winnings are income. Their losses deduct up to
    90% of them, capped at the winnings, and only when the taxpayer itemizes (from 2026).

    Args:
        gains: The year's realised gains and losses.
        payoffs: The year's settled bets and contracts.
        p: The taxpayer's rates.
        carried: The capital losses carried in.
    """
    short = sum(g.amount for g in gains if g.kind != FUTURE and g.held is not None
                and g.held <= 365) - carried  # fmt: skip
    long = sum(g.amount for g in gains if g.kind != FUTURE and (g.held or 0) > 365)
    futures = sum(g.amount for g in gains if g.kind == FUTURE)
    short, long = short + 0.4 * futures, long + 0.6 * futures
    gains_rate = p.income if p.gains is None else p.gains
    net = short + long
    if net >= 0:  # a loss on one side offsets the gain on the other
        tax = max(min(short, net), 0.0) * p.income + max(min(long, net), 0.0) * gains_rate
        out = 0.0
    else:
        offset = min(3000.0, -net)
        tax, out = -offset * p.income, -net - offset
    won = sum(x.amount for x in payoffs if x.amount > 0)
    lost = -sum(x.amount for x in payoffs if x.amount < 0)
    deduction = min(0.9 * lost, won) if p.itemizes else 0.0
    tax += (won - deduction) * p.income
    notes = ["Prediction-market contracts are taxed as gambling: no IRS guidance exists."]
    if any(g.deferred for g in gains):
        notes.append("A wash sale deferred a loss into a later buy's cost.")
    return tax, out, tuple(notes)


def _uk(gains: list[Gain], payoffs: list[Payoff], p: Profile,
        carried: float) -> tuple[float, float, tuple[str, ...]]:  # fmt: skip
    """The UK: net gains over the GBP 3,000 exemption, taxed at the gains rate.

    The year's losses offset its gains. Losses carried in then offset the rest, but only
    down to the exemption.

    Spread bets and bets are exempt, and their losses give no relief. Prediction-market
    contracts are taken as chargeable, like a contract for difference: HMRC has no guidance.

    Args:
        gains: The year's realised gains and losses.
        payoffs: The year's settled bets and contracts.
        p: The taxpayer's rates.
        carried: The capital losses carried in.
    """
    net = sum(g.amount for g in gains if g.kind != SPREAD_BET)
    net += sum(x.amount for x in payoffs if x.kind == PREDICTION)
    exempt = 3000.0
    if net <= 0:
        return 0.0, carried - net, ("Bets and spread bets are exempt.",)
    used = min(carried, max(net - exempt, 0.0))
    taxable = max(net - used - exempt, 0.0)
    rate = p.income if p.gains is None else p.gains
    return (
        taxable * rate,
        carried - used,
        (
            "Bets and spread bets are exempt.",
            "Prediction-market contracts are taxed as chargeable gains: HMRC has no guidance.",
        ),
    )


def _au(gains: list[Gain], payoffs: list[Payoff], p: Profile,
        carried: float) -> tuple[float, float, tuple[str, ...]]:  # fmt: skip
    """Australia: the net capital gain is income, after the 50% discount.

    The discount is for assets held at least 12 months.

    The year's losses and those carried in offset the gains before the discount. They go
    first against the gains with no discount, which leaves the most tax-free. Capital
    losses never offset other income. Bets are exempt for a recreational bettor.
    Prediction-market results are taken as income, with losses deductible.

    Args:
        gains: The year's realised gains and losses.
        payoffs: The year's settled bets and contracts.
        p: The taxpayer's rates.
        carried: The capital losses carried in.
    """
    discount = sum(g.amount for g in gains if g.amount > 0 and _twelve_months(g))
    plain = sum(g.amount for g in gains if g.amount > 0 and not _twelve_months(g))
    losses = carried - sum(g.amount for g in gains if g.amount < 0)
    from_plain = min(losses, plain)
    from_discount = min(losses - from_plain, discount)
    net = plain - from_plain + 0.5 * (discount - from_discount)
    income = sum(x.amount for x in payoffs if x.kind == PREDICTION)
    notes = [
        "Bets are exempt for a recreational bettor.",
        "Prediction-market results are taken as income: the ATO has no guidance.",
        "A sale and buy-back to realise a loss may fail under Part IVA (TR 2008/1).",
    ]
    return (net + income) * p.income, losses - from_plain - from_discount, tuple(notes)


def _twelve_months(g: Gain) -> bool:
    """Whether a gain qualifies for Australia's discount.

    The asset must be held at least 12 months, not counting the day it was bought or the day
    it was sold.

    Args:
        g: The gain, with the day its asset was bought.
    """
    bought = g.acquired or g.day
    try:
        anniversary = bought.replace(year=bought.year + 1)
    except ValueError:  # bought on 29 February
        anniversary = date(bought.year + 1, 3, 1)
    return g.day > anniversary


def _nz(gains: list[Gain], payoffs: list[Payoff], p: Profile,
        carried: float) -> tuple[float, float, tuple[str, ...]]:  # fmt: skip
    """New Zealand: every gain and loss is income at the marginal rate.

    Shares bought to sell are on revenue account. Any loss carried in comes off first.

    A strategy buys to sell, which is the purpose test's case. Bets are exempt for a
    recreational bettor. Prediction-market results are taken as income.

    Args:
        gains: The year's realised gains and losses.
        payoffs: The year's settled bets and contracts.
        p: The taxpayer's rates.
        carried: The capital losses carried in.
    """
    net = sum(g.amount for g in gains) - carried
    net += sum(x.amount for x in payoffs if x.kind == PREDICTION)
    notes = (
        "A buy-and-hold portfolio of foreign shares over NZD 50,000 is under the FIF "
        "rules instead: open_familyoffice.nz_fif computes them.",
        "Prediction-market results are taken as income: Inland Revenue has no guidance.",
        "A net loss is taken to offset other income, which Inland Revenue's pages don't state.",
    )
    return net * p.income, 0.0, notes


def _ae(_gains: list[Gain], _payoffs: list[Payoff], _p: Profile,
        _carried: float) -> tuple[float, float, tuple[str, ...]]:  # fmt: skip
    """The UAE: no personal income tax, so no tax on personal investment income.

    Args:
        _gains: The year's realised gains and losses.
        _payoffs: The year's settled bets and contracts.
        _p: The taxpayer's rates.
        _carried: The capital losses carried in.
    """
    return 0.0, 0.0, ("Speculation run as a business with turnover over AED 1 million a year "
                      "may fall under Corporate Tax.",)  # fmt: skip


@dataclass(frozen=True)
class Withholding:
    """The tax that one country withholds on the dividends of its companies (#274, #2475).

    Attributes:
        country: The source country, as an ISO 3166 code, such as "US" or "CH".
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
            dict.fromkeys(("uk", "us", "au", "nz", "ae"), IRS_TREATY_TABLE),
        ),  # fmt: skip
        # Switzerland withholds 35% (Verrechnungssteuergesetz, SR 642.21, Art. 13 para. 1
        # let. a). Each treaty's Art. 10 para. 2 caps a portfolio holder's tax at 15%: UK
        # SR 0.672.936.712 (b), US SR 0.672.933.61 (b), Australia SR 0.672.915.81 (b), New
        # Zealand SR 0.672.961.41, UAE SR 0.672.932.51 (b). The holder reclaims the rest
        # from the Swiss Federal Tax Administration after the payment.
        Withholding(
            SWITZERLAND,
            0.35,
            dict.fromkeys(("uk", "us", "au", "nz", "ae"), 0.15),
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
    )
}
# The country a ticker's dividends come from when its registry entry names none, by the
# ticker's currency. A ticker in another currency has no source, and its dividends stay gross.
DEFAULT_SOURCES = {"USD": US}


def _withholding_sources(code: str) -> tuple[str, ...]:
    """The URLs of the withholding rates that a regime's residents bear, without repeats.

    Args:
        code: The regime's code.

    Returns:
        Each source country's law and its treaty with the regime, in table order.
    """
    urls = (u for w in WITHHOLDING.values() for u in (w.law, w.treaties[code]))
    return tuple(dict.fromkeys(urls))


REGIMES: dict[str, Regime] = {
    r.code: replace(r, sources=(*r.sources, *_withholding_sources(r.code)))
    for r in (
        Regime(
            "uk",
            "United Kingdom",
            "2026/27",
            (4, 6),
            Profile(0.40, 0.24),
            _uk,
            uk_matching,
            (
                "https://www.gov.uk/capital-gains-tax/rates",
                "https://www.gov.uk/capital-gains-tax/losses",
                "https://www.gov.uk/government/publications/shares-and-capital-gains-tax-hs284"
                "-self-assessment-helpsheet/hs284-shares-and-capital-gains-tax-2025",
                "https://www.gov.uk/hmrc-internal-manuals/capital-gains-manual/cg56105",
            ),
        ),
        Regime(
            "us",
            "United States",
            "2026",
            (1, 1),
            Profile(0.32, 0.15),
            _us,
            lambda trades: first_in(trades, wash=True),
            (
                "https://www.irs.gov/taxtopics/tc409",
                "https://www.irs.gov/publications/p550",
                "https://www.irs.gov/irb/2025-45_IRB",
                "https://www.irs.gov/irb/2026-19_IRB",
            ),
        ),
        Regime(
            "au",
            "Australia",
            "2026-27",
            (7, 1),
            Profile(0.39),
            _au,
            first_in,
            (
                "https://www.ato.gov.au/individuals-and-families/investments-and-assets/"
                "capital-gains-tax/cgt-discount",
                "https://www.ato.gov.au/law/view/document?docid=TXR/TR20081/NAT/ATO/00001",
            ),
            EXTRACT,
        ),
        Regime(
            "nz",
            "New Zealand",
            "2026-27",
            (4, 1),
            Profile(0.33),
            _nz,
            first_in,
            (
                "https://www.ird.govt.nz/income-tax/income-tax-for-individuals/"
                "types-of-individual-income/share-investments",
            ),
        ),
        Regime(
            "ae",
            "United Arab Emirates",
            "2026",
            (1, 1),
            Profile(0.0),
            _ae,
            first_in,
            ("https://mof.gov.ae/en/public-finance/public-debt/retail-t-sukuk/",),
        ),
    )
}


def after_tax(regime: str | Regime, trades: Sequence[Trade], payoffs: Sequence[Payoff],
              year: date, *, profile: Profile | None = None,
              carried: float = 0.0) -> Result:  # fmt: skip
    """One tax year's tax and result after tax, under a named regime.

    Args:
        regime: The regime, or its code in :data:`REGIMES`.
        trades: Every trade up to the year's end, earlier years' too, so that sells match
            the buys they dispose of. Only the year's sells count.
        payoffs: The settled bets and contracts. Only the year's count.
        year: Any day in the tax year.
        profile: The taxpayer, by default the regime's.
        carried: The capital losses carried in from earlier years, not below 0.

    Returns:
        The year's result.

    Raises:
        ValueError: An unknown regime, a malformed trade or payoff, or a negative ``carried``.
    """
    rules = _rules(regime)
    if not math.isfinite(carried) or carried < 0:
        raise ValueError(f"carried losses must be a finite number not below 0: {carried}")
    for x in payoffs:
        if x.kind not in (BET, PREDICTION) or not math.isfinite(x.amount):
            raise ValueError(f"a payoff needs a finite amount, and the kind bet or "
                             f"prediction: {x}")  # fmt: skip
    return _year(rules, rules.matching(trades), payoffs, year, profile, carried)


def _rules(regime: str | Regime) -> Regime:
    """A regime, from itself or its code.

    Args:
        regime: The regime, or its code in :data:`REGIMES`.

    Returns:
        The regime.

    Raises:
        ValueError: It is neither a regime nor a code in :data:`REGIMES`.
    """
    rules = REGIMES[regime] if isinstance(regime, str) and regime in REGIMES else regime
    if not isinstance(rules, Regime):
        raise ValueError(f"no tax regime {regime!r}: one of {sorted(REGIMES)}")
    return rules


def _year(rules: Regime, gains: Sequence[Gain], payoffs: Sequence[Payoff], year: date,
          profile: Profile | None, carried: float) -> Result:  # fmt: skip
    """One tax year's result, from gains already matched.

    Args:
        rules: The regime.
        gains: The realised gains of every year (``rules.matching``).
        payoffs: The settled bets and contracts.
        year: Any day in the tax year.
        profile: The taxpayer, or None for the regime's.
        carried: The capital losses carried in.

    Returns:
        The year's result.
    """
    start = rules.year_of(year)
    end = date(start.year + 1, *rules.start)
    within = [g for g in gains if start <= g.day < end]
    settled = [x for x in payoffs if start <= x.day < end]
    tax, out, notes = rules.tax(within, settled, profile or rules.profile, carried)
    pretax = sum(g.result for g in within) + sum(x.amount for x in settled)
    return Result(rules.code, start, pretax, tax, out, notes)


def yearly_tax(regime: str, trades: Sequence[Trade]) -> dict[date, float]:
    """The tax of each of the trades' tax years, with each year's losses carried to the next.

    Positions still open at the end aren't sold, so their gains aren't taxed.

    Args:
        regime: The regime's code (:data:`REGIMES`).
        trades: Every fill, with no short position.

    Returns:
        The first day of each tax year with a trade, and the tax of that year, in currency.
    """
    if not trades:
        return {}
    rules = _rules(regime)
    gains = rules.matching(trades)  # once: each year takes its own from all of them (#859)
    taxes, carried = dict[date, float](), 0.0
    for start in sorted({rules.year_of(t.day) for t in trades}):
        result = _year(rules, gains, [], start, None, carried)
        taxes[start], carried = result.tax, result.carried
    return taxes
