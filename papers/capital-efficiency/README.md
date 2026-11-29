# How Precisely Can a Backtest Measure Its Return on Capital?

A strategy's return on capital is its mean profit per period over the mean capital that its venue locks for its positions. Practitioners report such measures, but we know of no study of how well their standard errors cover the truth under serial dependence, or of how to correct them for selecting the best of many trials. We define the return on capital so that one definition covers stocks, futures, options and prediction markets, and we measure three standard errors on synthetic markets whose true value is known. Without crash risk, the delta method with a Newey–West variance and a circular block bootstrap cover the truth 93.8% to 95.1% of the time with 250 periods or more. With rare crashes, they cover 73% at 60 periods, 90% at 250 and 93% at 1,000, because a record with too few crashes overstates the return and understates its error. The mean of per-period ratios, a common substitute, overstates a prediction-market strategy's return on capital by 37%. When the best of 100 independent trials with no edge is tested at 5%, an unadjusted test calls it positive 99.6% of the time. A Šidák bound lowers that to 7.9%, and a deflation by the expected maximum, after the deflated Sharpe ratio, lowers it to 0.2%.

**Status:** Published 2026-11-29. Changes since are in the addenda at the end.

## Introduction

A pool of trading strategies is limited by its capital as well as by its risk. A futures position locks a margin of a few percent of its notional value, a short option locks the exchange's margin, and a prediction-market contract locks its full price until it settles. Two strategies with the same Sharpe ratio can therefore need very different amounts of capital, and an allocator who must fund both needs to know which earns more on the capital it locks. Gârleanu and Pedersen (2011) show that margin requirements matter for prices: assets that need more margin must offer higher returns.

Practitioners already measure returns on margin. Pedersen (2015) lists alpha-to-margin among the performance measures of active investing, and Pardo (2008) optimises trading strategies on a pessimistic return on margin. The delta method's error for a ratio of two means is classical. What is missing is evidence on how well that error, and its alternatives, cover the truth when profits and capital are serially dependent, and on how to correct the best of many trials. The Sharpe ratio has both: Lo (2002) gives its standard error under serial correlation, and Bailey and López de Prado (2014) deflate the best Sharpe ratio of many trials.

This paper answers the project's third research question, inference for capital efficiency ([`docs/research-questions.md`](../../docs/research-questions.md), RQ3). The contributions are these:

- A definition of the return on capital that covers stocks, futures, options, prediction markets and bets, with the capital that each venue locks.
- A measurement of the coverage of three standard errors, in four synthetic designs whose true return on capital is known, at 60, 250 and 1,000 periods, with the coverage of crash-prone records by their number of crashes.
- A measurement of the bias of the mean of per-period ratios, which some practitioners use in place of the ratio of means.
- A measurement of the false-positive rate of three tests on the best of $N$ trials with no edge: unadjusted, Šidák-adjusted and deflated by the expected maximum.

## Related work

Lo (2002) derives the standard error of the Sharpe ratio by the delta method, for independent, normal returns and for serially correlated ones, and shows that serial correlation can change an annualised Sharpe ratio by a large amount. This paper applies the same delta method to a ratio of two means. Newey and West (1987) give the long-run variance estimator that we use for dependent periods. Its weights fall linearly with the lag, so the estimate is never negative. They give no rule for the number of lags.

De Capitani (2011) is the closest study to this one. It simulates the coverage of delta-method intervals for the Sortino and Omega ratios, with Newey–West variances under three bandwidth rules. Under GARCH(1,1) returns with high ratios, its 95% intervals covered as little as 89.09% at 3,200 observations. We ask the same question of a different ratio, with dependence in the capital as well as in the profits.

Ledoit and Wolf (2008) test the difference of two Sharpe ratios with a studentized circular block bootstrap, because the delta method's error can be liberal in small samples. Politis and Romano (1992) give the circular block bootstrap, which wraps the series round so that every period is equally likely to be drawn. We use its standard error as our third method. Ours is not Ledoit and Wolf's method: we do not studentize, and we set the block length by a rule rather than calibrating it.

Bailey and López de Prado (2014) deflate the best Sharpe ratio of $N$ trials by comparing it with the expected maximum Sharpe ratio of $N$ trials with no skill. For correlated trials, they count fewer, effective trials. Šidák (1967) gives the per-test level $1-(1-\alpha)^{1/N}$ that holds the family-wise error at $\alpha$ for $N$ independent tests. We compare both with an unadjusted test, on the return on capital's t-statistic.

Gârleanu and Pedersen (2011) model how margin constraints enter asset prices. Their margin is the capital that this paper's return on capital divides by, and they treat it as known. MacLean et al. (2010) review a different measure of how well capital is used: the long-run growth rate of capital under the Kelly criterion. We return to it in the Discussion.

## Method

**The return on capital.** Let $\pi_t$ be a strategy's profit in period $t$, in the account's currency, and $c_t$ the capital that its venue locks for its positions over that period. Its return on capital is

$$
R = \frac{E[\pi_t]}{E[c_t]},
$$

the expected profit per unit of capital locked. We call this capital efficiency, and the project's `metrics.capital_efficiency` computes it. Its estimate from $n$ periods is the ratio of the sample means, $\hat R = \bar\pi / \bar c$. The capital is what the venue takes from the account, which depends on the market (Table 1). The definition puts every market on one scale, because each period's profit is divided by the cash that the strategy could not use elsewhere.

**Table 1.** The capital $c_t$ that each market locks for a position, which the return on capital divides by.

| Market | Capital locked for a position |
| --- | --- |
| Stocks, cash account | The gross exposure: the sum of the absolute values of the positions |
| Stocks, margin account | The broker's margin on the positions |
| Futures | The exchange's initial margin |
| Long options | The premium paid |
| Short options | The exchange's or the broker's margin |
| Prediction markets | The full price of each contract held, until it settles |
| Sports bets | The stake, until the event settles |

The ratio of means differs from the mean of per-period ratios, $\overline{\pi_t / c_t}$. The ratio of means weights each period by its capital, so a period with more capital at stake counts for more. The mean of ratios weights each period equally, and it is undefined in a period that holds nothing, where $c_t = 0$. The two agree in expectation when each period's expected ratio $E[\pi_t / c_t \mid c_t]$ does not vary with the capital.

**Three standard errors.** The delta method gives the error of $\hat R$ from the residual $e_t = \pi_t - \hat R c_t$, whose mean is zero at $\hat R$:

$$
\mathrm{SE}(\hat R) = \frac{1}{\bar c}\sqrt{\frac{\hat\Omega(e)}{n}},
$$

where $\hat\Omega(e)$ is a variance of the residuals. The first error takes $\hat\Omega$ as the sample variance, which assumes that the residuals are serially uncorrelated. The second takes the Newey–West long-run variance with $L = \lfloor 4(n/100)^{2/9} \rfloor$ lags, which is 3, 4 and 6 lags at 60, 250 and 1,000 periods. The third is the standard deviation of $\hat R$ over 199 circular block bootstrap draws, with blocks of $\mathrm{round}(n^{1/3})$ periods: 4, 6 and 10. The draws take the profits and the capital of the same periods together, as `metrics.bootstrap_se` does. Each error gives the interval $\hat R \pm 1.96\,\mathrm{SE}$. The lag and block rules are our choices, made before any result was seen, and both grow slowly with $n$.

**Coverage.** An interval covers when it contains the true $R$. Its coverage is the share of replicates that cover, which should be 95%. We report each share with its Wilson 95% interval. With 4,000 replicates per cell, that interval is about 0.7 percentage points either side.

**Four designs.** Each design draws $n$ periods of profit and capital whose true return on capital is known in closed form (Table 2). The parameters are per period, and a period can be read as a trading day.

- **Futures.** A constant margin of 0.1 per unit of notional. The profit is the notional's return: a mean of 0.0004 plus an AR(1) noise with coefficient 0.1 and a standard deviation of 0.01. So $R = 0.0004/0.1 = 0.004$. The residuals are autocorrelated.
- **Stocks.** A gross exposure that varies and persists: an AR(1) around 0.75 with coefficient 0.98 and a standard deviation of 0.15, clipped to $[0.2, 1]$. The profit is the exposure times an independent return with mean 0.0004 and standard deviation 0.01. So $R = 0.0004$, whatever the exposure. The profits are dependent through the exposure, but the residuals are serially uncorrelated.
- **Short volatility.** A volatility $\sigma_t$ whose logarithm is an AR(1) with coefficient 0.97 and a standard deviation of 0.25. The margin is $3\sigma_t$. Per unit of volatility, the profit is 0.25 plus a normal noise with a standard deviation of 0.5, less a crash of 10 with probability 0.02. The margin rises with volatility, and the losses come in rare crashes, as for a seller of options. So $R = (0.25 - 0.02 \times 10)/3 = 0.0167$. As for stocks, the residuals are serially uncorrelated.
- **Prediction market.** In 30% of periods the strategy holds nothing. In the rest it buys one contract at a price uniform on $[0.1, 0.9]$, which pays 1 with probability equal to the price plus 0.02. The capital is the price. So $R = 0.02/0.5 = 0.04$.

**Table 2.** Each design's capital, profit and true return on capital $R$.

| Design | Capital $c_t$ | Profit $\pi_t$ | $R$ |
| --- | --- | --- | --- |
| Futures | 0.1, constant | AR(1) return, mean 0.0004 | 0.004 |
| Stocks | Persistent exposure in $[0.2, 1]$ | Exposure times a return, mean 0.0004 | 0.0004 |
| Short volatility | $3\sigma_t$, persistent | $\sigma_t$ times (carry, noise, crash) | 0.0167 |
| Prediction market | Price, or 0 when flat | Payout − price, edge 0.02 | 0.04 |

**Deflation.** The second experiment draws $N$ trials with no edge, each with a constant margin of 0.1, so every true $R$ is 0. Each trial's profit is an independent normal draw with a standard deviation of 0.01, plus a common factor that makes any two trials' profits correlate at $\rho$. Each trial's t-statistic is $\hat R / \mathrm{SE}(\hat R)$, with the Newey–West error. The trial with the best t-statistic is tested one-sided at 5% in three ways:

- **Unadjusted:** its t-statistic exceeds 1.645.
- **Šidák:** its t-statistic exceeds the normal quantile at $(0.95)^{1/N}$ (Šidák, 1967), which is 2.568 for 10 trials and 3.283 for 100.
- **Deflated:** its t-statistic less the expected maximum of $N$ trials with no skill exceeds 1.645. The expected maximum is the formula of the deflated Sharpe ratio (Bailey & López de Prado, 2014), computed here from the variance of the $N$ trials' own t-statistics. That is our variant: for correlated trials, the deflated Sharpe ratio counts fewer, effective trials instead. For independent trials with unit variance, the bar is $1.575 + 1.645 = 3.219$ for 10 trials and $2.531 + 1.645 = 4.175$ for 100. For one trial, the deflated test is the unadjusted one.

A test's false-positive rate is the share of replicates in which it calls the best trial positive. Each cell has 4,000 replicates, at $N$ = 1, 10 and 100, $\rho$ = 0 and 0.5, and 250 periods. One more cell has $N$ = 100, $\rho$ = 0 and 1,000 periods.

**The setting.** Every market here is synthetic, with no costs, no tax and no risk-free rate, and no real strategy was tried. The study has one design per market and one parameter set per design. Its seeds are set in the code, so each number below is reproducible (Appendix A).

## Do the intervals cover the true return on capital?

**Question.** Does each standard error give 95% intervals that cover the true return on capital in 95% of replicates?

**Result.** In the three designs without crashes, the Newey–West and bootstrap intervals cover between 93.8% and 95.1% with 250 periods or more (Figure 1). In the futures design, whose residuals are autocorrelated, the i.i.d. interval covers only 92.3% at 1,000 periods, against 95.0% for Newey–West. Its interval is 8% narrower: 0.0124 against 0.0134. In the stocks and prediction-market designs, whose residuals are serially uncorrelated, the i.i.d. interval covers as well as the others.

**Figure 1.** The share of 4,000 replicates in which each standard error's 95% interval covers the true return on capital, by design and record length, with 95% intervals. The record lengths appear one at a time. The grey line is the nominal 95%.

![The coverage of three standard errors' 95% intervals, by design and record length](media/coverage.svg)

The short-volatility design covers least at every length. With 60 periods, the three intervals cover 73.6%, 73.0% and 73.0%. At 250 periods they cover 90.8%, 90.4% and 90.3%, and at 1,000 periods 93.6%, 93.5% and 92.9%. Across replicates at 60 periods, the estimate's standard deviation is 17% larger than the mean Newey–West error.

The crashes explain the shortfall (Table 3). The crash strikes in 2% of periods, so a record of 60 periods holds none with probability $0.98^{60} = 0.298$. In the simulation, 30.7% of such records held no crash, and their Newey–West intervals covered only 13.3%. Every one of their misses lay above the truth: a record that never saw a crash showed a high return on capital with a small spread. Records with one or two crashes covered 100%, so the crashes they held made their intervals too wide rather than too narrow. At 250 periods, records with no crash were rare, at 0.8%. The shortfall came instead from records with only one or two crashes, 11.4% of them, which covered 36.5%, again with every miss above the truth. No standard error removes this effect, because the bootstrap can only redraw the periods that the record holds.

**Table 3.** In the short-volatility design, the Newey–West coverage of the records with each number of crashes, with the share of records in each group. Each length has 4,000 replicates.

| Periods | Crashes | Share of records | Coverage | 95% interval |
| --- | --- | --- | --- | --- |
| 60 | 0 | 30.7% | 13.3% | 11.5% to 15.3% |
| 60 | 1 or 2 | 57.4% | 100.0% | 99.8% to 100.0% |
| 60 | 3 to 5 | 11.8% | 97.9% | 96.1% to 98.8% |
| 60 | 6 or more | 0.2% | 14.3% | 2.6% to 51.3% |
| 250 | 0 | 0.8% | 0.0% | 0.0% to 10.4% |
| 250 | 1 or 2 | 11.4% | 36.5% | 32.3% to 41.1% |
| 250 | 3 to 5 | 48.4% | 98.5% | 97.9% to 99.0% |
| 250 | 6 or more | 39.4% | 98.0% | 97.2% to 98.6% |

At 60 periods, the Newey–West and bootstrap intervals cover slightly less than the i.i.d. interval in the stocks and prediction-market designs: 92.4% to 92.5%, against 94.1% to 94.2%. Their mean widths are smaller too: 3.3% to 3.4% smaller for Newey–West. In a short record whose residuals are serially uncorrelated, the Bartlett-weighted variance and the block bootstrap therefore underestimate the variance a little. With 250 periods or more, the difference is within the cells' intervals.

## Is the mean of per-period ratios a substitute?

**Question.** Does the mean of the per-period ratios $\pi_t / c_t$, over the periods that hold a position, estimate the same quantity as the ratio of means?

**Result.** In three designs it does, and in the prediction-market design it does not. There, the mean of ratios estimates $0.02 \ln 9 / 0.8 = 0.0549$ in expectation, which is 37% above the true return on capital of 0.0400. The simulation agrees: the mean of ratios is 0.0507, 0.0539 and 0.0553 at 60, 250 and 1,000 periods, which differ from 0.0549 by about their Monte Carlo error. The ratio of means is 0.0377, 0.0399 and 0.0400.

The mean of ratios estimates a different quantity. A contract bought at price $p$ has an expected profit of 0.02, so its expected return per unit of capital is $0.02/p$. Averaging that over prices uniform on $[0.1, 0.9]$ gives 0.0549. Cheap contracts earn the same profit on less capital, so the equal weighting of periods overweights them. The capital-weighted ratio of means answers the allocator's question: how much each unit of capital locked has earned. In the other three designs, each period's expected ratio is the same whatever its capital, so the two estimates agree. The stocks design shows that varying capital alone does not cause the bias: its exposure ranges from 0.2 to 1, yet the two estimates agree.

## Does deflation control the best of many trials?

**Question.** When a researcher tries $N$ strategies with no edge and tests the best one's return on capital, how often does each test call it positive?

**Result.** For one trial, the tests are the same, and they call it positive 5.7% and 4.7% of the time in the two cells, whose intervals are 5.0% to 6.4% and 4.1% to 5.4%. The unadjusted test calls the best of 10 independent trials positive 42.3% of the time, and the best of 100 trials 99.6% of the time (Figure 2). Correlation between the trials lowers those rates, to 26.2% and 59.7% at $\rho = 0.5$, because correlated trials are fewer independent chances. The Šidák test holds the rate below 5% for correlated trials: 4.6% and 4.1%. That is the conservative side, as expected when the trials' statistics are positively correlated. For independent trials it is too high, at 6.3% for 10 trials and 7.9% for 100. The deflated test is the most conservative: 0.1% and 0.2% for independent trials, and 2.2% and 2.1% for correlated ones.

**Figure 2.** The share of 4,000 replicates in which a one-sided 5% test calls the best of $N$ trials with no edge positive, by $N$, the trials' correlation $\rho$ and the record's length $n$, with 95% intervals. Rates above 12% are printed at the top. The grey line is 5%.

![The false-positive rates of the unadjusted, Šidák and deflated tests on the best of N trials](media/deflation.svg)

The Šidák bound is exact for independent tests whose statistics are normal, so its excess here has two possible causes. The t-statistic's far tail may be heavier than the normal's at the bound of 3.28 that 100 trials require, because the Newey–West error is estimated from the same record as the mean. Or the Newey–West variance may be biased down, as it was in the short records of the coverage experiment. A longer record reduces both, and at 1,000 periods the Šidák rate for 100 independent trials falls from 7.9% to 6.3%. This study does not separate the two causes.

The deflated test is conservative because it adds two allowances. It subtracts the expected best t-statistic of $N$ null trials, and then asks for 1.645 more. For independent trials, the first allowance alone sets the bar near the null maximum. The deflated Sharpe ratio sets its bar in the same way, which suggests that it is conservative for the same reason, though this study measures our variant, not that ratio. With correlated trials, our variant adapts: the trials' t-statistics vary less around their common factor, so its bar falls.

## Discussion

The results suggest that the return on capital can be given an interval with the tools already used for the Sharpe ratio, with two cautions. The delta method with a Newey–West variance and the circular block bootstrap agree with each other within the cells' intervals at 60 and 250 periods. Both cover 93.8% to 95.1% in the designs without crashes once the record has 250 periods. The i.i.d. variance is only safe when the residuals $\pi_t - R c_t$ are serially uncorrelated, which a backtest cannot assume.

The first caution is crash risk. In the short-volatility design, 31% of the 60-period records held no crash, and only 13% of their intervals covered the truth. At 250 periods, records with only one or two crashes still covered only 36.5%. No resampling method can see a crash that the record does not hold. A rule that judges such strategies needs a record long enough to hold several of its rare losses, or an explicit charge for the tail, such as an expected shortfall. This is one design with one crash rate, and a rarer crash would need a longer record.

The second caution is the denominator. A return on capital must be a ratio of means, weighted by capital, if it is to say what each unit of capital earned. The mean of per-period ratios answers a different question. It differs from the ratio of means when each period's expected ratio varies with its capital, as when cheap contracts earn the same edge as dear ones. In the prediction-market design, it overstated the answer by 37%.

The growth rate of capital under reinvestment is a different measure of how well capital is used. MacLean et al. (2010) show that the Kelly criterion maximises it, and that it depends on the sizing rule as much as on the strategy. The return on capital measures the strategy alone, per unit of capital locked, before any decision on sizing. The two answer different questions, and a sizing rule can be judged by the growth rate once the return on capital has shown that the strategy earns anything.

Selection needs a correction for the return on capital, as it does for the Sharpe ratio. The best of 100 trials with no edge almost always looks significant without one. A Šidák bound is close to the target for correlated trials, and a little lenient for independent ones. The deflated test keeps false positives well under 5%, at a cost in power that this study does not measure. Stepwise multiple testing, which uses the trials' dependence through a bootstrap, is another choice that this study does not test.

## Limitations

- **Synthetic designs.** Each market has one design with one set of parameters. Real margins change with the venue's rules and with volatility in ways that these designs only sketch. The prediction market's edge is a constant 0.02, while real edges vary with the price, which would change the mean of ratios' bias.
- **No real strategies.** The project's harness records gross exposure but not margin (`open_familyoffice/capital.py`), so no real strategy's return on capital is measured here.
- **No power.** The study measures coverage and false positives, not the power to find a real edge. The deflated test's conservatism has a cost that it does not show.
- **One rule each.** The Newey–West lag and the bootstrap block follow one rule each. Other rules could change the coverage at 60 periods.
- **Normal quantiles.** Every interval and test uses normal quantiles. A studentized bootstrap, as Ledoit and Wolf (2008) use, might do better in short records and large families. This study does not test it.

## Conclusion

A return on capital, defined as mean profit over mean capital locked, can be given a standard error by the delta method with a Newey–West variance or by a circular block bootstrap. Both cover 93.8% to 95.1% with 250 periods or more in the designs without crash risk. With rare crashes, they cover only 73% to 93% even at 1,000 periods, because records with too few crashes overstate the return. The return on capital must be computed as a ratio of means, not a mean of ratios. When it is selected from many trials, it needs a correction: a Šidák bound is close to the target, and a deflation by the expected maximum is strict.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- De Capitani, L. (2011). *Interval estimation for the Sortino ratio and the Omega ratio* (Working paper, Rapporto n. 222). University of Milano-Bicocca. [BOA repository](https://boa.unimib.it/retrieve/e39773b1-82d2-35a3-e053-3a05fe0aac26/Interval_Estimation_for_the_Sortino_Ratio_and_the_Omega_Ratio.pdf).
- Gârleanu, N., & Pedersen, L. H. (2011). *Margin-based asset pricing and deviations from the law of one price*. Review of Financial Studies, 24(6), 1980–2022. [doi.org/10.1093/rfs/hhr027](https://doi.org/10.1093/rfs/hhr027).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- MacLean, L. C., Thorp, E. O., & Ziemba, W. T. (2010). *Long-term capital growth: The good and bad properties of the Kelly and fractional Kelly capital growth criteria*. Quantitative Finance, 10(7), 681–687. [doi.org/10.1080/14697688.2010.506108](https://doi.org/10.1080/14697688.2010.506108).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Pardo, R. (2008). *The evaluation and optimization of trading strategies* (2nd ed.). John Wiley & Sons. [Wiley](https://www.wiley.com/en-us/The+Evaluation+and+Optimization+of+Trading+Strategies%2C+2nd+Edition-p-9780470128015).
- Pedersen, L. H. (2015). *Efficiently inefficient: How smart money invests and market prices are determined*. Princeton University Press. [Princeton University Press](https://press.princeton.edu/books/hardcover/9780691166193/efficiently-inefficient).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Šidák, Z. (1967). *Rectangular confidence regions for the means of multivariate normal distributions*. Journal of the American Statistical Association, 62(318), 626–633. [doi.org/10.2307/2283989](https://doi.org/10.2307/2283989).

## Appendices

### Appendix A: Reproduce

The study needs no data. Every number in this paper comes from one script, with its seed set to 30:

```bash
uv run python scripts/capital_efficiency_study.py
uv run python scripts/paper_figures.py
```

The first command writes `papers/capital-efficiency/results.jsonl`, one line per cell. The second draws the two figures from it. The study's code is `scripts/capital_efficiency_study.py`. It computes each estimate with `open_familyoffice.metrics.capital_efficiency` and each deflation bar with `metrics.expected_max`. Its long-run variance is a NumPy copy of `metrics.long_run_variance`, which the script checks against the original before it runs.

The maintainer chose the research question. Claude Opus 5.5, as an agent of the project, designed the study, wrote its code and figures, and wrote this paper. A second agent, which did not write it, reviewed its numbers, method and citations against the code and the review pages. Its findings led to the crash counts of Table 3 and to corrections of the claims.

### Appendix B: Coverage by cell

**Table B1.** Each coverage cell: the true return on capital $R$, the mean estimate, the mean of per-period ratios, and each error's coverage of 95% intervals. Each cell has 4,000 replicates.

| Design | $n$ | $R$ | Mean $\hat R$ | Mean of ratios | i.i.d. | Newey–West | Bootstrap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Futures | 60 | 0.00400 | 0.00383 | 0.00383 | 91.7% | 92.3% | 92.2% |
| Futures | 250 | 0.00400 | 0.00398 | 0.00398 | 92.4% | 93.9% | 93.9% |
| Futures | 1,000 | 0.00400 | 0.00402 | 0.00402 | 92.3% | 95.0% | 94.4% |
| Stocks | 60 | 0.00040 | 0.00037 | 0.00037 | 94.1% | 92.4% | 92.4% |
| Stocks | 250 | 0.00040 | 0.00039 | 0.00039 | 94.2% | 94.0% | 93.8% |
| Stocks | 1,000 | 0.00040 | 0.00039 | 0.00039 | 95.2% | 95.1% | 94.6% |
| Short volatility | 60 | 0.01667 | 0.01685 | 0.01688 | 73.6% | 73.0% | 73.0% |
| Short volatility | 250 | 0.01667 | 0.01643 | 0.01638 | 90.8% | 90.4% | 90.3% |
| Short volatility | 1,000 | 0.01667 | 0.01633 | 0.01630 | 93.6% | 93.5% | 92.9% |
| Prediction market | 60 | 0.04000 | 0.03771 | 0.05065 | 94.2% | 92.4% | 92.5% |
| Prediction market | 250 | 0.04000 | 0.03990 | 0.05386 | 94.4% | 94.2% | 94.0% |
| Prediction market | 1,000 | 0.04000 | 0.03997 | 0.05532 | 95.1% | 95.0% | 94.6% |
