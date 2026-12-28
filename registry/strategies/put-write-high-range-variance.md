# Put-writing on the S&P 500, out only while variance is above the VIX and above its own year's mean

Draw `draw-1227195928`: a revise draw for `put-write-range-variance`, a weekly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** A put seller should ignore a small shock in a calm market, and leave only when variance is above both the VIX and its normal level.
- **Rule:** Each week, hold `CBOE-PUT`, but hold bills while `SPY`'s five-day variance is at or above VIX² and its own one-year mean.
- **Result:** Sharpe +0.56 against CBOE-PUT's +0.52 from 2007 to 2026, with a drawdown of 25% against 37%; candidate.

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

## The test

I ran `uv run python scripts/backtest.py put-write-high-range-variance` on 2026-12-28, on daily bars from 2007-01-09 to 2026-12-24 (5,023 bars, 240 months). The run charged quoted spreads and the monthly option rolls. The thesis calls this unit trial 8 of its family. `put-write-trend-set-delta`, another trial of the family, merged first, so this unit is the ninth. I then ran every member again as of its own record's time, so that all nine count 9 trials. Their verdicts stay `candidate`. I changed no parameter after the thesis.

I computed the signal again outside the harness, with logarithms, from the stored `SPY` and VIX values. It agrees with the rule's position at 135 of its 137 changes. I did not look into the other two.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The deflated Sharpe ratio passes, at 0.987 over 9 trials against the level of 0.95. That check compares the rule with bills. The checks on what the timing adds fail:

- **Excess after costs and tax:** the monthly Sharpe ratio over bills is 0.032 below that of `CBOE-PUT` held (one-sided p = 0.70). The parent was 0.037 below.
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Random times with the same exposure:** the rule is at the 52nd percentile (p = 0.48). The parent was at the 41st. So it does not qualify for the shared pool.

| 2007 to 2026 | This rule | CBOE-PUT held | The parent, from its own record |
| --- | --- | --- | --- |
| Total | +261.3% | +279.2% | +240.8% |
| Return a year | +6.6% | +6.9% | +6.3% |
| Volatility | 10.0% | 13.8% | 9.9% |
| Sharpe ratio | +0.56 | +0.52 | +0.53 |
| Max drawdown | −24.8% | −37.2% | −24.8% |
| Mean exposure | 90% | 100% | 88% |

The figures are net of costs and before UK tax. Only the excess over the benchmark is after UK tax.

- **Factors:** the alpha after the Fama–French five factors and momentum is +1.6% a year (standard error 1.6%).
- **After the source's sample:** from 2008, the harness gives a Sharpe ratio of +0.73 against +0.65. The mean excess is −0.002% a day, so the `after the source` warning fires. These split figures don't subtract the bill rate.

**Did the thesis hold?** No. Two of the three refutations came true.

- **The monthly Sharpe ratio** is below that of `CBOE-PUT` held.
- **The timing** is at the 52nd percentile, below the 79th that I asked for.
- **The added days** earned more than bills, so the third refutation did not come true. But there are only 60 of them.

Two forecasts were wrong as well. I expected 92% to 97% of days in the market and fewer than 50 exits. The rule was in on 90% of days and made 69 exits.

The figures below are my own computations from the two records, on the 5,022 days that both have. They chose nothing in the rule.

| This rule | The parent | Days | CBOE-PUT over bills, a year | Standard error |
| --- | --- | --- | --- | --- |
| In | In | 4,437 | +5.9% | 2.5% |
| In | Out | 60 | +23.2% | 15.0% |
| Out | Out | 525 | +5.5% | 20.6% |

**Why it failed.**

- **The new condition removed almost nothing.** The mechanism assumed that many of the parent's exits came in calm weeks. They did not. On 92% of the days when the five-day variance was at or above the squared VIX, it was also at or above its one-year mean. The VIX holds a premium, so its square is above the one-year mean of variance on 66% of days. A variance that passes the VIX has then passed its own mean already. I could have seen this before the test.
- **The exits that it did remove were mostly wrong, as planned.** It removed 11 of the parent's exits, and `CBOE-PUT` rose in 9 of them. That gave a sum of 5.5% over bills, which is the whole gain on the parent.
- **The exits that stay show no skill.** The rule completed 68 exits, and `CBOE-PUT` rose in 49 of them. 43 lasted a week or less. `CBOE-PUT` earned about the same over bills on the days out as on the days in.

**One exit still carries the result.** The rule was out from 3 March to 6 April 2020, when `CBOE-PUT` lost 16.0%. With `CBOE-PUT` held through that exit and the short one of 14 to 20 April, the rule's Sharpe ratio over bills falls from +0.53 to +0.40, below the +0.44 of `CBOE-PUT`. Its drawdown becomes 29.9%.

**By span.** These are Sharpe ratios over bills from daily returns, times √252, so their level differs from the first table. Each cell then gives the drawdown.

| Span | This rule | The parent | CBOE-PUT held |
| --- | --- | --- | --- |
| 2007 to 2009 | +0.35, −24.8% | +0.26, −24.8% | +0.08, −37.2% |
| 2010 to 2015 | +0.77, −15.7% | +0.74, −15.7% | +0.74, −14.7% |
| 2016 to 2019 | +0.32, −11.1% | +0.32, −11.1% | +0.55, −15.6% |
| 2020 to 2026 | +0.56, −18.2% | +0.56, −18.2% | +0.47, −28.9% |
| All | +0.53, −24.8% | +0.51, −24.8% | +0.44, −37.2% |

From 2016, the two rules are almost the same.

**What the family shows now.** A gate that compares the VIX with recent variance avoids part of two crashes and gives the gain back in short exits. A filter on the level of variance does not separate the two kinds of exit. Another condition on the same two series is unlikely to help. A longer sample with more crashes would say more.

## What it had to do without

- **Prices before 2007, and a roll cost for each month.** The sample has few large crashes, and the roll's cost is one mean of 2008 to 2026, so it is too low in a crisis (`cboe-spx-option-chains-1990` under `wanted`).

## Literature

All three sources have their reviews in `docs/literature/`, so this draw opens no literature issue.
