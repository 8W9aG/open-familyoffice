# Put-writing on the S&P 500, out only while a week's mean VIX curve is inverted and the VIX rises

Draw `draw-1225015729`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve-easing`, and it is the third trial of the family `put-write-vix-curve`. This thesis is committed before any test.

## In brief

- **Claim:** A put seller should ignore a one-day inversion of the VIX curve, and leave only when a week's mean is inverted.
- **Rule:** Each day, hold `CBOE-PUT`, but hold bills while the five-day mean VIX is at or above the three-month index's and the VIX is higher than five days before.
- **Result:** Sharpe +0.66 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 22% against 37%; candidate.

## The claim

Each day, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month). Leave it for three-month Treasury bills only while two things are true. The mean VIX of the last five trading days is at or above the mean of Cboe's three-month volatility index over the same days, and the VIX is higher than it was five trading days before. This earns a higher net Sharpe ratio than `CBOE-PUT` bought and held, and its exits do better than exits at random times.

## What failed in the unit that it revises

`put-write-vix-curve-easing` acts on one day's curve. Its write-up gives these findings:

- **Most exits were noise.** It left 133 times, and 101 of the exits lasted three days or fewer. `CBOE-PUT` rose in 86 of them.
- **The timing added little.** The rule was at the 58th percentile of random times with the same exposure.
- **One exit carried the result.** Without the exit of February and March 2020, its Sharpe ratio was below that of `CBOE-PUT`.

The write-up says why the short exits stayed: a curve inverts when the VIX has just risen. So the test of the VIX's direction is nearly always true on the first day of an inversion, and it cannot remove a one-day scare. This revision changes the other condition. It asks for a curve that is inverted on average over a week.

## The mechanism

The VIX moves more than the three-month index on a day of bad news. A single bad day can therefore invert the curve, and the curve is often normal again two days later. FRED's posting time makes the signal two sessions old. So the old rule sold after the scare and bought back after the rebound.

A week's mean inverts only when the inversion is deep or lasts. That marks a fall which investors expect to continue. The seller of puts then carries a large loss if the fall goes on, and an old put earns no new premium for that risk. The people who lose to the rule are the sellers who stay in, for example because their mandate is to be always invested.

The case against it is strong. A mean is slower than one day's value. In a fast crash, such as March 2020, the rule leaves later and takes more of the loss. The short exits may also have cost little, because the roll and the spread are small.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium that the seller earns. It does not test the slope of the curve.
- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It does not test this rule.

No source states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** This idea comes from the results of two trials on the same data. I know that most exits were short, that `CBOE-PUT` rose in most of them, and that the exits of October 2008 and March 2020 helped. The family's trial count covers the number of trials, and does not cover this. I have computed no return of `CBOE-PUT` by the mean curve.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the suggested edges name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: `CBOE-PUT` bought and held.
- Rebalance: daily, on daily bars.
- Condition: hold 100% in `CBOE-PUT` when the mean of FRED's `VIXCLS` over `lookback` trading days is below the mean of FRED's `VXVCLS` over the same days, or when the change in `VIXCLS` over `lookback` trading days is zero or less. Hold three-month Treasury bills otherwise.
- Timing: the harness reads both series only from the time that FRED posts them.
- Parameters: `lookback: 5`, one trading week, which the parent already uses. `zero: 0` is the sign test. Neither is tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: fewer than half of the parent's 133 exits, and in the market on about 95% of days. The drawdown should be larger than the parent's 27.6%, because the rule leaves later. With so few days out, the excess return over the benchmark will probably not pass its check.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The rule does no better than `CBOE-PUT` held at random times with the same exposure: a percentile at or below 50.
- The rule makes more than 66 exits, or at least half of its exits last three days or fewer. The change would then not have removed the noise.

## The test

`uv run python scripts/backtest.py put-write-vix-curve-week-mean --family`, on 2026-12-25 UTC. It ran on daily bars from 2007-12-13 to 2026-12-24 (4,788 periods), with costs and the monthly roll cost. It is the third trial of the family `put-write-vix-curve`. I changed no parameter after the thesis. The two older records now count three trials, and their verdicts stay `candidate`.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The rule passed two of its three tests, and it failed the third: the noise is smaller, but it is not gone. The deflated Sharpe ratio passes, at 0.997 over 3 trials against the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. Those checks compare the rule with bills. The checks on what the timing adds both fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.027 above that of `CBOE-PUT` held (one-sided p = 0.31). Its mean excess is −0.0003% a day.
- **Random times with the same exposure:** the rule is at the 82nd percentile (p = 0.18). So it does not qualify for the shared pool.

| 2007 to 2026 | This rule, net | Second trial, net | First trial, net | CBOE-PUT held |
| --- | --- | --- | --- | --- |
| Total | +300.8% | +260.4% | +221.8% | +249.0% |
| Return a year | +7.6% | +7.0% | +6.3% | +6.8% |
| Volatility | 10.0% | 9.6% | 8.7% | 13.9% |
| Sharpe ratio | +0.66 | +0.63 | +0.60 | +0.52 |
| Max drawdown | −22.5% | −27.6% | −23.5% | −37.2% |
| Percentile against random times | 82nd | 59th | 31st | |

These figures are net of costs and before UK tax. The older trials start four sessions earlier, because they need less history. The rule was in the market on 94.5% of days. Its alpha after the Fama–French five factors and momentum is +2.4% a year (standard error 1.6%).

**By span.** These are my own computations from the records' daily returns, over bills, times √252, on the days that all three records share. So their level differs from the table above. Each standard error is of the gap between this rule and `CBOE-PUT`, from a bootstrap of the paired returns in blocks of 63 days. They chose nothing in the rule.

| Span | Sharpe, this rule | Sharpe, second trial | Sharpe, CBOE-PUT | Standard error of the gap | Drawdown, this rule |
| --- | --- | --- | --- | --- | --- |
| December 2007 to 2009 | +0.47 | +0.16 | +0.01 | 0.47 | −22.5% |
| 2010 to 2014 | +0.77 | +0.71 | +0.76 | 0.16 | −16.0% |
| 2015 to 2019 | +0.64 | +0.45 | +0.56 | 0.17 | −12.6% |
| 2020 to 2026 | +0.63 | +0.84 | +0.47 | 0.34 | −17.8% |
| All | +0.63 | +0.60 | +0.44 | 0.16 | −22.5% |

**Did the thesis hold?**

- **The Sharpe ratio is higher.** The gap over the whole sample is a little more than one standard error. The rule was level with `CBOE-PUT` or ahead of it in each span, and no span's gap reaches one standard error.
- **The timing beat most random timing.** The 82nd percentile is the best of the family, and it is still not significant.
- **The noise is not gone.** The rule left 72 times, and I set the limit at 66. Of those exits, 42 lasted three days or fewer, which is 58%, against 76% for the second trial. `CBOE-PUT` rose in 43 of the 72. A mean that is close to the line crosses it often, and the direction of the VIX also flips from day to day. So the mean halves the number of exits, but it does not make them long.

**The gain over the second trial is small and not certain.** The gap in the Sharpe ratio is 0.03, with a standard error of 0.08. The new rule held `CBOE-PUT` on 133 days when the second trial held bills, and those days earned a sum of 4.2% over bills. It held bills on 35 days when the second trial held `CBOE-PUT`, and on those days `CBOE-PUT` lost a sum of 5.1%. So about half of the gain comes from coming back later, which the thesis did not claim.

**Two exits still carry the result.** `CBOE-PUT` fell 22.0% from 1 to 22 October 2008 and 21.4% from 28 February to 23 March 2020, while the rule was out. With `CBOE-PUT` held through both, the rule's Sharpe ratio over bills is +0.33, below the +0.44 of `CBOE-PUT`. The thesis says that I knew of both crashes before the test. `CBOE-PUT` lost 7.2% a year over bills on the 261 days out, and earned 6.8% on the 4,527 days in. The simple standard error of the first figure is 41%, so this says almost nothing.

**One of my forecasts was wrong.** I expected a larger drawdown than the second trial's 27.6%, because a mean is slower. It was 22.5%. The slower exit cost one day in February 2020, from the 27th to the 28th. The exit of October 2008 has the same dates in both trials.

## What it had to do without

- **The curve on the day of the trade.** With FRED's posting time, the signal is two sessions old, and the mean adds to that. Cboe publishes both indices during the day, and the spec lists that source under `wanted`.
- **Prices before December 2007.** The three-month index starts then on FRED. So the sample has two large crashes, and the result rests on them.
- **First releases before June 2011.** FRED's archive has the first vintage of `VXVCLS` on 2011-06-06. The harness estimates when each earlier value became public.
- **A roll cost for each month.** The harness charges one mean roll cost for 2008 to 2026, which is too low in a crisis.

## Literature

Both cited papers have reviews in `docs/literature/`, so this draw opens no literature issue.
