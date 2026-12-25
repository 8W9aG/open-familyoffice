# Put-writing on the S&P 500, with the extra delta hedged only while the VIX rises

Draw `draw-1225191420`: a revise draw for a weekly strategy in the options market. It revises `put-write-delta-hedged`, as the sixth trial of the family of `put-write-variance-managed`. I commit this thesis before any test.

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
