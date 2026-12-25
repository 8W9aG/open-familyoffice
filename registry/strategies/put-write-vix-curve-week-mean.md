# Put-writing on the S&P 500, out only while a week's mean VIX curve is inverted and the VIX rises

Draw `draw-1225015729`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve-easing`, and it is the third trial of the family `put-write-vix-curve`. This thesis is committed before any test.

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
