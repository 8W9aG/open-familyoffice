# The euro with the speculators at their extremes, quarterly

Draw `draw-1203205648`: an explore draw for a quarterly strategy in the FX market. Its suggestions put the CFTC's Commitments of Traders (`cftc-cot`) among the signals, and no strategy reads the euro's report (`legacy.6E`) yet. This thesis was written before any test.

## In brief

- **Claim:** The euro continues in the direction of the speculators' net position in euro futures when that position is at an extreme.
- **Rule:** Each quarter, hold EURUSD long or short with the speculators when their net share of open interest is more than one standard deviation from its three-year mean, and bills otherwise.
- **Result:** A return of +3.1% a year against bills' +1.8% from 2003 to 2026, with a Sharpe ratio of +0.23 and a drawdown of 26%; rejected.

## The claim

When the speculators in euro futures hold an unusually large net long position, the euro rises against the dollar over the next quarter. When they hold an unusually large net short position, it falls. So at the start of each quarter, hold EURUSD long when the speculators' net position, as a share of open interest, is more than one standard deviation above its mean over the last three years. Hold it short when that share is more than one standard deviation below. Hold bills otherwise. The book earns more than bills, after costs.

## The mechanism

Large speculators in currency futures are mostly trend-followers and macro funds. Their positions build slowly, over weeks, as they add to a view. An extreme net position marks a view that is held widely and that is still being expressed in the spot market through the flows behind it. So the price continues in the direction of the position. The ones who lose are the commercial hedgers on the other side, who pay for the insurance that they buy, and anyone who trades against the trend too early.

The risk is the opposite reading: an extreme position is a crowded trade, and a crowded trade reverses when it unwinds. The test separates the two readings by its sign.

## The sources

- Tornell and Yuan (2012), "Speculation and hedging in the currency futures markets: Are they informative to the spot exchange rates", *Journal of Futures Markets* 32(2), pp. 122–151, 2012. RePEc's record (https://ideas.repec.org/a/wly/jfutmk/v32y2012i2p122-151.html) gives the journal, volume, issue and pages. Its abstract says that the peaks and troughs of net positions are in general useful predictors of major spot exchange rates. It also says that measures of speculative positions tend to forecast continuations of the price, and that measures of hedging positions tend to forecast reversals. The publisher's page refused the fetch (HTTP 403), and Tornell's page at UCLA did not answer. So the full text was not read, and its sample end is not known here. The spec gives only the year of publication, 2012. An earlier version is UMBC Economics Department Working Paper 09-116 (2009). This thesis rests on the abstract's direction, not on the paper's exact measures or regressions.

## The exact rule

- Ticker: EURUSD, Yahoo Finance's daily close of the euro in dollars.
- Signal series: `cftc-cot` symbol `legacy.6E`, the legacy report of euro FX futures. The signal is the non-commercials' net position (`noncomm_net`) divided by open interest (`open_interest`). Each report is read only from its release.
- Score: the z-score of that share over the last `history: 156` reports, which is about three years. The trailing window removes slow changes in the market's make-up, so the rule needs no level chosen from the whole sample.
- Gate: the pair is held only when the score is above `band: 1` or below `minus_band: -1`, which is an extreme position. These values were chosen before the test, and they were not tuned.
- Sizing: `side: sign`. Hold EURUSD long when the score is above 1, and short when it is below -1. The rest of the time, hold bills.
- Horizon: quarterly. The rule reads the latest report at the start of each quarter.
- The pair earns the euro rate less the dollar rate as carry, and pays its quoted spread and IBKR's FX commission.
- Benchmark: cash (three-month bills), because the book holds bills when there is no extreme position.

## The result expected, and what refutes it

Expected: a small positive excess return over bills. It comes from the quarters after an extreme position, which are perhaps a third of all quarters.

Refuted if the net mean excess over bills is at or below 0, or if the deflated Sharpe ratio is below the harness's level. A clearly negative excess would support the crowded-trade reading instead, and it would suggest the contrarian rule as a new trial in this family. The report is known from 1999 for the euro, and EURUSD's Yahoo series starts in 2003. With a three-year window, the test has about 80 quarters, and only some of them hold the pair. So the sample is small, and the verdict may say that it is too short to judge.

## The result

The harness ran the spec from 2 December 2003 to 2 December 2026, on 5,969 daily bars (`backtests/eurusd-speculator-extremes.json`). This is one trial.

| | The rule, net | Bills |
| --- | --- | --- |
| Return a year | +3.1% | +1.8% |
| Sharpe ratio | +0.19 | n/a |
| Volatility | 8.7% | 0.2% |
| Max drawdown | -27.0% | 0.0% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.82, below the level of 0.95. StepM does not reject a zero alpha. The mean excess over bills after costs is positive but small, 0.0064% a day. The book holds EURUSD 44% of the time. Costs take 12% of its Sharpe ratio before costs, which is within Carver's limit of a third.

**After the source.** The `after the source` check splits at 31 December 2012, because the spec gives only the year of publication. Before the split, the mean excess over bills is 0.015% a day, on 2,345 bars. After the split, it is 0.0009% a day, on 3,624 bars. So almost all of the edge is in the years before the paper's publication. After it, the edge is close to zero.

**Did the thesis hold?** No. The sign of the excess return agrees with the continuation reading, not with the crowded-trade reading. But the excess return is too small to pass the deflated Sharpe ratio, and it almost disappears after 2012. The rule is coarse: the paper finds the effect at the peaks and troughs of positions, which may be weekly. A quarterly rule reads one report in thirteen, and it holds a position for three months after a peak that may already have passed.

## What it did without

- The paper's full text and its sample end. Only the RePEc abstract was read. #1800 reviews the paper.
- The contract itself. The positions are in CME euro futures (6E), but the rule trades spot EURUSD from Yahoo, whose 2008 bars have suspect moves (the harness flags 11 in that year).
- A cross-section. The CFTC dataset here has only one currency future, 6E, so the rule can't compare the speculators' positions across currencies, as the paper does across major currencies.
- A short sample. The legacy report is known from 1999 for the euro. With a three-year window and EURUSD from 2003, the sample has about 90 quarters, and the rule holds the pair in fewer than half of them.

## Datasets that would make it better

- The CFTC's reports for the other CME currency futures (6J, 6B, 6A, 6C, 6S, 6N), from the same free API. These would give a cross-section of seven pairs. They are recorded under `wanted`.

## Literature issues opened

- Tornell and Yuan (2012), #1800.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.15% | +3.15% |
| Sharpe ratio, net | +0.229 | +0.228 |
| Maximum drawdown | -25.6% | -25.6% |
| Costs, of capital | 2.4% | 2.5% |
| Deflated Sharpe ratio | 0.850 | 0.839 |

The verdict does not change.
