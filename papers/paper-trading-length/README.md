# How Long Must a Paper Trade Run?

A paper trade is a strategy run forward on data it never saw, with no money at risk, before any capital is committed. Published rules for its length disagree: some count months, and others count observations. It follows from the standard sample-size formula that, for independent returns, the length a test needs is to first order a calendar time that does not depend on how often the returns are sampled. It is about $6.2/S^2$ years for a one-sided 5% test with 80% power, where $S$ is the live annual Sharpe ratio: 6.2 years at $S = 1$, whether the returns are hourly or monthly. We simulate paper trades at five horizons, with fat tails at the daily horizon, and for seasonal bets, and compare three stopping rules. A fixed length keeps false confirmations at 3.8% to 6.7%. Testing at every look confirms 20% to 44% of paper trades with no edge. A sequential probability ratio test keeps false confirmations at 1.6% to 5.4%. At $S = 1$, on the horizons looked at monthly, its median decision comes after 3.3 to 3.6 years with the planned edge, and 2.1 to 2.3 years with none. If the true edge is half the planned one, both rules confirm only 34% to 41% of the time. A 3% betting edge at odds of 2.3 needs about 9 seasons of 988 bets at a fixed length.

**Status:** Published 2026-11-29. Changes since are in the addenda at the end.

## Introduction

A strategy that passes its backtest has shown only that it fits the past. Across 888 trading algorithms, backtest Sharpe ratios barely predicted out-of-sample ones (Wiecki et al., 2016). Funds that were incubated privately and then opened outperformed other new funds only before they opened (Evans, 2010). A paper trade answers the question that a backtest cannot: does the strategy earn on data that nobody had when it was chosen?

How long a paper trade must run has no agreed answer. Wiecki et al. (2016) asked for at least six months of out-of-sample data, and Bailey et al. (2014) praise waiting six months after announcing a strategy, but neither tests whether six months is enough. Bailey and López de Prado (2012) give the minimum track record length, counted in observations at the returns' own frequency, and López de Prado et al. (2026) add its power. Practitioners speak in months, while the statistics speaks in observations, and the two agree only once the relation between them is worked out.

A paper trade must also be planned for an edge. Published stock predictors earned 26% less after their sample and 58% less after publication (McLean & Pontiff, 2016). Published equity anomalies lost about half their Sharpe ratio after publication (Falck et al., 2022). A paper trade planned for the backtest's own Sharpe ratio may therefore be planned for an edge that is not there.

This paper answers the project's fifth research question, how long to paper trade ([`docs/research-questions.md`](../../docs/research-questions.md), RQ5). The contributions are these:

- The calendar time that a paper trade of returns needs, about $6.2/S^2$ years at 5% and 80% power, which does not depend on the sampling frequency to first order. Bets, whose edge per bet is fixed, are counted in bets.
- A simulation of paper trades at five horizons, which measures three stopping rules: a fixed length, a test at every monthly look, and a sequential probability ratio test.
- The same measurement for seasonal bets, counted in seasons, and for a true edge that is half the planned one.

## Related work

Lo (2002) shows that a Sharpe ratio's standard error depends on the frequency of its returns, and that annualising by $\sqrt{q}$ is valid only for independent returns. Bailey and López de Prado (2012) invert the probabilistic Sharpe ratio to give the minimum track record length: the observations needed for the estimated Sharpe ratio to exceed a threshold with a given confidence. For an annual Sharpe ratio of 2 against 1 at 95%, they give 2.73, 2.83 and 3.24 years with daily, weekly and monthly returns. López de Prado et al. (2026) add the power of the test against a chosen alternative, and a sequential false-discovery control for approving strategies one at a time.

Wald (1945) gives the sequential probability ratio test, which stops as soon as the evidence favours one of two hypotheses by a set ratio. We apply a version of it to paper trades, with the variance estimated from the record, and measure how long it takes and how often it errs.

McLean and Pontiff (2016) and Falck et al. (2022) measure the decay of published signals, which sets the edge a paper trade should expect. Evans (2010) shows the bias of incubation: incubated funds outperformed other new funds by 3.50% a year in four-factor alpha during incubation, and by 0.03% in their first 36 months after opening. Kaunitz et al. (2017) show that at odds near 2.3, a bet's return has a standard deviation of about 1.15, so a 3% edge needs thousands of bets. Yu et al. (2025) rank trading agents on 50 days of live trading, which is far too short to tell their Sharpe ratios apart.

## Method

**The question.** A candidate has passed its backtest, and its paper trade starts. The paper trade must confirm the candidate when it has the planned edge, and reject it when it has none. A paper trade here is a record of returns on data that the strategy never saw, with the backtest's costs charged and no money at risk.

**The planned edge.** A paper trade is planned for a live annual Sharpe ratio $S$, the Sharpe ratio of its excess returns, annualised by $\sqrt{q}$ for $q$ periods a year. We report $S$ = 0.5, 1 and 1.5. The project's decision rule does not halve a backtest's Sharpe ratio, because the paper trade stands in for that decay. A planner who expects the evidence's decay of about half would plan for $S = S_b/2$, so these values are also the backtests of 1, 2 and 3 halved.

**Calendar time.** A one-sided test of a zero mean at level $\alpha$ with power $1-\beta$, on $n$ independent returns with per-period Sharpe ratio $s$, needs about

$$
n = \left(\frac{z_{\alpha} + z_{\beta}}{s}\right)^2
$$

observations, where $z_\alpha$ and $z_\beta$ are normal quantiles. With $q$ periods a year, $s = S/\sqrt{q}$, so $n = q\,(z_\alpha + z_\beta)^2 / S^2$, and the calendar time is

$$
T = \frac{n}{q} = \frac{(z_\alpha + z_\beta)^2}{S^2}.
$$

The frequency cancels. At $\alpha = 0.05$ and $\beta = 0.2$, $(z_\alpha + z_\beta)^2 = 6.18$, so $T = 6.18/S^2$ years: 24.7 years at $S = 0.5$, 6.2 years at $S = 1$, and 2.75 years at $S = 1.5$. The result is first order in $s$. Under the alternative, the t-statistic's variance is about $1 + s^2/2$, which adds 0.2% to the length at daily $S = 1$ and 28% at quarterly $S = 1.5$. That second-order term is why Bailey and López de Prado's (2012) monthly length exceeds their daily one. So sampling a given strategy's returns more often does not shorten the test to first order, and lengthens it only a little at low frequencies.

Bets differ. When more bets are placed at the same edge, each bet keeps its edge, so the annual Sharpe ratio rises and the calendar time falls. Whether a faster strategy has more independent bets, or the same edge sampled more finely, is a property of the strategy, not of the test.

**Three stopping rules.** A look is a test of the record so far. Looks fall every $\mathrm{round}(q/12)$ periods: monthly for daily and monthly returns, every 4 weeks for weekly returns, every 136 hours for hourly returns, and each quarter for quarterly returns. A first run showed that a look at one or two observations, with the variance estimated from them, could decide at once. So no look comes before 20 observations. The fixed rule tests once, and is not subject to this floor.

- **Fixed.** Run the $n$ observations above, then test once: confirm if the t-statistic exceeds $z_\alpha = 1.645$. The t-statistic uses the sample variance.
- **Peek.** At every look, confirm if the t-statistic exceeds 1.645. If no look passes by the cap, the paper trade is not confirmed.
- **Sequential.** At every look, compute the log-likelihood ratio of the planned mean $\mu_1$ against zero, $\Lambda_n = (\mu_1/\hat\sigma^2)\left(\sum_t r_t - n\mu_1/2\right)$, with $\hat\sigma^2$ the sample variance of the record so far. Confirm when $\Lambda_n \ge \ln((1-\beta)/\alpha) = 2.77$, and reject when $\Lambda_n \le \ln(\beta/(1-\alpha)) = -1.56$. These are Wald's (1945) boundaries. With the variance estimated and looks only monthly, this is a plug-in approximation to his test.

Every paper trade is capped at 30 years. A sequential paper trade with no decision by the cap is undecided, and its decision time is counted at the cap.

**Experiment 1: horizons.** Returns are normal with unit variance and mean $S/\sqrt{q}$, or mean zero for a paper trade with no edge. The horizons are hourly ($q$ = 1,638, at 6.5 hours a trading day), daily (252), weekly (52), monthly (12) and quarterly (4).

**Experiment 2: fat tails.** The daily cells again, with Student-t shocks with 4 degrees of freedom, scaled to unit variance. Fat tails are tested only at the daily horizon.

**Experiment 3: seasonal bets.** Each bet is at decimal odds of 2.3, and wins with probability $(1+e)/2.3$, so its expected return per unit staked is $e$. The planned edge is $e = 3\%$, and the null is $e = 0$. A bet's return has a standard deviation of 1.144, so its Sharpe ratio is 0.026, and the fixed length is 8,987 bets. A season has 26 bets a week for 38 weeks, 988 bets, and each week is a look.

**Experiment 4: a larger decay.** The daily and monthly cells at $S$ = 1 and 1.5, and the bets, with a true edge of half the planned one. The rules still plan for the full edge.

**Measures.** For each cell and rule, the confirmation rate is the share of replicates confirmed, with its Wilson 95% interval. With the planned edge it is the rule's power, and with none, its false confirmation rate. For the sequential rule, we also report the median and the 90th percentile of the years to a decision. Each cell has 2,000 replicates, so a rate near 5% has an interval of about one percentage point either side.

**The setting.** The returns and bets are synthetic, with no costs and no tax, and no real strategy was tried. The parameters were set before the first run, and the 20-observation floor was added after it, for the reason above. The seeds are set in the code (Appendix A).

## Does the length depend on the horizon?

**Question.** Does the fixed length give the planned 5% level and 80% power at every horizon, and how long is it in calendar time?

**Result.** The fixed length's power is 79.0% to 83.1% across the five horizons and three Sharpe ratios (Table 1). Its length in years is the same at the three finer horizons, 24.7, 6.2 and 2.75 years at $S$ = 0.5, 1 and 1.5, and 24.75 and 6.25 years at the two coarser ones, from rounding up the count (Figure 1). Its false confirmation rate is 3.8% to 6.7%. The rate is close to 5% wherever the fixed length is long. Two cells exceed 5% with intervals that exclude it: monthly returns at $S = 1.5$, 6.0% at 33 observations, and quarterly returns at $S = 1.5$, 6.7% at 11 observations. With so few observations, a normal critical value is too lenient for a t-statistic.

**Figure 1.** The years to a decision for paper trades with the planned edge: the fixed length (dash), and the median (dot) and 90th percentile of the sequential test, by horizon and planned live Sharpe ratio. The Sharpe ratios appear one at a time. Each cell has 2,000 replicates, capped at 30 years.

![The years a paper trade needs, by horizon and live Sharpe ratio](media/lengths.svg)

**Table 1.** Each rule's confirmation rate with the planned edge (power) and with none (false confirmation), and the sequential test's median years to a decision, at a planned live Sharpe ratio of 1. Each cell has 2,000 replicates.

| Horizon | Fixed years | Fixed: power | Fixed: false | Peek: false | Sequential: power | Sequential: false | Sequential: median years, edge | Sequential: median years, none |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hourly | 6.18 | 81.6% | 4.7% | 37.8% | 82.0% | 4.5% | 3.6 | 2.2 |
| Daily | 6.19 | 80.2% | 4.6% | 38.2% | 83.3% | 4.2% | 3.6 | 2.1 |
| Weekly | 6.19 | 79.1% | 4.9% | 33.9% | 80.9% | 4.8% | 3.4 | 2.1 |
| Monthly | 6.25 | 83.1% | 5.3% | 28.9% | 84.7% | 5.4% | 3.3 | 2.3 |
| Quarterly | 6.25 | 79.7% | 5.7% | 22.7% | 91.5% | 3.9% | 5.3 | 5.0 |

The lengths are long. At a live Sharpe ratio of 1, a fixed test needs about six years of paper trading. The six-month rules of Wiecki et al. (2016) and Bailey et al. (2014) are a twelfth of that. At a live Sharpe ratio of 0.5, a fixed test needs 25 years.

## Does peeking or a sequential test change the length?

**Question.** A paper trade is watched as it runs. What happens when it is tested at every look, and can a sequential test decide sooner without losing control of its errors?

**Result.** Testing at every monthly look confirms 28.9% to 38.2% of paper trades with no edge at a live Sharpe ratio of 1 over the 30-year cap, against a nominal 5% (Figure 2). The rate is lower at the quarterly horizon, 22.7%, because its looks are fewer and start after 20 quarters. Each look is another chance for noise to cross the line, so the rate depends on the number of looks and on the cap.

**Figure 2.** The share of 2,000 replicates with no edge that each rule confirms, with 95% intervals, by horizon at a planned live Sharpe ratio of 1, and for bets with a planned 3% edge. The grey line is 5%.

![The false confirmation rates of the fixed-length test, peeking at every look, and the sequential test](media/false-confirmations.svg)

The sequential test keeps its false confirmations at 1.6% to 5.4% across the cells with no edge. Its power depends on the Sharpe ratio. At $S$ = 1 and 1.5, on the four horizons looked at monthly, it is 80.9% to 88.4%, close to the planned 80%. At $S = 0.5$, it is 70.4% to 72.3%, and 10.1% to 11.9% of paper trades with the edge are still undecided at the cap.

It decides sooner than the fixed test when the edge is as planned or absent. At $S = 1$, on the four horizons looked at monthly, its median decision comes after 3.3 to 3.6 years with the edge and 2.1 to 2.3 years with none, about half the fixed length of 6.2 years. At $S = 1.5$, its median is 1.5 to 1.9 years with the edge, 53% to 70% of the fixed length. Its decisions spread widely: at $S = 1$, the 90th percentile with the edge is 8.0 to 8.4 years, beyond the fixed length.

At the quarterly horizon, the 20-observation floor sets the first look at 5 years. At $S$ = 1 and 1.5, the median decision falls at or just after that first look, at 5.0 to 5.3 years, so the quarterly medians show the floor rather than the test. The fixed test, which has no floor, decides at 2.75 years at $S = 1.5$.

## Does a larger decay, fat tails or betting change the answer?

**Question.** What happens when the true edge is half the planned one, when returns have fat tails, and when the record is a season of bets?

**Result.** With a true edge of half the planned one, every rule loses most of its power. The fixed test confirms 34.0% to 36.9% of paper trades, and the sequential test 35.8% to 40.7% (Table B1). The sequential test is then slower: at daily $S = 1$, its median decision comes after 3.8 years and its 90th percentile after 10.8 years, against a fixed length of 6.2 years. Between the two planned hypotheses, the evidence favours neither for longer.

Fat tails change little at the daily horizon. With Student-t returns, the fixed test's power is 79.5% to 81.5%, and its false confirmation rate 4.7% to 5.0%. The sequential test's power is 83.2% and 84.3% at $S$ = 1 and 1.5, and its median at $S = 1$ is 3.5 years with the edge. These match the normal cells within their intervals. A daily paper trade of several years holds over a thousand returns, so its t-statistic is close to normal. This study does not test fat tails at the quarterly horizon, where a record holds a few dozen returns.

The bets need 8,987 bets at a fixed length: 9.1 seasons of 988 bets. The fixed test's power is 79.9% and its false confirmation rate 5.1%. The sequential test's power is 80.2% and its false confirmation rate 4.9%. Its median decision comes after 4.9 seasons with the edge and 3.0 with none, and its 90th percentile after 11.3 and 9.4 seasons. Testing at every weekly look confirms 43.7% of betting records with no edge. By the formula above, a fixed test after one season of 988 bets would have about 21% power.

## Discussion

The results reconcile months and counts. For returns, the observations needed scale with the periods a year, so to first order the calendar time does not depend on the sampling frequency. The second-order term lengthens the test a little at low frequencies, as Bailey and López de Prado's (2012) table shows, which is the sense in which finer data help. For bets, the count is what matters, and the calendar follows from the bets a season. The minimum track record length of Bailey and López de Prado (2012) tests an estimate against a threshold, while the fixed length here adds the power to detect a planned edge. That is the power that López de Prado et al. (2026) also treat.

The lengths depend on the planned edge, by its square. The project's decision rule does not halve a backtest's Sharpe ratio, and plans on the paper trade to show any decay. A paper trade planned for the backtest's own Sharpe ratio of 2 needs 1.5 years at a fixed length. If the live Sharpe ratio is half that, as the decay evidence suggests, the same paper trade has only about a 35% chance to confirm it, as Experiment 4 shows. A planner who expects decay should plan for the decayed edge, at four times the length. Which edge to plan for is a decision for the project's rule, and this paper reports the lengths for both.

Peeking is the practical danger. A paper trade is watched every month, and a rule that confirms at the first passing look confirms 29% to 38% of daily, weekly and monthly paper trades with no edge over 30 years. A sequential test was built to be watched. In these simulations, it kept false confirmations near 5%, and decided in about half the time when the edge was as planned or absent. It also rejects: a paper trade with no edge was stopped after a median of about 2 years at $S = 1$, which frees capital and attention.

The sequential test has two costs. Its decisions spread widely, so some paper trades run longer than a fixed test would have. And when the true edge lies between the two planned values, it takes longer than when the edge is at either value. A cap at the fixed length, with a fixed test at the end, would bound the longest paper trade, at a cost to the error rates that this study does not measure.

## Limitations

- **Independent returns.** Every return is independent with a stable Sharpe ratio. Serial correlation changes the effective number of observations. Lo (2002) shows that at hourly frequencies, small autocorrelations can move the annualisation far.
- **Late decay.** The edge is constant through the paper trade. The decay of published signals was largest three to four years after publication, inside a six-year paper trade.
- **One paper trade.** Each paper trade is judged alone. Running several and promoting the first to confirm is itself a selection, as in incubation, and needs a multiple-testing correction.
- **No costs.** The paper trades have no costs, and the planned Sharpe ratios are after costs by assumption.
- **The floor and the cap.** The 20-observation floor sets the quarterly sequential results, and the 30-year cap sets the rate of peeking.
- **Simple bets.** The bets have one price and a constant edge, and the season is one shape.
- **No review of sequential testing.** The project has no review page yet of Wald (1945) or of group-sequential and always-valid methods (#715).

## Conclusion

To first order, a paper trade of independent returns must run for about $6.2/S^2$ years to confirm a live annual Sharpe ratio $S$ at 5% with 80% power, whatever its sampling frequency. That is 6.2 years at $S = 1$, and four times as long if the backtest's Sharpe ratio is expected to halve. Bets are counted in bets, and a 3% edge at odds of 2.3 needs about 9 seasons of 988 bets. Testing at every look confirms up to 40% of paper trades of returns with no edge, while a sequential probability ratio test keeps false confirmations near 5%. It decides in about half the time when the edge is as planned or absent, and takes longer when the edge falls between. Whether the project's paper-trade stage adopts a sequential test, and which edge it plans for, are changes to its decision rule.

## References

- Bailey, D. H., Borwein, J. M., López de Prado, M., & Zhu, Q. J. (2014). *Pseudo-mathematics and financial charlatanism: The effects of backtest overfitting on out-of-sample performance*. Notices of the American Mathematical Society, 61(5), 458–471. [WMU record](https://scholarworks.wmich.edu/math_pubs/40/).
- Bailey, D. H., & López de Prado, M. (2012). *The Sharpe ratio efficient frontier*. Journal of Risk, 15(2), 3–44. [risk.net](https://www.risk.net/journal-risk/2223785/sharpe-ratio-efficient-frontier).
- Evans, R. B. (2010). *Mutual fund incubation*. The Journal of Finance, 65(4), 1581–1611. [doi.org/10.1111/j.1540-6261.2010.01579.x](https://doi.org/10.1111/j.1540-6261.2010.01579.x).
- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [doi.org/10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers, and how the online sports betting market is rigged*. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M., Lipton, A., & Zoonekynd, V. (2026). *How to use the Sharpe ratio* (ADIA Lab Research Paper Series, No. 19). [SSRN 5520741](https://ssrn.com/abstract=5520741).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Wald, A. (1945). *Sequential tests of statistical hypotheses*. The Annals of Mathematical Statistics, 16(2), 117–186. [doi.org/10.1214/aoms/1177731118](https://doi.org/10.1214/aoms/1177731118).
- Wiecki, T., Campbell, A., Lent, J., & Stauth, J. (2016). *All that glitters is not gold: Comparing backtest and out-of-sample performance on a large cohort of trading algorithms* (Working paper). Quantopian. [SSRN 2745220](https://ssrn.com/abstract=2745220).
- Yu, H., Li, F., & You, J. (2025). *LiveTradeBench: Seeking real-world alpha with large language models*. [arXiv:2511.03628](https://arxiv.org/abs/2511.03628).

## Appendices

### Appendix A: Reproduce

The study needs no data. Every number in this paper comes from one script, with its seed set to 32:

```bash
uv run python scripts/paper_trading_study.py
uv run python scripts/paper_figures.py
```

The first command writes `papers/paper-trading-length/results.jsonl`, one line per cell, in about a minute on 4 processes. The second draws the two figures from it, through `scripts/inference_figures.py`.

The maintainer chose the research question. Claude Opus 5.5, as an agent of the project, designed the study, wrote its code and figures, and wrote this paper. A second agent, which did not write it, reviewed a first draft's numbers, method and citations against the code and the review pages. Its findings led to the larger-decay cells, the sample variance in every rule, the season of 988 bets, and corrections of the claims.

### Appendix B: Every cell

**Table B1.** Each cell's confirmation rates and the sequential test's decision times. "Edge" is the true edge over the planned one. Live Sharpe ratios are a year. Each cell has 2,000 replicates.

| Returns | Horizon | Live Sharpe | Edge | Fixed | Peek | Sequential: confirm | Sequential: reject | Sequential: undecided | Sequential: median years | Sequential: 90th percentile |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| normal | hourly | 0.5 | full | 80.0% | 94.8% | 71.8% | 17.2% | 11.1% | 13.4 | 30.0 |
| normal | hourly | 0.5 | none | 5.2% | 39.4% | 4.0% | 90.0% | 6.1% | 8.1 | 24.3 |
| normal | hourly | 1 | full | 81.6% | 100.0% | 82.0% | 18.0% | 0.0% | 3.6 | 8.0 |
| normal | hourly | 1 | none | 4.7% | 37.8% | 4.5% | 95.6% | 0.0% | 2.2 | 6.2 |
| normal | hourly | 1.5 | full | 80.3% | 100.0% | 84.2% | 15.8% | 0.0% | 1.7 | 3.8 |
| normal | hourly | 1.5 | none | 3.8% | 37.9% | 3.4% | 96.6% | 0.0% | 1.0 | 3.1 |
| normal | daily | 0.5 | full | 79.1% | 94.5% | 70.4% | 17.8% | 11.9% | 13.2 | 30.0 |
| normal | daily | 0.5 | none | 5.6% | 39.8% | 3.9% | 89.4% | 6.8% | 8.3 | 24.5 |
| normal | daily | 1 | full | 80.2% | 100.0% | 83.3% | 16.8% | 0.0% | 3.6 | 8.4 |
| normal | daily | 1 | none | 4.6% | 38.2% | 4.2% | 95.9% | 0.0% | 2.1 | 6.5 |
| normal | daily | 1.5 | full | 79.6% | 100.0% | 83.0% | 17.0% | 0.0% | 1.6 | 3.8 |
| normal | daily | 1.5 | none | 4.6% | 35.8% | 4.9% | 95.1% | 0.0% | 1.0 | 2.8 |
| normal | weekly | 0.5 | full | 80.1% | 95.1% | 70.7% | 19.0% | 10.3% | 13.3 | 30.0 |
| normal | weekly | 0.5 | none | 4.8% | 34.8% | 4.3% | 89.8% | 5.9% | 8.2 | 24.2 |
| normal | weekly | 1 | full | 79.1% | 100.0% | 80.9% | 19.2% | 0.0% | 3.4 | 8.4 |
| normal | weekly | 1 | none | 4.9% | 33.9% | 4.8% | 95.2% | 0.0% | 2.1 | 6.5 |
| normal | weekly | 1.5 | full | 79.4% | 100.0% | 81.6% | 18.4% | 0.0% | 1.5 | 3.6 |
| normal | weekly | 1.5 | none | 5.0% | 35.4% | 5.2% | 94.8% | 0.0% | 1.0 | 3.0 |
| normal | monthly | 0.5 | full | 80.2% | 95.1% | 71.3% | 18.2% | 10.5% | 12.3 | 30.0 |
| normal | monthly | 0.5 | none | 5.1% | 30.1% | 4.5% | 90.0% | 5.5% | 8.0 | 23.8 |
| normal | monthly | 1 | full | 83.1% | 100.0% | 84.7% | 15.4% | 0.0% | 3.3 | 8.2 |
| normal | monthly | 1 | none | 5.3% | 28.8% | 5.4% | 94.6% | 0.0% | 2.3 | 6.3 |
| normal | monthly | 1.5 | full | 80.3% | 100.0% | 88.4% | 11.6% | 0.0% | 1.9 | 4.0 |
| normal | monthly | 1.5 | none | 6.0% | 30.2% | 4.5% | 95.6% | 0.0% | 1.7 | 3.3 |
| normal | quarterly | 0.5 | full | 80.2% | 94.3% | 72.3% | 17.7% | 10.1% | 13.0 | 30.0 |
| normal | quarterly | 0.5 | none | 4.6% | 20.1% | 4.6% | 89.8% | 5.7% | 8.5 | 24.0 |
| normal | quarterly | 1 | full | 79.7% | 100.0% | 91.5% | 8.6% | 0.0% | 5.3 | 9.8 |
| normal | quarterly | 1 | none | 5.7% | 22.7% | 3.9% | 96.1% | 0.0% | 5.0 | 8.3 |
| normal | quarterly | 1.5 | full | 79.0% | 100.0% | 96.6% | 3.5% | 0.0% | 5.0 | 6.0 |
| normal | quarterly | 1.5 | none | 6.7% | 20.8% | 1.6% | 98.4% | 0.0% | 5.0 | 5.3 |
| Student-t | daily | 0.5 | full | 79.5% | 94.6% | 70.8% | 18.4% | 10.9% | 12.3 | 30.0 |
| Student-t | daily | 0.5 | none | 5.0% | 38.8% | 4.1% | 90.6% | 5.3% | 7.9 | 23.2 |
| Student-t | daily | 1 | full | 80.5% | 100.0% | 83.2% | 16.8% | 0.0% | 3.5 | 8.3 |
| Student-t | daily | 1 | none | 5.0% | 37.9% | 4.2% | 95.9% | 0.0% | 2.2 | 6.6 |
| Student-t | daily | 1.5 | full | 81.5% | 100.0% | 84.3% | 15.7% | 0.0% | 1.6 | 3.7 |
| Student-t | daily | 1.5 | none | 4.7% | 38.6% | 3.9% | 96.1% | 0.0% | 1.0 | 3.1 |
| bets | seasons | 3% edge | full | 79.9% | 100.0% | 80.2% | 19.7% | 0.1% | 4.9 | 11.3 |
| bets | seasons | 3% edge | none | 5.1% | 43.7% | 4.9% | 95.1% | 0.0% | 3.0 | 9.4 |
| normal | daily | 1 | half | 36.5% | 95.6% | 39.1% | 60.7% | 0.3% | 3.8 | 10.8 |
| normal | daily | 1.5 | half | 34.4% | 100.0% | 35.9% | 64.1% | 0.0% | 1.8 | 5.2 |
| normal | monthly | 1 | half | 34.0% | 94.7% | 39.1% | 60.8% | 0.2% | 3.5 | 10.4 |
| normal | monthly | 1.5 | half | 36.9% | 99.9% | 40.7% | 59.3% | 0.0% | 2.2 | 5.4 |
| bets | seasons | 3% edge | half | 35.3% | 91.3% | 35.8% | 63.2% | 1.0% | 5.0 | 14.6 |

## Addenda

### 2026-11-29

The project now has a review of Wald (1945), [`docs/literature/wald-sequential-tests.md`](../../docs/literature/wald-sequential-tests.md) (#715). Two of its points bear on the sequential rule. First, Wald's bound on the true error rates, $\alpha' + \beta' \le \alpha + \beta$, holds for a true likelihood ratio, not for the plug-in variance used here. The confirmation rates above are measured by simulation, so they stand. Wald's own test for an unknown variance integrates over $\sigma$ and states the alternative in units of $\sigma$ (his §6.2). Second, his error bounds hold for dependent observations when the ratio uses their true joint density, but his expected sample sizes assume independence.
