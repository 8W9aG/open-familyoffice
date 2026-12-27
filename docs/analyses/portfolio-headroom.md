# Can the registered strategies beat the live portfolio? (2026-12-27)

The maintainer asked for a portfolio of the registered strategies with a higher Sharpe ratio than the live one, `eight-sources-equal-risk` (+1.59, paper trade). This page gives the screen and its result. The result is negative. It also gives the three issues that the result opened: #4437, #4438 and #4439.

## In brief

- **Question:** can a new mix of the 304 strategies that are not rejected beat `eight-sources-equal-risk` out of sample?
- **Answer:** no. Every rule that chose members or weights from past data lost to it in the years after the choice. A greedy search reached a Sharpe ratio of +2.00 in sample and +0.95 after.
- **Why:** no strategy outside the portfolio passes with a Sharpe ratio of at least 0.7 and a weekly correlation below 0.15 with it. Most new strategies repeat sources that the portfolio holds already.
- **Also:** about 0.2 of the portfolio's +1.59 comes from sizes that read each member's whole record.

## Method

The screen reads each strategy's recorded net returns less the bill rate (`backtests/<id>.json`, the `series` and `bills` keys), on `origin/main` of 2026-12-27. It models a shared pool as `portfolio_weights.shared_pool` does. Each member adds its size times its own return. When the members together ask for more than the budget of 1, the model scales each request down pro rata. It runs no backtest, and it charges no cost for the trades between sleeves.

The model gives `eight-sources-equal-risk` a Sharpe ratio of +1.64 and a volatility of 4.0% from 1990, where the record gives +1.59 and 3.8%. So the model reads about 0.05 high.

Each rule below chose its members or sizes from data up to a cutoff. The screen then scored it on the years after the cutoff. The two cutoffs are 2018-12-31 and 2020-12-31.

## Result

| Rule | Chosen to 2018, scored 2019–2026 | Chosen to 2020, scored 2021–2026 |
| --- | --- | --- |
| `eight-sources-equal-risk`, recorded sizes (they read the future) | +1.61 | +1.24 |
| The same eight, sized by the Sharpe ratio to the cutoff over volatility | +1.57 | +1.16 |
| The same eight, at equal risk from volatility to the cutoff | +1.42 | +1.07 |
| Greedy: add or drop one strategy at a time while the Sharpe ratio rises by 0.01 | +1.42 (in sample +1.83) | +0.95 (in sample +2.00) |
| The best strategy in each correlation cluster (average linkage, distance 0.5 or 0.6), top 8 to 24 clusters, at equal risk | +0.74 to +0.91 | +0.27 to +0.83 |

The first row is not a fair baseline. Its sizes read the future, and it chose its Kalshi sleeve (from 2021) and its football sleeve (from 2005) with their results known. The third row is the fair baseline: the same members, sized from the past only. The greedy rule ties it after 2018 and loses after 2020, and the cluster rule loses after both cutoffs. So no rule beat the live portfolio, even with its hindsight removed.

**One strategy at a time.** Added alone at equal risk to the eight, the best strategy raised the model's Sharpe ratio from +1.64 by +0.045 (`crypto-attention-uptrend-weekly`). The next were `btc-halving-cycle` (+0.044), `crypto-range-breakout-channel-sized` (+0.042) and `crypto-vix-calm` (+0.039). Each is a second crypto timing rule.

**Strategies by market.** The registry has 1,265 strategies with a record.

| Market | Strategies | Not rejected |
| --- | --- | --- |
| equities | 334 | 175 |
| betting and other | 139 | 35 |
| futures | 131 | 12 |
| commodities | 115 | 9 |
| bonds | 113 | 7 |
| crypto | 110 | 34 |
| fx | 102 | 2 |
| prediction markets | 96 | 1 |
| sports betting | 83 | 0 |
| options | 42 | 29 |

No strategy outside the portfolio, in any market, has both a Sharpe ratio of 0.7 or more and a weekly correlation under 0.15 with it.

**The sizes.** At equal risk from the volatility known at the cutoff, the same eight members give +1.42 after 2018, where the recorded sizes give +1.61. `eight-sources-past-risk`, which sizes from past volatility, records +1.42 over the full span. So about 0.2 of the recorded +1.59 comes from sizes that read the future.

## Why the new strategies add little

Take members with low correlation, at equal risk. Then the pool's Sharpe ratio is close to the square root of the sum of their squared Sharpe ratios. So a Sharpe ratio of +2.0 needs about seven or eight independent sources at about +0.75 each. A strategy that correlates strongly with a member adds almost nothing. About 40 of the not-rejected strategies are crypto timing rules that hold BTC-USD and ETH-USD or bills. Many of the equities strategies ride the same cycle of stocks or semiconductors. The Kalshi sleeve adds the most to the portfolio, and its market has 1 strategy that passes of 96.

## A portfolio that the screen dropped

Before it found the live portfolio, the screen built `cross-asset-weekly-nine-sources-invvol`: nine sleeves, one for each source, under inverse volatility over 504 returns. The model gave it about +1.17 from 1990, below the live portfolio. It shares five of the live portfolio's eight members, and its weighting moves capital into the sleeves that are active. The harness did not run it, because a dominated trial would only add to the ledger.

## What follows

- Issue #4437: record each strategy's correlation with the live portfolio, and what it adds to the portfolio's Sharpe ratio. Then the verdict page shows what each strategy adds.
- Issue #4438: weight the draw's market by what the live portfolio needs.
- Issue #4439: rank portfolios whose sizes read the future beside a run whose sizes read only the past.
- Issue #4436 asked whether Kalshi paid the 2025 Q3 GDP markets before the BEA's print. It did, under the contract's terms, and the payouts are final. So the record of `kalshi-gdp-stock-quarter`, a member of the live portfolio, doesn't change ([`soundness.md`](../soundness.md#prediction-markets)).
