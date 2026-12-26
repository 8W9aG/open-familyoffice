# Crypto while a month of attention is high and the price is up

Draw `draw-1226215046`: a revise draw for a weekly strategy in the crypto market, on `crypto-attention-weekly`. This thesis was written before any test of this unit.

## In brief

- **Claim:** High attention to a coin comes before high returns only while its price is rising.
- **Rule:** Each ISO week, hold each of BTC-USD and ETH-USD in half the book while its 30-day Wikipedia views beat their yearly mean and its 30-day return is above zero, else bills.
- **Result:** Sharpe +1.19 against 1/N's +0.96 from 2016 to 2026, with a drawdown of 38% against 89%; candidate.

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

## The result

The test: `uv run python scripts/backtest.py crypto-attention-uptrend-weekly --family`, from 2016-07-26 to 2026-12-25 (3,805 daily periods). It is one new trial, and the family now has 3. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.995 against the level 0.95, over 3 trials. StepM rejects a zero alpha at a family-wise error of 10%.

| Metric | Strategy, net | Buy and hold | 1/N, reset weekly |
| --- | --- | --- | --- |
| A year | +45.2% | +58.3% | +52.1% |
| Sharpe ratio | +1.19 | +1.02 | +0.96 |
| Max drawdown | −37.8% | −88.2% | −88.7% |

It isn't a paper trade, because the check of excess after costs and tax fails. The monthly Sharpe ratio beats the benchmark's by only 0.011, with a one-sided p of 0.44. The mean excess is −0.099% a period.

The book held a coin 28% of the time, with a mean gross exposure of 20%. It qualifies for the shared pool: against random books of the same exposure, its null p-value is 0.008.

**The two faults of the parent are smaller.**

- **Costs:** they took 13% of the Sharpe ratio before costs, against 71% in the parent's record of 2026-12-16. Turnover a period is 0.010, against 0.041.
- **Drawdown:** 38%, against the parent's 90%.

The rule changes two things at once, so the test can't say how much each one gave.

## Did the thesis hold

**Not in full: one of its three refutations applies.**

- The net Sharpe ratio is above the benchmark's, so the first doesn't apply.
- The deflated Sharpe ratio is above the level, so the second doesn't apply.
- After 2018-05-31, the mean excess over the benchmark is −0.034% a period. The thesis asked for more than 0, so the third applies.

**After the source:** the Sharpe ratio was +1.15 against the benchmark's +0.66, over 3,130 periods. Before it, over 675 periods, it was +1.74 against +2.39. So the rule was better than the coins for its risk in the later years, and it still earned less a period. A book with a mean exposure of 20% gives up most of a rising market, so the third test was hard to pass. It was set before the result, and it stands.

**Did attention add to the price condition?** The records of three units share the days from 2016-07-26 to 2026-12-15. These Sharpe ratios use the harness's formula on those days:

| Unit | All shared days | From 2018-06-01 |
| --- | --- | --- |
| This rule | +1.26 | +1.15 |
| `crypto-momentum-30d`: the price condition alone, monthly | +1.07 | +0.66 |
| `bitcoin-attention`: attention alone, monthly, bitcoin only | +1.01 | +0.59 |

The join did better than each part, which fits the claim that attention matters in a rise. It isn't proof. The other two act monthly, so part of the gap may come from the weekly clock. The gap has no significance test here.

**Hindsight.** The slow window and the price condition were chosen after their own results on these same years were known. The deflated Sharpe ratio counts the family's 3 trials. It doesn't count `crypto-momentum-30d`, or the registry's other crypto trend rules. So 0.995 is too kind.

**The family.** The rerun counts 3 trials for each member, and no verdict changed. `bitcoin-attention` stays a candidate, with a deflated Sharpe ratio of 0.962. `crypto-attention-weekly` stays rejected.

## What it did without

- **Google searches.** The paper reads weekly search volume, and page views stand in for it. The spec's `wanted` list asks for `google-trends`.
- **A weekly price-only control.** It would show what the weekly clock gives by itself. It would be one more trial, so it is left for a later draw.
- **Quoted spreads.** The spreads of both coins come from the cost model, not from an order book (#1175).
- **A long history.** Page views start in July 2015 and the rule needs a year of them, so the test has about ten years and few market cycles.

## Literature

No new issue. #1158 asks for the review of Liu and Tsyvinski, and Liu, Tsyvinski and Wu has its page.
