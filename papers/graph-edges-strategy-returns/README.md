# Do Predictive Links Between Tickers Carry Over to the Strategies That Trade Them?

A weighting that allows for predictive links between tickers assumes that the links carry over to the strategies that trade them. We test this assumption. An earlier paper found that tickers joined by a link of the project's dependency graph, persistent through three monthly builds made before 2020, moved together slightly more from 2020 on. We map the same links onto 225 strategies through the tickers that each one trades, and call two strategies linked when a link joins a ticker of one to a different ticker of the other. From 2020 to December 2026, a linked pair of strategies had a weekly correlation 0.010 lower than an unlinked pair with the same weekly correlation from 2017 to 2019, with $p = 1.0$ in a permutation test for a rise. The rise fitted on 2020 to 2022, which a weighting would apply, was negative and is therefore zero. The gain of the tickers thus disappears at the level of the strategies. Pairs that trade a common ticker, and pairs linked by PCMCI, the graph's stricter method, did move together more, by 0.062 and 0.029. Raising the correlation of linked strategies by the tickers' rise of 0.021 changed the volatility of 1,000 random baskets by 0.5 basis points a year at most, and that of the registry's 21 portfolios by less. We therefore recommend that the rule of persistent edges should not change how the project weights its portfolios.

**Status:** Preprint. Work left: #967 (the rule that an edge is usable only when it was usable in each of the last three builds).

## Introduction

A portfolio of trading strategies is diversified when its strategies' returns move apart. The correlations that a weighting reads come from the strategies' own returns, but a strategy's return is the product of its positions and its tickers' returns. When a strategy holds a ticker only part of the time, or holds it long and short at different times, its returns share only part of that ticker's movements. A link between two tickers, such as one ticker's return predicting another's a day later, therefore need not appear as a link between two strategies that trade them.

An earlier paper of this project tested such links on the tickers themselves ([Do Predictive Links Between Holdings Make a Portfolio Less Diverse Than Its Correlations Say?](../graph-edges-portfolio-diversity/README.md)). It took the links of the project's dependency graph that persisted through three monthly builds made before 2020. From 2020 to December 2026, two tickers that such a link joined had a weekly correlation 0.011 higher than two unlinked tickers with the same earlier correlation. The excess of their weekly over their daily correlation was 0.017 higher, which is the mark of a lead and lag between them. The effect was too small to change a weighting of tickers, and that paper named its own main limitation: a portfolio holds strategies, not tickers.

This paper removes that limitation. It maps the same persistent links onto pairs of strategies through the tickers that each strategy trades, and repeats the earlier tests on the strategies' recorded returns. Our contributions are:

- A test of whether a persistent link between two strategies' tickers predicts the strategies' later weekly correlation, beyond their earlier weekly correlation, with the permutation null of the earlier paper.
- The same test for strategies that trade at most two tickers, where the mapping from tickers to strategies is least diluted. The test also covers pairs of strategies that trade a common ticker, which shows what a direct overlap does.
- A test of the use: whether shrunk minimum variance or hierarchical risk parity, with the correlation of linked strategies raised, gives the project's registered portfolios and 1,000 random baskets of strategies lower risk from 2023 to 2026.

The work bears on question 8 of the project's [research questions](../../docs/research-questions.md), which asks which series help to predict which, and on question 1, which asks how to evaluate strategies and portfolios.

## Related work

Three lines of work bear on this paper: the estimation of covariance for portfolios, the lead and lag between asset returns, and the difference between the risk of an asset and that of a strategy that trades it.

The first line holds that estimation error, not the model, limits optimised portfolios. DeMiguel et al. (2009) find that an equal-weighted portfolio usually matches or beats optimised ones out of sample, because the gain from optimal diversification is smaller than the loss from estimating its inputs. Ledoit and Wolf (2004) shrink the sample covariance toward a target in which every pair has the same correlation, with an intensity estimated from the data. Jagannathan and Ma (2003) show that a long-only constraint on a minimum-variance portfolio acts like a shrinkage of the covariance matrix itself. López de Prado (2016) proposes hierarchical risk parity (HRP), which orders the assets by a clustering of their correlations and splits the weight down the ordered list, without inverting the covariance matrix. Each of these methods takes a covariance estimated from past returns. The earlier paper of this project asked whether a list of predictive links could improve that input for tickers, and found the gain too small to measure. This paper asks the same question one level up, where a portfolio of this project actually allocates.

The second line documents the lead and lag itself. Lo and MacKinlay (1990) show that a weekly contrarian strategy on US stocks earns about half of its profit from cross-effects, in which one stock's return predicts another's, with large stocks leading small ones. Newey and West (1987) give an estimator of a long-run covariance that adds the cross-covariances at short lags, with weights that keep the matrix positive semi-definite. As in the earlier paper, we use it with one lag as a control that allows for a lead and lag of one day in every pair, without the graph.

The third line concerns the step from assets to strategies. A strategy that times its exposure has a return whose correlation with another strategy's depends on when each is in the market, not only on the correlation of the assets. We found no study that maps a graph of predictive links between assets onto strategies that trade them, so this mapping, and the rule that two strategies are linked when any of their tickers are, is our own step. The graph's links come from Granger regressions and from PCMCI, which tests each link conditioned on the likely parents of its target and of its source (Runge et al., 2019). Each method's p-values are adjusted for the whole build with the procedure of Benjamini and Hochberg (1995).

## Method

**The graph and its edges.** The graph's members are the series in the project's registry that it can read: daily prices from Yahoo Finance and economic series from FRED. An *edge* is a source, a target, a lag and a method, either Granger or PCMCI. An edge's q-value is its p-value adjusted for the build by the procedure of Benjamini and Hochberg (1995). A build calls an edge *usable* when its q-value is at most 0.10, and its sign holds in three periods of its fit and in a held-out final fifth of its data. As in the earlier paper, we ran the project's monthly build as of 1 November 2019, 1 December 2019 and 1 January 2020, with its current code, into a store that holds a copy of the project's observations. A build as of a time reads a value only if it was published by that time. An edge is *persistent* when it is usable in all three builds, with the same source, target and method. Two tickers are *linked* when a persistent edge runs between them in either direction.

**The strategies and their returns.** A strategy is in the study when every ticker that it trades is one of the graph's tradable tickers from Yahoo Finance, and its recorded backtest runs from before 1 January 2017 to at least 4 December 2026. Of the 546 strategies with a recorded backtest, 225 pass. A strategy's returns are the net returns of its record, after the project's costs, which the record keeps to seven decimal places. We sum each strategy's log returns by calendar day, and count a weekend's returns on the following Monday. A weekday inside a record's span with no return is a day with no trade, and its return is zero. A *weekly* return is the sum of the daily log returns in an ISO week. A record that trades by the hour gives its daily return as the sum of its hours on each date of their time stamps.

**Links between strategies.** Let $T_a$ be the set of tickers that strategy $a$ trades, and $E$ the set of linked pairs of tickers. Strategies $a$ and $b$ are *linked* when

$$
\exists\, s \in T_a,\ t \in T_b,\ s \neq t : \{s, t\} \in E .
$$

This mapping is our own step, and it is generous: a strategy that trades 140 stocks is linked to almost every other. We therefore also test the *narrow* group, the 124 strategies that trade one or two tickers, where a link between strategies rests on few links between tickers. Two strategies that trade a common ticker are left out of the main test, because the common ticker joins them more directly than an edge can. We test those pairs separately, as a measure of what a direct overlap does.

**The correlations and the test of a link.** For each pair of strategies we compute the Pearson correlation of their weekly returns from 2017 to 2019, $\rho^{w}_{\text{pre}}$, and of their daily and weekly returns from 2020 to 4 December 2026, $\rho^{d}$ and $\rho^{w}$. The thresholds of shared days and weeks are those of the earlier paper. Of the 25,200 pairs of the 225 strategies, every pair has every correlation. The *lead-lag gap* of a pair is

$$
g = \rho^{w} - \rho^{d} ,
$$

which a lead and lag of a day between the two raises and a shared reaction on the same day does not. The test of a link is that of the earlier paper. We sort the pairs into ten deciles of $\rho^{w}_{\text{pre}}$, take the mean outcome of the linked pairs less that of the unlinked pairs in each decile, and average these differences with weights equal to the linked pairs in each decile. We call this average the *gap* of the links. The null shuffles the links within each decile 2,000 times, with seed 2599. The one-sided p-value is the share of shuffles whose gap is at least the observed one, with the observed gap counted as one shuffle. Pairs linked in one or two builds, but not in all three, are left out of both groups. As a second view, we fit the outcome by ordinary least squares on $\rho^{w}_{\text{pre}}$ and an indicator of a link.

**The weightings.** We compare two weightings, HRP on the sample covariance of the last 252 days and the long-only minimum-variance portfolio of the covariance shrunk toward a constant correlation (Ledoit & Wolf, 2004). Both are the project's own implementations. Each has three variants, and each variant changes only its own base's covariance:

- *Strategy rise.* The correlation $\rho_{ab}$ of each linked pair of strategies is raised to $\min(\rho_{ab} + \delta_s, 0.99)$, and the matrix is moved to the nearest positive semi-definite matrix. The rise $\delta_s$ is the coefficient on a link in a least-squares fit of $g$ from 2020 to 2022 on an indicator of a link, floored at zero, as the earlier paper fitted it for tickers.
- *Ticker rise.* The same change with $\delta_t = 0.021$, the rise that the earlier paper fitted on tickers. This is the adjustment that a portfolio would make if it took the tickers' result as it stands.
- *Lag.* The covariance gains the lag term of the Newey–West estimator with one lag, $\tfrac{1}{2}(\Gamma_1 + \Gamma_1^{\top})$, where $\Gamma_1$ is the matrix of covariances between each strategy's return and every other strategy's return a day earlier (Newey & West, 1987). It needs no graph.

**The books.** Each book is rebalanced on the first weekday of each month from January 2023, 48 times, with weights from the 252 days before, and holds the weights to the next rebalance. Costs are not charged again, because each comparison is between two weightings of the same strategies on the same dates. We measure each book's volatility of weekly log returns, annualised by $\sqrt{52}$, its volatility of daily log returns, annualised by $\sqrt{261}$, its return a year and its turnover, as in the earlier paper. The *registered portfolios* are the 21 portfolios of the project's registry that hold two or more strategies of the study, each weighted on those strategies alone, whatever the weighting that the portfolio itself uses. The *random baskets* are 1,000 sets of five strategies, drawn with seed 2599 from the 225, five being near the size of the registry's largest portfolios. For each variant we report the mean paired difference from its base, with its t-statistic.

The paper's first figure is animated. It steps between the two halves after the builds, so that a reader can see whether the gap holds in both.

## Do linked strategies move together more?

The three builds had 3,067, 3,051 and 3,074 usable edges between the tickers, and 2,668 of them were usable in all three. The earlier paper, with the code of its own commit, found 2,566, so the current code keeps a similar set. The persistent edges link 2,591 pairs of tickers. Mapped onto the strategies, they link 11,287 of the 25,200 pairs, or 45%. Another 3,608 pairs trade a common ticker, and 2,350 pairs are linked in one or two builds only. Both groups are left out of the main test, which leaves 19,242 pairs.

The linked pairs of strategies did not move together more than their earlier correlation implies (Table 1). Their mean weekly correlation from 2020 to December 2026 was 0.084, against 0.064 for unlinked pairs. But they had also been more correlated before the builds, at 0.077 against 0.039. Within deciles of that earlier correlation, the gap is $-0.010$, and no shuffle of the links gave a gap that low, so the p-value for a rise is 1.0. The least-squares fit agrees in sign: a link changes the later weekly correlation by $-0.0041$, with a standard error of 0.0022. For the tickers, the earlier paper found a gap of $+0.011$.

**Table 1.** The gap of the persistent edges between strategies, by outcome and group. The gap is the mean outcome of linked pairs less that of unlinked pairs within deciles of the weekly correlation from 2017 to 2019, weighted by the linked pairs in each decile. The null is the 95th percentile of the gap over 2,000 shuffles of the links within deciles, and p is the share of shuffles at or above the gap. The fit is the coefficient on a link in a least-squares fit that also holds the earlier weekly correlation, with its standard error.

| Group and outcome | Pairs | Linked | Gap | Null, 95th percentile | p | Fit (s.e.) |
|---|---|---|---|---|---|---|
| All, weekly correlation 2020 to 2026 | 19,242 | 11,287 | -0.010 | 0.004 | 1.0 | -0.0041 (0.0022) |
| All, weekly correlation 2020 to 2022 | 19,242 | 11,287 | -0.009 | 0.005 | 0.998 | -0.0058 (0.0027) |
| All, weekly correlation 2023 to 2026 | 19,242 | 11,287 | -0.016 | 0.004 | 1.0 | -0.0071 (0.0023) |
| All, lead-lag gap $g$, 2020 to 2026 | 19,242 | 11,287 | 0.002 | 0.002 | 0.026 | -0.0008 (0.0010) |
| Narrow, weekly correlation 2020 to 2026 | 6,341 | 1,314 | -0.025 | 0.010 | 1.0 | -0.0096 (0.0043) |
| Narrow, lead-lag gap $g$, 2020 to 2026 | 6,341 | 1,314 | 0.006 | 0.004 | 0.006 | 0.0013 (0.0022) |
| PCMCI edge, weekly correlation 2020 to 2026 | 10,290 | 2,335 | 0.029 | 0.008 | 0.0005 | 0.0397 (0.0035) |
| Common ticker, weekly correlation 2020 to 2026 | 10,002 | 2,047 | 0.062 | 0.010 | 0.0005 | 0.0608 (0.0038) |

The result holds in both halves after the builds (Figure 1). The gap is $-0.009$ from 2020 to 2022 and $-0.016$ from 2023 to December 2026. The deciles show its form. In the six lowest deciles, the linked pairs sit below the unlinked pairs, and in the four highest they sit above them (Appendix B). A link therefore marks pairs whose correlation stays far from the middle, in either direction, rather than pairs whose correlation rises. Because most linked pairs fall in the lower deciles, the weighted gap is negative.

![Figure 1. The mean weekly correlation of two strategies after the builds, by decile of their weekly correlation from 2017 to 2019, for linked and unlinked pairs. The figure steps from 2020 to 2022 to 2023 to 2026.](media/deciles.svg)

**Figure 1.** The mean weekly correlation of two strategies after the builds, by decile of their weekly correlation from 2017 to 2019, for pairs linked by a persistent edge (blue) and for the other pairs (grey). The figure alternates between the two halves after the builds. In both halves, the linked pairs sit below the unlinked pairs in the low deciles and above them in the high deciles.

The lead and lag that the tickers showed survives only in a weak form. Across all pairs, the lead-lag gap of linked strategies is 0.002 within deciles, with $p = 0.026$, against 0.017 for the tickers. The least-squares fit, which holds the earlier correlation as a line rather than in deciles, gives $-0.0008$, with a standard error of 0.0010. In the narrow group, the gap is 0.006, with $p = 0.006$, but the fit is again within its error of zero. A strategy that holds a ticker only part of the time passes on only part of that ticker's lead and lag, and these numbers suggest that little of it is left.

## Which pairs of strategies do move together?

Two groups of pairs did move together more than their earlier correlation implies (Figure 2). The first is the pairs that trade a common ticker but share no edge. Their gap is 0.062, about four times the gap of linked tickers, with $p = 0.0005$, the smallest value that the test can give. A common ticker is a direct overlap of exposure, so this group shows what a real link between two strategies looks like in this test.

The second group is the pairs linked by a persistent PCMCI edge. PCMCI tests each link conditioned on the likely parents of its target and of its source (Runge et al., 2019). Against unlinked pairs, these 2,335 pairs have a gap of 0.029, with $p = 0.0005$, and the fit gives 0.040. The earlier paper also found the PCMCI edges between tickers the strongest, with a gap of 0.037. The PCMCI pairs are a subset of the linked pairs, so the pairs linked by Granger edges alone lie below the unlinked ones, which suggests that most Granger edges carry nothing that the strategies share.

![Figure 2. The gap in weekly correlation after the builds, and in the lead-lag gap, for six groups of pairs of strategies, each with the 95th percentile of its null.](media/groups.svg)

**Figure 2.** The gap of each group of pairs of strategies, linked less unlinked within deciles, from 2020 to December 2026. The green bars are the lead-lag gaps. The blue bars are the gaps in weekly correlation. The black tick on each bar is the 95th percentile of its null. A common ticker and a PCMCI edge raise the later correlation. All persistent edges together, and those between narrow strategies, lower it.

## Does a weighting of strategies gain from the edges?

The rise that a weighting would apply is zero at the level of the strategies. Fitted on 2020 to 2022, a link changes the lead-lag gap of two strategies by $-0.0026$, with a standard error of 0.0015, so $\delta_s$ is floored at zero. The strategy rise therefore leaves every correlation as it was. It still differs from its base only through the move to the nearest positive semi-definite matrix, by $-0.2$ basis points of weekly volatility a year under HRP, with a t-statistic of $-1.64$.

The ticker rise, which a portfolio would apply if it took the tickers' result as it stands, did not help either (Figure 3). Of the 1,000 random baskets of five strategies, 951 hold a linked pair, and on average 51% of a basket's pairs are linked. Under shrunk minimum variance, the ticker rise raised the weekly volatility by 0.54 basis points a year, with a t-statistic of 6.44, and raised the return a year by 7.5 basis points. Under HRP, it changed the weekly volatility by 0.06 basis points, with a t-statistic of 0.38, and lowered the return a year by 1.1 basis points. The mean weekly volatility of a basket was 3.16% a year under minimum variance and 3.25% under HRP (Table 2), so none of these changes would matter to an investor.

**Table 2.** The mean measures of 1,000 random baskets of five strategies, rebalanced monthly from January 2023 to December 2026, for each weighting. Volatility and the return are a year. Turnover is the mean sum of the absolute changes in weight at a rebalance. No further costs are charged.

| Weighting | Weekly volatility | Daily volatility | Return a year | Maximum drawdown | Turnover |
|---|---|---|---|---|---|
| HRP | 3.246% | 3.179% | -0.936% | 13.086% | 0.109 |
| HRP, strategy rise | 3.244% | 3.176% | -0.937% | 13.082% | 0.109 |
| HRP, ticker rise | 3.246% | 3.178% | -0.947% | 13.111% | 0.109 |
| HRP, lag | 3.270% | 3.203% | -0.894% | 12.929% | 0.112 |
| Shrunk minimum variance | 3.159% | 3.115% | -0.378% | 12.105% | 0.108 |
| Shrunk minimum variance, strategy rise | 3.159% | 3.115% | -0.378% | 12.105% | 0.108 |
| Shrunk minimum variance, ticker rise | 3.165% | 3.119% | -0.302% | 11.938% | 0.108 |
| Shrunk minimum variance, lag | 3.182% | 3.138% | -0.312% | 11.982% | 0.110 |

The registry's portfolios gave the same answer with less power. Of the 21 portfolios that hold two or more strategies of the study, only 3 hold a linked pair, all of them portfolios of currency strategies (Appendix C). In the other 18, the strategies either trade a common ticker or trade tickers that no persistent edge joins, so no rise can change their weights. Under shrunk minimum variance, the ticker rise changed the weekly volatility of the three linked portfolios by 0.11, 1.34 and $-0.15$ basis points a year. Over all 21, the mean change was 0.06 basis points, with a t-statistic of 0.96.

![Figure 3. The mean paired difference in weekly volatility a year for each variant of HRP and of shrunk minimum variance, in 1,000 random baskets of strategies and in 21 registered portfolios, in basis points, with whiskers of two standard errors.](media/changes.svg)

**Figure 3.** The mean paired difference in weekly volatility a year of each variant from its base, in basis points, with whiskers of two standard errors. Left: 1,000 random baskets of five strategies. Right: the 21 registered portfolios. The rises, in blue and orange, sit within a basis point of zero. The lag in every pair, in green, moves the baskets more.

The lag variant, which needs no graph, again changed the books more than the edges did. It raised the weekly volatility of the random baskets by 2.5 basis points a year under HRP and 2.2 under minimum variance, with t-statistics of 4.31 and 4.06. As for the tickers, an allowance for a lead and lag did not lower the weekly volatility, which is the risk that a lead and lag adds to.

## Discussion

The results answer the question that the earlier paper left open. A persistent edge between two tickers predicts a small rise in their later weekly correlation, but the same edges, mapped onto the strategies that trade those tickers, predict no rise. The fitted rise for strategies is below zero, and the tickers' rise, applied to strategies, changes their books by less than a basis point a year. The gain does not merely shrink at the level of the strategies. It disappears.

Three causes could explain the loss, and the results bear on each. The first is dilution by exposure. A strategy that holds a ticker part of the time, or long and short, shares only part of the ticker's movements, and the small lead-lag gap of linked strategies, 0.002 against 0.017 for tickers, fits this view. The second is dilution by the mapping. A strategy that trades many tickers is linked to almost every other strategy, so the linked group is broad. The narrow group answers part of this, since its strategies trade one or two tickers, yet its gap is also negative, at $-0.025$. The third is the quality of the edges. The PCMCI edges, which condition on other series, give a positive gap of 0.029 at the level of the strategies, whereas the much larger set of Granger edges does not. The earlier paper also found PCMCI's edges between tickers the strongest of its groups.

The positive results for common tickers and PCMCI edges do not change the recommendation. A common ticker is already visible to any weighting, because it raises the two strategies' correlation in the trailing window that the weighting reads. The PCMCI result is stronger, but the edges that the project would use are those that pass the rule of #967, which counts both methods, and a weighting that raised every linked pair would apply the Granger majority too. A rule that used only PCMCI edges would need its own test, with a rise fitted on PCMCI pairs alone.

The comparison with the lag variant points the same way as for tickers. An allowance for one day of lead and lag in every pair, with no graph, moved the books more than any rise did, and did not lower their weekly risk. This is in the spirit of DeMiguel et al. (2009), who find that the gain from optimising weights is usually smaller than the loss from estimating its inputs. Jagannathan and Ma (2003) show that a long-only constraint already shrinks the covariance that a minimum-variance portfolio reads, which leaves little room for a small change to its inputs.

## Limitations

- The strategies' returns come from their recorded backtests, net of the project's costs and rounded to seven decimal places. The strategies' rules were chosen after 2020, with knowledge of the period of the test, so their returns after the builds are not out of sample in the way the edges are.
- The mapping from tickers to strategies is our own, and generous. A mapping that weighted each link by the exposure of each strategy to each ticker could find a positive effect that this one hides.
- A record that trades by the hour gives its daily return on the dates of its time stamps in UTC, which can differ by a day from a daily record's close. Such an offset raises the weekly correlation of a pair more than its daily one, for linked and unlinked pairs alike.
- The pairs share strategies, and the strategies share tickers, so the pairs are not independent. The permutation test does not allow for this, and its p-values are likely too small. The sign and the size of the gap, not its significance, carry the argument.
- The three builds are one month apart and read nearly the same data, as in the earlier paper. The rule of #967, applied to builds that span more time, could select a different set of edges.
- The graph adjusts its p-values by the procedure of Benjamini and Hochberg (1995), which is proved for independent tests. The graph's tests share series, lags and dates, so its edges may hold more false links than the stated rate.
- The strategies span several asset classes, and Ledoit and Wolf (2004) warn that their constant-correlation target does not suit assets from different classes. The shrunk minimum-variance base is the project's own, and it applies that target anyway.
- Only 3 of the 21 registered portfolios hold a linked pair, so the test on the registry has little power. The random baskets carry the test of the weightings.

## Conclusion

The persistent edges of the dependency graph do not carry over from tickers to strategies. From 2020 to December 2026, two strategies whose tickers share such an edge had a weekly correlation 0.010 lower than unlinked strategies with the same earlier correlation, and the rise that a weighting would fit is zero. Raising the correlation of linked strategies by the tickers' rise changed the risk of random baskets and of the registry's portfolios by less than a basis point a year. The rule of #967 should therefore not change how the project weights its portfolios. Only PCMCI's edges kept a positive effect between strategies, and a weighting that used them alone would need a test of its own. A later paper gives that test, and finds that such a weighting changes the volatility of a book by less than a basis point a year ([Does a Weighting of Strategies Gain From the Graph's PCMCI Edges Alone?](../pcmci-edges-strategy-weighting/README.md)).

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Jagannathan, R., & Ma, T. (2003). *Risk reduction in large portfolios: Why imposing the wrong constraints helps*. The Journal of Finance, 58(4), 1651–1683. [doi.org/10.1111/1540-6261.00580](https://doi.org/10.1111/1540-6261.00580).
- Ledoit, O., & Wolf, M. (2004). *Honey, I shrunk the sample covariance matrix*. Journal of Portfolio Management, 30(4), 110–119. [doi.org/10.3905/jpm.2004.110](https://doi.org/10.3905/jpm.2004.110).
- Lo, A. W., & MacKinlay, A. C. (1990). *When are contrarian profits due to stock market overreaction?* Review of Financial Studies, 3(2), 175–205. [doi.org/10.1093/rfs/3.2.175](https://doi.org/10.1093/rfs/3.2.175).
- López de Prado, M. (2016). *Building diversified portfolios that outperform out-of-sample*. Journal of Portfolio Management, 42(4), 59–69. [doi.org/10.3905/jpm.2016.42.4.059](https://doi.org/10.3905/jpm.2016.42.4.059).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Runge, J., Nowack, P., Kretschmer, M., Flaxman, S., & Sejdinovic, D. (2019). *Detecting and quantifying causal associations in large nonlinear time series datasets*. Science Advances, 5(11), eaau4996. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996).

## Appendices

### Appendix A: Reproduce

The series are private to the project's data volume, and only counts, rates and fitted values are in `results.jsonl`. With the volume's `observations/yahoo-finance` and `observations/fred` folders copied into a staging store `STAGE`, outside the repository, the three builds run oldest first, because the store refuses a build older than its latest:

```bash
for d in 2019-11-01 2019-12-01 2020-01-01; do
  uv run open-familyoffice graph --store "$STAGE" --as-of "${d}T00:00:00+00:00"
done
```

Each build took 22 to 32 minutes on a shared machine. The study reads the builds from the store and the strategies' returns from their committed records in `backtests/`, and writes the results:

```bash
uv run python scripts/edge_strategy_study.py --store "$STAGE"
uv run python scripts/paper_figures.py
```

The permutation tests and the baskets use seed 2599. The study took about 20 minutes, most of it in the baskets. `scripts/edge_strategy_model.py` holds its new pure functions, and `tests/test_edge_strategy.py` tests them. The tests of a link and the weightings are those of the earlier paper, in `scripts/edge_diversity_model.py`. The code of the builds is the project's at the commit of this paper. The study read the strategies' records as committed at `4b46b42d`, and later commits add and change records, so a rerun with later code or records may give other numbers.

### Appendix B: The gap by decile

**Table 3.** The mean weekly correlation of two strategies from 2020 to December 2026, by decile of their weekly correlation from 2017 to 2019, for linked and unlinked pairs.

| Decile | Linked | Unlinked | Difference |
|---|---|---|---|
| 1 | -0.099 | -0.035 | -0.064 |
| 2 | -0.030 | 0.017 | -0.047 |
| 3 | 0.001 | 0.039 | -0.038 |
| 4 | 0.008 | 0.040 | -0.033 |
| 5 | 0.024 | 0.042 | -0.019 |
| 6 | 0.034 | 0.057 | -0.023 |
| 7 | 0.067 | 0.059 | +0.008 |
| 8 | 0.111 | 0.073 | +0.038 |
| 9 | 0.175 | 0.167 | +0.008 |
| 10 | 0.404 | 0.359 | +0.045 |

### Appendix C: The registered portfolios

**Table 4.** The 21 registered portfolios that hold two or more strategies of the study. Strategies counts those in the study, of those held. The base is shrunk minimum variance on those strategies, whatever the portfolio's own weighting. The changes are in the weekly volatility a year, in basis points, from January 2023 to December 2026.

| Portfolio | Own weighting | Strategies | Linked pairs | Base volatility | Ticker rise, minimum variance | Ticker rise, HRP | Lag, minimum variance |
|---|---|---|---|---|---|---|---|
| `bonds-daily-four-founders-equal` | equal | 3 of 4 | 0 | 2.73% | 0.00 | 0.00 | -3.48 |
| `bonds-weekly-six-rules-invvol` | inverse volatility | 5 of 6 | 0 | 1.71% | 0.00 | 0.00 | +2.57 |
| `commodities-daily-trend-vix-equal` | equal | 2 of 2 | 0 | 8.43% | 0.00 | 0.00 | +18.51 |
| `commodities-daily-trend-vix-hold15-equal` | equal | 2 of 2 | 0 | 11.18% | 0.00 | 0.00 | +1.17 |
| `commodities-daily-tsmom-vix-equal` | equal | 2 of 2 | 0 | 8.47% | 0.00 | 0.00 | +18.25 |
| `commodities-hourly-minvar` | shrunk min variance | 3 of 3 | 0 | 6.52% | 0.00 | 0.00 | -11.16 |
| `commodities-hourly-pair-overnight-equal` | equal | 2 of 2 | 0 | 5.23% | 0.00 | 0.00 | +6.61 |
| `commodities-monthly-momentum-breakeven-equal` | equal | 2 of 2 | 0 | 11.08% | 0.00 | 0.00 | +1.16 |
| `equities-daily-four-rules-hrp` | hrp | 3 of 4 | 0 | 6.12% | 0.00 | 0.00 | +0.89 |
| `equities-hourly-clock-hrp` | hrp | 2 of 3 | 0 | 6.78% | 0.00 | 0.00 | -4.24 |
| `equities-hourly-three-rules-equal` | equal | 2 of 3 | 0 | 6.78% | 0.00 | 0.00 | -4.24 |
| `fx-carry-value-momentum` | shrunk min variance | 3 of 3 | 3 | 1.71% | +0.11 | -0.87 | -1.41 |
| `fx-daily-cross-asset-invvol` | inverse volatility | 2 of 4 | 0 | 7.18% | 0.00 | 0.00 | +0.70 |
| `fx-daily-risk-regime-invvol` | inverse volatility | 3 of 3 | 2 | 3.77% | +1.34 | -0.09 | +1.07 |
| `fx-monthly-five-rules-invvol` | inverse volatility | 5 of 5 | 9 | 0.87% | -0.15 | +0.04 | -1.34 |
| `gold-shock-fomc-hourly-hrp` | hrp | 3 of 3 | 0 | 1.54% | 0.00 | 0.00 | -1.09 |
| `hierarchical-risk-parity` | hrp | 4 of 6 | 0 | 6.92% | 0.00 | 0.00 | +5.89 |
| `hrp-long-trend-four-sleeves` | hrp | 3 of 4 | 0 | 2.70% | 0.00 | 0.00 | +0.18 |
| `inverse-volatility` | inverse volatility | 4 of 6 | 0 | 6.92% | 0.00 | 0.00 | +5.89 |
| `inverse-volatility-four-assets` | inverse volatility | 3 of 4 | 0 | 2.68% | 0.00 | 0.00 | +1.09 |
| `shrunk-min-variance` | shrunk min variance | 4 of 6 | 0 | 6.92% | 0.00 | 0.00 | +5.89 |
