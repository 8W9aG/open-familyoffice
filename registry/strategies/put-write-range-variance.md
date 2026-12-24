# Put-writing on the S&P 500 while the VIX is above five-day range volatility

Draw `draw-1224195845`: a revise draw for `put-write-variance-premium`, a weekly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** A put seller should compare the VIX with a fresh five-day range variance, not with 21 closes that keep an old shock.
- **Rule:** Each week, hold `CBOE-PUT` while VIX² is above `SPY`'s five-day variance from ranges and overnight gaps, and bills otherwise.
- **Result:** Sharpe +0.53 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 25% against 37%; candidate.

## The claim

Each week, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money S&P 500 put sold each month) while the VIX is above the realised volatility of `SPY`'s last five days. Hold three-month Treasury bills otherwise. The five-day estimate comes from daily highs, lows and overnight gaps, not from closes. The rule should earn a higher Sharpe ratio than `CBOE-PUT` held, in daily and in monthly returns, and its timing should be better than the parent's.

## The mechanism

A put seller is paid implied variance and pays out the variance that comes next. The seller should leave when the pay is below the variance that is under way.

`put-write-variance-premium` compared the VIX with the standard deviation of 21 daily closes. It reached `candidate` and failed three checks: the monthly Sharpe ratio was 0.018 below that of `CBOE-PUT` held (p = 0.61), StepM did not reject a zero alpha, and the timing was at the 79th percentile (p = 0.21).

**What failed there.** The VIX looks forward and moves in a day. The variance of 21 closes looks back, and a shock stays in it at full weight for 21 days. After a crash, the VIX falls while the old shock still holds the estimate up. So the gate stays shut after the variance has passed. The write-up of `put-write-variance-ratio` shows the cost: the parent's gate missed a rise of 17% from March to May 2020. It also shows that `CBOE-PUT` earned about 0.4% a year over bills on the parent's days out, so those days mixed falls with rebounds.

**The revision.** It changes the estimate of realised variance and nothing else. A shorter window is fresher, but five closes are too noisy. Parkinson (1980) shows that a day's high-low range gives a variance with about a fifth of the error of a close-to-close change. His estimate omits the night, so I add the squared overnight gap. If the night holds 30% of a day's variance, the sum has about a fifth of the error too: 0.7² × 0.41 + 0.3² × 2 is 0.38, against 2 for closes. So five days of ranges and gaps are about as precise as 26 closes, and a shock leaves the estimate after a week.

`put-write-variance-ratio` ended with the advice that a fourth size from the VIX and 21-day variance would add little evidence. This rule keeps the parent's size and replaces the 21-day variance.

The other side of the trade is the investor who buys puts as insurance, and pays more than their fair value for it. That investor pays most just after a shock, when this rule is back in the market and the parent's is not.

**The case against the rule.** A crash with calm weeks inside it, such as 2008, can bring the rule back too early. The parent's slow estimate protected it there. A short window can also open and shut the gate more often. The rule acts once a week, so it can still be up to a week late. The range is biased low, because trades sample the price path and miss its extremes. So the gate may stay open a little more than it should.

## The sources

- **Bollerslev, T., Tauchen, G. and Zhou, H. (2009).** Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11), pp. 4463–4492. Reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`. Its sample ends in December 2007 (`sample_end: 2007-12-31`, `published: 2009`). Implied less realised variance predicts stock returns, most strongly at one quarter. The paper measures realised variance from five-minute returns over a month, not over a week.
- **Parkinson, M. (1980).** The Extreme Value Method for Estimating the Variance of the Rate of Return. *Journal of Business* 53(1), pp. 61–65. Reviewed in `docs/literature/parkinson-extreme-value-variance.md`. It gives the estimator (ln H − ln L)² / (4 ln 2). It tests no market data, and it assumes a continuous path with no closed hours.

**Hindsight.** I read the results of all three earlier members of the family, and of `put-write-vix-curve` and `put-write-vix-curve-easing` on the same index. I knew that the parent missed the rebound of 2020, and the revision aims at such spans. So no span of the sample is a clean test. The family counts this unit as its fourth trial.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`. `put-write-variance-ratio` found no `CBOE-` ticker in the graph's files. This thesis uses no edge from the graph.

## The exact rule

- **Ticker:** `CBOE-PUT`. **Reads:** `SPY`'s daily open, high, low and close, never traded, and FRED's `VIXCLS` as known at each bar.
- **Benchmark:** `CBOE-PUT` bought and held.
- **Family:** `put-write-variance-managed`, trial 4.
- **Rebalance:** weekly, on daily bars.
- **Realised variance:** V is the mean, over `SPY`'s last `window` days, of (ln H − ln L)² / (4 ln 2) + (ln O − ln C₋₁)². C₋₁ is the close of the day before. For each square the spec uses x + 1/x − 2, where x is the price ratio. For a change of 10%, it differs from (ln x)² by less than 0.1%.
- **Condition (`when`):** VIX² / V > `annual_variance`. The rule holds 100% `CBOE-PUT` when this is true, and bills when it is false.
- **Parameters:** `window: 5`, one trading week, which is the interval between two decisions. `annual_variance: 2520000` is 100² × 252, and `range_scale: 2.7725887` is 4 ln 2. Both are units. I tune none of them, and I test no other window.

## The result expected, and what refutes it

I expect the rule to hold `CBOE-PUT` on 85% to 95% of days, more than the parent's 83%. I expect a Sharpe ratio a little above the parent's +0.61. I don't expect `paper trade`, because the gap to the benchmark is probably too small for its test.

The thesis is refuted if any of these is true:

- The monthly Sharpe ratio over bills is at or below that of `CBOE-PUT` held. This is the check that the parent failed.
- The timing is not above the parent's 79th percentile of random timing with the same exposure.
- `CBOE-PUT` earned no more than bills on the days when this rule is in the market and the parent's is out. Those days are what the revision adds.

## The test

I ran `uv run python scripts/backtest.py put-write-range-variance --family` on 2026-12-24, on daily bars from 2007-01-09 to 2026-12-23 (5,022 bars, 240 months). The run charged quoted spreads and the monthly option rolls. All four members of the family now count 4 trials, and the three earlier verdicts stay `candidate`. I changed no parameter after the thesis.

I computed the signal again outside the harness, with logarithms, from the stored `SPY` and VIX values. It agrees with the rule's position at 157 of its 159 changes. I did not look into the other two.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The deflated Sharpe ratio passes, at 0.986 over 4 trials against the level of 0.95. That check compares the rule with bills. The checks on what the timing adds fail:

- **Excess after costs and tax:** the monthly Sharpe ratio over bills is 0.037 below that of `CBOE-PUT` held (one-sided p = 0.74). The parent was 0.018 below.
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Random times with the same exposure:** the rule is at the 41st percentile (p = 0.59). The parent was at the 79th. So it does not qualify for the shared pool.

| 2007 to 2026 | This rule | CBOE-PUT held | The parent, from its own record |
| --- | --- | --- | --- |
| Total | +240.8% | +278.3% | +275.4% |
| Return a year | +6.3% | +6.9% | +6.9% |
| Volatility | 9.9% | 13.8% | 11.9% |
| Sharpe ratio | +0.53 | +0.52 | +0.61 |
| Max drawdown | −24.8% | −37.2% | −29.7% |
| Mean exposure | 88% | 100% | 83% |

The figures are net of costs and before UK tax. Only the excess over the benchmark is after UK tax. The parent's record starts four weeks later, on 2007-02-06, because its window is longer.

- **Factors:** the alpha after the Fama–French five factors and momentum is +1.3% a year (standard error 1.6%).
- **After the source's sample:** from 2008, the harness gives a Sharpe ratio of +0.70 against +0.64. The mean excess is −0.003% a day, so the `after the source` warning fires. These split figures don't subtract the bill rate.

**Did the thesis hold?** No. Two of the three refutations came true.

- **The monthly Sharpe ratio** is below that of `CBOE-PUT` held.
- **The timing** is at the 41st percentile, below the parent's 79th.
- **The added days** did earn more than bills, so the third refutation did not come true. But they earned no more than a normal day, as the next table shows.

The figures below are my own computations from the two records, on the 5,003 days that both have. They chose nothing in the rule.

| This rule | The parent | Days | CBOE-PUT over bills, a year | Standard error |
| --- | --- | --- | --- | --- |
| In | In | 3,784 | +5.6% | 2.7% |
| In | Out | 634 | +6.7% | 7.5% |
| Out | In | 368 | +22.2% | 23.6% |
| Out | Out | 217 | −18.0% | 29.7% |

**Why it failed.**

- **The return to the market worked about as planned.** The rule was in on 634 days when the parent was out, and `CBOE-PUT` earned a sum of 16.8% over bills on them.
- **The new exits cost more than that.** The rule was out on 368 days when the parent was in. `CBOE-PUT` earned a sum of 32.4% over bills on them. A fresh estimate forgets a shock sooner, but it also reacts more to a small one. I named this risk in the thesis and gave it too little weight.
- **Most exits were short and wrong.** The rule completed 79 exits, and `CBOE-PUT` rose in 58 of them. 53 lasted a week or less. The parent made 67 exits.
- **`CBOE-PUT` earned about the same on all days out as on days in:** 7.3% a year over bills (standard error 18.5%) against 5.8% (2.5%). So the gate shows no skill here.

**One exit carries the smaller drawdown.** The rule was out from 3 March to 6 April 2020, when `CBOE-PUT` lost 16.0%, and 25.2% at its worst. With `CBOE-PUT` held through that exit, the rule's Sharpe ratio over bills falls from +0.50 to +0.37, below the +0.43 of `CBOE-PUT`. Its drawdown becomes 29.9%.

**By span.** These are Sharpe ratios over bills from daily returns, times √252, so their level differs from the first table. Each cell then gives the drawdown.

| Span | This rule | The parent | CBOE-PUT held |
| --- | --- | --- | --- |
| 2007 to 2009 | +0.22, −24.8% | +0.25, −22.4% | +0.06, −37.2% |
| 2010 to 2015 | +0.74, −15.7% | +0.76, −13.5% | +0.74, −14.7% |
| 2016 to 2019 | +0.32, −11.1% | +0.64, −8.1% | +0.55, −15.6% |
| 2020 to 2026 | +0.56, −18.2% | +0.40, −29.7% | +0.47, −28.9% |
| All | +0.50, −24.8% | +0.49, −29.7% | +0.43, −37.2% |

**The estimator itself was sound.** Over the sample, the mean variance from ranges and gaps is 1.004 times the mean squared close-to-close return. So the low bias that I expected from ranges did not show. The night holds 37% of the variance, not the 30% of my example. By the thesis's formula, five days are then worth about 23 closes, not 26. So a poor estimate of variance does not explain the failure.

The family has now tried two estimates of realised variance and three sizes. None beats `CBOE-PUT` held in monthly returns. The standard errors above say why more trials of this kind are unlikely to settle it: the days that differ are few, and two crashes decide the result.

## What it had to do without

- **Intraday realised variance.** Bollerslev, Tauchen and Zhou (2009) use five-minute returns. This rule uses daily ranges and gaps (`cboe-spx-intraday-5m` under `wanted`).
- **Prices before 2007, and a roll cost for each month.** The sample has few large crashes, and `roll_bps` is one mean of 2008 to 2026, so it is too low in a crisis (`cboe-spx-option-chains-1990` under `wanted`).

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue.
