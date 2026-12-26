# Crypto while a month of attention is high and the price is up

Draw `draw-1226215046`: a revise draw for a weekly strategy in the crypto market, on `crypto-attention-weekly`. This thesis was written before any test of this unit.

## The claim

Attention to a coin brings new buyers only while its price rises. In a fall, the same jump in attention is news of the loss. So each ISO week, hold each of BTC-USD and ETH-USD while two things are true. The coin's Wikipedia views over 30 days are above their mean over 365 days, and the coin's price is above its price 30 days ago. Otherwise that half of the book is in bills. The book earns a higher Sharpe ratio than 1/N of the two coins.

This is a revision in the family of `bitcoin-attention`. Its parent, `crypto-attention-weekly`, was rejected, and its write-up names two faults:

- **It switched too often.** It compared a week of views with the four weeks before. Costs took most of its Sharpe ratio. This rule uses the slow measure of `bitcoin-attention`, a month of views against a year.
- **It may have bought falls.** Its drawdown was as deep as the coins' own. The write-up gives a possible cause: views jump in a crash as well as in a rally. This rule adds the price condition to test that.

## The mechanism

New buyers come to a coin when they hear about it. A price rise that people read about draws in more of them, and their buying lasts for weeks. The rule tries to hold the coin through that wave. After a fall, readers look up the coin because they fear for what they hold, and some of them sell. The ones who lose to the rule are late buyers, who hold on after the wave has passed.

## The sources

- Liu, Y. and Tsyvinski, A. (2018). Risks and returns of cryptocurrency. NBER working paper w24877. The parent's write-up quotes its attention measure and tables, and #1158 holds its review. It finds that high attention comes before high returns, and that attention also rises after high returns.
  - **Sample end:** 2018-05-31, the last day of its price data.
  - **Published:** 2018, the working paper's year.
- Liu, Tsyvinski and Wu (2022), reviewed in `docs/literature/crypto-risk-factors.md`. Past returns of one to four weeks sort the later returns of larger coins. A month's price change is the nearest match to that here.
- The `wikipedia-pageviews` dataset: daily views from 2015-07-01, each day known a day after it ends.

Neither paper tests this rule. The join of the two conditions is this unit's own.

## What was known before the test

The two conditions aren't blind choices. The family's records show that the slow attention measure did better than the fast one. `crypto-momentum-30d`, a candidate, holds the same two coins on the same price condition, checked monthly. Its Sharpe ratio is +1.04. So a high Sharpe ratio alone would say little about attention. The useful question is whether attention adds to the price condition.

## What the dependency graph says

The build of 2026-12-15 has no usable edge onto BTC-USD or ETH-USD, and it holds no page-view series. Neither coin has a research report. The rule uses no edge.

## The exact rule

- **Tickers:** BTC-USD and ETH-USD, from Coinbase Exchange.
- **Horizon:** weekly, at the start of each ISO week.
- **Signal, for each coin:** `mean(views, month) > mean(views, year) and return(price, month) > $zero`, with `month: 30`, `year: 365` and `zero: 0`.
- **Sizing:** equal shares of the coins that pass, each capped at half of the book (`half: 0.5`). The rest is in bills.
- **Benchmark:** the default, 1/N of the two coins.

The attention windows are those of `bitcoin-attention`, and the price window is the same month. No other value is tried.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the benchmark's, a drawdown well under the parent's 90%, and costs that take less than a third of the Sharpe ratio before costs.

Refuted if any of these is true:

- The net Sharpe ratio is at or below the benchmark's.
- The deflated Sharpe ratio, over the family's 3 trials, is below the harness's level.
- After 2018-05-31, the mean excess over the benchmark isn't above 0.

If the Sharpe ratio is at or below the +1.04 of `crypto-momentum-30d`, attention added nothing visible to the price condition. That comparison is a guide only, because that unit acts monthly and starts earlier.
