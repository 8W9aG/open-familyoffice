"""The cost of trading on each venue: fees, the spread, price impact and carry (#9).

A backtest charges both legs of every round trip, by size and venue, before any other test
(`docs/soundness.md`, O12). Estimates of trading costs differ by an order of magnitude
between studies, so each :class:`CostModel` names its source and the date it was read.

**The spread comes from the data.** Pass the price that the fill paid, such as the ask for a
buy. Or pass the mid with the quoted ``spread``, and :meth:`CostModel.charge` adds half of it.
A model never assumes a spread of its own. A maker fill rests at its limit, so it pays no
spread and no impact, but it may never fill (`docs/soundness.md`, prediction markets).

**Checked or extract.** Some venues' fee pages refuse automated reading. A model's
``sourcing`` is :data:`CHECKED` when its numbers were read on the venue's page. It is
:data:`EXTRACT` when they come from a search extract of that page. Confirm an extract in a
browser before a result rests on it.

**A dated fee.** A venue that began to charge during a replay's span gives the date in
``since``. With ``new_markets``, only a market listed on or after that date pays, for its whole
life, as at Polymarket's crypto markets. Otherwise each fill on or after that date pays.
:meth:`CostModel.charged_from` gives the time from which one market's fills pay (#2507).
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime

CHECKED = "checked"  # read on the venue's own page
EXTRACT = "extract"  # from a search extract of the venue's page: confirm it before use
SOURCINGS = (CHECKED, EXTRACT)

Fee = Callable[[float, float, bool], float]  # (price, quantity, maker) -> the fee in currency
ALWAYS = datetime.min.replace(tzinfo=UTC)  # charged_from of a market that pays on every fill
NEVER = datetime.max.replace(tzinfo=UTC)  # charged_from of a market that pays on no fill


@dataclass(frozen=True)
class CostModel:
    """How one venue charges a fill, and what it charges to hold a position.

    Attributes:
        venue: The venue's id, a key of :data:`VENUES`.
        fee: The venue's fee for one fill, from its price, its quantity and whether it was a
            maker fill.
        source: The URL of the fee rule.
        read: When the source was read, as an ISO 8601 date.
        sourcing: :data:`CHECKED` or :data:`EXTRACT`.
        commission: The share of a market's net winnings that the venue takes when the
            market settles, such as an exchange's commission on bets. Zero for most venues.
        days_in_year: The days in a year of :meth:`carry`, such as 360 for USD margin.
        margin_spread: The yearly rate over the bill rate on borrowed cash, such as a
            broker's margin rate less its benchmark (#554).
        borrow_fee: The yearly fee on the value held short, a default for every stock where
            the repo has no borrow rate for each one (#554).
        notes: What the model leaves out, such as a fee that applies to few accounts.
        since: The ISO 8601 date from which the venue charged ``fee``, or empty when it
            charged it over every replay's span. Before it, a fill paid no fee.
        since_source: The URL that gives ``since``.
        new_markets: Whether ``since`` applies to the date that a market was listed, not to
            the date of each fill. Then a market listed before ``since`` never pays.
    """

    venue: str
    fee: Fee
    source: str
    read: str
    sourcing: str
    commission: float = 0.0
    days_in_year: int = 365
    margin_spread: float = 0.0
    borrow_fee: float = 0.0
    notes: str = ""
    since: str = ""
    since_source: str = ""
    new_markets: bool = False

    def charged_from(self, opened: datetime) -> datetime:
        """The time from which the fills of one market pay ``fee``.

        Args:
            opened: When the market was listed.

        Returns:
            :data:`ALWAYS` when the venue has no ``since``. With ``new_markets``,
            :data:`ALWAYS` for a market listed on or after ``since``, and :data:`NEVER` for one
            listed before. Otherwise the start of ``since``, in UTC.
        """
        if not self.since:
            return ALWAYS
        start = datetime.combine(date.fromisoformat(self.since), datetime.min.time(), UTC)
        if not self.new_markets:
            return start
        return ALWAYS if opened >= start else NEVER

    def charge(self, price: float, quantity: float, *, maker: bool = False,
               spread: float = 0.0, impact: float = 0.0) -> float:  # fmt: skip
        """The cost of one fill, in currency: the fee, half the spread and the impact.

        Args:
            price: The price of one unit: the price paid, or the mid when ``spread`` is set.
            quantity: The units filled, positive for a buy or a sell.
            maker: Whether the fill rested on the book at its limit.
            spread: The quoted spread at the fill, from the data, when ``price`` is the mid.
            impact: The price impact as a share of the price, such as from a square-root
                model of the order's size against the volume.

        Returns:
            The cost, never negative. A maker pays the fee only.

        Raises:
            ValueError: The price, the quantity, the spread or the impact is negative, or not
                a finite number.
        """
        for name, value in (("price", price), ("quantity", quantity), ("spread", spread),
                            ("impact", impact)):  # fmt: skip
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{name} must be a finite number not below 0: {value}")
        fee = self.fee(price, quantity, maker)
        if maker:
            return fee
        return fee + quantity * (spread / 2 + impact * price)

    def round_trip(self, entry: float, exit: float, quantity: float, *, maker: bool = False,
                   spreads: tuple[float, float] = (0.0, 0.0)) -> float:  # fmt: skip
        """The cost of both legs of a round trip: :meth:`charge` at the entry and the exit.

        Args:
            entry: The entry's price.
            exit: The exit's price.
            quantity: The units, the same on both legs.
            maker: Whether both legs were maker fills.
            spreads: The quoted spread at the entry and at the exit.

        Returns:
            The cost of the two fills.
        """
        return (self.charge(entry, quantity, maker=maker, spread=spreads[0])
                + self.charge(exit, quantity, maker=maker, spread=spreads[1]))  # fmt: skip

    def settle(self, net_winnings: float) -> float:
        """The venue's commission when a market settles: a share of the net winnings.

        Args:
            net_winnings: The account's net result on the market, negative for a loss.

        Returns:
            The commission. A market that the account lost pays none.
        """
        return self.commission * max(net_winnings, 0.0)

    def carry(self, value: float, days: float, rate: float) -> float:
        """The cost of holding a position: margin interest, a borrow fee, or cash locked up.

        Args:
            value: The position's value, or the cash it locks until it resolves.
            days: How many days it is held.
            rate: The yearly rate, such as the broker's margin rate, a stock's borrow rate,
                or the cost of capital of money locked until a market resolves.

        Returns:
            The cost: ``value × rate × days / days_in_year``.
        """
        return value * rate * days / self.days_in_year


def up_to(amount: float, step: float) -> float:
    """``amount`` rounded up to a whole number of ``step``, such as to the next cent.

    Floating point can put a product a hair above a whole step, such as
    0.07 × 100 × 0.5 × 0.5 = 1.7500000000000002. A tiny tolerance keeps it on that step.

    Args:
        amount: The amount to round.
        step: The step, such as 0.01 for a cent.

    Returns:
        The rounded amount.
    """
    return math.ceil(round(amount / step, 9)) * step


def _ibkr_fixed(price: float, quantity: float, _maker: bool) -> float:
    """IBKR Pro Fixed: USD 0.005 a share, at least USD 1.00 an order, at most 1% of its value.

    The Fixed plan includes the exchange and regulatory fees, and maker fills pay the same.

    Args:
        price: The price of one unit.
        quantity: The units filled.
        _maker: Whether the fill rested on the book.
    """
    return min(max(0.005 * quantity, 1.00), 0.01 * price * quantity)


def _kalshi(price: float, quantity: float, maker: bool) -> float:
    """Kalshi: 0.07 × C × P × (1 − P) for a taker, 0.0175 for a maker, rounded up to a cent.

    P is the price in dollars and C the number of contracts. Non-direct members' balances
    align to $0.01, so the fee rounds up to the cent.

    Args:
        price: The price of one unit.
        quantity: The units filled.
        maker: Whether the fill rested on the book.
    """
    rate = 0.0175 if maker else 0.07
    return up_to(rate * quantity * price * (1 - price), 0.01)


def polymarket(rate: float) -> Fee:
    """Polymarket's fee at a market's taker ``rate``: C × rate × p × (1 − p), makers free.

    The fee rounds to 5 decimal places, and the smallest charged is 0.00001 USDC.

    Args:
        rate: The market's taker rate, such as 0.05 for sports.

    Returns:
        The fee rule for a market at that rate.
    """

    def fee(price: float, quantity: float, maker: bool) -> float:
        """The fee of one fill at the market's rate.

        Args:
            price: The price of one unit.
            quantity: The units filled.
            maker: Whether the fill rested on the book.
        """
        if maker:
            return 0.0
        return round(quantity * rate * price * (1 - price), 5)

    return fee


def _polymarket_us(price: float, quantity: float, maker: bool) -> float:
    """Polymarket US at tier 1: Θ = 0.11 for a taker, no maker rebate, banker's rounding.

    Fee = Θ × C × p × (1 − p), rounded to the nearest $0.01, half to even.

    Args:
        price: The price of one unit.
        quantity: The units filled.
        maker: Whether the fill rested on the book.
    """
    if maker:
        return 0.0
    return round(0.11 * quantity * price * (1 - price), 2)


def percent(maker: float, taker: float) -> Fee:
    """A fee that is a share of the fill's value: ``maker`` or ``taker``, as fractions.

    Args:
        maker: The maker's share of the fill's value.
        taker: The taker's share.

    Returns:
        The fee rule.
    """

    def fee(price: float, quantity: float, is_maker: bool) -> float:
        """The fee of one fill: the maker's or the taker's share of its value.

        Args:
            price: The price of one unit.
            quantity: The units filled.
            is_maker: Whether the fill rested on the book.
        """
        return (maker if is_maker else taker) * price * quantity

    return fee


def _ibkr_futures(_price: float, quantity: float, _maker: bool) -> float:
    """IBKR Pro Fixed for US futures: USD 0.85 a contract (#391).

    Args:
        _price: The price of one contract.
        quantity: The contracts filled.
        _maker: Whether the fill rested on the book.

    Returns:
        The fee.
    """
    return 0.85 * quantity


def at_least(rate: float, minimum: float) -> Fee:
    """A fee that is a share of the fill's value, with a minimum for each order.

    Makers and takers pay the same.

    Args:
        rate: The share of the fill's value, as a fraction.
        minimum: The smallest fee for one order, in currency.

    Returns:
        The fee rule.
    """

    def fee(price: float, quantity: float, _maker: bool) -> float:
        """The fee of one fill: ``rate`` of its value, and not less than ``minimum``.

        Args:
            price: The price of one unit.
            quantity: The units filled.
            _maker: Whether the fill rested on the book.
        """
        return max(rate * price * quantity, minimum)

    return fee


# IBKR Pro's spot FX commission at the first tier, monthly trade value up to USD 1 billion:
# 0.20 basis point of the trade's value, and USD 2.00 at least for each order. From the
# screenshot that the maintainer attached to #1189 on 2026-12-02.
IBKR_FX_RATE = 0.20e-4
IBKR_FX_MINIMUM = 2.00
FX_VENUE = "ibkr-fx"  # the venue of every fill of a currency pair, whatever the run's venue


def _no_fee(_price: float, _quantity: float, _maker: bool) -> float:
    """No fee for the fill.

    A bookmaker's margin is in its odds, and a bet exchange charges on the winnings
    (:meth:`CostModel.settle`).

    Args:
        _price: The price of one unit.
        _quantity: The units filled.
        _maker: Whether the fill rested on the book.
    """
    return 0.0


READ = "2026-11-27"  # when the sources below were read
POLYMARKET_CHANGELOG = "https://docs.polymarket.com/changelog"  # read 2026-12-10, checked

VENUES: dict[str, CostModel] = {
    model.venue: model
    for model in (
        CostModel(
            "ibkr-us-stocks",
            _ibkr_fixed,
            "https://www.interactivebrokers.com/en/pricing/commissions-stocks.php",
            READ,
            EXTRACT,
            days_in_year=360,
            margin_spread=0.015,
            borrow_fee=0.002,
            notes="IBKR Pro Fixed only. Margin is the benchmark + 1.5% to USD 100,000 "
            "(margin-rates.php, extract). A stock borrow costs value × rate / 360 a day "
            "(ibkrguides.com, checked). The borrow fee here is a default of 0.20% a year, "
            "the top of the range for the 90% of US stocks that are easy to borrow "
            "(efficiently-inefficient.md), since the repo has no rate for each stock. "
            "The Tiered plan's pass-through fees disagree between IBKR's pages, so it is "
            "left out.",
        ),
        CostModel(
            "ibkr-us-futures",
            _ibkr_futures,
            "https://www.interactivebrokers.com/en/pricing/commissions-futures.php",
            "2026-11-30",
            EXTRACT,
            notes="IBKR Pro Fixed, USD 0.85 a contract, from a screenshot of the page that the "
            "maintainer attached to #391, since the page refuses automated requests. Tiered is "
            "0.85 up to 1,000 contracts a month, then 0.65, 0.45 and 0.25. The screenshot "
            "doesn't say whether exchange, clearing and NFA fees are extra: if they are, this "
            "understates the cost. A futures position isn't financed with borrowed cash, so "
            "there is no margin spread.",
        ),
        CostModel(
            FX_VENUE,
            at_least(IBKR_FX_RATE, IBKR_FX_MINIMUM),
            "https://www.interactivebrokers.com/en/pricing/commissions-spot-currencies.php",
            "2026-12-02",
            EXTRACT,
            notes="IBKR Pro spot FX at the first tier, from a screenshot of the page that the "
            "maintainer attached to #1189, since the page refuses automated requests. Higher "
            "monthly volumes pay 0.15, 0.10 and 0.08 basis point, at least USD 1.50, 1.25 and "
            "1.00 an order. The harness charges every fill of a currency pair with this model, "
            "whatever the run's venue (#1189). A pair takes no capital, so there is no margin "
            "spread.",
        ),
        CostModel(
            "kalshi",
            _kalshi,
            "https://kalshi.com/docs/kalshi-fee-schedule.pdf",
            READ,
            EXTRACT,
            notes="The taker formula is also in docs/literature/kalshi-makers-takers.md, and "
            "the rounding is on docs.kalshi.com/getting_started/fee_rounding (checked). "
            "Some series have their own multipliers, and some charge no maker fee. "
            "There is no settlement fee.",
        ),
        CostModel(
            "polymarket-sports",
            polymarket(0.05),
            "https://docs.polymarket.com/trading/fees",
            READ,
            CHECKED,
            notes="Also BTC 5- and 15-minute, finance, tech, elections and other. The start "
            'date is the changelog\'s "Fee Structure V2" entry of 2026-03-30, the first that '
            "names politics, which gives no effective time. Other categories of this rate began "
            "earlier: 15-minute crypto on 2026-01-05, 5-minute crypto on 2026-02-12, NCAAB and "
            "Serie A on 2026-02-18. Sports paid 0.03 until 2026-07-10. Before 2026-11-20 the "
            "coefficients may differ from today's, and are charged at today's (#2513).",
            since="2026-03-30",
            since_source=POLYMARKET_CHANGELOG,
        ),
        CostModel(
            "polymarket-economics",
            polymarket(0.01),
            "https://docs.polymarket.com/trading/fees",
            READ,
            CHECKED,
            notes="Also other crypto, politics outside elections, culture, weather, mentions. "
            "The start date is crypto's: \"Starting March 6, 2026, taker fees and maker rebates "
            "extend to all crypto markets including 1H, 4H, daily, and weekly. [...] Only new "
            'markets created after March 6 are affected" (changelog, 2026-03-01). Economics, '
            "culture, weather, mentions and other politics are first named on 2026-03-30. "
            "Until 2026-03-30, crypto paid the 15-minute markets' curve, which peaks at 1.56% at "
            "a price of 0.5. Before 2026-11-20 the coefficients may differ from today's, and are "
            "charged at today's (#2513).",
            since="2026-03-06",
            since_source=POLYMARKET_CHANGELOG,
            new_markets=True,
        ),
        CostModel(
            "polymarket-geopolitics",
            polymarket(0.0),
            "https://docs.polymarket.com/trading/fees",
            READ,
            CHECKED,
        ),
        CostModel(
            "polymarket-us",
            _polymarket_us,
            "https://docs.polymarket.us/fees",
            READ,
            CHECKED,
            notes="Tier 1, under USD 10,000 of taker volume in 30 days. Higher tiers pay less, "
            "and makers past USD 10 million of volume earn a rebate. Combos differ. The fee "
            "page describes fees from launch, so there is no start date.",
        ),
        CostModel(
            "betfair-exchange",
            _no_fee,
            "https://www.betfair.com/aboutUs/Betfair.Charges/",
            READ,
            EXTRACT,
            commission=0.05,
            notes="The Market Base Rate of 5% with no discount. The Expert Fee takes 20% to 40% "
            "of the gross profit of accounts that made over GBP 25,000 in 52 active "
            "weeks, and is not modelled.",
        ),
        CostModel(
            "coinbase-advanced-us",
            percent(0.005, 0.009),
            "https://www.coinbase.com/advanced-fees",
            READ,
            EXTRACT,
            notes="The Intro tier, under USD 10,000 of volume in 30 days.",
        ),
        CostModel(
            "coinbase-advanced-uk",
            percent(0.0025, 0.005),
            "https://www.coinbase.com/advanced-fees",
            READ,
            EXTRACT,
            notes="The EU and UK rates at the lowest tier.",
        ),
        CostModel(
            "bookmaker",
            _no_fee,
            "docs/literature/beating-the-bookies.md",
            READ,
            CHECKED,
            notes="The margin is in the odds, so the price is the cost. Bookmakers limit "
            "winning accounts, which caps the stake.",
        ),
    )
}
