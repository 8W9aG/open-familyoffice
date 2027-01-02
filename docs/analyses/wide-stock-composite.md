# Do five known price effects, on 1,000 stocks, add a source? (2026-12-29)

The registry has 1,312 strategies. Its stock rules hold one share, a few funds, or the S&P 100. None holds a wide set of stocks, long and short. The prices for `shapes-that-predict.md` make that possible, with the stocks that later left the market.

This page fixes the rule before it is run. The same prices were read once before, for the price shapes. Those results don't say anything about these five effects, except that the return of the past week had no use.

## The rule M5

- **Stocks:** the 1,000 with the highest mean dollar volume over the past 60 days, a price of USD 5 or more, and 90 days of history. Each month reads its own past.
- **When:** the last trading day of a week that is the last full week of the month. The trade is at the next open.
- **Five effects**, each from published work, and each a rank from 0 to 1 within the 1,000:
  1. **Residual momentum:** the sum of the daily returns that the market doesn't explain, from 252 to 21 days ago, over their standard deviation. High is good.
  2. **Low own risk:** the standard deviation of those daily residuals over 60 days. Low is good.
  3. **No lottery:** the mean of the five largest daily returns of the past 21 days. Low is good.
  4. **Residual reversal:** the sum of the residuals over the past 21 days. Low is good.
  5. **Same month:** the mean return over the market in the coming calendar month, in the past two to five years that exist. High is good.
- **Score:** the plain mean of the five ranks. An effect without enough history gets 0.5. No weight is learned.
- **Hold:** the 50 highest long and the 50 lowest short, with USD 1,000 in each, on USD 100,000. Keep a stock until it leaves the best 150 on its side.
- **Market hedge:** `SPY` offsets the beta of the book, set at each trade. Betas are from 252 days, and shrunk halfway to 1.
- **Costs:** 5 basis points a side for the spread, USD 0.005 a share with a minimum of USD 1, and each share's own borrow fee on the broker's list. A share that isn't on the list pays the mean fee of the listed ones in the test.
- **Pass:** all three of these, with costs: a monthly Sharpe ratio of +0.4 or more from 2018, a return above 0 by two standard errors from 2018, and a return above 0 from 2023.
- **If it passes:** P19 is P18 with M5, at 0.75% for each source.

## Limits known before the test

- All five effects are published, and some have been weaker since. The years from 2018 are after the publication of each.
- The borrow fees are those of December 2026.
- The spread is a guess. It is checked against the execution reports before any pass is accepted.

## Result: fails

| Version | From 2011 | From 2018 | t | From 2023 | Return a year from 2018 | Before costs from 2018 |
| --- | --- | --- | --- | --- | --- | --- |
| **M5** | **+0.03** | **-0.08** | **-0.3** | **-0.18** | **-1.5%** | +0.07 |
| Residual momentum alone | | +0.38 | 1.1 | | 6.1% | +0.45 |
| Low own risk alone | | +0.14 | 0.4 | | 5.5% | +0.20 |
| No lottery alone | | +0.03 | 0.1 | | 1.3% | +0.11 |
| Residual reversal alone | | -0.15 | -0.4 | | -2.8% | +0.04 |
| Same month alone | | -0.88 | -2.6 | | -9.6% | -0.58 |

- **All three conditions fail,** and no single effect has a t of 2.
- **Costs aren't the reason.** They take 2.7% a year, and there is almost nothing before them.
- **One day shows the risk.** The rule lost 21.5% on 27 January 2021, when small investors drove up the stocks that it had sold short.

P18 at 0.75% stands at +1.77.
