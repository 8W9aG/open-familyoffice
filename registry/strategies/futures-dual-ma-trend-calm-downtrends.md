# Daily 50/200-day trend in the parent's five futures, sold only in turbulent downtrends

Draw `draw-1225194653`: a revise draw for a daily strategy in the futures market. It revises `futures-dual-ma-trend`, as trial 3 of its family. This thesis was committed before any test.

## The claim

A downtrend is worth leaving only when volatility is also rising. Each day, hold long each of the parent's five CME Group futures (`6E`, `ZB`, `ZW`, `ZS`, `LE`), unless two things are true together. The contract's 50-day mean price is at or below its 200-day mean, and its volatility over 63 days is at or above its volatility over 252 days. Each contract has a fixed slot of one fifth of capital, and an empty slot earns bills. This should beat three-month Treasury bills after costs. The downtrend days that the rule keeps should also earn more than the downtrend days that it leaves out.

## What failed in the family, and what this changes

- **The parent was rejected.** It held the same five contracts only in uptrends, with inverse-volatility weights reset each day. Its record has a Sharpe ratio over bills of +0.11, and costs took 46% of its Sharpe ratio before costs. The crossover did not separate good days from bad: on adjusted closes, wheat and cattle earned less in uptrends than out of them, by 2.9 and 1.5 basis points a day, and soybeans earned about the same (`papers/futures-dual-ma-trend-financial-slots/`).
- **Trial 2 changed the contracts.** `futures-dual-ma-trend-financial-slots` got the verdict paper trade on six financial futures. The paper found that its contracts, chosen after the parent's result, earned most of the return, and that its timing was no better than that of most sets of contracts.

This trial goes the other way. It keeps the parent's five contracts, so no contract is chosen from a result, and it changes the signal that failed. It takes trial 2's fixed slots and 10% buffer, because they cut the costs.

**This revision carries hindsight.** I read the parent's table of contracts and the paper before I wrote this. They say that downtrend days in the physical contracts were not bad on average, which is why this rule keeps some of them. I haven't seen those days split by volatility. The paper also gives the Sharpe ratio of the five contracts always held (+0.27) and of the parent's signal in fixed slots (+0.16). So a small positive excess over bills is likely before the test, and it is weak evidence for the signal.

## The mechanism

- **A calm downtrend is a glut.** Stocks are large, the price is near the cost of production, and supply can absorb a shock. The price has less far to fall, and the next poor harvest or smaller herd raises it. Leaving here sells near the low.
- **A turbulent downtrend is a shortage that ends.** With small stocks, prices move a lot. When the new supply comes, the price falls fast from a high level. For the bond and the euro, a turbulent downtrend is a policy shock that investors take months to act on, as in 2022.
- **Volatility lasts and return doesn't follow it.** Moreira and Muir (2017) find that last month's volatility predicts this month's, and barely predicts the return. So an asset pays less for each unit of risk when its volatility is high, and those are the days to leave.
- **Who loses:** hedgers who sell a glut at the bottom to be rid of the price risk, and trend followers who sell each downtrend alike.
- **The case against.** Gorton, Hayashi and Rouwenhorst (2013) find that *low* stocks predict *higher* futures returns. If small stocks are what makes prices volatile, this rule leaves the days with the higher premium. Moreira and Muir's evidence is on equity factors and currency carry, not on single futures. The link from storage to the two kinds of downtrend is this thesis's own.

## The sources

- Main source: Moreira, A. and Muir, T. (2017). *Volatility-Managed Portfolios*. Journal of Finance 72(4) (`docs/literature/volatility-managed-portfolios.md`). Its sample ends in **2015** and it was published in **2017**. Its rule scales a factor by the inverse of last month's variance. This rule uses volatility only as a second condition for a sale.
- Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2013). *The Fundamentals of Commodity Futures Returns*. Review of Finance 17(1) (`docs/literature/commodity-futures-fundamentals.md`), for stocks and premia.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). *A Century of Evidence on Trend-Following Investing* (`docs/literature/century-of-trend-following.md`), for the trend.
- Carver, R. (2023). *Advanced Futures Trading Strategies* (`docs/literature/advanced-futures-trading-strategies.md`), for the buffer and the limit on costs.

## What the dependency graph says

`docs/tickers/ZB.md` says that the latest build has no usable edge for `ZB`. The other four contracts have no report, and `registry/graphs/suggested-edges.json` names none of the five as a target. This thesis uses no edge.

## The exact rule

- Tickers: `6E`, `ZB`, `ZW`, `ZS`, `LE`, from Yahoo Finance's daily continuous front-month bars. The harness adjusts them by ratio at each roll.
- Horizon: `daily`.
- Parameters: `fast: 50`, `slow: 200`, `vol_short: 63`, `vol_long: 252`, `slot: 0.20`, `buffer: 0.10`. The first three are the parent's windows, 252 days is one year, and the buffer is trial 2's. None is tuned.
- Condition: `mean(price, fast) > mean(price, slow) or volatility(price, vol_short) < volatility(price, vol_long)`.
- Sizing: `weights: equal`, `side: long`, `cap: slot`, `buffer: buffer`. The rest of capital earns bills.
- Benchmark: `cash`, as for the family.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills between +0.2 and +0.4, exposure of 70% to 85%, a maximum drawdown between 15% and 30%, and a deflated Sharpe ratio under 0.95.

Refuted if any of these is true:

1. The mean excess over bills after costs and tax is not above zero.
2. The record's `exposure null p-value` is above 0.10. Then random timing with the same exposure does as well.
3. Fewer than four of the five contracts earn a higher mean daily return, before costs, on calm downtrend days than on turbulent downtrend days.
4. Costs take more than a third of the Sharpe ratio before costs.
