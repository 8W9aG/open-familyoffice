# Buy puts in the year after the yield curve inverts

Draw `draw-1225183759`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## The claim

Always hold the S&P 500, and pay for a put on it only in the year after the US yield curve inverts. At the start of each quarter, look at the last 252 daily values of the 10-year Treasury yield less the three-month bill yield. If any of them is below zero, hold `CBOE-PPUT`: the S&P 500 with a one-month 95% put bought each month. Otherwise hold `SPY`, with no put. This earns a higher net Sharpe ratio than `SPY` bought and held, with a smaller maximum drawdown. It also earns a higher one than `CBOE-PPUT` bought and held.

## The mechanism

- **Insurance costs too much on average.** Buyers of S&P 500 options pay more than the options turn out to be worth. So a put bought every month loses money over a long time, and a holder needs a reason to buy it.
- **An inverted curve is a slow warning.** The curve inverts when the Federal Reserve has raised short rates until the market expects cuts. Estrella and Mishkin find that the slope of the curve is the best single financial predictor of a US recession more than one or two quarters ahead. Stocks fall most around recessions.
- **The put's price moves with recent volatility, and not with the curve.** When the curve inverts, stocks are often near a high and the VIX is low. If the put's seller prices the next month from recent calm, the put is cheap for a buyer who looks a year ahead.
- **Who is on the other side.** The seller of the put, who earns the premium in most months and pays in the rare crash. In the year after an inversion, that seller is paid too little for the risk.

Against it: a recession is not a crash. A fall that comes in steps of less than 5% a month never reaches the strike, so the put costs its premium and pays nothing. The lag from an inversion to a recession is long and it varies, so one year can end too early. And a curve can stay inverted for years with no recession, while the holder pays each month.

## The sources

- Estrella, A. and Mishkin, F. S. (1998). Predicting U.S. Recessions: Financial Variables as Leading Indicators. *Review of Economics and Statistics* 80(1), 45–61. It is cited as `tlt-curve-inversion` and `vwehx-curve-inversion-exit` cite it, and #1802 asks for its review. Those write-ups say that the pages read do not state the sample end, so the spec gives none, and `published` is the year 1998. The paper predicts recessions, not stock or option returns.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the claim that buyers of S&P 500 volatility pay a premium on average.
- Against it, Welch, I. and Goyal, A. (2008), reviewed in `docs/literature/welch-goyal-equity-premium.md`. In the working paper, 46 of 51 annual regressions on common predictors lose to the historical mean out of sample. The term spread is one of the few that wins in the monthly test from 1964, by 0.011% a month.

None of them tests a put bought after an inversion. That step is this draw's own.

**Hindsight.** I know that the curve inverted in 1998, 2000, 2006 to 2007, 2019 and 2022 to 2024, and how stocks moved after each. I have read the write-ups of these units:

- `vwehx-curve-inversion-exit` uses the same signal on high-yield bonds, and is a "paper trade". It found that the year after the 2007 inversion ended in the third quarter of 2008, before the worst quarter. The same will happen here. I keep the window of 252, because a longer one chosen for that reason would be fitted to 2008.
- `tlt-curve-inversion` uses it on long Treasuries, and is rejected.
- `sell-calls-uptrend-buy-puts-downtrend` holds `CBOE-PPUT` after a year's fall. It found that the put paid in one quarter only, the last of 2008, and that slow falls did not reach the strike.

So no span is fully out of sample. This unit is a family of its own: it trades another asset than the first two, and reads another signal than the third.

## What the dependency graph says

`SPY`, `CBOE-PPUT` and `T10Y3M` have no report in `docs/tickers/`. The draw suggests no edge. The thesis uses none, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-PPUT` and `SPY`. Benchmark: `SPY` bought and held.
- Rebalance: quarterly, on daily bars. The harness reads what was public by then, and fills at the close.
- Signal: `min(series(fred.T10Y3M), window)`, the lowest of the last `window` daily values of the 10-year less three-month spread. When it is below `zero`, all in `CBOE-PPUT`. Otherwise, all in `SPY`. A day at exactly 0.00 is not an inversion.
- Parameters: `window: 252`, about one year, and `zero: 0`. Both are the values of the two earlier units on this signal. `one: 1` tells the two tickers apart in the grammar: a ticker's price over its own price is 1. None is tuned, and this draw will try no other value.
- Costs: the registry's roll cost and spread of `CBOE-PPUT`, and the spread of `SPY`. The roll cost comes from quotes since 2008, so it is too low for the years before.
- Sample: from 1993, when `SPY` starts.

`CBOE-CLL`, which the draw suggests, has a three-month put that fits a quarterly rule better. But it starts in October 2009, so it sees only two inversions.

## The result expected, and what refutes it

Expected: the rule holds the put for 30% to 40% of the time, and switches about ten times. It should gain in 2000 to 2001, in the first three quarters of 2008 and in March 2020. It should lose the premium in 1998 to 1999, 2006 to 2007 and 2023 to 2025. The last quarter of 2008 comes with no put, so the maximum drawdown will be only a little smaller than `SPY`'s. The return should be near or below `SPY`'s.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- The maximum drawdown is not smaller than `SPY`'s.
- The net Sharpe ratio is at or below that of `CBOE-PPUT` bought and held on the same days.
- In the quarters with the put, `CBOE-PPUT` returned no more than `SPY` on average.
