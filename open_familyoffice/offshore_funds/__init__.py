"""HMRC's reporting-fund status of each foreign fund that the registry trades (#2746).

Part 8 of TIOPA 2010 treats a fund formed outside the UK as an offshore fund. The ETFs, the
trusts and the commodity pools listed in the US are offshore funds. So is an Irish fund that is
listed in London, such as IUKP.L (#4569). The rules are in The Offshore Funds (Tax) Regulations
2009, SI 2009/3001. A gain on a disposal of an offshore fund
is an offshore income gain unless the fund was a reporting fund for the whole holding. An
offshore income gain is taxed as income at the holder's marginal rate. It
gets no annual exempt amount, and capital losses don't offset it. A loss on a non-reporting
fund is still an allowable capital loss.

:data:`FUNDS` gives each fund's periods as a reporting fund, from HMRC's list of approved
reporting funds. :func:`relabelled` marks the UK gains that are offshore income gains, and
:mod:`open_familyoffice.costs.tax` taxes them.

**Assumptions.**

- A holding starts at the buy that opens the position from flat. A Section 104 pool takes
  the day of its earliest unit. So if the pool has units from before the fund became a
  reporting fund, each later disposal from the pool is an offshore income gain. HMRC lets a
  holder elect a deemed disposal on the day before the fund becomes a reporting fund (SI
  2009/3001, reg 48). :mod:`open_familyoffice.offshore_funds.election` models that election,
  and :func:`open_familyoffice.costs.tax.yearly_tax` makes it where it lowers the tax (#2915).
- A commodity pool, such as USO or DBA, is a partnership for US tax. It is taken as an
  offshore fund, as HMRC takes SPDR Gold Trust, a grantor trust. This is the reading that
  charges the most tax. None of these pools is on HMRC's list.
- A US closed-end fund is a company with a fixed number of shares and, for most, no end date.
  HMRC doesn't take its ordinary shares as an offshore fund (its manual, IFM12244). So none of
  them is in :data:`FUNDS`, not even the few that have a planned end date (#4585).
- A fund's status is the status that HMRC's list gives for its period of account from the
  "with effect from" date. The list doesn't give the end of a period that has not ceased.
"""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from itertools import groupby

from open_familyoffice.costs.matching import DRIFT, SECURITY, Gain, Trade

OFFSHORE = "offshore income gain"  # a Gain's kind: a gain on a non-reporting offshore fund
HMRC_LIST = "https://www.gov.uk/government/publications/approved-offshore-reporting-funds"
LAW = (
    "https://www.legislation.gov.uk/uksi/2009/3001/contents",
    "https://www.legislation.gov.uk/ukpga/2010/8/part/8",
)


@dataclass(frozen=True)
class Fund:
    """One foreign fund's status under HMRC's reporting-fund regime.

    Attributes:
        reporting: Each period as a reporting fund: the first day, and the last day or None
            when it has not ceased. Empty when the fund is not on HMRC's list.
        isin: The ISIN that HMRC's list gives for the fund, or None when it isn't listed.
            :data:`UNLISTED` has the ISIN of a fund that isn't listed.
    """

    reporting: tuple[tuple[date, date | None], ...] = ()
    isin: str | None = None

    def reported(self, start: date, end: date) -> bool:
        """Whether the fund was a reporting fund on every day from ``start`` to ``end``.

        Args:
            start: The first day of the holding.
            end: The day of the disposal.

        Returns:
            True when one reporting period covers all of the days.
        """
        return any(s <= start and (e is None or end <= e) for s, e in self.reporting)


# Each foreign fund that the registry trades. A fund with no periods is not on HMRC's list
# of 2026-12-04 (HMRC_LIST), searched by ISIN and by name. Its ISIN is in UNLISTED.
FUNDS: dict[str, Fund] = {
    # Reporting funds, with HMRC's "with effect from" date.
    "AGG": Fund(((date(2021, 3, 1), None),), "US4642872265"),
    "ANGL": Fund(((date(2012, 4, 11), date(2019, 4, 30)),), "US92189F4375"),
    "BKLN": Fund(((date(2022, 9, 1), None),), "US46138G5080"),
    "BOTZ": Fund(((date(2019, 12, 1), None),), "US37954Y7159"),
    "DIV": Fund(((date(2013, 11, 1), None),), "US37950E2919"),
    "EEM": Fund(((date(2024, 9, 1), None),), "US4642872349"),
    "EWG": Fund(((date(2026, 9, 1), None),), "US4642868065"),
    "EWJ": Fund(((date(2024, 9, 1), None),), "US46434G8226"),
    "EWU": Fund(((date(2023, 9, 1), None),), "US46435G3341"),
    "EWZ": Fund(((date(2024, 9, 1), None),), "US4642864007"),
    "GLD": Fund(((date(2011, 10, 1), None),), "US78463V1070"),
    "GREK": Fund(((date(2018, 11, 1), None),), "US37950E3669"),
    "GRID": Fund(((date(2016, 10, 1), None),), "US33737A1088"),
    "IEF": Fund(((date(2024, 3, 1), None),), "US4642874402"),
    "IHYG.L": Fund(((date(2010, 9, 6), None),), "IE00B66F4759"),
    "IUKP.L": Fund(((date(2010, 7, 10), None),), "IE00B1TXLS18"),
    "IVV": Fund(((date(2022, 4, 1), None),), "US4642872000"),
    "IWM": Fund(((date(2024, 4, 1), None),), "US4642876555"),
    "IYR": Fund(((date(2024, 4, 1), None),), "US4642877397"),
    "LQD": Fund(((date(2024, 3, 1), None),), "US4642872422"),
    "PFF": Fund(((date(2024, 4, 1), None),), "US4642886877"),
    "QQQ": Fund(((date(2024, 10, 1), None),), "US46090E1038"),
    "ROBT": Fund(((date(2020, 10, 1), None),), "US33738R7200"),
    "SLXX.L": Fund(((date(2010, 6, 12), None),), "IE00B00FV011"),
    "SMH": Fund(((date(2011, 12, 20), None),), "US92189F6768"),
    "SOXX": Fund(((date(2023, 4, 1), None),), "US4642875235"),
    "SPLV": Fund(((date(2022, 9, 1), None),), "US46138E3541"),
    "VGIT": Fund(((date(2010, 9, 1), None),), "US92206C7065"),
    "VGSH": Fund(((date(2010, 9, 1), None),), "US92206C1027"),
    "VGT": Fund(((date(2010, 9, 1), None),), "US92204A7028"),
    "VHT": Fund(((date(2010, 9, 1), None),), "US92204A5048"),
    "VIG": Fund(((date(2011, 2, 1), None),), "US9219088443"),
    "VNM": Fund(((date(2011, 1, 1), None),), "US92189F8178"),
    "VNQ": Fund(((date(2011, 2, 1), None),), "US9229085538"),
    # Not reporting funds: on 2026-12-04 HMRC's list had neither the ISIN nor the name.
    "AAAU": Fund(),
    "ARGT": Fund(),
    "ASHR": Fund(),
    "BITO": Fund(),
    "CNYA": Fund(),
    "DBA": Fund(),
    "DBB": Fund(),
    "DBE": Fund(),
    "ECH": Fund(),
    "EDEN": Fund(),
    "EFA": Fund(),
    "EFNL": Fund(),
    "EIDO": Fund(),
    "EIRL": Fund(),
    "EMB": Fund(),
    "ENOR": Fund(),
    "ENZL": Fund(),
    "EPHE": Fund(),
    "EPOL": Fund(),
    "EPU": Fund(),
    "EWA": Fund(),
    "EWD": Fund(),
    "EWH": Fund(),
    "EWI": Fund(),
    "EWK": Fund(),
    "EWL": Fund(),
    "EWM": Fund(),
    "EWN": Fund(),
    "EWO": Fund(),
    "EWP": Fund(),
    "EWQ": Fund(),
    "EWW": Fund(),
    "EWY": Fund(),
    "EZA": Fund(),
    "GOVT": Fund(),
    "HYG": Fund(),
    "IBB": Fund(),
    "IBIT": Fund(),
    "IHE": Fund(),
    "INDA": Fund(),
    "IYW": Fund(),
    "JNK": Fund(),
    "KSA": Fund(),
    "KWT": Fund(),
    "MCHI": Fund(),
    "MUB": Fund(),
    "PPA": Fund(),
    "QAT": Fund(),
    "REET": Fund(),
    "REM": Fund(),
    "SCHD": Fund(),
    "SCHH": Fund(),
    "SHYG": Fund(),
    "SLV": Fund(),
    "SPHD": Fund(),
    "SPY": Fund(),
    "SPYD": Fund(),
    "THD": Fund(),
    "TLT": Fund(),
    "TUR": Fund(),
    "UAE": Fund(),
    "USO": Fund(),
    "VWEHX": Fund(),
    "XAR": Fund(),
    "XBI": Fund(),
    "XLE": Fund(),
    "XLRE": Fund(),
    "XME": Fund(),
}

# The ISIN of each fund in FUNDS that is not on HMRC's list, to search the next list by (#4574).
# They are not in FUNDS, because a cached simulation hashes its funds' entries there
# (phases/source_keys.py). An ISIN changes no tax, so it must not make a simulation stale.
UNLISTED: dict[str, str] = {
    "AAAU": "US38150K1034",
    "ARGT": "US37950E2596",
    "ASHR": "US2330518794",
    "BITO": "US74347G4405",
    "CNYA": "US46434V5140",
    "DBA": "US46140H1068",
    "DBB": "US46140H7008",
    "DBE": "US46140H3049",
    "ECH": "US4642866408",
    "EDEN": "US46429B5232",
    "EFA": "US4642874659",
    "EFNL": "US46429B5158",
    "EIDO": "US46429B3096",
    "EIRL": "US46429B5075",
    "EMB": "US4642882819",
    "ENOR": "US46429B4995",
    "ENZL": "US4642891232",
    "EPHE": "US46429B4086",
    "EPOL": "US46429B6065",
    "EPU": "US4642898427",
    "EWA": "US4642861037",
    "EWD": "US4642867562",
    "EWH": "US4642868719",
    "EWI": "US46434G8309",
    "EWK": "US4642863017",
    "EWL": "US4642867497",
    "EWM": "US46434G8143",
    "EWN": "US4642868149",
    "EWO": "US4642862027",
    "EWP": "US4642867646",
    "EWQ": "US4642867075",
    "EWW": "US4642868222",
    "EWY": "US4642867729",
    "EZA": "US4642867802",
    "GOVT": "US46429B2676",
    "HYG": "US4642885135",
    "IBB": "US4642875565",
    "IBIT": "US46438F1012",
    "IHE": "US4642888360",
    "INDA": "US46429B5984",
    "IYW": "US4642877215",
    "JNK": "US78468R6229",
    "KSA": "US46434V4234",
    "KWT": "US46436E8176",
    "MCHI": "US46429B6719",
    "MUB": "US4642884146",
    "PPA": "US46137V1008",
    "QAT": "US46434V7799",
    "REET": "US46434V6478",
    "REM": "US46435G3424",
    "SCHD": "US8085247976",
    "SCHH": "US8085248479",
    "SHYG": "US46434V4077",
    "SLV": "US46428Q1094",
    "SPHD": "US46138E3624",
    "SPY": "US78462F1030",
    "SPYD": "US78468R7888",
    "THD": "US4642866242",
    "TLT": "US4642874329",
    "TUR": "US4642867158",
    "UAE": "US46434V7617",
    "USO": "US91232N2071",
    "VWEHX": "US9220312089",
    "XAR": "US78464A6313",
    "XBI": "US78464A8707",
    "XLE": "US81369Y5069",
    "XLRE": "US81369Y8600",
    "XME": "US78464A7550",
}


def disposal_days(asset: str) -> list[date]:
    """The days before each of a fund's periods as a reporting fund: reg 48's disposal dates.

    Args:
        asset: A fund in :data:`FUNDS`.

    Returns:
        The last day before each reporting period starts, in date order.
    """
    return [start - timedelta(days=1) for start, _ in FUNDS[asset].reporting]


def marks(closes: Mapping[str, Mapping[datetime, float]]) -> dict[tuple[str, date], float]:
    """Each fund's market value of one unit on each of its disposal days (#2915).

    Args:
        closes: Each ticker's close at each time.

    Returns:
        For each fund in :data:`FUNDS` and each of its :func:`disposal_days`, the last close
        on or before that day. A day before the fund's first close has no mark.
    """
    found: dict[tuple[str, date], float] = {}
    for asset in sorted(set(closes) & set(FUNDS)):
        times = sorted(closes[asset])
        days = [t.date() for t in times]
        for day in disposal_days(asset):
            if k := bisect_right(days, day):
                found[asset, day] = closes[asset][times[k - 1]]
    return found


def _holdings(trades: Sequence[Trade]) -> dict[tuple[str, date], date]:
    """The first day of the holding that each day's sells of a fund dispose of.

    A day's buys come before its sells, as the UK's same-day rule matches them first.

    Args:
        trades: The trades of every asset.

    Returns:
        For each fund and day with a sell, the day of the buy that opened its position from
        flat.
    """
    starts: dict[tuple[str, date], date] = {}
    funds = sorted((t for t in trades if t.asset in FUNDS), key=lambda t: (t.asset, t.day))
    for asset, of_asset in groupby(funds, key=lambda t: t.asset):
        units, start = 0.0, None
        for day, of_day in groupby(of_asset, key=lambda t: t.day):
            quantities = [t.quantity for t in of_day]
            # No trade has 0 units, so the tests > 0 and >= 0 select the same trades.
            bought = sum(q for q in quantities if q > 0)  # pragma: no mutate, equivalent: no 0s
            sold = sum(q for q in quantities if q < 0)  # pragma: no mutate, equivalent: no 0s
            held = units + bought  # the units before the day's sells
            units = held + sold
            if start is None:  # no short sales, so a day's first trade from flat is a buy
                start = day
            # Each sell makes a gain, even a sell too small to change the float sum (#2807).
            if sold < 0:  # pragma: no mutate, equivalent: only a sell day's key is read
                starts[asset, day] = start
            if units <= DRIFT * held:  # flat, but for drift: the next buy opens a new holding
                units, start = 0.0, None  # the drift does not carry into the next holding
    return starts


def relabelled(trades: Sequence[Trade], gains: list[Gain]) -> list[Gain]:
    """The UK gains, with each offshore income gain's kind set to :data:`OFFSHORE`.

    A gain is an offshore income gain when three things are true. It is above 0. Its asset is
    a fund in :data:`FUNDS`. The fund was not a reporting fund on every day of the holding. A
    loss stays a capital loss.

    Args:
        trades: The trades that the gains were matched from.
        gains: The gains, as :func:`matching.uk_matching` gives them.

    Returns:
        The gains, in the same order.
    """
    starts = _holdings(trades)
    return [
        replace(g, kind=OFFSHORE)
        if g.kind == SECURITY and g.amount > 0 and g.asset in FUNDS
        and not FUNDS[g.asset].reported(starts[g.asset, g.day], g.day)
        else g
        for g in gains
    ]  # fmt: skip
