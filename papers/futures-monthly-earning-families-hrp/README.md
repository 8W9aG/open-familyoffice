# Four Futures Sleeves Under Hierarchical Risk Parity: A Book That Is Mostly Its Best Sleeve

Hierarchical risk parity (HRP) weights a portfolio by its holdings' variances and correlations, with no estimate of their returns. That is a weakness when a quiet holding earns little, and a strength when the quietest holding also earns the most. We study a portfolio that holds four monthly futures rules under HRP. One is a long-only trend rule in eight futures. Two hold the S&P 500 future or platinum while platinum is cheap against gold. The fourth is a volatility-managed book of softs and metals. Each rule beat bills alone. From January 2006, when all four trade, the portfolio earned 5.7% a year with a Sharpe ratio over bills of 0.54 and a largest fall of 13.8%. The trend rule alone had a Sharpe ratio of 0.60 and a largest fall of 15.8% on the same dates. So the mix does not add value over its best sleeve, which was the claim that its thesis stated before the test. The gap is small and not significant (p = 0.67), because HRP gave the trend rule about three quarters of the capital, and the two series correlate at 0.91. The volatility-managed sleeve carries 15% of the risk and earns 7% of the return. The portfolio's verdict of *paper trade* holds at every count of trials that we tried, with a deflated Sharpe ratio of at least 0.95. But its members were chosen by their full-sample records, and the trend rule failed the same test in its own family of 28 trials. A paper trade at the portfolio's Sharpe ratio needs about 21 years.

**Status:** Preprint. Work left: #1554 (the portfolio's family in its DSR).

## Note of 20 December 2026

From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the portfolio's monthly Sharpe ratio over the bills, after costs and tax, trails its benchmark's by 0.002, with a one-sided p-value of 0.51 over 351 months. So its verdict is now *candidate*. Its other checks still pass. The rerun reads futures prices that the provider has revised since the record, so its series differ a little from those in the text. The text below gives the record of the earlier protocol.

## Introduction

A portfolio of strategies is a bet that several sources of return, each with its own risk, combine into a steadier whole (Markowitz, 1952). The gain needs two conditions: the sources must not move together, and each must earn its share of the risk. A weighting rule decides how far the second condition holds. Rules that use no estimate of the mean, such as inverse volatility and HRP, avoid the large errors that estimated means bring (Chopra & Ziemba, 1993). But they then give the most capital to the quietest source, whatever it earns.

López de Prado (2016) proposed HRP as a way to use the correlations without inverting the covariance matrix. His evidence is a simulation of Gaussian returns, scored on out-of-sample variance. His claim of a gain in the Sharpe ratio follows from the variance alone, with no test of return. The project's first HRP portfolio, `hierarchical-risk-parity`, showed the cost of that design on real strategies: HRP moved capital into a quiet bond sleeve that lost to bills. Its Sharpe ratio was below that of equal weights on the same sleeves. So earlier work leaves open what HRP gives when every sleeve earns, and whether it then beats the best sleeve.

This paper studies the revision that the first trial's write-up proposed, `futures-monthly-earning-families-hrp` ([portfolio page](https://open-familyoffice.com/portfolios/futures-monthly-earning-families-hrp.html)). The project's evaluator gave it the verdict *paper trade*, so by the project's rule it gets a paper. The paper bears on the project's thirteenth research question, what the units with the verdict "paper trade" found, and on the first, how to evaluate strategies and portfolios ([`docs/research-questions.md`](../../docs/research-questions.md), RQ13 and RQ1). Its contributions are these:

- A rebuild of the recorded backtest from its stored series, which matches the record's summary and its deflated Sharpe ratio exactly.
- The answer to the question of the issue: the book against each sleeve on the dates when all four trade, with a test of the difference of the Sharpe ratios.
- The cause: HRP's monthly weights, rebuilt from the sleeves' returns, each sleeve's share of the risk and of the return, and the Sharpe ratio of fixed mixes against the best sleeve's weight.
- The deflated Sharpe ratio over three wider counts of trials, and the related portfolios on the same dates.
- The failures that could end the edge, and the length of a paper trade.

## Related work

López de Prado (2016) builds HRP in three stages ([review](../../docs/literature/hierarchical-risk-parity.md)). It clusters the holdings on a distance from their correlations, orders the covariance matrix so that similar holdings sit together, and splits the capital down the tree in inverse proportion to each half's variance. In his simulation of ten series, HRP's out-of-sample variance was 0.0671, against 0.0928 for inverse-variance weights and 0.1157 for the critical line algorithm. The test scores variance alone. A rule that minimises variance can lower the Sharpe ratio when the low-variance holdings earn less, and the simulation has no such case. This paper studies a real book where the lowest-variance sleeve also has the highest Sharpe ratio, which is the case most favourable to HRP.

DeMiguel et al. (2009) found that equal weights, the 1/N rule, often beat optimised weights out of sample, because the optimiser's inputs carry estimation error ([review](../../docs/literature/optimal-versus-naive-diversification.md)). Kritzman et al. (2010) reply that the result holds against optimisers that estimate means from short samples, and that minimum-variance rules, which need no means, beat 1/N ([review](../../docs/literature/fallacy-of-1-over-n.md)). Chopra and Ziemba (1993) give the reason: at a moderate risk tolerance, errors in the means cost about ten times as much as errors in the variances, and the ratio is smaller for a cautious investor ([review](../../docs/literature/chopra-ziemba-errors.md)). Here 1/N is the worst of the rules tried, and HRP is the best rule that uses no mean. The ordering fits the reply of Kritzman et al., because the sleeves differ much more in volatility than in Sharpe ratio. Maillard et al. (2010) show that, with more than two holdings, inverse volatility gives equal shares of risk when the correlations are equal ([review](../../docs/literature/equal-risk-contribution.md)). The correlations of these four sleeves range from 0.19 to 0.46, so inverse volatility does not equalise their risk.

The sleeves rest on three sources. Moskowitz et al. (2012) found that a futures contract's return over the last twelve months predicts its next month's return in 58 markets ([review](../../docs/literature/time-series-momentum.md)). Huang et al. (2020) dispute the effect: asset by asset, the past year's return rarely predicts the next month's, and a rule that holds assets with a positive past mean earns about as much ([review](../../docs/literature/time-series-momentum-is-it-there.md)). The project's trend sleeve is long-only and uses eight contracts, not 58, and its own paper finds the effect far weaker on free data ([Does Time-Series Momentum Work on Free Instruments?](../time-series-momentum/README.md)). Huang and Kilic (2019) report that the ratio of the gold price to the platinum price is a proxy for a persistent risk state, and that it predicts stock returns. The project read only their abstract, and #2216 holds the review. The two gold–platinum sleeves use the ratio as a gate, and the project's paper on the platinum sleeve finds that its lead comes from a few years ([Platinum When It Is Cheap Against Gold](../platinum-cheap-against-gold/README.md)). Moreira and Muir (2017) scale exposure by the inverse of recent variance, because variance predicts variance more than it predicts return ([review](../../docs/literature/volatility-managed-portfolios.md)). The fourth sleeve applies a related rule, a target of 15% volatility, to softs and metals. The evidence for such rules outside equities is weak. Harvey et al. (2018) find that volatility targeting raises the Sharpe ratio of risk assets, but not of commodities ([review](../../docs/literature/impact-of-volatility-targeting.md)). Cederburg et al. (2020) find that, across 103 strategies, volatility scaling helps about as often as it hurts out of sample ([review](../../docs/literature/volatility-managed-portfolios-reply.md)). Both results fit the sleeve's low Sharpe ratio in this paper.

The project's earlier paper on a mix of betting rules asked the same question of a portfolio with equal weights ([Three Favourite–Longshot Sleeves With Equal Weights](../football-flb-margin-free-equal/README.md)). It found that equal capital gave most of the risk to the weakest sleeve, so the mix fell well below its best sleeve. HRP avoids that error here, because it gives the most capital to the best sleeve. But it does not lift the book above that sleeve, and this paper shows why.

## Method

**Terms.** A *sleeve* is one strategy's share of the portfolio's capital. The *excess return* of a date is the return less the bill rate of that date. The *Sharpe ratio* is the mean excess return over its standard deviation, annualised by the dates in a year, with the AR(1) correction of Lo (2002) for autocorrelation ([review](../../docs/literature/statistics-of-sharpe-ratios.md)). The *maximum drawdown* is the largest fall of wealth from its running peak. *Turnover* is the mean absolute change in the book's weights each period. A *trial* is one rule tested in a family of related rules. *In-sample* data are the data that a choice was made on. *Data snooping* is the bias that comes from choosing among many trials on the same data. A *paper trade* runs a unit forward on new data with no money at risk.

**The sleeves.** The portfolio holds four monthly futures rules, each with the parameters of its registered spec.

- `time-series-momentum-futures-slots` holds each of eight CME futures in one eighth of the capital while its twelve-month return is above that of bills: the E-mini S&P 500 (`ES`), the E-mini Nasdaq-100 (`NQ`), the 10-year and 30-year Treasury futures (`ZN`, `ZB`), the euro (`6E`), gold (`GC`), copper (`HG`) and corn (`ZC`). We call it the *trend slots* sleeve.
- `es-gold-platinum` holds `ES` while the ratio of gold to platinum is above its mean over 756 daily bars. We call it the *ES gate*.
- `platinum-cheap-against-gold` holds platinum (`PL`) under the same gate. We call it the *PL gate*.
- `volatility-managed-softs-metals` holds softs, `PL` and micro gold (`MGC`), scaled to a volatility of 15% a year.

Each sleeve is the member with the highest recorded Sharpe ratio of a monthly futures family whose best member beats bills. The fifth such family, four seasonal commodity books, lost to bills in every member and was left out.

**The weighting.** At each month's start, the harness takes each sleeve's current book, applies it to the last 252 daily closes of its contracts, and fits HRP on those returns. A sleeve whose book holds nothing gets a weight of 0. HRP clusters the sleeves by single linkage, on the Euclidean distances between the columns of the matrix of the distance

$$
d_{ij} = \sqrt{\tfrac{1}{2}\left(1 - \rho_{ij}\right)},
$$

where $\rho_{ij}$ is the correlation of sleeves $i$ and $j$. It then splits the capital down the tree by the inverse variance of each half. The weights stay fixed until the next month, apart from drift.

**The data and costs.** The prices are Yahoo Finance's continuous front-month futures series, with FRED's three-month Treasury bill rate (`DTB3`) for cash. The data are on the project's private store and are not published with this paper. The harness charges Interactive Brokers' commissions and spreads estimated from each bar's range, pays the futures' rolls, and nets orders on a contract that two sleeves hold. It applies UK tax only to the gap between a run and its benchmark, as in the verdict's check, so every return in this paper is before that tax. The record runs from 30 October 1997 to 15 December 2026, on 7,358 dates. The benchmark is buy and hold of the sleeves' 22 contracts.

**The verdict.** The evaluator gives one of three verdicts: *rejected*, *candidate* or *paper trade*. A paper trade needs a deflated Sharpe ratio (DSR) of at least 0.95 over the unit's trials (Bailey & López de Prado, 2014) ([review](../../docs/literature/deflated-sharpe-ratio.md)). It also needs StepM to reject a zero alpha at a 10% family-wise error (Romano & Wolf, 2005) ([review](../../docs/literature/stepwise-multiple-testing.md)). And it needs a Sharpe ratio over bills above the benchmark's, a drawdown of at most 50%, and a planted look-ahead oracle that the harness catches. A portfolio has no family in the project's records yet (#1554), so its DSR counts one trial. With one trial, the project uses the probabilistic Sharpe ratio (PSR) against zero, which is the DSR's form for one trial.

**The study.** The recorded backtest stores the portfolio's net return on each date, the bill rate, the benchmark's return, and each sleeve's net return alone on the same dates. It keeps only each sleeve's mean weight, not the weight of each month. A script reads the record, rebuilds its summary and DSR from the series, and stops if they differ (Appendices). The largest difference is 0. To see the weights over time, the script refits HRP each month on the sleeves' own last 252 daily returns, and gives 0 to a sleeve that held no position on the date before. This rebuild approximates the harness, which fits on the current book's prices, so it does not repeat the recorded weights. The fixed mixes in this paper set their weights again on each date. All of them come after the test, describe the portfolio, and are not new trials. Figure 1 is animated, because its argument is a build-up of the book and its sleeves.

## Does the portfolio beat bills and buy and hold?

The book beat bills, and it beat buy and hold on risk, though not on return. Table 1 gives the recorded run. Over the full record the book grew 400%, or 5.7% a year, with a Sharpe ratio over bills of 0.45 and a largest fall of 24.2%. Buy and hold of the 22 contracts earned 8.8% a year with a Sharpe ratio of 0.37 and a largest fall of 79.7%. The book's DSR over one trial is 0.993, and StepM rejects a zero alpha. Its mean gross exposure was 63% of the capital, and its turnover 0.010 a period, because it trades once a month.

**Table 1.** The recorded run of `futures-monthly-earning-families-hrp`, from 30 October 1997 to 15 December 2026, on 7,358 dates, net of costs and before UK tax. The benchmark is buy and hold of the sleeves' contracts.

| Measure | Book | Buy and hold |
| --- | --- | --- |
| Total return / a year | 400% / 5.7% | 1066% / 8.8% |
| Sharpe ratio over bills / volatility a year | 0.45 / 7.8% | 0.37 / 34.2% |
| Maximum drawdown | 24.2% | 79.7% |
| DSR (1 trial) / StepM | 0.993 / rejects a zero alpha | |
| Mean gross exposure / turnover a period | 63% / 0.010 | |
| Market loading / alpha a year after six factors | 0.16 ($\pm$ 0.01) / 1.7% ($\pm$ 1.3%) | |

The full record mixes periods with different sleeves. Before 4 January 2006, at least one sleeve held no position yet and earned bills, so the book held fewer sleeves. The volatility-managed sleeve traded from January 1998, the trend slots sleeve from September 2001, the ES gate from October 2003, and the PL gate from January 2006. The book's worst calendar year, 2001, lost 15.5%, when the volatility-managed sleeve was its only risky sleeve. The rest of this paper uses the 20.9 years from 4 January 2006, the first date on which all four trade, as the portfolio's thesis does.

The equity factors explain little of the return. On 7,289 dates with factor data, the five factors of Fama and French with momentum explain 17% of the variance. The loading on the stock market is 0.16, and on momentum 0.09, which fits a book that holds equity futures and trend. The alpha after the factors is 1.7% a year, with a standard error of 1.3%, so it is not significant.

![From 2006 the book grew 218%, with a largest fall of 14%. The trend slots sleeve alone grew 219%, with a fall of 16%.](media/wealth.svg)

**Figure 1.** Wealth from 1, at each month's end from 4 January 2006. The HRP book (blue) ends at 3.18, the trend slots sleeve alone (orange) at 3.19, the ES gate (green) at 3.79, the PL gate (grey) at 4.81, the volatility-managed sleeve (grey) at 1.86, and bills (light grey) at 1.45. Each sleeve runs alone on the book's dates. The figure first shows the book and bills, then adds the trend slots sleeve, then the other three.

## Does the book add value over its best sleeve?

The book does not beat its best sleeve on the Sharpe ratio. Table 2 runs each sleeve alone on the book's dates from 2006. The trend slots sleeve had a Sharpe ratio of 0.60 and earned 5.7% a year, against 0.54 and 5.7% for the book. The two gold–platinum sleeves earned more a year, 6.6% and 7.8%, but at volatilities of 17% and 23%, so their Sharpe ratios were 0.38 and 0.36. The volatility-managed sleeve had 0.15. The thesis, written before the test, named a book's Sharpe ratio at or below the best sleeve's as its refutation, and that is the result. The portfolio's write-up gives 0.56 and 0.60 for the same two series, with no correction for autocorrelation. The correction lowers the book's ratio more than the sleeve's, but both forms give the same answer.

**Table 2.** The book and each sleeve alone, from 4 January 2006 to 15 December 2026, net of costs. Bills earned 44.7% over the span.

| Run | Sharpe ratio | A year | Volatility | Max drawdown | Worst year |
| --- | --- | --- | --- | --- | --- |
| The HRP book | 0.54 | 5.7% | 7.3% | 13.8% | 2011, −7.1% |
| Trend slots | 0.60 | 5.7% | 6.7% | 15.8% | 2018, −3.5% |
| ES gate | 0.38 | 6.6% | 17.4% | 55.2% | 2008, −36.8% |
| PL gate | 0.36 | 7.8% | 22.6% | 62.7% | 2015, −26.8% |
| Volatility-managed | 0.15 | 3.0% | 17.9% | 74.8% | 2011, −24.7% |
| Buy and hold | 0.31 | 6.5% | 35.4% | 79.7% | 2026, −40.6% |

The gap is small and not significant. Ledoit and Wolf (2008) test the difference of two Sharpe ratios on the same dates ([review](../../docs/literature/sharpe-ratio-difference-test.md)). Their studentised circular block bootstrap, with blocks of 10 dates and 1,999 draws, gives a p-value of 0.67. The HAC form of their test, which they find less reliable, gives a difference of −0.0026 a day, with a standard error of 0.0059 and a p-value of 0.66. The two series correlate at 0.91, because the book holds the trend slots sleeve at about three quarters of its capital. So the data cannot separate the book from its best sleeve, and the best sleeve was also chosen after the fact. The data show only that the book did not beat it.

The book does cut the size of the losses a little. Its largest fall of 13.8% is below the trend slots sleeve's 15.8%. Its worst year, 2011, lost 7.1%, whereas the sleeve's worst year lost 3.5%, so the gain is in the depth of a long fall, not in single years. In the 20 full years from 2006 to 2025, the book beat the trend slots sleeve in 11 years, and each lost money in 5 years. The book also held up in the two crisis years of the span. In 2008 it gained 2.0%, against −40.2% for buy and hold, and in 2022 it lost 3.0%, against −19.9%. The trend slots sleeve gave most of that protection, with −0.2% and −2.6% in those years.

## Why does HRP not lift the book above its best sleeve?

HRP did what its mechanism predicts: it gave the most capital to the quietest sleeve, which was also the best. Figure 2 shows the weights that the rebuild fits each month. From 2006, the trend slots sleeve had a mean weight of 0.75, the ES gate 0.10, the PL gate 0.04, and the volatility-managed sleeve 0.11. Over the full record, the rebuild gives 0.67, 0.08, 0.03 and 0.18, against the record's own 0.66, 0.08, 0.04 and 0.21. The rebuilt book's returns correlate with the recorded book's at 0.95 from 2006. So the rebuild is close to the harness, although not equal to it: its Sharpe ratio from 2006 is 0.57, against the record's 0.54.

![HRP gave the trend slots sleeve 75% of the capital on average from 2006. The two gold-platinum sleeves had 15% between them.](media/path.svg)

**Figure 2.** Each sleeve's weight at each month's start from January 2006, as the rebuild fits it: HRP on the last 252 daily returns of each sleeve that held a position on the date before. The areas stack to 1, or to less when a gate is shut and its sleeve gets 0. The record keeps only the mean weights, so this figure is a rebuild, not the harness's own path.

The thesis expected HRP to put the two gold–platinum sleeves in one branch, because they share a gate. That did not happen, because their returns barely move together. Table 3 gives the correlations of the sleeves' excess returns from 2006. The two gated sleeves correlate at only 0.21, although both held a position on 70% of the dates. The most correlated pairs share a contract instead: the trend slots sleeve and the ES gate both hold `ES` (0.45), and the PL gate and the volatility-managed sleeve both hold `PL` (0.46). So the clustering groups the sleeves by their contracts, not by their gate.

**Table 3.** The correlations of the sleeves' daily excess returns, from 4 January 2006. The last column is each sleeve's correlation with the recorded book.

| | ES gate | PL gate | Volatility-managed | The book |
| --- | --- | --- | --- | --- |
| Trend slots | 0.45 | 0.36 | 0.36 | 0.91 |
| ES gate | | 0.21 | 0.19 | 0.54 |
| PL gate | | | 0.46 | 0.50 |
| Volatility-managed | | | | 0.55 |

The three smaller sleeves do not earn their share of the risk. With the rebuild's mean weights from 2006, the trend slots sleeve carries 63% of the book's variance and earns 70% of its excess return. A sleeve's share of the variance is $w_i \operatorname{cov}(x_i, x_p) / \operatorname{var}(x_p)$, where $w_i$ is its weight, $x_i$ its excess return and $x_p$ the book's. The ES gate carries 15% and earns 15%, and the PL gate carries 7% and earns 8%. The volatility-managed sleeve carries 15% of the risk and earns 7% of the return. A small rise in a sleeve's weight, funded from the other sleeves in proportion, raises the book's Sharpe ratio $S_p$ only if the sleeve's own Sharpe ratio $S_i$ is above $\rho_{ip} S_p$, where $\rho_{ip}$ is its correlation with the book. The ES gate's 0.38 is above $0.54 \times 0.54 = 0.29$, but the volatility-managed sleeve's 0.15 is below $0.55 \times 0.54 = 0.30$. This is a standard result of mean–variance algebra (Markowitz, 1952). HRP cannot see that, because it reads no returns.

![Along this line, no mix beats the trend slots sleeve's 0.60 by more than 0.003. The HRP book's 0.54 is below the sleeve alone.](media/curve.svg)

**Figure 3.** The Sharpe ratio over bills from 2006 of fixed weights, set again on each date, against the trend slots sleeve's weight. The other three sleeves share the rest equally. The dots are equal weights (grey), inverse volatility (green), HRP fitted once on the whole span (blue) and the trend slots sleeve alone (orange). The dots off the curve do not split the rest equally. The horizontal line is the recorded book.

Figure 3 and Table 4 show how much any weighting could give. Along the curve, the Sharpe ratio rises from 0.39 with no trend slots sleeve to a peak of 0.604 at a weight of 0.95, then ends at 0.601 with the sleeve alone. The best weights in hindsight, with a short position in the volatility-managed sleeve, reach 0.64. Among rules that need no mean, equal weights give 0.44, inverse volatility 0.50, and HRP fitted once on the whole span 0.57. The ordering is the ordering of the trend slots sleeve's weight, because that sleeve is both the quietest and the best. The recorded book, with monthly refits and gates that open and shut, gives 0.54, below HRP's single fit. Monthly refits on one year of returns move the weights with noise, which costs Sharpe ratio when the target is a nearly fixed tilt.

**Table 4.** Fixed mixes of the four sleeves from 4 January 2006. The weights are for trend slots / ES gate / PL gate / volatility-managed. The PSR is the probabilistic Sharpe ratio against zero. These mixes come after the test and are not trials.

| Mix | Weights | Sharpe ratio | A year | Max drawdown | PSR |
| --- | --- | --- | --- | --- | --- |
| The recorded book | monthly HRP | 0.54 | 5.7% | 13.8% | 0.993 |
| Equal | 0.25 / 0.25 / 0.25 / 0.25 | 0.44 | 6.6% | 29.5% | 0.979 |
| Inverse volatility, one fit | 0.48 / 0.19 / 0.14 / 0.18 | 0.50 | 6.3% | 20.5% | 0.989 |
| HRP, one fit | 0.74 / 0.11 / 0.06 / 0.09 | 0.57 | 6.0% | 16.7% | 0.996 |
| Best in hindsight | 0.92 / 0.07 / 0.12 / −0.10 | 0.64 | 6.5% | 17.5% | 0.998 |
| Trend slots alone | 1 / 0 / 0 / 0 | 0.60 | 5.7% | 15.8% | 0.997 |

The fix to the first trial held. The write-up of `hierarchical-risk-parity` said that HRP would work if every sleeve earned. That trial has a Sharpe ratio of 0.12 from 2006, against 0.54 for this book. Its successor `futures-monthly-four-sources-invvol`, which holds three of the same sleeves and a seasonal sleeve that loses to bills, has 0.22. So a pool of sleeves that earn is a large gain for HRP. But the gain comes from the best sleeve's weight, not from the diversification across sleeves.

## How many trials does the verdict count?

The recorded DSR counts one trial, because a portfolio has no family in the project's records. The DSR adjusts the best Sharpe ratio for the number of trials and the spread of their Sharpe ratios. Table 5 counts three wider sets of daily portfolios. Hourly portfolios are left out, because a Sharpe ratio per hour is not on the scale of a Sharpe ratio per day.

**Table 5.** The portfolio's DSR at four counts of trials. Each count uses the variance of the trials' Sharpe ratios on their own recorded dates.

| Trials | Count | DSR | Verdicts of the others |
| --- | --- | --- | --- |
| Recorded: this portfolio alone | 1 | 0.993 | |
| Its family: `hierarchical-risk-parity` and its two revisions | 3 | 0.972 | 2 candidates |
| The three monthly futures portfolios on the same sleeves | 3 | 0.976 | 1 candidate, 1 rejected |
| Every daily, weekly or monthly futures portfolio | 4 | 0.953 | 2 candidates, 1 rejected |

The verdict holds at each count, although the margin over 0.95 is small with four trials. Two choices are in none of these counts, and both make the DSR too high. The first is the choice of the members by their full-sample records, which the portfolio's write-up declares. The second is the trend slots sleeve's own family. That sleeve is the 28th trial of its family, and its own DSR is 0.822, so its record fails the test that the book passes. Table 6 lists each member's verdict in its own family. The book passes because it holds that sleeve at three quarters of the capital and counts one trial. So the verdict *paper trade* rests on a sleeve that the evaluator rejected alone.

**Table 6.** Each member's recorded verdict, its DSR over its own family's trials, and its Sharpe ratio over bills on its own dates.

| Member | Verdict | DSR (trials) | Sharpe ratio |
| --- | --- | --- | --- |
| Trend slots | rejected | 0.822 (28) | 0.65 |
| ES gate | candidate | 0.965 (1) | 0.37 |
| PL gate | candidate | 0.978 (2) | 0.42 |
| Volatility-managed | rejected | 0.798 (2) | 0.17 |

The related portfolios tell the same story. From 2006, `hrp-long-trend-four-sleeves`, the other revision of the first HRP trial, has a Sharpe ratio of 0.62, and `futures-weekly-three-families-minvar` has 0.58. Both are above this book's 0.54, and both are candidates. So among the project's portfolios of trend-heavy futures sleeves, this one is not the best on the Sharpe ratio. Its verdict differs because it alone passed the excess check against its benchmark, which compares Sharpe ratios over bills (protocol change #2948).

## What could make it fail?

**The trend slots sleeve.** The book's excess over bills comes mostly from one long-only trend rule in eight futures. Hurst et al. (2017) find that trend following did best in large up and down years for stocks, and that its weakest period was the most recent one, which they link to high correlations across markets ([review](../../docs/literature/century-of-trend-following.md)). The sleeve's own paper finds that time-series momentum on free data is far weaker than in its source, and the sleeve failed its family's DSR. If its edge fades, the three other sleeves would leave a book with a Sharpe ratio near 0.39, the left end of Figure 3.

**Crowding.** Trend following in futures is a public trade: Moskowitz et al. (2012) document it across 58 markets, and managers who run it publish their research on it. If crowding speeds the reversals, it would hurt the sleeve that carries most of the book.

**The gold–platinum gate.** The two gated sleeves rest on one ratio and on the account of Huang and Kilic (2019), of which this project read only the abstract (#2216). The platinum sleeve's own paper finds that its lead comes from three years. A change in the platinum market, such as a shift in car-catalyst demand, could end the gate's signal. These sleeves hold about 15% of the capital, so the book would lose little.

**The data.** Yahoo's continuous front-month series join contracts at the roll, and the portfolio's write-up warns that this affects the covariance that HRP clusters on and the buy-and-hold benchmark (#464). Spreads are estimated, not quoted. Platinum's series has gaps from 2006 to 2009.

**Capacity.** The book trades liquid CME futures once a month, with turnover of 0.010 a period, so capacity is not a near concern at a family office's size. `PL` is the least liquid contract held, and it is in two sleeves.

**What would refute it.** The book fails its paper trade if its excess over bills is at or below zero over the length below. A second test is the question of this paper. If the book's Sharpe ratio stays below the trend slots sleeve's, the book adds nothing that the sleeve alone at a smaller size would not give.

## What must a paper trade show?

A paper trade of this book must run for decades to check its edge. [How long must a paper trade run?](../paper-trading-length/README.md) shows that a fixed test at 5% with 80% power needs about $((z_{0.05} + z_{0.2}) / S)^2 \approx 6.2/S^2$ years at a live annual Sharpe ratio $S$. At the book's 0.54 from 2006, the test needs 21.3 years, and at its full-record 0.45, 30.4 years. At half of the backtest's ratio, it needs 85 years. Half is a plausible planning case, because the returns of published equity predictors fell 58% after publication (McLean & Pontiff, 2016) ([review](../../docs/literature/post-publication-decay.md)), although that evidence is from equities. The trend slots sleeve alone, at 0.60, needs 17.1 years.

So a paper trade cannot check the book in any useful time. It can do three other things. It can record the harness's monthly weights, which the backtest record does not keep, and test whether the trend slots sleeve keeps about three quarters of the capital. It can track the book against the trend slots sleeve alone, which is the question of this paper. And it can record the fills on `PL`, the least liquid contract, to test the cost model.

## Discussion

The book earns above bills with less risk than any sleeve but the best, and it is close to that best sleeve in every measure. Its Sharpe ratio of 0.54 is below the trend slots sleeve's 0.60, the gap is not significant, and the two correlate at 0.91. The thesis claimed that HRP would lift the book above its best sleeve, and the claim failed. It failed for a reason that the mechanism of HRP explains. HRP reads only variances and correlations. Here the quietest sleeve is also the best, so HRP's tilt is the right one, but the tilt is not enough. The three other sleeves correlate with the best one at 0.36 to 0.45, and one of them earns too little for its risk.

The result sharpens the lesson of the first HRP trial. That trial lost Sharpe ratio because HRP moved capital to a quiet sleeve that earned little. The revision removed every sleeve that loses to bills, and HRP then moved capital to the right sleeve. But a rule that reads no means can at best tilt toward the right sleeve by chance, and the Sharpe ratio of the mix is then bounded by how much the other sleeves add. Here, Figure 3 shows that the best long mix on the curve adds 0.003. HRP's own test scores variance, not the Sharpe ratio (López de Prado, 2016), and on that score the book did well, with a volatility of 7.3%.

The comparison of weightings fits the reply of Kritzman et al. (2010) to DeMiguel et al. (2009). Equal weights were the worst rule, at 0.44, because they gave a quarter of the capital to each of three volatile sleeves. HRP, inverse volatility and the best weights in hindsight all gave more capital to the quiet trend slots sleeve. A rule that also reads the means would be another trial of the family, and this paper does not propose one.

The DSR result is less worrying than in the project's paper on a betting mix, where the DSR fell to 0.76 over the family. Here it stays at 0.95 or above at every count. But the counts leave out the two choices that matter most: the members were chosen on their records, and the best member failed its own family's test. Other explanations remain. The book's smaller drawdown may be a real gain for an investor whose limit is a loss, not a ratio. And the near-equal Sharpe ratios of the book and the trend slots sleeve may hide a gain in a regime that the 20 years do not hold.

## Limitations

- **A rebuilt weight path.** The record keeps only each sleeve's mean weight. Figure 2 and the shares of risk and return use HRP refitted on the sleeves' own returns, which correlates with the recorded book at 0.95 but is not the harness's path.
- **Fixed weights in the counterfactual mixes.** The recorded book sets its weights each month and lets them drift. The mixes of Table 4 and Figure 3 set them on each date.
- **Hindsight in the weights.** The curve of Figure 3, the single fits and the best weights of Table 4 use the whole span. They show what the sleeves could give, not what an investor could have set in advance.
- **Trial counts.** The DSRs of Table 5 use the trials' recorded Sharpe ratios on their own calendars, which differ in length and start. They count each trial as independent, and they do not count the choice of the members or the trend slots sleeve's own 28 trials.
- **No significant gap.** The Sharpe ratios of the book and of the trend slots sleeve do not differ significantly. The answer to this paper's question rests on the point estimates, on the thesis stated before the test, and on the shares of the risk.
- **Free data.** The series are Yahoo's continuous front months, with estimated spreads and gaps in platinum. Contract-level data with each contract's own roll could change the covariance that HRP fits.
- **Returns before tax.** The returns are before UK tax on gains, and only the gap to the benchmark in the verdict's check is after it. [Does tax change which strategy is best?](../after-tax-ranking/README.md) found that the regime can change which strategy ranks first.

## Conclusion

Hierarchical risk parity over four monthly futures sleeves that each beat bills does not add value over its best sleeve. From 2006 the book's Sharpe ratio over bills is 0.54, against 0.60 for the long-only trend sleeve alone, and a test cannot separate the two. HRP gave that sleeve about three quarters of the capital, which was the right tilt, because the quietest sleeve was also the best. But the other three sleeves correlate with it and one earns too little for its risk, so no long mix on the curve of Figure 3 beats the sleeve by more than 0.003. The book's drawdown is a little smaller, and its verdict of *paper trade* holds over every count of daily trials that we tried. That verdict rests on a sleeve that failed its own family's test, and on members chosen by their records. The book is best read as a container for the trend sleeve, and a paper trade at its Sharpe ratio would need about 21 years.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Chopra, V. K., & Ziemba, W. T. (1993). *The effect of errors in means, variances, and covariances on optimal portfolio choice*. The Journal of Portfolio Management, 19(2), 6–11. [doi.org/10.3905/jpm.1993.409440](https://doi.org/10.3905/jpm.1993.409440).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* The Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Huang, D., & Kilic, M. (2019). *Gold, platinum, and expected stock returns*. Journal of Financial Economics, 132(3), 50–75. [doi.org/10.1016/j.jfineco.2018.11.004](https://doi.org/10.1016/j.jfineco.2018.11.004).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Hurst, B., Ooi, Y. H., & Pedersen, L. H. (2017). *A century of evidence on trend-following investing*. The Journal of Portfolio Management, 44(1), 15–29. [doi.org/10.3905/jpm.2017.44.1.015](https://doi.org/10.3905/jpm.2017.44.1.015).
- Kritzman, M., Page, S., & Turkington, D. (2010). *In defense of optimization: The fallacy of 1/N*. Financial Analysts Journal, 66(2), 31–39. [doi.org/10.2469/faj.v66.n2.6](https://doi.org/10.2469/faj.v66.n2.6).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M. (2016). *Building diversified portfolios that outperform out of sample*. The Journal of Portfolio Management, 42(4), 59–69. [doi.org/10.3905/jpm.2016.42.4.059](https://doi.org/10.3905/jpm.2016.42.4.059).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [Working paper](http://www.thierry-roncalli.com/download/erc.pdf).
- Markowitz, H. (1952). *Portfolio selection*. The Journal of Finance, 7(1), 77–91. [jstor.org/stable/2975974](https://www.jstor.org/stable/2975974).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. The Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The recorded backtest is `backtests/portfolios/futures-monthly-earning-families-hrp.json`, run on 16 December 2026. Its members' records are in `backtests/`, and the related portfolios' records in `backtests/portfolios/`. The study and the figures run with:

```bash
uv run python scripts/backtest_portfolios.py --only futures-monthly-earning-families-hrp
uv run python scripts/earning_families_hrp_study.py
uv run python scripts/paper_figures.py
```

The study reads only the recorded backtests. It stops unless the series rebuilds the record's summary, the benchmark's summary and the DSR, before it writes `results.jsonl`. The block bootstrap of the Sharpe ratios' difference uses the seed 3206, and no other step draws random numbers. The measures are in `scripts/earning_families_hrp_measures.py` and `scripts/flb_margin_free_equal_measures.py`, and `tests/test_earning_families_hrp_measures.py` tests the new ones.

### Years

**Table 7.** The return of each calendar year from 2006, for the book, each sleeve alone on the book's dates, buy and hold, and bills. 2026 ends on 15 December.

| Year | The book | Trend slots | ES gate | PL gate | Volatility-managed | Buy and hold | Bills |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2006 | +12.7% | +14.7% | +11.8% | +29.6% | −3.4% | +20.3% | +4.8% |
| 2007 | +9.2% | +8.1% | +6.8% | +34.3% | +13.8% | +42.2% | +4.6% |
| 2008 | +2.0% | −0.2% | −36.8% | +4.1% | +17.0% | −40.2% | +1.5% |
| 2009 | +6.1% | +3.7% | +0.9% | +9.9% | +15.9% | +69.9% | +0.2% |
| 2010 | +14.9% | +15.9% | +14.3% | +19.5% | +22.6% | +25.8% | +0.1% |
| 2011 | −7.1% | +0.2% | +2.0% | −20.4% | −24.7% | −23.8% | +0.1% |
| 2012 | +3.3% | +2.8% | +13.4% | +10.2% | −7.7% | +6.3% | +0.1% |
| 2013 | +8.1% | +7.6% | +16.0% | −9.1% | −24.5% | −14.7% | +0.1% |
| 2014 | +3.0% | +3.6% | +0.0% | +0.0% | −0.7% | −12.5% | +0.0% |
| 2015 | −2.1% | −0.9% | +1.1% | −26.8% | −17.4% | −33.4% | +0.1% |
| 2016 | −2.1% | −3.4% | +11.2% | +0.8% | −3.2% | −0.9% | +0.3% |
| 2017 | +12.0% | +11.7% | +19.8% | +2.0% | −10.3% | +15.4% | +0.9% |
| 2018 | −5.1% | −3.5% | −3.1% | −12.1% | −14.9% | −20.0% | +2.0% |
| 2019 | +11.6% | +10.3% | +30.1% | +26.2% | +14.9% | +53.4% | +2.1% |
| 2020 | +15.8% | +19.5% | +33.1% | +10.5% | +4.3% | +44.2% | +0.4% |
| 2021 | +13.7% | +12.4% | +12.5% | +22.8% | +11.4% | +6.3% | +0.0% |
| 2022 | −3.0% | −2.6% | −16.6% | +1.2% | −1.2% | −19.9% | +2.0% |
| 2023 | +6.9% | +4.7% | +16.9% | +10.7% | +32.8% | +26.3% | +5.2% |
| 2024 | +11.7% | +6.1% | +20.0% | −3.4% | +88.3% | +53.6% | +5.2% |
| 2025 | +14.9% | +15.2% | +14.1% | +79.0% | +15.0% | +113.7% | +4.2% |
| 2026 | −2.4% | −2.1% | −4.5% | +15.4% | −15.5% | −40.6% | +3.7% |

The large years of single sleeves are damped in the book. The PL gate's +79.0% in 2025 and the volatility-managed sleeve's +88.3% in 2024 add +14.9% and +11.7% to the book, close to the trend slots sleeve's own years. The buy-and-hold column includes the jumps at each contract's roll, so its extreme years, such as +113.7% in 2025 and −40.6% in 2026, are not returns that an investor could have earned.
