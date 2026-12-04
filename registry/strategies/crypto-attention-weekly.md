# Crypto attention, week against the four weeks before

## In brief

- **Claim:** A week of attention to a coin above the four weeks before comes before a high return the next week.
- **Rule:** Each ISO week, hold each of BTC-USD and ETH-USD in half the book while its Wikipedia views over 7 days beat the 28 days before, else bills.
- **Result:** Sharpe +0.21 against 1/N's +1.02 from 2015 to 2026, with a drawdown of 89% against 89%; rejected.

## The claim

When this week's attention to a coin runs above its mean over the four weeks before, the coin's return over the next week tends to be high. So at the start of each ISO week, hold each of BTC-USD and ETH-USD while the mean daily views of its English Wikipedia article over the last 7 days are above their mean over the 28 days before, and bills otherwise. The book earns a higher Sharpe ratio than 1/N of the two coins held throughout.

This is a revision in the family of `bitcoin-attention`, which tested the same source monthly, with a month of views against a year, on bitcoin alone, before the paper's own measure was known. This unit uses the paper's own measure: a week against the four weeks before, read each week, on both coins that the paper tests and the repo trades.

## The mechanism

New buyers come to a coin when they hear about it, and attention leads their buying. A jump in attention this week brings new investors whose demand pushes the price up over the next one or two weeks. Liu and Tsyvinski find that this attention measure also rises after high returns, so part of the effect may be momentum that attention shows earlier. The ones who lose to the rule are holders through the quiet weeks, when no new demand comes, and late buyers who sell after the wave passes.

## The sources

- Liu, Y. and Tsyvinski, A. (2018). Risks and returns of cryptocurrency. NBER working paper w24877, August 2018; published in *The Review of Financial Studies* 34(6), 2689–2727 (2021). Read from the NBER working paper's text. Section 4.2: "we construct the deviation of Google searches for the words 'Bitcoin', 'Ripple', and 'Ethereum' in a given week compared to the average of those in the preceding four weeks". The measure predicts bitcoin's return 1 and 2 weeks ahead (Table 19: 1.84 and 2.30 percent a week for a one-standard-deviation rise), and ether's 1, 3 and 6 weeks ahead (Table 24: 4.36 percent at 1 week). By quintile, bitcoin's top quintile earned 11.20 percent in the next week and the bottom 1.07 percent (Table 20). The sort holds with quintile cut-offs from the first two years only (Table 22). #1158 holds the paper's review.
  - **Sample end:** 2018-05-31, the last day of its price data for each coin ("For Bitcoin, we use data from 01/01/2011 to 05/31/2018").
  - **Published:** August 2018, the working paper's issue date. The registry takes a year, so 2018.
- The `wikipedia-pageviews` dataset (#964): daily views of English Wikipedia's Bitcoin and Ethereum articles, from 2015-07-01, each day known a day after it ends. Page views stand in for Google searches, which the repo doesn't hold.

## The exact rule

- Tickers: BTC-USD and ETH-USD, from Coinbase Exchange. Each gets its `wikipedia` article (`Bitcoin`, `Ethereum`) in this PR, so the `views` operator reads each coin's own article.
- Horizon: weekly, at the start of each ISO week.
- Signal, for each coin: `mean(views, week) > mean(views, five_weeks)`, with `week: 7` and `five_weeks: 35` daily values. Over 35 days the mean is (7 × the last week + 28 × the four weeks before) / 35, so the last week is above the 35-day mean exactly when it is above the four weeks before. That is the paper's deviation above 0.
- Sizing: equal shares of the coins whose signal holds, each capped at half the book (`cap: half`, `half: 0.5`), so a coin out of favour leaves its half in bills and the other coin is never doubled.
- Benchmark: the default, 1/N of BTC-USD and ETH-USD.

The windows are the paper's. The cut at a deviation of 0 is this thesis's choice: the paper's regressions are linear in the deviation and its quintiles are not tradable without a look-ahead, and the middle quintile sits near 0. Nothing was tuned.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the 1/N benchmark's, and a smaller drawdown, because the book is out of a coin in the weeks when attention fades.

Refuted if the net Sharpe ratio is at or below the benchmark's, or if the deflated Sharpe ratio, which counts the family's trials, is below the harness's level. A weekly switch on a noisy signal may trade often, so the costs may take most of the edge; that would refute it too. After the source's sample end (2018-05-31) the mean excess over the benchmark should stay above 0, or the effect was of its sample.

## The result

The test: `scripts/backtest.py crypto-attention-weekly`, on Coinbase's daily BTC-USD and ETH-USD from 2015-08-25 to 2026-12-03 (4,119 periods), with each article's views as known a day after each day, idle cash at the three-month bill rate and UK tax. The family now has 2 trials, so `scripts/backtest.py crypto-attention-weekly --family` also reran `bitcoin-attention`, which stays a candidate (DSR 0.991 over 2 trials).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.412 against the level 0.95, over 2 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over 1/N after costs and tax is −0.001684 a period.

| Metric | Strategy, net | 1/N of BTC-USD and ETH-USD |
| --- | --- | --- |
| A year | +2.0% | +61.0% |
| Sharpe ratio | +0.21 | +1.02 |
| Max drawdown | −89.2% | −88.7% |

The book held a coin 50.3% of the time, with a mean gross exposure of 37%. Costs took 66% of the Sharpe ratio before costs, twice Carver's limit of a third: the signal flips often, because a week of views against four weeks is noisy.

**The thesis was refuted** on each of its tests: the net Sharpe ratio is far below the benchmark's, the DSR is below the level, and the costs take most of the edge. The rule also did not cut the drawdown. A possible cause, not measured here, is that views jump in the weeks of a crash as well as in a rally, so a fall can switch the rule in.

**After the source:** the harness split the test at the sample end, 2018-05-31. Before it (1,011 periods) the rule's Sharpe ratio was +1.54 against the benchmark's +2.04. After it (3,108 periods) it was −0.23 against +0.68. So the rule trailed holding the coins even in the paper's own years, and after them it lost money. The paper's quintile sorts may hold as a forecast and still not pay as a timing rule. This rule acts on the sign of the deviation, not on its top quintile, and it pays a spread on each switch.

The monthly rule of the same family, a month of views against a year, remains a candidate. The slow measure kept the edge that the paper's fast measure lost.

## What it did without

- **Google searches.** The paper reads Google's weekly search volume. Wikipedia page views stand in for it. They are a different crowd: readers who look a coin up, not searchers who may be buying. The paper also finds a Twitter count works for bitcoin; the repo holds neither.
- **The paper's continuous measure.** The paper regresses on the size of the deviation, and sorts into quintiles. This rule acts on its sign only, so a small jump in views counts as much as a large one.
- **Quoted spreads.** BTC-USD's and ETH-USD's spreads come from the cost model, not from the order book (#1175).

## Literature

- Liu and Tsyvinski (2018/2021) already has an open review issue, #1158, so none was opened.
