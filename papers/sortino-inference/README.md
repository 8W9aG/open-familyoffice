# Inference for the Sortino Ratio: Intervals, Downside Counts, Differences and Deflation

The Sortino ratio divides a strategy's excess return by its downside deviation, and investors rank strategies by it, yet its sampling error is rarely reported. We measure four 95% confidence intervals for the ratio by Monte Carlo, on daily and monthly returns from Normal, Student t, GARCH and autoregressive processes, at annual ratios from 0 to 3. The delta-method interval that assumes independent returns covered the true ratio 92.8% to 96.5% of the time with independent daily returns, but only 86.6% to 90.2% with an autocorrelation of 0.2. A Newey–West version of the same interval restored 91.7% to 95.2%. With fewer than 10 returns below the target, coverage fell as low as 79.4%, and the misses were one-sided. A paired test of two Sortino ratios held its 5% level, and a deflated Sortino ratio, built as the deflated Sharpe ratio is, promoted the best of 10 or more independent edgeless trials in at most 0.3% of replicates. A threshold from the bootstrapped null distribution of the maximum promoted 4.3% to 6.8% of edgeless searches, 5.6% on average. It found an edge with an annual Sortino ratio of 2 among 10 trials over 10 years in 94.5% of replicates, against 43.6% for the deflated Sortino ratio. On bootstrap samples of six real return series, the Newey–West interval covered 92.5% to 95.5% with daily data, and 86.9% to 92.5% with three years of monthly data. The results suggest a Newey–West error by default, at least 20 returns below the target, and a null-maximum threshold for a search.

**Status:** Published 2026-11-30. Changes since are in the addenda at the end.

## Introduction

The Sharpe ratio penalises upside and downside volatility alike. Sortino and Price (1994) argued that risk is the chance of falling short of a minimal acceptable return, and that the deviation of returns below that target measures it better. The resulting ratio, the excess return over the target divided by the downside deviation, is now a standard measure of performance. A strategy researcher who reports it, or who selects among strategies by it, needs its sampling error, as for any estimate.

The Sharpe ratio's inference is well developed. Lo (2002) gave its standard error under independent and serially correlated returns. Bailey and López de Prado (2012) built the probabilistic Sharpe ratio on an error that allows for skewness and kurtosis, and Bailey and López de Prado (2014) deflated it for the number of trials that a search ran. Ledoit and Wolf (2008) gave a test for the difference of two Sharpe ratios that allows for heavy tails and autocorrelation. The Sortino ratio has far less. De Capitani (2011) derived its asymptotic variance for independent and for mixing returns, and found that its intervals needed many observations at the high daily ratios that the study used. Four questions remain open. No study measures coverage across the range of real strategies' annual ratios, from 0.5 to 3, or under autocorrelated returns. No study says how many returns below the target an estimate needs. And no study tests a difference of two Sortino ratios, or deflates the ratio for many trials.

This paper answers these questions by simulation, for the project's second research question ([`docs/research-questions.md`](../../docs/research-questions.md), RQ2). The contributions are these:

- A measurement of what the target and the divisor of the downside deviation do to the ratio's value and its precision.
- The coverage of four 95% intervals, two by the delta method and two by a block bootstrap, under four return processes, on one to ten years of daily data and three to ten years of monthly data.
- A minimum count of returns below the target, from the coverage of short monthly samples.
- The size and power of three paired tests for a difference of two Sortino ratios.
- A deflated Sortino ratio, and its rates of false promotion and of detection beside the deflated Sharpe ratio.
- A threshold from the null distribution of the maximum, by a joint bootstrap of the trials, which rejects slightly too often, 5.6% on average, for two to sixteen times the power.
- The four intervals' coverage on bootstrap samples of six real return series, daily and monthly.

## Related work

Sortino and Price (1994) defined the ratio as the return less a minimal acceptable return, over the downside deviation below it. They stressed that the target comes from the investor's goal and must be the same for every asset compared. They did not use sample moments, which they called "seriously flawed", but fitted a three-parameter lognormal. This paper studies the sample estimator, which the project computes and most software reports.

De Capitani (2011) is the work closest to ours. It gives the estimator's asymptotic Normal distribution with a closed-form variance for independent returns, and for stationary mixing returns with Newey–West estimates of the autocovariances. Its simulations found that independent returns needed about 800 observations, and that under GARCH returns with daily Sharpe ratios of 0.25 and 0.5, about 4 and 8 a year, no tested length sufficed. Under GARCH returns at a small daily ratio of 0.05, about 0.8 a year, 400 to 800 observations were enough. Our study takes the variance as given, and asks the questions that its simulations leave open: realistic ratios, autocorrelated returns, the bootstrap, two-sample tests and many trials. We find, consistent with it, that the independent variance is adequate for independent returns at realistic ratios. We extend the study to returns with autocorrelation, where the independent variance fails.

Lo (2002) showed that serial correlation changes how a Sharpe ratio annualises: multiplying a monthly ratio by $\sqrt{12}$ overstated some hedge funds' annual ratios by up to 65%. López de Prado et al. (2026) gave the Sharpe ratio's variance under AR(1) returns. Our AR(1) results for the Sortino ratio point in the same direction. Ledoit and Wolf (2008) tested a difference of two Sharpe ratios with a HAC error and with a studentized block bootstrap. We follow that design for two Sortino ratios, with a stationary bootstrap in place of their circular block bootstrap with a calibrated block length. Bailey and López de Prado (2014) deflated the best Sharpe ratio of many trials against the expected maximum of trials with no skill. We carry that construction over to the Sortino ratio. The calibration of the project's evaluator ([evaluator calibration](../evaluator-calibration/README.md)) found much higher rates for the deflated Sharpe ratio, up to 39%, because its trials held a benchmark with a positive drift. The trials here have a mean of zero. López de Prado et al. (2026) revise the deflated Sharpe ratio to use the spread of the maximum, which we did not test. Schweder and Hjort (2016) warn that a ratio whose denominator is imprecise can have strongly asymmetric confidence sets, and describe the bootstrap-t among their corrections for bias and asymmetry. The Sortino ratio's denominator cannot reach zero, so the nearer case in their book is a ratio of standard deviations. Our results on short samples confirm the asymmetry. The bootstrap-t balanced its misses better, but covered less often.

White (2000) bootstrapped every model's performance jointly, to give the null distribution of the best model's statistic after a search, including functions of means such as the Sharpe ratio. Our null-maximum threshold applies that idea to the best trial's Sortino ratio against zero, with the stationary bootstrap of Politis and Romano (1994). It imposes the null by demeaning each trial, not by recentring the statistic as White does.

## Method

**The ratio.** Let $X_t$ be a strategy's return in period $t$, for $t = 1, \dots, n$, and $k$ a fixed target return per period. With excess returns $Y_t = X_t - k$, the Sortino ratio and its estimator are

$$
\upsilon = \frac{\mu}{\sigma^-}, \qquad \hat\upsilon = \frac{\bar Y}{\hat\sigma^-}, \qquad \hat\sigma^- = \Big(\frac{1}{n} \sum_{t=1}^{n} Y_t^2\, \mathbf{1}\{Y_t \le 0\}\Big)^{1/2},
$$

where $\mu$ is the mean of $Y_t$ and $\sigma^-$ the population downside deviation. The sum runs over all $n$ returns, and returns above the target count as zero. This is the divisor $n$ that De Capitani (2011) uses. Its alternative divides by $n^-$, the count of returns at or below the target, and so measures the deviation of the losing returns only. Unless stated, the target is $k = 0$. A ratio per period becomes an annual ratio when multiplied by $\sqrt{P}$, with $P = 252$ for daily and $P = 12$ for monthly returns. This annualisation is a convention, which is exact only for independent returns. The Sharpe ratio is the mean of $X_t$ less a risk-free rate, here zero, over its standard deviation.

**The intervals.** Each interval has a nominal level of 95%.

- **Delta, i.i.d.** The estimate plus or minus 1.96 standard errors, with De Capitani's (2011) variance for independent returns. This is the error that the project reports.
- **Delta, HAC.** The same, with the long-run variance of the estimator's influence function, which is the variance for mixing returns. The influence function of $\hat\upsilon$ in period $t$ is

  $$
  \psi_t = \frac{Y_t - \mu}{\sigma^-} - \frac{\upsilon}{2 (\sigma^-)^2} \big(D_t - (\sigma^-)^2\big), \qquad D_t = Y_t^2\, \mathbf{1}\{Y_t \le 0\}.
  $$

  Its variance is De Capitani's independent variance. We estimate its long-run variance with Newey–West weights (Newey & West, 1986). The lag count, $\lfloor 4 (n/100)^{2/9} \rfloor$, is a common rule of thumb that the project also uses, and gives 8 lags for 10 years of daily data.
- **Percentile bootstrap.** The 2.5% and 97.5% quantiles of the estimate over 399 draws of the stationary bootstrap (Politis & Romano, 1994). The bootstrap joins blocks of random, geometric length with a mean of $n^{1/3}$ periods, so it keeps short-range dependence.
- **Bootstrap-t.** The same draws, each studentized by its own independent delta error. The interval inverts the quantiles of the studentized draws. Schweder and Hjort (2016) describe this interval among their corrections for bias and asymmetry.

**The return processes.** Each process gives zero-mean shocks with a standard deviation of 1% a day or 4.5% a month. A sample's returns are a mean plus these shocks.

- **Normal:** independent Normal shocks.
- **Student t(5):** independent Student t shocks with 5 degrees of freedom, scaled to the stated deviation. Their excess kurtosis is 6.
- **GARCH(1,1):** shocks with a conditional variance $\sigma_t^2 = \omega + 0.08\, \varepsilon_{t-1}^2 + 0.90\, \sigma_{t-1}^2$ and Normal innovations, after a burn-in of 500 periods (Engle, 2003). The shocks have no autocorrelation, but their squares do.
- **AR(1):** shocks with an autocorrelation of 0.2, as from smoothed prices or a slow signal.

The true ratio of a process depends only on its mean, which we set by bisection so that the annual true ratio is 0, 0.5, 1, 2 or 3. The Normal and AR(1) processes have Normal margins, and a closed form gives their true ratio. For the others we computed it from 4 million draws.

**Replicates and measures.** Each setting has 1,000 replicates, and the choices experiment has 2,000. An interval covers when it contains the true ratio. We also report the median bias of the annual estimate, and the share of misses on each side. A coverage of 95% has a Monte Carlo 95% interval of about 93.6% to 96.4% at 1,000 replicates. Each setting's seed comes from its settings, and Appendix A gives the commands.

**Figures.** The figures are drawn from the recorded results. Figure 1 moves: it adds the years of data one at a time, because its point is how coverage changes as the record grows.

## What do the target and the divisor change?

**Setup.** Normal daily returns over 3 years, with annual Sharpe ratios of 0.5, 1 and 2. We computed four estimators on the same samples: the Sharpe ratio, the Sortino ratio with target 0 and divisor $n$, the same with divisor $n^-$, and the Sortino ratio with a target of 4% a year. For each, we report its spread across replicates, and the years of data after which a 95% interval would, on average, exclude zero.

**Result.** The target and the divisor change the ratio's value far more than its precision (Table 1). With target 0 and divisor $n$, the Sortino ratio of a strategy with an annual Sharpe ratio of 1 was 1.49, because for symmetric returns the downside deviation is close to $\sigma/\sqrt{2}$. Its spread grew in the same proportion, so it needed 4.1 years to clear zero, against 3.7 for the Sharpe ratio. Dividing by $n^-$ gave a ratio of 1.03, close to the Sharpe ratio, and 3.9 years. A target of 4% a year cut the ratio to 1.10, while its spread stayed near 0.87, so it needed 7.2 years.

**Table 1.** Four estimators on 2,000 replicates of 3 years of Normal daily returns, annualised. "Years to clear 0" is $(1.96\, s_1 / \upsilon)^2$, where $s_1$ is the spread scaled to one year.

| Annual Sharpe ratio | Estimator | True value | Mean estimate | Standard deviation | Years for a 95% interval to clear 0 |
| --- | --- | --- | --- | --- | --- |
| 0.5 | Sharpe ratio | 0.50 | 0.51 | 0.58 | 15.3 |
| 0.5 | Sortino, target 0, divisor $n$ | 0.73 | 0.76 | 0.86 | 16.2 |
| 0.5 | Sortino, target 0, divisor $n^-$ | 0.51 | 0.52 | 0.59 | 15.8 |
| 0.5 | Sortino, target 4% a year, divisor $n$ | 0.36 | 0.39 | 0.84 | 64.1 |
| 1 | Sharpe ratio | 1.00 | 0.99 | 0.57 | 3.7 |
| 1 | Sortino, target 0, divisor $n$ | 1.49 | 1.50 | 0.89 | 4.1 |
| 1 | Sortino, target 0, divisor $n^-$ | 1.03 | 1.03 | 0.60 | 3.9 |
| 1 | Sortino, target 4% a year, divisor $n$ | 1.10 | 1.11 | 0.87 | 7.2 |
| 2 | Sharpe ratio | 2.00 | 2.00 | 0.57 | 0.9 |
| 2 | Sortino, target 0, divisor $n$ | 3.13 | 3.16 | 1.00 | 1.2 |
| 2 | Sortino, target 0, divisor $n^-$ | 2.10 | 2.11 | 0.63 | 1.0 |
| 2 | Sortino, target 4% a year, divisor $n$ | 2.70 | 2.73 | 0.97 | 1.5 |

**Reading.** The divisor is a matter of definition, not of inference. The two estimands differ by the factor $\sqrt{P(Y \le 0)}$, which was close to 0.69 here, and they were equally precise relative to their size. A report must state which it uses, because the two numbers differ by about 45% for the same strategy. The target is different, because it moves the numerator. A target above zero lowers the ratio and leaves its noise, so a hurdle of the risk-free rate roughly doubled the record needed for a Sharpe ratio of 1. We keep divisor $n$ and target 0 in what follows, and recommend that each report state both, with the target per period.

## How well do the intervals cover with daily returns?

**Setup.** Each of the four processes, with 1, 3 or 10 years of daily returns, at annual true ratios of 0, 0.5, 1 and 2. Figure 1 and Table 2 show the ratio of 1. Appendix B gives the other ratios through the results file.

**Result.** With independent returns, all four intervals covered close to their level (Figure 1). Over the 36 settings of the Normal, Student t and GARCH processes, the independent delta interval covered 92.8% to 96.5% of the time, and the HAC interval 92.8% to 96.4%. The two bootstrap intervals were a little lower, at 91.9% to 95.5% for the percentile interval and 91.9% to 96.2% for the bootstrap-t. Autocorrelation broke the independent interval. Under the AR(1) process it covered only 86.6% to 90.2%, at every length, whereas the HAC interval covered 91.7% to 95.2% and the bootstraps 90.8% to 95.4%.

![The i.i.d. interval covers as little as 87.2% of the time under AR(1)](media/coverage.svg)

**Figure 1.** The share of 1,000 replicates in which each 95% interval covered the true annual Sortino ratio of 1, against 1, 3 and 10 years of daily returns, for four return processes. The grey line is 95%. The years appear one at a time, and the last frame holds all three.

**Table 2.** Coverage of the four 95% intervals for a true annual Sortino ratio of 1, on daily returns, with the median bias of the annual estimate.

| Process | Years | i.i.d. delta | HAC delta | Percentile | Bootstrap-t | Median bias |
| --- | --- | --- | --- | --- | --- | --- |
| Normal | 1 | 95.0% | 94.8% | 94.3% | 94.6% | -0.06 |
| Normal | 3 | 94.7% | 95.1% | 93.9% | 94.0% | -0.01 |
| Normal | 10 | 95.2% | 94.9% | 94.7% | 94.7% | -0.01 |
| Student t(5) | 1 | 95.1% | 93.8% | 91.9% | 92.3% | +0.14 |
| Student t(5) | 3 | 94.3% | 94.2% | 93.9% | 93.4% | +0.02 |
| Student t(5) | 10 | 93.4% | 93.7% | 93.4% | 92.3% | -0.03 |
| GARCH(1,1) | 1 | 95.6% | 94.8% | 93.9% | 93.4% | +0.18 |
| GARCH(1,1) | 3 | 95.5% | 95.5% | 94.3% | 94.2% | +0.02 |
| GARCH(1,1) | 10 | 94.9% | 94.3% | 93.9% | 93.8% | -0.01 |
| AR(1) | 1 | 89.5% | 93.8% | 92.9% | 92.6% | +0.12 |
| AR(1) | 3 | 87.2% | 93.0% | 92.9% | 91.9% | +0.03 |
| AR(1) | 10 | 90.2% | 94.5% | 94.1% | 94.6% | +0.02 |

**Reading.** The independent variance is enough when returns are independent, even with heavy tails or changing volatility, at the ratios of real strategies. This is consistent with De Capitani's (2011) results. GARCH returns have no autocorrelation, so they do not test the independence assumption, as the project's review of his paper notes ([`sortino-omega-intervals.md`](../../docs/literature/sortino-omega-intervals.md)). Autocorrelation does test it. With an autocorrelation of 0.2, the true long-run variance is about $(1 + \rho)/(1 - \rho) = 1.5$ times the independent one, and the median width of the HAC interval at 10 years was 2.24 against 1.88 for the independent one. Coverage did not improve with length, because more data shrinks both intervals at the same rate. The HAC interval needs no model of the dependence and cost nothing to compute, so it is the safer default.

## How well do they cover with monthly returns?

**Setup.** The same processes with 3 or 10 years of monthly returns, so 36 or 120 observations, at the same ratios.

**Result.** Monthly samples were harder for every interval (Table 3). Over the 16 Normal and Student t settings, the independent delta interval covered 91.5% to 95.9%, and the bootstrap-t 89.6% to 94.0%. The percentile interval was the worst, at 88.0% to 93.5%. The monthly GARCH process, whose persistence of 0.98 a month gives very heavy tails over 10 years, defeated all four: at a ratio of 2 over 120 months they covered 83.3% to 88.8%, with a median bias of +0.31. Under AR(1), the independent interval covered 87.7% to 91.1%, and the HAC interval 89.5% to 94.2%.

**Table 3.** Coverage of the four 95% intervals for a true annual Sortino ratio of 1, on monthly returns, with the mean count of returns at or below the target.

| Process | Months | Below target | i.i.d. delta | HAC delta | Percentile | Bootstrap-t | Median bias |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normal | 36 | 16 | 92.7% | 89.5% | 89.7% | 92.8% | +0.02 |
| Normal | 120 | 52 | 95.9% | 94.8% | 93.2% | 93.5% | -0.02 |
| Student t(5) | 36 | 15 | 91.5% | 90.7% | 89.5% | 90.6% | +0.09 |
| Student t(5) | 120 | 50 | 94.0% | 94.0% | 92.8% | 92.9% | +0.05 |
| GARCH(1,1) | 36 | 15 | 94.8% | 92.5% | 89.2% | 92.4% | +0.22 |
| GARCH(1,1) | 120 | 51 | 91.5% | 90.7% | 87.1% | 88.4% | +0.14 |
| AR(1) | 36 | 16 | 88.8% | 90.2% | 88.3% | 90.7% | +0.08 |
| AR(1) | 120 | 51 | 91.1% | 94.2% | 92.2% | 93.2% | +0.01 |

**Reading.** With 36 monthly returns, the bootstraps' advantage on paper, that they adapt to the data, did not appear. Their draws repeat the few losing months, so their spread is too narrow. The delta interval was closer to its level, but the next section shows that its misses are one-sided.

## How many returns below the target does an estimate need?

**Setup.** Normal and Student t(5) monthly returns, from 12 to 240 months, at annual ratios of 0.5, 1, 2 and 3. A higher ratio leaves fewer returns below the target, so these settings span a mean of 3.6 to 110.6 returns below it.

**Result.** Coverage fell as the count of returns below the target fell (Figure 2, Table 4). Where the mean count was 20 or more, the independent delta interval covered 92.7% to 95.6%, and the bootstrap-t 90.2% to 94.0%. Between 10 and 20 it was 91.5% to 95.1%, and below 10 it was 89.1% to 94.9%, while the bootstrap-t fell as low as 79.4%. The delta interval's misses were nearly all on one side. Below 10 returns under the target, the truth lay above the interval in 7.6% of replicates on average, and below it in 0.2%. With 12 returns the estimate had no finite value in up to 1% of replicates, because no return fell below the target.

![With under 10 returns below the target, coverage falls as low as 79.4%](media/downside.svg)

**Figure 2.** Each dot is one setting of 1,000 replicates of monthly returns: its mean count of returns at or below the target, on a log scale, against the coverage of the independent delta interval and the bootstrap-t interval. The vertical line marks 10 returns, and the horizontal line 95%.

**Table 4.** Coverage on short monthly samples for annual ratios of 1 and 3, with the share of replicates in which the truth lay above or below each interval, and the median bias.

| Process | Months | Annual ratio | Below target | i.i.d. delta | Truth above / below it | Bootstrap-t | Truth above / below it | Median bias |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Normal | 12 | 1 | 5.2 | 91.7% | 7.9% / 0.0% | 92.6% | 2.2% / 4.8% | +0.16 |
| Normal | 12 | 3 | 4.0 | 89.9% | 9.3% / 0.1% | 84.5% | 3.7% / 11.1% | +0.35 |
| Normal | 24 | 1 | 10.4 | 93.1% | 6.7% / 0.2% | 90.3% | 4.9% / 4.8% | +0.01 |
| Normal | 24 | 3 | 8.1 | 93.4% | 6.2% / 0.4% | 90.4% | 4.1% / 5.5% | +0.21 |
| Normal | 36 | 1 | 15.3 | 95.1% | 4.5% / 0.4% | 92.9% | 3.2% / 3.9% | +0.05 |
| Normal | 36 | 3 | 12.0 | 94.0% | 5.4% / 0.6% | 93.0% | 4.0% / 3.0% | +0.20 |
| Normal | 60 | 1 | 25.9 | 94.5% | 4.7% / 0.8% | 93.0% | 3.2% / 3.8% | -0.03 |
| Normal | 60 | 3 | 20.2 | 94.3% | 4.8% / 0.9% | 93.3% | 3.4% / 3.3% | +0.00 |
| Normal | 120 | 1 | 51.6 | 93.9% | 4.6% / 1.5% | 92.6% | 3.7% / 3.7% | +0.00 |
| Normal | 120 | 3 | 40.4 | 95.6% | 3.7% / 0.7% | 94.0% | 3.4% / 2.6% | +0.00 |
| Normal | 240 | 1 | 103.4 | 95.0% | 3.3% / 1.7% | 93.1% | 2.9% / 4.0% | -0.01 |
| Normal | 240 | 3 | 80.8 | 95.1% | 3.6% / 1.3% | 93.5% | 3.5% / 3.0% | +0.02 |
| Student t(5) | 12 | 1 | 4.9 | 91.1% | 8.7% / 0.1% | 89.7% | 4.3% / 5.9% | +0.35 |
| Student t(5) | 12 | 3 | 3.6 | 90.9% | 8.1% / 0.0% | 79.4% | 5.0% / 14.6% | +0.78 |
| Student t(5) | 24 | 1 | 9.9 | 93.5% | 6.0% / 0.5% | 91.5% | 3.9% / 4.6% | +0.09 |
| Student t(5) | 24 | 3 | 7.1 | 93.3% | 5.8% / 0.9% | 88.5% | 4.2% / 7.3% | +0.54 |
| Student t(5) | 36 | 1 | 14.8 | 93.2% | 6.1% / 0.7% | 91.0% | 4.1% / 4.9% | +0.01 |
| Student t(5) | 36 | 3 | 10.6 | 92.3% | 6.1% / 1.6% | 88.0% | 4.9% / 7.1% | +0.49 |
| Student t(5) | 60 | 1 | 25.0 | 94.4% | 4.9% / 0.7% | 93.1% | 3.4% / 3.5% | +0.08 |
| Student t(5) | 60 | 3 | 17.9 | 94.0% | 4.5% / 1.5% | 89.1% | 4.2% / 6.7% | +0.30 |
| Student t(5) | 120 | 1 | 49.8 | 94.0% | 4.6% / 1.4% | 92.6% | 3.1% / 4.3% | +0.00 |
| Student t(5) | 120 | 3 | 35.7 | 92.7% | 4.3% / 3.0% | 90.5% | 3.4% / 6.1% | +0.13 |
| Student t(5) | 240 | 1 | 99.3 | 94.3% | 4.1% / 1.6% | 93.1% | 2.8% / 4.1% | +0.01 |
| Student t(5) | 240 | 3 | 71.5 | 93.9% | 3.6% / 2.5% | 92.6% | 2.9% / 4.5% | +0.08 |

**Reading.** The asymmetry is the one that Schweder and Hjort (2016) warn of for ratios with an imprecise denominator. When few returns fall below the target, a sample with a low downside deviation gives both a high ratio and a small error, while a sample with one bad month gives a low ratio and a large error. The symmetric interval then sits too low. For a test of skill this is the safe side: where fewer than 20 returns fell below the target, the truth lay below the delta interval in at most 1.6% of replicates, against a nominal 2.5%. The upper bound is the one that misleads, and the median bias of up to +0.78 a year with 12 months shows how far a short record overstates the ratio. We therefore suggest at least 20 returns at or below the target before a report gives an interval, which is about 3 to 5 years of monthly data for a good strategy, and a month or two of daily data.

## Can two Sortino ratios be compared?

**Setup.** Two strategies observed on the same days. In the first pair, one has Normal shocks and the other Student t(5) shocks, sharing a Normal part with correlation 0.5 or 0.9. In the second pair, both follow GARCH(1,1) with one shared conditional variance. The second strategy's annual ratio is 1. The first's is 1 under the null, or 1.5 under the alternative. Each record has 3 or 10 years of daily returns. Three tests reject equality at 5%. The first two use the delta method on the difference of the two influence functions, with the independent or the HAC variance, as Ledoit and Wolf (2008) do for the Sharpe ratio. The third is a paired stationary bootstrap of the studentized difference.

**Result.** All three tests held their level (Table 5). Under the null they rejected in 3.5% to 5.1% (independent delta), 3.6% to 5.8% (HAC) and 4.1% to 6.3% (bootstrap) of replicates. Power was low. The tests found a gap of 0.5 a year in 8.4% to 19.6% of replicates when the two strategies' returns correlated at about 0.5, and in 39.1% to 64.9% over 10 years when they correlated at 0.83 to 0.9.

**Table 5.** The rejection rates of the three tests at 5%, with 95% intervals. "Gap" is the first strategy's annual ratio less the second's.

| Pair | Shock correlation | Return correlation | Years | Gap | i.i.d. delta | HAC delta | Bootstrap-t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normal and t(5) | 0.5 | 0.46 | 3 | 0 | 4.8% (3.6%–6.3%) | 5.8% (4.5%–7.4%) | 6.3% (5.0%–8.0%) |
| Normal and t(5) | 0.5 | 0.46 | 3 | 0.5 | 8.4% (6.8%–10.3%) | 8.9% (7.3%–10.8%) | 10.5% (8.8%–12.6%) |
| Normal and t(5) | 0.5 | 0.46 | 10 | 0 | 4.6% (3.5%–6.1%) | 5.2% (4.0%–6.8%) | 6.2% (4.9%–7.9%) |
| Normal and t(5) | 0.5 | 0.46 | 10 | 0.5 | 18.3% (16.0%–20.8%) | 18.9% (16.6%–21.4%) | 19.6% (17.3%–22.2%) |
| Normal and t(5) | 0.9 | 0.83 | 3 | 0 | 5.1% (3.9%–6.6%) | 5.1% (3.9%–6.6%) | 5.8% (4.5%–7.4%) |
| Normal and t(5) | 0.9 | 0.83 | 3 | 0.5 | 15.3% (13.2%–17.7%) | 15.9% (13.8%–18.3%) | 16.9% (14.7%–19.4%) |
| Normal and t(5) | 0.9 | 0.83 | 10 | 0 | 4.2% (3.1%–5.6%) | 4.3% (3.2%–5.7%) | 4.2% (3.1%–5.6%) |
| Normal and t(5) | 0.9 | 0.83 | 10 | 0.5 | 39.2% (36.2%–42.3%) | 39.1% (36.1%–42.2%) | 39.7% (36.7%–42.8%) |
| two GARCH | 0.5 | 0.50 | 3 | 0 | 4.4% (3.3%–5.9%) | 4.7% (3.5%–6.2%) | 5.1% (3.9%–6.6%) |
| two GARCH | 0.5 | 0.50 | 3 | 0.5 | 9.2% (7.6%–11.2%) | 9.4% (7.7%–11.4%) | 10.0% (8.3%–12.0%) |
| two GARCH | 0.5 | 0.50 | 10 | 0 | 4.8% (3.6%–6.3%) | 4.7% (3.5%–6.2%) | 4.9% (3.7%–6.4%) |
| two GARCH | 0.5 | 0.50 | 10 | 0.5 | 16.2% (14.1%–18.6%) | 17.4% (15.2%–19.9%) | 17.5% (15.3%–20.0%) |
| two GARCH | 0.9 | 0.90 | 3 | 0 | 3.9% (2.9%–5.3%) | 4.2% (3.1%–5.6%) | 4.8% (3.6%–6.3%) |
| two GARCH | 0.9 | 0.90 | 3 | 0.5 | 24.7% (22.1%–27.5%) | 24.8% (22.2%–27.6%) | 27.1% (24.4%–29.9%) |
| two GARCH | 0.9 | 0.90 | 10 | 0 | 3.5% (2.5%–4.8%) | 3.6% (2.6%–4.9%) | 4.1% (3.0%–5.5%) |
| two GARCH | 0.9 | 0.90 | 10 | 0.5 | 63.3% (60.3%–66.2%) | 62.7% (59.7%–65.6%) | 64.9% (61.9%–67.8%) |

**Reading.** The difference test works because the two estimates share their noise, and the paired influence function removes it. Correlation gives the test its power. The tests found a gap of 0.5 between two strategies that correlate at 0.9 in 15.3% to 27.1% of replicates after 3 years. That is about as often as between strategies that correlate at 0.5 after 10 years (16.2% to 19.6%). Between unrelated strategies, a gap of 0.5 in the Sortino ratio cannot be shown in any record that a researcher is likely to have.

## Can the Sortino ratio be deflated for many trials?

**Setup.** A search runs $N$ trials of 2, 10, 50 or 200 strategies with no edge, on the same 3 or 10 years of daily returns, and selects the one with the highest Sortino ratio. The trials' shocks are independent, or share a common part with a correlation of 0.5. We define the deflated Sortino ratio by analogy with the deflated Sharpe ratio (Bailey & López de Prado, 2014):

$$
\mathrm{DSoR} = \Phi\!\left(\frac{\hat\upsilon_{\max} - \upsilon_0}{\widehat{\mathrm{se}}(\hat\upsilon_{\max})}\right), \qquad \upsilon_0 = \sqrt{V} \Big((1 - \gamma)\, \Phi^{-1}\big(1 - \tfrac{1}{N}\big) + \gamma\, \Phi^{-1}\big(1 - \tfrac{1}{N e}\big)\Big),
$$

where $\Phi$ is the standard Normal distribution function, $V$ the variance of the $N$ trials' estimated Sortino ratios, $\gamma$ the Euler–Mascheroni constant, and the error is the independent or the HAC delta error of the selected trial. The rule promotes a trial when DSoR is at least 0.95. The undeflated rule sets $\upsilon_0 = 0$. We compute the deflated Sharpe ratio (DSR) on the same trials, selecting by their Sharpe ratio, with the project's own implementation. For power, one of 10 or 50 trials has an annual Sortino ratio of 1 or 2. A rule finds it when the rule selects and promotes it.

**Result.** Without deflation, the best of 10 independent trials scored 0.95 or more in 34.7% to 37.8% of replicates, and the best of 200 in 99.8% to 100% (Figure 3). Deflation removed this. With independent trials, the deflated Sortino ratio promoted the best trial in at most 1.4% of replicates at $N = 2$, and at most 0.3% for 10 or more trials, whatever the process. With correlated trials it promoted at most 3.8%. The DSR's rates were within one or two points of these in every setting (Table 6). Power was low for both (Table 7). The deflated Sortino ratio found an edge with an annual Sortino ratio of 2, about a Sharpe ratio of 1.3, in 43.6% of replicates among 10 trials over 10 years, and in 1.8% over 3 years. The DSR found it in 47.3% and 3.2%.

![Deflated, the best of N edgeless trials passes at most 3.8% of the time](media/deflated.svg)

**Figure 3.** The share of 1,000 replicates in which the best of $N$ trials with no edge scored at least 0.95, over 10 years of daily returns. The rules are the undeflated Sortino ratio, the deflated Sortino ratio with the independent error, and the DSR. The grey line is 5%.

**Table 6.** The share of replicates in which each rule promoted the best of $N$ trials with no edge.

| Process | Trial correlation | N | Years | Undeflated | Deflated Sortino | Deflated Sortino, HAC | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normal | 0 | 2 | 3 | 7.9% | 1.0% | 1.0% | 1.3% |
| Normal | 0 | 2 | 10 | 8.2% | 1.2% | 1.6% | 1.8% |
| Normal | 0 | 10 | 3 | 36.6% | 0.0% | 0.0% | 0.0% |
| Normal | 0 | 10 | 10 | 36.2% | 0.0% | 0.1% | 0.1% |
| Normal | 0 | 50 | 3 | 88.1% | 0.0% | 0.0% | 0.0% |
| Normal | 0 | 50 | 10 | 90.4% | 0.1% | 0.1% | 0.1% |
| Normal | 0 | 200 | 3 | 99.8% | 0.0% | 0.0% | 0.0% |
| Normal | 0 | 200 | 10 | 100.0% | 0.0% | 0.0% | 0.0% |
| Normal | 0.5 | 2 | 3 | 9.1% | 3.8% | 4.2% | 5.3% |
| Normal | 0.5 | 2 | 10 | 8.3% | 3.8% | 4.0% | 4.5% |
| Normal | 0.5 | 10 | 3 | 21.1% | 0.6% | 0.9% | 1.2% |
| Normal | 0.5 | 10 | 10 | 21.4% | 1.0% | 0.9% | 1.4% |
| Normal | 0.5 | 50 | 3 | 44.4% | 0.9% | 0.7% | 1.1% |
| Normal | 0.5 | 50 | 10 | 46.6% | 1.5% | 1.7% | 2.3% |
| Normal | 0.5 | 200 | 3 | 61.9% | 0.9% | 0.8% | 1.0% |
| Normal | 0.5 | 200 | 10 | 61.1% | 1.5% | 1.3% | 1.5% |
| Student t(5) | 0 | 2 | 3 | 7.9% | 1.3% | 1.5% | 2.5% |
| Student t(5) | 0 | 2 | 10 | 8.7% | 1.3% | 1.3% | 1.9% |
| Student t(5) | 0 | 10 | 3 | 34.8% | 0.0% | 0.0% | 0.0% |
| Student t(5) | 0 | 10 | 10 | 34.7% | 0.0% | 0.0% | 0.0% |
| Student t(5) | 0 | 50 | 3 | 84.2% | 0.0% | 0.0% | 0.0% |
| Student t(5) | 0 | 50 | 10 | 89.1% | 0.1% | 0.1% | 0.1% |
| Student t(5) | 0 | 200 | 3 | 99.8% | 0.3% | 0.1% | 0.1% |
| Student t(5) | 0 | 200 | 10 | 100.0% | 0.2% | 0.2% | 0.2% |
| GARCH(1,1) | 0 | 2 | 3 | 7.0% | 1.2% | 1.4% | 2.0% |
| GARCH(1,1) | 0 | 2 | 10 | 9.1% | 1.4% | 1.4% | 1.5% |
| GARCH(1,1) | 0 | 10 | 3 | 35.4% | 0.0% | 0.0% | 0.0% |
| GARCH(1,1) | 0 | 10 | 10 | 37.8% | 0.1% | 0.1% | 0.1% |
| GARCH(1,1) | 0 | 50 | 3 | 87.6% | 0.0% | 0.0% | 0.0% |
| GARCH(1,1) | 0 | 50 | 10 | 89.7% | 0.2% | 0.3% | 0.2% |
| GARCH(1,1) | 0 | 200 | 3 | 100.0% | 0.0% | 0.0% | 0.0% |
| GARCH(1,1) | 0 | 200 | 10 | 99.9% | 0.1% | 0.1% | 0.0% |

**Table 7.** The share of replicates in which each rule selected and promoted the one trial with an edge.

| Annual Sortino ratio of the edge | N | Years | Deflated Sortino | Deflated Sortino, HAC | DSR |
| --- | --- | --- | --- | --- | --- |
| 1 | 10 | 3 | 0.2% | 0.3% | 0.4% |
| 1 | 10 | 10 | 2.3% | 2.6% | 3.1% |
| 1 | 50 | 3 | 0.1% | 0.1% | 0.1% |
| 1 | 50 | 10 | 1.8% | 1.9% | 1.8% |
| 2 | 10 | 3 | 1.8% | 1.8% | 3.2% |
| 2 | 10 | 10 | 43.6% | 43.9% | 47.3% |
| 2 | 50 | 3 | 2.7% | 3.2% | 2.8% |
| 2 | 50 | 10 | 49.1% | 49.4% | 48.4% |

**Reading.** The construction carries over to the Sortino ratio without change, and behaves as the DSR does: it is safe, and it is strict. It is strict because the expected maximum sets the threshold, while the test's error is the selected trial's own error, not the spread of the maximum. The maximum of many trials varies less than one trial does, so a best trial must beat the expected maximum by more than chance would let it. López de Prado et al. (2026) revise the DSR to use the deviation of the maximum, which we did not test. The next section tests a different answer: a threshold from the maximum's own null distribution. With correlated trials the cross-sectional variance $V$ shrinks, and so does the threshold, which is why the rate rose to 3.8%. The edge itself inflates $V$ when it is one of only 10 trials, which may explain why power was a little lower with 10 trials than with 50.

## Does a threshold from the maximum's null distribution hold its level?

**Setup.** The deflated ratios of the last section compare the best trial with the expected maximum, then demand 1.645 standard errors of that one trial on top. A direct alternative tests the best trial against the distribution of the maximum itself, under a null of no edge. We build that distribution by a joint bootstrap, as White (2000) does for a search's best model. Each trial is demeaned, so that none has an edge. Then 199 draws of the stationary bootstrap each pick the same days from every trial, so the trials keep their correlation and each its own dependence. Each draw gives the largest Sortino ratio among the $N$ trials, and the largest Sharpe ratio. The rule promotes the best trial when its ratio exceeds the 95th percentile of the draws' maxima. We run it on the trials of the deflation experiment: Normal shocks, independent or correlated at 0.5, and independent GARCH(1,1) shocks, with 10 or 50 trials over 3 or 10 years, and the same power settings with one edge.

**Result.** With no edge, the null-maximum rule promoted the best trial in 4.3% to 6.8% of replicates for the Sortino ratio, and 4.2% to 6.9% for the Sharpe ratio (Table 8). The deflated Sortino ratio promoted 0.0% to 1.5% of the time on the same settings. The rates averaged 5.6% over the twelve settings, 671 of 12,000, and two had Wilson intervals wholly above 5%: 6.4% for 10 independent Normal trials over 10 years, and 6.8% for 50 over 3 years. Its power was higher by about two to sixteen times, though at a size near 5.6% rather than near 0, so the comparison is not adjusted for size (Table 9, Figure 4). Among 10 trials over 10 years it found an edge with an annual Sortino ratio of 2 in 94.5% of replicates, against 43.6% for the deflated Sortino ratio and 47.3% for the DSR. An edge with a ratio of 1 went from 2.3% to 36.5%. The Sharpe and Sortino versions of the rule were within 0.6 points of each other in every setting.

![A null-maximum threshold stays near its level, at most 6.4%, and finds more edges](media/maxnull.svg)

**Figure 4.** The share of 1,000 replicates in which each rule promoted the best of $N$ trials, over 10 years of daily returns: three settings with no edge, and one with an edge of an annual Sortino ratio of 2. The rules are the deflated Sortino ratio, the DSR, and the null-maximum threshold for the Sortino and the Sharpe ratio. The grey line is 5%.

**Table 8.** The share of replicates in which each rule promoted the best of $N$ trials with no edge. The deflated columns repeat Table 6.

| Process | Trial correlation | N | Years | Null maximum, Sortino | Null maximum, Sharpe | Deflated Sortino | DSR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normal | 0 | 10 | 3 | 5.7% | 5.9% | 0.0% | 0.0% |
| Normal | 0 | 10 | 10 | 6.4% | 6.2% | 0.0% | 0.1% |
| Normal | 0 | 50 | 3 | 6.8% | 6.9% | 0.0% | 0.0% |
| Normal | 0 | 50 | 10 | 5.1% | 5.0% | 0.1% | 0.1% |
| Normal | 0.5 | 10 | 3 | 5.5% | 5.5% | 0.6% | 1.2% |
| Normal | 0.5 | 10 | 10 | 4.8% | 4.9% | 1.0% | 1.4% |
| Normal | 0.5 | 50 | 3 | 6.2% | 6.1% | 0.9% | 1.1% |
| Normal | 0.5 | 50 | 10 | 6.0% | 6.0% | 1.5% | 2.3% |
| GARCH(1,1) | 0 | 10 | 3 | 5.9% | 5.8% | 0.0% | 0.0% |
| GARCH(1,1) | 0 | 10 | 10 | 5.6% | 5.7% | 0.1% | 0.1% |
| GARCH(1,1) | 0 | 50 | 3 | 4.8% | 4.2% | 0.0% | 0.0% |
| GARCH(1,1) | 0 | 50 | 10 | 4.3% | 4.4% | 0.2% | 0.2% |

**Table 9.** The share of replicates in which each rule selected and promoted the one trial with an edge, with Normal shocks. The deflated columns repeat Table 7.

| Annual Sortino ratio of the edge | N | Years | Null maximum, Sortino | Null maximum, Sharpe | Deflated Sortino | DSR |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | 3 | 8.1% | 7.9% | 0.2% | 0.4% |
| 1 | 10 | 10 | 36.5% | 36.7% | 2.3% | 3.1% |
| 1 | 50 | 3 | 2.7% | 2.3% | 0.1% | 0.1% |
| 1 | 50 | 10 | 16.8% | 17.0% | 1.8% | 1.8% |
| 2 | 10 | 3 | 40.3% | 40.6% | 1.8% | 3.2% |
| 2 | 10 | 10 | 94.5% | 94.5% | 43.6% | 47.3% |
| 2 | 50 | 3 | 20.3% | 20.2% | 2.7% | 2.8% |
| 2 | 50 | 10 | 87.0% | 87.0% | 49.1% | 48.4% |

**Reading.** The null-maximum rule asks the question that a search raises: is the best result better than the best of $N$ results with no edge would be? So its rate stays near 5%, though slightly above it on average, including with correlated trials, and with no effective count of trials to estimate. The joint draws carry the correlation for it. The deflated ratios are strict because they count the search twice, once in the threshold and again in a single trial's error. The cost of the rule is computational, 199 evaluations of all $N$ trials for each test. The small excess over 5% is more likely the bootstrap's own error for a maximum than the number of draws, which costs power rather than size. The rule needs every trial's returns on common days, which a ledger of trials (#7) would have to keep.

## Do the intervals cover on real returns?

**Setup.** The coverage results above come from four synthetic processes. To test them on real tails and short-range dependence, we take the daily total returns of six series from Yahoo Finance's adjusted closes. The series are SPY (US large stocks), TLT (long Treasuries), GLD (gold), EEM (emerging-market stocks), HYG (high-yield bonds) and BTC-USD (bitcoin). The window runs to the end of 2025, from 2006, 2008 for HYG, and 2015 for bitcoin. We also compound each series into blocks of 21 days, about a month. Each replicate draws a sample of 3 or 10 years from the series with the stationary bootstrap. Each day is drawn with equal chance, so the true ratio of the population is the full series' own ratio at a target of 0. The mean block is the cube root of the series' length, about 17 days or 6 months, so dependence longer than that is broken, and regimes are not tested. We then score the four intervals of the Method on 1,000 such samples. Bitcoin trades every day, but we treat it as the others, at 252 days a year, so its daily samples span about 2.1 and 6.9 calendar years, and its 21-day blocks are three weeks. This changes its labels and its annual ratio, not its coverage. The registry's strategies have no stored return series yet (#878), so these instruments stand in for strategies' returns.

**Result.** On daily samples, the HAC interval covered 92.5% to 95.5% of the time, and the bootstraps 91.4% to 94.4% (Table 10, Figure 5). The i.i.d. interval covered between 92.8% and 97.6%: it was wide on three of the six series, SPY, TLT and EEM, and significantly narrow only on bitcoin's 3-year samples. On monthly samples coverage fell. With 3 years of months, the i.i.d. interval covered 88.3% to 93.7%, the HAC interval 86.9% to 92.5% and the percentile bootstrap 84.6% to 92.4%. Bitcoin was the worst series for the delta intervals, and SPY for the bootstraps. With 10 years of months, every interval covered at least 87.2%, and the delta intervals at least 91.0%.

![On real returns the i.i.d. interval covers as little as 88.3%, on BTC-USD](media/real.svg)

**Figure 5.** The share of 1,000 bootstrap samples of each series whose 95% interval covered the series' own Sortino ratio, for samples of 3 and 10 years of daily and of 21-day returns. The grey line is 95%.

**Table 10.** The coverage of each interval on bootstrap samples of six real series, with each series' annual Sortino ratio over its whole window. Bitcoin's ratios are annualised at 252 days a year, as the others' are.

| Series | Returns | Years | Annual ratio | Delta, i.i.d. | Delta, HAC | Percentile | Bootstrap-t |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SPY | daily | 3 | 0.89 | 96.7% | 94.2% | 92.8% | 93.1% |
| SPY | daily | 10 | 0.89 | 97.1% | 94.5% | 93.7% | 93.8% |
| SPY | monthly | 3 | 1.08 | 92.9% | 87.8% | 84.6% | 87.7% |
| SPY | monthly | 10 | 1.08 | 93.2% | 92.5% | 89.4% | 92.3% |
| TLT | daily | 3 | 0.39 | 96.3% | 95.0% | 94.4% | 94.1% |
| TLT | daily | 10 | 0.39 | 96.3% | 94.3% | 93.3% | 93.9% |
| TLT | monthly | 3 | 0.45 | 93.7% | 92.5% | 90.5% | 93.3% |
| TLT | monthly | 10 | 0.45 | 93.8% | 93.4% | 92.7% | 93.5% |
| GLD | daily | 3 | 0.93 | 95.0% | 94.6% | 93.6% | 92.9% |
| GLD | daily | 10 | 0.93 | 95.2% | 95.0% | 94.0% | 94.3% |
| GLD | monthly | 3 | 1.15 | 93.6% | 92.2% | 89.0% | 92.5% |
| GLD | monthly | 10 | 1.15 | 94.4% | 92.0% | 90.9% | 91.4% |
| EEM | daily | 3 | 0.46 | 97.6% | 95.5% | 94.3% | 94.4% |
| EEM | daily | 10 | 0.46 | 97.5% | 94.9% | 94.1% | 94.2% |
| EEM | monthly | 3 | 0.50 | 92.8% | 91.9% | 92.4% | 94.1% |
| EEM | monthly | 10 | 0.50 | 95.7% | 94.1% | 92.3% | 92.6% |
| HYG | daily | 3 | 0.74 | 94.9% | 93.7% | 93.0% | 91.9% |
| HYG | daily | 10 | 0.74 | 93.9% | 92.5% | 92.3% | 91.4% |
| HYG | monthly | 3 | 0.83 | 93.7% | 89.8% | 85.0% | 90.6% |
| HYG | monthly | 10 | 0.83 | 94.6% | 91.0% | 87.2% | 90.9% |
| BTC-USD | daily | 3 | 1.35 | 92.8% | 92.6% | 92.5% | 92.4% |
| BTC-USD | daily | 10 | 1.35 | 93.9% | 94.4% | 94.1% | 94.1% |
| BTC-USD | monthly | 3 | 1.85 | 88.3% | 86.9% | 87.9% | 90.0% |
| BTC-USD | monthly | 10 | 1.85 | 91.2% | 92.0% | 90.4% | 91.0% |

**Reading.** The synthetic results mostly carry over. On daily data the HAC interval is within 2.5 points of its level on every series, as it was for every process. The i.i.d. interval is too wide on three series. One possible cause is a slight negative autocorrelation in their daily returns, the mirror of the AR(1) case, which we did not measure. Short monthly samples are where real returns hurt, probably because 36 months hold few returns below 0, and the downside experiment found coverage falling below about 20 of them. Bitcoin, with the highest ratio, the heaviest tails and the shortest record, was the worst series for the delta intervals. The monthly samples of 10 years draw 120 of only 191 to 239 months, so they overlap heavily and say less than their count suggests.

## Discussion

The results give one answer to each of the research question's parts. For the interval, the delta method is adequate, but only with a variance that allows for autocorrelation. The independent variance is the one that the project and most software report, and it is accurate for independent returns even with heavy tails, but an autocorrelation of 0.2 cut its coverage to about 87% to 90%. The HAC variance costs nothing and lost little where the returns were independent. The two bootstraps were never better than the HAC interval in our settings, and were worse on short monthly samples.

For the sample, the count of returns below the target matters more than the count of returns. Below about 20, coverage falls, the estimate's bias is upward, and the errors are one-sided. A short record of a good strategy, with few losing months, is the case where the Sortino ratio is most attractive to report and least reliable. For comparisons, the paired test holds its level, but needs highly correlated strategies or long records for any power. For many trials, the deflated Sortino ratio guards against selection as well as the DSR does, and is equally strict. A threshold from the null distribution of the maximum gives up a little of that safety, with rates up to 6.8% and 5.6% on average, for two to sixteen times the power. On real returns, the daily results hold, and short monthly records are the weak case, as the downside experiment predicts.

Other explanations deserve a word. The bootstraps may have under-covered because 399 draws are few for tail quantiles, or because the block length of $n^{1/3}$ suits some processes better than others. A data-driven block length could help them. The monthly GARCH process is extreme, with a persistence of 0.98 a month, and real monthly returns are rarely so persistent. The AR(1) coefficient of 0.2 is larger than the autocorrelation of most liquid daily returns, but it is within the range of hedge funds' first-order autocorrelations, which reached 49% (Lo, 2002).

These results agree with the literature where they overlap. De Capitani (2011) found that about 800 independent returns sufficed, and 400 to 800 under GARCH at his small ratio. Our results are consistent with that, and show coverage near 95% from 252 daily returns at realistic ratios. López de Prado et al. (2026) gave a variance for the Sharpe ratio whose leading term grows by a factor of $(1 + \rho)/(1 - \rho)$, and our AR(1) results show a similar effect on the Sortino ratio. Sortino and Price (1994) insisted that the target come from the investor's goal, and our first experiment shows that the choice moves the ratio's value and the record it needs.

## Limitations

- **Synthetic returns, and instruments for strategies.** The main results come from four simulated processes with fixed parameters. The real-returns test uses six instruments, not the registry's strategies, whose return series aren't stored yet (#878). Its truth is each series' own ratio, under the stationary bootstrap's model of its dependence.
- **One autocorrelation.** The AR(1) coefficient is 0.2. A smaller one would hurt the independent interval less, and a larger one more.
- **Few bootstrap draws.** Each bootstrap interval uses 399 draws and a fixed rule for the block length.
- **One deflation, and one null maximum.** The deflated Sortino ratio uses the expected maximum of the 2014 DSR, not the revised DSR. The null-maximum rule uses 199 draws, and its rates averaged 5.6%, with two of its twelve significantly above 5%. Hansen (2005) found that White's approach loses power when a search holds many poor trials, which a ledger of variants will. We did not test his correction.
- **No Omega ratio.** De Capitani's (2011) Omega interval needs only two moments, and could be steadier than the Sortino interval when few returns fall below the target. We did not test it.
- **A thousand replicates.** A coverage of 95% has a Monte Carlo interval of about $\pm 1.4$ points, so differences of one point between intervals are not resolved.
- **The independent delta error inside the bootstrap-t.** A HAC error inside each draw could improve the bootstrap-t under autocorrelation.

## Conclusion

The Sortino ratio can be given a reliable interval, if the error allows for autocorrelation and the record holds at least about 20 returns below the target. Under those conditions, a delta-method interval with a Newey–West variance covered close to its level for every process we tested on daily data. Two Sortino ratios can be compared with a paired test that holds its level. The best of many trials can be deflated as the Sharpe ratio is, safely but with little power, or tested against a bootstrapped null of the maximum, which rejected slightly too often but had two to sixteen times the power. On real return series, the Newey–West interval kept close to its level with daily data, and all four intervals under-covered with three years of monthly data. The project should report the HAC error beside the independent one, flag short downside records, and state the target and divisor with each ratio (#709). It should also consider the null-maximum threshold for its searches, which needs each trial's returns on common days (#7).

## References

- Bailey, D. H., & López de Prado, M. (2012). *The Sharpe ratio efficient frontier*. Journal of Risk, 15(2), 3–44. [SSRN 1821643](https://ssrn.com/abstract=1821643).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- De Capitani, L. (2011). *Interval estimation for the Sortino ratio and the Omega ratio*. Working paper, Rapporto n. 222, University of Milano-Bicocca. A journal version appeared in Communications in Statistics – Simulation and Computation, 43(6), 2014, which we did not read. [BOA repository](https://boa.unimib.it/retrieve/e39773b1-82d2-35a3-e053-3a05fe0aac26/Interval_Estimation_for_the_Sortino_Ratio_and_the_Omega_Ratio.pdf).
- Engle, R. F. (2003). *Risk and volatility: Econometric models and financial practice*. Nobel lecture. [nobelprize.org](https://www.nobelprize.org/uploads/2018/06/engle-lecture.pdf).
- Hansen, P. R. (2005). *A test for superior predictive ability*. Journal of Business & Economic Statistics, 23(4). [doi.org/10.1198/073500105000000063](https://doi.org/10.1198/073500105000000063).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M., Lipton, A., & Zoonekynd, V. (2026). *How to use the Sharpe ratio*. ADIA Lab Research Paper Series, No. 19, version of 7 March 2026. [SSRN 5520741](https://ssrn.com/abstract=5520741).
- Newey, W. K., & West, K. D. (1986). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. NBER Technical Working Paper 55. Published in Econometrica, 55(3), 1987. [nber.org](https://www.nber.org/papers/t0055).
- Politis, D. N., & Romano, J. P. (1994). *The stationary bootstrap*. Journal of the American Statistical Association, 89(428), 1303–1313. [doi.org/10.1080/01621459.1994.10476870](https://doi.org/10.1080/01621459.1994.10476870).
- Schweder, T., & Hjort, N. L. (2016). *Confidence, likelihood, probability: Statistical inference with confidence distributions*. Cambridge University Press. [doi.org/10.1017/CBO9781139046671](https://doi.org/10.1017/CBO9781139046671).
- Sortino, F. A., & Price, L. N. (1994). *Performance measurement in a downside risk framework*. The Journal of Investing, 3(3), 59–64. [doi.org/10.3905/joi.3.3.59](https://doi.org/10.3905/joi.3.3.59).
- White, H. (2000). *A reality check for data snooping*. Econometrica, 68(5), 1097–1126. [doi.org/10.1111/1468-0262.00152](https://doi.org/10.1111/1468-0262.00152).

## Appendices

### Appendix A: Reproduce

The simulation and the figures run from the repository's root:

```bash
uv run python scripts/sortino_experiments.py   # papers/sortino-inference/results.jsonl
uv run python scripts/paper_figures.py         # papers/sortino-inference/media/*.svg
```

The run took about 18 minutes on 8 processes, and the follow-up's two experiments 23 minutes more. To run only those, and keep the file's other lines:

```bash
uv run python scripts/sortino_experiments.py maxnull real
```

The follow-up's code is in `scripts/sortino_followup.py`, tested by `tests/test_sortino_followup.py`. The real-returns experiment reads Yahoo Finance's daily adjusted closes through the `yfinance` package, over the fixed window in `SERIES` and `END`, and caches them outside the repository. Yahoo may revise past adjusted closes, so a later run can differ slightly. The prices are never committed, and only the derived ratios and coverages are in the results file. Each setting's seed is the CRC-32 of its settings as JSON, so every run gives the same results. The estimators are in `scripts/sortino_inference.py`, and `tests/test_sortino_inference.py` tests them against `open_familyoffice.metrics.sortino`. The DSR comes from `open_familyoffice.metrics.dsr`.

### Appendix B: The results file

Each line of `results.jsonl` is one setting. For the coverage and downside experiments it holds, for each interval, the coverage with its Wilson 95% interval, the shares of misses above and below, and the median width. It also holds the mean count of returns at or below the target, the mean and median bias, and the share of samples with no finite ratio. The settings at annual ratios of 0, 0.5 and 2 that the tables leave out are there. A `maxnull` line holds each rule's share of promotions with its Wilson interval, and its share of finds when the setting has an edge. A `real` line holds the series' length, its annual ratio over the window, and each interval's coverage with its Wilson interval.

### Appendix C: Who did the work

An agent of the project (Claude Opus 5.5) designed the experiments, wrote the simulation and the figures, and wrote this paper. A second agent, which did not write it, reviewed its claims and citations against the review pages.
