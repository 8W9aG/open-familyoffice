# Put-writing on the S&P 500, out only while a week's mean VIX curve is inverted and the sold put itself is losing

Draw `draw-1229023020`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve-week-mean`, and it is the sixth trial of the family `put-write-vix-curve`. This thesis is committed before any test.

## In brief

- **Claim:** A put seller should leave an inverted VIX curve only while the sold put itself is losing.
- **Rule:** Each day, hold `CBOE-PUT`, but hold bills while the five-day mean VIX is at or above the three-month index's and `CBOE-PUT` is lower than five days before.
- **Result:** Sharpe +0.51 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 19% against 37%; candidate.

## The claim

Each day, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month). Leave it for three-month Treasury bills only while two things are true. The mean VIX of the last five trading days is at or above the mean of Cboe's three-month volatility index over the same days, and `CBOE-PUT` itself closed lower than it did five trading days before. This earns a higher net Sharpe ratio than `CBOE-PUT` bought and held and than the unit that it revises.

## What failed in the unit that it revises

`put-write-vix-curve-week-mean` has two conditions for an exit: an inverted week, and a VIX above its value of five days before. Its write-up, and that of its other revision, give these findings:

- **The noise is not gone.** It left 72 times, and 42 of the exits lasted three days or fewer. One cause is the sign of the VIX's change, which flips from day to day.
- **The signal is old.** FRED posts each VIX value on the next morning, so the VIX that the rule reads is two sessions old when its order fills.
- **The direction test can't simply go.** `put-write-vix-curve-band` dropped it. The short exits went, but the rule came back late, and `CBOE-PUT` earned a sum of 27.3% over bills on the 459 extra days out.

So the rule needs a test of direction, and the VIX two sessions ago is a poor one. This revision keeps the curve and changes only that test. It reads the direction from the position's own price, which is one session old at the fill.

## The mechanism

The VIX's change is a proxy for what hurts the seller, which is a fall in the value of the position. The two can differ. The VIX can rise while the index stands still, and the seller then loses little. It can also fall while the index goes on falling, as it often does late in a decline, when much of the fear is already in the price. The seller still loses then, because a put that is deep in the money moves almost one for one with the index. The parent goes back in at that point.

The position's own five-day return answers the question directly, and one session sooner. In an inverted curve, investors pay most for protection now. A seller who is also losing is on the wrong side of a fall that has not stopped. When the position has gained over a week, the fall has paused, and the premium is rich. That is the time to be back in. Those who lose to the rule are the sellers who must stay invested.

The case against it is strong. Stock indices tend to reverse over a few days, and most of all when volatility is high. A rule that sells after a five-day loss then sells before a rebound. A five-day return also flips its sign from day to day, as the VIX's change does, so the exits may be as many and as short as before. The VIX and the index move together, so the two rules may be nearly the same.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It gives the case for an early return: a rich premium predicts higher stock returns over the next quarter. It does not test the slope of the curve.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium that the seller earns. It does not test this rule.

No source states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** This idea comes from the results of five trials, four of them on the same data. I know that the exits of October 2008 and March 2020 carried those results. The write-up of `put-write-vix-curve-band` warns that another change of the lines would fit the same two crashes again. This revision moves no line, but the warning still applies to it. The family's trial count covers the number of trials, and does not cover this. I have computed no return and no count of exits for this rule.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the draw suggests no edge. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: `CBOE-PUT` bought and held.
- Rebalance: daily, on daily bars.
- Condition: hold 100% in `CBOE-PUT` when the mean of FRED's `VIXCLS` over `lookback` trading days is below the mean of FRED's `VXVCLS` over the same days, or when the return of `CBOE-PUT` over `lookback` trading days is zero or more. Hold three-month Treasury bills otherwise.
- Timing: the harness reads both FRED series only from the time that FRED posts them, and `CBOE-PUT` from its close. The order fills at the next close.
- Parameters: `lookback: 5` is the parent's, for both tests. `zero: 0` is the sign test. Neither is tuned, and this draw will try no other value.

## The result expected, and what refutes it

Expected: 50 to 80 exits, and in the market on about 94% of days. I expect a drawdown near the parent's 22.5%. The two rules will agree on most days, so the gap in their Sharpe ratios will probably be inside its standard error. The excess return over the benchmark will probably not pass its check.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The net Sharpe ratio is at or below that of `put-write-vix-curve-week-mean`, which is +0.66.
- The rule's percentile against `CBOE-PUT` held at random times with the same exposure is at or below the parent's 82nd. The new test of direction would then not have improved the timing.
- The rule makes more than the parent's 72 exits.

## The test

`uv run python scripts/backtest.py put-write-vix-curve-own-loss`, on 2026-12-29 UTC. It ran on daily bars from 2007-12-13 to 2026-12-28 (4,789 periods), with costs and the monthly roll cost. It is the sixth trial of the family `put-write-vix-curve`. I ran one spec once, and changed no parameter after the thesis. The five older records now count six trials, and their verdicts stay `candidate`.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The rule failed three of its four tests. Its Sharpe ratio is below that of `CBOE-PUT` held and below the parent's, and its timing is worse than almost all random timing.

The word `candidate` says little here. The deflated Sharpe ratio passes, at 0.968 over 6 trials against the level of 0.95, but it compares the rule with bills. Every check on what the timing adds fails:

- **StepM** does not reject a zero alpha at a family-wise error of 10%. It did for the parent.
- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.005 below that of `CBOE-PUT` held (one-sided p = 0.54).
- **Random times with the same exposure:** the rule is at the 7th percentile (p = 0.93). So it does not qualify for the shared pool.

| 2007 to 2026 | This rule, net | Parent, net | CBOE-PUT held |
| --- | --- | --- | --- |
| Total | +208.9% | +300.8% | +249.3% |
| Return a year | +6.1% | +7.6% | +6.8% |
| Volatility | 10.2% | 10.0% | 13.9% |
| Sharpe ratio | +0.51 | +0.66 | +0.52 |
| Max drawdown | −19.3% | −22.5% | −37.2% |
| Percentile against random times | 7th | 82nd | |
| Exits | 63 | 72 | |
| Exits of three days or fewer | 35 | 42 | |

These figures are net of costs and before UK tax. The parent's record ends two sessions earlier, on 2026-12-24. The rule was in the market on 95.2% of days. Its alpha after the Fama–French five factors and momentum is +0.9% a year (standard error 1.6%), against the parent's +2.4%.

**By span.** These are my own computations from the records' daily returns, over bills, times √252, on the days that both records share. So their level differs from the table above. Each standard error is of the gap between this rule and the parent, from a bootstrap of the paired returns in blocks of 63 days. They chose nothing in the rule.

| Span | Sharpe, this rule | Sharpe, parent | Sharpe, CBOE-PUT | Standard error of the gap to the parent | Drawdown, this rule |
| --- | --- | --- | --- | --- | --- |
| December 2007 to 2009 | +0.45 | +0.47 | +0.01 | 0.43 | −19.3% |
| 2010 to 2014 | +0.67 | +0.77 | +0.76 | 0.11 | −15.1% |
| 2015 to 2019 | +0.39 | +0.64 | +0.56 | 0.15 | −12.7% |
| 2020 to 2026 | +0.46 | +0.63 | +0.47 | 0.18 | −18.1% |
| All | +0.49 | +0.63 | +0.44 | 0.11 | −19.3% |

**Did the thesis hold?**

- **The new test of direction is not better.** The gap to the parent is −0.14, with a standard error of 0.11. So the data do not prove that it is worse. But the rule trails the parent in each of the four spans, and `CBOE-PUT` in the last three.
- **The rule left on the wrong days.** It held bills on 45 days when the parent held `CBOE-PUT`, and on those days `CBOE-PUT` earned a sum of 18.1% over bills. It held `CBOE-PUT` on 75 days when the parent held bills, and those days lost a sum of 8.0%. Both differences went against the thesis. The simple standard errors are large: 65.7% a year on a mean of 101.6% a year for the 45 days, and 47.9% on −26.8% for the 75 days.
- **The noise is a little smaller, not gone.** The rule left 63 times, under the limit of 72, which is the one test that it passed. Of those exits, 35 lasted three days or fewer, which is 56% against the parent's 58%. `CBOE-PUT` rose in 40 of the 63.

**The case against the rule fits the result.** The thesis said that a rule which sells after a five-day loss can sell before a rebound. On all 231 days out, `CBOE-PUT` earned a sum of 18.7% over bills. That is 20.4% a year, with a simple standard error of 45.4%, so it is not proof of a reversal. It is only the sign that a reversal would give.

**March 2020 shows the cost of a fresh price.** Both rules left on 28 February. `CBOE-PUT` rose on two of the next four days, so its five-day return turned positive and this rule went back in on 6 March. It then took the fall of 7.8% on 9 March, before it left again on 11 March. The VIX had not eased, and the parent stayed out until 24 March. In a crash, the price jumps both ways, and a five-day return reads one jump as a recovery. The VIX stayed high through those jumps.

**My forecasts.** I expected 50 to 80 exits, and there were 63. I expected the market on about 94% of days, and it was 95.2%. I expected a drawdown near 22.5%, and it was 19.3%. I expected a gap to the parent inside its standard error, and it was 1.3 standard errors.

**What this says about the family.** The parent's result depends on which test of direction it uses. A test that should measure the same stress, one session sooner, takes away the whole gain over `CBOE-PUT`. So the parent's 82nd percentile looks more like luck than it did, and this family gives no good reason to time the sale of puts.

## What it had to do without

- **A fresh curve.** Only the direction became newer. With FRED's posting time, the curve is still two sessions old at the fill. Cboe publishes both indices during the day, and the spec lists that source under `wanted`.
- **Prices before December 2007.** The three-month index starts then on FRED. So the sample has two large crashes.
- **First releases before June 2011.** FRED's archive has the first vintage of `VXVCLS` on 2011-06-06. The harness estimates when each earlier value became public.
- **A roll cost for each month.** The harness charges one mean roll cost for 2008 to 2026, which is too low in a crisis.

## Literature

Both cited papers have reviews in `docs/literature/`, so this draw opens no literature issue.
