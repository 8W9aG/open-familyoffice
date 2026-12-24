# Put-writing on the S&P 500, with the drift of its delta hedged

Draw `draw-1224232341`: a revise draw for a weekly strategy in the options market. It revises `put-write-variance-managed`, as the fifth trial of that family. I commit this thesis before any test.

## What failed in the unit that it revises

`put-write-variance-managed` cut its share of `CBOE-PUT` when the variance of the last 21 days was high. Its write-up gives two findings that matter here:

- **It cut the position when the position paid best.** `CBOE-PUT` earned 19% to 23% a year over bills in the weeks when the rule held between a quarter and all of it, against 3% in the weeks at the cap.
- **Its monthly Sharpe ratio was below that of `CBOE-PUT` held.** So the excess over the benchmark failed its check.

Three later trials changed the size or the gate, with implied and realised variance as inputs. None beat `CBOE-PUT` held in monthly returns, and the last write-up says that more trials of that kind are unlikely to settle it. All four act on the whole position. They give up the option's premium together with its stock risk. This revision keeps the option and trades only the stock risk.

## The claim

Hold `CBOE-PUT` (Treasury bills with a one-month at-the-money put on the S&P 500 sold each month) all the time. Each week, trade `SPY` against the part of its stock exposure that has moved away from one half. This earns a higher net Sharpe ratio than `CBOE-PUT` held alone, with less volatility and a smaller maximum drawdown.

## The mechanism

A put sold at the money starts with a delta of about 0.5. When the index falls, the delta grows toward 1. When the index rises, it shrinks toward 0. So the seller holds more stock after a fall and less after a rise, and nobody decided that. Israelov and Nielsen (2015) call this equity timing. In their covered call, it was 26% of the risk and earned 0.5% a year with a t-statistic of 0.4. By put-call parity, a covered call and a cash-secured put with the same strike and expiry hold nearly the same position. So the same drift should be in `CBOE-PUT`.

The buyer of the put pays the seller for the risk of volatility and jumps. Nobody pays the seller for the drift of the delta. A seller who hedges the drift keeps the paid risks and drops the unpaid one.

**The case against it.**

- The hedge sells stock after a fall and buys it after a rise. Stocks often rebound after a sharp fall, as in March 2020. Each rebound costs the hedge money.
- The paper hedges each day at the option's own delta, before costs. This rule hedges once a week, with an estimate of the delta. In a fast fall, the hedge comes late.
- `covered-call-short-volatility` found no premium in the short option of `CBOE-BXM` from 2002 to 2026, with a fixed monthly hedge. This rule keeps half of the stock exposure, so it does not rest on that premium alone. But if the drift did earn money in this sample, the hedge loses it.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6), pp. 44–56. Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). Its hedged BXM has a volatility of 9.2% against 11.4%, and a Sharpe ratio of 0.52 against 0.37, before costs. It tests covered calls, not put-writing.
- **Moreira, A. and Muir, T. (2017).** Volatility-Managed Portfolios. Reviewed in `docs/literature/volatility-managed-portfolios.md`. It is the source of the revised unit, and this rule drops its idea.

**Hindsight.** I read the results of the four earlier trials and of `covered-call-short-volatility` before this thesis. I know that `CBOE-PUT` lost heavily in 2008 and in March 2020, and that stocks rebounded fast after March 2020. The idea comes from the first trial's failure, so it counts as a trial of its family. The years up to 2014 are also in the paper's sample.

## What the dependency graph says

Neither `registry/graphs/all.json` nor `registry/graphs/suggested-edges.json` has a `CBOE-` ticker, and neither `CBOE-PUT` nor `SPY` has a report in `docs/tickers/`. So this thesis uses no edge from the graph.

## The exact rule

- **Tickers:** `CBOE-PUT` and `SPY`. **Benchmark:** `CBOE-PUT` bought and held.
- **Rebalance:** weekly, on daily bars.
- **`CBOE-PUT`:** always 100% of capital.
- **The estimate of the delta:** β = the standard deviation of the last 5 daily returns of `CBOE-PUT`, over that of `SPY`. The two move almost together, so this ratio is close to the beta. It is a little above it when they don't.
- **`SPY`:** 0.5 − β of capital. That is a short when β is above 0.5, and a long when it is below. The long is bought with borrowed cash.
- **Parameters:** `window: 5` is the one week since the last rebalance. `target: 0.5` is the delta of an at-the-money option, and the paper's own target. I tune neither, and this draw will try no other value.

## The result expected, and what refutes it

I expect a volatility of 9% to 12% against about 14%, and a return a year close to that of `CBOE-PUT` held or a little below it. I expect a smaller drawdown. I do not expect `paper trade`, because the gap in Sharpe ratio is probably too small for its test in 19 years.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held, in the harness's table.
- The monthly Sharpe ratio over bills is at or below that of `CBOE-PUT` held. This is the check that the revised unit failed.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- The Sharpe ratio is at or below that of `CBOE-PUT` held after 2014, the end of the paper's sample.
