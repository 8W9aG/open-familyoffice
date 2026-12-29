# Put-writing on the S&P 500, out only while a week's mean VIX curve is inverted and the sold put itself is losing

Draw `draw-1229023020`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve-week-mean`, and it is the sixth trial of the family `put-write-vix-curve`. This thesis is committed before any test.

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
