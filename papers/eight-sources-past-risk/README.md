# Eight Sources of Return, Sized From the Past: What Hindsight in the Sizes Was Worth

A backtest of a portfolio often sizes each member by the volatility of its whole record, which no investor could have known at the time. We measure what that hindsight was worth in one portfolio of eight strategies, from eight separate sources of return, that share one pool of capital without leverage. A revision of the portfolio sizes each member from its own past only, after a warm-up year in which the member holds Treasury bills. From October 1990 to December 2026, net of costs and before UK tax, the revision earned 8.1% a year with 3.5% volatility and a largest fall of 7.3%. Its Sharpe ratio over bills was 1.42, against 1.60 for the sizes with hindsight, and the evaluator gives both the verdict "paper trade". On daily returns the gap is 0.17, with a 95% interval of 0.07 to 0.28. We pool the same member runs under two further rules, which split that gap. The sizes themselves account for 0.08 of it, and the warm-up year, which is a cost of the rule and not hindsight, for 0.09. High-yield bonds and football bets give most of the loss from the sizes. Both were volatile when their records were short, so the past held them too small in years when they earned well. The hindsight in the sizes was thus real but small. From 2016 the revision has the same Sharpe ratio as its best member, to within a wide error, and the choice of the eight members still rests on known records.

**Status:** Preprint. Work left: #1554 (a family trial count for portfolios, which would deflate the choice of members), #3754 (the paper trade of a pool that sizes its members from their past), #4097 (the studentised p-values of the split's steps).

## Introduction

Weights that depend on risk alone are attractive because they need no forecast of returns. An investor who holds several strategies can divide a target volatility by each strategy's own volatility, and so give each one a similar share of the risk. In a backtest, however, the volatility must come from somewhere. The simplest choice is the whole record, which includes the years after each trade. The result then has look-ahead bias, even when every strategy in it trades only on past data. A test that plants a rule with future data inside a strategy does not find this kind of look-ahead, because the future enters through the portfolio's fixed sizes and not through a signal.

The question for the field is how much such sizes matter. Two arguments point in opposite directions. Volatility persists: Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) find that last month's volatility predicts this month's well. A size from the past should thus be close to a size from the whole record, and the bias should be small. Yet a young strategy has a short past, and its first estimate of volatility can be far from its later one. An investor must also wait for a first estimate, and the strategy earns nothing in the meantime. The size of each effect is an empirical matter.

This paper studies it on one recorded portfolio of this repository, `eight-sources-past-risk`, whose page is [portfolios/eight-sources-past-risk.html](https://open-familyoffice.com/portfolios/eight-sources-past-risk.html). It revises `eight-sources-equal-risk`, which we call the *parent* and which has [its own paper](../eight-sources-equal-risk/README.md). The revision changes the sizes and nothing else. Its recorded backtest has the verdict "paper trade", which lets a portfolio run forward on live data with no money at risk. By the project's rule (#1846), each strategy or portfolio with that verdict gets a paper. The thesis, written before the one test, claimed that most of the parent's Sharpe ratio does not need sizes that know the future. It set a ratio below 0.80, half of the parent's, as the result that would refute the claim.

Our contributions are:

- A test, in the same harness and on the same member runs, of a pool with sizes from the past against the same pool with sizes from the whole record.
- A split of the gap between them into the warm-up year and the sizes themselves, with both orders of the split and a paired bootstrap interval for each step.
- The part of the gap that each of the eight members gives, and the path of each member's size as its record grows.
- The portfolio's results by span, its factor loadings, its members' shares of the risk and the return, and its ratio with each member left out, all from the harness's own pool and not from a linear approximation.
- The length of paper trade that would test the portfolio, and what that paper trade must show.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

The sizing rule is an inverse-volatility rule. Maillard et al. (2010, [review](../../docs/literature/equal-risk-contribution.md)) show that inverse-volatility weights give each asset an equal share of the risk when all correlations are equal. Their backtests estimate the covariance from one year of past daily returns. Asness et al. (2012, [review](../../docs/literature/leverage-aversion-risk-parity.md)) weight asset classes by the inverse of their volatility over the three years up to the month before. They then scale the whole portfolio by one constant, set so that its volatility matches the market's over the whole sample. The relative weights in both studies thus use past data only, but the scale in the second does not. Our rule uses past data only, but on an expanding window, and its target for each member is fixed in advance.

Other work shows how a constant from the whole sample can enter a backtest of volatility scaling. Harvey et al. (2018, [review](../../docs/literature/impact-of-volatility-targeting.md)) scale each day's return by a volatility estimate from earlier days, with a constant set on the whole sample. One constant on a single asset does not change its Sharpe ratio. In a pool, however, eight constants set the members' weights against each other, so they can change the ratio. Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) give a sharper warning. Across 103 equity strategies, they compare a mix of a factor and its volatility-scaled version with the factor alone. When the weights of the mix are built in real time, on an expanding window, the mix has the higher Sharpe ratio in only 45 of the 103. Their rule chooses weights from past means as well as past variances. Ours uses past volatility alone, which is easier to estimate.

DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that optimised portfolios rarely beat equal weights out of sample, because the error in their inputs costs more than the optimisation gains. The gap that we measure is the same kind of cost, for a rule with one input for each member. That volatility persists is the basis of the models that follow Bollerslev (1986, [review](../../docs/literature/bollerslev-garch.md)), in which today's variance depends on past variances and past squared errors. Our expanding window does not model this. It assumes that a member has one level of volatility, which its record slowly shows.

The statistical tests follow the repository's standard sources. The deflated Sharpe ratio is that of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), and the circular block bootstrap is that of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)). Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) gives the factor that annualises a Sharpe ratio under serial correlation. Kaunitz et al. (2017, [review](../../docs/literature/beating-the-bookies.md)), whose rule the football member follows, report that bookmakers limited their accounts. The parent's paper reviews the sources of the other members, and we do not repeat them here.

## Method

**Terms.** A period's *excess return* is the net return less the return of three-month US Treasury bills (FRED series `DTB3`) in that period. The *Sharpe ratio* is the mean excess return over its sample standard deviation, annualised. Our daily and monthly ratios multiply it by $\sqrt{P}$, where $P$ is the number of periods in a year. The *largest fall*, or maximum drawdown, is the largest fall of the compounded wealth from its earlier peak. The *cost model* charges each trade the commission, the spread and any venue fee of the member's own market. The *tax regime* is that of a UK investor, and every return, ratio and fall in this paper is before UK tax on gains and dividends. Only the verdict's check against the benchmark is after that tax. It takes the tax of all the members in one return, as one investor pays it (#3970). Each dividend is net of the tax withheld at source, which is 15% on a US dividend for a UK holder. *Look-ahead bias* is the use of data that were not yet public at the time of a trade. *In-sample* data are data that a rule's author could see when the rule was chosen.

A *paper trade* runs a portfolio forward on live data that it never saw, with no money at risk. The evaluator gives one of three verdicts: rejected, candidate or paper trade. For "paper trade", the harness must catch a planted *look-ahead oracle*, a rule that reads data before they were public. The *deflated Sharpe ratio* (DSR) must be at least 0.95. It lowers the Sharpe ratio for the number of trials, which guards against *data snooping*, the choice of the best of many tests. The StepM test must reject zero alpha at a family-wise error of 10%, and the Sharpe ratio must beat the benchmark's after costs.

**The portfolio.** The pool holds eight strategies, each by its own rules, which the parent's paper gives in full:

- **Crypto timing** (`crypto-dollar-falling`): Bitcoin and Ether while the dollar falls.
- **Prediction markets** (`kalshi-gdp-stock-quarter`): Kalshi's GDP markets after a large move in stocks.
- **Football bets** (`football-odds-dispersion-named-books`): odds above the consensus of bookmakers.
- **Company quality** (`gross-profitability-sp100`): the ten most profitable members of the S&P 100.
- **Fed days** (`pre-fomc-drift-hourly`): the S&P 500 for 24 hours before each Fed statement.
- **High-yield bonds** (`vwehx-lending-standards`): a high-yield fund while banks ease their lending.
- **Diversified futures** (`futures-risk-parity-commodities-vol-target`): a levered book of stock, bond, gold and copper futures.
- **Gold** (`gold-real-yield-shock-exit`): a gold fund, except after a jump in real yields.

A member trades its own positions times its size. The members share one pool of capital with a budget of 1. When their requests sum to more than 1, the pool scales each one down in proportion, and idle capital earns the bill rate. The pool should earn more for its risk than its members do, because they rest on separate sources that move little with each other. Who pays for each source, and who loses to it, is the subject of each member's own page or paper. The sizes only share out the risk.

**The two rules of size.** Let $k_i$ be 2/3 for company quality, futures and gold, which overlap, and 1 for the other five members. The parent's size is

$$
s_i = k_i \, \frac{0.02}{\sigma_i},
$$

where $\sigma_i$ is the annual volatility of member $i$'s excess return over its whole record. The revision's size on day $t$ is

$$
s_{i,t} = k_i \, \frac{0.02}{\sigma_{i,t}},
$$

where $\sigma_{i,t}$ is the annual volatility of the member's daily excess returns from its first position up to the day before day $t$. The size is zero until 365 days after the first position, and we call these days the *warm-up*. The member's share stays in bills during it. A new size takes effect only when it is more than 5% away from the one in use. Each change pays the venue's cost of the money that it moves.

**The split.** The two rules differ in two ways: the revision waits for a year, and it then uses a different size. To separate them, we define two further rules. The *warm-up only* rule uses the parent's size, but zero during the warm-up. The *sizes only* rule uses the revision's size, but the parent's size during the warm-up. Let $S_{\text{par}}$, $S_{\text{warm}}$, $S_{\text{size}}$ and $S_{\text{rev}}$ be the Sharpe ratios of the parent's rule, the two further rules and the revision's rule. The warm-up can be taken out first or last, and the two orders need not agree. We report their mean:

$$
W = \tfrac{1}{2} \left[ (S_{\text{par}} - S_{\text{warm}}) + (S_{\text{size}} - S_{\text{rev}}) \right], \qquad
Z = \tfrac{1}{2} \left[ (S_{\text{par}} - S_{\text{size}}) + (S_{\text{warm}} - S_{\text{rev}}) \right].
$$

The warm-up's part $W$ and the sizes' part $Z$ sum to the gap $S_{\text{par}} - S_{\text{rev}}$. Both further rules read the future. They are diagnostics, and neither can be chosen or traded.

**Data, venue and costs.** The recorded backtest (`backtests/portfolios/eight-sources-past-risk.json`) has 63,069 periods from 2 October 1990 to 19 December 2026. Most are hourly, because three members trade on hourly bars. We compound them to 11,398 days and 435 months. The members start at different times, from high-yield bonds in 1990 to prediction markets in July 2021. Each member's data, venue and costs are those of its own page. The search states 101 trials: the 100 strategies from which the parent's thesis chose its eight, and this revision.

**One set of runs.** The harness ran each member once, at the time of the record, and we pool those same runs under all four rules with the harness's own code. The scale-down of the pool and the cost of each change of size are thus in every number. The replay gives the revision's recorded return in each of its 63,069 periods, to the rounding of the record. It gives the parent's recorded return to within 0.0002 percentage point in 99.5% of the periods, and the two series have a correlation of 0.9999. The parent's record was made from an earlier state of the data. Where we compare the two rules, both use the replay.

**The calendar and the spans.** Crypto and football trade at weekends, so the days in a year rise from about 253 in the 1990s to 365 from 2016. We annualise each daily ratio by the days that its span holds in a year, and we report monthly ratios beside the daily ones. The record annualises by its own periods, and it also adjusts for the first autocorrelation, as Lo (2002) does. Its ratio on that basis is 1.42, and ours on days is 1.43. Its volatility is 3.5% on its own periods and 3.6% on days. The *full run* is 1990 to 2026. The other spans are 1990 to 1999, 2000 to 2015, 2016 to 2026, and *with all eight*, from 2 July 2021.

**The tests.** Each comparison of two pools on the same days uses a paired circular block bootstrap with 5,000 draws and seed 0, in blocks of 63 days or 6 months. It gives a 95% percentile interval for the difference of the Sharpe ratios, and the share of draws in which the difference is at most zero. The studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) gives a two-sided p-value for the same difference, with 4,999 draws in the same blocks. We run that test on the recorded returns of the two portfolios and of their members. It does not cover the two steps of the split, whose pools are in no record. The factor loadings come from a regression of the daily excess return on the five Fama–French factors and momentum, as the harness runs it for every strategy, with Newey–West errors. Lo's correction reads the first eleven monthly autocorrelations.

**Figures.** Figure 3 moves, because its argument is about how each size changes as its member's record grows.

## Does the pool pass without hindsight in its sizes?

The revision passes each gate of the verdict "paper trade". The harness caught its planted look-ahead oracle. The DSR is 1.000 over 101 trials, against the level of 0.95, and StepM rejects zero alpha at a family-wise error of 10%. The largest fall, 7.3%, is far under the cap of 50%. The mean gross exposure is 62.1%, and the pool scaled its members down in 5.6% of the periods. The thesis set a ratio of 0.80 as the level that would refute it. The recorded ratio is 1.42, so the claim holds: the pool keeps about nine-tenths of the parent's ratio with no knowledge of the future in its sizes.

The football member fails two checks that do not gate the verdict of a portfolio. Its forecasts are worse than the closing odds by the log score, 1.0135 against 1.0095, and by the Brier score, 0.6073 against 0.6047. It earns from the prices that it takes, which beat the closing line by 10.0% on average over 341 bets. The parent has the same two failures, because the member is the same.

Table 1 gives the results by span, and Figure 1 the path. The daily ratio is 1.43 over the full run, 1.60 from 2000 to 2015, 1.52 from 2016 and 1.00 with all eight. The ratio falls below the parent's on every span, but the largest falls are close to the parent's. The thesis expected a slightly deeper fall, because a young strategy can have a calm first year and then too large a size. The fall is deeper by 0.1 percentage point. At the end of the record, in December 2026, the revision is 5.4% and the parent 5.5% below its month-end peak. For the parent this is the worst month-end fall of the record, and for the revision only July and September 2002 were worse, at 5.6% and 5.5%.

**Table 1.** Net results by span, after costs and before UK tax, with the sizes from the past (the revision) and the sizes from the whole record (the parent). The volatility, the daily ratio and the largest fall are on daily returns.

| Span | A year, revision | Volatility, revision | Sharpe ratio, revision | Sharpe ratio, parent | Monthly ratio, revision | Monthly ratio, parent | Largest fall, revision | Largest fall, parent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Full run | +8.1% | 3.6% | 1.43 | 1.60 | 1.23 | 1.39 | 7.3% | 7.2% |
| 1990 to 1999 | +6.6% | 1.4% | 1.19 | 1.41 | 0.83 | 1.05 | 3.4% | 3.2% |
| 2000 to 2015 | +7.9% | 3.7% | 1.60 | 1.80 | 1.30 | 1.50 | 7.2% | 6.6% |
| 2016 to 2026 | +9.8% | 4.7% | 1.52 | 1.61 | 1.44 | 1.52 | 7.3% | 7.2% |
| With all eight | +8.6% | 4.7% | 1.00 | 1.18 | 0.94 | 1.09 | 5.9% | 6.0% |

![Figure 1: growth of 1 and fall from peak for the pool with sizes from the past, the parent and bills](media/wealth.svg)

**Figure 1.** Month-end growth of 1 on a log scale (top) and fall from peak (bottom), net, from October 1990 to December 2026. The two pools hold the same eight members and differ only in the sizes.

## What was the hindsight worth?

The gap between the two rules is 0.17 of Sharpe ratio on days over the full run, with a 95% interval of 0.07 to 0.28. On months it is 0.16, with an interval of 0.06 to 0.27. On the two recorded portfolios, whose gaps are within 0.02 of these, the studentised p-value is 0.002 on days and 0.010 on months. It is 0.04 on both from 2000 to 2015, and at least 0.08 on the other three spans. With all eight members it is 0.16 on days, although the interval excludes zero, so the gap on that span is not clear. Table 2 splits the gap. The sizes' part is 0.08 on days and 0.06 on months. The warm-up's part is 0.09 and 0.10. Less than half of the gap is thus hindsight in the strict sense, the use of a volatility that was not yet known.

**Table 2.** The split of the gap in the daily Sharpe ratio. Each interval is the 95% paired bootstrap interval of one order of the split. The last column is the gap on months.

| Span | Gap | Warm-up's part | Sizes' part | Sizes taken out first | Sizes taken out last | Gap, monthly |
| --- | --- | --- | --- | --- | --- | --- |
| Full run | 0.17 (0.07 to 0.28) | 0.09 | 0.08 | 0.07 (0.01 to 0.12) | 0.09 (0.04 to 0.14) | 0.16 |
| 1990 to 1999 | 0.22 (−0.28 to 0.67) | 0.08 | 0.14 | 0.13 (0.02 to 0.24) | 0.15 (0.01 to 0.27) | 0.22 |
| 2000 to 2015 | 0.21 (0.03 to 0.37) | 0.12 | 0.08 | 0.06 (−0.04 to 0.16) | 0.10 (−0.01 to 0.20) | 0.20 |
| 2016 to 2026 | 0.09 (−0.04 to 0.23) | 0.04 | 0.06 | 0.04 (−0.02 to 0.09) | 0.07 (0.02 to 0.12) | 0.08 |
| With all eight | 0.18 (0.04 to 0.37) | 0.14 | 0.04 | 0.04 (0.01 to 0.08) | 0.04 (0.01 to 0.08) | 0.15 |

![Figure 2: the part of the gap from the warm-up year and from the sizes, by span](media/split.svg)

**Figure 2.** The gap in the daily Sharpe ratio between the parent's sizes and the sizes from the past, in two parts, on five spans. Each part is the mean of the two orders in which the warm-up and the sizes can be taken out.

The sizes' part is small but unlikely to be zero. Over the full run, both orders of the split give an interval above zero: 0.01 to 0.12 when the sizes are taken out first, and 0.04 to 0.14 when they are taken out last. The warm-up's part is less certain, although it is as large. Its interval is −0.01 to 0.18 in one order and 0.02 to 0.20 in the other. This is to be expected. The sizes differ from the parent's on many days, whereas the warm-up removes one year for each member, so its effect depends on what eight single years happened to bring.

Those single years were good ones. At the parent's sizes, the eight members together earned 22.0% of the pool's capital over bills in their warm-up years. In an average later year they earned 12.3%. Fed days earned 4.9% in its first year against 0.9% in an average later year, football bets 4.5% against 1.7%, high-yield bonds 4.3% against 1.8%, and prediction markets 4.3% against 2.0%. Part of the warm-up's cost is therefore specific to these years. There are two explanations, and eight years cannot separate them. The first is chance: the first-year return of no member is more than two standard deviations above its later mean. The second is that the edges were stronger when the records began, which the choice of members with strong records would favour. With typical first years, the warm-up would have cost less.

The cost of changing the sizes is negligible. The revision changed a size 115 times in 36 years. With each member's entry after its warm-up, these changes cost 0.4% of the pool's capital in total. The band of 5% keeps them few, because without it a member could change its size each day.

## Which members lose, and why?

The loss from the sizes comes from two members, and more from sizes that were too small than from sizes that were too large. Figure 3 shows each member's size from the past as a multiple of its size from the whole record. The first sizes are far apart: football bets start at 0.59 of the parent's size and high-yield bonds at 0.69, while gold and crypto timing start at 1.47 and 1.50. By the end, each size is within 6% of the parent's, as it must be, because the two windows then hold almost the same days. The speed differs between members. Diversified futures is never more than 14% away, because its own rule already targets a constant volatility. Football bets stays below the parent's size for 20 years.

![Figure 3: each member's size from its past over its size from its whole record, by years since its first size](media/sizes.svg)

**Figure 3.** Each member's size from its past over its size from its whole record, at each month's end, on a log scale, by the years since the member's first size. The figure builds up from the first year to all years. The line at 1 is the size with hindsight.

Figure 4 and Table 3 give the cost, by taking the hindsight from one member at a time while the other seven keep the parent's sizes. The falls sum to 0.18, close to the gap of 0.17 for all members together, so the members' effects nearly add. High-yield bonds gives 0.060 and football bets 0.050, which is 60% of the sum. For both, the larger part comes from the sizes: 0.039 and 0.028. The past held football bets too small for its whole record, at 0.5 to 0.6 of the parent's size from 2007 to 2010, when it earned well. High-yield bonds erred on both sides. Its size was too small until 1995, in its good first years, and then up to 19% too large until a volatile 2001. Keeping only the sizes that were too small costs 0.025, and keeping only those that were too large costs 0.014. Fed days gives 0.030 and prediction markets 0.026, and for both almost all of it is the warm-up.

**Table 3.** The fall in the pool's daily Sharpe ratio over the full run when one member loses its hindsight, in all and for each part of the rule alone. The first and last sizes are multiples of the parent's. A negative fall is a gain.

| Member | First size from the past | First | Last | Changes of size | Fall, both | Fall, warm-up only | Fall, sizes only |
| --- | --- | --- | --- | --- | --- | --- | --- |
| High-yield bonds | Oct 1991 | 0.69 | 0.96 | 15 | 0.060 | 0.021 | 0.039 |
| Fed days | Jan 2001 | 1.01 | 0.97 | 18 | 0.030 | 0.030 | 0.000 |
| Diversified futures | Sep 2002 | 1.03 | 1.01 | 4 | 0.009 | 0.006 | 0.003 |
| Gold | Nov 2005 | 1.47 | 1.05 | 17 | 0.000 | 0.004 | −0.008 |
| Football bets | Aug 2006 | 0.59 | 0.98 | 16 | 0.050 | 0.021 | 0.028 |
| Company quality | Jan 2011 | 1.01 | 1.01 | 11 | 0.000 | −0.006 | 0.006 |
| Crypto timing | Apr 2017 | 1.50 | 0.94 | 20 | 0.007 | −0.014 | 0.003 |
| Prediction markets | Jul 2022 | 0.75 | 1.00 | 14 | 0.026 | 0.022 | 0.003 |

![Figure 4: the fall in the pool's Sharpe ratio when one member at a time is sized from its past](media/swaps.svg)

**Figure 4.** The fall in the pool's daily Sharpe ratio over the full run when one member is sized from its past only, with its warm-up year, and the other seven keep the parent's sizes.

This differs from a reading in the parent's paper, which suggested that the loss comes from members whose volatility rose, so that their early sizes were too large. Gold and crypto timing did start with too large a size, but within a year both were below the parent's, and they cost the pool almost nothing. The more expensive error was the opposite one. Over the eight members, the sizes that were too small cost 0.049 in sum, and those that were too large 0.024. A member that starts in a turbulent time is held too small for years, because an expanding window forgets nothing. A rolling window would forget, but its length would be one more parameter to choose, and we did not try one.

## Does the pool beat its best member?

The parent's thesis was that the pool beats its best member. The revision weakens that case further. Over the full run it leads high-yield bonds, the best member on that span, by 0.49 on days, with an interval of 0.13 to 0.84 ($p = 0.004$). That member was alone in the revision's pool for about ten years, so this comparison says little. From 2016 the best member is crypto timing, with a ratio of 1.49. The revision leads it by 0.03, with an interval of −0.55 to +0.67, and by 0.27 on months, with an interval of −0.20 to +0.77. With all eight, it trails prediction markets by 0.14 on days, with an interval of −0.96 to +0.71. The studentised p-values on the two later spans run from 0.32 to 0.91. The record cannot tell the pool from its best member on either of them.

The case for the pool is that its best member was not known in advance. From 2016 crypto timing had a ratio of 1.49 and high-yield bonds 0.28. From July 2021 the same two had 0.66 and −0.27, while prediction markets had 1.13. The pool held 1.00 over those years with no choice among them. The members themselves, however, were chosen with these years known, and no rule of size can remove that.

## Where do the risk and the return come from?

The pool combines well because most of its sources move apart, which the parent's paper measures at a mean correlation of 0.10 between members. Table 4 gives each member's share of the revision's risk and return. From 2016, crypto timing gives 32% of the return for 16% of the risk. Prediction markets, football bets and Fed days give 29% of the return for 15% of the risk. Diversified futures takes the most risk, 20%, for 10% of the return, and high-yield bonds takes 18% for 7%. With all eight, those last two take 36% of the risk and earn less than bills. Without futures, the ratio from 2016 would be 1.68, and without high-yield bonds 1.61, against 1.52 with both. Without crypto timing it would be 1.14.

**Table 4.** Each member's share of the pool's daily risk and of its mean excess return, in percent, and the pool's daily Sharpe ratio without that member. The pool's ratio with all members is 1.52 from 2016 and 1.00 with all eight.

| Member | Risk from 2016 | Return from 2016 | Ratio without it from 2016 | Risk with all eight | Return with all eight | Ratio without it with all eight |
| --- | --- | --- | --- | --- | --- | --- |
| Crypto timing | 16 | 32 | 1.14 | 10 | 22 | 0.84 |
| Prediction markets | 5 | 9 | 1.39 | 10 | 28 | 0.70 |
| Football bets | 6 | 11 | 1.40 | 7 | 14 | 0.89 |
| Company quality | 19 | 12 | 1.55 | 16 | 5 | 1.04 |
| Fed days | 4 | 9 | 1.42 | 5 | 20 | 0.83 |
| High-yield bonds | 18 | 7 | 1.61 | 14 | −7 | 1.10 |
| Diversified futures | 20 | 10 | 1.68 | 22 | −2 | 1.20 |
| Gold | 12 | 11 | 1.48 | 16 | 20 | 0.87 |

The stock factors explain part of the risk and little of the return. On the five Fama–French factors and momentum, over the full run, the loading on the market is 0.09 ($t = 13.4$), and the factors explain 19% of the variance. The alpha is 4.3% a year ($t = 6.8$). From 2016, when company quality takes 19% of the risk against 5% from 2000 to 2015, the market loading rises to 0.16 and the factors explain 40% of the variance, with an alpha of 5.6% a year ($t = 4.7$). The pool is thus not market-neutral, and it became more exposed to stocks as it grew.

The two crises show that exposure. From 17 February to 23 March 2020, the pool returned −5.5%, and it fell 7.3% against bills at worst. Company quality took 3.0 percentage points, and futures and crypto timing 1.3 and 1.2. The parent returned −5.2%. From September 2008 to March 2009, the revision returned +11.7% and the parent +14.4%. Company quality and crypto timing had not yet started, and Fed days gave 8.0 points. The difference between the two pools is mostly football bets, which gave the revision 2.7 points. At 0.22, the parent's size for football bets was much larger than the size from the past.

## Discussion

The hindsight in the sizes is worth about 0.08 of Sharpe ratio in this pool, which is a twentieth of the parent's ratio. The parent's paper put the cost at 0.1 to 0.2, with the warm-up included, on a linear approximation of the pool. The harness agrees with the total, and the split shows that about half of it is the price of waiting, in years that happened to be good. The two parts call for different responses. Hindsight in the sizes is an error of a backtest, and the cure is to size from the past. A warm-up is a choice. An investor could shorten it, at the price of a worse first estimate, or start a new member at a small fixed size. Each of these is a new rule, and testing it on these years would be a new trial.

Neither part should recur in full in a live version of this pool. All eight members have passed their warm-up, and each size from the past is now within 6% of the size from the whole record. A live pool that starts today thus has almost the same sizes under either rule. The record of the revision is nevertheless the better guide to what such a pool would earn, for two reasons. It shows what an investor with this rule would have had. And a future member, or a present member whose volatility changes, would bring the same costs again.

Other explanations of the result deserve weight. The loss from the sizes rests on two members. A size that is wrong is not always wrong in the costly direction: the past sizes of gold gained 0.008. In another set of strategies the gap could be smaller, or have the other sign. It is evidence about these eight members, not a law about hindsight. A second point is that Cederburg et al. (2020) find a larger failure of real-time weights. Our weaker result is consistent with the simpler input, because the rule estimates a volatility and no mean, but we did not test their rule here.

The pool's returns are also autocorrelated. Lo's correction on eleven monthly lags lowers the revision's monthly ratio from 1.23 to 0.82 over the full run, and from 1.44 to 1.16 from 2016. The parent's paper discusses the two readings, stale bond prices and a mean that changes between eras. Both apply here unchanged, because the members are the same.

**What could make it fail.** The capacity of three members is small. Kalshi's GDP markets are thin, bookmakers limit accounts that win (Kaunitz et al., 2017), and the football member's prices may not be prices that a bettor could take. A change in a market's rules, such as Kalshi's fees or the Fed's way of announcing decisions, could end an edge. Crowding could do the same to Fed days, whose ratio fell from 0.92 before 2016 to 0.50 after it. McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) find that published predictors of stock returns earn 58% less after publication. A fall in stocks would hit company quality, futures and crypto together, as in 2020. The sizing rule adds one risk of its own: after a long calm record, an expanding window reacts slowly to a rise in volatility, so a member can stay too large for years. A live ratio below 0.5 over several years, which is half the ratio with all eight, or a fall of more than 10% against bills, would refute the use of the pool.

**What paper trading must show.** [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) finds that a test of a positive annual Sharpe ratio $S$, at a one-sided 5% level with 80% power, needs about $6.18/S^2$ years. At the monthly ratio of the full run, 1.23, that is 4.1 years. It is 3.0 years at the ratio from 2016 and 7.0 years at that with all eight. At the full run's ratio with Lo's correction, 0.82, it is 9.1 years, and at half the ratio with all eight it is 28 years. A test of the gap between the two rules would need about 26 years, so a paper trade cannot settle which rule is better. A paper trade should run for at least three years, the shortest of these lengths, and should check three things. The costs and fills must stay near the model's, above all at Kalshi and the bookmakers. Each member must trade on its own signal. And each member's live volatility must stay near the volatility that its size assumes, which is the one claim that this rule of size adds. The project cannot run this paper trade yet, because a paper record is too short to size from (#3754). Until then the project paper trades the parent. The record of the revision is the fairer benchmark for it, because an investor could have earned that record.

## Limitations

- **Tax on gains.** The returns in this paper are before UK tax on gains and dividends. The verdict's check is after it (#3970). In the record of 24 December 2026, the tax lowers the pool's monthly Sharpe ratio over bills from 0.35 to 0.25, which is 1.23 to 0.86 a year. The pool still passes the check. The record includes two corrections to the harness's tax on futures (#4000, #4033).
- **The choice of members.** The thesis chose the eight from strategies that had passed their own tests on the same years. Sizes from the past do not change that. The DSR counts 101 trials but not the strategies rejected before them (#1554).
- **The target and the shares have some hindsight.** The target of 2% and the share of two-thirds for three members come from the parent, whose author knew the records. They are round numbers, but they were not set in 1990.
- **One set of members.** The split rests on eight members and eight warm-up years. The bootstrap resamples days, not members, so its intervals do not show how the split would vary across other pools.
- **The order of the split.** The mean of two orders is a convention. The two orders differ by 0.03 on days over the full run, which is small beside the intervals.
- **One warm-up and one window.** We tested a warm-up of 365 days and an expanding window only, because each other choice would be a new trial.
- **The steps of the split.** The two steps in Table 2 have percentile intervals only. Ledoit and Wolf (2008) did not test a percentile interval, and the studentised test is less sure of the whole gap with all eight members. The intervals near zero in Table 2 should be read with that in mind. The block length is fixed and not calibrated.
- **A fault in the company quality member.** For some companies, `gross-profitability-sp100` subtracts only a part of the cost from revenue, so it held UnitedHealth, Halliburton and FedEx by an error (#1886). [A revision](../../registry/strategies/gross-profitability-sp100-full-cost.md) subtracts the full cost, and its return on the shared days is 1.5% a year lower, with a t-statistic of −0.9. The pool here keeps the first strategy. We did not test the pool with the revision.
- **The 1990s.** For about ten years the pool is one member, so the full run mixes a one-source pool with an eight-source one.

## Conclusion

A pool of eight strategies, each sized from its own past volatility only, had a Sharpe ratio over bills of 1.42 from 1990 to 2026, after costs and before UK tax, with a largest fall of 7.3%. The same pool with sizes from the whole record had 1.60. About half of the gap, 0.08 on daily returns, is hindsight in the sizes, and the rest is the year that each member waits for its first estimate. The loss from the sizes comes mainly from two members, high-yield bonds and football bets, and mostly from years in which the past held them too small. The thesis holds: most of the parent's ratio does not need sizes that know the future. The larger questions about the pool remain. Its lead over its best member cannot be told from zero after 2016, and its members were chosen with their records known. The record of the revision is the fairer benchmark for a live pool, because an investor could have earned it. The gap does not forecast the live ratio, because neither cost should recur in full.

## References

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). *Leverage aversion and risk parity*. Financial Analysts Journal, 68(1), 47–59. [doi.org/10.2469/faj.v68.n1.1](https://doi.org/10.2469/faj.v68.n1.1).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Bollerslev, T. (1986). *Generalized autoregressive conditional heteroskedasticity*. Journal of Econometrics, 31(3), 307–327. [doi.org/10.1016/0304-4076(86)90063-1](https://doi.org/10.1016/0304-4076%2886%2990063-1).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers - and how the online sports betting market is rigged*. arXiv preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [Working paper](http://www.thierry-roncalli.com/download/erc.pdf).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).

## Appendices

### Reproduce

The backtest had one run. The study replays its members from a local store that holds every member's series, at the time of the record, and stops if the replay does not give the record. The default store is the one that `--pull` fills, and the match tables and Kalshi's trades must be copied into it:

```bash
uv run python scripts/backtest_portfolios.py --betting eight-sources-past-risk --as-of record
uv run python scripts/past_risk_study.py --store <the store>
uv run python scripts/paper_figures.py
uv run pytest tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

The study writes `papers/eight-sources-past-risk/results.jsonl`, with seed 0 for each bootstrap. The rules of size are in `scripts/past_risk_pool.py`. The rows with `kind` set to `split`, `swap`, `size` and `first year` hold the split and the members' parts, and the `path` rows the monthly wealth of Figure 1. The `recorded gap` rows hold the test of the two recorded portfolios. Claude (Anthropic) wrote the portfolio's thesis, ran its backtest, and wrote this paper and its study.

## Addenda

### 2026-12-31

**The verdict is now *candidate* (#4834).** The evaluator caps a portfolio whose members were chosen by their own records, until its returns after the choice pass the checks on their own (#4253). The eight members were chosen that way, but the specifications of this portfolio and its parent are older than that rule and did not say so. Both now give the date of the choice, 19 December 2026, and both are candidates. No period of either record ends after that date. The returns, the DSR and every other check are unchanged, and so are the findings above.

### 2027-01-01

**The company quality member no longer reads stale filings (#5136).** The rule input `filed` read a company's last value of a field, however old it was. It now gives no value once the field is more than 456 days older than the company's newest balance sheet. `gross-profitability-sp100`, the company quality member, held BKNG, FDX, INTU, SBUX and SLB on a cost of sales from 2017 to 2019. In a rerun at the same date, only that member changes. The portfolio's daily Sharpe ratio over the full run is 1.414, against 1.416. The parent's is 1.593, against 1.595, so the gap between the two stays 0.18. Both verdicts stay *candidate*. The numbers and figures above are from the first run.
