# Can the registered strategies beat the live portfolio? (2026-12-27)

The maintainer asked for a portfolio of the registered strategies with a higher Sharpe ratio than the live one, `eight-sources-equal-risk` (+1.59, paper trade). This page gives the screen and its result. The result is negative. It also gives the three issues that the result opened: #4437, #4438 and #4439.

A correction followed later the same day. [*Corrections*](#corrections) lists what changed.

## In brief

- **Question:** can a new mix of the 304 strategies that are not rejected beat `eight-sources-equal-risk` out of sample?
- **Answer:** no. Every rule that chose new members from past data lost to it in the years after the choice. A greedy search reached a Sharpe ratio of +2.11 in sample and +0.91 after. New weights for the same members gave no gain that holds.
- **Why:** no strategy outside the portfolio passes with a Sharpe ratio of at least 0.7 and a weekly correlation below 0.15 with it. Most new strategies repeat sources that the portfolio holds already.
- **Also:** the portfolio's sizes read each member's whole record. In the screen, that hindsight is worth about 0.04 of the Sharpe ratio. The record of the same members with past-only sizes is 0.17 lower.

## Method

The screen reads each strategy's recorded net returns less the bill rate (`backtests/<id>.json`, the `series` and `bills` keys), on `origin/main` of 2026-12-27. It models a shared pool as `portfolio_weights.shared_pool` does. Each member adds its size times its own return. When the members together ask for more than the budget of 1, the model scales each request down pro rata. It runs no backtest, and it charges no cost for the trades between sleeves.

The model gives `eight-sources-equal-risk` a Sharpe ratio of +1.64 and a volatility of 4.0% from 1990, where the record gives +1.59 and 3.8%. So the model reads about 0.05 high.

Each rule below chose its members or sizes from data up to a cutoff. The screen then scored it on the years after the cutoff. Three members overlap (quality stocks, futures and gold), so each takes two-thirds of a full share of the risk, as in the portfolio. The two cutoffs are 2018-12-31 and 2020-12-31.

## Result

| Rule | Chosen to 2018, scored 2019–2026 | Chosen to 2020, scored 2021–2026 |
| --- | --- | --- |
| `eight-sources-equal-risk`, recorded sizes (they read the future) | +1.61 | +1.24 |
| The same eight, sized from volatility to the cutoff | +1.57 | +1.21 |
| The same eight, sized by the Sharpe ratio to the cutoff over volatility | +1.67 | +1.29 |
| Greedy: add or drop one strategy at a time while the Sharpe ratio rises by 0.01 | +1.35 (in sample +1.92) | +0.91 (in sample +2.11) |
| The best strategy in each correlation cluster (average linkage, distance 0.5 or 0.6), top 8 to 24 clusters, at equal risk | +0.74 to +0.91 | +0.27 to +0.83 |

The first row is not a fair baseline, because its sizes read the future. The second row is the fair baseline: the same members, with sizes from the past. One size in it still reads the future. The Kalshi sleeve starts in 2021, so its volatility comes from its whole record. The choice of the eight members also used their known results, in every row but the last two. The greedy rule and the cluster rule lose to the baseline after both cutoffs.

**Sizes by the Sharpe ratio.** The third row beats the first two, but the gain doesn't hold. The Kalshi sleeve had no record at either cutoff, so the screen had to assume its Sharpe ratio, at 0.8. With 0.4 in its place, the gain over the baseline is +0.04 after 2018 and −0.02 after 2020. A second test needs no such assumption. It sets the sizes again each January from the past only, and a sleeve joins one year after its first position. From 1994, sizes by the Sharpe ratio then change the portfolio's Sharpe ratio by −0.01. A bootstrap in blocks of 60 days gives a 95% interval of −0.12 to +0.10.

**One strategy at a time.** The screen added each strategy alone, at equal risk, to the eight over the portfolio's whole span. The best one raised the model's Sharpe ratio from +1.64 by +0.10 (`aapl-megacap-tech-winner-take-all`). The next were `aapl-msft-platform-duopoly-switch` (+0.05), `vgt-mega-cap-core-rotation` (+0.05), `mu-vix-curve-regime` (+0.05) and `crypto-attention-uptrend-weekly` (+0.05). These gains are in sample, and the best one of 296 is high by luck. `aapl-megacap-tech-winner-take-all` was the greedy rule's first pick at both cutoffs. It added +0.13 and +0.12 in sample, and nothing after.

**Strategies by market.** The registry has 1,295 strategies with a record, counted again for this correction. 318 of them are not rejected, and 310 of those are outside the portfolio. A strategy that trades two markets counts in both. The last column counts the strategies outside the portfolio that are not rejected and have a weekly correlation with it below 0.3.

| Market | Strategies | Not rejected | Outside, low correlation |
| --- | --- | --- | --- |
| equities | 471 | 225 | 127 |
| bonds | 154 | 17 | 9 |
| crypto | 143 | 44 | 10 |
| commodities | 135 | 26 | 7 |
| futures | 133 | 12 | 1 |
| prediction markets | 120 | 1 | 0 |
| sports betting | 120 | 1 | 0 |
| fx | 119 | 4 | 0 |
| options | 42 | 29 | 0 |

The one that passes in prediction markets and the one in sports betting are both members of the portfolio already. No strategy outside the portfolio, in any market, has both a Sharpe ratio of 0.7 or more and a weekly correlation under 0.15 with it.

**The sizes.** At the two cutoffs, sizes from the past give +1.57 and +1.21, where the recorded sizes give +1.61 and +1.24. So the hindsight in the sizes is worth about 0.04. The two full records differ by more: +1.59 for `eight-sources-equal-risk` and +1.42 for `eight-sources-past-risk`. That gap of 0.17 also includes the one-year wait before each sleeve has a size, and the cost of the trades that change the sizes.

## Why the new strategies add little

Take members with low correlation, at equal risk. Then the pool's Sharpe ratio is close to the square root of the sum of their squared Sharpe ratios. So a Sharpe ratio of +2.0 needs about seven or eight independent sources at about +0.75 each. A strategy that correlates strongly with a member adds almost nothing. About 40 of the not-rejected strategies are crypto timing rules that hold BTC-USD and ETH-USD or bills. Many of the equities strategies ride the same cycle of stocks or semiconductors. The Kalshi sleeve adds the most to the portfolio, and its market has 1 strategy that passes of 96.

## A portfolio that the screen dropped

Before it found the live portfolio, the screen built `cross-asset-weekly-nine-sources-invvol`: nine sleeves, one for each source, under inverse volatility over 504 returns. The model gave it about +1.17 from 1990, below the live portfolio. It shares five of the live portfolio's eight members, and its weighting moves capital into the sleeves that are active. The harness did not run it, because a dominated trial would only add to the ledger.

## What follows

- Issue #4437, done: each strategy's page shows its correlation with the live portfolio, and what it adds to the portfolio's Sharpe ratio.
- Issue #4438: weight the draw's market by what the live portfolio needs. The need reads the correlation, because the gain in sample is a poor guide to the gain after.
- Issue #4439: rank a portfolio whose sizes read the future by the Sharpe ratio of its past-only revision, with a label.
- Issue #4436 asked whether Kalshi paid the 2025 Q3 GDP markets before the BEA's print. It did, under the contract's terms, and the payouts are final. So the record of `kalshi-gdp-stock-quarter`, a member of the live portfolio, doesn't change ([`soundness.md`](../soundness.md#prediction-markets)).

## Corrections

The first version of this page (PR #4434) had four errors. Its answer doesn't change.

- **The past-only sizes** gave the three members that overlap a full share, where the portfolio gives them two-thirds. So the baseline was too low (+1.42 and +1.07), and the page put the hindsight at about 0.2. The row by the Sharpe ratio had the same error (+1.57 and +1.16).
- **The greedy search and the list of single strategies** scored each strategy from its own first year. That can be before the portfolio starts in 1990. This hid the gain of `aapl-megacap-tech-winner-take-all`. The greedy rule had +1.42 and +0.95.
- **The greedy rule** was said to tie the baseline after 2018. It loses.
- **The table by market** put the 139 strategies with no ticker list of their own in "betting and other". It showed 0 strategies that pass in sports betting, but `football-odds-dispersion-named-books` is a paper trade there. The table now uses each strategy's markets as the draw does.
