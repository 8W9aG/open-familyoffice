# Put-writing on the S&P 500, out only while an inverted VIX curve gets worse

Draw `draw-1224124531`: a revise draw for a daily strategy in the options market. It revises `put-write-vix-curve`, and it is the second trial of that family. This thesis is committed before any test.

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
