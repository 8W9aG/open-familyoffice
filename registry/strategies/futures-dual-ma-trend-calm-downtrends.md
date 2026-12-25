# Daily 50/200-day trend in the parent's five futures, sold only in turbulent downtrends

Draw `draw-1225194653`: a revise draw for a daily strategy in the futures market. It revises `futures-dual-ma-trend`, as trial 3 of its family. This thesis was committed before any test.

## In brief

- **Claim:** A futures downtrend is worth selling only when volatility is also rising, because a calm downtrend is a glut near its low.
- **Rule:** Each day, hold each of five futures in a fixed one-fifth slot, except in a downtrend with 63-day volatility at or above 252-day volatility, else bills.
- **Result:** Return +3.6% a year against bills' +1.8% from 2001 to 2026, Sharpe +0.23, with a drawdown of 24%; rejected.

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

## The result

The test: `scripts/backtest.py futures-dual-ma-trend-calm-downtrends`, on Yahoo Finance's daily front-month bars, adjusted at each roll, from 2001-08-16 to 2026-12-23 (6,407 periods). The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Only the verdict's excess over bills is after UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is **0.434** against 0.95, over the family's 3 trials. StepM doesn't reject a zero alpha. The monthly Sharpe ratio over bills is above zero after tax, but not reliably (one-sided p 0.153 over 305 months).

| Metric | This unit | Parent | Bills |
| --- | --- | --- | --- |
| Return a year | +3.6% | +2.4% | +1.8% |
| Volatility | 9.1% | 6.4% | 0.1% |
| Sharpe ratio over bills | +0.23 | +0.11 | |
| Maximum drawdown | −23.9% | −17.4% | 0.0% |
| Deflated Sharpe ratio, 3 trials | 0.434 | 0.227 | |
| Mean gross exposure | 81.7% | 58.5% | |
| Turnover a day | 1.28% | 1.29% | |

**Did the thesis hold? No. Three of its four tests refute it.**

| Test, set before the run | Result | Passed |
| --- | --- | --- |
| 1. Mean excess over bills after costs and tax above zero | +0.0074% a period | yes |
| 2. Exposure null p-value at or below 0.10 | 0.993 | **no** |
| 3. At least four contracts earn more in calm downtrends than in turbulent ones | three of five | **no** |
| 4. Costs at most a third of the Sharpe ratio before costs | 38% | **no** |

**The downtrend days, split by volatility, before costs.** The means are in basis points a day, timed as the harness fills. The volatilities are annual.

| Contract | Calm: share of days | Calm: mean | Turbulent: share of days | Turbulent: mean | Gap | Welch t | Volatility, calm and turbulent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `6E` | 23% | −0.25 | 23% | −0.12 | −0.13 | −0.06 | 8% and 11% |
| `ZB` | 24% | +1.48 | 18% | +0.49 | +0.99 | +0.39 | 9% and 11% |
| `ZW` | 43% | +1.11 | 19% | −1.14 | +2.26 | +0.32 | 29% and 33% |
| `ZS` | 32% | +7.71 | 12% | −3.98 | +11.69 | +1.89 | 19% and 25% |
| `LE` | 16% | +2.32 | 17% | +7.92 | −5.60 | −1.27 | 13% and 19% |

- **Volatility predicted volatility, and not the return.** In all five contracts the days left out were more volatile. That agrees with Moreira and Muir. But no gap in the mean return is reliable, and only that of soybeans is above one and a half standard errors.
- **Cattle goes against the mechanism.** Its turbulent downtrends had its best days, at about twice its mean on all days. That fits Gorton, Hayashi and Rouwenhorst's case better: a market with small stocks pays more. One contract can't show that.

**Against holding the same contracts, net of costs.** I made this comparison after the test, outside the record, on the same bars. Each book has a slot of one fifth and the 10% buffer. These Sharpe ratios don't allow for autocorrelation, as the harness's do, so the rule has +0.24 here.

| Book | Return a year | Sharpe ratio | Maximum drawdown | Mean exposure | Costs a year |
| --- | --- | --- | --- | --- | --- |
| This rule | +3.6% | +0.24 | −23.9% | 82% | 2.4% |
| Always held | +3.9% | +0.25 | −29.6% | 100% | 2.3% |
| The parent's signal, in slots | +2.8% | +0.17 | −19.5% | 55% | 1.5% |

- **The gain over the parent is exposure.** The rule holds more than the parent does, and the contracts rose. It is no better than always holding them.
- **The signal costs what it earns.** Before costs, the rule's Sharpe ratio is +0.50 against +0.47 for the contracts always held. After costs, the small lead is gone. A year of costs takes about as much as the rule earns over bills after them.
- **The smaller drawdown comes with less exposure.** The rule's drawdown is 81% of that of the contracts always held, and its exposure is 82% of theirs.

**The exposure null p-value of 0.993 overstates the failure.** The harness compares the rule with a buy and hold that never rebalances, so that book drifts towards the contracts that rose most. The table above uses equal slots, and there the rule and the held book are about level. Both comparisons say that the timing adds nothing.

**After the source.** Moreira and Muir's sample ends in 2015. After it (2,761 periods), the mean excess over bills is +0.005% a period, against +0.012% before. It stayed positive, at less than half its size.

**What the family has shown.** Three trials have changed the sizes, the contracts and the signal. Only the change of contracts raised the Sharpe ratio by much, and those contracts were chosen after the parent's result. In the parent's five contracts, neither the crossover nor the crossover with volatility beat holding them.

## What it did without

- **Inventories.** The mechanism is about stocks of grain and herds of cattle, and the rule reads only prices. The registry has no USDA stocks series, so volatility stood in for tightness.
- **Contract-level data.** Yahoo's front months have a roll day that Yahoo doesn't state. The harness flags many bars as bad ticks, such as soybeans' +22.5% on 2008-09-12. Spreads are estimated from each day's range, and costs decide the comparison with the held book.
- **Normal tails.** The lower tail exponent is 3.26, so the errors that rest on kurtosis may be too small.

The unit stays `prelive`.

## Literature issues opened

None. Each source above has a review in `docs/literature/`.
