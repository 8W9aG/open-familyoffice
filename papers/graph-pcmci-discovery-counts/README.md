# Why Do the Graph's PCMCI Builds of 2013 and 2016 Find So Many Links?

The dependency graph of this project tests predictive links between market and macroeconomic series with PCMCI, a method that conditions each link on the other series. Its builds as of 2013 and 2016 found over 5,000 daily links each, against 403 to 1,129 at the builds as of 2007, 2010 and 2020. We made each build's daily PCMCI run again on the build's own data, and changed one thing at a time. The cause is the crisis of 2008 in the fit of those two builds. When the dates from September 2008 to June 2009 are left out, the two runs find 699 and 659 links. When each change is divided by its recent volatility, or replaced by its rank, every build finds 79 to 383 links. The test behind PCMCI assumes that the variance of a sample correlation is $1/n$. In the 2013 and 2016 fits, the median pair's variance was 2.11 and 2.32 times that, against 1.32 to 1.52 at the other dates. The links of PCMCI as built therefore depend on the period of its fit. A follow-up paper will test whether the links of a run on ranks hold better after the build.

**Status:** Published 2026-12-14. Changes since are in the addenda at the end.

## Introduction

A search for predictive links among many time series must decide when a link is significant. A test that is too lenient in some periods finds more links in those periods, and the extra links need not hold later. Financial returns make this a real risk, because their volatility comes in clusters (Engle, 2003), and the volatilities of different assets rise together in a crisis. A test that assumes a constant variance can then treat the correlation of two unrelated series as more precise than it is.

The project's earlier paper built its dependency graph at five dates, 1 January of 2007, 2010, 2013, 2016 and 2020 ([Do the Graph's PCMCI Links Beat Its Granger Links at Other Build Dates?](../graph-edges-build-dates/README.md)). It found that PCMCI's discoveries varied far more across the dates than those of the Granger test. The builds as of 2013 and 2016 found 5,355 and 5,244 PCMCI discoveries, against 385 to 1,102 at the other dates. Their fits had about as many dates as the others, so the length of the fit did not explain the difference. The 2013 build also had PCMCI's lowest lift: its usable links held after the build only 1.2 times as often as a control of links that the build did not select. That paper left the cause open, and noted among its limitations that a test that allows for heteroskedasticity could change PCMCI's results. The issue that followed it named three candidate causes: the crisis of 2008 in the fit, the members that the builds of 2013 and 2016 add, and the size of the parent sets that PCMCI conditions on. This paper tests the three. Our contributions are:

- A rerun of each build's daily PCMCI run on the build's own data, which matches the stored builds exactly.
- Three variants of each run: without the crisis of 2008, on normal scores (ranks), and on changes divided by their recent volatility.
- A measure of how much the variance of a sample correlation exceeds the variance that the test assumes, in each build's fit.
- An answer to which candidate explains the counts, and what it means for the graph's test.

The work bears on question 8 of the project's [research questions](../../docs/research-questions.md), which asks which series help to predict which.

## Related work

PCMCI comes from Runge et al. (2019). It first selects a small set of candidate parents for each series, and then tests each link from a source to a target, given the parents of both ends. The graph runs it with a partial correlation test whose p-value comes from Student's t distribution, the analytic form of the test. Runge et al. (2019) show in simulations that PCMCI keeps its false positives near the chosen level. Their simulated series are linear or mildly nonlinear autoregressions with Gaussian noise, so the noise has no volatility clusters. Their control of false positives is also for each link at its level, not for a false discovery rate over many links. This paper asks what happens when the data have volatility clusters that move together.

That the volatility of returns clusters, and can be forecast, is the finding behind ARCH models. Engle (2003) argues that the error of any estimate from returns must allow for it. A related line of work asks whether the correlation between markets rises in a crisis. Longin and Solnik (2001) find that the correlation between equity markets rises in bear markets, and that it follows the market's trend rather than its volatility. This paper studies a different effect: two series can stay uncorrelated while their volatilities move together, and that alone changes the precision of their sample correlation.

Two remedies for data that are not Gaussian are standard. The first replaces each value by its rank, mapped to the quantiles of a normal distribution. Liu et al. (2009) define a vector $X$ as nonparanormal when there are functions $f_j$ such that $f(X) = (f_1(X_1), \ldots, f_p(X_p))$ is Gaussian. They estimate each $f_j$ from the ranks, with the empirical distribution function scaled by $n/(n+1)$, and use a Winsorized form in high dimensions. Tigramite, the library that runs the graph's PCMCI, offers this transform as a test, `RobustParCorr`. The theory of Liu et al. (2009) assumes independent samples, and the transform corrects the shape of each marginal distribution, not a volatility that changes over time. The second remedy keeps the regression and changes its standard errors. The graph's Granger test does this, with standard errors that allow for heteroskedasticity and autocorrelation (Newey & West, 1987). That difference between the two tests turns out to matter here.

## Method

**The builds.** The graph's members are the series of the project's registry that the graph can read: daily market prices from Yahoo Finance and economic series from FRED. Each member is made stationary by a log change or a plain difference. A build as of a time $T$ reads each value only if it was published by $T$. We built the graph as of 1 January of 2007, 2010, 2013, 2016 and 2020, with the code and the registry of 13 December 2026 (UTC), and the same steps as the earlier paper. Each build runs the Granger test first, and then one PCMCI run for each frequency. A PCMCI run keeps only the members with a Granger discovery at its frequency and at least ten years of history, cut to the dates that they all share. It fits on all but the last fifth of those dates.

**The daily run.** The extra discoveries of 2013 and 2016 are almost all daily, so this paper studies the daily run alone. Its first step, PC1, selects each member's parents among the lags 1 to 5 of every member, at the level $\alpha_{PC} = 0.05$. Its second step, MCI, tests each link from a source to a target at a lag from 1 to 5, given the parents of both ends. A link is a *discovery* when its q-value is at most 0.10. The q-value is the p-value adjusted by the procedure of Benjamini and Hochberg (1995). In the build, q is computed over the links of every frequency. In the reruns, it is computed over the daily run's links alone, so that the variants compare with each other. The two counts differ: the 2013 build has 5,162 daily discoveries under its own q and 5,650 under the daily q, and the 2016 build 5,014 and 5,923.

**The rerun and its variants.** For each build, the rerun reads the build's Granger links from its store, and makes the daily run's data again with the build's own steps. It then runs PC1 and MCI on the fit, unchanged and under three variants:

- *Without the crisis.* The dates from 1 September 2008 to 30 June 2009 are set missing: the month that Lehman Brothers failed, and the nine months after it. The test then leaves out each sample whose lags reach into those dates. This removes the 217 weekdays of that span from the graph's daily grid, about a tenth of the 2013 and 2016 fits, and no date of the other fits.
- *On normal scores.* Each member's changes on the fit are replaced by their ranks, mapped to the normal quantiles, as $\Phi^{-1}(r/(n+1))$, where $r$ is the rank and $n$ the number of changes. This is the estimator of Liu et al. (2009) without Winsorizing, made once on each column.
- *On changes over their volatility.* Each change is divided by the member's volatility on the day before, $\sigma_{t-1}$, the square root of an exponentially weighted mean of the squared changes with weight 0.94 on the previous value. The first 20 changes of each member seed the mean and are set missing. This is the remedy that the project's review of VAR-LiNGAM proposes for volatility clusters ([VAR-LiNGAM](../../docs/literature/var-lingam.md)).

**The candidates.** Each candidate cause makes a prediction. If the crisis of 2008 causes the counts, then the run without the crisis finds as few links as the other dates, and so do the two variants that weigh the crisis less. If the members that join by 2013 cause them, then the run on the same members without the crisis still finds many links, and the discoveries concentrate on a few members. If small parent sets cause them, then PC1 selects fewer parents at 2013 and 2016 than at the other dates.

**The variance that the test assumes.** Let $x$ and $y$ be the changes of two members, with mean 0, and let $\hat\rho$ be the sample correlation of $x_{t-1}$ and $y_t$ over $n$ dates. When the two are unrelated, the analytic test takes the variance of $\hat\rho$ to be about $1/n$. That holds for independent samples. Suppose instead that $x$ and $y$ are uncorrelated at every lag, and that $y_t$ has mean 0 given the past of both series, but that their volatilities move together. An example is $x_t = \sigma_t u_t$ and $y_t = \sigma_t v_t$, with $u$ and $v$ independent noise and one shared volatility $\sigma_t$. Then the variance is about $\kappa / n$, with

$$
\kappa = \frac{E\left[x_{t-1}^2 \, y_t^2\right]}{E\left[x^2\right] E\left[y^2\right]} .
$$

This follows from the central limit theorem for the mean of $x_{t-1} y_t$, whose terms are then uncorrelated over time. It is the variance that standard errors that allow for heteroskedasticity estimate for a regression slope (Newey & West, 1987). When the volatilities of the two members are high on the same dates, $\kappa$ is above 1, and the test's statistic is too large by a factor of about $\sqrt{\kappa}$. Its use as a measure of PCMCI's test is our step, and it treats a plain correlation. MCI's partial correlation is a correlation of residuals, and we assume that the same factor applies to it approximately. We compute $\kappa$ for every ordered pair of the daily run's members, on the changes of the fit and on their normal scores.

The first figure is animated: it adds each variant in turn to the run as built, so that each is read against it.

## Which variant brings the counts in line?

The first question is whether the extra links of 2013 and 2016 survive when the crisis of 2008 weighs less in the fit. The reruns as built match the builds: they find 403, 1,129, 5,650, 5,923 and 662 daily discoveries at the builds of 2007, 2010, 2013, 2016 and 2020. These are the counts of the stored builds under the same q, so the rerun reads the same data with the same members.

![Without the crisis of 2008, or on ranks or scaled changes, every build's daily run finds 79 to 1,129 links. As built, the 2013 and 2016 runs find over 5,000](media/counts.svg)

**Figure 1.** The daily PCMCI run's discoveries at each build date, as built and under three variants: without the dates from September 2008 to June 2009, on normal scores, and on changes divided by their volatility the day before. The variants appear in turn. The fits of 2007, 2010 and 2020 contain no date of the crisis, so the run without it equals the run as built there.

Every variant removes the peak (Figure 1, Table 1). Without the crisis, the 2013 run finds 699 links, not 5,650, and the 2016 run finds 659, not 5,923. That is within the range of 403 to 1,129 of the other dates. Removing a tenth of the fit's dates thus removes 88% and 89% of the discoveries. On normal scores, the five builds find 102 to 383 links, and on scaled changes 79 to 288. The ratio of the highest count to the lowest falls from 14.7 as built to 3.8 on normal scores and 3.6 on scaled changes.

The variants also cut the counts at the dates without the crisis, but by less. On normal scores, the 2007 run finds a quarter of its links as built, and the 2020 run a third. At 2013 and 2016, the runs on normal scores find 4% and 6% of their links as built. So heavy tails inflate the counts at every date, and most at the two dates whose fit spans 2008.

**Table 1.** The daily run's discoveries by build date and variant, with the fit's span. q is computed over the daily run's links.

| Build | Fit | Members | As built | Without the crisis | Normal scores | Scaled changes |
|---|---|---|---|---|---|---|
| 2007 | Oct 1996 to Dec 2004 | 134 | 403 | 403 | 102 | 79 |
| 2010 | Nov 1999 to Dec 2007 | 146 | 1,129 | 1,129 | 278 | 86 |
| 2013 | Jul 2002 to Nov 2010 | 181 | 5,650 | 699 | 247 | 159 |
| 2016 | Nov 2004 to Oct 2013 | 207 | 5,923 | 659 | 383 | 288 |
| 2020 | Aug 2009 to Dec 2017 | 225 | 662 | 662 | 228 | 260 |

## Does the test's assumed variance hold in each fit?

The second question is why the crisis has so large an effect. The measure is the factor $\kappa$ by which the variance of a lag-1 correlation between two uncorrelated members exceeds the $1/n$ that the test assumes. A factor of 1 means that the test's p-values are right for that pair, and a factor of 2 means that its statistic is about 1.4 times too large.

![In the fits that span 2008, the typical pair's correlation varies 2.1 to 2.3 times as much as the test assumes. On normal scores, the factor is 1.15 to 1.35](media/kappa.svg)

**Figure 2.** The median of $\kappa$ over every ordered pair of the daily run's members, at each build date, on the changes as built and on their normal scores. The grey line marks a factor of 1, at which the test's assumed variance holds.

The factor follows the counts (Figure 2). Its median was 1.34, 1.52, 2.11, 2.32 and 1.32 at the builds of 2007, 2010, 2013, 2016 and 2020. The share of pairs with $\kappa$ above 2 was 6%, 17%, 55%, 65% and 8%. So in the fits of 2013 and 2016, more than half of the pairs had a test statistic too large by a factor of about 1.4 or more. A factor of 1.4 moves a statistic that should be 2 to 2.8, and one that should be 3 to 4.2. Over 160,000 links, that shifts many of them below the threshold of the false discovery rate. The members' tails tell the same story: the median excess kurtosis of a member's changes was 4.3, 5.2, 7.7, 8.4 and 4.6 at the five dates.

On normal scores, the median factor is 1.15 to 1.35 at every date. Ranks cap the size of a single change, but they keep the timing of the large ones, so the factor does not fall to 1. That may explain why the runs on normal scores still find more links at 2016 than at 2007. The scaled changes address the timing directly, and they give the lowest counts at four of the five dates.

## Do the members or the parent sets explain the counts?

The two other candidates do not fit the results. The members that join by 2013 do not explain the counts, because the 2013 run without the crisis has the same 181 members and finds 699 links. The 2020 run also has more members, 225, and finds 662 links. The discoveries are not concentrated on a few new members either. The 15 members with the most discoveries account for 20% and 17% of the discoveries' ends at 2013 and 2016. That is less than the 23% to 29% of the other dates. Those members are mostly financial firms that the crisis hit, such as MetLife, Goldman Sachs, Regions Financial, Morgan Stanley, Citigroup and Bank of America, together with the yen. They are firms at the centre of the crisis, not members that joined late, although this paper did not measure each member's volatility. The discoveries are also not mainly of one kind: 90% and 77% of them join two market series, close to the 85% and 77% of the links tested.

The parent sets were not smaller at 2013 and 2016. PC1 selected a mean of 14.0, 16.6, 15.0, 16.2 and 9.7 parents for each member at the five dates, so the two dates with the most discoveries had parent sets of a usual size. Every member had at least one parent at every date. The variants shrink the parent sets as well: on normal scores, the mean is 7.6 to 11.4. That fits the same explanation, because PC1 uses the same test as MCI, and a lenient test admits more parents. It does not fully fit the parents as built, though: those of 2013 and 2016 were not larger than those of 2010, where the factor of the next section is lower.

## Discussion

The results point to one cause. The fits of the 2013 and 2016 builds span the crisis of 2008, and in that period the volatilities of most members rose together. The analytic partial correlation test takes the variance of the correlation of two uncorrelated series to be $1/n$, as for independent samples. In those fits, the median pair's variance was more than twice that, so the test found significance where there was none. Without the crisis, the counts fall into the range of the other dates. On ranks or on scaled changes, they fall at every date. Neither the members nor the parent sets fit the pattern.

The graph's two methods differ in exactly this respect, which is consistent with the jump in PCMCI's counts alone. The Granger test of the graph uses standard errors that allow for heteroskedasticity (Newey & West, 1987). Those errors have their own limits with tails as heavy as these, and this paper did not test them. Its discoveries grew steadily with the number of members, from 18,940 at 2007 to 35,179 at 2020 in the earlier paper. PCMCI's test takes the variance as constant. The simulations of Runge et al. (2019) that support PCMCI's control of false positives use Gaussian noise without volatility clusters, so they do not cover this case.

The finding also explains a result of the earlier paper. The 2013 build had PCMCI's lowest lift on the window to December 2026: its daily usable links replicated only 1.2 times as often as the control. If most of that build's 5,162 daily discoveries came from an inflated statistic, then most of them were not links at all, and few would replicate. The 2016 build's lift of 2.0 on the same window was also below the lifts of the 2010 and 2020 builds. On the five-year window, the pattern is weaker: PCMCI's lift was 1.9 at 2013, the same as at 2007, and 2.2 at 2016. A test that is too lenient in one period dilutes the links that it finds with false ones, but the lifts show it only on the longer window.

Whether the graph's PCMCI should use a test on ranks is a separate question from whether its counts come in line. They do: on normal scores, the range of counts across the dates narrows from 14.7 to 3.8. But the count is not what the graph needs. It needs links that hold after the build. A test on ranks may also reject true links that a crisis reveals. The answer rests on a refit after the build, as in the earlier paper, of the links that a run on ranks selects. That is the subject of #2990. Until then, the graph keeps its test, because the project's edge suggestions come from Granger's links, whose counts did not jump. Tigramite also offers a variant of PCMCI for regimes, which could treat the crisis as a regime of its own. This paper did not test it.

## Limitations

- **One crisis.** The fits contain one large shared shock, the crisis of 2008. The pattern rests on two builds whose fits span it. The build as of 2020 has no part of 2020 in its fit, and no build tests the shock of that year.
- **The crisis's dates are a choice.** The span from 1 September 2008 to 30 June 2009 is one choice among several. A wider span would remove more of the volatile dates, and the 2013 and 2016 runs without the crisis still find somewhat more links than the 2007 run.
- **The variance factor is an approximation.** The formula for $\kappa$ treats a plain lag-1 correlation of two series with no autocorrelation. MCI tests a partial correlation at lags 1 to 5, given the parents. We assume that the factor carries over, and we have not measured it on the residuals.
- **Counts, not truth.** A lower count does not show that the remaining links are true, and a higher count does not show that every extra link is false. The data have no known true graph. The refit after the build in #2990 is the test of which links hold.
- **The rerun's q.** The reruns compute q over the daily run's links, and the builds over every frequency's links. The two dates with the most links are the same under both, but their order swaps: 2013 has more under the build's q, and 2016 under the daily q.
- **Dependent tests.** The procedure of Benjamini and Hochberg (1995) controls the false discovery rate for independent tests. The graph's tests share series, lags and dates, so the 10% rate is approximate even when each p-value is right. When the p-values are too small, as here, no form of the procedure restores the rate.
- **Fresh data.** The builds read the project's data again on 14 December 2026 (UTC). Their daily usable links match those of the earlier paper's builds at four dates, and differ by one at 2013, so the data changed little in two days.

## Conclusion

The graph's PCMCI builds as of 2013 and 2016 find five to fifteen times the links of the other dates because their fits span the crisis of 2008. In those fits, the volatilities of the members rose together, and the analytic partial correlation test understated the variance of a correlation by a median factor of more than 2. Without the crisis, or on ranks, or on changes scaled by their volatility, the two builds find as few links as the others. Neither the members nor the parent sets explain the counts. Issue #2990 asks whether a run on ranks gives links that hold better after the build.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- Engle, R. F. (2003). *Risk and volatility: Econometric models and financial practice*. Nobel lecture, 8 December 2003. [nobelprize.org](https://www.nobelprize.org/uploads/2018/06/engle-lecture.pdf).
- Liu, H., Lafferty, J., & Wasserman, L. (2009). *The nonparanormal: Semiparametric estimation of high dimensional undirected graphs*. Journal of Machine Learning Research, 10, 2295–2328. [jmlr.org/papers/v10/liu09a.html](https://jmlr.org/papers/v10/liu09a.html).
- Longin, F., & Solnik, B. (2001). *Extreme correlation of international equity markets*. The Journal of Finance, 56(2), 649–676. [doi.org/10.1111/0022-1082.00340](https://doi.org/10.1111/0022-1082.00340).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Runge, J., Nowack, P., Kretschmer, M., Flaxman, S., & Sejdinovic, D. (2019). *Detecting and quantifying causal associations in large nonlinear time series datasets*. Science Advances, 5(11), eaau4996. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996).

## Appendices

### Appendix A: Reproduce

The series are private: they stay on the project's Modal Volume, and only counts and statistics of the links and the members are published. With access to the Volume, stage the two datasets that the graph reads, build the graph at each date in its own store, and run the analysis on each build:

```bash
STAGE=$(mktemp -d /tmp/ofo-graph-XXXXXX); mkdir -p "$STAGE/observations"
cd "$STAGE/observations"
modal volume get open-familyoffice-data observations/yahoo-finance .
modal volume get open-familyoffice-data observations/fred .
cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
OUT=papers/graph-pcmci-discovery-counts/results.jsonl; : > "$OUT"
for YEAR in 2007 2010 2013 2016 2020; do
  AS=$YEAR-01-01T00:00:00+00:00
  mkdir -p "$STAGE/s$YEAR"; ln -s "$STAGE/observations" "$STAGE/s$YEAR/observations"
  uv run open-familyoffice graph --store "$STAGE/s$YEAR" --as-of $AS
  uv run python scripts/graph_pcmci_counts.py --store "$STAGE/s$YEAR" --as-of $AS --out "$OUT"
done
uv run python scripts/paper_figures.py
```

Each build took 10 to 30 minutes on a machine of 24 cores, and each analysis about 25 minutes, most of it in the four PCMCI runs. Nothing is drawn at random. The Volume's data were read at about 00:30 UTC on 14 December 2026. Each line of `results.jsonl` names its build and its experiment: `kinds` and `members` count the stored build's daily discoveries, `panel` describes the daily run's data, and `rerun` gives one variant's run. The code is `scripts/graph_pcmci_counts.py`, `open_familyoffice/graphs.py`, `open_familyoffice/graph.py` and `open_familyoffice/pcmci_parallel.py`.

### Appendix B: The runs

**Table 2.** Each daily run's data and PC1's parent sets. Kurtosis is the median excess kurtosis of a member's changes on the fit, and an extreme change is one more than six standard deviations from the member's mean. The parents are the mean number that PC1 selected for each member, as built and on normal scores.

| Build | Members (FRED) | Fit dates | Kurtosis | Extreme changes | Median κ | κ above 2 | Parents as built | Parents on normal scores |
|---|---|---|---|---|---|---|---|---|
| 2007 | 134 (11) | 2,122 | 4.3 | 231 | 1.34 | 6% | 14.0 | 11.3 |
| 2010 | 146 (12) | 2,117 | 5.2 | 312 | 1.52 | 17% | 16.6 | 11.4 |
| 2013 | 181 (14) | 2,175 | 7.7 | 668 | 2.11 | 55% | 15.0 | 8.9 |
| 2016 | 207 (25) | 2,320 | 8.4 | 812 | 2.32 | 65% | 16.2 | 8.9 |
| 2020 | 225 (26) | 2,166 | 4.6 | 407 | 1.32 | 8% | 9.7 | 7.6 |

### Appendix C: Who did the work

The maintainer asked for this study in the issue that followed the earlier paper. Claude Opus 5.5, as an agent of the project, ran the builds and the analysis, wrote the analysis script, and wrote this paper and its figures.

## Addenda

### 15 December 2026: build as of 2023 (the shock of 2020)

Issue #3049 asked for an out-of-sample test on the shock of 2020. Because the daily run fits on the first 80% of its common window, a build as of 1 January 2022 fits only through 27 December 2019. The first 1 January build whose fit spans March to June 2020 is 1 January 2023. Its fit runs from 23 July 2012 to 27 November 2020 across 245 members (219 market, 26 FRED) and 2,180 weekdays.

We built the graph as of `2023-01-01T00:00:00+00:00` from the Modal Volume on 15 December 2026 and reran the daily run with `scripts/graph_pcmci_counts.py --crisis 2020-03-01 2020-06-30` (raw output in `addendum-2023.jsonl`). The explanation holds out of sample:

| Build | Fit | Members | As built | Without the crisis | Normal scores | Scaled changes | Median κ | κ on scores |
|---|---|---|---|---|---|---|---|---|
| 2007 | Oct 1996 to Dec 2004 | 134 | 403 | 403 | 102 | 79 | 1.34 | 1.18 |
| 2010 | Nov 1999 to Dec 2007 | 146 | 1,129 | 1,129 | 278 | 86 | 1.52 | 1.26 |
| 2013 | Jul 2002 to Nov 2010 | 181 | 5,650 | 699 | 247 | 159 | 2.11 | 1.33 |
| 2016 | Nov 2004 to Oct 2013 | 207 | 5,923 | 659 | 383 | 288 | 2.32 | 1.35 |
| 2020 | Aug 2009 to Dec 2017 | 225 | 662 | 662 | 228 | 260 | 1.32 | 1.15 |
| **2023** | **Jul 2012 to Nov 2020** | **245** | **5,524** | **416** | **266** | **331** | **3.26** | **1.30** |

The 2023 build finds 5,524 daily discoveries under daily q (4,893 under the build's q, 1,540 usable), matching the peaks of 2013 and 2016. Leaving out the 87 weekdays from March to June 2020 (4% of the fit) removes 92% of the discoveries, leaving 416. Normal scores leave 266 links, and scaled changes leave 331. The median variance factor κ rises to 3.26, with 73% of pairs above 2, and falls to 1.30 on normal scores. Median excess kurtosis reaches 13.1 (1,079 extreme changes), and PC1's mean parent set drops from 15.4 as built to 9.8 on normal scores. The shock of 2020 is shorter and sharper than 2008, which lifts κ and kurtosis even higher while producing the same jump in PCMCI's discoveries.
