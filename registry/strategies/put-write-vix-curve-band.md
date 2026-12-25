# Put-writing on the S&P 500, out from an inverted week of the VIX curve until the curve is clearly normal

Draw `draw-1225035359`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve-week-mean`, and it is the fourth trial of the family `put-write-vix-curve`. This thesis is committed before any test.

## The claim

Each day, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month). Leave it for three-month Treasury bills when the five-day mean of the VIX rises above the five-day mean of Cboe's three-month volatility index. Come back only when the first mean is at or below 95% of the second. This earns a higher net Sharpe ratio than `CBOE-PUT` bought and held and than the unit that it revises. Its exits also do better than exits at random times.

## What failed in the unit that it revises

`put-write-vix-curve-week-mean` left 72 times against a limit of 66, and 42 of its exits lasted three days or fewer. Its write-up gives two causes:

- **One line.** The rule leaves and returns at the same level of the curve. A mean that is close to the line crosses it often.
- **The direction of the VIX.** The rule is out only while the VIX is higher than five days before. That sign flips from day to day, so it ends an exit and starts it again.

This revision removes both causes. It uses two lines in place of one, and it drops the test of the direction.

## The mechanism

A seller of puts loses most when a fall goes on for weeks. An inverted curve says that investors pay more for protection now than for protection later, which happens in such a fall. The stress does not end on the first day that the curve is flat. It ends when protection for one month is again clearly cheaper than protection for three.

With two lines, one stress is one exit. The rule pays the spread twice for it, and not at each crossing. Those who lose to the rule are sellers who must stay invested, and who sell the first rebound's puts into the next fall.

The case against it is strong. The first trial of the family was out on every inverted day, and it missed the rebounds. This rule is out for longer after each stress, when the premium for a sold put is rich. If the rebound comes before the curve is normal, the rule misses it. So it can do worse than the unit that it revises.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It gives the case against the rule: a rich premium predicts higher stock returns over the next quarter. It does not test the slope of the curve.
- Gârleanu, N. and Pedersen, L. H. (2009). Dynamic Trading with Predictable Returns and Transaction Costs. Its review is `docs/literature/dynamic-trading-transaction-costs.md`. It supports the use of slow signals when trades cost money. It does not test two lines.

No source states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** This idea comes from the results of three trials on the same data. I know that the exits of October 2008 and March 2020 carried those results, and that about half of the third trial's gain came from a later return. The family's trial count covers the number of trials, and does not cover this. Before this thesis, I compared only the dates of the two series. I computed no return and no count of exits for this rule.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the draw suggests no edge. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-PUT`. Benchmark: `CBOE-PUT` bought and held.
- Rebalance: daily, on daily bars.
- Signal: the mean of FRED's `VIXCLS` over `lookback` values, divided by the mean of FRED's `VXVCLS` over `lookback` values, less `floor`.
- Exit: hold three-month Treasury bills from the day that the signal is above `open`, so that the ratio is above 1.
- Return: hold 100% in `CBOE-PUT` again when the signal is at or below `close`, so that the ratio is at or below 0.95. Return also when none of the last `hold` values had a ratio above 1.
- Timing: the harness reads both series only from the time that FRED posts them.
- Parameters: `lookback: 5` is the parent's. `floor: 0.95`, `open: 0.05` and `close: 0` give the two lines. The upper line is the parent's, and 0.95 is a round number that I did not tune. `hold: 21` is one month of trading days, the life of the option that the index sells. This draw will try no other value.

**A limit of the data, known before the test.** Since May 2022, FRED gives a `VIXCLS` value on 34 United States holidays that have no `VXVCLS` value. The rule counts each series' own values. So near such a holiday the two means can cover days that differ by one or two.

## The result expected, and what refutes it

Expected: about 25 to 35 exits, and in the market on about 90% of days. I expect a drawdown near the parent's 22.5%. With so few exits, the excess return over the benchmark will probably not pass its check.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The net Sharpe ratio is at or below that of `put-write-vix-curve-week-mean`.
- The rule does no better than `CBOE-PUT` held at random times with the same exposure: a percentile at or below 50.
- The rule makes more than 36 exits, which is half of the parent's 72, or at least half of its exits last three days or fewer.
