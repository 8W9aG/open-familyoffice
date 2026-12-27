# Put-writing on the S&P 500, out only while variance is above the VIX and above its own year's mean

Draw `draw-1227195928`: a revise draw for `put-write-range-variance`, a weekly strategy in the options market. I commit this thesis before any test.

## The claim

Each week, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money S&P 500 put sold each month). Leave it for three-month Treasury bills only while two things are true. The variance of `SPY`'s last five days is at or above the squared VIX, and it is also at or above its own mean of the last 252 days. The second condition is new. It should remove the exits that a small shock causes in a calm market. The rule should earn a higher Sharpe ratio than `CBOE-PUT` held, in daily and in monthly returns, and its exits should do better than exits at random times.

## What failed in the unit that it revises

`put-write-range-variance` leaves whenever the five-day variance is above the squared VIX. Its write-up gives these findings:

- **Most exits were short and wrong.** It made 79 exits, 53 of them for a week or less. `CBOE-PUT` rose in 58 of the 79.
- **The timing showed no skill.** It was at the 41st percentile of random times with the same exposure. `CBOE-PUT` earned about the same over bills on the days out as on the days in.
- **The monthly Sharpe ratio** was 0.037 below that of `CBOE-PUT` held.
- **One exit carries the smaller drawdown,** that of March 2020.

The write-up says why: "A fresh estimate forgets a shock sooner, but it also reacts more to a small one." The estimator itself had no bias.

## The mechanism

The parent's test is a ratio, so it says nothing about size. When the VIX is 11, five days at a volatility of 12% shut the gate. The seller then runs from a variance that is lower than on most days of the year. The loss that a put seller risks grows with the variance itself, not with its ratio to the price of the put. A small shortfall in a calm market costs little. After it, the VIX has usually risen, so the next put pays more.

A shortfall in a turbulent market is different. The put is then underpriced against a variance that is large, and variance is persistent, so the next week's is probably large too. That is when the seller should leave.

The rule needs a line between the two. I use the mean of the same daily variance over one year. A mean of variance is pulled up by its few largest days, so a normal week is below it. The line moves with the market's own level, and needs no fitted number.

The other side of the trade is the seller of puts who must stay in, for example because a mandate says so. That seller holds the position through the weeks when the premium does not cover the variance.

**The case against the rule.**

- It can only take exits away from the parent. If the parent's exits in turbulent weeks have no skill either, this rule has none.
- A week with a large variance is often followed by a rebound. The exits that stay can be the ones that miss the largest gains.
- After a long crisis the year's mean is high. A second shock in that year must then be larger to shut the gate.
- With few days out, chance decides much of the result, and one crash can carry it.

## The sources

- **Bollerslev, T., Tauchen, G. and Zhou, H. (2009).** Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11), pp. 4463–4492. Reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`. Its sample ends in December 2007 (`sample_end: 2007-12-31`, `published: 2009`). Implied less realised variance predicts stock returns. The paper uses the difference of the two variances, whose size grows with their level, and not a ratio.
- **Moreira, A. and Muir, T.** Volatility-Managed Portfolios. Reviewed in `docs/literature/volatility-managed-portfolios.md`. Exposure falls after a month of high variance, because the expected return does not rise in proportion. Its reply, reviewed in `docs/literature/volatility-managed-portfolios-reply.md`, finds that the gain mostly fails in real time.
- **Parkinson, M. (1980).** The Extreme Value Method for Estimating the Variance of the Rate of Return. *Journal of Business* 53(1), pp. 61–65. Reviewed in `docs/literature/parkinson-extreme-value-variance.md`. It gives the range estimator.

No source states this rule.

**Hindsight.** I read the results of the earlier members of this family, and of the family `put-write-vix-curve` on the same index. I knew that the parent's short exits were mostly wrong and that its exit of March 2020 helped. The revision is aimed at the first and should keep the second. So no span of the sample is a clean test, and a pass would be weak evidence. The parent's write-up also says that more trials of this kind are unlikely to settle the question. I have computed no return of `CBOE-PUT` by the new condition.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`, and the draw suggests no edge. This thesis uses no edge from the graph.

## The exact rule

- **Ticker:** `CBOE-PUT`. **Reads:** `SPY`'s daily open, high, low and close, never traded, and FRED's `VIXCLS` as known at each bar.
- **Benchmark:** `CBOE-PUT` bought and held.
- **Family:** `put-write-variance-managed`, trial 8.
- **Rebalance:** weekly, on daily bars.
- **Daily variance:** (ln H − ln L)² / (4 ln 2) + (ln O − ln C₋₁)², as in the parent. C₋₁ is the close of the day before. For each square the spec uses x + 1/x − 2, where x is the price ratio.
- **V** is the mean of the daily variance over `SPY`'s last `window` days. **N** is its mean over the last `year` days.
- **Condition (`when`):** hold 100% `CBOE-PUT` when VIX² / V > `annual_variance`, or when V < N. Hold bills otherwise.
- **Parameters:** `window: 5` is the parent's. `year: 252` is one trading year, so that N holds each season once. `annual_variance: 2520000` is 100² × 252, and `range_scale: 2.7725887` is 4 ln 2. Both are units. I tune none of them, and I test no other value.

## The result expected, and what refutes it

I expect the rule to hold `CBOE-PUT` on 92% to 97% of days, against the parent's 88%, and to make fewer than 50 exits. I expect a Sharpe ratio between +0.55 and +0.62. I don't expect `paper trade`, because so few days differ from the benchmark's.

The thesis is refuted if any of these is true:

- The monthly Sharpe ratio over bills is at or below that of `CBOE-PUT` held.
- The timing is at or below the 79th percentile of random timing with the same exposure. That is the best that this gate has done, in `put-write-variance-premium`.
- `CBOE-PUT` earned less than bills on the days when this rule is in the market and the parent is out. Those days are what the revision adds.
