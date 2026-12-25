"""The tax of a pool that holds price sleeves beside bets or event contracts (#3970).

Each sleeve ran alone, on all of the starting capital. The pool gave it other amounts of
money, which changed over time. So the pool's own trades are not in any run. This module
builds them from the runs, and taxes all the sleeves in one return, as one person pays:

- **A sleeve's scale** is the pool's money in it over its equity alone (:func:`scales`). Both
  are at the start of the same period. Each fill and each dividend of the run is
  multiplied by it.
- **A change of scale** is a purchase or a sale. The pool then holds more or fewer units than
  before, although the run made no fill. So a trade for the difference is added, at the
  close at which the period starts (:func:`scaled_trades`). Without it, a later sale could
  exceed the units bought. The cost of the move is in the pool's return already. It isn't
  deducted from the gain, so the tax is a little too high.
- **A contract sleeve's payoffs** are scaled by ``harness_checks.contract_payoffs`` (#2916).
- **A bet** pays no tax under the regimes in :data:`BETS_EXEMPT`. Under another regime, the
  bets stay before tax, and the check says so.
- **A sleeve that held a short position** stays before tax, because the tax rules here don't
  cover shorts (``Run.short``). The check then fails and names the sleeve. The other sleeves
  are still taxed.

A run gives the date of each fill, not its hour. So a sleeve has one scale a day, that of the
last period that starts on the day. The UK matches the trades of one day together, so the hour
doesn't matter there.
"""

from __future__ import annotations

import bisect
import itertools
import operator
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date
from typing import Any

from open_familyoffice.betting import betting
from open_familyoffice.betting.event_replay import Replay
from open_familyoffice.bootstrap_blocks.gap_test import GapTest, against
from open_familyoffice.bootstrap_blocks.harness_gap import contract_portfolio_excess
from open_familyoffice.costs import cash, dividend_tax
from open_familyoffice.costs.dividend_tax import Dividend
from open_familyoffice.costs.matching import Trade
from open_familyoffice.costs.tax import yearly_tax
from open_familyoffice.evaluation.evaluation import Check
from open_familyoffice.evaluation.harness_checks import contract_payoffs, tax_check, tax_shares
from open_familyoffice.price_sleeves import PriceSleeve

BETS_EXEMPT = frozenset({"uk", "au", "nz", "ae"})  # where a private bettor pays no tax (tax.py)
# The mean excess over cash, the Sharpe gap a period, its monthly test, and the ``tax`` check.
Excess = tuple[float, float | None, GapTest | None, tuple[Check, ...]]


def wealth(returns: Sequence[float], capital: float) -> list[float]:
    """The equity at the start of each period.

    Args:
        returns: Each period's return.
        capital: The starting capital.

    Returns:
        One amount for each period.

    Examples:
        >>> wealth([0.5, -0.5, 0.1], 100.0)
        [100.0, 150.0, 75.0]
    """
    return list(itertools.accumulate(returns, lambda w, r: w * (1 + r), initial=capital))[:-1]


def scales(sleeve: PriceSleeve, times: Sequence[str], pool: Sequence[float],
           weights: Sequence[float]) -> dict[date, tuple[float, int]]:  # fmt: skip
    """The sleeve's scale on each day, and the period that it is read from.

    Args:
        sleeve: The price sleeve.
        times: The pool's calendar, which holds every time of the sleeve.
        pool: The pool's equity at the start of each period of the calendar.
        weights: The sleeve's weight in the pool in each period of the calendar.

    Returns:
        For each day on which one of the sleeve's periods starts, the scale of the last such
        period and its index. A period that starts with no equity in the sleeve has no scale.
    """
    at = {t: k for k, t in enumerate(times)}
    out: dict[date, tuple[float, int]] = {}
    for j, own in enumerate(wealth(sleeve.returns, sleeve.capital)):
        if own > 0:
            k = at[sleeve.times[j]]
            out[sleeve.market.times[j].date()] = (pool[k] * weights[k] / own, j)
    return out


def scaled_trades(sleeve: PriceSleeve,
                  sizes: Mapping[date, tuple[float, int]]) -> list[Trade]:  # fmt: skip
    """The pool's trades in one sleeve: the run's trades, scaled, and each change of scale.

    Args:
        sleeve: The price sleeve.
        sizes: Its scale on each day (:func:`scales`).

    Returns:
        The trades, in date order. A ticker with no close above 0 at a change of scale keeps
        its old scale until it has one, because no trade can be priced.
    """
    fills: dict[date, list[Trade]] = {}
    for t in sleeve.run.taxed:
        fills.setdefault(t.day, []).append(t)
    units: dict[str, float] = {}  # each ticker's units in the run alone
    rates: dict[str, float] = {}  # the scale at which the pool holds each ticker
    contracts: dict[str, int] = {}  # the delivery contract that each ticker is in (#4033)
    out: list[Trade] = []
    size, j = 0.0, 0  # pragma: no mutate, equivalent: the first day has a scale
    for day in sorted({*sizes, *fills}):
        size, j = sizes.get(day, (size, j))
        for ticker, held in units.items():
            price = sleeve.market.closes[ticker].get(sleeve.market.times[j], 0.0)
            if held > 0 and size != rates[ticker]:
                if price <= 0:
                    continue
                out.append(Trade(ticker, day, held * (size - rates[ticker]), price,
                                 contract=contracts[ticker]))  # fmt: skip
            rates[ticker] = size  # with nothing held, no trade is needed
        for t in fills.get(day, ()):
            units[t.asset] = units.get(t.asset, 0.0) + t.quantity
            contracts[t.asset] = max(contracts.get(t.asset, 0), t.contract)  # rolls go forward
            if rate := rates.setdefault(t.asset, size):
                out.append(replace(t, quantity=t.quantity * rate, costs=t.costs * rate))
    return out


def scaled_dividends(sleeve: PriceSleeve,
                     sizes: Mapping[date, tuple[float, int]]) -> list[Dividend]:  # fmt: skip
    """The dividends that the pool received from one sleeve.

    Args:
        sleeve: The price sleeve.
        sizes: Its scale on each day (:func:`scales`).

    Returns:
        Each of the run's dividends, times the scale of the last day up to its pay day.
    """
    days = sorted(sizes)
    out = []
    for d in sleeve.run.dividends:
        k = max(bisect.bisect_right(days, d.day) - 1, 0)
        out.append(replace(d, net=d.net * sizes[days[k]][0]))
    return out


def yearly(replays: Mapping[str, Any], times: Sequence[str], returns: Sequence[float],
           path: Mapping[str, Sequence[float]], regime: str,
           capital: float) -> dict[date, float]:  # fmt: skip
    """The pool's tax in each tax year, with every taxed sleeve in one return.

    Args:
        replays: Each sleeve's run alone, by its strategy's id.
        times: The pool's calendar.
        returns: The pool's return in each period, before tax.
        path: Each sleeve's weight in the pool in each period, by its id.
        regime: The tax regime's code.
        capital: The starting capital, in currency.

    Returns:
        The tax by the tax year's first day, in currency. The bets and the sleeves with a
        short position are left out.
    """
    pool = wealth(returns, capital)
    trades: list[Trade] = []
    dividends: list[Dividend] = []
    marks: dict[tuple[str, date], float] = {}
    for sid, rep in replays.items():
        if isinstance(rep, PriceSleeve) and not rep.run.short:
            sizes = scales(rep, times, pool, path[sid])
            trades += scaled_trades(rep, sizes)
            dividends += scaled_dividends(rep, sizes)
            marks |= rep.run.marks
    contracts = {sid: rep for sid, rep in replays.items() if isinstance(rep, Replay)}
    payoffs = contract_payoffs(contracts, times, returns, path, capital)
    taxes = yearly_tax(regime, trades, marks, payoffs)
    paid = dividend_tax.yearly(regime, (), dividends)  # pragma: no mutate, equivalent: no trades
    for start, due in paid.items():
        taxes[start] = taxes.get(start, 0.0) + due
    return taxes


def mixed_excess(replays: Mapping[str, Any], times: Sequence[str], returns: Sequence[float],
                 bills: Sequence[float], path: Mapping[str, Sequence[float]], regime: str,
                 capital: float, seed: int) -> tuple[float, float, GapTest]:  # fmt: skip
    """A mixed pool's excess over cash after tax: its mean, its Sharpe gap and the monthly test.

    Cash pays no tax, as in ``harness_checks.after_tax_cash``.

    Args:
        replays: Each sleeve's run alone, by its strategy's id.
        times: The pool's calendar.
        returns: The pool's return in each period, before tax.
        bills: The bill return of each period.
        path: Each sleeve's weight in the pool in each period, by its id.
        regime: The tax regime's code.
        capital: The starting capital, in currency.
        seed: The bootstrap's random seed.

    Returns:
        ``(mean excess, Sharpe gap a period, monthly gap test)``.
    """
    taxes = yearly(replays, times, returns, path, regime, capital)
    shares = tax_shares(times, returns, taxes, regime, capital)
    after = list(map(operator.sub, returns, shares))
    mean = statistics.fmean(map(operator.sub, after, bills))
    return mean, cash.excess_sharpe(after, bills).value, against(times, after, bills, bills, seed)


def excess(replays: Mapping[str, Any], times: Sequence[str], returns: Sequence[float],
           bills: Sequence[float], path: Mapping[str, Sequence[float]], regime: str,
           capital: float, seed: int) -> Excess:  # fmt: skip
    """A portfolio of sleeves' excess over cash, by the tax of the kinds that it holds.

    Args:
        replays: Each sleeve's run alone, by its strategy's id.
        times: The portfolio's calendar.
        returns: Its return in each period, before tax.
        bills: The bill return of each period.
        path: Each sleeve's weight in each period, by its id.
        regime: The tax regime's code.
        capital: The starting capital, in currency.
        seed: The bootstrap's random seed.

    Returns:
        The :data:`Excess`. A portfolio of bets only is before tax. It has no gap, no test and
        no ``tax`` check.
    """
    kinds = {type(rep) for rep in replays.values()}
    if kinds == {betting.Replay}:
        pairs = zip(returns, bills, strict=True)  # pragma: no mutate, equivalent: one length
        return statistics.fmean(r - b for r, b in pairs), None, None, ()
    judged = contract_portfolio_excess if kinds == {Replay} else mixed_excess
    return (*judged(replays, times, returns, bills, path, regime, capital, seed),
            (check(replays, regime),))  # fmt: skip


def check(replays: Mapping[str, Any], regime: str) -> Check:
    """The ``tax`` check of a pool, which doesn't change the verdict.

    Args:
        replays: Each sleeve's run alone, by its strategy's id.
        regime: The tax regime's code.

    Returns:
        The check. It passes when the tax covers every sleeve. Otherwise its reason names
        each sleeve that stays before tax, and why.
    """
    shorts = [sid for sid, rep in replays.items()
              if isinstance(rep, PriceSleeve) and rep.run.short]  # fmt: skip
    bets = [sid for sid, rep in replays.items() if isinstance(rep, betting.Replay)]
    said = []
    if shorts:
        said.append(f"{', '.join(shorts)} held short positions, which the tax rules here "
                    "don't cover")  # fmt: skip
    if bets and regime not in BETS_EXEMPT:
        said.append(f"the tax on the bets of {', '.join(bets)} is not computed")
    taxed = tax_check(regime)
    if not said:
        return taxed
    return Check("tax", False, f"{'; '.join(said)}: before tax for each of these, and the "
                 f"other sleeves {taxed.reason}")  # fmt: skip
