# Do Predictive Links Between Market and Macro Series Hold After the Search That Found Them?

A dependency graph of predictive links between series is tempting as a source of trading ideas, but its links come from a large search, and each link's own checks read data up to the day of the search. We therefore built the project's graph of 285 market and macroeconomic series as of 1 January 2020, from the data known then. We then refitted each link on the data from 2020 to December 2026, which the build did not see. The build tested 677,000 links with two methods. Of the 13,929 Granger links that passed every check of the build, 41% replicate after it, with the same sign and $p < 0.05$, against 11% of links that the build did not select. Most of that gain comes from links into macroeconomic series. Of the usable Granger links that predict a tradable ticker, only 20% replicate, and their median effect after the build is 30% of its size in the build. The 300 usable links of PCMCI, a method that conditions on other series, replicate at 21%, against 10% for its control. The graph therefore ranks links better than chance, but a strategy that rests on one of its links should expect most of the link to be gone, and must be judged only on the data after the build.

**Status:** Published 2026-12-09. Changes since are in the addenda at the end.

## Introduction

A map of which series help to predict which others offers an investor a short list of signals to test. The project builds such a map each month over every series that it registers, and an earlier paper describes its method ([Which macro and market series predict which?](../dependency-graph/README.md)). That paper corrects for the number of links searched, reads each value in its earliest stored vintage, and keeps a link only when its sign holds in three periods and in a held-out final fifth of the data. It also names a limitation: the held-out check asks only whether the sign repeats, on data that the same build read.

The question matters for any strategy built from the map. A link becomes a trading idea only after the search has selected it from hundreds of thousands of candidates. This selection is a form of data snooping: the reuse of one sample both to choose a hypothesis and to test it, which White (2000) treats formally. The usual defence is a multiple-testing correction, which raises the bar for each test as the number of tests grows. Benjamini and Hochberg (1995) give one such correction, and Harvey and Liu (2020) compare several in finance. For independent tests, a correction controls the expected share of false links. It does not say how large the true links will be in new data. Published predictors of stock returns lose about a quarter of their return after their sample ends, and more after publication (McLean & Pontiff, 2016). A link from a graph has no publication date, but it has a build date, and the same decay can be measured after it.

This paper measures that decay directly. Our contributions are:

- A backdated build of the project's graph, as of 1 January 2020, from the data known then, with 677,000 tested links.
- A refit of each selected link, and of a random control of unselected links, on the seven years after the build.
- The rates at which links keep their sign and replicate, by method, by the build's adjusted p-value, by the kinds of series at their ends, and for links that predict a tradable ticker.
- A rule for strategies that rest on a link, which the project adopts: judge the strategy only on the data after the build that found the link.

The work bears on question 8 of the project's [research questions](../../docs/research-questions.md), which asks which series help to predict which, and on question 1, which asks how to evaluate strategies so that few false discoveries pass.

## Related work

Two lines of work bear on this paper: corrections for a search over many hypotheses, and the decay of predictors out of sample. Benjamini and Hochberg (1995) define the false discovery rate as the expected share of false rejections among all rejections, and give a step-up procedure that controls it. The graph applies their procedure to every test of a build. Harvey and Liu (2020) show that the choice of correction changes both the false discoveries and the true ones that are missed, and they estimate both error rates with a bootstrap on the actual data. Our approach differs from theirs: we do not estimate error rates inside the sample, but count how many selected links still hold in data that the search did not see.

The second line measures what happens to a predictor after its discovery. McLean and Pontiff (2016) find that 97 published predictors of the cross-section of stock returns earn 26% less after their sample ends and 58% less after publication. They read the first figure as an upper bound on data mining. Falck et al. (2021) find that published U.S. equity anomalies lose about half of their Sharpe ratio after publication, and that signs of overfitting, such as complex signals, predict more decay. Jensen et al. (2023) find that the alphas of published factors fall by about a third after the original sample. Welch and Goyal (2008) show that popular predictors of the equity premium would not have helped an investor out of sample. Our setting differs from all four in one way: the links are not chosen by authors, but by a mechanical search whose every test is counted, so the share that survives is a property of the search itself.

The graph uses two methods. The first is the Granger regression, fitted with the statsmodels library (Seabold & Perktold, 2010), which asks whether the past of one series improves the forecast of another beyond the other's own past. The second is PCMCI, which first selects a small set of candidate parents for each series and then tests each link conditioned on those parents, to avoid false links between autocorrelated series (Runge et al., 2019). The earlier paper found that PCMCI keeps only a small part of the Granger graph. This paper asks which of the two sets holds better after the build.

## Method

**The graph.** The graph's members are every series in the project's registry that the graph can read: daily market prices from Yahoo Finance and economic series from FRED. Each member is made stationary by a log change or a plain difference. Each pair of members is tested at the slower of their two frequencies, on the dates where both have a change. The earlier paper and its addenda describe the members, the dating of each value and the two methods in full.

**The backdated build.** A build as of a time $T$ reads each value only if it was published by $T$, and reads each FRED value in its earliest stored vintage. We ran the build as of $T$ = 1 January 2020, with the code of the monthly build. It had 285 members. Each method then adjusts its p-values for the whole build with the procedure of Benjamini and Hochberg (1995). The adjusted p-value of a link is its q-value.

**The groups of links.** A link is a source, a target, a lag $L$ and a method. The build calls a link a *discovery* when $q \le 0.10$. It calls a discovery *usable* when its sign also holds in three separate periods of its fit and in the held-out final fifth of its data. We compare three groups of links: the usable links, the discoveries that are not usable, and a control of 20,000 links of each method drawn at random, with seed 2437, from the links that are not discoveries.

**The refit after the build.** For each link we take the changes of its source $X$ and target $Y$ from $T$ to 8 December 2026, the date of the latest monthly build. Values are read as known on that date. On the dates where both series have a change, we fit the build's own regression:

$$
Y_t = \alpha + \sum_{k=1}^{L} \beta_k Y_{t-k} + \sum_{k=1}^{L} \gamma_k X_{t-k} + \varepsilon_t ,
$$

with errors that allow for heteroskedasticity and autocorrelation up to $L$ lags (Newey & West, 1987). The link's size is $\sum_k \gamma_k$, and its p-value comes from the Wald test that every $\gamma_k$ is 0. A link *keeps its sign* when the sign of the size after $T$ equals its sign in the build. It *replicates* when it also has $p < 0.05$ after $T$. For a Granger link, the *size ratio* is the size after $T$ over the size in the build. A PCMCI link's size in the build is a partial correlation, not a regression sum, so it has no size ratio. We refit PCMCI links with the same regression, which does not condition on other series, and the Limitations discuss this choice.

**A tradable target.** A link predicts a tradable ticker when its target is a price of a ticker that the project's registry marks as tradable.

**The measures are out of sample, but not independent.** Every refit uses only data after $T$, so it is out-of-sample for the build: no value that the build read enters it. The links are not independent of one another, because many links share a source, a target or a common shock. The counts below are therefore large, but their effective number is much smaller, and we give no confidence intervals.

The paper's main figure is animated: it builds up the groups of links in turn, from the control to the usable links, so that each comparison is read against the one before it.

## How many selected links hold after the build?

The first question is whether the build's selection predicts what happens after it. The control gives the baseline. Of the 20,000 Granger links that were not discoveries, 53% keep their sign after the build, close to the 50% of a coin, and 11% replicate. The control's links are significant after the build 18% of the time, whatever their sign, which is well above the nominal 5%. We suggest two causes, which this paper does not test: a shared shock to many series, or a test that rejects too often in heavy-tailed daily data. The control, not the 5% of the test, is therefore the baseline against which a selected link must be read.

![After the build, 41% of usable Granger links replicate, against 11% of links that were not discoveries](media/groups.svg)

**Figure 1.** Links of the build as of 1 January 2020, refitted on the data from 2020 to 2026. Each panel shows one method, and each pair of bars one group of links. The pale bar is the share of links whose sign after the build equals the build's. The solid bar is the share that also has $p < 0.05$. The grey line marks 50%. The animation adds the groups in turn: links that were not discoveries, discoveries that were not usable, and usable links.

The Granger selection is informative (Figure 1). The 13,929 usable Granger links keep their sign 76% of the time and replicate 41% of the time, nearly four times the control's rate. The 18,660 discoveries that failed the build's stability checks fall between the two groups, at 61% and 25%, which suggests that the checks add information beyond the q-value. The usable links also keep more of their size: their median size ratio is 0.65, against 0.32 for the other discoveries and 0.12 for the control.

The PCMCI selection is much weaker. Its build kept 574 discoveries and 300 usable links. The usable links keep their sign 55% of the time and replicate 21% of the time, against 50% and 10% for the control. The discoveries that were not usable replicate at 11%, the control's rate. So most of PCMCI's selected links do not hold after the build, at least under a test that does not condition on other series.

## Does a smaller q-value predict replication?

A strategy could prefer the links with the strongest evidence in the build. The question is whether the q-value ranks links by their chance to hold. For Granger it does, and steeply (Figure 2). Of the 8,412 refitted Granger links with $q \le 0.001$, 54% replicate after the build, with a median size ratio of 0.81. The rate falls to 32% for $0.001 < q \le 0.01$ and to 22% for $0.01 < q \le 0.10$. Above the discovery threshold it is 13% for $0.10 < q \le 0.5$ and 10% above 0.5, the control's level. The PCMCI line is flatter. Its strongest bin replicates at 24%, and its other bins stay between 10% and 15%.

![The smaller a link's q-value in the build, the likelier it replicates after it](media/bins.svg)

**Figure 2.** The share of links that replicate after the build, by the bin of the build's q-value. Each bin holds every discovery of the bin, or the control's sampled links above $q = 0.10$. The dots are the measured shares.

## Which usable links hold, and which do not?

The usable Granger links are not alike, and the kinds of series at their two ends separate them (Figure 3). The 5,218 links from a market price to a FRED series replicate 73% of the time, with a median size ratio of 1.09. The 763 links between FRED series replicate 49% of the time. The links whose target is a market price do much worse. The 1,395 links from a FRED series to a market price replicate 24% of the time, and the 6,553 links between market prices replicate 19% of the time, with a median size ratio of 0.28.

![Usable links into FRED's series replicate, but usable links onto tradable tickers mostly do not](media/kinds.svg)

**Figure 3.** Usable Granger links of the build as of 1 January 2020, by the datasets at their two ends, and the links whose target is a tradable ticker. The number of links is in brackets. Left: the share that replicates after the build. Right: the median of the size after the build over the size in the build.

The links that matter for a strategy are the ones onto a tradable ticker. There are 7,830 such usable Granger links. After the build, 65% keep their sign, 20% replicate, and their median size ratio is 0.30. For PCMCI, 202 usable links predict a tradable ticker, and 12% of them replicate, close to the control's 10%. A link that predicts a FRED series is useful to a forecaster of that series, but a strategy cannot trade the series. The part of the graph that a strategy would use is the part that holds least.

By frequency, the usable Granger links are mostly daily. The 11,872 daily links replicate 43% of the time, and the 1,434 monthly links 29% of the time. The weekly and quarterly links are few, at 448 and 175, and replicate 42% and 41% of the time.

## Do later builds still find the early links?

A link that holds after the build should also appear in later builds. We matched each usable link of the 2020 build, by source, target, lag and method, to the build of 8 December 2026. That build tested 13,798 of the 13,929 usable Granger links. It kept 8,551 of them usable, 61% of the early set, and 13,686 had the same sign. Of the 300 usable PCMCI links, the late build tested 293 and kept 58 usable, 19%, and 221 had the same sign.

This comparison is weaker than the refit, because the late build fits on data that includes the early build's data. A link that was strong before 2020 can stay usable in a build that ends in 2026 even if it weakened after 2020. The persistence of Granger links, and the loss of most PCMCI links, agrees with the refit.

## Discussion

The results show that the graph's selection carries information, and that most of it is in links that a strategy cannot trade. Among Granger links, the usable ones replicate at about four times the control's rate, and the q-value ranks them well. But the gain is concentrated in links from market prices into FRED series. The earlier paper offered a mechanical reading of one hub, the broad dollar index: if the index uses exchange rates taken at noon, a market's afternoon move appears to lead it by a day. Our own inference is that a sampling lag of this kind would not decay, which fits the size ratio of 1.09 for these links. It also does not offer a trade, because the target is not a price that can be bought.

For links onto tradable tickers, the decay exceeds that of published predictors, although the measures differ. A median size ratio of 0.30 is a loss of 70%. McLean and Pontiff (2016) measure the fall in mean returns: 26% after the sample, a point estimate with a wide interval, and 58% after publication. Jensen et al. (2023) find a slope of 0.25 to 0.43 of alphas out of sample on alphas in sample, which is close to our ratio. Falck et al. (2021) find that more complex signals decay more. A graph's link is a simple signal, but the search that chose it is very large, which makes selection bias the likelier cause. Market prices that predicted one another in the 2000s and 2010s can also have lost the link as other traders found it, which is how McLean and Pontiff (2016) read the decay after publication. This paper cannot separate selection bias from such a change in the markets. Both readings lead to the same rule for a strategy: do not judge it on the data that chose its link.

PCMCI's weakness after the build needs care. The refit tests each PCMCI link with a bivariate regression, but PCMCI found the link conditioned on other series. A link that holds only after conditioning can fail the bivariate test. Even so, PCMCI's usable links kept their sign only 55% of the time, and only 19% of them stayed usable in the method's own later build. Both figures suggest that most of PCMCI's links in this graph are not stable, perhaps because each joint run conditions on many members with a short shared sample.

These results set the project's rule for strategies that rest on a link. Counting the graph's tests as trials of each such strategy would defeat the purpose. The build of 8 December 2026 tested 759,040 links. The deflated Sharpe ratio counts correlated trials as fewer independent ones, $\hat{N} = \hat{\rho} + (1 - \hat{\rho}) M$ for $M$ trials of mean correlation $\hat{\rho}$ (Bailey & López de Prado, 2014). Even at $\hat{\rho} = 0.9$, that is about 76,000 trials, a bar that almost no strategy could pass, true or false. A holdout in time is the honest alternative: a strategy that rests on a link is judged only on the data after the build that found the link. The project's evaluation already splits a backtest at a source's date and reports the window after it. A strategy built on a link names the link, and sets the build's date as its source's publication date. A link of the latest build leaves no data after the build, so such a strategy must wait for new data or use an earlier build.

## Limitations

- **One build date.** The paper uses one backdated build. A different date, such as one before 2008, could give other rates, and the seven years after 2020 include one pandemic and one cycle of high inflation.
- **Dependent links.** Many links share a source, a target or a shock, so their outcomes are not independent. The rates are descriptive, and their effective sample is much smaller than the number of links.
- **A loose control.** The control's links are significant after the build 18% of the time, which suggests that the test rejects too often, or that common shocks link many series. A replication rate is therefore meaningful only against the control's.
- **A bivariate refit of PCMCI links.** The refit does not condition on other series, unlike PCMCI. A refit with PCMCI itself on the data after the build would be fairer to it.
- **No trading test.** A link that replicates is not a profitable strategy. Costs, the timing of fills, and the size of the effect against those costs decide that, and the project's backtest must test it.
- **Members chosen in 2026.** The members are the series registered in 2026. A ticker that the project added because it was interesting may carry hindsight, although the build reads only the values known in 2020.

## Conclusion

The graph's links hold after the build more often than chance, and the Granger q-value ranks them well. Of the usable Granger links, 41% replicate in the seven years after a build as of 2020, against 11% of the control. But the links that a strategy can trade, those onto a tradable ticker, replicate only 20% of the time and keep a median 30% of their size, and PCMCI's usable links barely beat the control. A link from the graph is therefore a hypothesis to test, not evidence. A strategy that rests on one is judged only on the data after the build that found it.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- Falck, A., Rej, A., & Thesmar, D. (2021). *Why and how systematic strategies decay*. arXiv preprint, published in Quantitative Finance, 22(11), 2022, as *When do systematic strategies decay?* [arXiv:2105.01380](https://arxiv.org/abs/2105.01380).
- Harvey, C. R., & Liu, Y. (2020). *False (and missed) discoveries in financial economics*. Journal of Finance, 75(5), 2503–2553. [doi.org/10.1111/jofi.12951](https://doi.org/10.1111/jofi.12951).
- Jensen, T. I., Kelly, B. T., & Pedersen, L. H. (2023). *Is there a replication crisis in finance?* The Journal of Finance, 78(5), 2465–2518. [doi.org/10.1111/jofi.13249](https://doi.org/10.1111/jofi.13249).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Runge, J., Nowack, P., Kretschmer, M., Flaxman, S., & Sejdinovic, D. (2019). *Detecting and quantifying causal associations in large nonlinear time series datasets*. Science Advances, 5(11), eaau4996. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996).
- Seabold, S., & Perktold, J. (2010). *Statsmodels: Econometric and statistical modeling with Python*. Proceedings of the 9th Python in Science Conference, 92–96. [doi.org/10.25080/Majora-92bf1922-011](https://doi.org/10.25080/Majora-92bf1922-011).
- Welch, I., & Goyal, A. (2008). *A comprehensive look at the empirical performance of equity premium prediction*. Review of Financial Studies, 21(4), 1455–1508. [doi.org/10.1093/rfs/hhm014](https://doi.org/10.1093/rfs/hhm014).
- White, H. (2000). *A reality check for data snooping*. Econometrica, 68(5), 1097–1126. [doi.org/10.1111/1468-0262.00152](https://doi.org/10.1111/1468-0262.00152).

## Appendices

### Appendix A: Reproduce

The series are private: they stay on the project's Modal Volume, and only counts and rates of the links are published. With access to the Volume, stage the two datasets that the graph reads, build the graph as of 2020, and refit its links:

```bash
STAGE=$(mktemp -d /tmp/ofo-graph-XXXXXX); mkdir -p "$STAGE/observations"
cd "$STAGE/observations"
modal volume get open-familyoffice-data observations/yahoo-finance .
modal volume get open-familyoffice-data observations/fred .
cd -
uv run open-familyoffice graph --store "$STAGE" --as-of 2020-01-01T00:00:00+00:00
modal volume get open-familyoffice-data graphs/all.jsonl <folder>/
uv run python scripts/graph_out_of_time.py --store "$STAGE" \
  --as-of 2020-01-01T00:00:00+00:00 --until 2026-12-08T08:47:59+00:00 \
  --latest <folder>/all.jsonl
uv run python scripts/paper_figures.py
```

The backdated build stays in the staging store and is not added to the Volume, whose builds must grow in time. The build has no random seed. The control's seed is 2437. The Volume's data were read on 9 December 2026. The Granger build skipped 2,388 pairs and the PCMCI build 10,852, for too few shared dates or for the screen that limits PCMCI's members. The code is `scripts/graph_out_of_time.py`, `open_familyoffice/graphs.py` and `open_familyoffice/graph.py`.

### Appendix B: Who did the work

The maintainer asked whether the project uses its graph when it builds strategies, and asked that the graph be treated as a hypothesis. Claude Opus 5.5, as an agent of the project, chose the backdated build and the refit, wrote the code, ran the build and the refit, and wrote this paper and its figures.

## Addenda

### 2026-12-11

**The build as of 2020 is kept, and draws suggest its edges (#2456).** A strategy that rests on an edge of the latest build has no data after the build to be judged on. So the project now keeps a build as of 1 January 2020 on its Volume, as a graph of its own name, `all-2020-01-01`. The builds of the graph `all` must grow in time, so an earlier build can't join them. A separate name also lets the evaluation find an edge that a strategy names. The strategy names `graph: all-2020-01-01` in `edges`, and sets the build's date as its source's publication date. The harness then reports the window after 2020.

**This build is not the paper's build.** We ran it again on 11 December 2026 with the same code and date, because the paper's build stayed in a staging store that no longer exists. The registry has grown since, so the build read 291 members, not 285. Its Granger search kept 397,590 edges, of which 15,264 are usable, against 13,929 in the paper's build. Edges of the new members were not refitted after the build, so the paper's rates describe the old set only. The Volume's copy holds the Granger edges only. The build's PCMCI run had not ended when we uploaded it, and the candidates below use Granger alone. #2456 records whether its PCMCI edges were added later.

**The edges that a draw suggests.** The draw runs offline, so `scripts/suggested_edges.py` writes the candidates to `registry/graphs/suggested-edges.json`. The rule comes from this paper's results:

- **Granger only.** PCMCI's usable edges onto a tradable ticker replicated at 12%, against 10% for its control.
- **Usable, onto a tradable ticker.** A strategy can trade only these targets.
- **$q \le 0.001$.** Figure 2's best bin replicated at 54%, against 32% for $0.001 < q \le 0.01$ and 22% for $0.01 < q \le 0.10$.
- **One lag for each pair, and at most three sources for each target,** the smallest q first. The file stays small, and a draw's five places go to different ideas.

Of the 8,282 usable Granger edges onto a tradable ticker, 1,828 have $q \le 0.001$. The file keeps 270 of them, onto 133 of the 227 tradable targets tested. Of these, 174 are daily, 94 monthly and 2 quarterly. Their sources are 139 market prices and 131 FRED series. An explore strategy draw lists up to five of them onto its market's tickers, the least-used ticker first. The draw only suggests: the agent may use an edge or not.

**Two cautions.** First, the paper did not measure the replication of edges that are both onto a tradable ticker and below $q = 0.001$. All edges onto tradable tickers replicated at 20%, so expect less than the 54% of the q bin. Second, the q cut was chosen from the refit from 2020 to 2026, which is the window that a strategy on one of these edges is judged on. This is a mild selection on the test window: it chooses a bin, not edges, and a smaller q is the usual ranking before any test. The file holds only what the build knew, with no result after the build, so a draw can't prefer the edges that happened to hold.

**Reproduce.** Build as in Appendix A, then keep the build under its own name, put it on the Volume, and write the file:

```bash
mkdir -p "$STAGE/named/graphs"
cp "$STAGE/graphs/all.jsonl" "$STAGE/named/graphs/all-2020-01-01.jsonl"
modal volume put open-familyoffice-data "$STAGE/named/graphs/all-2020-01-01.jsonl" graphs/all-2020-01-01.jsonl
uv run python scripts/suggested_edges.py --store "$STAGE/named"
```

### 2026-12-24

**Much of the replication of daily edges comes from the closing hours (#3882).** [A later paper](../graph-edges-clock/README.md) measures the hour at which each daily series closes. When the source closes later than the target, the two changes share some hours, and the source predicts the target with nothing to trade. In the build as of 2020 that the draw uses, 46% of the daily pairs with a usable Granger edge and known hours are of this kind. After the build, their edges replicate 63% of the time, and 6% when the source is moved one more day back. The other daily edges replicate 9% of the time, against 7% for a control. The same holds for edges with $q \le 0.001$: 81% and 11%.

So three results of this paper need care for daily edges. These are the lift of the usable edges over the control, the ranking by q-value, and the high rate of links from market prices into FRED series. The later paper did not test the monthly, weekly and quarterly edges.

**What changed.** An overlapping edge is no longer usable, so `scripts/suggested_edges.py` leaves it out. The file `registry/graphs/suggested-edges.json` now holds 236 edges onto 120 targets, not 270 onto 133.

**The draw suggests no edges now (#4088).** [A later paper](../graph-edges-draw/README.md) tests the suggested edges themselves, after builds as of 2013 and 2020, against edges of the same source and lag that were not discoveries. The daily edges replicate 6% and 9% of the time, against 6% and 7%. The monthly edges, with the source one more month back because it is released after its month, replicate 14% and 26% of the time, against 10% and 31%. Neither clearly beats its control, so `registry/graphs/suggested-edges.json` now holds no edge.
