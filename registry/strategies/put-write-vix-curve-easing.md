# Put-writing on the S&P 500, out only while an inverted VIX curve gets worse

Draw `draw-1224124531`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve`, and it is the second trial of that family. This thesis is committed before any test.

## In brief

- **Claim:** A put seller should leave in an inverted VIX curve only while the stress is still growing.
- **Rule:** Each day, hold `CBOE-PUT`, but hold bills while the VIX is at or above the three-month index and higher than five days before.
- **Result:** Sharpe +0.63 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 28% against 37%; candidate.

## The claim

Each day, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month). Leave it for three-month Treasury bills only while two things are true. The VIX is at or above Cboe's three-month volatility index, and the VIX is higher than it was five trading days before. This earns a higher net Sharpe ratio than `CBOE-PUT` bought and held, and its exits do better than exits at random times.

## What failed in the unit that it revises

`put-write-vix-curve` left `CBOE-PUT` on each day of an inverted curve. Its write-up gives three findings that matter here:

- **The exits missed rebounds.** `CBOE-PUT` rose in 89 of the 134 exits. On the days out it earned 7.6% a year over bills, against 5.9% on the days in. The gap is well within its standard error of 18%.
- **The timing added nothing.** The rule was at the 30th percentile of random times with the same exposure.
- **The curve predicted risk.** `CBOE-PUT` had a volatility of 34% a year on the days out, and 9% on the days in.

So an inverted curve marks a time of stress, and does not say whether the stress is growing or passing. The old rule treated the two the same. This revision separates them with the direction of the VIX.

## The mechanism

An inverted curve has two phases. In the first, fear grows. Stocks fall, the VIX rises, and the seller of an old put loses on both. In the second, fear passes. The VIX falls from its peak while the curve is still inverted, because a high VIX takes weeks to return to normal. The seller of a put then gains from the fall in volatility and from any rebound in stocks. A put that is sold in this phase also earns a rich premium.

The buyers of protection pay for this. After a crash they still pay high prices, and the seller who comes back early earns them. The seller who stays through the first phase carries the loss.

The case against it is also strong. The first phase is short, and the signal is two sessions old when the rule trades. So the rule can leave after most of the fall. In a long bear market the VIX falls for a week and then rises again, so the rule can come back too early. The rule also adds switches, and the old rule's switches cost about 0.25% a year.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium that the seller earns, from 1996 to 2003. It does not test the direction of the VIX.
- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It reports that a wide gap between implied and realised variance comes before higher stock returns, at one quarter. That agrees with a return to the market after the peak. It does not test this rule.

No source states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** This idea comes from the result of the first trial on the same data. I know that its exits missed rebounds, and I know which three exits helped: autumn 2008, August 2011, and February to April 2020. I also know that stocks rebounded fast after March 2020. A rule built to come back sooner is therefore likely to look better on this sample than it will later. The family's trial count covers the number of trials, and does not cover this. I have computed no return of `CBOE-PUT` by the direction of the VIX.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: `CBOE-PUT` bought and held.
- Rebalance: daily, on daily bars.
- Condition: hold 100% in `CBOE-PUT` when FRED's `VIXCLS` is below FRED's `VXVCLS`, or when the change in `VIXCLS` over `lookback` trading days is zero or less. Hold three-month Treasury bills otherwise.
- Timing: the harness reads both series only from the end of the business day after their date, because FRED posts them then (`open_familyoffice/storage/late_posts.py`).
- Parameters: `lookback: 5`, one trading week. `zero: 0` is the sign test. Neither is tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: out of the market on about half of the first trial's days out, so in it on about 95% of days. The drawdown should be between the 23.5% of the first trial and the 37% of `CBOE-PUT` held. With so few days out, the excess return over the benchmark will probably not pass its check.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The rule does no better than `CBOE-PUT` held at random times with the same exposure: a percentile at or below 50.
- `CBOE-PUT` earns more a year over bills on the days out than on the days in.

## The test

`uv run python scripts/backtest.py put-write-vix-curve-easing --family`, on 2026-12-24. It ran on daily bars from 2007-12-07 to 2026-12-23 (4,791 periods), with costs and the monthly roll cost. It is the second trial of the family `put-write-vix-curve`. I changed no parameter after the thesis. The first trial's record now counts two trials, and its verdict stays `candidate`.

## The result

**Verdict: `candidate`.** No refutation came true, but the evidence for the thesis is weak. The deflated Sharpe ratio passes, at 0.996 over 2 trials against the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. Those checks compare the rule with bills. The checks on what the timing adds both fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.020 above that of `CBOE-PUT` held (one-sided p = 0.36). Its mean excess is −0.0020% a day.
- **Random times with the same exposure:** the rule is at the 58th percentile (p = 0.42). So it does not qualify for the shared pool.

| 2007 to 2026 | This rule, net | First trial, net | CBOE-PUT held |
| --- | --- | --- | --- |
| Total | +259.5% | +221.0% | +248.2% |
| Return a year | +6.9% | +6.3% | +6.8% |
| Volatility | 9.6% | 8.7% | 13.9% |
| Sharpe ratio | +0.63 | +0.60 | +0.52 |
| Max drawdown | −27.6% | −23.5% | −37.2% |
| Percentile against random times | 58th | 30th | |

These figures are net of costs and before UK tax. The rule was in the market on 92.5% of days. Its alpha after the Fama–French five factors and momentum is +2.1% a year (standard error 1.5%).

**By span.** These are my own computations from the records' daily returns, over bills, times √252. So their level differs from the table above. Each standard error is of the gap to `CBOE-PUT`, from a bootstrap of the paired returns in blocks of 63 days. They chose nothing in the rule.

| Span | Sharpe, this rule | Sharpe, first trial | Sharpe, CBOE-PUT | Standard error of the gap | Drawdown, this rule |
| --- | --- | --- | --- | --- | --- |
| December 2007 to 2009 | +0.16 | −0.04 | +0.01 | 0.43 | −27.6% |
| 2010 to 2014 | +0.71 | +0.86 | +0.76 | 0.18 | −12.8% |
| 2015 to 2019 | +0.45 | +0.44 | +0.56 | 0.19 | −13.1% |
| 2020 to 2026 | +0.84 | +0.71 | +0.47 | 0.37 | −15.2% |
| All | +0.60 | +0.58 | +0.43 | 0.17 | −27.6% |

**Did the thesis hold?** It passed each of its three tests, and none of the three by a clear margin.

- **The Sharpe ratio is higher.** The gap over the whole sample is one standard error. From 2010 to 2019 the rule was behind `CBOE-PUT`.
- **The timing beat random timing by little.** The 58th percentile is close to the middle.
- **`CBOE-PUT` earned less on the days out.** It earned 1.3% a year over bills on the 359 days out, against 6.5% on the 4,432 days in. The simple standard error of the first figure is 31%, so this says almost nothing.

**One exit carries the result.** `CBOE-PUT` fell 24.9% while the rule was out from 27 February to 23 March 2020. With `CBOE-PUT` held through that exit, the rule's Sharpe ratio over bills is +0.39, below the +0.43 of `CBOE-PUT`. With the exit of 1 to 22 October 2008 also removed, it is +0.26. The thesis says that I knew of both crashes before the test.

**The change did what it was built to do, mostly in 2020.** The new rule is never out when the first trial is in. It holds `CBOE-PUT` on 129 days when the first trial held bills. Those days earned a sum of 12.8% over bills, and 2020 alone gave 11.3%. In 2008 they gave −0.7%, and in 2011 −4.2%. The idea of this revision came from the first trial's missed rebounds, so this gain is partly hindsight.

**The noise is still there.** The rule left 133 times, against 134 for the first trial. `CBOE-PUT` rose in 86 of those exits, and 101 lasted three days or fewer. The direction of the VIX shortened the long exits and did not remove the short ones. That fits a curve that inverts when the VIX has just risen.

**One of my two forecasts was wrong.** I expected the rule to be out on about half of the first trial's days out, and it was out on 74% of them. The drawdown of 27.6% is in the range that I gave.

## What it had to do without

- **The curve on the day of the trade.** With FRED's posting time, the signal is two sessions old. The rule left on 27 February 2020, after the first days of that fall. Cboe publishes both indices during the day, and the spec lists that source under `wanted`.
- **Prices before December 2007.** The three-month index starts then on FRED. So the sample has two large crashes, and the result rests on them.
- **First releases before June 2011.** FRED's archive has the first vintage of `VXVCLS` on 2011-06-06. The harness estimates when each earlier value became public.
- **A roll cost for each month.** The harness charges one mean roll cost for 2008 to 2026, which is too low in a crisis.

## Literature

Both cited papers have reviews in `docs/literature/`, so this draw opens no literature issue. The first trial's draw opened #4095 for Simon and Campasano (2014), on the slope of the VIX futures curve.
