# The dollar against the quarter's move in US breakeven inflation

Draw `draw-1230195717`: an explore draw for a weekly strategy in the fx market. This thesis was written before any test. This run read no external page (an unattended run, #1528).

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
