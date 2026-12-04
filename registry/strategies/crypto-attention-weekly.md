# Crypto attention, week against the four weeks before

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
