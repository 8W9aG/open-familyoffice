# Which Backtest Metrics Outlive the Source's Date? Seven Metrics on 738 Recorded Strategies

A backtest reports many metrics, and it is unclear which of them say anything about later returns. Huang (2026) reports, for millions of futures rules, that a low drawdown predicts a worse later Sharpe ratio once strategies have passed a screen on past performance. We ask the same question of an open registry whose records can be checked. We split 738 recorded strategies, in many markets and at horizons from hourly to quarterly, at the date of the source that each one rests on. We then rank them by seven metrics before that date and by their results after it. Over all strategies, six metrics rank the later Sharpe ratio after a correction for seven tests, with rank correlations of 0.27 to 0.46. Drawdown does not (0.10), although it ranks the later drawdown well (0.56). Among the 176 strategies that already had a Sharpe ratio of at least 0.5, no metric passes the correction, and the past Sharpe ratio itself has a correlation of −0.13 with the later one. The inversion of drawdown does not appear there (0.06, with a 95% interval of −0.25 to 0.31). Most of the link of turnover and cost drag is the cost itself: before trading costs, the correlation of cost drag falls from 0.38 to 0.03. The results suggest that these metrics help to discard poor strategies, and that they do not help to choose among good ones.

**Status:** Preprint. Work left: #4412 (the review of this draft).

## Introduction

An investor who reads a backtest sees a table of metrics: a Sharpe ratio, a drawdown, a turnover, a share of time in the market. Each number is measured on the past, and each is read as a sign of the future. Few studies test that reading on the same strategies, and the ones that do disagree. Wiecki et al. (2016) found that the Sharpe ratio of a backtest explained 2% of the variance of the later Sharpe ratio, whereas drawdown and volatility persisted. Huang (2026) reports that, among strategies that pass a screen, a low drawdown is followed by a lower Sharpe ratio, and more time in the market by a higher one.

Neither result can be recomputed from public material. Huang's paper links no code or data, and its two pools of strategies disagree on several metrics. The claim matters, because many investors prefer a strategy with a shallow drawdown. If the preference selects for luck, then it costs money.

This paper makes four contributions:

- A test of seven metrics, fixed before any result was read, on 738 strategies with a recorded backtest on each side of the source's date.
- A comparison of the same ranks over all strategies and inside Huang's screen, so that the effect of the screen is visible.
- A split of the link between low costs and later returns into the part that is the cost itself and the part that is not.
- One line of measures for each strategy, so that a reader can repeat every test.

The question belongs to the project's first research question, how to evaluate strategies and portfolios ([research question 1](../../docs/research-questions.md)).

## Related work

**Backtest against later performance.** Wiecki et al. (2016) compared 888 algorithms from one platform before and after their deployment. The Sharpe ratio's $R^2$ was 0.02, the maximum drawdown's 0.34 and the volatility's 0.67. Their later period was under a year and covered one market regime. Our periods after the date have a median length of 13 years and cover several asset classes. We agree on drawdown, which persists here too. We find much more persistence of the Sharpe ratio over all strategies, and none inside the screen.

**Screens and inversion.** Huang (2026) ranks 72,148 futures rules that pass a screen, and reports the "lift" of the top tenth of each metric. The lift of a low drawdown is −0.082 of a Sharpe ratio in the exploratory markets and +0.019 in the confirmation markets. Before the screen, the paper's chart shows a positive lift for a low drawdown. We therefore report each rank correlation before the screen and inside it.

**Decay.** McLean and Pontiff (2016) find that the returns of published stock predictors are 26% lower out of sample and 58% lower after publication. Falck et al. (2022) find that the Sharpe ratio falls to about 0.55 of its original value, at the median, for predictors that started at 0.3 or more. Both study the level of the later return. We study the order of the strategies.

**Multiple testing.** Romano and Wolf (2005) give a stepwise bootstrap test, StepM, that controls the chance of any false finding over a set of hypotheses. We apply it to the seven metrics together.

## Method

**Strategies.** The registry holds each strategy as a rule, and a harness simulates it after costs and tax. We take every recorded strategy that tests an idea, so that passive holdings are left out. Each strategy names a source, and its record is split at the date on which the source's sample ends (543 strategies), or at the source's publication when no sample end is stated (195). We keep a strategy with at least 36 periods and a defined Sharpe ratio on each side. That leaves 738 strategies. The median length is 10.5 years before the date and 13.0 years after it. Both sides are simulations, and no return after the date comes from live trading.

**Metrics.** Let $r_t$ be a strategy's return in period $t$, net of costs and tax, and $b_t$ the return of Treasury bills. The excess return is $x_t = r_t - b_t$. With $\bar{x}$ and $s$ the mean and the standard deviation of $x_t$, the annual Sharpe ratio is

$$
S = \eta \, \frac{\bar{x}}{s},
$$

where $\eta$ is the factor that annualises a ratio of returns with autocorrelation at one lag. The Sortino ratio replaces $s$ with the downside deviation $\sqrt{\tfrac{1}{n}\sum_t \min(x_t, 0)^2}$, so its target return is that of the bills. The other five metrics are:

- **Maximum drawdown:** the largest fall of compounded wealth from a peak.
- **Time in market:** the share of periods in which the strategy holds any position.
- **Holding period:** the mean length in days of an unbroken spell in which the strategy holds one instrument on one side.
- **Turnover:** the value traded in a year, as a multiple of capital.
- **Cost drag:** the return in a year that trading costs took.

Every metric reads only the periods before the date. The first two ratios and the drawdown and time in market come from the public record. The last three come from the cached simulation behind the record. It is missing for 73 strategies, of which 71 trade sports bets or prediction markets, so those three metrics rest on 665 strategies.

**Orientation.** We turn each metric so that a high rank is the side that Huang finds favourable, or that investors usually prefer: a higher ratio, a shallower drawdown, more time in market, a longer holding period, lower turnover and lower cost drag. A positive correlation thus always means that the preferred side did better later.

**Outcomes.** The main outcome is the Sharpe ratio over the bills after the date. The second outcome is the maximum drawdown after the date, turned so that shallow is high.

**Statistic.** For each metric and outcome we compute Spearman's rank correlation $\rho$, the correlation of the two sets of ranks. The screen keeps the 176 strategies with $S \geq 0.5$ before the date. Huang's screen also needs a profit factor of at least 1.2, which we do not apply.

**Dependence.** Strategies in one market share prices, so they are not independent. We resample whole groups of strategies, with replacement, 4,999 times. The main grouping is the set of markets with the horizon, such as weekly currencies, which gives 60 groups. Two other groupings check it: 435 families of revised strategies, and 19 sets of markets.

**Correction for seven tests.** StepM runs over the seven metrics on both sides, for each outcome and each pool of strategies. Its input is the share of $\rho$ that each group contributes. We report the smallest family-wise error at which it rejects a metric, as an adjusted p-value.

**Rule for a finding.** The rule was posted before any result was read. A metric holds up when StepM rejects at 5% with the main groups, when the 95% interval excludes zero with both other groupings, and when the correlation has the same sign inside markets. The last part ranks each strategy only against others in its own set of markets.

**Calibration.** We drew 1,000 outcomes with no link to any metric, and kept the real metrics, the real groups and the measured similarity within groups. StepM rejected at least one metric in 3.6% of draws over all strategies, and in 2.0% inside the screen, against a nominal 5%. The test is therefore somewhat conservative, and more so inside the screen.

## Experiment 1: Which metrics rank the later Sharpe ratio?

Six of the seven metrics hold up over all strategies (Table 1, filled marks in Figure 1). The holding period and turnover have the highest correlations, at 0.46, and the Sharpe ratio follows at 0.43. Drawdown is the exception, with 0.10 and an interval that includes zero. The Sharpe and the Sortino ratios order the strategies almost identically before the date, with a rank correlation that rounds to 1.00, so they are one finding and not two. The holding period and turnover are also close to each other, at 0.85.

![A forest plot of seven metrics. Over all strategies, every metric but the drawdown has a rank correlation well above zero with the later Sharpe ratio. Inside the screen, the Sharpe and Sortino ratios fall below zero and the others stay above it, with wide intervals.](media/screen.svg)

**Figure 1.** The rank correlation of each metric before the source's date with the Sharpe ratio after it, with 95% intervals from resampled groups. Filled marks are all strategies, and open marks are those that pass the screen. In the animation, the open marks move from the first pool to the second, and only the two ends are measured.

**Table 1.** The rank correlation of each metric with the later Sharpe ratio, over all strategies.

| Metric | Strategies | $\rho$ | 95% interval | Adjusted p | $\rho$ inside markets | Holds up |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| Higher Sharpe ratio | 738 | +0.43 | +0.28 to +0.58 | 0.005 | +0.40 | yes |
| Higher Sortino ratio | 738 | +0.43 | +0.28 to +0.57 | 0.006 | +0.39 | yes |
| Shallower drawdown | 738 | +0.10 | −0.10 to +0.30 | 0.528 | +0.12 | no |
| More time in market | 738 | +0.27 | +0.13 to +0.39 | 0.022 | +0.28 | yes |
| Longer holding period | 665 | +0.46 | +0.29 to +0.61 | 0.014 | +0.51 | yes |
| Lower turnover | 665 | +0.46 | +0.29 to +0.61 | 0.017 | +0.48 | yes |
| Lower cost drag | 665 | +0.38 | +0.19 to +0.56 | 0.013 | +0.48 | yes |

The link is mostly a link at the bottom. Table 2 sorts the strategies into fifths by each metric and gives the median later Sharpe ratio of each fifth. The worst fifth is below zero for every metric, and the second fifth is above zero. From the third fifth on, the medians show no steady rise. A poor metric is therefore a warning, but a very good one adds little to a good one.

**Table 2.** The median Sharpe ratio after the date, by fifths of each metric before it, over all strategies.

| Metric | Worst fifth | Second | Third | Fourth | Best fifth |
| --- | ---: | ---: | ---: | ---: | ---: |
| Higher Sharpe ratio | −0.62 | +0.09 | +0.27 | +0.42 | +0.27 |
| Higher Sortino ratio | −0.62 | +0.08 | +0.28 | +0.46 | +0.26 |
| Shallower drawdown | −0.38 | +0.46 | +0.19 | +0.18 | +0.10 |
| More time in market | −0.23 | +0.17 | +0.26 | +0.34 | +0.22 |
| Longer holding period | −0.67 | +0.02 | +0.43 | +0.37 | +0.34 |
| Lower turnover | −0.78 | +0.13 | +0.30 | +0.37 | +0.34 |
| Lower cost drag | −0.75 | +0.12 | +0.38 | +0.36 | +0.23 |

## Experiment 2: What is left inside the screen?

No metric holds up among the 176 strategies that pass the screen (Table 3). The past Sharpe ratio, which had a correlation of 0.43 over all strategies, has one of −0.13 inside the screen. The difference is −0.56, with an interval of −0.73 to −0.36. Part of this fall is arithmetic: the screen selects on that same ratio, so it removes most of the ratio's range. What the fall shows is that the order above the threshold carries no visible information about the later order.

**Table 3.** The rank correlation of each metric with the later Sharpe ratio, inside the screen.

| Metric | Strategies | $\rho$ | 95% interval | Adjusted p | $\rho$ inside markets | Holds up |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| Higher Sharpe ratio | 176 | −0.13 | −0.26 to +0.04 | 0.347 | +0.15 | no |
| Higher Sortino ratio | 176 | −0.16 | −0.30 to +0.02 | 0.278 | +0.12 | no |
| Shallower drawdown | 176 | +0.06 | −0.25 to +0.31 | 0.854 | −0.01 | no |
| More time in market | 176 | +0.20 | +0.03 to +0.41 | 0.231 | +0.20 | no |
| Longer holding period | 166 | +0.28 | +0.05 to +0.51 | 0.219 | +0.32 | no |
| Lower turnover | 166 | +0.26 | +0.02 to +0.50 | 0.278 | +0.25 | no |
| Lower cost drag | 166 | +0.26 | +0.06 to +0.46 | 0.246 | +0.27 | no |

Huang's inversion of drawdown does not appear. The correlation is 0.06 over the screened strategies and −0.01 inside markets. The interval is wide, however, and a small negative correlation remains possible. The signs for time in market, the holding period and cost drag agree with those in Huang's exploratory markets, whereas the sign for turnover is the opposite of Huang's. Each of these four has an interval that excludes zero when it is read alone. None passes the correction for seven tests, so we treat them as hints.

## Experiment 3: Does a shallow drawdown predict anything?

A shallow drawdown is followed by a shallow drawdown (Figure 2). The correlation is 0.56, with an interval of 0.46 to 0.66, and it holds up by the rule. Inside markets it is 0.36, so part of the link is that some markets move more than others. Cost drag also ranks the later drawdown, at 0.55, which is plausible because a strategy that pays high costs loses wealth steadily. The past Sharpe ratio does not rank the later drawdown over all strategies (0.07).

![A forest plot of seven metrics against two later outcomes. A shallower drawdown and a lower cost drag have the highest rank correlations with a shallower later drawdown. The Sharpe and Sortino ratios have almost none.](media/drawdown.svg)

**Figure 2.** The rank correlation of each metric before the source's date with two outcomes after it, over all strategies: a higher Sharpe ratio (filled) and a shallower drawdown (open), with 95% intervals.

Inside the screen, the correlation of the two drawdowns is 0.53 across markets but 0.04 inside them, and its adjusted p-value is 0.066. Among strategies that already look good, then, a past drawdown mostly says which market the strategy trades.

## Experiment 4: Are low costs a signal, or only low costs?

A strategy that trades often pays costs before the date and after it. A later Sharpe ratio net of costs is therefore lower for it, even when its signal is as good as any other. We chose this check after we saw Experiment 1, so it is exploratory. It adds the trading costs back to the returns after the date, and leaves the metrics as they were.

![A forest plot of seven metrics against the later Sharpe ratio, after trading costs and before them.](media/costs.svg)

**Figure 3.** The rank correlation of each metric with the later Sharpe ratio after trading costs (filled) and before them (open), on the 665 strategies with a cached simulation, with 95% intervals.

**Table 4.** The rank correlation with the later Sharpe ratio, after costs and before them, on the same 665 strategies.

| Metric | $\rho$ after costs | $\rho$ before costs | 95% interval before costs | Adjusted p before costs |
| --- | ---: | ---: | --- | ---: |
| Higher Sharpe ratio | +0.42 | +0.25 | +0.15 to +0.33 | 0.001 or less |
| Higher Sortino ratio | +0.42 | +0.24 | +0.15 to +0.33 | 0.001 or less |
| Shallower drawdown | +0.07 | −0.13 | −0.26 to +0.02 | 0.341 |
| More time in market | +0.28 | +0.19 | +0.08 to +0.29 | 0.018 |
| Longer holding period | +0.46 | +0.21 | +0.08 to +0.34 | 0.080 |
| Lower turnover | +0.46 | +0.18 | +0.03 to +0.32 | 0.229 |
| Lower cost drag | +0.38 | +0.03 | −0.11 to +0.17 | 0.896 |

The link of cost drag disappears before costs, and the links of turnover and of the holding period more than halve (Table 4). These metrics therefore rank later returns mostly because the bill repeats. The past Sharpe ratio also loses part of its link, from 0.42 to 0.25, because a net ratio before the date already contains the bill. What remains suggests that a real part of the order persists, in the Sharpe ratio and in time in market.

## Discussion

The four experiments give one reading. The metrics separate strategies that lose money from strategies that do not, and they do so mainly through costs that persist. They do not separate a good strategy from a better one. That fits the view that a high backtested Sharpe ratio is part edge and part luck. Above a threshold, the differences between strategies are mostly luck, and luck does not repeat.

The result may also reconcile two findings that seem opposed. Wiecki et al. (2016) report almost no persistence of the Sharpe ratio, and we report a correlation of 0.43. Their sample excludes the poorest algorithms, those with a Sharpe ratio below −1, and our Table 2 shows that the poorest strategies carry most of the link. Inside our screen, which removes many more, the persistence is gone as well.

For drawdown, our evidence supports neither the popular belief nor its inversion. A shallow drawdown did not come before a higher Sharpe ratio, and it did not come before a lower one. It came before a shallow drawdown. A limit on drawdown is thus a statement about risk, and it should be justified as one.

The harness that made these records already subtracts every cost from the return, so a separate penalty for turnover would count the same cost twice. We therefore do not propose a change to the project's decision rule. Because six metrics hold up over all strategies, the question is put to the maintainer in issue #4420.

## Limitations

- **Hindsight in the choice of rules.** Every rule was written after both periods had passed. An author could have known, even without intent, what worked after the date. The persistence that we measure can therefore be too high.
- **Sources report what worked.** A published rule usually did well before its date. That raises the ratios before the date and makes a fall after it likely.
- **Low power inside the screen.** With 176 strategies in 44 groups, an interval for drawdown spans 0.56. The study can exclude a strong inversion, but not one of the small size that Huang reports.
- **Shared periods.** Resampling groups keeps the dependence within a market, but not a shock that hits all markets in one year. The intervals can be too narrow for that reason. With only 19 sets of markets as groups, the adjusted p-values of the six metrics rise to between 0.04 and 0.09.
- **A different population.** The registry has many markets and simple rules, whereas Huang studies intraday futures. The metrics have the same names, but Huang does not define most of them, so the two sets can differ.
- **Simulated costs.** The costs come from a model, before the date and after it. A model that charges too much for small trades would overstate the link of turnover in both periods.
- **Missing simulations.** Nearly all of the 73 strategies with no turnover trade bets or prediction markets, so the results on costs do not cover them.

## Conclusion

Across 738 recorded strategies, six of seven common backtest metrics rank the Sharpe ratio after the source's date, and drawdown does not. The ranking comes mostly from the worst strategies and from costs that repeat. Among strategies that already look good, none of the seven metrics is a reliable guide to which will do better, and we find no sign that a low drawdown is harmful. A drawdown predicts a drawdown, and it should be read as a measure of risk only.

## References

- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [doi:10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810).
- Huang, S.-H. (2026). *Putting 38 classic quantitative performance metrics on trial: A multi-million strategy empirical audit across 55–112 global futures markets (2008–2026)*. Working paper. [SSRN 7808961](https://ssrn.com/abstract=7808961).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi:10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi:10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Wiecki, T., Campbell, A., Lent, J., & Stauth, J. (2016). *All that glitters is not gold: Comparing backtest and out-of-sample performance on a large cohort of trading algorithms*. Working paper. [SSRN 2745220](https://ssrn.com/abstract=2745220).

## Appendices

### Appendix A: Reproduce

The first command reads the recorded backtests in `backtests/` and the cached simulations, which are private because they hold licensed prices. Its output, one line of derived measures for each strategy, is in [`results-units.jsonl`](results-units.jsonl). The other commands need only that file. No backtest was run, and no trial was added. The seed is 4412.

```bash
uv run python scripts/metric_trial_measures.py
uv run python scripts/metric_trial_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_metric_trial.py tests/test_paper_figures.py
```

The tests' results are in [`results.jsonl`](results.jsonl). The statistics are in [`scripts/metric_trial_ranks.py`](../../scripts/metric_trial_ranks.py), the checks in [`scripts/metric_trial_study.py`](../../scripts/metric_trial_study.py), and StepM in [`open_familyoffice/evaluation/stats/selection.py`](../../open_familyoffice/evaluation/stats/selection.py).

### Appendix B: Other groupings, splits and screens

**Table 5.** The later Sharpe ratio over all strategies. The first two columns are 95% intervals with other groups. The last three give the correlation, with the adjusted p-value in brackets.

| Metric | Groups: families | Groups: markets | Split at publication (719) | Screen on the raw ratio (738) | At least 3 years each side (620) |
| --- | --- | --- | --- | --- | --- |
| Higher Sharpe ratio | +0.34 to +0.52 | +0.29 to +0.57 | +0.41 (0.007) | +0.43 (0.005) | +0.49 (0.004) |
| Higher Sortino ratio | +0.33 to +0.51 | +0.29 to +0.57 | +0.41 (0.007) | +0.43 (0.006) | +0.49 (0.004) |
| Shallower drawdown | −0.01 to +0.20 | −0.15 to +0.36 | +0.09 (0.549) | +0.10 (0.528) | +0.11 (0.506) |
| More time in market | +0.16 to +0.36 | +0.15 to +0.40 | +0.26 (0.023) | +0.27 (0.022) | +0.27 (0.043) |
| Longer holding period | +0.36 to +0.55 | +0.37 to +0.57 | +0.45 (0.011) | +0.46 (0.014) | +0.46 (0.017) |
| Lower turnover | +0.35 to +0.56 | +0.33 to +0.59 | +0.46 (0.011) | +0.46 (0.017) | +0.47 (0.017) |
| Lower cost drag | +0.27 to +0.49 | +0.20 to +0.60 | +0.39 (0.011) | +0.38 (0.013) | +0.39 (0.012) |

**Table 6.** The same inside the screen, with 162, 359 and 135 strategies in the last three columns.

| Metric | Groups: families | Groups: markets | Split at publication | Screen on the raw ratio | At least 3 years each side |
| --- | --- | --- | --- | --- | --- |
| Higher Sharpe ratio | −0.30 to +0.06 | −0.25 to +0.14 | −0.13 (0.261) | −0.02 (0.976) | −0.17 (0.489) |
| Higher Sortino ratio | −0.33 to +0.04 | −0.27 to +0.09 | −0.15 (0.254) | −0.04 (0.947) | −0.17 (0.487) |
| Shallower drawdown | −0.16 to +0.24 | −0.37 to +0.38 | +0.02 (0.976) | −0.20 (0.470) | +0.10 (0.783) |
| More time in market | −0.01 to +0.39 | +0.10 to +0.38 | +0.21 (0.221) | +0.27 (0.004) | +0.09 (0.783) |
| Longer holding period | +0.07 to +0.47 | +0.21 to +0.43 | +0.35 (0.101) | +0.24 (0.097) | +0.22 (0.172) |
| Lower turnover | +0.04 to +0.46 | +0.11 to +0.35 | +0.40 (0.078) | +0.21 (0.225) | +0.29 (0.179) |
| Lower cost drag | +0.09 to +0.42 | +0.01 to +0.43 | +0.23 (0.270) | +0.14 (0.487) | +0.32 (0.172) |

The raw ratio does not take off the return of the bills, as the project's records report it. It lets 359 strategies through the screen, among them strategies that hold mostly bills. Time in market then passes StepM, which can be the effect of those strategies: they have little time in market, and little return over the bills after the date.

### Appendix C: Who did the work

The maintainer asked the question in #4412. Claude Opus 5.6, an AI model by Anthropic, designed and ran the study as an agent of the project, and wrote this paper and its figures. The plan was posted on the issue before any result was read. The check before costs and the calibration were added to it, and the issue records both.
