"""The harness's own metrics and warnings, added to a verdict's record.

The verdict (``verdict.judge``) gives the decision. This adds what a reader needs beside it:
turnover, costs, financing, the minimum track record and the excess Sharpe ratio. It also adds
checks that warn without changing the verdict: tax, survivorship, regulated venues, futures
rolls and the borrow fee. It was ``harness._report``, moved out so that the harness stays
under its line limit (#435).
"""

from __future__ import annotations

import bisect
import itertools
import math
import operator
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date, datetime
from typing import TYPE_CHECKING, Any

from open_familyoffice import (
    betas,
    cash,
    dividend_tax,
    exposure_benchmark,
    fills,
    growth,
    stress,
    tails,
)
from open_familyoffice.autocorrelation import lag1
from open_familyoffice.econometrics import serial
from open_familyoffice.evaluation import WARNING, Check, Estimate, Evaluation
from open_familyoffice.gap_test import GapTest, against, hardest
from open_familyoffice.matching import Payoff
from open_familyoffice.metrics import min_track_record, moments, sharpe_ratio
from open_familyoffice.tax import REGIMES, yearly_tax
from open_familyoffice.units import Registry

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.harness import Run, Settings


def _leverage_check(gross_cap: float, run: Run, settings: Settings) -> Check:
    """Warning check reporting a levered strategy's gross cap and financing (#962).

    Args:
        gross_cap: The strategy's declared gross exposure cap (above 1).
        run: The strategy's run.
        settings: The evaluation settings.

    Returns:
        A non-gating check naming the gross cap and margin financing paid.
    """
    return Check(
        "leverage",
        True,
        f"{WARNING} (#962): gross cap {gross_cap:g}x, "
        f"financing paid {run.financing / settings.capital:.2%} of starting capital "
        f"(bill rate plus {settings.venue.margin_spread:.2%} margin spread)",
    )


def _warnings(
    run: Run, registry: Registry, tickers: Sequence[str], settings: Settings, gross_cap: float
) -> tuple[Check, ...]:
    """Conditional warning checks that don't change the verdict.

    Args:
        run: The strategy's run.
        registry: The registry.
        tickers: The tickers traded.
        settings: The evaluation settings.
        gross_cap: The strategy's declared gross exposure cap (#962).

    Returns:
        Warning checks for unadjusted futures rolls, borrow fees, maker fills, gross cap and ruin.
    """
    checks: list[Check] = []
    unadjusted = sorted(t for t in tickers if (c := registry.tickers[t].contract) is not None
                        and c.adjustment == "none")  # fmt: skip
    if unadjusted:  # each roll is a jump in the returns: a warning that doesn't change the verdict
        checks.append(Check("futures roll", False, f"{WARNING} "
                            f"(#464): {', '.join(unadjusted)} put one contract after another, "
                            "unadjusted, so each roll is a price jump in the returns that no one "
                            "could trade"))  # fmt: skip
    if run.short:  # a default fee, not each stock's: a warning that doesn't change the verdict
        checks.append(Check("borrow fee", False, f"{WARNING} (#554):"
                            f" shorts pay a default fee of {settings.venue.borrow_fee:.2%} a year,"
                            " not each stock's own rate"))  # fmt: skip
    if settings.maker:  # trade-through maker fill report, warning only (#439)
        checks.append(fills.limit_check(run.unfilled, run.touched))
    if gross_cap > 1:  # levered cap report, warning only (#962)
        checks.append(_leverage_check(gross_cap, run, settings))
    if run.ruined:  # only a ruined run gets the check, so no other run's record changes
        checks.append(Check("ruin", False, f"{WARNING} (#1069): the period to {run.ruined} lost "
                            "all the capital, so the run held nothing after it"))  # fmt: skip
    return tuple(checks)


def with_checks(e: Evaluation, run: Run, registry: Registry, tickers: Sequence[str],
            settings: Settings, extra: dict[str, Estimate], survivor: Check,
            gross_cap: float = 1.0) -> Evaluation:  # fmt: skip
    """The verdict's record, with the harness's own metrics and checks added.

    Args:
        e: The verdict's record.
        run: The strategy's run.
        registry: The registry.
        tickers: The tickers it trades: a strategy's, or the union of a portfolio's.
        settings: The settings.
        extra: More metrics to add, such as the stress report's.
        survivor: Its survivorship check (``survivorship.check``, #1058).
        gross_cap: The strategy's declared gross exposure cap (#962).

    Returns:
        The record. The added checks don't change the verdict.
    """
    metrics = {**e.metrics, "turnover": Estimate(run.turnover),
               "costs": Estimate(run.costs / settings.capital),
               "financing": Estimate(run.financing / settings.capital), **extra}  # fmt: skip
    sr = sharpe_ratio(run.returns)
    if sr is not None and sr > 0:  # pragma: no mutate, equivalent: no float run's ratio is 0
        skew, kurt = moments(run.returns)
        rho = lag1(run.returns)
        metrics["min track record"] = Estimate(min_track_record(sr, skew, kurt, rho=rho))
    metrics["sharpe, excess"] = cash.excess_sharpe(run.returns, run.bills)
    metrics |= serial(cash.excess(run.returns, run.bills))
    metrics |= averages(run.returns)
    loose = sorted(t for t in tickers if not registry.tickers[t].regulated)
    oracle_ok = all(c.passed for c in e.checks if c.name == "look-ahead oracle")
    checks: tuple[Check, ...] = (
        exposure_benchmark.pool_candidate(oracle_ok, metrics),
        cash.check(run.bills, run.bill_gaps),
        Check("tax", not run.short, f"after tax under {settings.regime}, with open positions "
              "not sold at the end" if not run.short else
              "it holds short positions, which the tax rules here don't cover: before tax"),
        survivor,
        Check("regulated venues", not loose, f"{WARNING} "
              "(#231): " + (f"{', '.join(loose)} trade on unregulated venues" if loose
                            else "every ticker trades on a regulated venue")),
    )  # fmt: skip
    checks += _warnings(run, registry, tickers, settings, gross_cap)
    checks += (stress.coverage(run.times),)  # the crisis windows the run covers (#557)
    pace, warning = speed(run)
    tail_metrics, tail_warning = tails.report(run.returns)
    return replace(
        e, metrics=metrics | pace | tail_metrics, checks=e.checks + checks + warning + tail_warning
    )


def averages(returns: Sequence[float]) -> dict[str, Estimate]:
    """The mean return and the growth rate a period, side by side (#451).

    Args:
        returns: The run's returns.

    Returns:
        "mean return" and "growth rate", each with up to :data:`betas.LAGS` Newey–West lags.
        A run with fewer than 2 returns gets neither. A run with a return at or below −100%
        gets no growth rate: that is ruin, which the run reports already.
    """
    if len(returns) < 2:
        return {}
    lags = min(betas.LAGS, len(returns) - 1)
    out = {"mean return": growth.mean_return(returns, lags)}
    if min(returns) > -1:
        out["growth rate"] = growth.growth_rate(returns, lags)
    return out


SPEED_LIMIT = 1 / 3  # Carver's "trading speed limit": the costs' share of the Sharpe ratio


def speed(run: Run) -> tuple[dict[str, Estimate], tuple[Check, ...]]:
    """The run's yearly costs as a share of its Sharpe ratio before costs (#391).

    Carver counts costs in Sharpe-ratio units: the yearly cost over the yearly volatility.
    The volatility and the years divide both terms. So the share is the summed costs a
    period over the summed returns before costs. Each cost is in return units
    (``Run.drags``). Each period's cost is a share of that period's capital, as each return is. The
    total cost in currency is not used, because it grows with the wealth and the summed
    returns don't (#1873). A strategy whose costs take more than :data:`SPEED_LIMIT`
    of its Sharpe ratio before costs trades too fast
    (``docs/literature/advanced-futures-trading-strategies.md``).

    Args:
        run: The run.

    Returns:
        The share as a metric, and a warning that doesn't change the verdict. Neither when
        the run has under 2 returns, or its returns don't vary.
    """
    if len(set(run.returns)) < 2:
        return {}, ()
    cost = math.fsum(run.drags)
    before = math.fsum(run.returns) + cost  # the total return before costs, as a sum
    if before <= 0:  # nothing before costs for the costs to take a share of
        return {}, (Check("trading speed", False, f"{WARNING} "
                          "(#391): its return before costs isn't positive, so its costs take "
                          "all of its Sharpe ratio"),)  # fmt: skip
    share = cost / before
    within = share <= SPEED_LIMIT
    limit = "within" if within else "over"
    reason = (f"{WARNING} (#391): its costs take {share:.0%} of "
              f"its Sharpe ratio before costs, {limit} Carver's limit of a third")  # fmt: skip
    return ({"costs' share of the sharpe ratio": Estimate(share)},
            (Check("trading speed", within, reason),))  # fmt: skip


def tax_check(regime: str) -> Check:
    """The non-gating tax check for a run taxed under ``regime`` (#2916).

    Args:
        regime: The tax regime's code (:data:`REGIMES`).

    Returns:
        The passing ``tax`` check naming ``regime``.
    """
    return Check("tax", True, f"after tax under {regime}, with open positions not sold at the end")


def tax_shares(
    times: Sequence[str],
    returns: Sequence[float],
    taxes: Mapping[date, float],
    regime: str,
    capital: float,
) -> list[float]:
    """Each period's tax as a share of pre-tax equity at the end of it (#1170, #2916, #2948).

    Each year's tax comes off the return of the last period that ends in that tax year. When
    no period ends in it, the tax comes off the first period. A period with no equity left
    (a ruin, #1069) adds 0, because there is no wealth to pay the tax from.

    The tax is measured at the year's end because it is paid then, from the equity that is
    left. It is not measured at the time of each gain. A run whose equity fell in the year
    owes the same tax, and that tax can be more than the equity that is left. Then the tax
    takes all of that equity. The period's share is capped at ``1 + r``. So its return
    after tax is -1, a ruin (#2810). Without the cap, an offshore income gain (#2746) gave
    a shrinking run a return of about -50 in one period.

    Args:
        times: The end of each period, ISO 8601.
        returns: Each period's return before tax.
        taxes: Each tax year's tax in currency, keyed by the tax year's first day.
        regime: The tax regime's code (:data:`REGIMES`).
        capital: The starting capital in currency.

    Returns:
        One share for each period, 0 for a period that pays no tax, and at most
        ``max(1 + r, 0)`` for a period with the return ``r``.
    """
    rules = REGIMES[regime]
    years = [rules.year_of(datetime.fromisoformat(t).date()) for t in times]
    wealth = list(itertools.accumulate(returns, lambda w, r: w * (1 + r), initial=capital))[1:]
    shares = [0.0] * len(returns)
    for start, amount in taxes.items():
        k = max(bisect.bisect_right(years, start) - 1, 0)
        if wealth[k] > 0:
            shares[k] += amount / wealth[k]
    # A tax takes at most the equity that is left (#2810). A levered period that lost more
    # than its equity has no equity left, so a tax adds nothing to its loss.
    return list(map(lambda share, r: min(share, max(1 + r, 0.0)), shares, returns))


def after_tax_cash(
    times: Sequence[str],
    returns: Sequence[float],
    bills: Sequence[float],
    payoffs: Sequence[Payoff],
    regime: str,
    capital: float,
) -> tuple[float, float]:
    """Mean excess return and Sharpe gap over cash after tax on ``payoffs`` (#2916, #2948).

    The cash benchmark pays no tax. Its after-tax returns are ``bills`` (or 0), so its
    excess Sharpe ratio over ``bills`` is 0.

    Args:
        times: The end of each period, ISO 8601.
        returns: Each period's return before tax.
        bills: Each period's bill return, or empty when no rate is known.
        payoffs: The realised prediction-market payoffs, in currency.
        regime: The tax regime's code (:data:`REGIMES`).
        capital: The starting capital in currency.

    Returns:
        ``(excess_after_tax, sharpe_gap)``.
    """
    bench = bills if bills else (0.0,) * len(returns)
    after = _cash_after_tax(times, returns, payoffs, regime, capital)
    excess = statistics.fmean(map(operator.sub, after, bench))
    return excess, cash.excess_sharpe(after, bills).value


def _cash_after_tax(times: Sequence[str], returns: Sequence[float], payoffs: Sequence[Payoff],
                    regime: str, capital: float) -> list[float]:  # fmt: skip
    """The returns less each period's share of the tax on ``payoffs`` (:func:`tax_shares`).

    Args:
        times: The end of each period, ISO 8601.
        returns: Each period's return before tax.
        payoffs: The realised prediction-market payoffs, in currency.
        regime: The tax regime's code (:data:`REGIMES`).
        capital: The starting capital in currency.

    Returns:
        The returns after tax, one for each period.
    """
    taxes = yearly_tax(regime, (), payoffs=payoffs)
    return list(map(operator.sub, returns, tax_shares(times, returns, taxes, regime, capital)))


def cash_gap_test(times: Sequence[str], returns: Sequence[float], bills: Sequence[float],
                  payoffs: Sequence[Payoff], regime: str, capital: float,
                  seed: int) -> GapTest:  # fmt: skip
    """The monthly Sharpe gap over cash after tax on ``payoffs``, and its test (#3583).

    The cash benchmark pays no tax, so its returns are ``bills`` (or 0), as in
    :func:`after_tax_cash`.

    Args:
        times: The end of each period, ISO 8601.
        returns: Each period's return before tax.
        bills: Each period's bill return, or empty when no rate is known.
        payoffs: The realised prediction-market payoffs, in currency.
        regime: The tax regime's code (:data:`REGIMES`).
        capital: The starting capital in currency.
        seed: The bootstrap's random seed.

    Returns:
        The test (``gap_test.against``).
    """
    bench = bills if bills else (0.0,) * len(returns)
    after = _cash_after_tax(times, returns, payoffs, regime, capital)
    return against(times, after, bench, bills, seed)


def contract_portfolio_tax(
    replays: Mapping[str, Any],
    times: Sequence[str],
    returns: Sequence[float],
    bills: Sequence[float],
    path: Mapping[str, Sequence[float]],
    regime: str,
    capital: float,
) -> tuple[float, float]:
    """After-tax excess and Sharpe gap for a portfolio of contract sleeves (#2916).

    Each contract sleeve ran alone at ``capital``. Each payoff scales by its portfolio
    allocation over standalone equity. All sleeves combine in one tax return under ``regime``.

    Args:
        replays: Each contract sleeve's standalone replay, by strategy id.
        times: The portfolio calendar, ISO 8601.
        returns: Each period's portfolio return before tax.
        bills: Each period's bill return on ``times``.
        path: Each sleeve's portfolio weight at the start of each period.
        regime: The tax regime's code (:data:`REGIMES`).
        capital: The starting capital in currency.

    Returns:
        ``(excess_after_tax, sharpe_gap)``.
    """
    scaled = contract_payoffs(replays, times, returns, path, capital)
    return after_tax_cash(times, returns, bills, scaled, regime, capital)


def contract_payoffs(
    replays: Mapping[str, Any],
    times: Sequence[str],
    returns: Sequence[float],
    path: Mapping[str, Sequence[float]],
    capital: float,
) -> list[Payoff]:
    """Each contract sleeve's payoffs, scaled to the portfolio (:func:`contract_portfolio_tax`).

    Args:
        replays: Each contract sleeve's standalone replay, by strategy id.
        times: The portfolio calendar, ISO 8601.
        returns: Each period's portfolio return before tax.
        path: Each sleeve's portfolio weight at the start of each period.
        capital: The starting capital in currency.

    Returns:
        The payoffs, each times its sleeve's portfolio allocation over its standalone equity.
    """
    port_wealth = list(itertools.accumulate(returns, lambda w, r: w * (1 + r), initial=capital))[
        :-1
    ]
    idx = {t: k for k, t in enumerate(times)}
    scaled: list[Payoff] = []
    for sid, rep in replays.items():
        sleeve_wealth = list(
            itertools.accumulate(rep.returns, lambda w, r: w * (1 + r), initial=capital)
        )[:-1]
        dates = [t[:10] for t in rep.times]
        for p in rep.payoffs:
            j = min(bisect.bisect_left(dates, p.day.isoformat()), len(dates) - 1)
            k = idx[rep.times[j]]
            if sleeve_wealth[j] > 0:
                scale = port_wealth[k] * path[sid][k] / sleeve_wealth[j]
                scaled.append(Payoff(p.day, p.amount * scale, p.kind))
    return scaled


def _tax_shares(run: Run, settings: Settings) -> list[float]:
    """Each period's tax, as a share of the run's own equity at the end of it (#1170, #2948).

    The harness computes the tax only by tax year (``dividend_tax.yearly``). Each year's tax
    comes off the return of the run's last period that ends in that tax year. When no period
    ends in it, the tax comes off the first period. The share is of the equity before tax at
    the end of that period, which grows or shrinks with the run. A tax in currency over the
    starting capital let a benchmark that compounded 1,000-fold swamp the gap (#1170).

    Args:
        run: The run, with no short position.
        settings: The tax regime and the starting capital.

    Returns:
        One share for each of the run's periods, 0 for a period that pays no tax. A year
        whose period has no equity left (a ruin, #1069) adds 0, because there is no wealth to
        pay the tax from. A tax larger than the equity left takes all of it (#2810).
    """
    taxes = dividend_tax.yearly(settings.regime, run.trades, run.dividends, run.marks)
    return tax_shares(run.times, run.returns, taxes, settings.regime, settings.capital)


def _tax_drag(run: Run, settings: Settings, first: int) -> float:
    """The sum of the run's tax shares (:func:`_tax_shares`) from period ``first`` on.

    Args:
        run: The run, with no short position.
        settings: The tax regime and the starting capital.
        first: The first period whose tax counts. The tax is still computed on the whole run,
            so the cost of a position bought before that period is right (#2744).

    Returns:
        The summed shares of the tax charged to a period from ``first`` on.
    """
    return math.fsum(_tax_shares(run, settings)[first:])


def _after_tax(run: Run, settings: Settings, short: bool) -> list[float]:
    """The run's returns, less each period's tax share (:func:`_tax_shares`).

    Args:
        run: The run.
        settings: The tax regime and the starting capital.
        short: Whether the strategy shorts. Its tax is not computed (:func:`_excess`), so its
            returns are kept as they are.

    Returns:
        The returns after tax, one for each period.
    """
    if short:
        return list(run.returns)
    return list(map(operator.sub, run.returns, _tax_shares(run, settings)))


def _versus(run: Run, benchmarks: Sequence[Run], settings: Settings,
            first: int = 0) -> tuple[float, float]:  # fmt: skip
    """The run's excess over its hardest benchmark: in mean, and in Sharpe ratio (#2948).

    Args:
        run: The strategy's run.
        benchmarks: The benchmarks' runs, on the same times, at least one.
        settings: The tax regime and the capital.
        first: The first period, as in :func:`_excess`.

    Returns:
        The smallest :func:`_excess` and the smallest :func:`_sharpe_gap` over the benchmarks.
        Each can come from a different benchmark.
    """
    excess = min(_excess(run, b, settings, first) for b in benchmarks)
    return excess, min(_sharpe_gap(run, b, settings, first) for b in benchmarks)


def price_gap_test(run: Run, benchmarks: Sequence[Run], settings: Settings,
                   first: int = 0) -> GapTest:  # fmt: skip
    """The run's monthly Sharpe gap over its hardest benchmark after costs and tax (#3583).

    The verdict's check "excess after costs and tax" reads this from protocol 14. Each
    benchmark is tested on the returns after tax from ``first``, compounded by month
    (``gap_test.against``). The check reads the test with the largest p-value, because the
    run must beat every benchmark (``gap_test.hardest``).

    Args:
        run: The strategy's run.
        benchmarks: The benchmarks' runs, on the same times, at least one.
        settings: The tax regime, the capital and the seed.
        first: The first period, as in :func:`_excess`.

    Returns:
        The test against the hardest benchmark.

    Raises:
        ValueError: A benchmark's times differ from the run's.
    """
    if any(b.times != run.times for b in benchmarks):
        raise ValueError("the benchmark's times differ from the strategy's")
    times, bills = list(run.times[first:]), list(run.bills[first:])
    ours = _after_tax(run, settings, run.short)[first:]
    return hardest([against(times, ours, _after_tax(b, settings, run.short)[first:], bills,
                            settings.seed) for b in benchmarks])  # fmt: skip


def _sharpe_gap(run: Run, benchmark: Run, settings: Settings, first: int = 0) -> float:
    """The run's Sharpe ratio over the bills less the benchmark's, after costs and tax (#2948).

    The verdict's check "excess after costs and tax" reads this from protocol 11. A mean
    excess passed a levered rule whose unlevered twin, with the same Sharpe ratio, failed.
    A rule held at twice the size has twice the excess over the bills, and the same gap.

    Args:
        run: The strategy's run.
        benchmark: The benchmark's run, on the same times.
        settings: The tax regime and the capital.
        first: The first period that the ratios are over, as in :func:`_excess`.

    Returns:
        The difference of the two per-period Sharpe ratios of the returns after tax less the
        run's bills, over the periods from ``first``. A series whose excess over the bills
        does not vary, such as the ``cash`` benchmark's, has the ratio 0
        (``cash.excess_sharpe``).

    Raises:
        ValueError: The benchmark's times differ from the run's.
    """
    if benchmark.times != run.times:
        raise ValueError("the benchmark's times differ from the strategy's")
    bills = list(run.bills[first:])
    ours = _after_tax(run, settings, run.short)[first:]
    theirs = _after_tax(benchmark, settings, run.short)[first:]
    return cash.excess_sharpe(ours, bills).value - cash.excess_sharpe(theirs, bills).value


def _excess(run: Run, benchmark: Run, settings: Settings, first: int = 0) -> float:
    """The run's mean excess over a benchmark per period, after costs and, if it can, tax.

    Args:
        run: The strategy's run.
        benchmark: The benchmark's run, on the same times.
        settings: The tax regime and the capital.
        first: The first period that the mean is over. A strategy that names graph edges is
            judged from the first period after the graph's build (#2744). 0 is the whole run.

    Returns:
        The mean gap of the two runs' returns after tax, over the periods from ``first``: the
        mean excess, less the difference of each run's tax as a share of its own equity
        (:func:`_tax_drag`), over those periods.

    Raises:
        ValueError: The benchmark's times differ from the run's.
    """
    if benchmark.times != run.times:
        raise ValueError("the benchmark's times differ from the strategy's")
    gap = statistics.fmean(map(operator.sub, run.returns[first:], benchmark.returns[first:]))
    if run.short:
        return gap
    extra = _tax_drag(run, settings, first) - _tax_drag(benchmark, settings, first)
    return gap - extra / len(run.returns[first:])
