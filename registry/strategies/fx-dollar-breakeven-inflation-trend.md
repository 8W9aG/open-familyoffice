# The dollar against the quarter's move in US breakeven inflation

Draw `draw-1230195717`: an explore draw for a weekly strategy in the fx market. This thesis was written before any test. This run read no external page (an unattended run, #1528).

## In brief

- **Claim:** Five currencies rise against the dollar in the weeks after US breakeven inflation rose over a quarter, and fall after it fell.
- **Rule:** Each week, hold the five long after the 10-year breakeven rose by over 0.10 points in 63 values, short after it fell by as much, else bills.
- **Result:** +1.0% a year against bills' +1.8% from 2003 to 2026, with a Sharpe ratio of -0.06 and a drawdown of 22%; rejected.

## The claim

After a quarter in which the 10-year US breakeven inflation rate rose, five currencies rise against the US dollar over the next weeks. After a quarter in which it fell, they fall. The five are the Australian dollar, the euro, the pound, the New Zealand dollar and the Canadian dollar. So a weekly rule that holds them long in the first state and short in the second earns more than three-month bills, after costs and carry.

## The mechanism

The breakeven rate is the yield of a nominal Treasury less that of an inflation-protected one (TIPS). D'Amico, Kim and Wei (2018) split it into expected inflation, an inflation-risk premium and, with a minus sign, a liquidity premium on TIPS. The two parts that matter here give the dollar the same sign:

- **Liquidity.** In a rush for cash, investors sell TIPS and buy nominal Treasuries, so the breakeven falls. The same investors want dollars, and they close positions in risky currencies. When the rush ends, both moves turn round. `docs/literature/tips-from-tips.md` finds that this premium carries about 80% of the variance of the breakeven's changes over 63 values.
- **Expected inflation.** When investors expect more US inflation at a given nominal yield, they expect a lower real return on dollars. So the dollar should be worth less. This part carries about 18% of the variance.

The return needs a slow reaction. Reserve managers, pension funds and hedgers change their currency weights over weeks. The ones who lose are those who keep their old weights and trade after the move. The yen and the franc aren't in the book: they often rise against the dollar in a rush for safety, so the first mechanism gives them no clear sign.

Reasons to expect little:

- **The exchange rate can move on the same day.** Then nothing is left for a weekly rule.
- **The signal can be late.** In March 2020 the breakeven fell and came back within weeks. A rule on a quarter's change is then short after the low.
- **Oil moves both.** Oil lifts the breakeven and the Canadian dollar on the same day. That is a shared cause, not a forecast.
- **Earlier rules on US data were rejected:** `fx-dollar-two-year-yield-trend`, `fx-dollar-credit-spread-wide`, `fx-dollar-funding`, `fx-dollar-money-growth` and `fx-dollar-industrial-production`. No unit trades a currency on the breakeven. This is the first trial of its family.

## The sources

- D'Amico, S., Kim, D. H. and Wei, M. (2018). Tips from TIPS: The Informational Content of Treasury Inflation-Protected Security Prices. *Journal of Financial and Quantitative Analysis* 53(1), 395–436. `docs/literature/tips-from-tips.md` reviews it. Its data end in **March 2013**, and it was published in **February 2018**. It explains what the signal measures. It says nothing about currencies, so the sign for the dollar is this thesis's own inference.
- `docs/tickers/T10YIE.md` (`data_through: 2026-12-23`) describes the series and its release. The rule isn't one of its ideas. That report covers the full history, and this run read parts of it, so the thesis isn't blind to the path of the rate.

## What the dependency graph says

Nothing that supports the rule. The reports on `EURUSD`, `AUDUSD` and `CADUSD` say that the latest build has no usable edge into any of them. The report on `T10YIE` says that it has no usable edge into or out of that series. The rule uses no edge.

## The exact rule

- **Tickers:** AUDUSD, EURUSD, GBPUSD, NZDUSD and CADUSD, on Yahoo Finance's daily bars. Each is a currency priced in US dollars, so one sign serves all five. Each earns or pays its short-rate gap as carry.
- **Horizon:** weekly.
- **Data:** FRED's `T10YIE`, in percent, as known at the bar.
- **Signal:** the rate now less the rate `quarter: 63` daily values before. This is the window that `commodities-breakeven-trend` and `crypto-breakeven-rising` use.
- **Band:** the book goes long when the change is above `open: 0.10` points, and closes at or below `close: 0`. It goes short below −0.10, and closes at or above 0. A side also closes when the last value past 0.10 is `hold: 63` values old. The band keeps the rule from trading on a change of a few hundredths of a point.
- **Sizing:** equal weights, the whole book long or short, and bills when no side is held. `buffer: 0.10` leaves a weight alone while it is within 10% of its target.
- **Benchmark:** bills (`cash`), because the rule can be long or short the dollar.
- **Source split:** 31 March 2013, the end of the paper's data.

No value was searched, and each was set before the test. One trial.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio over bills between 0 and 0.3, with gains in late 2008, in 2009 and from mid-2014 to 2015. The most likely label is rejected.
- **Refuted:** a mean excess over bills at or below 0 after costs. A mean excess at or below 0 after March 2013, or timing no better than random exposure of the same size, also counts against it.

## The test

`uv run python scripts/backtest.py fx-dollar-breakeven-inflation-trend`, on daily prices from 2003-09-18 to 2026-12-29 (6,056 periods). The unit was run once, and the rule did not change after the thesis. Idle cash earned the three-month bill rate, and each held pair earned or paid its carry.

## The result

**Rejected.** The record is `backtests/fx-dollar-breakeven-inflation-trend.json`. Its figures are net of costs and before UK tax. The harness has no tax rule for short positions, so the verdict's excess is before tax too.

| | Strategy, net | Bills |
| --- | --- | --- |
| Total | +26.9% | +52.1% |
| Return a year | +1.0% | +1.8% |
| Volatility | 7.8% | 0.1% |
| Sharpe ratio over bills | -0.06 | |
| Max drawdown | -21.6% | 0.0% |
| Time in market | 81% | |

- **The checks.** The deflated Sharpe ratio is 0.386 over 1 trial, against the level 0.95. StepM doesn't reject a zero alpha. The monthly Sharpe gap over bills has a one-sided p of 0.63, against the level of 10%.
- **Timing.** Random exposure of the same size did as well or better in 63% of draws.
- **Factors.** The alpha after the Fama–French five factors and momentum is 0.0% a year, with a standard error of 1.7%.
- **Costs.** They came to 14.3% of capital over 23 years, about 0.6% a year.
- **After the source.** In the 3,577 periods after 31 March 2013, the mean excess over bills is -0.007% a period, against +0.005% before.

**The thesis is refuted by its own test.** The mean excess over bills is below 0 after costs. It is also below 0 after March 2013, and the timing is no better than random. All three marks that the thesis set count against it.

Of the gains that it named, two came: +9.0% in 2008 and +29.6% in 2009. In 2014 and 2015 the rule made only +0.8% and +2.5%.

## Why it failed

I computed these figures from the recorded returns and the same prices, after the result was known. They explain the result, and they are not a new test. The side of the book was worked out again from `T10YIE`, and it agrees with the recorded exposure on whether a position was held in 98% of periods. So the split by side is approximate.

- **The move is real, but it isn't slow.** Over the same 13 weeks, the change in the breakeven and the mean move of the five currencies have a correlation of 0.57. The change in the breakeven and the currencies' move in the next week have a correlation of 0.03. So the exchange rate moves with the bond market, as the first reason to expect little said. Nothing is left for a weekly rule.
- **One year carries the record.** Without 2009, the mean excess over bills is about -1.7% a year (t = -1.1). The rebound of 2009 was one long rise in both the breakeven and the currencies.
- **Neither side earned.** The mean excess while long is about -0.2% a year, and while short about -0.5%. Neither differs from 0.

This doesn't say which part of the breakeven moves with the dollar. The rule reads the whole rate, and the liquidity premium and expected inflation push it the same way.

A revision with another window or threshold would not address this fault, because the signal holds no forecast to sharpen.

## What the unit had to do without

- **The parts of the breakeven.** The Fed posts the estimates of D'Amico, Kim and Wei, but it rewrites their history (#4164). So the rule can't trade the liquidity premium alone.
- **Prices before late 2003.** Yahoo's pairs start then, or in 2006 for AUDUSD, so one financial crisis and one pandemic are the only rushes for cash in the sample.
- **True release dates before 2014.** The harness estimates when each value of `T10YIE` was known before January 2014 (`docs/tickers/T10YIE.md`).

No dataset is listed under `wanted`. Finer data would not repair a signal that moves at the same time as the price.

## Literature

No new issue. `docs/literature/tips-from-tips.md` already reviews the one source.
