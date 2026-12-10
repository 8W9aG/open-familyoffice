# Do Predictive Links Between Holdings Make a Portfolio Less Diverse Than Its Correlations Say?

When one asset's returns predict another's a day later, the two assets move together more over a week than their daily correlation shows, so a portfolio weighted on daily correlations may be less diverse than it seems. We test whether a dependency graph of such links can correct this, using only links that persisted through three monthly builds made from the data known before 2020. Of the 24,531 pairs of 228 tradable tickers that we test, 2,496 are linked by a persistent edge. From 2020 to December 2026, a linked pair's weekly correlation is 0.011 higher than that of an unlinked pair with the same weekly correlation from 2017 to 2019, with $p = 0.0005$ in a permutation test. The excess of weekly over daily correlation is 0.017 higher, which places the effect in the lead and lag that the links describe. The effect is too small to matter for weights, however. Raising the correlation of linked pairs by the 0.021 fitted on 2020 to 2022 changed the volatility of 1,000 random baskets by less than 0.01 percentage points from 2023 to 2026, under hierarchical risk parity and under shrunk minimum variance. An adjustment that adds one day of lead and lag to every pair, with no graph, changed volatility more than the edges did. We therefore recommend neither a weighting adjustment nor a warning based on the graph's edges.

**Status:** Preprint. Work left: #967 (the rule that an edge is usable only when it was usable in each of the last three builds).

## Introduction

A portfolio's diversification is often judged by the correlations of its holdings' returns. When these correlations come from daily data, the measure assumes that the holdings react to news on the same day. If one holding reacts a day after another, the two move together over a week even when their daily returns are nearly uncorrelated, and the daily correlation understates how much they share. Lo and MacKinlay (1990) found such cross-autocorrelations in weekly US stock returns, with the returns of large stocks leading those of small ones. A risk model that reads only daily correlations would treat these stocks as more independent than they are.

A dependency graph offers a direct list of such links. The project builds one each month. It tests each ordered pair of its registered series for whether the past of one helps to predict the other ([Which macro and market series predict which?](../dependency-graph/README.md)). It keeps a link, or *edge*, only after a correction for the size of the search and checks on its stability. If two holdings of a portfolio share an edge, the graph says that they are linked beyond their same-day correlation. It is natural to ask whether a portfolio should then weight them as if they were more correlated, or at least warn its owner.

The difficulty is that the graph's edges are selected from a very large search. A second paper backdated a build of the graph to 1 January 2020 and refitted its edges on the following seven years ([Do Predictive Links Between Market and Macro Series Hold After the Search That Found Them?](../graph-edges-out-of-time/README.md)). Only 20% of the usable Granger edges that predict a tradable ticker, and 12% of the PCMCI ones, replicated after the build, which means that they kept their sign with $p < 0.05$ in the new data. The project therefore plans a stricter rule, under which an edge counts only when it was usable in each of the last three monthly builds (#967). Whether even the edges that pass such a rule carry information about future co-movement, and whether that information is large enough to change a portfolio's weights, has not been measured.

This paper measures both, out of time. We make three monthly builds of the graph as of November 2019, December 2019 and January 2020, and keep the edges that are usable in all three. We test them on the returns from 2020 to December 2026, which no build read. Our contributions are:

- Three backdated monthly builds of the graph, and the set of edges that persists through them, which is the set that the rule of #967 would have used at the start of 2020.
- A test of whether a persistent edge between two tickers predicts their later weekly correlation beyond their earlier weekly correlation, with a permutation null that holds the earlier correlation constant.
- A test of the mechanism: whether linked pairs gain more in weekly than in daily correlation, as a lead and lag between them would imply.
- A test of the use: whether hierarchical risk parity or shrunk minimum variance, given the edges, gives 1,000 random baskets lower risk from 2023 to 2026. The control allows for one day of lead and lag in every pair, without the graph.
- A count of the project's registered portfolios whose holdings share an edge.

The work bears on question 8 of the project's [research questions](../../docs/research-questions.md), which asks which series help to predict which, and on question 1, which asks how to evaluate strategies and portfolios.

## Related work

Three lines of work bear on this paper: the estimation of covariance for portfolios, the lead and lag between asset returns, and the discovery of predictive links between time series.

The first line holds that estimation error, not the model, limits optimised portfolios. DeMiguel et al. (2009) find that an equal-weighted portfolio usually matches or beats optimised ones out of sample, because the gain from optimal diversification is smaller than the loss from estimating its inputs. Ledoit and Wolf (2004) shrink the sample covariance toward a target in which every pair has the same correlation, with an intensity estimated from the data. They show that the shrunk matrix gives an active US equity portfolio a better information ratio. Jagannathan and Ma (2003) show that a long-only constraint on a minimum-variance portfolio acts like a shrinkage of the covariance matrix itself. López de Prado (2016) proposes hierarchical risk parity (HRP), which orders the assets by a clustering of their correlations. It then splits the weight down the ordered list, in inverse proportion to the variance of each half, without inverting the covariance matrix. Its evidence is a simulation. Both methods take a covariance estimated from past returns as their input. Neither uses information about which asset leads which, and this paper asks whether such information improves the input.

The second line documents the lead and lag itself. Lo and MacKinlay (1990) show that a weekly contrarian strategy on US stocks earns about half of its profit from cross-effects, in which one stock's return predicts another's. They find that large stocks lead small ones. They note that stale prices in small stocks could create the same pattern, although they cite their own earlier finding that the lead and lag cannot be completely attributed to stale prices. Newey and West (1987) give an estimator of a long-run covariance that adds the cross-covariances at short lags, with weights that keep the matrix positive semi-definite. They built it for standard errors, not for portfolios. We use it with one lag as a control that allows for a lead and lag of one day in every pair, without the graph. If the graph's edges carry no more than this generic allowance, the graph adds nothing to a weighting.

The third line finds the links. The graph tests each pair with a Granger regression. It then tests the members that a Granger edge touches with PCMCI, which tests each link conditioned on the likely parents of its target and of its source, to avoid false links between autocorrelated series (Runge et al., 2019). It adjusts each method's p-values for the whole build with the procedure of Benjamini and Hochberg (1995), which is proved for independent tests, and the graph's tests are not independent. Sackfield (2026) proposed a graph of economic series, drawn from the feature importances of forecasting models, as a map of what affects what in the markets. The project's graph keeps its members but tests each link. The project's out-of-time paper measured how much of the graph replicates after its build. This paper takes the next step and asks whether the part that persists is of use to a portfolio. A review of a 2026 paper on portfolio optimisation with causal networks is still open (#1323), and its method is not tested here.

## Method

**The graph and its edges.** The graph's members are the series in the project's registry that it can read: daily prices from Yahoo Finance and economic series from FRED. Each member is made stationary, as a log return for a price. An *edge* is a source, a target, a lag and a method, either Granger or PCMCI. An edge's q-value is its p-value adjusted for the build by the procedure of Benjamini and Hochberg (1995). A build calls an edge *usable* when its q-value is at most 0.10, its sign holds in three separate periods of its fit, and its sign holds in a held-out final fifth of its data. The earlier papers describe each check in full.

**The backdated builds.** A build as of a time $T$ reads a value only if it was published by $T$. We ran the project's monthly build, with its current code, as of 1 November 2019, 1 December 2019 and 1 January 2020, into a separate store that holds the same observations as the project's data volume. We call an edge *persistent* when it is usable in all three builds, with the same source, target and method. This is the rule of #967 as it would have stood at the start of 2020. Two tickers are *linked* when a persistent edge runs between them in either direction.

**The tickers and their returns.** We use the graph's members that are tradable tickers from Yahoo Finance with a log return: 228 tickers. For each ticker we read its daily log returns on weekdays and its weekly log returns on the graph's weekly grid, with the graph's own functions. The returns before the builds run from 1 January 2017 to 31 December 2019, as known on 1 January 2020. The returns after the builds run from 1 January 2020 to 7 December 2026, as known on 8 December 2026, the date of the latest monthly build on the data volume. No value after 1 January 2020 entered any build, so every measure after that date is out of sample for the edges.

**The correlations of a pair.** For each pair of tickers we compute the Pearson correlation of their weekly returns before the builds, $\rho^{w}_{\text{pre}}$, and of their daily and weekly returns after them, $\rho^{d}$ and $\rho^{w}$, on the dates where both have a return. A correlation needs at least 500 shared days or 100 shared weeks before the builds, and 600 days or 120 weeks in each window after them. We keep the 24,531 pairs that have every correlation. We also compute each correlation separately for the first half after the builds, 2020 to 2022, and the second half, 2023 to 7 December 2026.

**The lead and lag.** If the return of ticker $i$ predicts that of ticker $j$ a day later, their weekly returns share the part of $j$'s return that follows $i$'s, but their same-day returns do not. Such a pair gains more in weekly than in daily correlation. We therefore define the *lead-lag gap* of a pair as

$$
g = \rho^{w} - \rho^{d} .
$$

A lead and lag between two tickers raises $g$. A shared reaction on the same day does not.

**The test of a link.** Linked pairs differ from unlinked ones before the builds: their mean weekly correlation from 2017 to 2019 is 0.282, against 0.250. Because a pair's correlation persists, a raw comparison after the builds would partly restate that difference. We therefore sort the pairs into ten deciles of $\rho^{w}_{\text{pre}}$, and compute the mean outcome of the linked pairs less that of the unlinked pairs in each decile. We then average these differences, with weights equal to the number of linked pairs in each decile. We call this average the *gap* of the links. The null shuffles which pairs are linked within each decile, 2,000 times with seed 2458, and recomputes the gap. The one-sided p-value is the share of shuffles whose gap is at least the observed one, with the observed gap counted as one shuffle, so the smallest possible p-value is 0.0005. As a second view, we also fit the outcome by ordinary least squares on $\rho^{w}_{\text{pre}}$ and an indicator of a link. Pairs that are linked in one or two of the builds, but not in all three, are left out of both groups, so that the comparison is between persistent edges and no edge.

**The weightings.** We compare two ways of weighting a basket of tickers, each with and without the graph. HRP (López de Prado, 2016) takes the sample covariance of the last 252 days. Shrunk minimum variance takes the covariance shrunk toward a constant correlation (Ledoit & Wolf, 2004), and finds the long-only weights that minimise its variance. Both are the project's own implementations. Each has two variants, and each variant changes only its own base's covariance, so that a paired difference measures that change alone:

- *Edges.* The correlation $\rho_{ij}$ of each linked pair in the basket is raised to $\min(\rho_{ij} + \delta, 0.99)$, and the matrix is then moved to the nearest positive semi-definite matrix.
- *Lag.* The covariance gains the lag term of the Newey–West estimator with one lag, whose Bartlett weight is a half: $\tfrac{1}{2}(\Gamma_1 + \Gamma_1^{\top})$, where $\Gamma_1$ is the matrix of covariances between each ticker's return and every other ticker's return one day earlier. This allows for a lead and lag of one day in every pair, linked or not, and needs no graph.

The rise $\delta$ is the coefficient on a link in a least-squares fit of the lead-lag gap $g$ from 2020 to 2022 on an indicator of a link. It measures how much more a linked pair moves together over a week than its daily correlation shows, beyond an unlinked pair. We fit $\delta$ on the first half after the builds and test the weightings only on the second, so that the size of the adjustment is chosen without the data that judge it.

**The baskets.** We draw 1,000 baskets of 10 tickers each, at random with seed 2458, from the 226 tickers that have a return on every day from a year before 2023 to December 2026. Each basket is rebalanced on the first weekday of each month from January 2023, 48 times, with weights from the 252 days before the rebalance, and holds those weights to the next rebalance. Costs are not charged, because each comparison is between two weightings of the same basket on the same dates. For each basket and weighting, we measure the volatility of its weekly log returns, annualised by $\sqrt{52}$, and of its daily log returns, annualised by $\sqrt{261}$. We also measure its return a year, the exponential of its mean daily log return times 261, less 1. Its maximum drawdown is the largest fall in its wealth from a previous peak. Its turnover is the mean sum of the absolute changes in its weights at a rebalance. For each variant we report the mean paired difference from its base over the 1,000 baskets, with its t-statistic.

**The registry's portfolios.** Separately, we count the portfolios in the project's registry whose holdings' tickers share a usable edge in the latest build on the data volume, of 8 December 2026. That volume holds only one monthly build, so this count uses usable edges, not persistent ones.

The paper's first figure is animated. It steps between the two halves after the builds, so that a reader can see whether the links' gap holds in both.

## Do persistent edges predict a pair's later correlation?

Persistence through three monthly builds removed few edges, because the builds read almost the same data. Between the tickers, the three builds had 2,961, 2,951 and 2,965 usable edges, and 2,566 of them were usable in all three: 2,480 from Granger and 86 from PCMCI. These persistent edges link 2,496 of the 24,531 pairs with every correlation, or 10.2%. Another 689 pairs were linked in one or two builds only, and are left out of the tests below. The out-of-time paper found that only a fifth of usable Granger edges onto tradable tickers replicate over seven years. A filter that keeps 87% of the last build's edges cannot by itself remove most of the edges that will fail.

Even so, the persistent edges carry information about the years after the builds. Table 1 gives the results for each outcome. From 2020 to December 2026, the linked pairs had a mean weekly correlation of 0.342, against 0.308 for the unlinked pairs. Most of this difference of 0.034 restates the difference before the builds. Within deciles of the earlier weekly correlation, the gap is 0.011. No shuffle of the links within deciles reached it, so $p = 0.0005$, the smallest value the test can give, and the 95th percentile of the shuffled gaps was 0.005. The least-squares fit agrees: with the earlier weekly correlation held constant, a link adds 0.0110 to the later weekly correlation, with a standard error of 0.0030.

**Table 1.** The gap of the persistent edges, by outcome. The gap is the mean outcome of linked pairs less that of unlinked pairs within deciles of the weekly correlation from 2017 to 2019, weighted by the linked pairs in each decile. The null is the 95th percentile of the gap over 2,000 shuffles of the links within deciles. The fit is the coefficient on a link in a least-squares fit that also holds the earlier weekly correlation, with its standard error. There are 23,842 pairs, of which 2,496 are linked.

| Outcome | Linked mean | Unlinked mean | Gap | Null, 95th percentile | p | Fit (s.e.) |
|---|---|---|---|---|---|---|
| Weekly correlation, 2020 to 2026 | 0.342 | 0.308 | 0.011 | 0.005 | 0.0005 | 0.0110 (0.0030) |
| Weekly correlation, 2020 to 2022 | 0.435 | 0.399 | 0.011 | 0.006 | 0.0030 | 0.0098 (0.0037) |
| Weekly correlation, 2023 to 2026 | 0.235 | 0.201 | 0.015 | 0.005 | 0.0005 | 0.0154 (0.0029) |
| Lead-lag gap $g$, 2020 to 2026 | 0.030 | 0.014 | 0.017 | 0.002 | 0.0005 | 0.0171 (0.0014) |

The effect holds in both halves after the builds (Figure 1). It is 0.011 from 2020 to 2022, a period that includes the market crash of March 2020, and 0.015 from 2023 to December 2026. Correlations were higher in the first half, with a mean of 0.399 for unlinked pairs against 0.201 in the second, as correlations tend to rise in a falling market (Longin & Solnik, 2001). In both halves the linked pairs sit above the unlinked pairs in most deciles. The exception is the lowest decile, whose linked pairs had a negative mean correlation in both halves, which suggests that some edges there link tickers that tend to move against each other.

![Figure 1. The mean weekly correlation after the builds, by decile of the weekly correlation from 2017 to 2019, for pairs linked by a persistent edge and for the other pairs. The figure steps from 2020 to 2022 to 2023 to 2026.](media/deciles.svg)

**Figure 1.** The mean weekly correlation after the builds, by decile of the weekly correlation from 2017 to 2019, for pairs linked by a persistent edge (blue) and for the other pairs (grey). The figure alternates between the two halves after the builds. Both halves show the linked pairs higher in most deciles, by a gap of about one hundredth of correlation.

The lead-lag gap locates the effect. A linked pair's weekly correlation exceeds its daily correlation by 0.030 on average after the builds, against 0.014 for an unlinked pair, and the gap within deciles is 0.017 (Table 1). Because the gap of the links is linear in the outcome, the gap in daily correlation is the difference of the two rows: $0.0112 - 0.0172 = -0.0060$. A persistent edge therefore predicts a slightly lower daily correlation and a higher weekly one, which is the pattern of a lead and lag between the two tickers, not of a stronger shared reaction on the same day.

## Which edges carry the effect?

Figure 2 splits the persistent edges into groups. The Granger edges, which make up 97% of them, give a gap of 0.011 in weekly correlation, the same as all the edges together. The 82 pairs linked by a persistent PCMCI edge give a gap of 0.037, more than three times as large, with $p = 0.010$. The 57 pairs with an edge in each direction give a gap of 0.038, with $p = 0.024$. These small groups have wide nulls, because a few dozen pairs give a noisy mean, but both clear the 95th percentile of their nulls. PCMCI tests only the members that a Granger edge touches, and conditions each edge on the likely parents of its target and of its source. Its edges are therefore fewer and, on this evidence, stronger.

![Figure 2. The gap in correlation after the builds for six groups of edges, each with the 95th percentile of its null.](media/groups.svg)

**Figure 2.** The gap of each group of edges, linked less unlinked within deciles, from 2020 to December 2026. The green bar is the lead-lag gap $g$ of all persistent edges. The blue bars are the gaps in weekly correlation. The black tick on each bar is the 95th percentile of its null. Only the 353 pairs linked in the last build but not in all three fail to clear their null.

The last group tests the rule of #967 directly. The 353 pairs that the last build linked, but that were not linked in all three builds, give a gap of 0.012, with $p = 0.067$ and a null 95th percentile of 0.013. Their gap is about as large as that of the persistent edges, but it is not distinguishable from chance with this many pairs. The rule therefore removes pairs whose effect is no larger than average, rather than a group of clearly false links. With builds one month apart, it mainly drops edges that sit near the threshold of a check.

## Does a weighting gain from the edges?

The adjustment to a weighting is small by construction. Fitted on 2020 to 2022, a link adds $\delta = 0.021$ to the lead-lag gap, with a standard error of 0.002. A basket of 10 tickers has 45 pairs, of which about 10% are linked, so the edges variant raises about four or five correlations by 0.021 each. Of the 1,000 baskets, 956 hold at least one linked pair.

Table 2 gives each weighting's mean measures from January 2023 to December 2026, and Figure 3 gives the paired differences. Under HRP, the edges variant raised the weekly volatility by 0.15 basis points a year, with a t-statistic of 0.89, and left the return a year and the drawdown unchanged within their errors. Under shrunk minimum variance, it lowered the weekly volatility by 0.07 basis points, with a t-statistic of $-1.92$. It also lowered the return a year by 2.1 basis points, with a t-statistic of $-7.45$, because the minimum-variance weights respond to every change in the covariance, within the limit that the long-only constraint sets (Jagannathan & Ma, 2003). Restricted to the 956 baskets with a linked pair, every difference is of the same size. None of these differences would matter to an investor, since a basis point is one hundredth of a percentage point.

**Table 2.** The mean measures of 1,000 random baskets of 10 tickers, rebalanced monthly from January 2023 to December 2026, for each weighting. Volatility and the return are a year. Turnover is the mean sum of the absolute changes in weight at a rebalance. No costs are charged.

| Weighting | Weekly volatility | Daily volatility | Return a year | Maximum drawdown | Turnover |
|---|---|---|---|---|---|
| HRP | 9.819% | 9.701% | 7.844% | 11.714% | 0.121 |
| HRP, edges | 9.821% | 9.703% | 7.853% | 11.712% | 0.121 |
| HRP, lag | 9.841% | 9.710% | 7.903% | 11.695% | 0.132 |
| Shrunk minimum variance | 9.226% | 9.153% | 5.991% | 11.842% | 0.088 |
| Shrunk minimum variance, edges | 9.225% | 9.153% | 5.971% | 11.851% | 0.088 |
| Shrunk minimum variance, lag | 9.233% | 9.141% | 6.027% | 11.738% | 0.097 |

![Figure 3. The mean paired difference in weekly volatility and in return a year for the edges and lag variants of HRP and of shrunk minimum variance, in basis points, with whiskers of two standard errors.](media/baskets.svg)

**Figure 3.** The mean paired difference of each variant from its base, over 1,000 baskets, in basis points, with whiskers of two standard errors. Left: the weekly volatility a year. Right: the return a year. The edges variants, in blue, sit at zero for volatility. The lag variants, in orange, move both measures more.

The lag variant, which needs no graph, changed the baskets more than the edges did. Under HRP it raised the weekly volatility by 2.2 basis points, with a t-statistic of 4.44, and the return a year by 5.9 basis points. Under shrunk minimum variance it raised the weekly volatility by 0.7 basis points, with a t-statistic of 2.33, and lowered the daily volatility by 1.2 basis points and the maximum drawdown by 10.5 basis points. Its return a year rose by 3.5 basis points, with a t-statistic of 1.80. In neither base did an allowance for lead and lag lower the weekly volatility, which is the risk that a lead and lag adds to. We did not measure why, and the changes are too small to repay a search for the reason.

The scale of the adjustment explains the null result. The edges variants raise four or five of 45 correlations by 0.021, and a weighting can respond to that change only in part. The effect of an edge on weekly correlation, 0.011, is about a thirtieth of a typical pair's weekly correlation of 0.31 after the builds, so even a perfect allowance for it would not move a basket's risk by much.

## How many of the registry's portfolios hold linked members?

The question of a warning depends on how often a portfolio would trigger it. Of the 37 portfolios in the project's registry, 13 hold strategies whose tickers share a usable edge in the latest build, of 8 December 2026. They are 5 of the 10 weighted by HRP, 4 of the 10 weighted by inverse volatility, 3 of the 13 with equal weights, and 1 of the 4 with shrunk minimum variance. The latest build links 9,139 pairs of the registry's tickers, so a warning on any shared edge would fire for a third of the portfolios. Given the size of the effect in the previous sections, such a warning would almost always describe a difference in correlation of about one hundredth.

## Discussion

The results separate two questions that the issue behind this paper joined. The first is whether a persistent edge between two tickers says anything about their future co-movement. It does: the effect holds out of time, in both halves after the builds, in a permutation test that holds the earlier correlation constant, and it has the signature of the lead and lag that the edge describes. The second is whether the effect is large enough to change a portfolio. It is not. A rise of about 0.01 to 0.02 in correlation, on a tenth of pairs, cannot move the risk of a diversified basket by an amount that an investor would notice, and the weightings did not gain from it.

Two other explanations deserve attention. The first is that the edges select pairs whose correlation was rising before the builds, so that the gap restates a trend rather than a link. The deciles hold the level of the earlier correlation, not its trend, so this cannot be ruled out. But the lead-lag gap is harder to explain by a trend, because a trend in the shared factor would raise daily and weekly correlation together, while the linked pairs gained only in weekly correlation. The second explanation is stale prices. Lo and MacKinlay (1990) note that small stocks whose prices update late appear to follow large stocks, although they do not test how much of their lead and lag this explains. Some of the graph's tickers are futures and international funds that close at other times than US stocks, and a daily lead from such a mismatch in closing times would look like an edge. This would not make the edge false for a portfolio, since the co-movement over a week is real either way, but it suggests that a simple adjustment for closing times could capture much of it without a graph.

The comparison with the lag variant supports that view. An allowance for one day of lead and lag in every pair moved the baskets more than the graph's edges did, and the edges did not beat it in any measure. This is in the spirit of DeMiguel et al. (2009), who find that the gain from optimising weights is usually smaller than the loss from estimating their inputs. It also agrees with the out-of-time paper, which found that the graph's Granger edges onto tradable tickers keep a median of 30% of their size and replicate a fifth of the time. A small, real effect on a portfolio's risk is what such edges would be expected to give.

The stronger results for PCMCI and for two-way edges suggest where a future use might lie. These groups are small, and their gaps of 0.037 and 0.038 are still small in absolute terms. If a later test with more builds finds them stable, a portfolio of few holdings, where one pair carries more weight, could notice them.

## Limitations

- The three builds are one month apart and read nearly the same data, so persistence through them removed only 13% of the last build's edges. The rule of #967, applied to builds that span more time, could select a different set.
- The test covers the 228 tradable tickers from Yahoo Finance that the graph reads, not the strategies that hold them. A portfolio holds strategies, whose positions change, so the co-movement of two strategies differs from that of their tickers.
- The pairs share tickers, and the tickers share common shocks, so the pairs are not independent. The permutation test shuffles links among pairs and does not allow for this, so its p-values are likely too small. The size of the effect, not its significance, carries the argument of this paper.
- The baskets are random sets of 10 tickers, weighted monthly. A portfolio with fewer holdings, more linked pairs or a different rebalance might gain more from the edges.
- The tickers span several asset classes, and Ledoit and Wolf (2004) warn that their constant-correlation target does not suit assets from different classes. The shrunk minimum-variance base is the project's own, and it applies that target anyway.
- The rise $\delta$ is a single number for all linked pairs. An adjustment that varied with an edge's size, lag or method could do better, and Figure 2 suggests that PCMCI edges would deserve a larger one.
- The count of the registry's portfolios uses the latest build's usable edges, because the data volume holds only one monthly build. It overstates the share that the rule of #967 would flag.

## Conclusion

A dependency graph's persistent edges between two tickers predict a small rise in their weekly correlation out of time, about 0.011, and the rise has the form of the lead and lag that the edges describe. The rise is too small to change a portfolio. Neither HRP nor shrunk minimum variance gained from the edges on 1,000 baskets from 2023 to 2026, and a generic allowance for one day of lead and lag, with no graph, moved the baskets more. We therefore recommend no adjustment to the project's weightings and no warning for shared edges. The question can return when the project has the monthly builds that #967 needs, for PCMCI and two-way edges in particular.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Jagannathan, R., & Ma, T. (2003). *Risk reduction in large portfolios: Why imposing the wrong constraints helps*. The Journal of Finance, 58(4), 1651–1683. [doi.org/10.1111/1540-6261.00580](https://doi.org/10.1111/1540-6261.00580).
- Ledoit, O., & Wolf, M. (2004). *Honey, I shrunk the sample covariance matrix*. Journal of Portfolio Management, 30(4), 110–119. [doi.org/10.3905/jpm.2004.110](https://doi.org/10.3905/jpm.2004.110).
- Lo, A. W., & MacKinlay, A. C. (1990). *When are contrarian profits due to stock market overreaction?* Review of Financial Studies, 3(2), 175–205. [doi.org/10.1093/rfs/3.2.175](https://doi.org/10.1093/rfs/3.2.175).
- Longin, F., & Solnik, B. (2001). *Extreme correlation of international equity markets*. The Journal of Finance, 56(2), 649–676. [doi.org/10.1111/0022-1082.00340](https://doi.org/10.1111/0022-1082.00340).
- López de Prado, M. (2016). *Building diversified portfolios that outperform out-of-sample*. Journal of Portfolio Management, 42(4), 59–69. [doi.org/10.3905/jpm.2016.42.4.059](https://doi.org/10.3905/jpm.2016.42.4.059).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Runge, J., Nowack, P., Kretschmer, M., Flaxman, S., & Sejdinovic, D. (2019). *Detecting and quantifying causal associations in large nonlinear time series datasets*. Science Advances, 5(11), eaau4996. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996).
- Sackfield, W. (2026). *Economic causality: Finding out what affects what in the markets*. Subsack. [sackfield.substack.com/p/economic-causality](https://sackfield.substack.com/p/economic-causality).

## Appendices

### Appendix A: Reproduce

The series are private to the project's data volume, and only counts, rates and fitted values are in `results.jsonl`. With the volume's `observations/yahoo-finance` and `observations/fred` folders copied into a staging store `STAGE`, outside the repository, the three builds run oldest first, because the store refuses a build older than its latest:

```bash
for d in 2019-11-01 2019-12-01 2020-01-01; do
  uv run open-familyoffice graph --store "$STAGE" --as-of "${d}T00:00:00+00:00"
done
```

Each build took about 22 minutes on ten processes. The study then reads the builds, the returns and the volume's latest `graphs/all.jsonl`, and writes the results:

```bash
uv run python scripts/edge_diversity_study.py --store "$STAGE" \
  --until 2026-12-08T08:47:59.416684+00:00 --latest all.jsonl
uv run python scripts/paper_figures.py
```

The permutation test and the baskets use seed 2458. The study took about 25 minutes, most of it in the baskets. `scripts/edge_diversity_model.py` holds the pure functions, and `tests/test_edge_diversity.py` tests them. The code of the builds is the project's at the commit of this paper, so a rerun with later code may give other edges.

### Appendix B: The gap by decile

**Table 3.** The mean weekly correlation from 2020 to December 2026, by decile of the weekly correlation from 2017 to 2019, for pairs linked by a persistent edge and for unlinked pairs.

| Decile | Linked | Unlinked | Difference |
|---|---|---|---|
| 1 | -0.078 | 0.038 | -0.116 |
| 2 | 0.211 | 0.162 | +0.049 |
| 3 | 0.217 | 0.216 | +0.001 |
| 4 | 0.279 | 0.269 | +0.010 |
| 5 | 0.316 | 0.313 | +0.003 |
| 6 | 0.342 | 0.339 | +0.003 |
| 7 | 0.397 | 0.363 | +0.035 |
| 8 | 0.414 | 0.392 | +0.022 |
| 9 | 0.445 | 0.442 | +0.003 |
| 10 | 0.630 | 0.573 | +0.058 |
