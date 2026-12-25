# Put-writing on the S&P 500, with the extra delta hedged only while the VIX rises

Draw `draw-1225191420`: a revise draw for a weekly strategy in the options market. It revises `put-write-delta-hedged`, as the sixth trial of the family of `put-write-variance-managed`. I commit this thesis before any test.

## In brief

- **Claim:** A put seller should hedge the extra delta after a fall only while the VIX is still rising.
- **Rule:** Hold `CBOE-PUT` at 100%, and each week hold `SPY` at 0.5 less the put's estimated delta, short only if the VIX rose over five days.
- **Result:** Sharpe +0.53 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 29% against 37%; candidate.

## What failed in the unit that it revises

`put-write-delta-hedged` held `CBOE-PUT` all the time, and each week traded `SPY` to bring the book's stock exposure back to one half. Its net Sharpe ratio was +0.47 against +0.52 for `CBOE-PUT` held. Its write-up gives the main reason:

- **The short hedge sold stock before stock rose.** On the days with a short in `SPY`, `SPY` earned 18.7% a year over bills (standard error 8.0%), and the short took 1.4% a year from the book.
- **The long hedge did no harm.** It added 0.6% a year.

So the failure is in the short, and in its timing. The rule shorted `SPY` after each fall, also when the stress had already begun to pass.

## The claim

Hold `CBOE-PUT` all the time, and hedge its drift in delta as the revised unit does. But open the short in `SPY` only while the VIX is higher than it was one week before. This earns a higher net Sharpe ratio than `CBOE-PUT` held alone, with a smaller maximum drawdown.

## The mechanism

A sold put's delta grows toward 1 after a fall in the index. The seller then holds more stock than they chose. There are two states after a fall:

- **The stress still grows.** The VIX rises from week to week. More falls are likely to be large, and the extra delta makes each one cost more. The hedge is worth its price here.
- **The stress passes.** The VIX falls from its peak. Investors who sold in the panic, or who bought insurance late, now pay the holder of stock a high premium. A seller who still hedges gives that premium away.

The rule keeps the hedge in the first state and drops it in the second. The people who lose to it are those who sell stock and buy puts after the peak of the stress. In the rises, the delta falls below 0.5, and the rule keeps the revised unit's long in `SPY`.

**The case against it.**

- The VIX can fall for a week in the middle of a long fall, as in the autumn of 2008. The rule is then unhedged for the next leg.
- FRED posts the VIX one business day late, and the rule acts once a week. In a fast fall, such as March 2020, the hedge can open near the low.
- The hedge is on for fewer weeks, so the rule stays close to `CBOE-PUT`. A small gap can't be told from chance in 19 years.
- The estimate of the delta stays as noisy as it was. This trial changes one thing only.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It finds that the drift of the delta adds risk with no reliable return. It hedges each day in every state, and it has no gate on the VIX. The gate is this draw's own.
- **Bollerslev, T., Tauchen, G. and Zhou, H. (2009).** Expected Stock Returns and Variance Risk Premia. Reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`. Stocks earn more when implied variance is high against realised variance. It supports the second state only loosely, because it tests quarters and not weeks.

**Hindsight.** The idea comes from a split found after the revised unit's test, on the same years. I also know the result of `put-write-vix-curve-easing`, which left `CBOE-PUT` only while an inverted VIX curve got worse. It had a Sharpe ratio of +0.63 against +0.52 from 2007 to 2026. So this trial isn't out of sample in any year, and the split at 2014 is only out of the paper's sample. It counts as a trial of its family.

## What the dependency graph says

Neither `CBOE-PUT` nor `SPY` has a report in `docs/tickers/`, and the revised unit found no `CBOE-` ticker in the graph. So this thesis uses no edge from the graph.

## The exact rule

- **Tickers:** `CBOE-PUT` and `SPY`. **Benchmark:** `CBOE-PUT` bought and held.
- **Rebalance:** weekly, on daily bars.
- **`CBOE-PUT`:** always 100% of capital.
- **The estimate of the delta:** β = the standard deviation of the last 5 daily returns of `CBOE-PUT`, over that of `SPY`.
- **`SPY` when β is below 0.5:** long 0.5 − β of capital, bought with borrowed cash.
- **`SPY` when β is above 0.5:** short β − 0.5 of capital, but only if FRED's `VIXCLS` is higher than 5 of its trading days before. Otherwise, no position in `SPY`.
- **Parameters:** `window: 5` and `target: 0.5` are the revised unit's. `lookback: 5` is one trading week, the time between two rebalances. I tune none of them, and this draw will try no other value.

## The result expected, and what refutes it

I expect a Sharpe ratio a little above that of `CBOE-PUT` held, by 0.02 to 0.08, and a drawdown between the revised unit's 27% and the benchmark's 37%. I don't expect `paper trade`, because so small a gap is unlikely to pass its test.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held, in the harness's table.
- The monthly Sharpe ratio over bills is at or below that of `CBOE-PUT` held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- The Sharpe ratio is at or below that of `CBOE-PUT` held after 2014, the end of the paper's sample.

## The test

I ran `uv run python scripts/backtest.py put-write-hedged-while-vix-rises` on daily bars from 2007-01-17 to 2026-12-24 (5,018 periods, 240 months), with costs, the monthly roll cost, the borrow fee and the financing of the long. It is trial 6 of its family. I changed no parameter after the thesis. I then reran the five earlier members, each as of its record's time, so that each record counts six trials. No verdict changed.

I rebuilt the hedge from the stored prices and the VIX to check the spec. The gross exposure in the record agrees with it, to within 0.01, at 99.0% of the weekly rebalances.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The deflated Sharpe ratio passes, at 0.983 over 6 trials against the level of 0.95. That check compares the rule with bills. The checks on what the hedge adds fail:

- **Excess after costs:** the monthly Sharpe ratio over bills is 0.004 above that of `CBOE-PUT` held (one-sided p = 0.46).
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Pool:** the rule does not qualify for the shared pool. Its exposure-matched p is 0.80. That test counts a short in `SPY` as more exposure, so it is a poor measure of a hedge.

| 2007 to 2026 | This rule | CBOE-PUT held |
| --- | --- | --- |
| Total | +285.6% | +275.2% |
| Return a year | +7.0% | +6.9% |
| Volatility | 12.1% | 13.8% |
| Sharpe ratio | +0.53 | +0.52 |
| Max drawdown | −28.6% | −37.2% |

The figures are net of costs and before UK tax. The harness's tax rules don't cover short positions, so the verdict's excess over the benchmark is before tax too. Costs took 12.4% of starting capital over the run, and financing took 7.6%.

- **Factors:** the alpha after the Fama–French five factors and momentum is +0.03% a year (standard error 1.3%).
- **After the source's sample:** from 2015, the harness gives a Sharpe ratio of +0.81 against +0.84. Up to 2014 it is +0.51 against +0.48. These split figures don't subtract the bill rate.

**Did the thesis hold?** No. One of the four refutations came true: after 2014, the Sharpe ratio is below that of `CBOE-PUT` held. The other three did not. The Sharpe ratio and the monthly Sharpe ratio are above the benchmark's, but by almost nothing, and below the 0.02 to 0.08 that I expected. The drawdown is smaller, in the range that I expected.

## What the gate did

The figures below are my own computations from the record and the stored prices, over bills, as mean daily returns times 252. They chose nothing in the rule.

| State at the last rebalance | Days | SPY, a year | Standard error | This rule less CBOE-PUT, a year | The revised unit less CBOE-PUT, a year |
| --- | --- | --- | --- | --- | --- |
| Delta below 0.5, long `SPY` | 2,737 | +3.4% | 4.6% | +0.3% | +0.3% |
| Delta above 0.5, VIX up, short `SPY` | 1,232 | +14.2% | 11.9% | −0.2% | −0.2% |
| Delta above 0.5, VIX not up, no hedge | 1,048 | +24.1% | 10.2% | −0.2% | −1.3% |

The last two columns are each state's part of the whole book's return, net of costs.

- **The gate removed most of the short's loss.** In the state with no hedge, the revised unit lost 1.3% a year and this rule lost 0.2%. This is the split that I knew before the thesis, so it is no new evidence.
- **It did not find a state where the short pays.** `SPY` still rose at 14.2% a year while the VIX was rising. Its standard error is so wide that this state can't be told from the other two.
- **All that is left is less risk at no cost.** Over bills, in daily returns, the Sharpe ratio is 0.05 above that of `CBOE-PUT` held, with a standard error of 0.10 (a bootstrap of the paired returns in blocks of 63 days).

A constant 88% in `CBOE-PUT` has the rule's volatility, and a drawdown of 33.0% against the rule's 28.6%. That figure leaves out the costs of rebalancing.

**By span.** Each cell gives the Sharpe ratio over bills from daily returns, times √252, then the drawdown.

| Span | This rule | CBOE-PUT held |
| --- | --- | --- |
| 2007 to 2009 | +0.27, −28.6% | +0.07, −37.2% |
| 2010 to 2014 | +0.58, −17.2% | +0.76, −14.7% |
| 2015 to 2019 | +0.41, −15.2% | +0.56, −15.6% |
| 2020 to 2026 | +0.63, −20.0% | +0.47, −28.9% |
| All | +0.49, −28.6% | +0.43, −37.2% |

The rule gained in the two spans with a long crash, and lost in the two without one. From 20 February to 23 March 2020 it lost 18.7% against 28.9%, and it then made 25.0% to 8 June against 20.7%. From 2 September to 20 November 2008 it lost 21.8% against 33.2%. The gate was off for 14 of those 58 days, and the revised unit, always hedged, lost 16.6%. This is the case against the rule that the thesis names. In 2022, from 3 January to 12 October, the hedge added to the loss: 17.4% against 13.7%.

So the hedge works as insurance against a few crashes, and 20 years hold too few of them for a test. Another gate on the same years is unlikely to settle it. The next useful step is the option's own delta, over more crashes.

## What it had to do without

- **The option's own delta.** The index gives one close a day, and no strike or delta. Option chains would give both (`cboe-spx-option-chains-1990` under `wanted`).
- **The VIX on its own day.** FRED posts it one business day late, so the gate acts on an old value.
- **Prices before 2007, and a roll cost for each month.** `roll_bps` is one mean of 2008 to 2026, so it is too low in a crisis.
- **The full cost of a short's dividends.** The harness nets the withheld tax from `SPY`'s dividends on a short too, but a real short pays the full dividend. This favours the rule a little.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue.
