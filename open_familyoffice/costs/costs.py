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

**A dated fee.** Some venues' fees began or changed during a replay's span. Such a venue
gives a ``schedule``. Each :class:`Rate` in it is a period, oldest first, with its start and
its source. A period by listing applies to each market listed on or after its start. It
applies for the market's whole life, as at Polymarket's crypto and sports markets. Any other
period applies to each fill on or after its start. :meth:`CostModel.fee_at` gives the fee of
one market at each time (#2507, #2513).
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime

from open_familyoffice.fees.duty import Duty
from open_familyoffice.fees.rules import (
    Fee,
    at_least,
    ibkr_fixed,
    ibkr_futures,
    kalshi,
    no_fee,
    percent,
    polymarket,
    polymarket_us,
    with_levies,
)

CHECKED = "checked"  # read on the venue's own page
EXTRACT = "extract"  # from a search extract of the venue's page: confirm it before use
SOURCINGS = (CHECKED, EXTRACT)

FeeAt = Callable[[datetime], Fee]  # the time of a fill -> the fee that the fill pays


@dataclass(frozen=True)
class Rate:
    """One period of a venue's fee schedule.

    Attributes:
        start: When the period starts, as an ISO 8601 date (midnight UTC) or a time.
        fee: The fee of a fill in the period.
        source: Where the period comes from, such as a changelog entry or the first market
            listed in it, with its record.
        listed: Whether the period goes by the time that a market was listed, not by the time
            of each fill. Then a market listed before ``start`` never enters the period.
    """

    start: str
    fee: Fee
    source: str
    listed: bool = False

    def begins(self) -> datetime:
        """The start of the period.

        Returns:
            ``start`` in UTC. A date starts at its midnight.
        """
        when = datetime.fromisoformat(self.start)
        return when if when.tzinfo else when.replace(tzinfo=UTC)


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
        schedule: The periods of the venue's fee, oldest first, or empty when the venue
            charged ``fee`` over every replay's span. Before the first period, a fill paid no
            fee. The last period's fee is ``fee``.
        duties: The periods of the stamp duty on a share trade, oldest first (``fees.duty``).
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
    schedule: tuple[Rate, ...] = ()
    duties: tuple[Duty, ...] = ()

    def fee_at(self, opened: datetime) -> FeeAt:
        """The fee of each fill of one market, by the time of the fill.

        Args:
            opened: When the market was listed.

        Returns:
            A function from the time of a fill to its fee. With no ``schedule``, it gives
            ``fee`` at every time. Otherwise it gives the fee of the last period that has
            started: by ``opened`` for a period that goes by listing, and by the time of the
            fill for the others. Before the first period, it gives a fee of zero.
        """
        if not self.schedule:
            return lambda _when: self.fee
        starts = [(rate.begins(), rate) for rate in self.schedule]

        def at(when: datetime) -> Fee:
            """The fee of a fill at ``when``.

            Args:
                when: The time of the fill.
            """
            fee: Fee = no_fee
            for start, rate in starts:
                if (opened if rate.listed else when) >= start:
                    fee = rate.fee
            return fee

        return at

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


# IBKR Pro's spot FX commission at the first tier, monthly trade value up to USD 1 billion:
# 0.20 basis point of the trade's value, and USD 2.00 at least for each order. From the
# screenshot that the maintainer attached to #1189 on 2026-12-02.
IBKR_FX_RATE = 0.20e-4
IBKR_FX_MINIMUM = 2.00
FX_VENUE = "ibkr-fx"  # the venue of every fill of a currency pair, whatever the run's venue


# IBKR's Stock Connect commission: 0.08% of the value, and CNH 15 at least for each order. The
# minimum is in US dollars here: CNH 15 at 6 to the dollar, its lowest since 2014, is USD 2.50.
CONNECT_RATE, CONNECT_MINIMUM = 0.08e-2, 2.50
# HKEX's page: the handling fee, the securities management fee and ChinaClear's transfer fee.
CONNECT_LEVIES = 0.00341e-2 + 0.002e-2 + 0.001e-2
# The history of China's stamp duty on A shares, in a news article of 2023-08-28.
DUTIES = "https://finance.sina.com.cn/roll/2023-08-28/doc-imzitecq2810950.shtml"
# IBKR's London commission: 0.05% of the value, and GBP 3 at least for each order. The minimum is
# in US dollars here: GBP 3 at 2.11 dollars, the pound's highest since 1993, is USD 6.33 (#4569).
LONDON = at_least(0.05e-2, 6.33)
UK_DUTY = "https://www.gov.uk/hmrc-internal-manuals/stamp-taxes-shares-manual/stsm031010"

READ = "2026-11-27"  # when the sources below were read
POLYMARKET_CHANGELOG = "https://docs.polymarket.com/changelog"  # read 2026-12-17, checked
# Each market's feeSchedule and feeType, read 2026-12-17. A closed market keeps the schedule
# that it had at its close.
GAMMA = "https://gamma-api.polymarket.com/events"

VENUES: dict[str, CostModel] = {
    model.venue: model
    for model in (
        CostModel(
            "ibkr-us-stocks",
            ibkr_fixed,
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
            ibkr_futures,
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
            "ibkr-stock-connect",
            with_levies(at_least(CONNECT_RATE, CONNECT_MINIMUM), CONNECT_LEVIES),
            "https://www.hkex.com.hk/Services/Rules-and-Forms-and-Fees/Fees/"
            "Securities-(Stock-Connect)/Trading/Transactions?sc_lang=en",
            "2026-12-27",
            EXTRACT,
            notes="Shanghai A shares, bought through Stock Connect (#1547). The levies are from "
            "HKEX's page (checked). IBKR's pages refuse automated requests, so its commission is "
            "an extract of ibkb.interactivebrokers.com/node/2267. Today's levies hold at every "
            "date: they were higher before 2023, by under 0.01% of the value. HKSCC's own "
            "transfer fee is left out, because no page that could be read states it.",
            duties=(
                Duty(date.min, 0.004, 0.004, DUTIES),
                Duty(date(2001, 11, 16), 0.002, 0.002, DUTIES),
                Duty(date(2005, 1, 24), 0.001, 0.001, DUTIES),
                Duty(date(2007, 5, 30), 0.003, 0.003, DUTIES),
                Duty(date(2008, 4, 24), 0.001, 0.001, DUTIES),
                Duty(date(2008, 9, 19), 0.0, 0.001, DUTIES),
                Duty(date(2023, 8, 28), 0.0, 0.0005, DUTIES),
            ),
        ),
        CostModel(
            "ibkr-lse",
            LONDON,
            UK_DUTY,
            "2026-12-28",
            EXTRACT,
            notes="A UK company's shares in London (#4569). The duty is from HMRC's manual "
            "(checked). IBKR's pages refuse automated requests, so its commission is an extract. "
            "The Takeover Panel's levy, about GBP 1.50 above GBP 10,000, is left out.",
            duties=(Duty(date.min, 0.005, 0.0, UK_DUTY),),
        ),
        CostModel(
            "ibkr-lse-funds",
            LONDON,
            "https://www.gov.uk/hmrc-internal-manuals/stamp-taxes-shares-manual/stsm031090",
            "2026-12-28",
            EXTRACT,
            notes="A foreign fund in London, whose shares have no UK register, so a buyer pays no "
            "stamp duty (HMRC, checked). The commission is that of ibkr-lse.",
        ),
        CostModel(
            "kalshi",
            kalshi,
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
            notes="Also BTC 5- and 15-minute, finance, tech and other. The schedule is sports'. "
            "Other categories of this rate began earlier: 15-minute crypto on 2026-01-05, "
            "5-minute crypto on 2026-02-12, NCAAB and Serie A on 2026-02-18. On Gamma, about 85 "
            "sports markets listed on 2026-07-08 also have 0.05.",
            schedule=(
                Rate(
                    "2026-03-30",
                    polymarket(0.03),
                    f'{POLYMARKET_CHANGELOG} "Fee Structure V2" (2026-03-30), the first entry '
                    "that names every sports market, with no effective time; the rate is "
                    f'"sports_fees_v2" on {GAMMA} markets listed before 2026-07-10',
                ),
                Rate(
                    "2026-07-10",
                    polymarket(0.05),
                    f'{POLYMARKET_CHANGELOG} (2026-07-10): "The sports taker fee rate '
                    f'increases from 0.03 to 0.05". On {GAMMA}, only markets listed from '
                    '2026-07-10 04:00 UTC have "sports_fees_v3" at 0.05: 5,348 of 5,428 '
                    "markets that were open across the date kept 0.03",
                    listed=True,
                ),
            ),
        ),
        CostModel(
            "polymarket-elections",
            polymarket(0.05),
            "https://docs.polymarket.com/trading/fees",
            READ,
            CHECKED,
            notes="Politics, elections. Before 2026-11-20, elections paid the politics rate. "
            "Gamma's schedule of a market is the one at its close, so an election market that "
            "was open on 2026-11-20 shows 0.05 for its fills before that date too.",
            schedule=(
                Rate(
                    "2026-03-30",
                    polymarket(0.01),
                    f'{POLYMARKET_CHANGELOG} "Fee Structure V2" (2026-03-30), the first entry '
                    'that names politics, with no effective time; the rate is "politics_fees" '
                    f"on {GAMMA} for 7,089 of 7,137 election markets that closed from "
                    "2026-04-01 to 2026-11-19",
                ),
                Rate(
                    "2026-11-20T23:59:00+00:00",
                    polymarket(0.05),
                    f'{POLYMARKET_CHANGELOG} (2026-11-20): "Effective November 20, 2026 at '
                    '23:59 UTC"; election markets open then have "politics_elections_fees" '
                    f"at 0.05 on {GAMMA}",
                ),
            ),
        ),
        CostModel(
            "polymarket-economics",
            polymarket(0.01),
            "https://docs.polymarket.com/trading/fees",
            READ,
            CHECKED,
            notes="Also other crypto, politics outside elections, culture, weather, mentions. "
            "The schedule is crypto's, from Bitcoin's daily up-or-down markets. Economics, "
            "culture, weather, mentions and other politics are first named on 2026-03-30. "
            "Long-dated crypto markets listed before 2026-03-05, such as Bitcoin by "
            "2026-12-31, now have crypto_fees_v2 on Gamma, but no record says when they "
            "began to pay, so they pay nothing here. The curve's form, C × rate × "
            "(p(1 − p))^exponent, is from Market Details: 0.25 × 0.25² is the changelog's "
            '"1.56%" a share at 0.5. If it was a share of the notional, the fee of 2026-03 '
            "is twice that charged here at 0.5.",
            schedule=(
                Rate(
                    "2026-03-05",
                    polymarket(0.25, exponent=2),
                    f'{POLYMARKET_CHANGELOG} (2026-03-01): "taker fees and maker rebates '
                    f'extend to all crypto markets [...] Only new markets"; on {GAMMA}, '
                    '"crypto_fees" (rate 0.25, exponent 2) from bitcoin-up-or-down-on-march-7, '
                    "listed 2026-03-05 17:02 UTC, to bitcoin-up-or-down-on-march-30-2026; "
                    "the market listed 2026-03-04 has none",
                    listed=True,
                ),
                Rate(
                    "2026-03-29",
                    polymarket(0.01),
                    f'On {GAMMA}, "crypto_fees_v2" (rate 0.01, exponent 1) from '
                    "bitcoin-up-or-down-on-march-31-2026, listed 2026-03-29 16:02 UTC",
                    listed=True,
                ),
            ),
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
            polymarket_us,
            "https://docs.polymarket.us/fees",
            READ,
            CHECKED,
            notes="Tier 1, under USD 10,000 of taker volume in 30 days. Higher tiers pay less, "
            "and makers past USD 10 million of volume earn a rebate. Combos differ. The fee "
            "page describes fees from launch, so there is no start date.",
        ),
        CostModel(
            "betfair-exchange",
            no_fee,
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
            no_fee,
            "docs/literature/beating-the-bookies.md",
            READ,
            CHECKED,
            notes="The margin is in the odds, so the price is the cost. Bookmakers limit "
            "winning accounts, which caps the stake.",
        ),
    )
}

# The cost model that a paper record charges, as the harness does. The site and the tick use it.
PAPER_VENUE = "ibkr-us-stocks"
