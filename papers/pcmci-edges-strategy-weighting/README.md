# Does a Weighting of Strategies Gain From the Graph's PCMCI Edges Alone?

An earlier paper of this project found one kind of predictive link between tickers that carried over to the strategies that trade them. Two strategies whose tickers share a persistent edge from PCMCI, the stricter of the project's two methods of causal discovery, moved together more than their earlier correlation implies. We test whether a portfolio weighting can use this. On 246 strategies, the PCMCI-linked pairs had a weekly correlation from 2020 to December 2026 that was 0.032 higher than unlinked pairs with the same correlation from 2017 to 2019. The effect held at 0.029 from 2023 on, after the window that fits it. We fitted three rises from 2020 to 2022: 0.013 on the gap between weekly and daily correlation, 0.037 on the weekly correlation, and 0.013 on a link weighted by the share of the two strategies' tickers that it joins. We raised the correlation of each linked pair by each rise, under shrunk minimum variance and hierarchical risk parity, and rebalanced monthly from 2023. No variant lowered the weekly volatility of 1,000 random baskets of five strategies, and the largest mean change over all baskets was a rise of 0.30 basis points a year. On the registry's 22 portfolios, the mean change was under 0.1 basis points. A correct forecast of correlation therefore gives the weighting nothing that it can use, and we close the question for the PCMCI edges as well.

**Status:** Preprint. Work left: #967 (the rule that an edge is usable only when it was usable in each of the last three builds).

## Introduction

A weighting of trading strategies reads their correlations from a trailing window of their returns. A list of predictive links between the assets that the strategies trade could improve that input, but only if the links say which pairs of strategies will move together more than their own past implies. The project tested this idea twice. The first test was on tickers, and used the links of the project's dependency graph that persisted through three monthly builds made before 2020. Such a link predicted a weekly correlation 0.011 higher from 2020 on ([Do Predictive Links Between Holdings Make a Portfolio Less Diverse Than Its Correlations Say?](../graph-edges-portfolio-diversity/README.md)). The second test mapped the same links onto strategies through the tickers that each one trades ([Do Predictive Links Between Tickers Carry Over to the Strategies That Trade Them?](../graph-edges-strategy-returns/README.md)). There, the links as a whole predicted a lower correlation, not a higher one.

One subset of the links did carry over. Pairs of strategies whose tickers shared a persistent link from PCMCI had a later weekly correlation 0.029 higher than unlinked pairs with the same earlier correlation. PCMCI is the graph's stricter method: it tests each link conditioned on the likely causes of both of its series (Runge et al., 2019). The second paper ended by noting that a weighting which used the PCMCI links alone would need a test of its own. The rise that it fitted and applied mixed them with a larger set of links from Granger regressions.

This paper gives that test. Its contributions are:

- A repeat of the test of a PCMCI link on a larger set of strategies, in both halves of the period after the builds, so that the rise is fitted on the first half and tested on the second.
- Three rises fitted on the PCMCI links alone. One is on the gap between weekly and daily correlation, as the earlier papers fitted it. One is on the weekly correlation itself. One is on a link weighted by the share of the two strategies' tickers that the edges join.
- A test of each rise in shrunk minimum variance and hierarchical risk parity, on 1,000 random baskets of strategies and on the registry's portfolios, from 2023 to 2026.

The work bears on question 1 of the project's [research questions](../../docs/research-questions.md), which asks how to evaluate strategies and portfolios, and on question 8, which asks which series help to predict which.

## Related work

Three lines of work bear on this paper: the estimation of covariance for portfolios, the lead and lag between asset returns, and causal discovery in time series.

The first line holds that the error in estimated inputs, more than the model, limits an optimised portfolio. DeMiguel et al. (2009) find that an equal-weighted portfolio usually matches optimised ones out of sample, because the gain from optimal diversification is smaller than the loss from estimating its inputs. Ledoit and Wolf (2004) shrink the sample covariance toward a target in which every pair has the same correlation, with an intensity estimated from the data. Jagannathan and Ma (2003) show that a long-only constraint on a minimum-variance portfolio acts like a shrinkage of the covariance itself. López de Prado (2016) proposes hierarchical risk parity (HRP), which orders the assets by a clustering of their correlations and splits the weight down the ordered list, without inverting the covariance. This paper changes the input of two of these methods by a small and well-measured amount, and asks whether the change survives into the weights.

The second line documents the lead and lag itself. Lo and MacKinlay (1990) find that a weekly contrarian strategy on US stocks earns about half of its profit from cross-effects, in which one stock's return predicts another's. Newey and West (1987) give an estimator of a long-run covariance that adds the cross-covariances at short lags, with weights that keep the matrix positive semi-definite. As in the earlier papers, we use it with one lag as a control that allows for a lead and lag of a day in every pair, without a graph.

The third line is the method that selects the links. Runge et al. (2019) propose PCMCI, which first finds a set of likely parents for each series and then tests each candidate link conditioned on the parents of both of its series. They show that this design keeps false links near the chosen rate and keeps the power that a test conditioned on every series loses when many series are autocorrelated. The graph adjusts each method's p-values for the whole build with the procedure of Benjamini and Hochberg (1995). The step from links between tickers to links between strategies is not in this literature. It is the earlier paper's step, and we keep it here.

## Method

**The graph and its edges.** The graph's members are the series in the project's registry that it can read: daily prices from Yahoo Finance and economic series from FRED. An *edge* is a source, a target, a lag and a method, either Granger or PCMCI. An edge's q-value is its p-value adjusted for the build by the procedure of Benjamini and Hochberg (1995). A build calls an edge *usable* when its q-value is at most 0.10, and its sign holds in three periods of its fit and in a held-out final fifth of its data. We ran the project's monthly build as of 1 November 2019, 1 December 2019 and 1 January 2020, with its current code, into a store that holds a copy of the project's observations. A build as of a time reads a value only if it was published by that time. An edge is *persistent* when it is usable in all three builds, with the same source, target and method. Two tickers are *PCMCI-linked* when a persistent PCMCI edge runs between them in either direction.

**The strategies and their returns.** A strategy is in the study when every ticker that it trades is one of the graph's tradable tickers, and its recorded backtest runs from before 1 January 2017 to at least 4 December 2026. A strategy's returns are the net returns of its record, after the project's costs. We sum each strategy's log returns by weekday, count a weekend's returns on the following Monday, and treat a weekday inside a record's span with no return as a day with no trade. A *weekly* return is the sum of the daily log returns in an ISO week. These rules are the earlier paper's.

**Links between strategies.** Let $T_a$ be the set of tickers that strategy $a$ trades, and $E$ the set of PCMCI-linked pairs of tickers. Strategies $a$ and $b$ are *linked* when

$$
\exists\, s \in T_a,\ t \in T_b,\ s \neq t : \{s, t\} \in E .
$$

A link of this kind treats a strategy that trades 100 stocks, one of which has an edge, the same as a strategy that trades only that stock. The records keep each strategy's net return but not its position in each ticker, so the true exposure cannot be read. Most of the strategies declare equal weights across their tickers, so we give each ticker of strategy $a$ the share $1/|T_a|$. The *exposure* of a pair is then

$$
w_{ab} = \sum_{s \in T_a} \sum_{t \in T_b} \frac{\mathbb{1}[s \neq t,\ \{s, t\} \in E]}{|T_a|\,|T_b|} ,
$$

which is 1 for two strategies that each trade one ticker joined by an edge, and small for two broad strategies joined by one edge.

**The test of a link.** For each pair of strategies we compute the Pearson correlation of their weekly returns from 2017 to 2019, $\rho^{w}_{\text{pre}}$, and of their daily and weekly returns after the builds. The *lead-lag gap* of a pair is $g = \rho^{w} - \rho^{d}$, which a lead and lag of a day between the two raises and a shared reaction on the same day does not. We sort the pairs into ten deciles of $\rho^{w}_{\text{pre}}$, take the mean outcome of linked pairs less that of unlinked pairs in each decile, and average these differences with weights equal to the linked pairs in each decile. We call this average the *gap* of the links. Its null shuffles the links within each decile 2,000 times, with seed 2599. The one-sided p-value is the share of shuffles whose gap is at least the observed one, with the observed gap counted as one shuffle. As in the earlier paper, three kinds of pair are left out of both groups. They are pairs that trade a common ticker, pairs linked in one or two builds but not all three, and pairs linked by persistent Granger edges alone.

**The rises.** We fit three rises on the same pairs from 2020 to 2022, by ordinary least squares, and floor each at zero:

- $\delta_g$, the coefficient on a link in a fit of $g$ on the link, as the earlier papers fitted it.
- $\delta_\ell$, the coefficient on a link in a fit of $\rho^{w}$ on $\rho^{w}_{\text{pre}}$ and the link. This is the rise that the test of a link measures.
- $\delta_e$, the same fit as $\delta_\ell$ with $w_{ab}$ in place of the link.

**The weightings.** We compare two bases: HRP on the sample covariance of the last 252 days, and the long-only minimum-variance portfolio of the covariance shrunk toward a constant correlation (Ledoit & Wolf, 2004). Both are the project's own implementations. Each base has four variants, and each variant changes only its own base's covariance:

- *Lead-lag rise.* Each linked pair's correlation $\rho_{ab}$ becomes $\min(\rho_{ab} + \delta_g, 0.99)$, and the matrix moves to the nearest positive semi-definite matrix.
- *Weekly rise.* The same with $\delta_\ell$.
- *Exposure rise.* Each pair's correlation becomes $\min(\rho_{ab} + \delta_e w_{ab}, 0.99)$, then the same move.
- *Lag.* The covariance gains the lag term of the Newey–West estimator with one lag, $\tfrac{1}{2}(\Gamma_1 + \Gamma_1^{\top})$, where $\Gamma_1$ holds the covariances between each strategy's return and every other strategy's return a day earlier (Newey & West, 1987). It needs no graph.

**The books.** Each book is rebalanced on the first weekday of each month from January 2023, 48 times, with weights from the 252 weekdays before, and holds the weights to the next rebalance. Costs are not charged again, because each comparison is between two weightings of the same strategies on the same dates. We measure each book's volatility of weekly log returns, annualised by $\sqrt{52}$, its return a year, its maximum drawdown and its turnover, the mean sum of absolute changes in weight at a rebalance. The *random baskets* are the earlier paper's: 1,000 sets of five strategies, drawn with seed 2599. The *registered portfolios* are the portfolios of the project's registry that hold two or more strategies of the study, each weighted on those strategies alone, whatever weighting the portfolio itself uses. For each variant we report the mean paired difference from its base, with its t-statistic.

The paper's first figure is animated. It steps from the half after the builds that fits the rises to the half that tests them, so that a reader can see whether the effect holds out of the fit.

## Do PCMCI-linked strategies still move together more?

Of the three builds' persistent edges, 2,668 in all, 92 are PCMCI edges, and they link 85 pairs of tickers. The count of persistent edges is the earlier paper's, so the new builds select the same edges. Mapped onto the strategies, the PCMCI links join 3,415 of the 30,135 pairs of the 246 strategies. Of these, 953 also trade a common ticker and are left out, as are the pairs linked by Granger edges alone and those linked in some builds only. That leaves 12,938 pairs in the test, of which 2,462 are linked.

The PCMCI-linked pairs moved together more than their earlier correlation implies (Table 1). Their mean weekly correlation from 2020 to December 2026 was 0.157, against 0.061 for unlinked pairs. Much of this difference was there before the builds, at 0.131 against 0.034, but within deciles of that earlier correlation the gap is still 0.032, with $p = 0.0005$, the smallest value that the test can give. The least-squares fit, which holds the earlier correlation as a line, gives 0.041 with a standard error of 0.003. The earlier paper, on 225 strategies, found 0.029 and 0.040. The study has more strategies now because more of the project's recorded backtests reach December 2026.

**Table 1.** The gap of the PCMCI links between strategies, by outcome. The gap is the mean outcome of linked pairs less that of unlinked pairs within deciles of the weekly correlation from 2017 to 2019, weighted by the linked pairs in each decile. The null is the 95th percentile of the gap over 2,000 shuffles of the links within deciles, and p is the share of shuffles at or above the gap. The fit is the coefficient on a link in a least-squares fit that also holds the earlier weekly correlation, with its standard error. Each row has 12,938 pairs, of which 2,462 are linked.

| Outcome | Gap | Null, 95th percentile | p | Fit (s.e.) |
|---|---|---|---|---|
| Weekly correlation, 2020 to 2026 | 0.032 | 0.007 | 0.0005 | 0.041 (0.003) |
| Weekly correlation, 2020 to 2022 | 0.032 | 0.009 | 0.0005 | 0.037 (0.004) |
| Weekly correlation, 2023 to 2026 | 0.029 | 0.008 | 0.0005 | 0.042 (0.004) |
| Lead-lag gap $g$, 2020 to 2026 | 0.014 | 0.003 | 0.0005 | 0.008 (0.002) |

The effect holds out of the window that fits the rises (Figure 1). The gap is 0.032 from 2020 to 2022 and 0.029 from 2023 to December 2026, and the fit is larger in the second half than in the first. A rise fitted on the first half is therefore a rise that the second half confirms. The deciles show where the effect lies. In the three highest deciles the linked pairs sit well above the unlinked pairs, and in the two lowest they sit below them. As in the earlier paper, a link marks pairs whose correlation stays far from the middle, but here the pairs at the top outweigh those at the bottom.

![Figure 1. The mean weekly correlation of two strategies after the builds, by decile of their weekly correlation from 2017 to 2019, for pairs linked by a PCMCI edge and for the other pairs. The figure steps from 2020 to 2022 to 2023 to 2026.](media/deciles.svg)

**Figure 1.** The mean weekly correlation of two strategies after the builds, by decile of their weekly correlation from 2017 to 2019, for pairs linked by a persistent PCMCI edge (blue) and for the other pairs (grey). The figure alternates between the half that fits the rises and the half that tests them. In both halves, the linked pairs sit above the unlinked pairs in the high deciles and below them in the lowest.

The lead-lag gap also rises with a link, by 0.014 within deciles, which suggests that part of the effect is a lead and lag of a day between the strategies. Most of it is not. The weekly correlation rises by about three times as much as the gap between weekly and daily correlation, so most of the extra co-movement occurs on the same day.

## How large a rise would a weighting apply?

All three rises are positive, but they differ in size and in precision (Figure 2). The lead-lag rise $\delta_g$ is 0.013, with a standard error of 0.002. The weekly rise $\delta_\ell$ is 0.037, with a standard error of 0.004. This is the rise that the test of a link measures, and it is the largest change to a correlation that the PCMCI links can justify. The exposure rise $\delta_e$ is 0.013 for a pair whose exposure is 1, with a standard error of 0.014, so the fit cannot tell it from zero.

![Figure 2. The three fitted rises from 2020 to 2022, with two standard errors.](media/rises.svg)

**Figure 2.** Each fitted rise in correlation, with whiskers of two standard errors, before the floor at zero. Blue: the lead-lag gap on a link. Orange: the weekly correlation on a link, holding the earlier weekly correlation. Green: the weekly correlation on the exposure weight, holding the earlier weekly correlation.

The exposure rise is the most informative of the three, because it fails. If an edge between two tickers carried its co-movement through to the strategies, then a pair of strategies whose exposure is mostly on the linked tickers should gain more than a pair of broad strategies joined by one edge. The fit gives no sign of this. Among the linked pairs in the fit, the median exposure is 0.067 and the mean is 0.140, so most links join a small part of each strategy's book. The effect of a link does not grow with that part. This suggests that a PCMCI link marks a kind of pair, such as two strategies in the same market whose tickers share causes, rather than a channel through which one ticker drives another.

## Does a weighting of strategies gain from the PCMCI edges?

No variant lowered the weekly volatility of the random baskets (Figure 3). Of the 1,000 baskets, 543 hold a linked pair, with 1,099 linked pairs among them. Under shrunk minimum variance, the weekly rise raised the weekly volatility by 0.30 basis points a year, with a t-statistic of 5.60, and lowered the return a year by 1.2 basis points. In the baskets that hold a linked pair, the same rise raised the weekly volatility by 0.55 basis points. The lead-lag rise raised it by 0.10 basis points, and the exposure rise by 0.02. Under HRP, each rise changed the weekly volatility by less than 0.1 basis points, with no t-statistic above 1.3, and the weekly rise lowered the return a year by 1.1 basis points. The mean weekly volatility of a basket was 3.28% a year under minimum variance and 3.35% under HRP (Table 2), so none of these changes would matter to an investor.

**Table 2.** The mean measures of 1,000 random baskets of five strategies, rebalanced monthly from January 2023 to December 2026, for each weighting. Volatility and the return are a year. Turnover is the mean sum of the absolute changes in weight at a rebalance. No further costs are charged.

| Weighting | Weekly volatility | Return a year | Maximum drawdown | Turnover |
|---|---|---|---|---|
| HRP | 3.347% | -0.821% | 13.080% | 0.109 |
| HRP, lead-lag rise | 3.347% | -0.826% | 13.085% | 0.109 |
| HRP, weekly rise | 3.347% | -0.832% | 13.088% | 0.109 |
| HRP, exposure rise | 3.348% | -0.821% | 13.080% | 0.109 |
| HRP, lag | 3.369% | -0.781% | 12.960% | 0.111 |
| Shrunk minimum variance | 3.276% | -0.436% | 12.308% | 0.107 |
| Shrunk minimum variance, lead-lag rise | 3.277% | -0.440% | 12.310% | 0.107 |
| Shrunk minimum variance, weekly rise | 3.279% | -0.448% | 12.315% | 0.107 |
| Shrunk minimum variance, exposure rise | 3.276% | -0.437% | 12.309% | 0.107 |
| Shrunk minimum variance, lag | 3.299% | -0.402% | 12.239% | 0.109 |

The registry's portfolios gave the same answer, with little power. Of the 22 portfolios that hold two or more strategies of the study, only 3 hold a PCMCI-linked pair, all of them portfolios of currency strategies (Appendix B). In the other 19, no rise can change the weights. Over all 22, the weekly rise changed the weekly volatility by 0.02 basis points a year under minimum variance and by $-0.08$ under HRP, with t-statistics of 0.96 and $-1.09$. The largest single change was $-1.51$ basis points, under HRP, for the portfolio of currency carry, value and momentum. The same rise raised that portfolio's volatility under minimum variance, by 0.30 basis points, so the change does not point to a gain that a weighting could rely on.

![Figure 3. The mean paired difference in weekly volatility a year, in basis points, for each variant of HRP and of shrunk minimum variance. It shows 1,000 random baskets, the 543 baskets with a PCMCI-linked pair, and 22 registered portfolios.](media/changes.svg)

**Figure 3.** The mean paired difference in weekly volatility a year of each variant from its base, in basis points, with whiskers of two standard errors. Left: 1,000 random baskets of five strategies. Middle: the 543 of them that hold a PCMCI-linked pair. Right: the 22 registered portfolios. The three rises, in blue, orange and green, sit within a basis point of zero. The lag in every pair, in grey, moves the books more.

The lag variant, which needs no graph, again changed the books more than any rise did. It raised the weekly volatility of the random baskets by 2.2 basis points a year under HRP and 2.4 under minimum variance, with t-statistics of 4.61 and 4.67. The earlier paper, on 225 strategies, found 2.5 and 2.2 basis points for the same variant.

## Discussion

The results separate two questions that the earlier paper left joined. The first is whether the PCMCI links forecast the correlation of strategies, and they do. The effect is significant in both halves after the builds, it is larger in the half that tests the rise than in the half that fits it, and it survives a fit that holds the earlier correlation. The second is whether a weighting can use the forecast, and it cannot. A rise of 0.037 in the correlation of linked pairs, which the second half confirms, changes the weekly volatility of a basket by a third of a basis point a year, and in the wrong direction.

Three features of the setting explain why a correct forecast is of no use. First, the trailing window already holds most of the information. The linked pairs had a weekly correlation of 0.131 before the builds, against 0.034 for unlinked pairs, so a weighting that reads 252 days of returns already treats them as close. The rise of 0.037 is small next to the sampling error of a correlation over 252 days, which is near $1/\sqrt{252} \approx 0.06$ for a pair with no correlation. Second, the bases damp a small change to their input. Jagannathan and Ma (2003) show that a long-only constraint acts like a shrinkage of the covariance that a minimum-variance portfolio reads, although they find that it helps less when the window is long next to the number of assets. HRP splits the weight at each step by the variance of each half (López de Prado, 2016), so a rise in one pair's correlation moves the weight only through the variance of the half that holds both strategies. Third, a raised correlation pushes minimum variance away from the linked pair, toward strategies that may be riskier in ways that the window does not show. The small rise in volatility under minimum variance, and the fall in return, fit this account. This is in the spirit of DeMiguel et al. (2009), who find that the gain from optimising weights is usually smaller than the loss from estimating its inputs.

The failure of the exposure rise bears on what the PCMCI links measure. If a link between two tickers carried its co-movement to the strategies that trade them, the effect would grow with the share of each strategy's book on those tickers. It does not, and the earlier paper found the same for strategies that trade one or two tickers, whose gap for all persistent edges was negative. The links therefore seem to pick out pairs of strategies that share a common driver, which a model of the strategies' own returns could find without the graph. Runge et al. (2019) assume causal sufficiency: PCMCI removes a link that a common driver explains only when that driver is among the series that it reads. The strategies' returns are not among those series, and a driver outside the graph can still leave a false link, so the method cannot remove a common driver at this level.

The lag variant, as in both earlier papers, moved the books more than any use of the graph, and did not lower their weekly risk either. An allowance for one day of lead and lag in every pair is the simplest rival to a graph, and it is no better.

## Limitations

- The strategies' returns come from their recorded backtests, net of the project's costs. The strategies' rules were chosen after 2020, with knowledge of the period of the test, so their returns after the builds are not out of sample in the way that the edges are.
- The exposure weight assumes that each strategy holds its tickers in equal shares at all times. Many strategies hold a ticker only part of the time, or weight by inverse volatility or a score, so the true exposure can differ from the weight. A record of each strategy's positions in each ticker would allow a better test.
- The study now has 246 strategies, not the earlier paper's 225, because more recorded backtests reach December 2026. Its counts of pairs therefore differ from that paper's, although the effect of a PCMCI link has the same sign and a similar size.
- The pairs share strategies, and the strategies share tickers, so the pairs are not independent. The permutation test does not allow for this, and its p-values are likely too small. The sign and the size of the gap, and the change in the books, carry the argument.
- Only 92 persistent edges come from PCMCI, and they join 85 pairs of tickers. A few tickers with many edges could drive the result.
- The three builds are one month apart and read nearly the same data. The rule of #967, applied to builds that span more time, could select a different set of edges.
- The graph adjusts its p-values by the procedure of Benjamini and Hochberg (1995), which is proved for independent tests. The graph's tests share series, lags and dates, so its edges may hold more false links than the stated rate.
- The strategies span several asset classes, and Ledoit and Wolf (2004) warn that their constant-correlation target does not suit assets from different classes. The shrunk minimum-variance base is the project's own, and it applies that target anyway. A base with nonlinear shrinkage (Ledoit & Wolf, 2017), which needs no common target, could read the rise differently.
- Only 3 of the 22 registered portfolios hold a PCMCI-linked pair, so the test on the registry has little power. The random baskets carry the test of the weightings.

## Conclusion

The persistent PCMCI edges of the dependency graph forecast the correlation of the strategies that trade their tickers. From 2020 to December 2026, two such strategies had a weekly correlation 0.032 higher than unlinked strategies with the same earlier correlation, and the effect held from 2023 on, after the window that fits it. A weighting cannot use this forecast. Raising the correlation of linked pairs by any of the three rises changed the weekly volatility of random baskets and of the registry's portfolios by less than a basis point a year, and never lowered it on average. Following the rule set in advance, we close the question: the PCMCI edges, like the persistent edges as a whole, should not change how the project weights its portfolios.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Jagannathan, R., & Ma, T. (2003). *Risk reduction in large portfolios: Why imposing the wrong constraints helps*. The Journal of Finance, 58(4), 1651–1683. [doi.org/10.1111/1540-6261.00580](https://doi.org/10.1111/1540-6261.00580).
- Ledoit, O., & Wolf, M. (2004). *Honey, I shrunk the sample covariance matrix*. Journal of Portfolio Management, 30(4), 110–119. [doi.org/10.3905/jpm.2004.110](https://doi.org/10.3905/jpm.2004.110).
- Ledoit, O., & Wolf, M. (2017). *Nonlinear shrinkage of the covariance matrix for portfolio selection: Markowitz meets Goldilocks*. Review of Financial Studies, 30(12), 4349–4388. [doi.org/10.1093/rfs/hhx052](https://doi.org/10.1093/rfs/hhx052).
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

Each build took 24 to 27 minutes. The study reads the builds from the store and the strategies' returns from their committed records in `backtests/`, and writes the results:

```bash
uv run python scripts/pcmci_weighting_study.py --store "$STAGE"
uv run python scripts/paper_figures.py
```

The permutation tests and the baskets use seed 2599. The study took about 20 minutes, most of it in the baskets. `scripts/pcmci_weighting_model.py` holds its new pure functions, and `tests/test_pcmci_weighting.py` tests them. The links, the test of a link and the books are the earlier papers', in `scripts/edge_strategy_study.py`, `scripts/edge_strategy_model.py` and `scripts/edge_diversity_model.py`. The study read the strategies' records as committed at `69e52cf4`, and later commits add and change records, so a rerun with later records may give other numbers.

This paper set its question, its three rises and its rule for closing the question before the study ran, in the plan on its issue (#2817). One earlier run read the builds of the first paper on tickers, which came from older code, to test the code end to end. We discarded its results.

### Appendix B: The registered portfolios

**Table 3.** The 22 registered portfolios that hold two or more strategies of the study. Strategies counts those in the study, of those held. The base volatility is that of shrunk minimum variance on those strategies, whatever the portfolio's own weighting. The changes are in the weekly volatility a year, in basis points, from January 2023 to December 2026.

| Portfolio | Own weighting | Strategies | Linked pairs | Base volatility | Weekly rise, minimum variance | Weekly rise, HRP | Exposure rise, minimum variance | Lag, minimum variance |
|---|---|---|---|---|---|---|---|---|
| `bonds-daily-four-founders-equal` | equal | 4 of 4 | 0 | 2.32% | 0.00 | 0.00 | 0.00 | -0.41 |
| `bonds-weekly-six-rules-invvol` | inverse volatility | 5 of 6 | 0 | 1.71% | 0.00 | 0.00 | 0.00 | +2.57 |
| `commodities-daily-trend-vix-equal` | equal | 2 of 2 | 0 | 8.43% | 0.00 | 0.00 | 0.00 | +18.51 |
| `commodities-daily-trend-vix-hold15-equal` | equal | 2 of 2 | 0 | 11.18% | 0.00 | 0.00 | 0.00 | +1.17 |
| `commodities-daily-tsmom-vix-equal` | equal | 2 of 2 | 0 | 8.47% | 0.00 | 0.00 | 0.00 | +18.25 |
| `commodities-hourly-minvar` | shrunk min variance | 3 of 3 | 0 | 6.52% | 0.00 | 0.00 | 0.00 | -11.16 |
| `commodities-hourly-pair-overnight-equal` | equal | 2 of 2 | 0 | 5.23% | 0.00 | 0.00 | 0.00 | +6.61 |
| `commodities-monthly-momentum-breakeven-equal` | equal | 2 of 2 | 0 | 11.08% | 0.00 | 0.00 | 0.00 | +1.16 |
| `equities-daily-four-rules-hrp` | hrp | 3 of 4 | 0 | 6.12% | 0.00 | 0.00 | 0.00 | +0.89 |
| `equities-hourly-clock-hrp` | hrp | 3 of 3 | 0 | 4.67% | 0.00 | 0.00 | 0.00 | +57.52 |
| `equities-hourly-three-rules-equal` | equal | 3 of 3 | 0 | 4.67% | 0.00 | 0.00 | 0.00 | +57.52 |
| `futures-weekly-three-families-minvar` | shrunk min variance | 3 of 3 | 0 | 7.11% | 0.00 | 0.00 | 0.00 | -32.05 |
| `fx-carry-value-momentum` | shrunk min variance | 3 of 3 | 3 | 1.71% | +0.30 | -1.51 | +0.01 | -1.41 |
| `fx-daily-cross-asset-invvol` | inverse volatility | 2 of 4 | 0 | 7.18% | 0.00 | 0.00 | 0.00 | +0.70 |
| `fx-daily-risk-regime-invvol` | inverse volatility | 3 of 3 | 1 | 3.77% | +0.31 | -0.21 | +0.05 | +1.07 |
| `fx-monthly-five-rules-invvol` | inverse volatility | 5 of 5 | 9 | 0.87% | -0.17 | +0.07 | +0.13 | -1.34 |
| `gold-shock-fomc-hourly-hrp` | hrp | 3 of 3 | 0 | 1.54% | 0.00 | 0.00 | 0.00 | -1.09 |
| `hierarchical-risk-parity` | hrp | 4 of 6 | 0 | 6.92% | 0.00 | 0.00 | 0.00 | +5.89 |
| `hrp-long-trend-four-sleeves` | hrp | 3 of 4 | 0 | 2.70% | 0.00 | 0.00 | 0.00 | +0.18 |
| `inverse-volatility` | inverse volatility | 4 of 6 | 0 | 6.92% | 0.00 | 0.00 | 0.00 | +5.89 |
| `inverse-volatility-four-assets` | inverse volatility | 3 of 4 | 0 | 2.68% | 0.00 | 0.00 | 0.00 | +1.09 |
| `shrunk-min-variance` | shrunk min variance | 4 of 6 | 0 | 6.92% | 0.00 | 0.00 | 0.00 | +5.89 |
