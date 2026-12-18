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
from bisect import bisect_right
from collections.abc import Callable, Mapping, MutableMapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import cast

from labinacan.progress import Stages

from open_familyoffice import (
    betas,
    cash,
    factors,
    fragility,
    futures,
    fxcarry,
    portfolio_weights,
    survivorship,
)
from open_familyoffice import capital as use
from open_familyoffice.benchmarks import Policy
from open_familyoffice.data.markets.actions import CLOSE, basis
from open_familyoffice.dividend_tax import net_dividends
from open_familyoffice.evaluation import Estimate, Evaluation
from open_familyoffice.feed import Feed, incremental, incremental_scheduled
from open_familyoffice.fees import venues as fee_venues
from open_familyoffice.harness import (
    Records,
    Settings,
    benchmark_runs,
    market,
    simulate,
    strategy_policy,
)
from open_familyoffice.harness_checks import _excess, _versus
from open_familyoffice.harness_checks import with_checks as _report
from open_familyoffice.market_setup import Market
from open_familyoffice.oracle import Oracle
from open_familyoffice.phases.simulated import Simulated, used_sources, watched
from open_familyoffice.schedule import finest
from open_familyoffice.sizing.weights import net_buffer
from open_familyoffice.storage import bad_prints
from open_familyoffice.storage.futures_rolls import own_times
from open_familyoffice.store import Bar
from open_familyoffice.strategies import Targets, _ticker_delays, targets_for
from open_familyoffice.stress import excess_runs, report
from open_familyoffice.switching import regime as regime_switch
from open_familyoffice.switching.regime import Regime
from open_familyoffice.units import SHARED_POOL, Holding, Portfolio, Registry
from open_familyoffice.verdict import Case, judge, mean_gross
from open_familyoffice.withholding import source_of

# The steps of one portfolio's simulate phase, which :func:`simulated_portfolio` names (#1748).
STAGES = ("running the portfolio", "its benchmarks, the oracle and each strategy alone",
          "its fragility", "its reports")  # fmt: skip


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
    """Each holding's weight now: fixed, equal, inverse volatility, HRP, shrunk min-var or shared.

    Windowed rules (``inverse_volatility``, ``hrp``, ``shrunk_min_variance``) fit weights
    ex ante from each strategy's book returns over the trailing ``window`` past bars only.
    A strategy whose spread can't be read, or is 0 (as in cash), gets weight 0. If no
    strategy has positive spread, the weights fall back to equal.

    Args:
        portfolio: The portfolio.
        shares: Each strategy's shares now, by its id.
        closes: Each ticker's closes up to now. Only windowed weightings read them.

    Returns:
        Each holding's weight, by its strategy's id. They sum to 1, except in a shared pool,
        where a weight multiplies the strategy's shares.
    """
    fixed = {h.strategy: weight(portfolio, h) for h in portfolio.holdings}
    return portfolio_weights.compute_weights(portfolio.weighting, fixed, shares, closes,
                                             portfolio.window, portfolio.cap)  # fmt: skip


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


Dropped = dict[str, list[datetime]]  # each ticker's bad prints, by the times dropped (#2414)
State = Callable[[datetime], tuple[float, dict[str, float]]]  # a regime's state and its weights


def regime_reader(registry: Registry, regime: Regime, records: Records, read: Feed,
                  events: Feed | None) -> State:  # fmt: skip
    """The state of a regime portfolio at each act: its condition, through its switch (#3126).

    Args:
        registry: The registry.
        regime: The portfolio's regime.
        records: Each series' stored lines, the condition's series included.
        read: The feed that the portfolio's strategies share.
        events: The scheduled-event feed that they share, or None.

    Returns:
        A function of the time that gives whether the state is on, and that state's weights.
        A blend's state is its weight on the on state (#3274). It steps the switch, so call
        it once at each act, in time order. A regime with ``forced`` states reads them in
        place of its condition.
    """
    switch, forced, signal = regime_switch.Switch(regime.hold), regime.forced, regime.signal
    times = sorted(forced or {})
    policy = strategy_policy(registry, signal, records, cast(Targets, targets_for(signal)), read,
                             events=events)  # fmt: skip

    def state(now: datetime) -> tuple[float, dict[str, float]]:
        """The state at ``now``, and its weights.

        Args:
            now: The time of the act.

        Returns:
            Whether the state is on, or a blend's weight on it, and each strategy's weight.
        """
        if forced is not None:
            reading = regime_switch.forced_at(times, forced, now)
        else:
            targets = policy(now, {})  # pragma: no mutate (its rule ignores the drifted weights)
            reading = (regime_switch.blended(targets) if regime.blend
                       else regime_switch.holds(targets))  # fmt: skip
        on = reading if regime.blend else switch.step(bool(reading))
        return on, regime_switch.weights(regime, on)

    return state


def combined(  # long-function: the policy closure, with the weights and demands it keeps
    registry: Registry, portfolio: Portfolio, records: Records,
    targets_of: Mapping[str, Targets], feed: Feed = basis,
    seen: MutableMapping[datetime, dict[str, float]] | None = None,
    asked: MutableMapping[datetime, dict[str, float]] | None = None,
    states: MutableMapping[datetime, float] | None = None,
) -> Policy:  # fmt: skip
    """The portfolio as one policy: each strategy's checked targets times its weight, summed.

    Args:
        registry: The registry.
        portfolio: The portfolio.
        records: Each series' stored lines, for every held strategy.
        targets_of: Each held strategy's ``targets`` function, by its id.
        feed: What each strategy may see at a time.
        seen: Where the policy writes the weights that it sets each time it acts, by the
            time, or None to keep none. A windowed weighting sets them again each time (#1519).
        asked: Where the policy writes each strategy's demand for capital each time it acts
            (``portfolio_weights.demand``), by the time, or None to keep none (#1427).
        states: Where a regime portfolio's policy writes its state each time it acts, by the
            time, or None to keep none (#3126).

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
    sources = {t: registry.tickers[t].price_in(records) for t in sorted(held)}
    delays = _ticker_delays(registry, [registry.strategies[h.strategy] for h in portfolio.holdings])
    state = (None if portfolio.regime is None
             else regime_reader(registry, portfolio.regime, records, read, events))  # fmt: skip

    def policy(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
        """The portfolio's net targets at ``now``.

        Args:
            now: The time.
            drifted: The weights drifted to ``now``, which the portfolio's ``buffer`` reads.

        Returns:
            Each ticker's summed weight, buffered when the portfolio sets ``buffer`` (#1640).
        """
        # pragma: no mutate, equivalent: each strategy's policy ignores the drifted weights
        shares = {sid: part(now, drifted) for sid, part in parts.items()}  # pragma: no mutate
        closes = {}  # pragma: no mutate (only a windowed weighting reads the closes)
        if portfolio.window is not None:
            need = portfolio.window + 1
            closes = {
                t: _tail_closes(read(records.get(src, ()), now, delays[t]), need)
                for t, src in sources.items()
            }
        out: dict[str, float] = {}
        if state is not None:
            on, now_weights = state(now)
            if states is not None:
                states[now] = on
        else:
            now_weights = weights(portfolio, shares, closes)
        if seen is not None:
            seen[now] = now_weights
        if asked is not None:
            asked[now] = {sid: portfolio_weights.demand(book) for sid, book in shares.items()}
        for sid, w in now_weights.items():
            for ticker, share in shares[sid].items():
                out[ticker] = out.get(ticker, 0.0) + w * share
        return out if portfolio.buffer is None else net_buffer(out, drifted, portfolio.buffer)

    return policy


def in_force(seen: Mapping[datetime, Mapping[str, float]], starts: Sequence[datetime],
             ids: Sequence[str]) -> dict[str, tuple[float, ...]]:  # fmt: skip
    """Each strategy's weight in each period: the weight that the policy last set (#1519).

    ``simulate`` holds the targets that the policy sets at a period's start until its end,
    and drifts them until the policy acts again. So a period's weight is the one set at
    the last time the policy acted, at or before the period's start.

    Args:
        seen: The weights that the policy set each time it acted, by the time.
        starts: Each period's start, in time order.
        ids: The strategies' ids.

    Returns:
        Each strategy's weight in each period, by its id. A period before the policy's
        first act, or a strategy that the policy gave no weight, has a weight of 0.

    Examples:
        >>> from datetime import datetime as d
        >>> seen = {d(2026, 1, 2): {"a": 0.25, "b": 0.75}, d(2026, 1, 4): {"a": 1.0}}
        >>> in_force(seen, [d(2026, 1, 1), d(2026, 1, 2), d(2026, 1, 3), d(2026, 1, 4)], ["a", "b"])
        {'a': (0.0, 0.25, 0.25, 1.0), 'b': (0.0, 0.75, 0.75, 0.0)}
    """
    acts = sorted(seen)
    now = [seen[acts[i - 1]] if (i := bisect_right(acts, t)) else {} for t in starts]
    return {sid: tuple(w.get(sid, 0.0) for w in now) for sid in ids}


def contributions(alone: Mapping[str, Sequence[float]], path: Mapping[str, Sequence[float]],
                  total: Sequence[float]) -> dict[str, Estimate]:  # fmt: skip
    """Each holding's contribution to the portfolio's return and to its risk.

    The holding's part of each period's return is $w_{i,t} r_{i,t}$, its weight in that
    period times its own return. The return's share is the mean of that part. The risk's
    is the Euler share $\\mathrm{cov}(w_{i,t} r_{i,t}, r_p)/\\mathrm{var}(r_p)$. With fixed
    weights, these are $w_i \\bar r_i$ and $w_i\\,\\mathrm{cov}(r_i, r_p)/\\mathrm{var}(r_p)$.
    The shares sum to 1 when the portfolio's return is the holdings' weighted sum. Costs,
    netting and the weights' drift between rebalances make the sums close to, not exactly,
    the portfolio's own (#1519).

    Args:
        alone: Each strategy's returns alone, on the portfolio's times, by its id.
        path: Each strategy's weight in each period, by its id (:func:`in_force`).
        total: The portfolio's returns.

    Returns:
        Two metrics per holding: "contribution <id> return" and "contribution <id> risk".
        A portfolio whose return doesn't vary gives each a risk share of 0.
    """
    spread = statistics.variance(total)
    out = {}
    for sid, returns in alone.items():
        part = [w * r for w, r in zip(path[sid], returns, strict=True)]
        out[f"contribution {sid} return"] = Estimate(statistics.fmean(part))
        share = statistics.covariance(part, total) / spread if spread else 0.0
        out[f"contribution {sid} risk"] = Estimate(share)
    return out


def portfolio_market(registry: Registry, records: Records, portfolio: Portfolio, at: datetime,
                     settings: Settings) -> tuple[Market, Records, Dropped]:  # fmt: skip
    """The market that a portfolio runs on, as a strategy's run builds it.

    A study can run the portfolio's policy on it alone, without the members and the reports
    of :func:`simulated_portfolio`. The regime study's random switches do this (#3126).

    Args:
        registry: The registry.
        records: Each series' stored lines.
        portfolio: The portfolio.
        at: When the evaluation is made. Only what was known by then is used.
        settings: The venue and the tax regime.

    Returns:
        The market, the records with bad prints dropped, and what was dropped.
    """
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    tickers = sorted({t for s in held for t in s.tickers})
    firsts = {t: registry.tickers[t].price_in(records) for t in tickers}
    records, dropped = bad_prints.cleaned(records, firsts)  # as a strategy's run does (#2414)
    m = market({t: records[src] for t, src in firsts.items()}, at, _ticker_delays(registry, held),
               {t: registry.tickers[t].spread for t in tickers})  # fmt: skip
    sources = {t: source_of(registry.tickers[t]) for t in tickers}
    m = replace(
        m,
        dividends=net_dividends(m.dividends, sources, settings.regime),
        cash=cash.bill_returns(records.get(cash.RISK_FREE, ()), m.times),
    )
    # A future's fill is charged in contracts, and it pays its rolls, as in the harness (#391).
    m = futures.priced(
        m, {t: registry.tickers[t].contract for t in tickers}, own_times(registry, records, tickers)
    )  # a stated rule's rolls (#2836)
    m = fxcarry.carried(m, registry, records)  # each pair earns its rates' gap (#1081)
    return fee_venues.venued(m, registry), records, dropped  # a crypto pair pays fees (#1347)


def simulated_portfolio(  # long-function: one run, then its members, benchmarks and reports
    registry: Registry, records: Records, portfolio: Portfolio, targets_of: Mapping[str, Targets],
    at: datetime, settings: Settings,
) -> Simulated:  # fmt: skip
    """The simulate phase: run the portfolio, its members alone, its benchmarks and the oracle.

    Args:
        registry: The registry.
        records: Each series' stored lines: every held strategy's tickers' first sources and
            its other series.
        portfolio: The portfolio.
        targets_of: Each held strategy's ``targets`` function, by its id.
        at: When the evaluation is made. Only what was known by then is used.
        settings: The venue, the tax regime, the capital and StepM's seed.

    Returns:
        The bundle (:class:`simulated.Simulated`), for :func:`judged_portfolio` (#3196).
    """
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    tickers = sorted({t for s in held for t in s.tickers})
    m, records, dropped = portfolio_market(registry, records, portfolio, at, settings)
    model, capital, feed = settings.venue, settings.capital, settings.feed
    horizon = finest([s.horizon for s in held])  # it acts when its finest strategy is due
    seen: dict[datetime, dict[str, float]] = {}
    asked: dict[datetime, dict[str, float]] = {}  # each strategy's demand, for a shared pool
    states: dict[datetime, float] = {}  # a regime portfolio's state at each act (#3126)
    stages = Stages(len(STAGES))  # an hourly run can take minutes, so it says where it is (#1748)
    stages.next(f"{portfolio.id}: {STAGES[0]} on {len(m.times)} times")
    run = simulate(m, combined(registry, portfolio, records, targets_of, feed, seen, asked, states),
                   model, capital, horizon)  # fmt: skip
    stages.next(f"{portfolio.id}: {STAGES[1]}")
    benchmarks = benchmark_runs(m, tickers, model, capital, horizon)
    oracle = Oracle(held[0].tickers[0])  # through the first strategy's feed, which all share
    simulate(m, strategy_policy(registry, held[0], records, oracle, feed), model, capital)
    alone = {s.id: simulate(m, strategy_policy(registry, s, records, targets_of[s.id], feed),
                            model, capital, s.horizon) for s in held}  # fmt: skip
    ids = [h.strategy for h in portfolio.holdings]
    path = in_force(seen, m.times[:-1], ids)
    means = {sid: statistics.fmean(ws) for sid, ws in path.items()}  # each mean weight (#1519)
    stages.next(f"{portfolio.id}: {STAGES[2]}")
    frag = fragility.for_portfolio(run, m, records, registry, portfolio, targets_of, settings)
    shares = contributions({sid: r.returns for sid, r in alone.items()}, path, run.returns)
    pool = (use.pool_report(path, in_force(asked, m.times[:-1], ids), portfolio.cap)
            if portfolio.weighting == SHARED_POOL else {})  # fmt: skip
    stages.next(f"{portfolio.id}: {STAGES[3]}")
    reports = {**report(run, m, records, at, settings, benchmarks[0]),
               **shares, **pool, **betas.report(run, benchmarks[0], m.times, records, at),
               **factors.report(run, m.times, records, at),
               **use.report(alone, means, seed=settings.seed), **frag,
               **{k: Estimate(v) for k, v in regime_switch.summary(states).items()}}  # fmt: skip
    survivor = survivorship.of(registry, records, tickers, [s.rule for s in held], run.times, at)
    return Simulated(
        "portfolios", portfolio.id, at, run, benchmarks, not oracle.saw_future, survivor, reports,
        excess_runs(run, m, settings, horizon),
        checks=(benchmarks.check,) + fxcarry.check(m, run) + bad_prints.checks(dropped),
        members={sid: tuple(r.returns) for sid, r in alone.items()},  # on the same m.times
        exposure={sid: tuple(use.gross(r)) for sid, r in alone.items()},  # for the climb (#3199)
        weights=means,
    )  # fmt: skip


def judged_portfolio(sim: Simulated, registry: Registry, portfolio: Portfolio, at: datetime,
                     settings: Settings) -> Evaluation:  # fmt: skip
    """The judge phase: the tax, the verdict, the harness's own checks and the metrics.

    Args:
        sim: The bundle from :func:`simulated_portfolio`.
        registry: The registry.
        portfolio: The portfolio.
        at: When the evaluation is made.
        settings: The venue, the tax regime, the capital and StepM's seed.

    Returns:
        The evaluation record (:func:`evaluate_portfolio`).
    """
    run, benchmarks = sim.run, sim.benchmarks
    held = [registry.strategies[h.strategy] for h in portfolio.holdings]
    tickers = sorted({t for s in held for t in s.tickers})
    excess, gap = _versus(run, benchmarks, settings)  # the mean, and the check's Sharpe gap (#2948)
    case = Case("portfolios", portfolio.id, at.isoformat(), run.times[0], run.times[-1],
                # One trial, whose DSR is its PSR, so the trials' variance isn't used.
                [list(run.returns)], 0, 0.0, benchmarks[0].returns, excess,  # pragma: no mutate
                sim.oracle_ok, seed=settings.seed, lags=min(5, len(run.returns) - 1),
                block=min(5, len(run.returns)), exposure=mean_gross(run.held),
                bills=run.bills, sharpe_gap=gap)  # the PSR over the bills (#1562)  # fmt: skip
    over = {name: Estimate(_excess(run, b, settings)) for name, b in sim.excess_over.items()}
    base = benchmarks[0].returns
    # One market gives equal lengths, so strict=True is equivalent.
    series = tuple(zip(run.times, run.returns, base, strict=True))  # pragma: no mutate
    e = _report(replace(judge(case), series=series, bills=run.bills, members=dict(sim.members),
                        weights=dict(sim.weights)), run,
                registry, tickers, settings, {**sim.reports, **over}, sim.survivor)  # fmt: skip
    return replace(e, checks=e.checks + sim.checks)


def evaluated_portfolio(registry: Registry, records: Records, portfolio: Portfolio,
                        targets_of: Mapping[str, Targets], at: datetime,
                        settings: Settings) -> tuple[Simulated, Evaluation]:  # fmt: skip
    """Backtest a portfolio and judge it: the simulate phase, then the judge phase (#3196).

    Args:
        registry: The registry.
        records: Each series' stored lines.
        portfolio: The portfolio.
        targets_of: Each held strategy's ``targets`` function, by its id.
        at: When the evaluation is made.
        settings: The venue, the tax regime, the capital and StepM's seed.

    Returns:
        The simulate phase's bundle, which a cache can keep, and the evaluation record.
    """
    with used_sources() as used:  # only the simulate phase keys the cache
        sim = simulated_portfolio(registry, records, portfolio, targets_of, at, settings)
    sim = replace(sim, used=watched(used))
    return sim, judged_portfolio(sim, registry, portfolio, at, settings)


def evaluate_portfolio(
    registry: Registry, records: Records, portfolio: Portfolio, targets_of: Mapping[str, Targets],
    at: datetime, settings: Settings,
) -> Evaluation:  # fmt: skip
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
        The evaluation record, of kind "portfolios", with each holding's contributions,
        each holding's returns alone, on the portfolio's times (#1351), and each holding's
        mean weight over the run (#1519). A shared pool adds each holding's capital used and
        the share of periods in which the pool scaled down (#1427).
    """
    return evaluated_portfolio(registry, records, portfolio, targets_of, at, settings)[1]
