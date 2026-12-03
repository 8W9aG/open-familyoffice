# The euro with the speculators at their extremes, quarterly

Draw `draw-1203205648`: an explore draw for a quarterly strategy in the FX market. Its suggestions put the CFTC's Commitments of Traders (`cftc-cot`) among the signals, and no strategy reads the euro's report (`legacy.6E`) yet. This thesis was written before any test.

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
