# Daily 50/200-day trend in six financial futures, in fixed slots

Draw `draw-1224204924`: a revise draw for a daily strategy in the futures market. It revises `futures-dual-ma-trend`, as trial 2 of its family. This thesis was committed before any test.

## In brief

- **Claim:** The 50/200-day trend works in financial futures, not in crops, and beats both bills and random timing.
- **Rule:** Each day, hold each of six financial futures in a fixed one-sixth slot while its 50-day mean is above its 200-day mean, else bills.
- **Result:** Return +6.1% a year against bills' +1.8% from 2001 to 2026, Sharpe +0.74, with a drawdown of 10%; paper trade.

## The claim

The 50/200-day moving-average trend works in futures on financial assets, and not in futures on crops and livestock. Each day, hold long each of six CME Group futures (`ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`) whose 50-day mean price is above its 200-day mean. Each contract has a fixed slot of one sixth of capital, and an empty slot earns bills. This should beat three-month Treasury bills after costs. It should also beat random timing with the same exposure to the same six contracts.

## What failed in the parent, and what this changes

The parent held `6E`, `ZB`, `ZW`, `ZS` and `LE` by the same signal, with inverse-volatility weights reset each day. Its verdict was **rejected**. Its latest record has a Sharpe ratio of +0.12 over bills, a deflated Sharpe ratio of 0.701, and costs of 46% of its Sharpe ratio before costs. This trial changes two things, and keeps the signal as it was.

- **The contracts.** In the parent, wheat, soybeans and cattle earned less in uptrends than out of them (gaps of −2.7, −4.0 and −5.5 basis points a day). The euro and the Treasury bond had small gaps in the right direction (+0.6 and +0.4). This trial keeps those two and replaces the three physical contracts with the S&P 500, the Nasdaq-100, the 10-year note and gold.
- **The sizing.** The parent's weights were divided over the contracts held, so one flip traded the whole book, and each day's new volatility estimate traded it again. Here a flip trades only its own slot. A 10% buffer leaves a slot alone while it drifts.

**This revision carries hindsight.** I dropped the physical contracts after I read the parent's table of contracts. I also know that US stocks and gold rose over the sample, and that `time-series-momentum-futures-slots` earned a Sharpe ratio of +0.66 with a monthly 12-month signal on eight contracts, six of them these. So a positive excess over bills is weak evidence for the trend signal here: a book that always held these contracts would have one too. The test that matters is the timing test below. The family's deflated Sharpe ratio counts two trials, but the related `time-series-momentum` family has had many more on nearly the same contracts.

## The mechanism

- **Why trends could last in financial futures.** News about policy and growth reaches prices slowly when investors rebalance slowly and hedgers trade for reasons other than return. Hurst, Ooi and Pedersen (2017) report profits from trend rules across stocks, bonds, currencies and commodities.
- **Why crops and cattle could differ.** A high crop price draws more planting within a year, and a new harvest ends the shortage. A 200-day mean is about as long as that cycle, so the signal turns up when the shortage is nearly over. Nobody can plant more of a stock index, a Treasury note or a currency because its price rose. Mine output of gold is small against the gold already held. This link from supply to trend is this thesis's own, and no source here tests it.
- **Who loses:** investors who rebalance into falling markets, and hedgers who pay to be rid of a price risk.
- **The case against.** Huang, Li, Wang and Zhou find that most of the profit of time-series momentum comes from assets with high mean returns, and not from predictability (`docs/literature/time-series-momentum-is-it-there.md`). If that is right, this rule earns the mean returns of stocks and gold, less what it misses in cash.

## The sources

- Main source: Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). *A Century of Evidence on Trend-Following Investing*. Journal of Portfolio Management 44(1) (`docs/literature/century-of-trend-following.md`). Its sample ends in **2016** and it was published in **2017**. Its rule is a mix of 1-, 3- and 12-month returns, long and short. This rule is a moving-average crossover, long only.
- Brock, W., Lakonishok, J. and LeBaron, B. (1992), on moving-average rules, and Szakmary, Shen and Sharma (2010), on trend in commodity futures. Neither has been reviewed yet: #1269 and #1268 are open.
- Carver, R. (2023). *Advanced Futures Trading Strategies* (`docs/literature/advanced-futures-trading-strategies.md`), for the trading buffer.
- The parent, `futures-dual-ma-trend`, for the two failures above.

## What the dependency graph says

`docs/tickers/ZB.md` and `docs/tickers/NQ.md` say that the latest build has no usable edge for either. The other four contracts have no report. `registry/graphs/suggested-edges.json` suggests no edge. This thesis uses none.

## The exact rule

- Tickers: `ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, from Yahoo Finance's daily continuous front-month bars. The harness adjusts them by ratio at each roll.
- Horizon: `daily`.
- Parameters: `fast: 50`, `slow: 200`, `slot: 0.1667`, `buffer: 0.10`. The two windows are the parent's. None is tuned.
- Condition: `mean(price, fast) > mean(price, slow)`.
- Sizing: `weights: equal`, `side: long`, `cap: slot`, `buffer: buffer`. The rest of capital earns bills.
- Benchmark: `cash`, as for the parent.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills between +0.4 and +0.7, a maximum drawdown under 20%, exposure of 55% to 70%, and costs under a third of the Sharpe ratio before costs. The deflated Sharpe ratio may still fail.

Refuted if any of these is true:

1. The mean excess over bills after costs and tax is not above zero.
2. The record's `exposure null p-value` is above 0.10. Then random timing with the same exposure does as well, and the profit comes from holding the contracts.
3. Fewer than four of the six contracts earn a higher mean daily return, before costs, when the signal is on than when it is off.
4. Costs take more than a third of the Sharpe ratio before costs.

## The result

The test: `scripts/backtest.py futures-dual-ma-trend-financial-slots --family`, on Yahoo Finance's daily front-month bars, adjusted at each roll, from 2001-06-20 to 2026-12-22 (6,446 periods). The returns are net of costs and before UK tax. The verdict's excess over bills is after UK tax. The harness pays the bill rate on all of the capital, because a future posts no cash.

**Verdict label: paper trade.** The deflated Sharpe ratio is **0.994** against 0.95, over the family's 2 trials. StepM rejects a zero alpha. The excess over bills after costs and tax is positive (one-sided p 0.0004 over 307 months).

| Metric | This unit | Parent, same run | Bills |
| --- | --- | --- | --- |
| Return a year | +6.0% | +2.3% | +1.8% |
| Volatility | 5.9% | 6.4% | 0.1% |
| Sharpe ratio over bills | +0.72 | +0.11 | |
| Maximum drawdown | −9.7% | −17.2% | 0.0% |
| Deflated Sharpe ratio, 2 trials | 0.994 | 0.307 | |
| Mean gross exposure | 63.9% | 56.1% | |
| Turnover a day | 0.57% | 1.22% | |
| Costs, share of the Sharpe ratio before costs | 15% | 46% | |
| Exposure null p-value | 0.104 | 1.000 | |

The parent stays rejected.

**Did the thesis hold? No. It is refuted by its second test, by a small margin.** (The rerun of 2026-12-25 puts this test at its limit. See the last note.)

| Test, set before the run | Result | Passed |
| --- | --- | --- |
| 1. Excess over bills after costs and tax above zero | +0.0139% a period | yes |
| 2. Exposure null p-value at or below 0.10 | 0.104 | **no** |
| 3. At least four contracts earn more with the signal on | five of six | yes |
| 4. Costs at most a third of the Sharpe ratio before costs | 15% | yes |

About one in ten books with the same exposure at random times did at least as well. The paper-trade label says that the book beats bills. It doesn't show that the trend signal is why. The same check keeps the unit out of the shared pool, whose limit is 0.05.

**The signal by contract, before costs.** The figures are mean returns in basis points a day, timed as the harness fills.

| Contract | Days on | Signal on | Signal off | Gap | Welch t |
| --- | --- | --- | --- | --- | --- |
| `ES` | 74% | +4.51 | +2.16 | +2.34 | +0.53 |
| `NQ` | 76% | +6.14 | +3.13 | +3.00 | +0.54 |
| `ZN` | 61% | +0.99 | +0.53 | +0.46 | +0.49 |
| `ZB` | 58% | +0.85 | +1.15 | −0.30 | −0.18 |
| `6E` | 53% | +0.65 | +0.08 | +0.57 | +0.40 |
| `GC` | 70% | +5.13 | +2.30 | +2.83 | +0.89 |

No gap is as large as one standard error. Every contract also rose on average while its signal was off.

**Against holding the same contracts, before costs.** I made this comparison after the test, outside the harness, on the same bars. "Fixed share" always holds each contract at the average size that the rule gave it. That average uses the whole sample, so nobody could have traded it.

| Book | Return a year | Sharpe ratio | Maximum drawdown | Sharpe 2001–2008 | 2009–2016 | 2017–2026 |
| --- | --- | --- | --- | --- | --- | --- |
| The rule | +7.3% | +0.92 | −9.6% | +0.93 | +0.89 | +0.93 |
| Always held, one sixth each | +8.4% | +0.81 | −20.3% | +0.62 | +1.06 | +0.81 |
| Fixed share | +6.5% | +0.81 | −14.6% | +0.52 | +1.11 | +0.85 |

- **Most of the Sharpe ratio comes from the contracts.** Always holding them gives +0.81 of the rule's +0.92. The S&P 500, the Nasdaq-100 and gold give 4.8 of the 5.5 points a year that the rule earns over bills before costs. Huang, Li, Wang and Zhou expect this.
- **The signal's main effect is on losses.** The maximum drawdown is about half of that of the contracts always held.
- **The largest gain over holding is from 2001 to 2008.** From 2009 to 2016 the rule did worse than both other books.

**After the source.** Hurst, Ooi and Pedersen's sample ends in 2016. After it (2,510 periods), the mean excess over bills is +0.020% a period, against +0.014% before. So the profit over bills lasted. The table above shows that holding the contracts also paid in those years.

**The two changes were not tested apart.** Costs fell from 46% to 15% of the Sharpe ratio before costs, as the sizing change intended. But the contracts changed in the same trial, so this result can't say how much each change gave.

## What it did without

- **A fair choice of contracts.** They were chosen after the parent's result, with knowledge that stocks and gold had risen. The deflated Sharpe ratio counts two trials. It doesn't count that choice, or the related `time-series-momentum` family, which has 36 trials on nearly the same contracts.
- **Contract-level data.** Yahoo's front months have a roll day that Yahoo doesn't state. The harness flags 137 bars as suspect. With all of them flattened, the Sharpe ratio is 0.73 and the verdict is the same. Spreads are estimated from each day's range.
- **Normal tails.** The lower tail exponent is 2.86, so the errors that rest on kurtosis may be too small.

The unit stays `prelive`. A person decides whether it goes live.

**Note, 2026-12-24 (#4179): the paper corrects two points of this page.** [The paper](../../papers/futures-dual-ma-trend-financial-slots/README.md) runs this rule and its variants again.

- **The reason to drop soybeans and cattle was mostly a fault in the data.** The gaps of −2.7, −4.0 and −5.5 basis points a day under *What failed in the parent* come from closes that were not adjusted at the rolls. On adjusted closes they are −2.9 for wheat, +0.1 for soybeans and −1.5 for cattle.
- **The run didn't hold the euro on 645 days when the signal was on.** Yahoo gives `6E=F` a volume of 0 from August 2001 to July 2004, so the harness filled nothing (#4191). With those fills made, the Sharpe ratio is higher by 0.02.

The paper also runs each of the two changes alone. The contracts gave about four fifths of the improvement in the Sharpe ratio. With those two runs counted, the deflated Sharpe ratio is 0.981. With the `time-series-momentum` family counted too, it is 0.825, under the level.

**Note, 2026-12-25 (#4191): the harness now makes the euro's missing fills, and the thesis's second test sits at its limit.** The harness read a bar of volume 0 as a day with no trades. Now it reads such a bar of a Yahoo future as one with no known volume. The record is rerun on the same data. The tables above are from the first run.

| Metric | First run | Rerun |
| --- | --- | --- |
| Return a year | +6.0% | +6.1% |
| Sharpe ratio over bills | +0.72 | +0.74 |
| Maximum drawdown | −9.7% | −9.7% |
| Deflated Sharpe ratio, 2 trials | 0.994 | 0.995 |
| Mean gross exposure | 63.9% | 65.5% |
| Exposure null p-value | 0.104 | 0.099 |

- **The verdict label is still paper trade.** The other checks pass or fail as before.
- **The second test no longer refutes the thesis, and it doesn't support it either.** The limit is 0.10. The harness's 1,000 draws give 0.099, and the paper's 10,000 draws give 0.111. So the result depends on the draws. The paper finds no other support for the thesis.

**Note, 2026-12-26 (`draw-1225194653`): the family has a third trial, and the verdict holds.** `futures-dual-ma-trend-calm-downtrends` keeps the parent's five contracts and sells a downtrend only while volatility is up. It is rejected. This record is made again with 3 trials and one more day of data. The deflated Sharpe ratio goes from 0.995 to 0.989, and the verdict label is still paper trade. The exposure null p-value goes from 0.099 to 0.101, back over the limit of 0.10. So the second test is still at its limit, and one day of data moves it across.

## Literature issues opened

None. #1268 and #1269 already ask for the two sources that have no review.
