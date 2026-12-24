# Sell calls in an uptrend, buy puts in a downtrend

Draw `draw-1224065953`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** After a year's rise it pays to sell calls on stocks, and after a fall to buy puts.
- **Rule:** Each quarter, hold `CBOE-BXMD` when `SPY` rose over 252 days, and `CBOE-PPUT` otherwise.
- **Result:** Sharpe +0.57 against SPY's +0.54 from 1994 to 2026, with a drawdown of 38% against 55%; candidate.

## The claim

At the start of each quarter, look at the change in `SPY`'s price over the last 252 trading days. After a rise, hold `CBOE-BXMD`: the S&P 500 with a one-month 30-delta call sold against it each month. Otherwise hold `CBOE-PPUT`: the S&P 500 with a one-month 95% put bought each month. This earns a higher net Sharpe ratio than `SPY` bought and held, with a smaller maximum drawdown. It also earns a higher one than `CBOE-BXMD` bought and held, so the switch itself adds value.

## The mechanism

The rule is always in stocks. The trend chooses only which side of the options market the holder is on.

- **In an uptrend, sell insurance.** Buyers of index options pay, on average, more than the options turn out to be worth. That is the variance risk premium. The seller of a call collects it, and loses to a buyer only when stocks rise fast. A 30-delta call leaves more of that rise to the seller than an at-the-money call does.
- **In a downtrend, buy insurance.** A covered call keeps nearly all of a fall, for a small premium. If a fall over the past year tends to go on, that is the wrong side to be on. The put bounds each month's loss near 5% plus its premium.
- **Who is on the other side.** Investors who react slowly to bad news make a trend persist, and the put's seller then charges too little for it. In calm rises, investors who want protection or leverage at any price pay the call's seller.

Against it: the put is dearest just when the trend is down, because implied volatility is then high. Long falls that come in steps of less than 5% a month never reach the strike, so the put costs its premium and pays nothing. And a year's change is slow: it still points up in the first months of a crash, and still points down in the first months of a rebound.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2). Its review is `docs/literature/time-series-momentum.md`. It reports that the sign of the past 12 months' excess return predicts the next month's return in 58 futures, nine equity indices among them. Its sample ends in 2009, and it was published in 2012. It holds for a month. This rule holds for a quarter.
- Against it, Huang et al. (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, dispute the evidence for that prediction.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. Its review is `docs/literature/covered-calls-uncovered.md`. It finds that a covered call earns a stock premium and a short-volatility premium, and that its downside beta is above its beta.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium on the S&P 500.

None of them tests this switch. Joining the trend to the side of the option trade is this draw's own step.

**Hindsight.** I know that stocks fell for a long time in 2000 to 2002 and in 2007 to 2009, that a trend rule left stocks in both, and that such rules did poorly around the fast fall and rebound of 2020. So no span is fully out of sample. I haven't read the returns of either Cboe index before this commit. An open draw, `covered-call-when-options-dear` (#4074), times a covered call by the gap between the VIX and realised volatility. It has no result yet, and this rule reads neither series.

## What the dependency graph says

`SPY`, `CBOE-BXMD` and `CBOE-PPUT` have no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 hold none onto them. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`. Read without trading: `SPY`. Benchmark: `SPY` bought and held.
- Rebalance: quarterly, on daily bars. The harness reads the closes to the day before, and fills at the close.
- Signal: `return(ticker(SPY), lookback) > $zero`. When it is true, all in `CBOE-BXMD`. Otherwise, all in `CBOE-PPUT`.
- Parameters: `lookback: 252`, the paper's 12 months. `zero: 0`. `one: 1` tells the two tickers apart in the grammar: a ticker's price over its own price is 1. None is tuned, and this draw will try no other value.
- The signal is the price change without dividends, and not the paper's return over bills. Dividends and bills partly cancel, so I expect the two signs to differ in few quarters.
- Costs: the registry's roll cost and spread of each index. Both come from quotes since 2008, so they are too low for the years before.

## The result expected, and what refutes it

Expected: the rule sells calls for 75% to 80% of the time, and switches fewer than once a year. Its volatility and its drawdown are below `SPY`'s. Its return is near or below `SPY`'s, so the check on the mean excess return over `SPY` may fail even if the thesis holds. The gain should come from 2000 to 2002 and 2008, with a loss to `CBOE-BXMD` in 2009 and 2020.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- The maximum drawdown is not smaller than `SPY`'s.
- The net Sharpe ratio is at or below that of `CBOE-BXMD` bought and held on the same days.
- In the quarters after a fall, `CBOE-PPUT` returned no more than `CBOE-BXMD` on average.

## The result

The test: `scripts/backtest.py sell-calls-uptrend-buy-puts-downtrend`, on Cboe's daily index values and Yahoo Finance's daily `SPY` bars, from 1994-04-05 to 2026-12-23 (8,232 periods). `SPY` starts in 1993, and the signal needs 252 bars. The run charges each index's roll and spread. The verdict's excess check also takes UK tax. It is one trial, in a family of its own.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.999 against the level 0.95, over one trial. That tests the return against bills, and any book that holds stocks for 33 years has a good chance to pass it. The checks against a benchmark fail. After costs and tax, the monthly Sharpe ratio over the bills is 0.025 below `SPY`'s (one-sided p 0.80). StepM does not reject zero alpha at a 10% family-wise error rate.

After costs and before tax, on the same days:

| Metric | This rule | `SPY` | `CBOE-BXMD` alone | `CBOE-PPUT` alone |
| --- | --- | --- | --- | --- |
| Total | +1,873.8% | +2,618.1% | +2,095.9% | +1,035.2% |
| A year | +9.5% | +10.6% | +9.9% | +7.7% |
| Volatility | 15.1% | 18.8% | 15.9% | 13.7% |
| Sharpe ratio | +0.57 | +0.54 | +0.57 | +0.44 |
| Max drawdown | −37.6% | −55.4% | −47.1% | −42.1% |

The first two columns are the harness's record. The last two hold one index throughout, in the harness's own simulator, with the same costs. They are comparisons, and no choice was made from them.

**Did the thesis hold? No.** Two of its four refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above `SPY`'s | Yes, +0.571 against +0.540. The gap is not separated from zero |
| Maximum drawdown smaller than `SPY`'s | Yes, 37.6% against 55.4% |
| Sharpe ratio above `CBOE-BXMD`'s | **No**, +0.571 against +0.574 |
| After a fall, `CBOE-PPUT` returned more than `CBOE-BXMD` | **No**, a mean of +2.2% a quarter against +2.7% |

**The switch adds nothing to the Sharpe ratio.** The gain over `SPY` is the gain of selling a 30-delta call all the time. The gap to `CBOE-BXMD` has a 95% interval of −0.14 to +0.13, and the gap to `SPY` one of −0.11 to +0.14, from a circular block bootstrap with blocks of 21 days and no adjustment for autocorrelation. So 33 years don't separate the three.

**The puts paid in one quarter.** The rule held `CBOE-PPUT` in 29 of 131 quarters, 22% of the days, and switched 17 times. `CBOE-PPUT` beat `CBOE-BXMD` in 12 of the 29. The mean gap was −0.5 percentage points a quarter, with a standard error of 1.1. In the last quarter of 2008, `CBOE-PPUT` gained 2.8% while `CBOE-BXMD` lost 18.8%. Without that quarter, the mean gap is −1.3 points. That one quarter is the main reason for the smaller drawdown.

**Why the puts did not pay elsewhere:**

- **The falls came in steps.** In the quarters that started in April 2008, July 2008 and January 2009, `CBOE-PPUT` lost more than `CBOE-BXMD` each time. The monthly put starts 5% below the market, so the holder bears the first 5% of each month's fall and pays the premium too.
- **The signal was late out.** From 2009-03-10 to the end of 2009, the rule gained 36.8% and `CBOE-BXMD` 67.1%.
- **The signal missed the fast crash.** From 2020-02-20 to 2020-03-23, the trend was up, so the rule was short calls and lost 32.3%, as `CBOE-BXMD` did. `CBOE-PPUT` lost 11.8%.

By span, the Sharpe ratio over the bills, with no adjustment for autocorrelation:

| Span | This rule | `SPY` | `CBOE-BXMD` | `CBOE-PPUT` |
| --- | --- | --- | --- | --- |
| To the end of 2009 | +0.41 | +0.29 | +0.43 | +0.17 |
| 2010 to 2019 | +0.75 | +0.88 | +0.75 | +0.81 |
| From 2020 | +0.48 | +0.60 | +0.48 | +0.61 |

**After the source.** Over the 4,267 periods after the end of 2009, the Sharpe ratio was +0.83 against `SPY`'s +0.91, by the harness's split, which does not subtract the bills. The mean excess was −0.014% a period, so the harness warns that the edge was absent. All of the advantage over `SPY` is in the paper's own sample.

**What I expected and what came.** The time in calls (78%), the few switches, the return below `SPY`'s and the losses of 2009 were as expected. In the 2020 rebound I expected a loss to `CBOE-BXMD`, and the rule gained 55.6% against 51.7%. The price signal and the paper's signal, the return with dividends over bills, had different signs in 4 of the 126 quarters where the record allows the comparison.

## What it did without

- **Costs before 2008.** The registry's roll costs come from quotes of 2008 to 2026. Spreads were wider before, so the results to 2007 are too good for both indices. The `wanted` entry would measure them.
- **Live index values for the early years.** Cboe back-tested the values from before each index's launch.
- **Another put.** A put at the money, or one with a longer life, would bear less of a slow fall. The registry has no such index, and a test of one would be another trial.

## Literature issues opened

None. Each source has a review in `docs/literature/`. No new source was read: this was an unattended run.
