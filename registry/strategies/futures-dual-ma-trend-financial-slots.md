# Daily 50/200-day trend in six financial futures, in fixed slots

Draw `draw-1224204924`: a revise draw for a daily strategy in the futures market. It revises `futures-dual-ma-trend`, as trial 2 of its family. This thesis was committed before any test.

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
