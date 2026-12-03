"""Evaluate a portfolio of strategies through the harness (#299).

A portfolio holds strategies, each with a weight (:func:`weight`). At each
time, :func:`combined` sums each strategy's checked targets times its weight, as the hourly
tick does in paper trading. So the portfolio is one run of :func:`harness.simulate` over
the union of its tickers. Trades between its strategies net out, and the venue charges
each net trade once. A fixed weight means a rebalance each period.

:func:`evaluate_portfolio` judges that run with the verdict (#12), with the planted oracle and
the harness's own checks. Its benchmarks are buy-and-hold and 1/N of the union of tickers,
on the same times (#261). It also records each holding's contribution to return and to risk,
for the tearsheet (#236). Each strategy runs alone on the same market for that.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime

from open_familyoffice import betas, cash, fee_venues, fragility, fxcarry, portfolio_weights
from open_familyoffice import capital as use
from open_familyoffice.actions import CLOSE, basis
from open_familyoffice.benchmarks import Policy
from open_familyoffice.dividend_tax import net_dividends
from open_familyoffice.evaluation import Estimate, Evaluation
from open_familyoffice.feed import Feed, incremental, incremental_scheduled
from open_familyoffice.harness import (
    Records,
    Run,
    Settings,
    _excess,
    benchmark_runs,
    market,
    simulate,
    strategy_policy,
)
from open_familyoffice.harness_checks import with_checks as _report
from open_familyoffice.oracle import Oracle
from open_familyoffice.schedule import finest
from open_familyoffice.store import Bar
from open_familyoffice.strategies import Targets, _ticker_delays
from open_familyoffice.stress import report
from open_familyoffice.units import Holding, Portfolio, Registry
from open_familyoffice.verdict import Case, judge, mean_gross


def weight(portfolio: Portfolio, holding: Holding) -> float:
    """A holding's weight: its own, or an equal share, 1/N, when it has none yet.

    The hourly tick and the harness both weigh a portfolio's strategies by this rule.

    Args:
        portfolio: The portfolio.
        holding: One of its holdings.

    Returns:
        The weight.
    """
    return 1 / len(portfolio.holdings) if holding.weight is None else holding.weight


def close_values(bars: Sequence[Bar]) -> list[float]:
    """The closes of a ticker's bars, oldest first.

    Args:
        bars: The bars.

    Returns:
        Each close, from the bars that have one.
    """
    return [float(b.values[CLOSE]) for b in bars if CLOSE in b.values]


def weights(portfolio: Portfolio, shares: Mapping[str, Mapping[str, float]],
            closes: Mapping[str, Sequence[float]]) -> dict[str, float]:  # fmt: skip
    """Each holding's weight now: fixed, equal, inverse volatility, HRP or shrunk min-var.

    Windowed rules (``inverse_volatility``, ``hrp``, ``shrunk_min_variance``) fit weights
    ex ante from each strategy's book returns over the trailing ``window`` past bars only.
    A strategy whose spread can't be read, or is 0 (as in cash), gets weight 0. If no
    strategy has positive spread, the weights fall back to equal.

    Args:
        portfolio: The portfolio.
        shares: Each strategy's shares now, by its id.
        closes: Each ticker's closes up to now. Only windowed weightings read them.

    Returns:
        Each holding's weight, by its strategy's id. They sum to 1.
    """
    fixed = {h.strategy: weight(portfolio, h) for h in portfolio.holdings}
    return portfolio_weights.compute_weights(
        portfolio.weighting, fixed, shares, closes, portfolio.window
    )


def _tail_closes(bars: Sequence[Bar], need: int) -> list[float]:
    """The last ``need`` closes of ``bars``, oldest first, without scanning the full history.

    Args:
        bars: The bars, oldest first.
        need: How many trailing closes are required (``window + 1``).

    Returns:
        Up to ``need`` trailing close prices, oldest first.
    """
    out: list[float] = []
    for bar in reversed(bars):
        if CLOSE in bar.values:
            out.append(float(bar.values[CLOSE]))
            if len(out) == need:
                break
    out.reverse()
    return out


def combined(registry: Registry, portfolio: Portfolio, records: Records,
             targets_of: Mapping[str, Targets], feed: Feed = basis) -> Policy:  # fmt: skip
    """The portfolio as one policy: each strategy's checked targets times its weight, summed.

    Args:
        registry: The registry.
        portfolio: The portfolio.
        records: Each series' stored lines, for every held strategy.
        targets_of: Each held strategy's ``targets`` function, by its id.
        feed: What each strategy may see at a time.

    Returns:
        The policy.
    """
    # Share one incremental feed across all holdings and close reads so shared series index once.
    read = incremental() if feed is basis else feed
    events = incremental_scheduled() if feed is basis else None
    parts = {h.strategy: strategy_policy(registry, registry.strategies[h.strategy], records,
                                         targets_of[h.strategy], read, events=events)
             for h in portfolio.holdings}  # fmt: skip
    held = {t for h in portfolio.holdings for t in registry.strategies[h.strategy].tickers}
    sources = {t: registry.tickers[t].sources[0] for t in sorted(held)}
    delays = _ticker_delays(registry, [registry.strategies[h.strategy] for h in portfolio.holdings])

    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The portfolio's net targets at ``now``.

        Args:
            now: The time.
            drifted: The weights drifted to ``now``, which each strategy may ignore.

        Returns:
            Each ticker's summed weight.
        """
        # pragma: no mutate, equivalent: each strategy's policy ignores the drifted weights
        shares = {sid: part(now, drifted) for sid, part in parts.items()}  # pragma: no mutate
        closes = {}
        if portfolio.window is not None:
            need = portfolio.window + 1
            closes = {
                t: _tail_closes(read(records.get(src, ()), now, delays[t]), need)
                for t, src in sources.items()
            }
        out: dict[str, float] = {}
        for sid, w in weights(portfolio, shares, closes).items():
            for ticker, share in shares[sid].items():
                out[ticker] = out.get(ticker, 0.0) + w * share
        return out

    return policy


def contributions(alone: Mapping[str, Run], weights: Mapping[str, float],
                  total: Run) -> dict[str, Estimate]:  # fmt: skip
    """Each holding's contribution to the portfolio's return and to its risk.

    The return's is $w_i \\bar r_i$, the holding's weight times its own mean return per
    period. The risk's is the Euler share $w_i\\,\\mathrm{cov}(r_i, r_p)/\\mathrm{var}(r_p)$. The
    shares sum to 1 when the portfolio's return is the holdings' weighted sum. Costs and
    netting make the sums close to, not exactly, the portfolio's own.

    Args:
        alone: Each strategy's run alone, on the portfolio's times, by its id.
        weights: Each strategy's weight, by its id.
        total: The portfolio's run.

    Returns:
        Two metrics per holding: "contribution <id> return" and "contribution <id> risk".
        A portfolio whose return doesn't vary gives each a risk share of 0.
    """
    spread = statistics.variance(total.returns)
    out = {}
    for sid, run in alone.items():
        w = weights[sid]
        out[f"contribution {sid} return"] = Estimate(w * statistics.fmean(run.returns))
        share = w * statistics.covariance(run.returns, total.returns) / spread if spread else 0.0
        out[f"contribution {sid} risk"] = Estimate(share)
    return out


def evaluate_portfolio(registry: Registry, records: Records, portfolio: Portfolio,
                       targets_of: Mapping[str, Targets], at: datetime,
                       settings: Settings) -> Evaluation:  # fmt: skip
    """Backtest a portfolio, run its benchmarks and the oracle, and give the verdict.

    Args:
        registry: The registry.
        records: Each series' stored lines: every held strategy's tickers' first sources and
            its other series.
        portfolio: The portfolio.
        targets_of: Each held strategy's ``targets`` function, by its id.
        at: When the evaluation is made. Only what was known by then is used.
        settings: The venue, the tax regime, the capital and StepM's seed.

    Returns:
        The evaluation record, of kind "portfolios", with each holding's contributions and
        each holding's returns alone, on the portfolio's times (#1351).
    """
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    tickers = sorted({t for s in held for t in s.tickers})
    firsts = {t: registry.tickers[t].sources[0] for t in tickers}
    m = market({t: records[src] for t, src in firsts.items()}, at, _ticker_delays(registry, held),
               {t: registry.tickers[t].spread for t in tickers})  # fmt: skip
    money = {t: registry.tickers[t].currency for t in tickers}
    m = replace(
        m,
        dividends=net_dividends(m.dividends, money, settings.regime),
        cash=cash.bill_returns(records.get(cash.RISK_FREE, ()), m.times),
    )
    m = fxcarry.carried(m, registry, records)  # each pair earns its rates' gap (#1081)
    m = fee_venues.venued(m, registry)  # a spot crypto pair pays its exchange's fees (#1347)
    model, capital, feed = settings.venue, settings.capital, settings.feed
    horizon = finest([s.horizon for s in held])  # it acts when its finest strategy is due
    run = simulate(m, combined(registry, portfolio, records, targets_of, feed), model, capital,
                   horizon)  # fmt: skip
    benchmarks = benchmark_runs(m, tickers, model, capital, horizon)
    # The oracle runs through the first strategy's feed, which every holding shares.
    oracle = Oracle(held[0].tickers[0])
    simulate(m, strategy_policy(registry, held[0], records, oracle, feed), model, capital)
    excess = min(_excess(run, b, settings) for b in benchmarks)
    case = Case("portfolios", portfolio.id, at.isoformat(), run.times[0], run.times[-1],
                # One trial, whose DSR is its PSR, so the trials' variance isn't used.
                [list(run.returns)], 0, 0.0, benchmarks[0].returns, excess,  # pragma: no mutate
                not oracle.saw_future, seed=settings.seed, lags=min(5, len(run.returns) - 1),
                block=min(5, len(run.returns)), exposure=mean_gross(run.held))  # fmt: skip
    alone = {s.id: simulate(m, strategy_policy(registry, s, records, targets_of[s.id], feed),
                            model, capital, s.horizon) for s in held}  # fmt: skip
    weights = {h.strategy: weight(portfolio, h) for h in portfolio.holdings}
    frag = fragility.for_portfolio(run, m, records, registry, portfolio, targets_of, settings)
    extra = {**report(run, m, records, at, settings), **contributions(alone, weights, run),
             **betas.report(run, benchmarks[0], m.times, records, at),
             **use.report(alone, weights, seed=settings.seed), **frag}  # fmt: skip
    series = tuple(zip(run.times, run.returns, benchmarks[0].returns, strict=True))
    members = {sid: tuple(r.returns) for sid, r in alone.items()}  # on the same m.times
    e = _report(replace(judge(case), series=series, bills=run.bills, members=members), run,
                registry, tickers, settings, extra)  # fmt: skip
    return replace(e, checks=e.checks + fxcarry.check(m, run))
