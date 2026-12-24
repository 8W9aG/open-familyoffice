# Put-writing on the S&P 500 while the VIX is above five-day range volatility

Draw `draw-1224195845`: a revise draw for `put-write-variance-premium`, a weekly strategy in the options market. I commit this thesis before any test.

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
