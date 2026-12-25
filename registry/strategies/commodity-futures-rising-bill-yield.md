# Commodity futures while the bill yield rises

Draw `draw-1208193600`: a revise draw for a quarterly strategy in the futures market, on `commodity-futures-restrictive-policy`, which was rejected. This is the second trial in its family. This thesis was written before any test.

## In brief

- **Claim:** Commodity futures earn more than bills while US policy tightens, and the bill yield shows the tightening early.
- **Rule:** Each quarter, hold eight CME commodity futures in equal shares while the three-month bill yield is more than 0.125 points above its value a quarter earlier, else bills.
- **Result:** Sharpe −0.18 against the eight futures' +0.26 from 2000 to 2026, with a drawdown of 31% against 55%; rejected.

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

## The result

The harness ran the spec from October 2000 to December 2026 (`backtests/commodity-futures-rising-bill-yield.json`), with costs taken off, before UK tax. The verdict is **rejected**. The earlier unit ran again on the same data, for the family's trial count.

| | This rule | The earlier unit | The futures bought and held |
| --- | --- | --- | --- |
| Return a year, net | +0.5% | +3.8% | +5.7% |
| Volatility | 7.7% | 8.0% | 17.8% |
| Sharpe ratio | −0.13 | +0.27 | +0.30 |
| Maximum drawdown | −29.6% | −13.4% | −58.3% |

The earlier unit's figures differ from those in its write-up (+0.12 against +0.13). The harness changed after that write-up: it now treats futures as unfunded (#2206) and reads the harder of two benchmarks (#2194). Its verdict is still rejected.

- The deflated Sharpe ratio is 0.075, against the level of 0.95, over 2 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is negative (−0.000224 a day). These checks make the verdict.
- It held the futures 27% of the time. Costs took 61% of its Sharpe ratio before costs.

**Did the thesis hold?** No. Both refutation tests refute it.

- Its net Sharpe ratio is below the benchmark's and below the earlier unit's.
- From the record's daily series, the basket's mean quarterly return was −0.2% in the 28 quarters that the rule held it, and +2.6% in the 77 other quarters. For the earlier unit, the means are +2.3% in 38 quarters and +1.5% in 67. The standard deviation of a quarter is 9.1%, so neither difference is strong evidence.

**Why it failed.** The two rules held the futures together in 22 quarters. The quarters where they differ explain the gap:

- Six quarters only this rule held, with a mean of −5.7%. The worst is the third quarter of 2008, at −25.9%. The bill yield had risen from 1.36% to 1.64% in the quarter before, after a fall of almost two points in the first quarter. The Fed did not tighten then. This is the false signal that the thesis listed as a risk.
- Sixteen quarters only the earlier unit held, with a mean of +3.7%. They include the fourth quarter of 2006 to the third of 2007 (+12.3%, +3.2%, +5.4% and +19.7%), when the Fed had stopped but had not yet cut. A change over one quarter sees a pause as the end of the tightening.
- The earlier signal did not help in 2022. At the start of the first quarter, the bill yield was only 0.01 points above its value a quarter before, so the rule still held bills in that quarter. It entered in the second quarter, one quarter before the earlier unit, and the basket fell 9.6%.

So the lateness that the earlier write-up blamed was not what cost it money in this sample. These splits were found after the test. A rule built on them, such as one that holds through a pause, is a new trial in the family and carries their hindsight.

**After the source.** The source's sample ends in 1997, before the first bar, so the whole test is out of sample. The edge did not hold: the mean excess over the benchmark is negative (−0.025% a day).

## What it did without

- **The policy rate itself.** A bill yield moves on flights to quality as well as on policy, as in 2008. The Fed's target rate would not have given that signal. The earlier unit's `wanted` records the target range.
- **Adjusted futures prices.** Yahoo's continuous series join one contract to the next with no adjustment, so each roll is a price jump that no one could trade (#464). Norgate's back-adjusted series is under `wanted`.
- **A long sample.** The futures start in 2000, so the test has 105 quarters and about four tightening cycles.

## Literature issues

- Conover, Jensen, Johnson and Mercer (2010), #2262.
- Jensen, Johnson and Mercer (2000) has an open issue from the earlier unit, #1957.
