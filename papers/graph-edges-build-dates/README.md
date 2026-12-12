# Do the Graph's PCMCI Links Beat Its Granger Links at Other Build Dates?

A dependency graph of predictive links between series can find its links with a test of each pair alone, the Granger regression, or with PCMCI, which conditions each link on the other series. An earlier paper of this project found that PCMCI's usable links held better than Granger's after a build as of 2020, but worse after a build as of 2007, with windows after the build of 7 and 20 years. We built the graph at five dates, 1 January of 2007, 2010, 2013, 2016 and 2020. We refitted each build's links with each method's own test, on the five years after the build and on all the data to December 2026. Among daily links on the five-year window, Granger's usable links replicated 2.5 to 4.8 times as often as a control of links that the build did not select, with a median of 4.1. PCMCI's usable links did so 1.9 to 4.8 times, with a median of 2.2. PCMCI's lift beat Granger's only at the 2020 build, on both windows. Therefore, the project keeps Granger's links as its edge suggestions.

**Status:** Published 2026-12-11. Changes since are in the addenda at the end.

## Introduction

A search over many time series for links that predict one another must choose its test. A test of one pair at a time is simple and has power, but it cannot tell a direct link from a link that a third series drives. A test that conditions each pair on the other series should find fewer such false links. PCMCI is a method of the second kind: it first selects a small set of candidate parents for each series, and then tests each link given the parents of both ends (Runge et al., 2019). Which of the two kinds finds links that hold on later data is an empirical question, and its answer can depend on the period.

This project has asked the question twice. The first paper froze a build of its dependency graph at 1 January 2020 and refitted the build's links on the data after that date ([Do predictive links between market and macro series hold after the search that found them?](../graph-edges-out-of-time/README.md)). The second paper refitted the PCMCI links with PCMCI itself, so that the test after the build was the method's own. It also added a build as of 2007 ([Do the Graph's PCMCI Links Hold After the Build When PCMCI Itself Tests Them?](../graph-edges-pcmci-refit/README.md)). After the 2020 build, PCMCI's daily usable links replicated 6.2 times as often as the control. Granger's did so 4.4 times. After the 2007 build, the lifts were 1.9 and 2.3. That paper named two limits: two dates cannot show which result is typical, and its windows after the build were 7 and 20 years long, so they were not comparable. This paper removes both limits. Our contributions are:

- Builds of the graph at five dates, three years apart from 2007 to 2016, and at 2020.
- A refit of each build's links on a window of five years after the build, so that every date has a window of the same length, beside the refit on all the data to December 2026.
- A decision on whether the project's edge suggestions should favour PCMCI's links over Granger's.

The work bears on question 8 of the project's [research questions](../../docs/research-questions.md), which asks which series help to predict which.

## Related work

Two lines of work bear on this paper: methods that test a link between two time series given the other series, and checks of a search's links on data that the search did not see. The graph's Granger test is a regression fitted with the statsmodels library (Seabold & Perktold, 2010). It asks whether the past of one series improves the forecast of another beyond the other's own past. Runge et al. (2019) show in simulations that PCMCI keeps its false positives near the chosen level while it keeps high power, and that a Granger test that conditions on every series loses power quickly as series are added. Their evidence on false positives comes from simulated series that meet the method's assumptions, and the authors name as the strongest assumption that no common driver is hidden. Market and macroeconomic series have hidden common drivers, heavy tails and changes of regime, so a test on real data must show whether the method's advantage carries over.

The second line is the decay of predictors after the sample that found them. McLean and Pontiff (2016) find that published predictors of stock returns earn less after their sample ends, and less again after publication. The earlier papers of this project applied that idea to a search: they froze a build of the graph and counted how many of its links still held after the build. A single build date gives one draw of the period after the build, and the 2020 and 2007 builds disagreed. This paper takes their setup without change and adds dates, so that the comparison rests on more than one period.

## Method

**The graph and its builds.** The graph's members are the series of the project's registry that the graph can read: daily market prices from Yahoo Finance and economic series from FRED. Each member is made stationary by a log change or a plain difference. A build as of a time $T$ reads each value only if it was published by $T$, and reads each FRED value in its earliest stored vintage. We ran five builds, as of $T$ = 1 January of 2007, 2010, 2013, 2016 and 2020, with the code of the monthly build and the registry of 11 December 2026 (UTC). Each method adjusts its p-values over its whole build with the procedure of Benjamini and Hochberg (1995). We call the adjusted p-value of a link its q-value, as the graph's code does. It is not the q-value of Storey. The paper that introduced the graph describes the members, the dating of each value and the two methods in full ([Which macro and market series predict which?](../dependency-graph/README.md)).

**The two methods.** The Granger test fits, for each ordered pair and each lag $L$ from 1 to 5, a regression of the target on its own $L$ lags and the source's $L$ lags. PCMCI runs once over all the members at each frequency, after it keeps only members with a Granger discovery at that frequency and with at least ten years of history, cut to the dates that they all share. Its first step, PC1, selects each member's candidate parents at the level $\alpha_{PC} = 0.05$. Its second step, MCI, tests each link from a source to a target at a lag from 1 to 5, given the parents of both ends, with a partial correlation, through the Tigramite library of Runge et al. (2019). Both methods fit on all but the last fifth of the dates before the build.

**The groups of links.** A link is a source, a target, a lag and a method. The build calls a link a *discovery* when $q \le 0.10$. It calls a discovery *usable* when its sign also holds in three separate periods of its fit and in the held-out final fifth of its data. The *control* is a sample of 20,000 links of each method, drawn at random with seed 2437 from the links that are not discoveries. A link predicts a *tradable* ticker when its target is the price of a ticker that the registry marks as tradable. The project's edge suggestions, which a strategy draw offers as ideas, are Granger's usable links onto a tradable ticker with $q \le 0.001$, from the 2020 build.

**Each method's own test after the build.** Each method's links are refitted with that method's test, on the changes of the members from $T$ to the end of a window, read as known at that end. Granger's links are refitted one at a time, on the dates where both series have a change, with the regression

$$
Y_t = \alpha + \sum_{k=1}^{L} \beta_k Y_{t-k} + \sum_{k=1}^{L} \gamma_k X_{t-k} + \varepsilon_t ,
$$

where $X$ is the source, $Y$ the target and $L$ the link's lag. The errors allow for heteroskedasticity and autocorrelation up to $L$ lags (Newey & West, 1987). The link's sign is the sign of $\sum_k \gamma_k$, and its p-value comes from the Wald test that every $\gamma_k$ is 0. PCMCI's links are refitted with PCMCI: for each frequency, one run takes the members of the build's PCMCI links, cut to the dates that they share in the window. PC1 selects the parents again, and MCI tests every link given them, with the build's settings. Each run kept every member, at every date and window.

**Two windows.** The *five-year window* runs from $T$ to $T$ plus five years: to 1 January 2012, 2015, 2018, 2021 and 2025. Each has about 1,300 daily dates, so every date has a window of the same length. Five years fits every build, because the data end in December 2026, and leaves the 2020 build a window that ends almost two years before the data do. The *full window* runs from $T$ to 8 December 2026, the end that the earlier papers used, so that the 2007 and 2020 builds can be checked against them.

**Replication and lift.** A link *replicates* when its sign after the build equals its sign in the build, and its p-value after the build is below 0.05. A test can reject more often than its nominal level in market data: the earlier paper found 18% of its Granger control significant after the 2020 build. So each rate is read against the control's rate under the same test. The *lift* of a group is its rate of replication over the control's. We compare daily links, because 95% to 100% of each build's usable PCMCI links are daily, and the slower frequencies have few dates in a five-year window. Granger's lift uses its daily usable links and its daily control, and PCMCI's lift does the same.

**The measures are out of sample, but not independent.** Every refit uses only data after $T$, so no value that a build read enters it. The links share sources, targets and common shocks, so their outcomes are not independent, and we give no confidence intervals. The five-year windows also overlap: each window shares two years with the next, except that the windows of 2016 and 2020 share one. The five dates are therefore five related draws, not five independent ones.

The paper's first figure is animated: it adds the build dates in turn, from 2007 to 2020, so that each date is read against the ones before it.

## Do PCMCI's links beat Granger's links on a window of one length?

The first question is whether either method's usable links hold better than the other's, when every build has the same five years to be tested on. The lift compares each method with its own control, which matters because the two tests reject at different rates. On the five-year window, the links of Granger's daily control were significant, whatever their sign, in 7.3% to 16.6% of cases, and those of PCMCI's daily control in 5.6% to 15.7%. A raw rate of replication would therefore favour Granger for a reason that has nothing to do with the links that the build selected.

![PCMCI's usable edges beat Granger's at 1 of 5 build dates on a five-year window, and at 1 of 5 on the window to December 2026](media/lifts.svg)

**Figure 1.** The lift of each method's daily usable links: the share of them that replicates after the build, over the share of the daily control's links, under the method's own test. The left panel is the five-year window, and the right panel the window to December 2026. The grey line marks a lift of 1, no better than the control. The animation adds the build dates in turn.

Granger's links beat PCMCI's at four of the five dates (Figure 1). On the five-year window, Granger's lift was 2.5, 4.8, 4.1, 3.2 and 4.3 at the builds of 2007, 2010, 2013, 2016 and 2020, and PCMCI's was 1.9, 2.5, 1.9, 2.2 and 4.8. Only the 2020 build favours PCMCI, and only by 4.8 against 4.3. The full window gives the same order: Granger's lifts were 2.3, 3.3, 3.8, 4.4 and 4.4, and PCMCI's 1.9, 2.6, 1.2, 2.0 and 6.2. The 2020 build, which was the first build that the project tested, is thus the one date at which PCMCI did better.

Both methods' usable links beat their control at every date and on both windows. The lowest lift is PCMCI's 1.2 at the 2013 build on the full window, where 6.5% of its 1,576 daily usable links replicated, against 5.5% of the control. The difference between the methods is therefore one of degree: PCMCI's selection holds, but less often than Granger's, relative to each method's own baseline.

The rerun also checks the earlier paper. On the full window, the 2020 build gives lifts of 6.2 for PCMCI and 4.4 for Granger, and the 2007 build gives 1.9 and 2.3, as that paper reported. The 2020 build has 329 usable PCMCI links, one fewer than in that paper, and the same 312 daily ones. The difference probably comes from the data, which this paper read from the Volume again, some hours after that paper's reading.

**Table 1.** The daily usable links and their lift, by build date and window. The rate is the share that replicates under the method's own test. The control's rate is in brackets.

| Build | Window | Granger links | Granger rate | Granger lift | PCMCI links | PCMCI rate | PCMCI lift |
|---|---|---|---|---|---|---|---|
| 2007 | five years | 8,207 | 21.0% (8.4%) | 2.5 | 165 | 14.5% (7.6%) | 1.9 |
| 2010 | five years | 9,028 | 21.0% (4.4%) | 4.8 | 380 | 9.7% (4.0%) | 2.5 |
| 2013 | five years | 9,400 | 18.4% (4.4%) | 4.1 | 1,576 | 5.1% (2.7%) | 1.9 |
| 2016 | five years | 12,322 | 30.2% (9.5%) | 3.2 | 1,477 | 10.5% (4.9%) | 2.2 |
| 2020 | five years | 12,947 | 42.8% (10.0%) | 4.3 | 312 | 25.6% (5.4%) | 4.8 |
| 2007 | to 2026 | 8,207 | 25.6% (11.0%) | 2.3 | 165 | 16.4% (8.8%) | 1.9 |
| 2010 | to 2026 | 9,028 | 29.5% (9.1%) | 3.3 | 380 | 16.6% (6.4%) | 2.6 |
| 2013 | to 2026 | 9,400 | 30.1% (8.0%) | 3.8 | 1,576 | 6.5% (5.5%) | 1.2 |
| 2016 | to 2026 | 12,322 | 39.9% (9.1%) | 4.4 | 1,477 | 10.2% (5.1%) | 2.0 |
| 2020 | to 2026 | 12,947 | 43.5% (10.0%) | 4.4 | 312 | 29.2% (4.7%) | 6.2 |

## Do the links onto a tradable ticker hold?

The second question concerns the links that a strategy would use: the usable links whose target is a tradable ticker. Most usable links of both methods are of this kind, from 7,597 to 8,731 of Granger's at each date, and from 144 to 1,481 of PCMCI's. We read each method's rate against its whole control under the same test, on the five-year window.

![Granger's usable edges onto a tradable ticker replicate in 14% to 22% of cases after each build, and PCMCI's in 4% to 16%](media/tradables.svg)

**Figure 2.** The share of usable links onto a tradable ticker that replicates in the five years after each build (coloured bars), beside the share of the method's whole control (grey bars), under the method's own test. The left panel is Granger's links, and the right panel PCMCI's.

Granger's links onto a tradable ticker replicated at 14.0% to 21.8% across the dates, and PCMCI's at 4.3% to 16.0% (Figure 2). Both beat their own control at every date, but PCMCI's margin was small in points before 2016: 7.6% against 7.2% at 2007, 4.6% against 3.9% at 2010, and 4.3% against 2.7% at 2013. PCMCI's links onto a tradable ticker did best at the 2020 build, at 16.0% against 4.8%, which is again the date that favoured PCMCI in Figure 1. As a ratio to the control, Granger's links onto a tradable ticker beat PCMCI's at the builds of 2007, 2010 and 2013, and PCMCI's beat Granger's at 2016 and 2020.

## Discussion

The results answer the issue that the earlier paper left open: the 2020 build is the exception, and the 2007 build is closer to the rule. At four of five dates, and on both windows, Granger's usable links held more often relative to their control than PCMCI's did. A window of one length did not change the order, so the earlier difference between the 2007 and 2020 builds did not come from the length of the window. The edge suggestions keep Granger's links. The rule that the issue set, to favour PCMCI's links if its lift beat Granger's at most dates, is not met. The links onto a tradable ticker give a closer result: as a ratio to the control, PCMCI's beat Granger's at the builds of 2016 and 2020. But that is two of five dates. Granger's links onto a tradable ticker also replicated more often than PCMCI's at all five dates, and at more than twice the rate at three. A draw needs a link that holds, not only one that beats a stricter control.

That PCMCI's links hold less well than Granger's can seem to contradict the simulations of Runge et al. (2019), in which PCMCI controls false positives better than a pairwise correlation, and keeps more power than a Granger test that conditions on every series. Those simulations have no bivariate Granger regression of the kind that the graph uses. The two results answer different questions. A false positive in a simulation is a link that does not exist in the model that made the data. A link that fails to replicate here may exist but change, because market relations change from one period to the next, and a test that conditions on more series may select links that depend more on the period. PCMCI's own test was also stricter after the build: on the five-year window, its daily control was significant less often than Granger's at four of five dates, all but 2007. Its lift is measured against that lower baseline, and it was still lower than Granger's.

The number of PCMCI's discoveries varied far more across dates than Granger's, which suggests that PCMCI's selection depends more on the period of its fit. The builds as of 2013 and 2016 found 5,355 and 5,244 PCMCI discoveries, against 385 to 1,102 at the other dates. The build logs show that their daily runs had 2,719 and 2,900 shared dates, close to the 2,646 to 2,707 of the other builds, so the length of the fit does not explain the difference. The 2013 build also had the lowest PCMCI lift on the full window, 1.2. Granger's discoveries grew steadily with the number of members, from 18,940 at 2007 to 35,179 at 2020. We do not know why the PCMCI runs of 2013 and 2016 found so many links, and a follow-up issue examines it.

The result fits the finding of McLean and Pontiff (2016) that predictors earn less after the sample that found them, although this paper has no rate within the sample to compare with. Both methods' usable links replicated far less often than a test at the 5% level would suggest for true and stable links: Granger's at 18% to 43% of its daily links on the five-year window. The lift is what the project can use: a usable Granger link was 2.3 to 4.8 times as likely to hold as a link that was not selected, and a usable PCMCI link 1.2 to 6.2 times. That is evidence for a link as a hypothesis, not as a result, and the project's backtests must still test each strategy that rests on one.

## Limitations

- **Five related dates.** The five-year windows overlap by one or two years, and the builds share most of their members and much of their fit. The five dates are not five independent tests, and a count of four of five is not a statistical test of the difference between the methods.
- **Members chosen in 2026.** Every build uses the series that the project registered by December 2026. A ticker that the project added because it was interesting may carry hindsight, although each build reads only the values known at its date.
- **Small PCMCI groups.** PCMCI's daily usable links number from 165 to 1,576, and its links onto a tradable ticker from 144 to 1,481. The links share sources, targets and shocks, so the effective sample is much smaller, and a difference of a few points may be noise.
- **One set of settings.** Each method ran with the graph's settings: lags 1 to 5, $\alpha_{PC} = 0.05$, a partial correlation for PCMCI's test, and a 10% false discovery rate. Runge et al. (2019) chose $\alpha_{PC}$ by a model-selection criterion, not as a fixed level. Other settings, such as a test that allows for heteroskedasticity, could change PCMCI's results. Variants of PCMCI for hidden common drivers or for links on the same day were not tested.
- **Dependent tests.** The procedure of Benjamini and Hochberg (1995) controls the false discovery rate for independent tests. The graph's tests share series, lags and dates, so the 10% rate is approximate.
- **Daily links only for the lift.** The slower frequencies have few dates in a five-year window, so their lifts are not reported. A method's advantage at a monthly or quarterly frequency would not show here.
- **No trading test.** A link that replicates is not a profitable strategy. Costs, timing and the size of the effect decide that, and the project's backtest must test it.

## Conclusion

PCMCI's usable links do not hold better than Granger's after most builds. On a window of five years after each of five builds from 2007 to 2020, Granger's daily usable links replicated 2.5 to 4.8 times as often as their control, and PCMCI's 1.9 to 4.8 times. PCMCI's lift was the higher only at the 2020 build. The window to December 2026 gives the same order. The project therefore keeps Granger's links as its edge suggestions, and treats any link, from either method, as a hypothesis to test on the data after its build.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Runge, J., Nowack, P., Kretschmer, M., Flaxman, S., & Sejdinovic, D. (2019). *Detecting and quantifying causal associations in large nonlinear time series datasets*. Science Advances, 5(11), eaau4996. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996).
- Seabold, S., & Perktold, J. (2010). *Statsmodels: Econometric and statistical modeling with Python*. Proceedings of the 9th Python in Science Conference, 92–96. [doi.org/10.25080/Majora-92bf1922-011](https://doi.org/10.25080/Majora-92bf1922-011).

## Appendices

### Appendix A: Reproduce

The series are private: they stay on the project's Modal Volume, and only counts and rates of the links are published. With access to the Volume, stage the two datasets that the graph reads, build the graph at each date in its own store, and refit its links both ways on both windows:

```bash
STAGE=$(mktemp -d /tmp/ofo-graph-XXXXXX); mkdir -p "$STAGE/observations"
cd "$STAGE/observations"
modal volume get open-familyoffice-data observations/yahoo-finance .
modal volume get open-familyoffice-data observations/fred .
cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
OUT=papers/graph-edges-build-dates/results.jsonl; : > "$OUT"
for YEAR in 2007 2010 2013 2016 2020; do
  AS=$YEAR-01-01T00:00:00+00:00
  mkdir -p "$STAGE/s$YEAR"; ln -s "$STAGE/observations" "$STAGE/s$YEAR/observations"
  uv run open-familyoffice graph --store "$STAGE/s$YEAR" --as-of $AS
  for UNTIL in $((YEAR + 5))-01-01T00:00:00+00:00 2026-12-08T08:47:59+00:00; do
    for REFIT in bivariate pcmci; do
      uv run python scripts/graph_out_of_time.py --store "$STAGE/s$YEAR" --as-of $AS \
        --until $UNTIL --refit $REFIT --out "$STAGE/r.jsonl"
      cat "$STAGE/r.jsonl" >> "$OUT"
    done
  done
done
uv run python scripts/paper_figures.py
```

The thread limits change only the speed: with the default, each worker of the build's process pool starts dozens of threads, and the PCMCI runs slow down many times over (#2720). With them, each build took 10 to 28 minutes on a laptop of ten cores, and each refit 1 to 11 minutes. The builds have no random seed. The control's seed is 2437, and both refits draw the same control. The Volume's data were read at about 20:20 UTC on 11 December 2026. Each line of `results.jsonl` names its build, its refit and the end of its window (`until`). The code is `scripts/graph_out_of_time.py`, `open_familyoffice/graphs.py` and `open_familyoffice/graph.py`.

### Appendix B: The builds

**Table 2.** Each build's members, links, discoveries and usable links, by method. A PCMCI build reads only the members with a Granger discovery and ten years of history at each frequency, so it has fewer members.

| Build | Granger members | Granger links | Granger discoveries | Granger usable | PCMCI members | PCMCI links | PCMCI discoveries | PCMCI usable |
|---|---|---|---|---|---|---|---|---|
| 2007 | 206 | 207,120 | 18,940 | 8,539 | 141 | 97,520 | 385 | 165 |
| 2010 | 222 | 242,170 | 23,514 | 9,658 | 156 | 116,460 | 1,102 | 391 |
| 2013 | 249 | 303,110 | 27,750 | 10,717 | 196 | 186,870 | 5,355 | 1,637 |
| 2016 | 278 | 376,470 | 33,388 | 14,506 | 234 | 268,040 | 5,244 | 1,538 |
| 2020 | 284 | 397,590 | 35,179 | 15,264 | 252 | 311,950 | 621 | 329 |

### Appendix C: Who did the work

The maintainer asked for these builds in the issue that followed the earlier paper. Claude Opus 5.5, as an agent of the project, ran the builds and the refits, added the end of the window to each line of the results, and wrote this paper and its figures.
