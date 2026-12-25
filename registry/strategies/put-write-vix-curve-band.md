# Put-writing on the S&P 500, out from an inverted week of the VIX curve until the curve is clearly normal

Draw `draw-1225035359`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve-week-mean`, and it is the fourth trial of the family `put-write-vix-curve`. This thesis is committed before any test.

## In brief

- **Claim:** A put seller should leave when a week's mean VIX curve inverts, and return only when the curve is clearly normal.
- **Rule:** Each day, hold `CBOE-PUT`, but hold bills from an inverted five-day mean curve until the VIX's mean is at or below 95% of the three-month index's.
- **Result:** Sharpe +0.61 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 17% against 37%; candidate.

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

## The test

`uv run python scripts/backtest.py put-write-vix-curve-band --family`, on 2026-12-25 UTC. It ran on daily bars from 2007-12-24 to 2026-12-24 (4,781 periods), with costs and the monthly roll cost. It is the fourth trial of the family `put-write-vix-curve`. I changed no parameter after the thesis. The three older records now count four trials, and their verdicts stay `candidate`.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The rule removed the short exits, and it did worse than the unit that it revises. Two of the four tests refute it: its Sharpe ratio is below the parent's, and its timing is worse than most random timing. The deflated Sharpe ratio passes, at 0.994 over 4 trials against the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. Those checks compare the rule with bills. The checks on what the timing adds both fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.004 below that of `CBOE-PUT` held (one-sided p = 0.52). Its mean excess is −0.0078% a day.
- **Random times with the same exposure:** the rule is at the 39th percentile (p = 0.61). So it does not qualify for the shared pool.

| 2007 to 2026 | This rule, net | Third trial, net | Second trial, net | First trial, net | CBOE-PUT held |
| --- | --- | --- | --- | --- | --- |
| Total | +214.7% | +300.8% | +260.4% | +221.8% | +246.0% |
| Return a year | +6.2% | +7.6% | +7.0% | +6.3% | +6.8% |
| Volatility | 8.6% | 10.0% | 9.6% | 8.7% | 13.9% |
| Sharpe ratio | +0.61 | +0.66 | +0.63 | +0.60 | +0.52 |
| Max drawdown | −17.2% | −22.5% | −27.6% | −23.5% | −37.2% |
| Percentile against random times | 39th | 82nd | 59th | 31st | |
| Exits | 34 | 72 | 133 | 134 | |
| Exits of three days or fewer | 0 | 42 | 101 | 104 | |

These figures are net of costs and before UK tax. The older trials start 7 to 11 sessions earlier, because they need less history. The rule was in the market on 84.9% of days. Its alpha after the Fama–French five factors and momentum is +2.0% a year (standard error 1.5%).

**By span.** These are my own computations from the records' daily returns, over bills, times √252, on the days that the records share. So their level differs from the table above. Each standard error is of the gap between this rule and the third trial, from a bootstrap of the paired returns in blocks of 63 days. They chose nothing in the rule.

| Span | Sharpe, this rule | Sharpe, third trial | Sharpe, CBOE-PUT | Standard error of the gap | Drawdown, this rule |
| --- | --- | --- | --- | --- | --- |
| December 2007 to 2009 | +0.48 | +0.45 | −0.00 | 0.48 | −15.7% |
| 2010 to 2014 | +0.94 | +0.77 | +0.76 | 0.23 | −9.3% |
| 2015 to 2019 | +0.45 | +0.64 | +0.56 | 0.23 | −12.8% |
| 2020 to 2026 | +0.45 | +0.63 | +0.47 | 0.17 | −17.2% |
| All | +0.58 | +0.63 | +0.43 | 0.13 | −17.2% |

**Did the thesis hold?**

- **The noise is gone.** The rule left 34 times, under the limit of 36, and no exit lasted three days or fewer. The median exit lasted 10.5 days and the longest 77.
- **The Sharpe ratio is above that of `CBOE-PUT`, but not above the parent's.** The gap to the parent is 0.05, well inside its standard error of 0.13. So the data do not show that this rule is worse. They show no gain from it.
- **The timing is worse than most random timing.** `CBOE-PUT` rose in 25 of the 34 exits.

**The late return cost more than the noise.** This rule was out on each of the 261 days that the third trial was out, and on 459 more. Over bills, `CBOE-PUT` lost a sum of 7.4% on the 261 days, and earned a sum of 27.3% on the 459. That is 15.0% a year, with a simple standard error of 12.5%, so it is not a sure sign of a premium. It has the direction that the case against the rule gives: the seller of puts is paid well while a stress passes.

**March 2020 shows it best.** `CBOE-PUT` fell 21.4% from 28 February to 23 March, and the rule was out. `CBOE-PUT` then rose 16.1% from 24 March to 12 May, and the rule was still out. The third trial was out on 5 of those 35 days. After the fall of October 2008, the longer exit cost nothing, because `CBOE-PUT` lost 0.3% from 23 October to 6 January 2009.

**Two exits still carry the result.** With `CBOE-PUT` held through the exits that hold October 2008 and March 2020, the rule's Sharpe ratio over bills is +0.29, below the +0.43 of `CBOE-PUT`. The thesis says that I knew of both crashes before the test.

**My forecasts.** I expected 25 to 35 exits, and there were 34. I expected the market on about 90% of days, and it was 84.9%. I expected a drawdown near 22.5%, and it was 17.2%. The drawdown is smaller mostly because the rule holds less.

**What this says about the family.** Four trials changed how the rule leaves and returns. None beats `CBOE-PUT` after costs and tax at the 10% level, and the sample has two large crashes to learn from. A fifth change of the lines would fit the same two crashes again.

## What it had to do without

- **The curve on the day of the trade.** With FRED's posting time, the signal is two sessions old. Cboe publishes both indices during the day, and the spec lists that source under `wanted`.
- **One calendar for the two indices.** Since May 2022, 34 holidays have a VIX value on FRED and no three-month value. I did not measure the effect on the exits.
- **Prices before December 2007.** The three-month index starts then on FRED. So the result rests on two large crashes.
- **First releases before June 2011.** FRED's archive has the first vintage of `VXVCLS` on 2011-06-06. The harness estimates when each earlier value became public.
- **A roll cost for each month.** The harness charges one mean roll cost for 2008 to 2026, which is too low in a crisis.

## Literature

Both cited papers have reviews in `docs/literature/`, so this draw opens no literature issue.
