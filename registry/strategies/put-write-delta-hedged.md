# Put-writing on the S&P 500, with the drift of its delta hedged

Draw `draw-1224232341`: a revise draw for a weekly strategy in the options market. It revises `put-write-variance-managed`, as the fifth trial of that family. I commit this thesis before any test.

## In brief

- **Claim:** A put seller should keep the option and hedge only the stock exposure that drifts away from one half.
- **Rule:** Hold `CBOE-PUT` at 100%, and each week hold `SPY` at 0.5 less the put's estimated delta, long or short.
- **Result:** Sharpe +0.47 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 27% against 37%; candidate.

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

## The test

I ran `uv run python scripts/backtest.py put-write-delta-hedged` on daily bars from 2007-01-17 to 2026-12-23 (5,017 periods, 240 months), with costs, the monthly roll cost, the borrow fee and the financing of the long. It is trial 5 of its family. I changed no parameter after the thesis. I then reran the family with `--family`, so that each member's record counts five trials.

I rebuilt the hedge from the stored prices to check the spec. The gross exposure in the record agrees with it, to within 0.01, at 99.9% of the weekly rebalances.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The deflated Sharpe ratio passes, at 0.968 over 5 trials against the level of 0.95. That check compares the rule with bills. The checks on what the hedge adds fail:

- **Excess after costs:** the monthly Sharpe ratio over bills is 0.014 below that of `CBOE-PUT` held (one-sided p = 0.64).
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Random times with the same exposure:** the rule is at the 0.1st percentile, so it does not qualify for the shared pool. That test scales a long book to the rule's gross exposure of 122%. It counts a short in `SPY` as more exposure, so it is a poor measure of a hedge.

| 2007 to 2026 | This rule | CBOE-PUT held |
| --- | --- | --- |
| Total | +216.3% | +274.3% |
| Return a year | +5.9% | +6.8% |
| Volatility | 11.2% | 13.8% |
| Sharpe ratio | +0.47 | +0.52 |
| Max drawdown | −27.0% | −37.2% |

The figures are net of costs and before UK tax. The harness's tax rules don't cover short positions, so the verdict's excess over the benchmark is before tax too. Costs took 11.4% of starting capital over the run, and financing took 6.9%.

- **Factors:** the alpha after the Fama–French five factors and momentum is −0.5% a year (standard error 1.3%).
- **After the source's sample:** from 2015, the harness gives a Sharpe ratio of +0.80 against +0.84. Up to 2014 it is +0.42 against +0.48. These split figures don't subtract the bill rate.

**Did the thesis hold?** No. Three of the four refutations came true: the Sharpe ratio, the monthly Sharpe ratio, and the Sharpe ratio after 2014 are all below those of `CBOE-PUT` held. Only the drawdown was smaller, as the thesis said. The volatility was in the range that I expected.

The gaps are small. In daily returns over bills, the Sharpe ratio is 0.005 below that of `CBOE-PUT`, with a standard error of 0.10 (a bootstrap of the paired returns in blocks of 63 days). So the test shows no sign of a gain. It does not show that the hedge does harm.

## Why it failed

The figures below are my own computations from the record and the stored prices, over bills, as mean daily returns times 252. They chose nothing in the rule.

**The hedge lost before costs.** It lost 0.8% a year (standard error 1.5%). Costs and financing took about 0.35% more.

| The hedge | Days | SPY over bills, a year | Standard error | What the hedge added to the book, a year |
| --- | --- | --- | --- | --- |
| Short `SPY` (delta above 0.5) | 2,280 | +18.7% | 8.0% | −1.4% |
| Long `SPY` (delta below 0.5) | 2,737 | +3.4% | 4.6% | +0.6% |

- **It sold stock before stock rose.** This is the case against the rule that the thesis names, and it is the first trial's failure in another form. That trial cut the put when the pay was best. This one kept the put, and sold the stock when the stock's pay was best. `CBOE-PUT` itself earned 10.7% a year on the days with a short hedge, and 2.0% on the others. The standard errors are wide, so the data do not prove that the drift is paid.
- **A weekly hedge did not remove the drift.** The part of the volatility that a constant beta to `SPY` does not explain is 6.1% a year for `CBOE-PUT` and 6.3% for the rule. The hedge cut the average beta from 0.63 to 0.48, and that is where the lower volatility comes from. The paper hedges each day.
- **The estimate of the delta was too extreme.** The next table groups the days by the estimate that set the hedge. The beta that followed varied much less, so the rule hedged too much at both ends.

| Estimated delta, mean of the fifth | Beta of CBOE-PUT on those days | Beta of the rule on those days |
| --- | --- | --- |
| 0.13 | 0.42 | 0.80 |
| 0.32 | 0.37 | 0.56 |
| 0.47 | 0.54 | 0.58 |
| 0.62 | 0.60 | 0.48 |
| 0.89 | 0.79 | 0.35 |

A perfect hedge gives 0.5 in each row of the last column. Two causes are likely, and I did not separate them. The delta moves within the week, and the monthly roll sets it back to about 0.5 while the five-day estimate still shows the old option.

**The smaller drawdown is mostly a smaller share of stock.** A constant 81% in `CBOE-PUT` has the rule's volatility, and a drawdown of 30.9% against the rule's 27.0%. That figure leaves out the costs of rebalancing.

**By span.** Each cell gives the Sharpe ratio over bills from daily returns, times √252, then the drawdown.

| Span | This rule | CBOE-PUT held |
| --- | --- | --- |
| 2007 to 2009 | +0.17, −27.0% | +0.07, −37.2% |
| 2010 to 2014 | +0.48, −16.9% | +0.76, −14.7% |
| 2015 to 2019 | +0.62, −11.3% | +0.56, −15.6% |
| 2020 to 2026 | +0.48, −20.4% | +0.47, −28.9% |
| All | +0.43, −27.0% | +0.43, −37.2% |

This test does not refute the paper, which hedges each day at the option's own delta. It shows that a weekly hedge with a delta estimated from five returns does not improve the listed put-writing index.

## What it had to do without

- **The option's own delta.** The index gives one close a day, and no strike or delta. Option chains would give both (`cboe-spx-option-chains-1990` under `wanted`).
- **Prices before 2007, and a roll cost for each month.** The sample has few large crashes, and `roll_bps` is one mean of 2008 to 2026, so it is too low in a crisis.
- **The full cost of a short's dividends.** The harness nets the withheld tax from `SPY`'s dividends on a short too, but a real short pays the full dividend. This favours the rule a little.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue.
