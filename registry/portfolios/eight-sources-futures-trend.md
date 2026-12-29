# Eight sources of return, with a futures member that can leave a falling market

Draw `draw-1229202117`: a revise draw for a daily portfolio in the futures market, on `eight-sources-past-risk`. The sections before *The result* were written and committed before the portfolio's first test.

## What this revises

`eight-sources-past-risk` holds eight strategies in one pool of capital, each sized from its own past volatility. Its write-up names a weak point: with all eight sources, from July 2021, its Sharpe ratio of 1.00 is below that of its best member alone. A pool gains little from members that lose together.

Three of its members overlap: company quality holds stocks, one member holds gold, and `futures-risk-parity-commodities-vol-target` is always long stock, bond, gold and copper futures. The pool gives each of the three two-thirds of a full share of the risk for that reason. The two earlier revisions of this eight-member pool changed the bond member and the measure of risk. Neither changed the futures member.

This portfolio changes that one member. `futures-dual-ma-trend-financial-slots` takes its place. Each day it holds each of six financial futures only while the 50-day mean price is above the 200-day mean, and bills otherwise.

## The claim

With a futures member that leaves markets in a downtrend, the pool has a higher Sharpe ratio over the bills, on monthly returns, than `eight-sources-past-risk` over the same months.

## The mechanism

- **The old member can't leave.** It is long all six contracts at all times. When stocks and bonds fall together, as in 2022, it loses on both, while company quality loses too.
- **The new member can.** Long falls take a contract's 50-day mean below its 200-day mean, and the slot goes to bills. So the member should lose less in the months when the rest of the pool loses, and its correlation with the rest should be lower.
- **Who pays.** Investors who rebalance into falling markets, and hedgers who pay to be rid of a price risk. News reaches prices slowly while they trade.

**The case against.**

- **The timing is not proven.** Random timing with the same exposure does as well in about one draw in ten (`exposure null p-value` of 0.101). The climb over all strategies keeps such a rule out, because its limit is 0.05. Huang, Li, Wang and Zhou find that such profits come mostly from the assets' mean returns.
- **The new member is long only too.** While stocks and gold rise, it holds the same contracts as the old one. A sharp fall, as in March 2020, comes before the slow signal turns.
- **It has no copper, and it has the euro.** So two things change at once: the timing and the contracts.

## The sources

- Hurst, Ooi and Pedersen (2017), `docs/literature/century-of-trend-following.md`: trend rules paid in each decade of their sample, and did well in most of the largest falls of a stock and bond portfolio. The sample ends in 2016. Its rule is long and short, and this one is long only.
- Huang, Li, Wang and Zhou, `docs/literature/time-series-momentum-is-it-there.md`, for the case against.
- [Eight Sources of Return, Sized From the Past](../../papers/eight-sources-past-risk/README.md), this project's paper on the portfolio that this one changes. Its data ends on 2026-12-19.

No source tests this pool, so there is no split at a source's date.

## What the dependency graph says

`docs/tickers/ZB.md` and `docs/tickers/NQ.md` say that the latest build has no usable edge for either. The change uses no edge, and the other seven members are as they were.

## The exact rule

- **Members:** `crypto-dollar-falling`, `kalshi-gdp-stock-quarter`, `football-odds-dispersion-named-books`, `gross-profitability-sp100`, `pre-fomc-drift-hourly`, `vwehx-lending-standards`, `futures-dual-ma-trend-financial-slots` and `gold-real-yield-shock-exit`, each by its own spec.
- **Sizes:** as in `eight-sources-past-risk`. A member's size is its target volatility over the volatility of its daily returns so far. The target is 2% a year, and two-thirds of that for company quality, futures and gold. The new member keeps the two-thirds of the one that it replaces, so that only the member changes.
- **Warm-up:** 365 days after a member's first position.
- **The pool:** a budget of 100% of the capital, and no regime gates.
- **The search:** 251 trials. The largest count in this family is the 250 of `fifteen-sources-new-listings`, and this is one more.
- **No other member, target or warm-up is tried.**

## Hindsight

- **The new member was chosen with its record known.** It is the only strategy on futures alone with the verdict "paper trade", and its Sharpe ratio is +0.74 against the old member's +0.70. So the spec sets `chosen_by_results: 2026-12-29`, and the verdict can't be above candidate.
- **Its six contracts were chosen after its parent's result was read**, as its write-up says.
- **The other seven were chosen with their records known too.**
- **I knew one fact about the mix.** `docs/analyses/portfolio-headroom.md` says that no strategy outside the live portfolio has both a Sharpe ratio of 0.7 or more and a weekly correlation under 0.15 with it. So this member's correlation with a close relative of this pool is at least 0.15. I had seen no return of this pool, and no estimate of it.

## The result expected, and what refutes it

The comparison reads `eight-sources-past-risk` on the same data, at the same time and with the same code. It uses monthly returns over the bills, net of costs, from the first full month in which both futures members have a size.

Expected: a gain in the monthly Sharpe ratio of up to 0.10, a smaller loss in 2022, and a verdict of candidate, which is the cap. The futures member has about a tenth of the risk, so a large gain isn't possible, and a gain this small can't be told from zero.

- **The claim is refuted** if the pool's monthly Sharpe ratio over those months is not above that of `eight-sources-past-risk`.
- **The mechanism is refuted** if the new member's monthly return has a correlation with the rest of the pool that is not below the old member's.

The rules don't change after the test, whatever the result.
