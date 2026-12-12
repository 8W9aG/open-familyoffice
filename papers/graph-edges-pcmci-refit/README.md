# Do the Graph's PCMCI Links Hold After the Build When PCMCI Itself Tests Them?

A dependency graph of predictive links between series can find its links with a test of each pair alone, or with PCMCI, a method that conditions each link on other series. An earlier paper of this project refitted a backdated build's PCMCI links with a test of each pair alone, which may have been unfair to PCMCI. We refitted the same links with PCMCI itself, on the data after the build and with the build's own members, for builds as of 1 January 2020 and 1 January 2007. After the 2020 build, 29% of PCMCI's 330 usable links replicate under PCMCI, against 4% of a control of links that the build did not select, and 23% against 10% under the test of each pair alone. After the 2007 build, the same rates are 16% against 8%, and 19% against 11%. Among daily links, PCMCI's usable links replicate 6.2 times as often as the control after the 2020 build, against 4.4 times for Granger's links, but only 1.9 times after the 2007 build, against 2.3 times for Granger's. The refit with PCMCI rejects less often in the control, but the advantage of PCMCI's links depends on the build's date. Therefore, the project keeps Granger's links as its edge suggestions.

**Status:** Published 2026-12-11. Changes since are in the addenda at the end.

## Introduction

A search over many series for links that predict one another can use a test that looks at one pair at a time, or a test that conditions each pair on the other series. The second kind should find fewer false links between series that share an observed common driver or a strong autocorrelation. PCMCI is such a method: it first selects a small set of candidate parents for each series, and then tests each link given the parents of both ends (Runge et al., 2019). An earlier paper of this project refitted the links of a backdated build of its dependency graph on the seven years after the build ([Do predictive links between market and macro series hold after the search that found them?](../graph-edges-out-of-time/README.md)). It found that the usable PCMCI links replicated at 21%, against 10% for a control of links that the build did not select. But it refitted each PCMCI link with a regression on the pair alone, which does not condition on other series. A link that holds only given the other series can fail such a test, so the comparison may have been unfair to PCMCI.

That paper named two limits: the bivariate refit of PCMCI's links, and a single build date. This paper answers both. It refits the PCMCI links of a build with PCMCI itself, on the data after the build, with the same members in each joint run. It also repeats the whole comparison on a second build, dated 2007, to see whether the result depends on the build's date. Our contributions are:

- A refit of each PCMCI link of a backdated build with PCMCI, on the data after the build, beside the bivariate refit of the earlier paper, for the same links.
- The same comparison on builds as of 1 January 2020 and 1 January 2007.
- A decision on whether the project's edge suggestions should favour PCMCI's links over Granger's.

The work bears on question 8 of the project's [research questions](../../docs/research-questions.md), which asks which series help to predict which.

## Related work

Two lines of work bear on this paper: methods that test a link between two time series given the other series, and checks of a search's links on data that the search did not see. The graph's other method is the Granger regression, fitted with the statsmodels library (Seabold & Perktold, 2010). It asks whether the past of one series improves the forecast of another beyond the other's own past. Such a test of one pair at a time cannot tell a direct link from one that a third series drives. Runge et al. (2019) show in simulations that a Granger test that conditions on every series loses power quickly as series are added. They also show that PCMCI keeps its false positives near the chosen level while it keeps high power. PCMCI conditions only on observed series, and the authors call the assumption that no common driver is hidden the strongest one. Their evidence comes from simulated series that meet the method's assumptions, and from real examples whose true links are mostly unknown. Our setting differs from theirs: market and macroeconomic series have common drivers that are not in the data, heavy tails, and changes of regime, so the method's control of false positives is not assured.

The second line is the decay of predictors out of sample. McLean and Pontiff (2016) find that published predictors of stock returns earn less after their sample ends and less again after publication. The earlier paper of this project applied the same idea to a search: it froze a build of the graph at a date, and counted how many of its links still held on the data after that date. It found that usable Granger links replicated at about four times the rate of a control, and that usable PCMCI links did much worse. We take that paper's setup without change, and change only the test that is applied to the PCMCI links after the build.

## Method

**The graph and its builds.** The graph's members are the series of the project's registry that the graph can read: daily market prices from Yahoo Finance and economic series from FRED. Each member is made stationary by a log change or a plain difference. A build as of a time $T$ reads each value only if it was published by $T$, and reads each FRED value in its earliest stored vintage. We ran two builds, as of $T$ = 1 January 2020 and $T$ = 1 January 2007, with the code of the monthly build and the registry of 11 December 2026. The registry has grown since the earlier paper, so the 2020 build reads 291 series, not 285, and its counts and rates differ slightly from the published ones. Each method adjusts its p-values over its whole build with the procedure of Benjamini and Hochberg (1995). The adjusted p-value of a link is its q-value. The paper that introduced the graph describes the members, the dating of each value and the two methods in full ([Which macro and market series predict which?](../dependency-graph/README.md)). Its q-values are approximate, because the procedure assumes independent tests, and the graph's tests share series and dates.

**PCMCI in the build.** For each frequency, the build runs PCMCI once over all the members that it reads at that frequency. It keeps only members with a Granger discovery at that frequency and with at least ten years of history, and it cuts them to the dates that they all share. The first step, PC1, selects each member's candidate parents among the lags of all members, at the level $\alpha_{PC} = 0.05$. The second step, MCI, tests each link from a source $X$ to a target $Y$ at lag $\tau$ from 1 to 5, given the parents of both ends. The test is a partial correlation, ParCorr. The build fits on all but the last fifth of the dates.

**The groups of links.** A link is a source, a target, a lag and a method. The build calls a link a *discovery* when $q \le 0.10$. It calls a discovery *usable* when its sign also holds in three separate periods of its fit and in the held-out final fifth of its data. We compare three groups of PCMCI links: the usable links, the discoveries that are not usable, and a control of 20,000 links drawn at random, with seed 2437, from the links that are not discoveries. A link predicts a tradable ticker when its target is the price of a ticker that the registry marks as tradable.

**Two refits after the build.** Both refits use the changes of the members from $T$ to 8 December 2026, read as known on that date. The *bivariate refit* is the earlier paper's test. For each link alone, on the dates where both series have a change, it fits

$$
Y_t = \alpha + \sum_{k=1}^{L} \beta_k Y_{t-k} + \sum_{k=1}^{L} \gamma_k X_{t-k} + \varepsilon_t ,
$$

where $L$ is the link's lag, with errors that allow for heteroskedasticity and autocorrelation up to $L$ lags (Newey & West, 1987). The link's sign is the sign of $\sum_k \gamma_k$, and its p-value comes from the Wald test that every $\gamma_k$ is 0. The *PCMCI refit* is new. For each frequency, it takes the members of the build's PCMCI links at that frequency, which is the build's conditioning set. A member with no change in the first or the last year after $T$ would be left out, and none was. The members are cut to the dates that they share. PC1 then selects the parents again on the data after the build, and MCI tests every link given them, with the build's settings. A link's sign is the sign of its partial correlation after the build, and its p-value is MCI's.

**Replication.** A link *keeps its sign* when its sign after the build equals its sign in the build. It *replicates* when it also has $p < 0.05$ after the build. The control matters because a test can reject more often than its nominal level: the earlier paper found that 18% of its Granger control links were significant after the build. Each group's rate is therefore read against the control's rate under the same refit. We call the ratio of the two the *lift*.

**The measures are out of sample, but not independent.** Every refit uses only data after $T$, so no value that the build read enters it. The links share sources, targets and common shocks, so their outcomes are not independent, and we give no confidence intervals. The window after the 2007 build, almost 20 years, is nearly three times as long as the window after the 2020 build, so a refit of the 2007 build has more power.

The paper's figure is animated: it adds the groups of links in turn, from the control to the usable links onto a tradable ticker, so that each group is read against the one before it.

## Do PCMCI's links hold when PCMCI tests them?

The first question is whether PCMCI's usable links replicate more often when the refit conditions on the same members as the build. The control gives the baseline for each refit. Under the PCMCI refit, the control's links of the 2020 build are significant after the build 8.8% of the time, whatever their sign, against 20.7% under the bivariate refit. PCMCI's own test thus rejects far less often than the test of one pair. The control holds links that the build did not select, not links known to be absent, so its rate is not a pure rate of false positives. Even so, PCMCI's rate is nearer to the nominal 5%. A rate of replication must therefore be read against the control of the same refit.

![Refitted with PCMCI itself, 29% of usable PCMCI edges of 2020 replicate, against 4% of the control](media/groups.svg)

**Figure 1.** PCMCI links of builds as of 1 January 2020 and 1 January 2007, refitted on the data after each build to 8 December 2026. Each pair of bars is one group of links: the control, the discoveries that are not usable, the usable links, and the usable links onto a tradable ticker. The first bar of a pair is the share that replicates under the bivariate refit, and the second the share under the PCMCI refit. The animation adds the groups in turn.

After the 2020 build, the PCMCI refit favours PCMCI's links (Figure 1). Of the 330 usable links, 95 replicate, 29%, against 23% under the bivariate refit. The control falls from 10% to 4.4%, so the gap between the usable links and the control widens from about 2 to about 7 times. The discoveries that the build did not call usable replicate at 6.2%, close to the control. This suggests that the build's checks of sign in separate periods and in the held-out data do most of the selection. The q-value also ranks the links under the PCMCI refit: the 112 links with $q \le 0.001$ replicate at 42%, against 19% for $0.001 < q \le 0.01$ and 12% for $0.01 < q \le 0.10$.

The 2007 build tells a different story. Its 165 usable links, all daily, replicate at 16% under the PCMCI refit, against 8.4% for the control, and at 19% against 11% under the bivariate refit. Here the PCMCI refit gives the usable links a lower rate, not a higher one. The PCMCI refit's control is also less strict here: 16.5% of its links are significant after the build, against 8.8% after the 2020 build. The window after 2007 includes the financial crisis and is nearly 20 years long, so common shocks and the larger sample can both raise the rate at which the test rejects.

## Do PCMCI's links beat Granger's links?

The second question is whether the project should prefer PCMCI's links when it suggests links for strategies. A fair comparison sets each method's links against a control under that method's own test, because the two tests reject at different rates in the control. The lift of the Method does this. We compare daily links only, because almost all usable links are daily: 312 of 330 PCMCI links of the 2020 build, all 165 of the 2007 build, and most Granger links.

![Tested with PCMCI, usable PCMCI edges replicate 6.2 times as often as the control after the 2020 build, but only 1.9 times after the 2007 build](media/lifts.svg)

**Figure 2.** The lift of daily usable links: the share of them that replicates after the build, over the share of the daily control's links, under the same refit. Granger's links are refitted with the bivariate refit. PCMCI's links are refitted with both refits. The grey line marks a lift of 1, no better than the control.

The answer depends on the build's date (Figure 2). After the 2020 build, PCMCI's daily usable links under the PCMCI refit have a lift of 6.2, against 4.4 for Granger's links under the bivariate refit. After the 2007 build, the lifts are 1.9 and 2.3, so Granger's links do slightly better. The Granger links themselves also hold less well after 2007: 26% of the 8,539 usable links replicate, against 11% of their control, whereas after 2020 the rates were 42% and 11%. Both methods thus selected links that held better in the seven years after 2020 than in the twenty years after 2007.

The links onto a tradable ticker are the ones that a strategy would use, and they show the same dependence on the date. After the 2020 build, 18% of PCMCI's 213 usable links onto a tradable ticker replicate under the PCMCI refit, against 4.4% for the control. After the 2007 build, 7% of its 144 such links replicate, which is below the control's 8.4%. Granger's usable links onto a tradable ticker replicate at 21% after the 2020 build and at 21% after the 2007 build, against controls of 11%, so they are steadier across the two dates.

The kinds of link explain part of the difference. After the 2020 build, the 51 usable PCMCI links between FRED series replicate at 69% under the PCMCI refit, and the 174 links between market prices at 18%, against 10% under the bivariate refit. After the 2007 build, only 30 of the 165 usable links involve a FRED series, and the 135 links between market prices replicate at 7% under the PCMCI refit.

## Discussion

The results show that the test matters for PCMCI's links after the 2020 build, but that a fairer test does not make PCMCI the better method on both dates. A link that PCMCI finds given other series is a claim about a conditional relation, and a test of the pair alone can miss it. Under PCMCI's own test, the usable links of the 2020 build hold well, and much better than the control. The PCMCI refit also finds fewer significant links in the control than the bivariate refit, which agrees with the claim of Runge et al. (2019) that conditioning on the parents controls false positives in autocorrelated data. That claim rests on simulations that meet the method's assumptions, and the control's 16.5% after the 2007 build shows that it holds only in part in market data.

The difference between the two dates has several possible causes, which this paper cannot separate. First, the 2007 build fitted on a shorter history, so it had fewer members and fewer dates, and kept only 165 usable PCMCI links, almost all between market prices. Second, the window after 2007 includes the financial crisis of 2008, and links between market prices may change in such a crisis. Third, a long window gives each test more power, so the control's links are significant more often. Each cause would change the lift of both methods, and Granger's lift also fell from 4.4 to 2.3.

The comparison bears on the edge suggestions of the project's strategy draws. Those suggestions take only Granger's usable links onto a tradable ticker with $q \le 0.001$. The earlier paper's addendum chose Granger because PCMCI's usable links onto a tradable ticker had replicated at 12%, against a control of 10%. Under the PCMCI refit, PCMCI's links onto a tradable ticker do better than that after 2020, but worse than the control after 2007, whereas Granger's links replicate at 21% after both builds. One date in favour and one against is not enough evidence to change the rule, so the project keeps Granger's links as its suggestions. A strategy can still name a PCMCI link, and the evaluation judges it on the data after the build in either case.

## Limitations

- **Two build dates.** The two builds disagree, and two dates cannot show which of them is typical. A build at more dates would show whether PCMCI's advantage after 2020 is the exception or the rule.
- **Windows of different length.** The window after the 2007 build is nearly three times as long as the window after the 2020 build. A longer window gives each test more power and covers more changes in the markets, so the rates of the two builds are not directly comparable.
- **Members chosen in 2026.** Both builds use the series that the project registered by December 2026. A ticker that the project added because it was interesting may carry hindsight, although each build reads only the values known at its date.
- **Small groups.** The usable PCMCI links number 330 and 165, and those onto a tradable ticker 213 and 144. The links share sources, targets and shocks, so the effective sample is much smaller, and a difference of a few points between groups may be noise.
- **Sparse runs at slow frequencies.** After the 2020 build, the monthly PCMCI refit has 249 members on 82 dates, and the quarterly refit 148 members on 26 dates. These runs have little power, so the control's links at those frequencies rarely replicate. The lifts in Figure 2 use daily links only for this reason.
- **No trading test.** A link that replicates is not a profitable strategy. Costs, timing and the size of the effect decide that, and the project's backtest must test it.

## Conclusion

After the 2020 build, the earlier paper's bivariate test understated PCMCI's links: when PCMCI itself tests them, the usable links replicate at 29%, against 4% for the control. But the advantage does not hold on a second date. After a build as of 2007, PCMCI's usable links replicate at 16%, against 8% for the control, and its links onto a tradable ticker do worse than the control. Granger's links beat their control on both dates. The project therefore keeps Granger's links as its edge suggestions, and treats any link, from either method, as a hypothesis to test on the data after its build.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Runge, J., Nowack, P., Kretschmer, M., Flaxman, S., & Sejdinovic, D. (2019). *Detecting and quantifying causal associations in large nonlinear time series datasets*. Science Advances, 5(11), eaau4996. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996).
- Seabold, S., & Perktold, J. (2010). *Statsmodels: Econometric and statistical modeling with Python*. Proceedings of the 9th Python in Science Conference, 92–96. [doi.org/10.25080/Majora-92bf1922-011](https://doi.org/10.25080/Majora-92bf1922-011).

## Appendices

### Appendix A: Reproduce

The series are private: they stay on the project's Modal Volume, and only counts and rates of the links are published. With access to the Volume, stage the two datasets that the graph reads, build the graph at each date in its own store, and refit its links both ways:

```bash
STAGE=$(mktemp -d /tmp/ofo-graph-XXXXXX); mkdir -p "$STAGE/observations"
cd "$STAGE/observations"
modal volume get open-familyoffice-data observations/yahoo-finance .
modal volume get open-familyoffice-data observations/fred .
cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for YEAR in 2020 2007; do
  mkdir -p "$STAGE/s$YEAR"; ln -s "$STAGE/observations" "$STAGE/s$YEAR/observations"
  uv run open-familyoffice graph --store "$STAGE/s$YEAR" --as-of $YEAR-01-01T00:00:00+00:00
  for REFIT in bivariate pcmci; do
    uv run python scripts/graph_out_of_time.py --store "$STAGE/s$YEAR" \
      --as-of $YEAR-01-01T00:00:00+00:00 --until 2026-12-08T08:47:59+00:00 \
      --refit $REFIT --out "$STAGE/r$YEAR-$REFIT.jsonl"
  done
done
cat "$STAGE"/r2020-bivariate.jsonl "$STAGE"/r2020-pcmci.jsonl "$STAGE"/r2007-bivariate.jsonl \
  "$STAGE"/r2007-pcmci.jsonl > papers/graph-edges-pcmci-refit/results.jsonl
uv run python scripts/paper_figures.py
```

The thread limits change only the speed: with the default, each worker of the build's process pool starts dozens of threads, and the PCMCI runs slow down many times over (#2720). The builds have no random seed. The control's seed is 2437, and both refits draw the same control. The Volume's data were read on 11 December 2026. Each line of `results.jsonl` names its build and its refit. The 2020 build has 397,590 Granger links and 311,950 PCMCI links over 291 registered series, and the 2007 build has 207,120 and 97,520. The code is `scripts/graph_out_of_time.py`, `open_familyoffice/graphs.py` and `open_familyoffice/graph.py`.

### Appendix B: Who did the work

The maintainer asked for this refit in the issue that followed the earlier paper. Claude Opus 5.5, as an agent of the project, added the PCMCI refit to the code, ran the builds and the refits, and wrote this paper and its figures.

## Addenda

### 2026-12-12

**Three more build dates, and a window of one length (#2726).** The limits *Two build dates* and *Windows of different length* are answered in [Do the Graph's PCMCI Links Beat Its Granger Links at Other Build Dates?](../graph-edges-build-dates/README.md). It adds builds as of 2010, 2013 and 2016, and refits every build on the five years after it. PCMCI's daily usable links beat Granger's in lift only at the 2020 build, on both windows. The 2020 result of this paper is therefore the exception, and the project keeps Granger's links as its edge suggestions.
