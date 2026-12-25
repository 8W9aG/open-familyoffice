# Buy puts in the year after the yield curve inverts

Draw `draw-1225183759`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** A put on stocks is worth its price only in the year after the yield curve inverts.
- **Rule:** Each quarter, hold `CBOE-PPUT` if the 10-year less three-month spread was below zero in the last 252 days, else `SPY`.
- **Result:** Sharpe +0.48 against SPY's +0.53 from 1993 to 2026, with a drawdown of 57% against 55%; candidate.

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

## The result

The test: `scripts/backtest.py buy-puts-after-curve-inversion`, on Cboe's daily index values, Yahoo Finance's daily `SPY` bars and FRED's `T10Y3M`. It ran from 1993-04-02 to 2026-12-24 (8,491 periods). The run charges the put's roll and each spread. It is one trial, in a family of its own.

**Verdict label: candidate, and the thesis is refuted.** The label comes from the deflated Sharpe ratio, 0.998 against the level 0.95. That tests the return against bills, and any book that holds stocks for 33 years has a good chance to pass it. The checks that matter here fail:

- After costs and tax, the monthly Sharpe ratio over the bills is 0.050 below `SPY`'s (one-sided p 0.96).
- StepM does not reject zero alpha at a 10% family-wise error rate.
- The maximum drawdown of 57.0% is over the cap of 50%.

After costs and before UK tax, on the same days:

| Metric | This rule | `SPY` | `CBOE-PPUT` alone | Fixed 34% `CBOE-PPUT`, 66% `SPY` |
| --- | --- | --- | --- | --- |
| Total | +1,915.8% | +2,628.9% | +1,041.4% | +1,978.1% |
| A year | +9.3% | +10.3% | +7.5% | +9.4% |
| Volatility | 16.9% | 18.6% | 13.6% | 16.4% |
| Sharpe ratio | +0.48 | +0.53 | +0.42 | +0.50 |
| Max drawdown | −57.0% | −55.4% | −42.1% | −50.8% |

The first two columns are the harness's record. The last two are comparisons from the harness's own simulator, with the same costs. No choice was made from them. The fixed mix holds the put for the rule's own average share, reset each quarter. The thesis did not name it, and I added it after the test to separate the timing from the amount of insurance.

Three of the four refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above `SPY`'s | **No**, +0.48 against +0.53 |
| Maximum drawdown smaller than `SPY`'s | **No**, 57.0% against 55.4% |
| Sharpe ratio above `CBOE-PPUT`'s | Yes, +0.48 against +0.42. The gap is not separated from zero |
| `CBOE-PPUT` returned more than `SPY` in the quarters with the put | **No**, a mean of +2.1% a quarter against +3.0% |

**The inversion did not pick the quarters when a put pays.** The rule held the put in 46 of 135 quarters, 34% of the days, and switched 9 times. In those quarters the put cost 0.86 percentage points a quarter against `SPY` (standard error 0.60). In the other 89 it would have cost 0.79 (standard error 0.37). The put beat `SPY` in 6 of the 46 quarters, and in 12 of the 89. So the put was no better a buy after an inversion than at any other time, and the fixed mix did as well. The harness's own null agrees. It shifts the rule's weights in time, and the rule's mean return beats 43% of the shifts (p 0.57).

**One quarter carries the gain.** In the first quarter of 2020, `CBOE-PPUT` lost 4.2% and `SPY` lost 23.9%. Without that quarter, the put cost 1.32 points a quarter after an inversion (standard error 0.39). The curve had inverted in 2019. That inversion can't have known of the pandemic, so I don't count this quarter as support for the mechanism.

Each spell with the put, in total return:

| Spell with the put | Quarters | `CBOE-PPUT` | `SPY` |
| --- | --- | --- | --- |
| October 1998 to December 1999 | 5 | +28.4% | +48.9% |
| July 2000 to March 2002 | 7 | −14.7% | −20.8% |
| April 2006 to September 2008 | 10 | −14.5% | −6.8% |
| April 2019 to March 2021 | 8 | +48.9% | +44.5% |
| January 2023 to December 2026, still open | 16 | +72.5% | +102.8% |

- **2008 was the worst of both.** In the spell to September 2008, stocks fell in steps, so the put paid its premium and lost more than `SPY`. The last inverted day was 2007-08-27, so the year ended before the last quarter of 2008. In that quarter `CBOE-PPUT` gained 2.8%, and the rule, back in `SPY`, lost 19.4%. That is why its drawdown is deeper than `SPY`'s.
- **The last inversion brought no recession that the rule could use.** The curve was below zero on days from October 2022 to October 2025, so the rule has paid for the put in all 16 quarters since.

A circular block bootstrap, with blocks of 21 days and no adjustment for autocorrelation, gives 95% intervals for the gap in the Sharpe ratio. They are −0.11 to +0.08 against `SPY`, −0.07 to +0.16 against `CBOE-PPUT`, and −0.09 to +0.07 against the fixed mix. So 33 years don't separate the four. With five spells, the test has little power, and it can't show that the inversion has no value.

**After the source.** Over the 7,038 periods after the end of 1998, the Sharpe ratio was +0.51 against `SPY`'s +0.55, by the harness's split, which does not subtract the bills. The mean excess was −0.005% a period, so the harness warns that the edge was absent. It was absent before that date too.

**What I expected and what came.** The share of time with the put, the 9 switches, the gains in 2001 and 2020, and the return below `SPY`'s were as expected. I expected a gain in the first three quarters of 2008, and the put lost more than `SPY` in the second and third. I expected a drawdown a little smaller than `SPY`'s, and it was larger.

## What it did without

- **Costs before 2008.** The registry's roll cost comes from quotes of 2008 to 2026. Spreads were wider before, so the result to 2007 is too good for the put. The `wanted` entry would measure them.
- **Live index values for the early years.** Cboe back-tested the values from before the index's launch.
- **More inversions.** `SPY` starts in 1993, so the inversions before 1998 are not in the test.
- **A longer put.** A put with a life of a year, bought once at the inversion, fits the thesis better than twelve one-month puts. It would keep its strike while stocks fall in steps. The registry has no such index, and a test of one would be another trial.

## Literature issues opened

None. #1802 already asks for a review of Estrella and Mishkin (1998), and the other two sources have reviews in `docs/literature/`. No new source was read: this was an unattended run.
