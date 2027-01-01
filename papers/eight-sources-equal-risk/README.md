# Eight Sources of Return at Equal Risk: A Pool That Matches Its Best Member, With Sizes That Knew the Future

A portfolio holds eight strategies, one from each of eight separate sources of return: crypto timing, prediction markets, football bets, company quality, Fed days, high-yield bonds, diversified futures and gold. Each member gets an equal share of the risk, and all eight share one pool of capital with no leverage. From October 1990 to December 2026, net of costs and before UK tax, the pool earned 9.3% a year with 3.8% volatility and a largest fall of 7.2%. Its Sharpe ratio over bills was 1.60 and its deflated Sharpe ratio over 100 trials was 1.00, so the evaluator gives it the verdict "paper trade". The thesis claimed that the pool beats its best member. Over the full run, it beats the high-yield member by 0.66 (95% interval 0.31 to 1.02). But that member was the only source for the first nine years. From 2016, the pool leads crypto timing by 0.13 on daily returns, and from July 2021, with all eight sources, it leads prediction markets by 0.07, and both intervals contain zero. Two features of the test flatter the record. The sizes read each member's whole record. With sizes from the past only, the Sharpe ratio falls to 1.41. The pool's monthly returns are also positively autocorrelated, and Lo's correction lowers the monthly ratio from 1.39 to 0.93. From 2016, high-yield bonds and diversified futures took a third of the risk for a seventh of the return. A paper trade needs about three to seven years to test the pool's Sharpe ratio, and decades to test a lead over its best member.

**Status:** Preprint. Work left: #1554 (a family trial count for portfolios, which would deflate the choice of members).

## Introduction

A portfolio of strategies is most useful when its members earn money for different reasons. If the members' returns are close to uncorrelated, the portfolio's Sharpe ratio can be far above that of any member. This is the basic arithmetic of diversification. It needs two things that are hard to find together, however: sources whose returns stay apart in a crash, and members whose edges are real. Weights that give each member an equal share of the risk are a common way to combine such sources, because they need no forecast of returns. Maillard et al. (2010, [review](../../docs/literature/equal-risk-contribution.md)) show that these weights are the inverse of each member's volatility when the correlations are equal. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) show that equal weights, which estimate nothing, are hard to beat out of sample. To carry that result over to weights by volatility is a step of this project, not of theirs.

This paper studies one recorded portfolio of this repository, `eight-sources-equal-risk`, whose page is [portfolios/eight-sources-equal-risk.html](https://open-familyoffice.com/portfolios/eight-sources-equal-risk.html). Its recorded backtest has the verdict "paper trade", the verdict that lets a unit run forward on live data with no money at risk. By the project's rule (#1846), each strategy or portfolio with that verdict gets a paper. The paper states the claim, the mechanism, the sources, the test, the results, the ways that the unit can fail, and what a paper trade must show. The portfolio's thesis claimed that the pool's Sharpe ratio over bills is above that of its best member on the same periods. Its write-up found that claim true from 2016, by 1.62 against 1.50. This paper asks how strong that evidence is, and how much of the record comes from choices that a live pool could not make.

Our contributions are:

- A reconciliation of the record's Sharpe ratio with daily and monthly estimates, on a calendar whose length changes when the crypto and football members start to trade at weekends.
- A paired test of the pool against its best member over the full run, from 2016, and from July 2021 with all eight sources.
- Each member's share of the risk and of the return, and the pool's Sharpe ratio with each member left out, on a linear rebuild of the pool from its members' own returns.
- The pool's Sharpe ratio with sizes from each member's past only, and with Lo's correction for autocorrelation.
- An account of the pool's largest fall, in February and March 2020, member by member, and of the crisis of 2008.
- The length of paper trade that would test the pool's Sharpe ratio, and its lead over its best member.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

The sizing rule follows the equal-risk idea of Maillard et al. (2010). They define the portfolio in which each asset contributes an equal share of the risk, and they show that it equals the inverse-volatility portfolio when all correlations are equal. The eight members here do not have equal correlations. Most pairs are close to zero, but company quality and gold each correlate at about 0.56 with diversified futures. The thesis allowed for this by giving those three two-thirds of a share each. The rule is thus an inverse-volatility rule with one judgement on top, not a solution of the equal-risk problem. DeMiguel et al. (2009) find that optimised rules rarely beat equal weights out of sample, because their estimation error costs more than the optimisation gains. They did not test weights by volatility. The thesis takes the same reason to size by risk alone, which is its own step. Meucci (2009, [review](../../docs/literature/managing-diversification.md)) measures diversification as the effective number of uncorrelated bets. We use the simpler shares of risk, which sum to one, because the members are few and most pairs are close to uncorrelated.

Each member rests on its own source, and six of them have their own paper in this repository. The pre-FOMC drift of Lucca and Moench (2015, [review](../../docs/literature/pre-fomc-drift.md)) is the source of the Fed-days member, which [its paper](../pre-fomc-drift-hourly/README.md) tests on hourly bars. The football member follows the consensus rule of Kaunitz et al. (2017, [review](../../docs/literature/beating-the-bookies.md)), who report that bookmakers limited their accounts once they won. [Its paper](../football-odds-dispersion-named-books/README.md) finds that most of the edge comes from named prices above the market's recorded maximum, which may not have been taken at the same moment. The prediction-market member rests on the finding of Wolfers and Zitzewitz (2004, [review](../../docs/literature/prediction-markets-survey.md)) that such markets can lag deeper markets in taking in news, and [its paper](../kalshi-gdp-stock-quarter/README.md) tests that on Kalshi's GDP markets. The high-yield member times a mutual fund by bank lending standards ([its paper](../vwehx-lending-standards/README.md)). The diversified futures member is a levered risk-parity book after Asness et al. (2012, [review](../../docs/literature/leverage-aversion-risk-parity.md)), and [its paper](../futures-risk-parity-commodities-vol-target/README.md) finds that the verdict rests on leverage and the roll adjustment. The gold member leaves gold after a shock to real yields ([its paper](../gold-real-yield-shock-exit/README.md)). The crypto and company-quality members have no paper. Their pages name their sources, which this paper does not review.

The statistical tests follow the repository's standard sources. The deflated Sharpe ratio is that of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)). The circular block bootstrap is that of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)). Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) shows that the usual annualisation of a Sharpe ratio, by the square root of the periods in a year, holds only for returns with no serial correlation. He gives the factor that corrects it, and shows that for some hedge funds the usual rule overstates the annual ratio by 65%. His review in this repository notes that stale prices make such autocorrelation. That is the case of a mutual fund whose bonds trade rarely. [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) gives the length of a paper trade.

## Method

**Terms.** A period's *excess return* is the net return less the return of three-month US Treasury bills (FRED series `DTB3`) in that period. The *Sharpe ratio* is the mean excess return divided by its sample standard deviation, times $\sqrt{P}$, where $P$ is the number of periods in a year. The *largest fall*, or maximum drawdown, is the largest fall of the compounded wealth from its earlier peak, in percent. The *cost model* charges each trade the commission, the spread and any venue fee of the member's own market, as the harness's default venues give them. The *tax regime* is that of a UK investor, and every return, ratio and fall in this paper is before UK tax on gains and dividends. Only the verdict's check against the benchmark is after that tax. It takes the tax of all the members in one return, as one investor pays it (#3970). Each dividend is net of the tax withheld at source, which is 15% on a US dividend for a UK holder.

A *paper trade* runs a unit forward on live data that it never saw, with no money at risk. The evaluator gives a unit one of three verdicts: rejected, candidate or paper trade. For "paper trade", the harness must catch a planted *look-ahead oracle*, a rule that reads data before they were public, which tests for *look-ahead bias*. The *deflated Sharpe ratio* (DSR) must be at least 0.95. The DSR adjusts the Sharpe ratio for the number of trials, which guards against *data snooping*, the choice of the best of many tests. StepM must reject zero alpha at a family-wise error of 10%, and the unit's Sharpe ratio over bills must beat its benchmark's after costs. *In-sample* data are data that a rule's author could see when the rule was chosen. For a betting member, the harness also compares the model's forecasts with the closing odds by the log score and the Brier score. It also reports the *closing line value*: the share by which the odds taken beat the odds at kick-off.

**The portfolio.** The pool holds eight strategies, each by its own spec:

- **Crypto timing** (`crypto-dollar-falling`) holds Bitcoin and Ether each quarter in which the Federal Reserve's broad dollar index fell over its last 63 values, and bills otherwise.
- **Prediction markets** (`kalshi-gdp-stock-quarter`) buys yes or no in Kalshi's GDP markets after the S&P 500 has moved 5% in the quarter that the market resolves on.
- **Football bets** (`football-odds-dispersion-named-books`) backs an outcome when a named bookmaker's odds beat the consensus of all bookmakers by a margin.
- **Company quality** (`gross-profitability-sp100`) holds the ten members of the S&P 100 with the highest gross profits over assets each quarter.
- **Fed days** (`pre-fomc-drift-hourly`) holds the S&P 500 fund `SPY` for about 24 hours before each scheduled FOMC statement.
- **High-yield bonds** (`vwehx-lending-standards`) holds Vanguard's High-Yield Corporate Fund each quarter in which fewer banks tightened their lending standards than in the survey before.
- **Diversified futures** (`futures-risk-parity-commodities-vol-target`) holds a levered inverse-volatility book of stock, bond, gold and copper futures, scaled to 10% volatility a year.
- **Gold** (`gold-real-yield-shock-exit`) holds the gold fund `GLD`, except after a rise of more than 0.5 percentage point in the 10-year real yield.

Let $\sigma_i$ be the annual volatility of member $i$'s excess return over its whole record, from its first trade. Let $k_i$ be 2/3 for company quality, futures and gold, and 1 for the other five members. The size of member $i$ is

$$
s_i = k_i \, \frac{0.02}{\sigma_i},
$$

A member trades its own positions times $s_i$. The members share one pool of capital with a budget of 1. When their requests sum to more than 1, the pool scales each one down in proportion, and capital that no member asks for earns the bill rate. The harness runs the pool as one book and records its net return, each member's net return alone and the bills on the same bars. The record also keeps each member's mean weight, and each member's share of the mean return a bar.

**Data, venue and costs.** The recorded backtest (`backtests/portfolios/eight-sources-equal-risk.json`) runs from 2 October 1990 to 19 December 2026, over 63,085 bars. Most of the bars are hourly, because three members trade on hourly bars, so we compound them to 11,398 days and 435 months. The members start on different days. High-yield bonds trades from the start, Fed days from January 2000, futures from September 2001, gold from November 2004 and football from July 2005. Company quality starts in January 2010, crypto in October 2015 and prediction markets in July 2021. Each member's data, venue and costs are those of its own spec and page. The returns are net of costs and before UK tax. The record's benchmark is close to flat, with a volatility of 0.2% a year.

**The calendar.** Crypto and football trade at weekends, so the number of days in a year changes from about 253 in the 1990s to 365 from 2016. We annualise each daily Sharpe ratio by the number of days that its span holds in a year. That is also how the sizes measure each member's volatility, and it reproduces the record's Sharpe ratio of 1.60. Annualised by $\sqrt{252}$, the same days give a ratio about 17% lower from 2016. Monthly ratios do not depend on the calendar, so we report them beside the daily ones.

**Spans.** We report the *full run*, from 1990 to 2026, and three parts of it: 1990 to 1999, when high-yield bonds was the only member, 2000 to 2015, and 2016 to 2026. The thesis compared the pool with its best member from 2016. We also report the span *with all eight*, from 2 July 2021, the first trade of the prediction-market member.

**The linear rebuild.** Some questions need the pool under other rules, which the record cannot give without a new run. For these we rebuild the pool from its members' own daily returns. Let $r_{f,t}$ be the bills' return on day $t$ and $r_{i,t}$ member $i$'s. The rebuilt pool's return is

$$
r_{\text{lin},t} = r_{f,t} + \sum_i s_i \left( r_{i,t} - r_{f,t} \right).
$$

The rebuild ignores the pool's scale-down, which bound on 6.8% of the bars, and the netting of trades between members. Its daily excess return has a correlation of 0.96 with the record's over the full run, and of 0.97 from 2016. Its Sharpe ratio is 1.60 over the full run, as the record's is, but its volatility is 4.3% a year where the record's is 3.9%. We use the rebuild only to compare rules on the same footing, never as a result in its own right.

**The tests.** `scripts/eight_sources_study.py` reads the record and writes every number in this paper. Against the best member on each span, we test the difference of Sharpe ratios with a paired circular block bootstrap, with 5,000 draws and seed 0, in blocks of 63 days or 6 months. It gives a 95% percentile interval and the share of draws in which the difference is at most zero. The studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) gives a two-sided p-value for the same difference, with 4,999 draws in the same blocks. The best member is the one with the highest daily Sharpe ratio on that span. A member's *share of the risk* is the covariance of its sized excess return with the rebuilt pool's, over the pool's variance. The shares sum to one. A member's *share of the return* is its sized mean excess return over the pool's.

Lo (2002, Eq. 20) converts a monthly Sharpe ratio to an annual one under serial correlation. Let $\rho_k$ be the $k$-th autocorrelation of the monthly excess returns. The annual ratio is the monthly ratio times

$$
\eta(12) = \frac{12}{\sqrt{12 + 2 \sum_{k=1}^{11} (12 - k)\,\rho_k}},
$$

in place of $\sqrt{12}$. When all $\rho_k$ are zero, $\eta(12) = \sqrt{12}$. We report the factor on all eleven lags, and on the first lag alone.

**Figures.** Figure 1 moves, because its argument is about how the pool's wealth built up as each source joined.

## Does the pool pass the harness?

The pool passes each gate of the verdict "paper trade". The harness caught its planted look-ahead oracle. Its DSR is 1.000 over 100 trials, against the level of 0.95. The 100 trials are the strategies that were not rejected, from which the thesis chose the eight. StepM rejects zero alpha at a family-wise error of 10%. Its Sharpe ratio over bills beats the benchmark's by 0.039 a bar. Its largest fall, 7.2%, is far under the cap of 50%. Its mean gross exposure is 63.8%, and the pool scaled its members down on 6.8% of the bars. Of the pool's capital, high-yield bonds used 33.5% on average and futures 18.4%, while crypto timing, prediction markets, football bets and Fed days together used less than 2%.

The football member fails two of the four checks of a betting strategy. Its forecasts are worse than the closing odds on both scores: a log score of 1.0135 against 1.0095, and a Brier score of 0.6073 against 0.6047, each with a Diebold–Mariano $z$ above 12. Its bets nevertheless beat the closing line by 10.0% on average, and 88.0% of 341 bets beat it. Its return on stakes was 22.0%, against −8.0% for random bets at the same prices. The member thus makes money from the prices that it takes, not from a better forecast, which agrees with its own paper. These checks do not gate the verdict of a portfolio.

Table 1 gives the net results by span. On days, the pool's Sharpe ratio is 1.60 over the full run, 1.79 from 2000 to 2015, 1.63 from 2016 and 1.20 with all eight. On months, the same spans give 1.39, 1.49, 1.54 and 1.12. The monthly ratios are lower than the daily ones over the full run and before 2016. That gap is a first sign that the daily returns are not independent, which a later section tests.

**Table 1.** The pool's net results, after costs and before UK tax. We annualise the daily Sharpe ratio by the days that each span holds in a year, and the monthly one by $\sqrt{12}$.

| Span | Days a year | A year | Volatility | Sharpe ratio, daily | Sharpe ratio, monthly | Largest fall |
| --- | --- | --- | --- | --- | --- | --- |
| Full run, Oct 1990 to Dec 2026 | 315 | +9.3% | 3.9% | 1.60 | 1.39 | 7.2% |
| 1990 to 1999 | 253 | +7.4% | 1.8% | 1.41 | 1.05 | 3.2% |
| 2000 to 2015 | 316 | +9.4% | 4.1% | 1.79 | 1.49 | 6.6% |
| 2016 to 2026 | 365 | +10.5% | 4.8% | 1.63 | 1.54 | 7.2% |
| With all eight, Jul 2021 to Dec 2026 | 365 | +9.8% | 4.8% | 1.20 | 1.12 | 6.0% |

![Figure 1: growth of 1 and fall from peak for the pool, its high-yield member alone and bills, built up as each source joins](media/wealth.svg)

**Figure 1.** Month-end growth of 1 on a log scale (top) and fall from peak (bottom), net, from October 1990 to December 2026, for the pool, its high-yield member alone and bills. The figure builds up in eight stages, each from the month in which one more source first trades. The pool's line leaves the high-yield member's from about 2005, as the football, gold and futures members join.

## Does the pool beat its best member?

The thesis claimed that the pool's Sharpe ratio is above its best member's on the same periods. Table 2 tests that claim on three spans. Over the full run, the best member is high-yield bonds, with a daily ratio of 0.94. The pool leads it by 0.66, with a 95% interval of 0.31 to 1.02, and by 0.72 on months. The studentised p-value is below 0.001 on both. That lead is significant, but it is not the test that the thesis meant. High-yield bonds was the only member for nine years, and it held bills for part of the rest. The comparison thus sets a pool of up to eight sources against one source with long idle spells.

From 2016, when seven members trade, the best member is crypto timing, with a daily ratio of 1.50. The pool leads it by 0.13 on days, with an interval of −0.47 to +0.78, and by 0.36 on months, with an interval of −0.12 to +0.87. With all eight, from July 2021, the best member is prediction markets, with a daily ratio of 1.13. The pool leads it by 0.07 on days, with an interval of −0.73 to +0.87, and trails it by 0.06 on months. Every interval from 2016 contains zero, and the smallest studentised p-value is 0.20. The point estimates agree with the claim on three of the four tests. But the record cannot tell the pool's ratio from that of its best member after 2016.

**Table 2.** The pool's Sharpe ratio less that of its best member on the span, with the paired circular block-bootstrap 95% interval, the share of draws at or below zero, and the two-sided p-value of the studentised test.

| Span | Best member | Frequency | Pool less best (95% interval) | Share $\le 0$ | Studentised $p$ |
| --- | --- | --- | --- | --- | --- |
| Full run | high-yield bonds | daily | +0.66 (+0.31 to +1.02) | 0.00 | <0.001 |
| Full run | high-yield bonds | monthly | +0.72 (+0.43 to +1.02) | 0.00 | <0.001 |
| 2016 to 2026 | crypto timing | daily | +0.13 (−0.47 to +0.78) | 0.33 | 0.69 |
| 2016 to 2026 | crypto timing | monthly | +0.36 (−0.12 to +0.87) | 0.07 | 0.20 |
| With all eight | prediction markets | daily | +0.07 (−0.73 to +0.87) | 0.43 | 0.89 |
| With all eight | prediction markets | monthly | −0.06 (−0.78 to +0.79) | 0.52 | 0.89 |

The best member changes with the span, and that is part of the case for the pool. An investor in 2016 could not know that crypto timing would lead the next decade, or in 2021 that prediction markets would lead the next five years. Each member's own Sharpe ratio moved a long way between the two spans (Table 3). Crypto timing fell from 1.50 to 0.70, and company quality from 0.61 to 0.21. High-yield bonds fell from 0.28 to −0.27, and futures from 0.57 to −0.02. The pool held 1.20 through these changes, which suggests that its value lies in not having to pick the member, rather than in beating the one that turns out best.

**Table 3.** Each member's daily Sharpe ratio over bills alone, net.

| Member | 2016 to 2026 | With all eight |
| --- | --- | --- |
| Crypto timing | 1.50 | 0.70 |
| Prediction markets | 0.80 | 1.13 |
| Football bets | 0.74 | 0.54 |
| Company quality | 0.61 | 0.21 |
| Fed days | 0.50 | 0.67 |
| High-yield bonds | 0.28 | −0.27 |
| Diversified futures | 0.57 | −0.02 |
| Gold | 0.62 | 0.66 |
| **The pool** | **1.63** | **1.20** |

## Does each source carry its share of the risk?

The thesis gave each source an equal share of the risk, and expected that no member would give more than a third. Figure 2 shows the shares on the rebuild. From 2016, the members' shares of the risk lie between 6% and 19%, so the second claim holds. Crypto timing has the largest share, at 19%, and high-yield bonds and futures have 17% each. The shares are not equal, however, because the members do not have equal correlations with the pool. Football bets and prediction markets, which move with nothing else, take only 6% each, although their sizes give them the same volatility as the rest.

The shares of the return are much less even. From 2016, crypto timing gave 34% of the pool's mean excess return, and prediction markets 13%. High-yield bonds gave 6% and futures 9%, so the two took 34% of the risk for 15% of the return. With all eight, the gap widens. Prediction markets gave 39% of the return for 13% of the risk, while high-yield bonds and futures took 32% of the risk and lost money. The record's own split, which gives high-yield bonds 37% of the return, counts the bills that each member's capital earns when it is out of the market. It also weights the 1990s, when that member was the whole pool.

![Figure 2: each member's share of the pool's risk beside its share of the return, from 2016 and with all eight](media/shares.svg)

**Figure 2.** Each member's share of the rebuilt pool's daily risk (upper bar of each pair) and of its mean excess return (lower bar), in percent. The risk shares sum to 100%. Left: 2016 to 2026. Right: July 2021 to December 2026, with all eight members trading.

Table 4 asks what each member adds by leaving it out of the rebuild, with the others' sizes unchanged. From 2016, the rebuilt pool's Sharpe ratio is 1.64. Without crypto timing it falls to 1.23, and without prediction markets or football bets to 1.47 and 1.51. Without high-yield bonds it rises to 1.76, and without futures to 1.75. With all eight, the same two removals raise the ratio from 1.11 to 1.31 and 1.33, and removing prediction markets lowers it to 0.72. The two largest holdings of capital thus lowered the pool's Sharpe ratio after 2016. They had earned their place before it: from 2000 to 2015, high-yield bonds and futures gave 41% of the pool's return (Table 6 in the Appendices).

**Table 4.** The rebuilt pool's daily Sharpe ratio with one member left out, the others' sizes unchanged.

| Member left out | 2016 to 2026 | With all eight |
| --- | --- | --- |
| None | 1.64 | 1.11 |
| Crypto timing | 1.23 | 0.99 |
| Prediction markets | 1.47 | 0.72 |
| Football bets | 1.51 | 1.01 |
| Company quality | 1.67 | 1.18 |
| Fed days | 1.60 | 0.97 |
| High-yield bonds | 1.76 | 1.31 |
| Diversified futures | 1.75 | 1.33 |
| Gold | 1.62 | 1.04 |

The weekly correlations explain why. With all eight trading, the 28 pairs of members have a mean correlation of 0.10, from −0.05 to 0.57. Fed days and football bets have correlations between −0.05 and 0.13 with every other member, and prediction markets at most 0.20, with company quality. Company quality and gold correlate at 0.56 and 0.57 with futures, and high-yield bonds at 0.34. The pair of company quality and gold is the exception, at 0.12. The overlap that the thesis gave two-thirds of a share to is thus real, and it runs through futures. High-yield bonds belongs to it too. A crash that hits stocks reaches four members at once. Longin and Solnik (2001, [review](../../docs/literature/extreme-correlation.md)) find that the correlation between equity markets rises in bear markets, so these four may move closer still in a crash.

## How much do the sizes' hindsight add?

Each size reads the member's volatility over its whole record, including the years after the day that it trades. A live pool could not do that. We rebuild the pool with each size taken from the member's past only: 2% over the member's volatility from its first trade up to the day before, after a warm-up of 365 days in which the member holds bills. The rule is the record's, with an expanding window in place of the whole record.

With sizes from the past only, the rebuilt pool's Sharpe ratio falls from 1.60 to 1.41 over the full run (Table 5). From 2016 it falls from 1.64 to 1.54, and with all eight from 1.11 to 0.94. On months the fall is from 1.38 to 1.20 over the full run. Part of the gap comes from the warm-up, which keeps each member out for its first year. The 1990s show this most: the pool's only member sits in bills for its first year, and the ratio falls from 1.41 to 0.96. Part comes from the sizes themselves. A member whose volatility rose later in its record had too large a size early on, when its past looked calm. [A later paper](../eight-sources-past-risk/README.md) measures the two parts in the harness. It finds about half of the gap in each, and it finds that sizes that were too small cost more than sizes that were too large.

**Table 5.** The rebuilt pool's Sharpe ratio with the record's sizes and with sizes from each member's past only.

| Span | Record's sizes, daily | Past only, daily | Record's sizes, monthly | Past only, monthly |
| --- | --- | --- | --- | --- |
| Full run | 1.60 | 1.41 | 1.38 | 1.20 |
| 1990 to 1999 | 1.41 | 0.96 | 1.05 | 0.66 |
| 2000 to 2015 | 1.80 | 1.59 | 1.50 | 1.33 |
| 2016 to 2026 | 1.64 | 1.54 | 1.52 | 1.40 |
| With all eight | 1.11 | 0.94 | 1.06 | 0.91 |

The sizes' hindsight is thus worth about 0.1 to 0.2 of Sharpe ratio. It does not change the verdict on its own, because the pool's ratio with sizes from the past only is still above 1.4 over the full run. But it is a cost that a live pool pays and the record does not. A later run in the harness agrees with this estimate (#3668). The portfolio [`eight-sources-past-risk`](../../registry/portfolios/eight-sources-past-risk.md) sizes each member from its past, with the pool's scale-down and the cost of each change of size. Its Sharpe ratio is 1.42 over the full run, its largest fall is 7.3%, and its verdict is also "paper trade".

## Does the high-yield fund's smooth price flatter the pool?

A mutual fund of high-yield bonds prices its holdings each day, but many of the bonds do not trade each day. Their prices then lag. As the review of Lo (2002) in this repository notes, stale prices make returns positively autocorrelated, which makes the fund's volatility look lower than it is. The high-yield member's daily excess returns, on the 10,352 days that it holds the fund, have autocorrelations of 0.18, 0.14 and 0.10 at lags of one, two and three days. A lag of this size would make its daily volatility, and thus its size, too small for its real risk.

The pool's monthly returns are positively autocorrelated as well. Over the full run, each of the first eleven monthly autocorrelations is positive, from 0.03 to 0.21. Lo's correction on all eleven lags lowers the pool's annual Sharpe ratio from 1.39 to 0.93, and on the first lag alone to 1.28 (Figure 3). From 2016 the correction gives 1.24 in place of 1.54, and with all eight 1.01 in place of 1.12. The high-yield member alone falls from 0.67 to 0.50 over the full run.

![Figure 3: the pool's Sharpe ratio under each measure, on three spans, beside its best member's](media/measures.svg)

**Figure 3.** The pool's Sharpe ratio over bills under four measures, on three spans, and that of its best member on the span. We annualise the record's daily ratio by the days a year. Sizes from the past only are on the linear rebuild. Lo's correction reads the first eleven monthly autocorrelations.

There are two readings of this autocorrelation. The first is stale prices, as Lo's review in this repository describes. The fund's lag would explain the daily autocorrelation of the high-yield member. Several members also hold a position for a quarter, and the football member's returns follow the seasons. The second reading is a change of the mean over time. A full-run estimate of autocorrelation is positive whenever the mean return differs between eras, and the pool's does. Its monthly ratio is 1.05 in the 1990s, when one source trades, and 1.49 from 2000 to 2015, when up to six do. On this reading, the correction over the full run overstates the problem. The first-lag correction and the correction from 2016, 1.28 and 1.24, are less exposed to it. We take a ratio near 1.2 to 1.3 as the fairer estimate of the pool's annual Sharpe ratio. That is still high, but it is well below the record's 1.60.

## What happened in the crash of 2020?

The pool's largest fall ran from a peak on 23 February 2020 to a trough on 18 March 2020, a fall of 7.2%. It recovered on 13 April 2020. From 17 February to 23 March, the dates that the thesis named, the pool returned −5.2% and fell 7.2% against bills at worst. Figure 4 splits the window by member. Company quality took 2.6 percentage points from the pool, crypto timing 1.4 and futures 1.2. Gold took 0.1. The other four members each added or took less than 0.01 point, because they were out of the market or held almost no capital in those weeks.

![Figure 4: each member's part of the pool's return over bills from 17 February to 23 March 2020](media/covid.svg)

**Figure 4.** Each member's part of the pool's return over bills from 17 February to 23 March 2020, in percent: its size times its excess return alone, summed by day. The label gives the member's own return over the window.

The fall shows the limits of the pool's diversification. The members with little correlation in normal weeks, Fed days, football bets and prediction markets, did not lose in the crash. But they did not gain either, because they are idle most of the time. They lower the pool's risk on average without hedging it in a crash. The three members that lost all hold stocks, or crypto, which fell 42% in the window. High-yield bonds did not lose, because its rule held bills in that quarter.

The crisis of 2008 went the other way. From September 2008 to March 2009 the pool returned +14.4%, and it fell at worst 1.6% against bills. Fed days added 8.5 points, football bets 4.7 and gold 1.9, while futures took 1.2. High-yield bonds again held bills. Company quality and crypto timing had not yet started to trade. So the pool's record in 2008 is that of a pool without its stock-heavy members. Its record in 2020 suggests what it would have done in 2008 with them.

## Why the members combine, and what each one adds

The pool combines well for the reason that the thesis gave: most of its sources move apart. With all eight trading, Fed days and football bets have no correlation above 0.13 with any other member, and the mean of all 28 correlations is 0.10. With eight members at equal risk and no correlation, the pool's Sharpe ratio would be about the sum of their ratios divided by $\sqrt{8}$. With the eight daily ratios from 2016 in Table 3, that is 1.99, against the pool's 1.63. The gap is the overlap among company quality, futures, gold and high-yield bonds, and the sizes that do not give each member exactly equal risk.

Each member's part is as follows, from 2016 unless stated. Crypto timing gave the most return, 34%, for 19% of the risk, and the pool's ratio falls most without it. Prediction markets gave 13% of the return for 6% of the risk from 2016, and 39% for 13% with all eight. It has the shortest record, five years, so its share rests on few quarters. Football bets gave 11% for 6%, from prices that bookmakers may not offer to an account that wins. Fed days gave 9% for 11%, with almost no capital. Company quality and gold gave 10% and 9% of the return for 14% and 10% of the risk, and both move with futures. High-yield bonds and futures gave 6% and 9% for 17% each, and lost money with all eight. The pool's lead over its parts thus rests on three small members that hold little capital: crypto timing, prediction markets and football bets.

## Discussion

The pool is a well-diversified book whose record overstates what a live version would show. Its sources do move apart, and no member dominates its risk. Its Sharpe ratio after 2016 is at or above its best member's in three of four tests, and the best member changed from one span to the next. These facts support the thesis's mechanism. But the test that the thesis set, a pool above its best member, cannot be told apart from a tie after 2016. The lead over the full run comes from comparing the pool with one member that was alone for nine years.

Three features of the record flatter it. First, the members were chosen with their records known. Each passed its own test on these years before the choice, and the 100 trials count the choice among strategies that passed, not every strategy ever tried (#1554). Second, the sizes read the members' whole records, which is worth about 0.1 to 0.2 of the Sharpe ratio. Third, the pool's returns are positively autocorrelated, and a correction for that lowers the annual ratio to about 1.2 or 1.3. These do not add up to a rejection. A pool with a Sharpe ratio near 1.2 after costs and before tax is still a strong result. But they move the expected live ratio well below the record's 1.60.

There are other ways to read the results. The pool's strength from 2000 to 2015, a daily ratio of 1.79, rests on Fed days, football bets and high-yield bonds. Two of those three have weakened since. Fed days fell from 0.92 in that span to 0.50 from 2016, and high-yield bonds from 1.10 to 0.28. The source of Fed days circulated as a working paper in 2011 and was published in 2015. A rough check in its review in this repository finds a mean return of 32 basis points on the statement day from 2011 to 2015, and 5 from 2016 to 2020. The source of football bets, with its account limits, appeared in 2017. McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) find that published predictors of stock returns earn 58% less after publication. So part of the record before 2016 may be returns that have since been traded away. A second reading is that the pool's value is in its small members, which hold little capital and earn a lot for it. If so, the pool's capacity is set by the smallest markets: Kalshi's GDP markets and the named bookmakers.

**What could make it fail.** The capacity of three members is small. Kalshi's GDP markets are thin, and the prediction-market member pays the taker's fee on each order. Bookmakers limit accounts that win, as Kaunitz et al. (2017) report from their own live test. The football member's own paper adds a doubt about its prices: most of its edge comes from named prices above the recorded maximum, which may not be prices that a bettor could take. Crypto timing trades two coins on unregulated venues. A change in the market's rules could end an edge. Kalshi could change its fees or its markets, and the Fed could change how it signals a decision before the statement. A stock crash would again hit four members at once, as in 2020. A result that would refute the use of the pool is this: over a paper trade of several years, a live Sharpe ratio below 0.6, half the ratio with all eight, or a fall of more than 10% against bills. A live ratio below that of a simple mix of its three low-correlation members, at the same risk, would add to that evidence.

**What paper trading must show.** [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) finds that a test of a positive annual Sharpe ratio $S$, at a one-sided 5% level with 80% power, needs about $6.18/S^2$ years. At the monthly ratio of the full run, 1.39, that is 3.2 years. At the monthly ratio from 2016, 1.54, it is 2.6 years, and at that with all eight, 1.12, it is 4.9 years. At the full run's ratio with Lo's correction, 0.93, it is 7.1 years. If the live ratio is half the ratio with all eight, it is 19.7 years. A test of the lead over the best member needs far more. The bootstrap error of the monthly difference from 2016, scaled to one year, is 0.84, so a lead of 0.36 needs about 34 years. A paper trade should run for at least three years. It should check three things. First, the costs, fills and fees of the live trades must stay near the model's, above all in Kalshi's markets and at the bookmakers. Second, each member must trade on its own signal as its spec says. Third, the members' correlations must stay near those of the record, and the pool must lose less than its stock-heavy members in a fall.

## Limitations

- **Tax on gains.** The returns in this paper are before UK tax on gains and dividends. The verdict's check is after it (#3970). In the record of 24 December 2026, the tax lowers the pool's monthly Sharpe ratio over bills from 0.40 to 0.28, which is 1.38 to 0.97 a year. The pool still passes the check. That record also charges price impact (#3492), which lowers the return from 9.25% to 9.22% a year. The tables here give the record before it. The record includes two corrections to the harness's tax on futures (#4000, #4033).
- **Selection on known results.** The thesis chose the eight members from strategies that had passed their own tests on the same years. The DSR counts 100 trials, but it cannot count the strategies that were tried and rejected before those 100 (#1554).
- **The rebuild is not the harness.** The analyses of shares, removals and sizes from the past use a linear rebuild that ignores the pool's scale-down, the netting of trades and the costs of the pool's own rebalancing. It tracks the record with a correlation of 0.96 to 0.98. For sizes from the past only, a run in the harness gives 1.42 where the rebuild gives 1.41 (#3668).
- **The calendar.** The daily Sharpe ratios depend on how the days of each span are counted. We follow the sizes' own rule, but a ratio on $\sqrt{252}$ would be about 17% lower from 2016. The monthly ratios avoid the choice.
- **Lo's correction.** The correction on eleven monthly lags is noisy, and a mean that changes over time biases it upward. We report it on the first lag too, and treat the two as a range.
- **The members' sources.** Two members, crypto timing and company quality, have no paper, and their sources are not reviewed here. Their records are each member's own.
- **A fault in the company quality member.** For some companies, `gross-profitability-sp100` subtracts only a part of the cost from revenue, so it held UnitedHealth, Halliburton and FedEx by an error (#1886). [A revision](../../registry/strategies/gross-profitability-sp100-full-cost.md) subtracts the full cost, and its return on the shared days is 1.5% a year lower, with a t-statistic of −0.9. The pool here keeps the first strategy, because its paper trade is running (#4663). We did not test the pool with the revision.
- **The 1990s.** For nine years the pool is one member at 70% of the capital, with the rest in bills. The full run's ratio thus mixes a one-source pool with an eight-source one.
- **The block length.** The interval and the studentised test both use one block length for each frequency. We did not calibrate it with the algorithm of Ledoit and Wolf (2008), and another length would move the p-values. The two methods agree at the 5% level on every comparison in Table 2.

## Conclusion

Eight strategies from eight sources, at equal risk in one pool of capital, had a Sharpe ratio over bills of 1.60 from 1990 to 2026, after costs and before UK tax, with a largest fall of 7.2%. That earns the verdict "paper trade". The thesis's claim, that the pool beats its best member, holds over the full run, but only against a member that was alone for nine years. From 2016 the pool's lead over its best member is 0.13 on days and 0.36 on months, and the record cannot tell either from zero. The best member changed from span to span, and the pool's value lies in not having to choose it. Its sizes knew the future, which is worth about 0.1 to 0.2 of the ratio. Its returns are autocorrelated, and a correction puts its annual ratio near 1.2 to 1.3. High-yield bonds and futures took a third of the risk after 2016 for a seventh of the return. A paper trade should run for at least three years as a check of costs, signals and correlations, and should expect a ratio near 1.2, not 1.6.

## References

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). *Leverage aversion and risk parity*. Financial Analysts Journal, 68(1), 47–59. [doi.org/10.2469/faj.v68.n1.1](https://doi.org/10.2469/faj.v68.n1.1).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers - and how the online sports betting market is rigged*. arXiv preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Longin, F., & Solnik, B. (2001). *Extreme correlation of international equity markets*. The Journal of Finance, 56(2), 649–676. [doi.org/10.1111/0022-1082.00340](https://doi.org/10.1111/0022-1082.00340).
- Lucca, D. O., & Moench, E. (2015). *The pre-FOMC announcement drift*. Journal of Finance, 70(1), 329–371. [doi.org/10.1111/jofi.12196](https://doi.org/10.1111/jofi.12196).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [Working paper](http://www.thierry-roncalli.com/download/erc.pdf).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Meucci, A. (2009). *Managing diversification*. Risk, 22(5), 74–79. [SSRN 1358533](https://ssrn.com/abstract=1358533).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Wolfers, J., & Zitzewitz, E. (2004). *Prediction markets*. NBER Working Paper 10504. [nber.org/papers/w10504](https://www.nber.org/papers/w10504).

## Appendices

### Reproduce

The backtest and its record come from one run of the portfolio's final rules. An earlier run, in which the prediction-market member never traded because the store lacked its markets' trades (#3576), also gave the verdict "paper trade", with a Sharpe ratio of 1.53:

```bash
uv run python scripts/backtest_portfolios.py --betting eight-sources-equal-risk
```

The results and the figures come from the record and the portfolio's spec alone, with seed 0 for the bootstrap:

```bash
uv run python scripts/eight_sources_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

The study writes `papers/eight-sources-equal-risk/results.jsonl`. Its rows with `kind` set to `record`, `span`, `versus`, `shares`, `drop`, `corr`, `smoothing`, `episode`, `window` and `paper trade` hold every number in the text. The `path` rows hold the monthly wealth of Figure 1. Claude (Anthropic) chose the portfolio's members, wrote its thesis, ran its backtest, and wrote this paper and its study from the record.

### Shares by span

**Table 6.** Each member's share of the rebuilt pool's daily risk and of its mean excess return, in percent.

| Member | 2000–2015 risk | 2000–2015 return | 2016–2026 risk | 2016–2026 return | All eight risk | All eight return |
| --- | --- | --- | --- | --- | --- | --- |
| Crypto timing | 0 | 0 | 19 | 34 | 12 | 18 |
| Prediction markets | 0 | 0 | 6 | 13 | 13 | 39 |
| Football bets | 18 | 23 | 6 | 11 | 6 | 12 |
| Company quality | 5 | 5 | 14 | 10 | 13 | 5 |
| Fed days | 25 | 24 | 11 | 9 | 10 | 18 |
| High-yield bonds | 27 | 30 | 17 | 6 | 13 | −7 |
| Diversified futures | 14 | 12 | 17 | 9 | 19 | −1 |
| Gold | 10 | 6 | 10 | 9 | 13 | 16 |

## Addenda

### 2026-12-31

**The verdict is now *candidate* (#4834).** The evaluator caps a portfolio whose members were chosen by their own records, until its returns after the choice pass the checks on their own (#4253). This portfolio's members were chosen that way, but its specification is older than that rule and did not say so. It now gives the date of the choice, 19 December 2026. No period of the record ends after that date, so the check `member selection` fails. The returns, the DSR and every other check are unchanged, and so are the findings above. The portfolio stays live as a paper trade, by the maintainer's decision.

### 2027-01-01

**The company quality member no longer reads stale filings (#5136).** The rule input `filed` read a company's last value of a field, however old it was. It now gives no value once the field is more than 456 days older than the company's newest balance sheet. `gross-profitability-sp100`, the company quality member, held BKNG, FDX, INTU, SBUX and SLB on a cost of sales from 2017 to 2019. In a rerun at the same date, only that member changes. The portfolio's daily Sharpe ratio over the full run is 1.593, against 1.595, and its largest fall is 6.9%, against 7.1%. The verdict stays *candidate*. The numbers and figures above are from the first run, and no finding depends on a difference of this size.
