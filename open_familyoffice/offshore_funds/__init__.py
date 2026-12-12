"""HMRC's reporting-fund status of each US-listed fund that the registry trades (#2746).

Part 8 of TIOPA 2010 treats a fund formed outside the UK as an offshore fund. The ETFs, the
trusts and the commodity pools listed in the US are offshore funds. The rules are in The
Offshore Funds (Tax) Regulations 2009, SI 2009/3001. A gain on a disposal of an offshore fund
is an offshore income gain unless the fund was a reporting fund for the whole holding. An
offshore income gain is taxed as income at the holder's marginal rate. It
gets no annual exempt amount, and capital losses don't offset it. A loss on a non-reporting
fund is still an allowable capital loss.

:data:`FUNDS` gives each fund's periods as a reporting fund, from HMRC's list of approved
reporting funds. :func:`relabelled` marks the UK gains that are offshore income gains, and
:mod:`open_familyoffice.tax` taxes them.

**Assumptions.**

- A holding starts at the buy that opens the position from flat. A Section 104 pool takes
  the day of its earliest unit. So if the pool has units from before the fund became a
  reporting fund, each later disposal from the pool is an offshore income gain. HMRC lets a
  holder elect a deemed disposal on the day that the fund becomes a reporting fund (SI
  2009/3001, reg 48).
  The model doesn't make that election, so it can overstate the tax.
- A commodity pool, such as USO or DBA, is a partnership for US tax. It is taken as an
  offshore fund, as HMRC takes SPDR Gold Trust, a grantor trust. This is the reading that
  charges the most tax. None of these pools is on HMRC's list.
- A fund's status is the status that HMRC's list gives for its period of account from the
  "with effect from" date. The list doesn't give the end of a period that has not ceased.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date
from itertools import groupby

from open_familyoffice.matching import DRIFT, SECURITY, Gain, Trade

OFFSHORE = "offshore income gain"  # a Gain's kind: a gain on a non-reporting offshore fund
HMRC_LIST = "https://www.gov.uk/government/publications/approved-offshore-reporting-funds"
LAW = (
    "https://www.legislation.gov.uk/uksi/2009/3001/contents",
    "https://www.legislation.gov.uk/ukpga/2010/8/part/8",
)


@dataclass(frozen=True)
class Fund:
    """One US-listed fund's status under HMRC's reporting-fund regime.

    Attributes:
        reporting: Each period as a reporting fund: the first day, and the last day or None
            when it has not ceased. Empty when the fund is not on HMRC's list.
        isin: The ISIN that HMRC's list gives for the fund, or None when it isn't listed.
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


def _since(year: int, month: int, day: int) -> tuple[tuple[date, date | None], ...]:
    """One reporting period that started on a day and has not ceased."""
    return ((date(year, month, day), None),)


# Each US-listed fund that the registry trades. A fund with no periods is not on HMRC's list
# of 2026-12-04 (HMRC_LIST), searched by ISIN and by name.
FUNDS: dict[str, Fund] = {
    # Reporting funds, with HMRC's "with effect from" date.
    "AGG": Fund(_since(2021, 3, 1), "US4642872265"),
    "EEM": Fund(_since(2024, 9, 1), "US4642872349"),
    "EWG": Fund(_since(2026, 9, 1), "US4642868065"),
    "EWJ": Fund(_since(2024, 9, 1), "US46434G8226"),
    "EWU": Fund(_since(2023, 9, 1), "US46435G3341"),
    "EWZ": Fund(_since(2024, 9, 1), "US4642864007"),
    "GLD": Fund(_since(2011, 10, 1), "US78463V1070"),
    "GREK": Fund(_since(2018, 11, 1), "US37950E3669"),
    "IEF": Fund(_since(2024, 3, 1), "US4642874402"),
    "IVV": Fund(_since(2022, 4, 1), "US4642872000"),
    "IWM": Fund(_since(2024, 4, 1), "US4642876555"),
    "QQQ": Fund(_since(2024, 10, 1), "US46090E1038"),
    "SMH": Fund(_since(2011, 12, 20), "US92189F6768"),
    "VNM": Fund(_since(2011, 1, 1), "US92189F8178"),
    "VNQ": Fund(_since(2011, 2, 1), "US9229085538"),
    # Not reporting funds: on 2026-12-04 HMRC's list had no entry under the fund's name.
    "ARGT": Fund(),
    "BITO": Fund(),
    "DBA": Fund(),
    "DBB": Fund(),
    "DBE": Fund(),
    "ECH": Fund(),
    "EDEN": Fund(),
    "EFA": Fund(),
    "EFNL": Fund(),
    "EIDO": Fund(),
    "EIRL": Fund(),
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
    "HYG": Fund(),
    "INDA": Fund(),
    "KSA": Fund(),
    "KWT": Fund(),
    "MCHI": Fund(),
    "QAT": Fund(),
    "SLV": Fund(),
    "SPY": Fund(),
    "SPYD": Fund(),
    "THD": Fund(),
    "TLT": Fund(),
    "TUR": Fund(),
    "UAE": Fund(),
    "USO": Fund(),
    "VWEHX": Fund(),
}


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
    held = sorted((t for t in trades if t.asset in FUNDS), key=lambda t: (t.asset, t.day))
    for asset, of_asset in groupby(held, key=lambda t: t.asset):
        units, peak, start = 0.0, 0.0, None
        for day, of_day in groupby(of_asset, key=lambda t: t.day):
            day_trades = list(of_day)
            bought = sum(t.quantity for t in day_trades if t.quantity > 0)
            sold = sum(t.quantity for t in day_trades if t.quantity < 0)
            if start is None and bought > 0:
                start, peak = day, 0.0
            units += bought
            peak = max(peak, units)
            if sold < 0 and start is not None:
                starts[asset, day] = start
            units += sold
            if units <= DRIFT * max(peak, 1.0):  # flat: the next buy opens a new holding
                units, start = 0.0, None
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
        and not FUNDS[g.asset].reported(starts.get((g.asset, g.day), g.day), g.day)
        else g
        for g in gains
    ]  # fmt: skip
