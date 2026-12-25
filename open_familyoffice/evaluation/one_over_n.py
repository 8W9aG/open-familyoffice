"""The passive benchmark policies, harder-of-two selection (#1903) and 1/N report (#1184).

Buy and hold shares the start among the tickers listed then. Later, a ticker that it has not
bought can list. Then it sells down the others and shares the book equally among the tickers
listed then (#1422). Between those times, the weights drift. Reset sets the newest equal
weights back at each period of the strategy's horizon (#1903). Both run through the harness.
The one with the higher compounded return is the primary benchmark. For two or more tickers,
1/N joins as the third benchmark, and :func:`report` reports it alongside which tickers buy
and hold starts with.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice.costs import fxcarry
from open_familyoffice.evaluation.evaluation import WARNING, Check, Estimate
from open_familyoffice.schedule import DAILY, due
from open_familyoffice.site.labels import summary

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.costs.costs import CostModel
    from open_familyoffice.evaluation.harness import Market, Run

Policy = Callable[[datetime, dict[str, float]], dict[str, float]]  # (now, drifted) to targets
YEAR = 365.25  # days a year, for the 1/N run's yearly numbers


def listed(tickers: Sequence[str], m: Market | None, now: datetime) -> list[str]:
    """The tickers that have a close at ``now``: those that are listed then (#862).

    Args:
        tickers: The universe.
        m: The market, or None to take every ticker.
        now: The time.

    Returns:
        The tickers, or all of them when none has a close.
    """
    found = [t for t in tickers if m is None or now in m.closes[t]]
    return found or list(tickers)


def shares(held: Sequence[str], weights: Mapping[str, float] | None = None) -> dict[str, float]:
    """The tickers' shares of the book: equal, or in proportion to ``weights`` (#3933).

    Args:
        held: The tickers to share the book among, at least one.
        weights: Each ticker's weight, or None for equal shares.

    Returns:
        Each ticker's share. They sum to 1.

    Examples:
        >>> shares(["A", "B"])
        {'A': 0.5, 'B': 0.5}
        >>> shares(["A", "B"], {"A": 0.375, "B": 0.125, "C": 0.5})
        {'A': 0.75, 'B': 0.25}
    """
    if weights is None:
        return dict.fromkeys(held, 1 / len(held))
    total = math.fsum(weights[t] for t in held)
    return {t: weights[t] / total for t in held}


def buy_and_hold(tickers: Sequence[str], m: Market | None = None,
                 weights: Mapping[str, float] | None = None) -> Policy:  # fmt: skip
    """Equal shares of the listed tickers at the start and at each new listing, else drift.

    The maintainer chose this rule on #1422 (option 2). A ticker that the policy has not bought
    can get a close. Then the policy sells down the others and gives each listed ticker an
    equal share of the book. At other times it returns ``drifted`` itself, so no trade is made.

    Args:
        tickers: The universe.
        m: The market, to share the book among the tickers listed then, or None.
        weights: A passive strategy's weights (:mod:`sizing.passive`), or None for equal shares.

    Returns:
        The policy.
    """
    bought: set[str] = set()  # the tickers that the policy gave a weight since its start

    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """Equal shares at the start and when a ticker lists, else the drifted weights.

        Args:
            now: The time.
            drifted: The weights drifted to now.

        Returns:
            The targets: ``drifted`` itself when no new ticker lists at ``now``.
        """
        priced = (t for t in tickers if m is None or now in m.closes[t])
        if drifted and bought.issuperset(priced):
            return drifted
        if not drifted:  # the start, or a time when no ticker was priced yet (#1414)
            bought.clear()
        held = listed(tickers, m, now)
        bought.update(held)
        return shares(held, weights)

    return policy


def one_over_n(tickers: Sequence[str], m: Market | None = None) -> Policy:
    """Equal shares of every listed ticker, rebalanced at each time.

    Args:
        tickers: The universe.
        m: The market, to share each time among the tickers listed then, or None.

    Returns:
        The policy.
    """

    def policy(now: datetime, _drifted: dict[str, float]) -> dict[str, float]:
        """Equal shares of the tickers listed at ``now``.

        Args:
            now: The time.
            _drifted: Unused: the weights are set afresh.

        Returns:
            The targets.
        """
        held = listed(tickers, m, now)
        return dict.fromkeys(held, 1 / len(held))

    return policy


def reset(tickers: Sequence[str], m: Market | None = None, horizon: str | None = None) -> Policy:
    """Buy and hold's newest equal shares, reset at the first time of each horizon period (#1903).

    Dividends paid into cash reinvest at the next reset. Each reset is charged as a trade, as
    :func:`fxcarry.resized` charges a currency pair's resize.

    Args:
        tickers: The universe.
        m: The market, to share the book among the tickers listed then, or None.
        horizon: How often the weights reset: one of ``schedule.HORIZONS``. None resets daily.

    Returns:
        The policy.
    """
    every = DAILY if horizon is None else horizon
    base = buy_and_hold(tickers, m)
    start: dict[str, float] = {}  # pragma: no mutate, equivalent: the first call sets it
    last: datetime | None = None  # pragma: no mutate, equivalent: the first call sets it

    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The starting weights at the start and when ``every`` is due, else drifted weights.

        Args:
            now: The time.
            drifted: The weights drifted to now.

        Returns:
            The targets.
        """
        nonlocal start, last
        targets = base(now, drifted)
        if targets is not drifted:  # the start, or a new listing: new equal shares (#1422)
            start, last = dict(targets), now
        elif due(last, every, now):
            last = now
            return targets | {t: start[t] for t in targets.keys() & start.keys()}
        return targets

    return policy


class BenchmarkRuns(list["Run"]):
    """Benchmark runs, carrying the non-gating ``benchmark`` check for the pair (#1903)."""

    def __init__(self, runs: Sequence[Run], check: Check) -> None:
        """Store the ordered benchmark runs and the check naming the primary benchmark.

        Args:
            runs: Simulated benchmark runs, primary first.
            check: Non-gating ``benchmark`` check recording both total returns.
        """
        super().__init__(runs)
        self.check = check


def total_return(run: Run) -> float:
    """A run's compounded total return over all of its periods (#1903).

    Args:
        run: The simulated run.

    Returns:
        The compounded return, ``prod(1 + r) - 1``.
    """
    return math.prod(1 + r for r in run.returns) - 1


def benchmark_check(hold: Run, rebalanced: Run, horizon: str | None) -> Check:
    """Non-gating check stating which of buy-and-hold and reset the verdict read (#1903).

    Args:
        hold: The buy-and-hold run.
        rebalanced: The horizon-reset run.
        horizon: The reset horizon, or None for daily.

    Returns:
        A passed ``benchmark`` check naming the chosen benchmark and both total returns.
    """
    held_total, reset_total = total_return(hold), total_return(rebalanced)
    every = DAILY if horizon is None else horizon
    picked = f"reset ({every})" if reset_total > held_total else "buy and hold"
    return Check(
        "benchmark",
        True,
        f"{WARNING} (#1903): the verdict read {picked} "
        f"(buy and hold {held_total:+.1%}, reset {every} {reset_total:+.1%})",
    )


def pair_runs(
    m: Market,
    tickers: Sequence[str],
    model: CostModel,
    capital: float,
    horizon: str | None = None,
) -> BenchmarkRuns:
    """Simulate buy-and-hold and reset benchmarks, harder first, plus 1/N for 2+ (#1903).

    Args:
        m: The market.
        tickers: The universe.
        model: The venue's cost model.
        capital: The starting capital, in currency.
        horizon: How often ``reset`` resets every ticker (and ``fxcarry.resized`` resizes an
            unfunded pair or future); None is daily.

    Returns:
        :class:`BenchmarkRuns`: the higher-returning of buy-and-hold and reset first (ties keep
        buy-and-hold first), the other second, and 1/N third when ``len(tickers) > 1``.
    """
    from open_familyoffice.evaluation import harness  # a cycle

    hold = harness.simulate(
        m,
        fxcarry.resized(buy_and_hold(tickers, m), m.carry | m.multipliers, horizon),
        model,
        capital,
    )
    rebalanced = harness.simulate(m, reset(tickers, m, horizon), model, capital)
    ordered = (
        [rebalanced, hold] if total_return(rebalanced) > total_return(hold) else [hold, rebalanced]
    )
    if len(tickers) > 1:
        ordered.append(harness.simulate(m, one_over_n(tickers, m), model, capital))
    return BenchmarkRuns(ordered, benchmark_check(hold, rebalanced, horizon))


def report(runs: Sequence[Run], tickers: Sequence[str],
           m: Market) -> tuple[dict[str, Estimate], tuple[Check, ...]]:  # fmt: skip
    """The 1/N run's numbers, and which tickers buy and hold starts with (#1184).

    Buy and hold shares the start among the tickers listed then. It buys each later ticker at
    its listing, when it shares the book equally again (#1422). 1/N holds each one from its
    listing and rebalances at each time. The verdict's excess check takes the worse of
    all benchmark runs, so a reader needs 1/N beside the primary benchmark.

    Args:
        runs: The benchmark runs (``benchmarks.named_runs``): the primary and other of the
            buy-and-hold/reset pair, then 1/N at index 2 for 2+ tickers.
        tickers: The strategy's tickers.
        m: The market.

    Returns:
        "1/N: a year", "1/N: Sharpe" (a year) and "1/N: drawdown", and the "benchmark tickers"
        warning. Both are empty with no 1/N run: one ticker, or a named benchmark. The Sharpe
        ratio is over the 1/N run's bills, as the strategy's is (#1348, #2015). A market with
        no bill rate gives a ratio over 0.
    """
    if len(runs) < 3:
        return {}, ()
    years = (m.times[-1] - m.times[0]).days / YEAR
    found = summary(runs[2].returns, years, runs[2].bills)  # over the bills, as ours (#2015)
    metrics = {f"1/N: {name}": Estimate(found[key]) for name, key in
               (("a year", "a year"), ("Sharpe", "sharpe"), ("drawdown", "max drawdown"))
               if not math.isnan(found[key])}  # fmt: skip
    held = listed(tickers, m, m.times[0])
    later = [t for t in tickers if t not in held]
    reason = (f"buy and hold holds {', '.join(held)} from {m.times[0].date()}: "
              f"{', '.join(later)} list later, and buy and hold buys each at its listing with "
              "an equal share of the book (#1422)" if later
              else "buy and hold holds every ticker from the start")  # fmt: skip
    return metrics, (Check("benchmark tickers", not later, f"{WARNING} (#1184): {reason}"),)
