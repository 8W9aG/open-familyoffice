# Commodity futures while the bill yield rises

Draw `draw-1208193600`: a revise draw for a quarterly strategy in the futures market, on `commodity-futures-restrictive-policy`, which was rejected. This is the second trial in its family. This thesis was written before any test.

## What failed in the earlier unit

`commodity-futures-restrictive-policy` held eight commodity futures while the monthly effective funds rate was more than 0.125 points above its value twelve months earlier. It had a Sharpe ratio of +0.12 against +0.13 for the eight futures bought and held. Its write-up names the cause that this trial addresses: the signal is late at each turn. It held bills in the first half of 2022, after the Fed's turn was plain to the market, and it held the futures to the end of 2019 and of 2024, after the cuts had started.

## The claim

Commodity futures earn more than bills while US monetary policy tightens, and a signal that reads the tightening early keeps more of that return. At the start of each quarter, hold the same eight CME Group commodity futures in equal shares while the three-month Treasury bill yield (`fred/DTB3`) is more than 0.125 percentage points above its value 63 daily values earlier, about one quarter. Hold bills in other quarters. This should give a higher Sharpe ratio than both the earlier unit and the eight futures bought and held.

## The mechanism

- The premium is the earlier unit's. The Fed tightens when demand for raw materials is high, inventories are low and inflation rises. Commodity prices then rise, and producers who hedge pay a premium to the holder of the futures. The Fed eases when demand falls, and the futures then lose.
- The change is the clock. A three-month bill's yield contains the market's expected policy rate over the next three months. So it can move before the Fed does. The monthly effective rate moves only after the Fed does, and it is published after its month.
- A change over one quarter forgets an old increase after a quarter. A change over twelve months still counts it up to a year later, when the Fed may already cut.
- Who loses: producers who sell futures to hedge when inventories are low, and investors who hold a commodity index through the easing cycles.

There are reasons to expect less:

- A bill yield also moves on bill supply, debt-ceiling dates and flights to quality. Those moves are not policy.
- A faster signal changes state more often, so it can cost more. Costs took 59% of the earlier unit's Sharpe ratio before costs.
- In a slow cycle, such as 2016, a pause between two increases puts the rule in bills.

## Hindsight

The choice of a faster signal comes from the earlier unit's result on the same years. The early-2022 and late-2019 misses were known when this rule was written. So a better result in those quarters is weak evidence, and the family's two trials count in the deflated Sharpe ratio.

## The sources

- Jensen, G. R., Johnson, R. R. and Mercer, J. M. (2000). Efficient use of commodity futures in diversified portfolios. *Journal of Futures Markets* 20(5), 489–506 ([abstract](https://ideas.repec.org/a/wly/jfutmk/v20y2000i5p489-506.html)). Only the abstract was read. Its sample is 1973 to 1997, and it was published in May 2000. It splits the sample with "a simple ex ante measure of monetary stringency". Commodity futures have substantial weight in efficient portfolios in restrictive periods, and "little or no weight" in expansive periods. The abstract doesn't define the measure, so this rule is not a replication. The review is open as #1957.
- Conover, C. M., Jensen, G. R., Johnson, R. R. and Mercer, J. M. (2010). Is now the time to add commodities to your portfolio? *Journal of Investing* ([excerpt](https://www.institutionalinvestor.com/article/2btg758pti5lik66h4c8w/home/is-now-the-time-to-add-commodities-to-your-portfolio)). Only the excerpt was read. It says that a commodity exposure adds to an equity portfolio's return "only during periods when the Federal Reserve is increasing interest rates". It states a sample of 36 years, with no start or end.
- That the bill yield leads the policy rate is this thesis's own argument, from the expectations theory of the term structure. No source read here tests it.

## The exact rule

- Tickers: `CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`, Yahoo Finance's continuous front months, as in the earlier unit.
- Dataset: `fred` / `DTB3`, read as known at each bar.
- Horizon: `quarterly`.
- Parameters: `quarter: 63` (daily values), `step: 0.125` (percentage points, half of a usual policy step, kept from the earlier unit).
- Condition: `difference(series(fred.DTB3), lag(series(fred.DTB3), quarter)) > $step`.
- Sizing: `weights: equal`, `side: long`. One eighth in each future when the condition holds, else bills.
- Benchmark: the default, 1/N of the eight futures bought and held.

This is one trial, with the parameters above set before any test. No other window, threshold or series will be tried in this unit.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the eight futures' and above the earlier unit's, with a maximum drawdown far below the futures' 64%. The sample has about 105 quarters and four tightening cycles, so the deflated Sharpe ratio may stay below 0.95 even if the claim is true.

Refuted if the net Sharpe ratio is not above both the benchmark's and the earlier unit's, or if the basket's mean quarterly return in the quarters that the rule holds it is not above its mean in the other quarters.
