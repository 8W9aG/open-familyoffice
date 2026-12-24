# Put-writing on the S&P 500, sized by implied over realised variance

Draw `draw-1224154721`: a revise draw for `put-write-variance-premium`, a weekly strategy in the options market. I commit this thesis before any test.

## In brief

- **Claim:** A put seller should cut the position in proportion to the shortfall of implied variance under realised variance, not sell it all.
- **Rule:** Each week, hold `CBOE-PUT` at min(1, VIX² / RV²), with RV from SPY's last 21 daily returns, and bills for the rest.
- **Result:** Sharpe +0.54 against CBOE-PUT's +0.51 from 2007 to 2026, with a drawdown of 34% against 37%; candidate.

## The claim

Each week, hold `CBOE-PUT` (Treasury bills with a one-month at-the-money S&P 500 put sold each month) at a share of min(1, VIX² / RV²). RV is `SPY`'s realised volatility over 21 trading days, in the VIX's units. Three-month Treasury bills hold the rest. The rule should earn a higher net Sharpe ratio than `CBOE-PUT` held, in daily and in monthly returns. It should also have a smaller maximum drawdown than the parent's gate.

## The mechanism

`put-write-variance-premium` held all of `CBOE-PUT` while the VIX was above realised volatility, and none of it otherwise. It reached `candidate` and failed three checks. Its monthly Sharpe ratio was 0.018 below that of `CBOE-PUT` held (p = 0.61). Its timing was at the 79th percentile of random timing with the same exposure (p = 0.21). StepM did not reject a zero alpha.

**What failed there.** I computed these figures from the parent's record, before I wrote this thesis:

- The gate left the market 66 times, on 851 days. `CBOE-PUT` rose in 48 of the 66 exits.
- On the days out, `CBOE-PUT` earned 0.4% a year over bills, with a standard error of 9.4%. On the days in, it earned 7.1%, with a standard error of 3.2%.
- The gate avoided falls of 14% and 11% in the autumn of 2008, and of 11% in late 2018. It also missed a rise of 17% from March to May 2020.

So the premium was near zero on the days out, and not clearly negative. The gate treats a VIX just under realised volatility as it treats a VIX at half of it. The first is a small shortfall in pay, and the gate still sells the whole position.

**The revision.** A put seller is paid implied variance and pays out realised variance. An investor with a fixed appetite for risk holds a share in proportion to pay over risk. The option market's own price of variance, VIX², is the pay. The variance of the last month, RV², is the estimate of the risk. So the share is VIX² / RV², with a cap at 1.

- `put-write-variance-managed` used a fixed target, 0.10² / σ². It cut the position after every fall, also when the premium had risen as much as the risk. Here the target rises with the VIX, so the share stays at 1 while the premium is positive.
- `put-write-variance-premium` sold everything at a small shortfall. Here a VIX 5% under realised volatility gives a share of 0.90, and a VIX at half of it gives 0.25.

The other side of the trade is the investor who buys puts as insurance, and pays more than their fair value for it.

**The case against the rule.** The rule holds part of the position in a crash, where the gate held none. So the drawdown can be deeper than the parent's. A sudden fall also starts while the VIX is above realised volatility, and then the share is 1. The rule and the gate are the same on about 83% of days, so the two results can't differ by much.

## The sources

- **Bollerslev, T., Tauchen, G. and Zhou, H. (2009).** Expected Stock Returns and Variance Risk Premia. *Review of Financial Studies* 22(11), pp. 4463–4492. Reviewed in `docs/literature/expected-stock-returns-variance-risk-premia.md`. Its sample ends in December 2007 (`sample_end: 2007-12-31`, `published: 2009`). Implied less realised variance predicts stock returns, most strongly at one quarter. The paper tests the S&P 500 and a difference of variances, not a put-writing index and a ratio.
- **Moreira, A. and Muir, T. (2017).** Volatility-Managed Portfolios. *Journal of Finance* 72(4), pp. 1611–1644. Reviewed in `docs/literature/volatility-managed-portfolios.md`. It scales a position by the inverse of its variance in the month before.
- **Cederburg, S., O'Doherty, M. S., Wang, F. and Yan, X. (2020).** On the Performance of Volatility-Managed Portfolios. *Journal of Financial Economics* 138(1), pp. 95–117. Reviewed in `docs/literature/volatility-managed-portfolios-reply.md`. Such scaling helps about as often as it hurts, which is evidence against this rule.

**Hindsight.** I read the results of both earlier members of the family, and the figures above from the parent's record. I also know the results of `put-write-vix-curve` and `put-write-vix-curve-easing`, on the same index. The whole sample was seen before this thesis, so no span of it is a clean test. The family counts this unit as its third trial.

## What the dependency graph says

`CBOE-PUT` has no report in `docs/tickers/`. Neither `registry/graphs/all.json` nor `registry/graphs/suggested-edges.json` has a `CBOE-` ticker. So this thesis uses no edge from the graph.

## The exact rule

- **Ticker:** `CBOE-PUT`. **Reads:** `SPY`, never traded, and FRED's `VIXCLS` as known at each bar.
- **Benchmark:** `CBOE-PUT` bought and held.
- **Family:** `put-write-variance-managed`, trial 3.
- **Rebalance:** weekly, on daily bars.
- **Share:** min(1, VIX² / (`annual_variance` × s²)), where s is the standard deviation of `SPY`'s last `window` daily returns. Bills hold the rest.
- **Parameters:** `window: 21`, as in both earlier members. `annual_variance: 2520000` is 100² × 252, which puts a daily variance in the units of VIX². I tune neither.

## The result expected, and what refutes it

I expect a mean share of about 0.93. I expect a return a little above that of `CBOE-PUT` held, with a volatility between the gate's 11.9% and the benchmark's 13.8%. I do not expect `paper trade`: the gap to the benchmark is probably too small for its test.

The thesis is refuted if any of these is true:

- The monthly Sharpe ratio over bills is at or below that of `CBOE-PUT` held. This is the check that the parent failed.
- The maximum drawdown is not smaller than the parent's 29.7%.
- The timing is not above the parent's 79th percentile of random timing with the same exposure.

## The test

I ran `uv run python scripts/backtest.py put-write-variance-ratio --family` on 2026-12-24, on daily bars from 2007-02-06 to 2026-12-23 (5,003 bars, 239 months). The run charged quoted spreads and the monthly option rolls. All three members of the family now count 3 trials, and the two earlier verdicts stay `candidate`. I changed no parameter after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The deflated Sharpe ratio passes, at 0.987 over 3 trials against the level of 0.95. That check compares the rule with bills. The checks on what the sizing adds fail:

- **Excess after costs and tax:** the monthly Sharpe ratio over bills is 0.013 below that of `CBOE-PUT` held (one-sided p = 0.75).
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Random times with the same exposure:** the rule is at the 70th percentile (p = 0.30). So it does not qualify for the shared pool.

| 2007 to 2026 | This rule | The gate (parent) | Fixed target (first member) | CBOE-PUT held |
| --- | --- | --- | --- | --- |
| Total | +268.1% | +275.4% | +202.4% | +270.3% |
| Return a year | +6.8% | +6.9% | +5.7% | +6.8% |
| Volatility | 13.1% | 11.9% | 8.2% | 13.8% |
| Sharpe ratio | +0.54 | +0.61 | +0.57 | +0.51 |
| Max drawdown | −33.5% | −29.7% | −14.1% | −37.2% |
| Mean exposure | 96% | 83% | 82% | 100% |

The figures of the three rules are net of costs and before UK tax. Only the excess over the benchmark is after UK tax.

- **Factors:** the alpha after the Fama–French five factors and momentum is −0.9% a year (standard error 1.4%).
- **After the source's sample:** from 2008, the harness gives a Sharpe ratio of +0.68 against +0.64. The mean excess is −0.001% a day, so the `after the source` warning fires. These split figures don't subtract the bill rate.

**By span.** These are my own computations from the records' daily returns, over bills, times √252. So their level differs from the table above. They chose nothing in the rule. Each cell gives the Sharpe ratio, then the drawdown.

| Span | This rule | The gate | CBOE-PUT held |
| --- | --- | --- | --- |
| 2007 to 2009 | +0.11, −33.5% | +0.25, −22.4% | +0.06, −37.2% |
| 2010 to 2015 | +0.75, −14.4% | +0.76, −13.5% | +0.74, −14.7% |
| 2016 to 2019 | +0.50, −15.0% | +0.64, −8.1% | +0.55, −15.6% |
| 2020 to 2026 | +0.45, −28.9% | +0.40, −29.7% | +0.47, −28.9% |
| All | +0.44, −33.5% | +0.49, −29.7% | +0.43, −37.2% |

**Did the thesis hold?** No. All three refutations came true. The monthly Sharpe ratio is below that of `CBOE-PUT` held. The drawdown of 33.5% is larger than the parent's 29.7%. The timing fell from the 79th percentile to the 70th.

**Why it failed.** The table groups the days by the rule's share.

| The rule's share | Days | CBOE-PUT over bills, a year | Standard error |
| --- | --- | --- | --- |
| At the cap | 4,152 | +7.1% | 3.2% |
| 0.8 to 1 | 424 | +4.8% | 13.9% |
| 0.5 to 0.8 | 328 | −4.4% | 14.1% |
| Below 0.5 | 99 | −2.7% | 28.6% |

- **The cuts were too small to matter.** On the 851 days when the gate held bills, this rule still held 76% on average. So it kept most of the falls of 2008 that the gate avoided. Its results are close to those of `CBOE-PUT` held.
- **The mechanism has weak support at best.** `CBOE-PUT` earned less under a share of 0.8 than above it, as the thesis says. But each row under the cap has a standard error larger than its mean, so the data can't separate them from zero, or from each other.
- **The shortfall is not where the risk is.** The VIX rises with realised volatility in a crash, so VIX² / RV² stays near 1 while both are high. The fixed target of `put-write-variance-managed` has a drawdown of 14.1% because it cuts on the level of variance. This rule removed that level, and the smaller drawdown went with it.

The family now has three sizes from the same two inputs, and none beats `CBOE-PUT` held in monthly returns. A fourth size from the VIX and 21-day variance is unlikely to add evidence.

## What it had to do without

- **Intraday realised variance.** Bollerslev, Tauchen and Zhou (2009) use five-minute returns. This rule uses 21 daily closes, which is a noisier estimate (`cboe-spx-intraday-5m` under `wanted`).
- **Prices before 2007, and a roll cost for each month.** The sample has few large crashes, and `roll_bps` is one mean of 2008 to 2026, so it is too low in a crisis (`cboe-spx-option-chains-1990` under `wanted`).

## Literature

All three sources have their reviews in `docs/literature/`, so this draw opens no literature issue.
