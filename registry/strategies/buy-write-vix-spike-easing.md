# Buy-writing on the S&P 500, out only while a VIX far above its own quarter's mean gets worse

Draw `draw-1225052014`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve-easing`, and it is the fifth trial of the family `put-write-vix-curve`. This thesis is committed before any test.

## In brief

- **Claim:** Leaving option selling only while a high VIX is still rising works before 2007 too, outside the two crashes that carried the parent.
- **Rule:** Each day, hold `CBOE-BXMD`, but hold bills while the VIX is at least 1.25 times its 63-day mean and higher than five days before.
- **Result:** Sharpe +0.55 against CBOE-BXMD's +0.57 from 1990 to 2026, with a drawdown of 42% against 47%; candidate.

## The claim

Each day, hold `CBOE-BXMD` (the S&P 500 with a one-month 30-delta call sold each month). Leave it for three-month Treasury bills only while two things are true. The VIX is at least 1.25 times its own mean of the last 63 trading days, and the VIX is higher than it was five trading days before. This earns a higher net Sharpe ratio than `CBOE-BXMD` bought and held. It does so from 1990 to November 2007 too, a span that no trial of this family has seen.

## What failed in the unit that it revises

`put-write-vix-curve-easing` leaves while the VIX is at or above Cboe's three-month index and is rising. Its write-up and those of its two later revisions name one failure that no change of the lines can repair:

- **Two crashes carry the result.** Without the exits of October 2008 and of February and March 2020, the parent's Sharpe ratio falls below that of `CBOE-PUT` held.
- **The sample can't be made longer.** The three-month index starts on FRED in December 2007, and `CBOE-PUT` starts in January 2007.
- **More trials don't help.** The fourth trial says that a fifth change of the lines "would fit the same two crashes again".

So this revision keeps the parent's idea and changes the sample. It takes a gauge of stress and an option index that both go back to 1990. The added years hold the stress of 1990, 1997, 1998, 2001 and 2002, and the summer of 2007.

## The mechanism

**The gauge.** The VIX returns to its normal level after a shock. So the three-month index sits between the VIX and that level, and the curve inverts when the VIX is far above normal. The VIX's own mean over a quarter is a measure of that level which needs no second index.

**The option.** By put-call parity, a stock held with a call sold on it equals bills with a put sold at the same strike. A 30-delta call is above the market, so `CBOE-BXMD` equals bills with a put sold that is in the money. It earns the same kind of premium as `CBOE-PUT`, and it carries more of the stock market's risk.

**Why it should pay.** While fear grows, stocks fall and options gain value, so the seller loses on both. Once the VIX falls, the seller earns a rich premium and any rebound. The buyers of protection pay for that. The sellers who must stay invested carry the loss of the first phase.

The case against it is strong. The first phase is short, and the signal is two sessions old when the rule trades. The bear market of 2000 to 2002 was slow, and the VIX rose with little warning and fell again many times. The rule can then sell after each fall and buy after each rebound. With more stock risk in the index, a missed rebound costs more than it did for the parent.

## The sources

- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It reports that a wide gap between implied and realised variance comes before higher stock returns. That supports a return to the market after the peak. It does not test this rule.
- Moreira, A. and Muir, T. (2017). Volatility-Managed Portfolios. Its review is `docs/literature/volatility-managed-portfolios.md`. It reports that recent volatility predicts the next month's volatility and barely predicts the return, so less risk after a rise in volatility raises the Sharpe ratio. It tests no options and no VIX.

No source states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** The rule's form comes from trials on the data after December 2007, so a good result there is no new evidence. The span before it is new to this family. It is not new to me: I know that stocks fell in 1990, 1998, and 2000 to 2002, and when. Other units of this registry have tested `CBOE-BXMD` on it with other signals. I have computed no return of any ticker for this rule.

## How the level of 1.25 was set

I chose it from the two volatility series only, before the claim, with no price of any ticker. From December 2007 to December 2026 the curve was inverted on 10.2% of days. The VIX was at or above 1.268 times its 63-day mean on the same share of days, and 69% of those days had an inverted curve. I rounded 1.268 to 1.25. I also looked at means of 21, 126 and 252 days, whose matching levels were 1.18, 1.32 and 1.39. I took 63 days because it is the three months of the index that it replaces, and because it agreed with the inverted curve most often, by a small margin. I looked at levels of 1.15, 1.2 and 1.3 with 63 days too, only for the share of days and the number of exits.

## What the dependency graph says

`CBOE-BXMD` has no report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` holds no edge. So the thesis uses no edge.

## The exact rule

- Ticker: `CBOE-BXMD`. Benchmark: `CBOE-BXMD` bought and held.
- Rebalance: daily, on daily bars.
- Condition: hold 100% in `CBOE-BXMD` when FRED's `VIXCLS` divided by its mean over `quarter` trading days is below `level`, or when the change in `VIXCLS` over `lookback` trading days is zero or less. Hold three-month Treasury bills otherwise.
- Timing: the harness reads the series only from the time that FRED posts it, and estimates that time for years before FRED's archive.
- Parameters: `quarter: 63` and `level: 1.25`, as set above. `lookback: 5` and `zero: 0` are the parent's. This draw will try no other value.

## The result expected, and what refutes it

Expected: out on about 5% of days before December 2007 and 9% after it, with 200 to 230 exits in all. Most exits will be short, as the parent's were. I expect a smaller drawdown than the benchmark's and a small gain in the Sharpe ratio. With so few days out, the excess return over the benchmark will probably not pass its check.

The span from 1990 to 30 November 2007 is the main test. I will compute it from the record's daily returns. Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-BXMD` held, over the whole sample.
- The same is true from 1990 to 30 November 2007.
- `CBOE-BXMD` earns more a year over bills on the days out than on the days in, from 1990 to 30 November 2007.
- The rule does no better than `CBOE-BXMD` held at random times with the same exposure over the whole sample: a percentile at or below 50.

## The test

`uv run python scripts/backtest.py buy-write-vix-spike-easing --family`, on 2026-12-25 UTC. It ran on daily bars from 1990-04-04 to 2026-12-24 (9,244 periods), with costs and the monthly roll cost. It is the fifth trial of the family `put-write-vix-curve`. I changed no parameter after the thesis. The four older records now count five trials, and their verdicts stay `candidate`.

## The result

**Verdict: `candidate`, and the thesis is refuted.** All four of its tests refute it, although the first two do so by gaps much smaller than their errors. The deflated Sharpe ratio passes, at 0.999 over 5 trials against the level of 0.95. That check compares the rule with bills, and stocks beat bills over 36 years. The checks on what the rule adds all fail:

- **StepM:** it does not reject a zero alpha at a family-wise error of 10%. For each older trial it did.
- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills is 0.026 below that of `CBOE-BXMD` held (one-sided p = 0.78). Its mean excess is −0.0069% a day.
- **Random times with the same exposure:** the rule's mean return is at the 12th percentile (p = 0.88). So it does not qualify for the shared pool.

| 1990 to 2026 | This rule, net | CBOE-BXMD held |
| --- | --- | --- |
| Total | +2,250% | +3,224% |
| Return a year | +9.0% | +10.0% |
| Volatility | 12.7% | 15.4% |
| Sharpe ratio | +0.55 | +0.57 |
| Max drawdown | −41.7% | −47.1% |

These figures are net of costs and before UK tax. The rule was in the market on 92.9% of days. Its alpha after the Fama–French five factors and momentum is +1.3% a year (standard error 1.3%). The older trials hold another index over a shorter span, so their figures do not compare with these.

**By span.** These are my own computations from the record's daily returns, over bills, times √252. The record's ratio also corrects for autocorrelation, so its level differs. Each standard error is of the gap, from a bootstrap of the paired returns in blocks of 63 days. They chose nothing in the rule.

| Span | Sharpe, this rule | Sharpe, CBOE-BXMD | Standard error of the gap | CBOE-BXMD over bills, days out | The same, days in | Exits |
| --- | --- | --- | --- | --- | --- | --- |
| April 1990 to November 2007 (the main test) | +0.590 | +0.599 | 0.08 | +11.6% a year | +7.9% a year | 87 |
| Of it, 1990 to 1994 | +0.57 | +0.64 | 0.16 | +20.8% | +5.8% | 27 |
| Of it, 1995 to 1999 | +1.40 | +1.39 | 0.15 | +30.8% | +17.9% | 18 |
| Of it, 2000 to November 2007 | +0.17 | +0.16 | 0.12 | −2.5% | +2.7% | 42 |
| December 2007 to 2026 | +0.468 | +0.467 | 0.15 | +18.0% | +7.0% | 139 |
| All | +0.525 | +0.519 | 0.09 | +15.7% | +7.4% | 226 |

**Did the thesis hold?**

- **The whole sample: no.** The record's Sharpe ratio is 0.02 below the benchmark's. Without the correction for autocorrelation it is 0.006 above it. So the honest reading is that the two are equal.
- **The new span: no.** From 1990 to November 2007 the rule is 0.009 below the index held, against a standard error of 0.08. The data show no gain, and they do not show a loss. The drawdown of that span was 39.2%, against 39.7%, so the rule gave almost no shelter from the bear market of 2000 to 2002.
- **The days out: no.** `CBOE-BXMD` earned more over bills on the days out than on the days in, before December 2007 and after it. The simple standard error of the 11.6% is 24%, so this is weak evidence of a premium. It is no evidence of a loss that a seller can avoid.
- **The timing: no.** The rule earned less than most random timing with the same exposure.

**What the rule does do is cut risk.** `CBOE-BXMD` had a volatility of 32% a year on the days out, against 13% on the days in. That is why the rule's Sharpe ratio is level with the index's while its return is 1.0 point a year lower. The first trial found the same: the signal predicts risk, and it does not predict the return.

**The two crashes still carry the later span.** `CBOE-BXMD` fell 21.5% from 1 to 22 October 2008 and 27.4% from 27 February to 23 March 2020, while the rule was out. With the index held through both, the rule's Sharpe ratio from December 2007 is +0.23, against +0.47. Before then, the largest fall that it missed was 8.0%, after 11 September 2001. In 17 years it met no crash of the kind that pays for all the other exits.

**The noise is the parent's.** Of the 226 exits, 161 lasted three days or fewer, and the index rose in 132. Before December 2007 the figures are 65 of 87 exits, and 48.

**My forecasts.** I expected the rule to be out on 5% of days before December 2007 and 9% after it, and it was out on 5.3% and 8.8%. I expected 200 to 230 exits, and there were 226. I expected a smaller drawdown, which came true, and a small gain in the Sharpe ratio, which did not.

**What this says about the family.** The longer sample answers the question that the older trials left open. Their gain over the index held came from two crashes in 19 years, and a sample with neither shows none. This trial changes the gauge and the option index as well as the span, so it does not prove that the inverted curve itself would fail before 2007. But after December 2007, 274 of its 420 days out were also days out for the parent, which was out on 359. A further revision should not search for better lines on the same data.

## What it had to do without

- **The three-month index before December 2007.** The VIX's own mean stands in for it. The two gauges agreed on 65% of this rule's days out.
- **An at-the-money put index before 2007.** `CBOE-BXMD` carries more stock risk than `CBOE-PUT`. So a missed rebound costs it more, and a missed fall helps it more.
- **An index and a VIX that were live.** Cboe computed `CBOE-BXMD` and the VIX back to these years later. No one could read this VIX before 2003.
- **The VIX on the day of the trade.** With FRED's posting time, the signal is two sessions old. Before FRED's archive of the series begins, the harness estimates when each value became public.
- **A roll cost for each month.** The harness charges one mean roll cost for 2008 to 2026. That is too low in a crisis, and probably too low for the 1990s.

## Literature

Both cited papers have reviews in `docs/literature/`, so this draw opens no literature issue.
