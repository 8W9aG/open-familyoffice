# Four Sources in One Pool: Why a Portfolio Passed Its Test and Failed Its Claim

A portfolio can pass a test of evidence and still miss what its author claimed for it. We study one that did both. It holds a commodity index, a trend rule on futures, a platinum rule and bets on football teams that fight relegation, each sized to the same volatility from its own past, in one pool of capital without leverage. From November 1997 to December 2026, net of costs and before UK tax, it earned 4.0% a year against 2.2% for Treasury bills, with a largest fall of 14.6%. Its Sharpe ratio over bills was 0.40. The evaluator gives it the verdict "paper trade", but its thesis claimed a ratio above 0.50 and expected 0.57. We replay the members and split the shortfall on daily returns. Correlations that the thesis took as zero give about two-thirds of it. Most of the rest comes from the years before trend and platinum joined. The commodity index and the trend rule move together mostly because both hold gold, copper and corn, but that overlap costs the pool little. The larger cost is two members that earn almost nothing. Trend and platinum alone had a ratio of 0.62, which is 0.21 above the pool's, with a 95% interval of 0.05 to 0.37. The index and the bets alone had 0.00. The thesis added trend and platinum because their records were good, so the pool's whole excess return rests on a choice with hindsight. After June 2021 the pool's ratio fell from 0.80 to 0.23, because the bets and the trend rule both earned less, but the record is too short to show that the fall is more than chance.

**Status:** Preprint. Work left: #1554 (a family trial count for portfolios), #2216 and #1499 (the reviews of two members' sources), #3754 (the paper trade of such a pool).

## Introduction

Diversification is often described as the one gain that costs nothing. If several strategies earn a little and move apart, a mix of them has a higher Sharpe ratio than any of them has alone. For $n$ strategies of equal risk with no correlation, the ratio of the mix is the mean of their ratios times $\sqrt{n}$. The argument is correct, but it has two conditions. The strategies must be independent, and each one must earn enough to pay for the risk that it adds. A portfolio's author can easily assume the first and overlook the second.

The question for the field is how far these two conditions fail in practice, and whether a statistical test would notice. A test of evidence asks whether a portfolio's return could be luck. It does not ask whether each member belongs there. A mix of two good strategies and two poor ones can pass such a test on the strength of the good ones, although the poor ones made it worse.

This paper studies the question on one recorded portfolio of this repository, `futures-monthly-commodity-trend-relegation-pool`, whose page is [portfolios/futures-monthly-commodity-trend-relegation-pool.html](https://open-familyoffice.com/portfolios/futures-monthly-commodity-trend-relegation-pool.html). Its thesis was written before its one test. It claimed that the commodity premium, which loses to bills on its own after costs, sits in a mix whose Sharpe ratio is above 0.50. The recorded ratio is 0.40, so the claim is refuted. The evaluator nevertheless gave the verdict "paper trade", which lets a portfolio run forward on live data with no money at risk. By the project's rule (#1846), each strategy or portfolio with that verdict gets a paper.

Our contributions are:

- A split of the gap between the expected and the measured Sharpe ratio into the members' own ratios, their unequal risk and their correlations.
- A measure of what each member adds or takes away, from the harness's own pool run on every mix of the four members.
- A test of the overlap between the commodity index and the trend rule, with the shared contracts removed from each.
- An account of the fall after June 2021 by member, with an interval that shows how little five years can say.
- A measure of how much of the result rests on the choice of two members whose records were known.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

Each member rests on its own source. Gorton and Rouwenhorst (2006, [review](../../docs/literature/commodity-futures-facts.md)) report that an equal-weighted index of commodity futures earned 5.23% a year over bills from 1959 to 2004, with a Sharpe ratio of 0.43 before costs. The member's thesis explains the premium as insurance: producers sell futures below the price they expect, and the buyer earns the difference. The review also covers the authors' later check, which found 3.67% a year from 2005 to 2014 with a $t$-statistic of 0.76. Our index member agrees with the weaker picture. Its sized ratio is 0.44 to 2006 and 0.10 after it.

Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) find that a futures contract's return over the past twelve months predicts its return in the next month in 58 markets. Their diversified factor has a gross Sharpe ratio above 1. Huang et al. (2020, [review](../../docs/literature/time-series-momentum-is-it-there.md)) dispute the effect. They find that a rule that holds assets with a positive past mean earns about as much. The trend member here is long only and holds eight contracts, so it cannot separate the two accounts. Its gain may come from holding assets that rose over the sample.

The platinum member reads the ratio of the gold price to the platinum price, which its thesis takes from Huang and Kilic (2019). We could not read that paper, and its review is open (#2216), so we make no claim about its findings. The relegation member rests on Elaad et al. (2018). We read their working paper of June 2017, and not the published article. It studies 827 last-round matches in 75 countries in which one team was in danger of relegation and the other had little at stake. The team in danger got the result that it needed in 61.9% of them, against 27.1% in its other matches with the same opponent. The authors study how this gap grows with a country's perceived corruption, whereas the member's thesis reads it as effort or favours. The comparison is between two kinds of match, not between a result and a price, and the paper does not test betting odds. The member's own test found that the odds already hold most of the effect.

The mix belongs to the literature on diversification by risk. Maillard et al. (2010, [review](../../docs/literature/equal-risk-contribution.md)) show that weights inverse to volatility give equal shares of the risk when all correlations are equal. Their rule concerns risk alone and gives no reason to hold an asset that earns nothing. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find that equal weights are hard to beat out of sample, because the error in estimated means costs more than optimisation gains. This is a warning against our own comparison: the better mix that we find was found after the fact. McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) find that published predictors of stock returns earn 58% less after publication, which is a warning by analogy, because no member here is such a predictor.

## Method

**Terms.** A period's *excess return* is the net return less the return of three-month US Treasury bills (FRED series `DTB3`). The *Sharpe ratio* is the mean excess return over its sample standard deviation, annualised by $\sqrt{P}$, where $P$ is the number of periods in a year. The *largest fall*, or maximum drawdown, is the largest fall of the compounded wealth from its earlier peak. The *cost model* charges each trade the commission, the spread and any venue fee of the member's own market. The *tax regime* is that of a UK investor, and every return, ratio and fall in this paper is before UK tax on gains. Only the verdict's check against the benchmark is after that tax. It takes the tax of all the members in one return, as one investor pays it (#3970). *Look-ahead bias* is the use of data that were not yet public at the time of a trade.

A *paper trade* runs a portfolio forward on live data that it never saw, with no money at risk. The evaluator gives one of three verdicts: rejected, candidate or paper trade. For "paper trade", the harness must catch a planted *look-ahead oracle*, a rule that reads data before they were public. The *deflated Sharpe ratio* (DSR) must be at least 0.95. This is the probability that the true ratio is above what the best of the counted trials would show by luck (Bailey & López de Prado, 2014, [review](../../docs/literature/deflated-sharpe-ratio.md)). With one trial, it is the probability that the true ratio is above zero. The StepM test must reject zero alpha at a family-wise error of 10%. The Sharpe ratio must also beat the benchmark's after costs, the largest fall must be at most 50%, and the mean gross exposure must be at least 1%.

**The portfolio.** The pool holds four strategies, each by its own rules:

- **Commodity index** (`commodity-futures-equal-weight-index`): 15 commodity futures, long at all times in equal shares, rebalanced each month. The claim is that hedgers pay for insurance.
- **Trend** (`time-series-momentum-futures-slots`): eight futures on stocks, bonds, the euro, gold, copper and corn. Each month a contract with a positive return over 252 weekdays fills its own slot of one eighth of capital, and an empty slot earns bills. Those who sell into a trend that continues lose to it.
- **Platinum** (`platinum-cheap-against-gold`): platinum futures in each month that starts with the ratio of gold to platinum above its three-year mean, and bills otherwise. Those who sell platinum when it is cheap against gold lose to it.
- **Relegation bets** (`football-relegation-sensitive-games`): a bet on a team in danger of relegation on the last day, against an opponent with nothing at stake, in four leagues of Spain, Italy and England. Bookmakers whose odds miss the difference in motive would lose to it.

The thesis's reason for the mix is that the four earn at different times. A random draw suggested three strategies. The thesis kept the index and the bets, and left out an hourly rule on a cryptocurrency, because of its horizon and its recorded drawdown of 99%. It added trend and platinum because their records passed the project's test for a shared pool. All four records were thus known.

**The sizes.** Member $i$ has the size

$$
s_{i,t} = \frac{0.02}{\sigma_{i,t}},
$$

where $\sigma_{i,t}$ is the annual volatility of its daily excess returns from its first position up to the day before day $t$. The size is zero until 365 days after the first position. A new size takes effect only when it is more than 5% away from the one in use. [An earlier paper](../eight-sources-past-risk/README.md) studies this rule on another pool. The members share capital of 1, and idle capital earns the bill rate. The members never asked for more than the pool held, so the pool's excess return is the sum of the members' sized excess returns, less the cost of each change of size. Those costs sum to 0.3% of capital over 29 years.

**Data, venue and costs.** The recorded backtest has 12,170 periods from 4 November 1997 to 17 December 2026, and one trial. Futures prices are Yahoo Finance's continuous front-month series, back-adjusted by ratio at each roll, with each roll charged. Odds and results are those of football-data.co.uk. The members join as their records allow: the index in November 1998, the bets in May 2002, trend in September 2002 and platinum in January 2007. The portfolio's page gave 2005 as the first year with all four, which is wrong, because the platinum rule took its first position only in January 2006, and then waited for its first size. We corrected the page.

**One set of runs.** We ran each member once, at the time of the record, and pooled those runs with the harness's own code. The replay gives the recorded return in 12,168 of the 12,170 periods, to the rounding of the record. The last two days differ by less than 0.0006 percentage point. Every smaller pool uses the same runs and the same sizes, and the capital of a member left out stays in bills.

**The split of the gap.** Let $S_i$ be member $i$'s Sharpe ratio in the pool, $v_i$ the volatility of its sized return and $C$ the matrix of correlations. The ratio of the pool is then

$$
S = \frac{\sum_i v_i S_i}{\sqrt{\sum_i \sum_j v_i v_j C_{ij}}}.
$$

The thesis used the members' ratios in their own records (0.15, 0.66, 0.43 and −0.11), equal volatilities and no correlation, which gives 0.565. We swap each of the three inputs for its measured value. The effect of a swap depends on the order, so we report the mean over the six orders.

**Spans and tests.** The *full run* is 1997 to 2026, and the span *with all four* starts on 5 January 2007. We compound the returns to 9,532 days and 350 months, and annualise each daily ratio by the days that its span holds in a year. On days the pool's ratio is 0.41, against 0.40 on the record's own periods. Each comparison of two pools uses a paired circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 5,000 draws and seed 0, in blocks of 63 days or 6 months, and gives a 95% percentile interval. The studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) gives a two-sided p-value for the same difference, with 4,999 draws in the same blocks. Factor loadings come from the harness's regression on the five Fama–French factors and momentum. Figure 4 moves, because its argument is about how each member's part grew.

## Why does it pass, and why does the claim fail?

The portfolio passes each gate of the verdict. The DSR is 0.985 over one trial, against the level of 0.95, and the largest fall of 14.6% is far under the cap. The claim fails because it asked for more. With one trial, the DSR tests only whether the true ratio is above zero, and 29 years make that test easy to pass. If returns were normal and independent, a ratio of about 0.305 would be enough over such a span, because $0.305 \times \sqrt{29.1}$ is 1.645, the 5% point of a one-sided test. The thesis asked for 0.50. A ratio of 0.40 lies between the two levels.

The evidence is also weaker than the DSR suggests, for two reasons. First, the pool holds all four members only from 2007. On that span the same probability is 0.957, and from 2016 it is 0.953, so the pass is narrow there. From July 2021 it is 0.70. Second, the count of one trial leaves out the choice of the members, to which we return below.

**Table 1.** Net results by span, after costs and before UK tax. The pair is trend and platinum alone. The volatility, the ratios and the largest fall are on daily returns, except where the header says monthly.

| Span | A year, pool | Volatility, pool | Sharpe ratio, pool | Monthly ratio, pool | Largest fall, pool | Sharpe ratio, pair | Largest fall, pair |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Full run | +4.0% | 4.6% | 0.41 | 0.39 | 14.6% | 0.62 | 6.7% |
| 1997 to 2006 | +5.0% | 2.9% | 0.51 | 0.58 | 5.2% | 0.68 | 3.7% |
| 2007 to 2015 | +1.8% | 5.1% | 0.24 | 0.19 | 13.8% | 0.61 | 6.7% |
| 2016 to 2026 | +5.0% | 5.2% | 0.52 | 0.55 | 9.6% | 0.64 | 6.7% |
| With all four | +3.6% | 5.2% | 0.39 | 0.37 | 14.6% | 0.63 | 6.7% |
| July 2021 to 2026 | +4.8% | 5.2% | 0.23 | 0.24 | 8.9% | 0.51 | 4.3% |

![Figure 1: growth of 1 and fall from peak for the pool, for trend and platinum alone, and for bills](media/wealth.svg)

**Figure 1.** Month-end growth of 1 on a log scale (top) and fall from peak (bottom), net, from November 1997 to December 2026. The pair of trend and platinum was picked after the result was known. It is a diagnostic and not a portfolio.

Table 1 and Figure 1 show the cost of the two other members. The pool and the pair end at almost the same wealth, 3.16 and 3.21, but the pool took half as much risk again to get there. Its volatility was 4.6% against 3.0%, and its largest fall 14.6% against 6.7%. That fall lasted from August 2011 to January 2016, and the pool did not recover from it until January 2020. During it the commodity index lost 7.7 points of the pool's capital against bills, platinum 5.7 and the bets 2.8, whereas trend gained 0.6.

## Where did the expected ratio go?

Correlation is the largest part of the gap. The thesis expected 0.565 and the pool gave 0.407 on days, a gap of 0.158. Swapping zero correlations for the measured ones takes away 0.108, or 69% of it (Figure 2). Swapping the members' recorded ratios for the ratios that they had in the pool takes away 0.056. Unequal risk adds 0.006. The 0.056 is mostly an effect of time and not of weaker returns. A member has zeros before it joins, which lower its ratio over the full run. From the day each one joined, trend's ratio is 0.67 and platinum's 0.45, against 0.66 and 0.43 in the thesis. The index, at 0.19, is above its 0.15, and only the bets, at −0.18, are below their −0.11. The sizes thus did what they were designed to do: the members' volatilities in the pool lie between 1.7% and 1.9% a year over the full run. On the span with all four members the split is the same, with 0.115 for correlation and 0.056 for the ratios. There no member has zeros, so the 0.056 is a real shortfall, of the index (0.10), trend (0.58) and the bets (−0.13). From 2016 the members together did better than their records, which adds 0.086, although trend did worse. Correlation then takes away 0.132.

![Figure 2: the steps from the thesis's Sharpe ratio to the pool's](media/gap.svg)

**Figure 2.** The daily Sharpe ratio that the thesis expected, and the three steps down to the pool's over the full run. Each step is the mean over the six orders in which the three inputs can be swapped.

The three futures members are far from independent. Over the full run the index and trend have a daily correlation of 0.49, the index and platinum 0.38, and trend and platinum 0.29. Only the bets are independent of the others, with correlations of at most 0.002. The thesis reasoned that trend sits in bills when commodities fall, and that platinum against gold is a relative price. Both statements concern when a rule holds a position, not what it holds. The index, trend and platinum rules are all long only. When two of them hold positions at once, they share whatever moves commodity prices together.

## What does each member add?

Trend adds the most, and the bets take away the most. Table 2 gives the pool's ratio less that of each smaller pool. Without trend the ratio would be lower by 0.21, with an interval of 0.08 to 0.35, so trend is the one member whose contribution is clear. Its studentised p-value is 0.006 over the full run and 0.024 with all four. Platinum adds 0.08, with an interval that includes zero. Without the bets the ratio would be higher by 0.12, and without the index by 0.03, and both intervals include zero. The studentised p-values of these three are 0.25, 0.17 and 0.67. No single removal therefore proves that a member did harm.

**Table 2.** The pool's Sharpe ratio less that of a smaller pool of the same members, with its 95% paired bootstrap interval, on daily returns. A negative number means that the smaller pool did better. The last column gives the full run on monthly returns.

| Smaller pool | Its ratio, full run | Pool less it, full run | Pool less it, with all four | Full run, monthly |
| --- | --- | --- | --- | --- |
| Without the commodity index | 0.43 | −0.03 (−0.15 to 0.09) | −0.07 (−0.20 to 0.07) | −0.03 |
| Without trend | 0.20 | 0.21 (0.08 to 0.35) | 0.18 (0.05 to 0.31) | 0.20 |
| Without platinum | 0.33 | 0.08 (−0.03 to 0.20) | 0.13 (−0.02 to 0.28) | 0.07 |
| Without the bets | 0.52 | −0.12 (−0.24 to 0.01) | −0.10 (−0.26 to 0.05) | −0.11 |
| Trend alone | 0.61 | −0.20 (−0.45 to 0.03) | −0.19 (−0.47 to 0.08) | −0.21 |
| Trend and platinum | 0.62 | −0.21 (−0.37 to −0.05) | −0.24 (−0.43 to −0.05) | −0.21 |
| Commodity index and bets | 0.00 | 0.40 (0.19 to 0.61) | 0.43 (0.19 to 0.69) | 0.39 |

![Figure 3: the Sharpe ratio of the pool and of smaller pools of its members](media/mixes.svg)

**Figure 3.** The daily Sharpe ratio over bills, over the full run, of the pool and of seven smaller pools of its members. Each member keeps its own size, and the capital of a member left out stays in bills.

Together the two removals are clear. Trend and platinum alone beat the pool by 0.21, and the interval excludes zero on days and on months, over the full run and with all four members. The studentised test is a little less sure. Its p-values are 0.037 on days and 0.018 on months over the full run, and 0.051 and 0.024 with all four, so the daily result with all four is at the edge of the 5% level. It does not hold on every span. From 2016 the pair leads by 0.12 on days, with an interval of −0.11 to 0.38, and from 2016 to June 2021 the pool was ahead, at 0.80 against 0.77. The index and the bets took 44% of the pool's risk and added 0.01 percentage point a year to its return: the index earned 0.32% and the bets lost 0.31%. The two losses have different causes. The index earns something, but it moves with trend and platinum, so the pool pays for its risk and gets little diversification. The bets are fully independent, but they lose. A member with a negative expected return lowers a ratio however independent it is.

The bets had little chance of a gain in any case. Their own record gives a loss of 6.0% on each unit staked. *Closing line value* is the return that the closing odds imply for the price taken, once the bookmaker's margin is removed. It is the project's main sign of skill in betting. It was −6.9% on the 60 of the 106 bets with closing odds, which is about the bookmaker's margin of 7.1%. The rule thus paid the margin and gained nothing for it. A size of 2% volatility a year turns such a rule into a steady cost.

The stock factors explain little of the pool's variance and about half of its mean return. Its loading on the US market is 0.08 ($t = 17.1$) and on momentum 0.04 ($t = 7.7$), and the factors explain 11% of the variance. The alpha over them is 0.9% a year, with a $t$-statistic of only 1.1. The pool's excess return is 1.9% a year, so by the point estimate about half of it pays for known factors. The other half cannot be told from zero.

## What does the overlap cost?

The index and the trend rule both hold gold, copper and corn. We reran each without these three contracts, so that the index has 12 and trend has five. Table 3 shows that the shared contracts are the main reason that the two move together. When trend drops them, its correlation with the index falls from 0.49 to 0.15, and its correlation with platinum from 0.29 to 0.17. Dropping them from the index does far less, because they are three of its 15 contracts but three of trend's eight.

**Table 3.** The pool when the index, the trend rule or both drop gold, copper and corn. Each difference is from the recorded pool, with its 95% paired bootstrap interval, on daily returns.

| Who drops them | Correlation of index and trend, full run | Trend's own ratio, full run | Trend's own ratio, with all four | Pool's ratio, full run | Difference, full run | Difference, with all four |
| --- | --- | --- | --- | --- | --- | --- |
| Neither: the portfolio | 0.49 | 0.61 | 0.58 | 0.41 | | |
| The index | 0.41 | 0.61 | 0.58 | 0.40 | −0.01 (−0.03 to 0.01) | −0.01 (−0.03 to 0.02) |
| Trend | 0.15 | 0.56 | 0.66 | 0.43 | 0.02 (−0.10 to 0.14) | 0.08 (−0.04 to 0.21) |
| Both | 0.14 | 0.56 | 0.66 | 0.41 | 0.01 (−0.13 to 0.14) | 0.07 (−0.06 to 0.22) |

The overlap has no clear cost, however. With the shared contracts out of the trend rule, the pool's ratio rises by 0.02 over the full run and by 0.08 with all four members, and neither can be told from zero: the studentised p-values are 0.73 and 0.21. The two spans disagree about the three contracts themselves. Over the full run they earned part of trend's return: its own ratio falls from 0.61 to 0.56 without them, which offsets most of the gain from lower correlation. With all four members its ratio rises from 0.58 to 0.66 without them, so the gain is larger. The contracts helped trend before 2007 and hurt it later. This corrects the first reading on the portfolio's page, which named the shared commodities as a cause of the shortfall. Correlation is the main cause, but the record does not show that removing the shared contracts would cure it.

## Why did the ratio fall after June 2021?

The pool's ratio was 0.80 from 2016 to June 2021 and 0.23 from July 2021. Its volatility did not change, at 5.3% and 5.2%, so the fall is in the return. The excess return fell from 4.2% to 1.2% a year, by 3.0 percentage points (Table 4). The bets account for 2.4 points and trend for 1.8, whereas platinum and the index earned 1.1 points more than before.

**Table 4.** Each member's excess return a year in the pool, in percentage points of the pool's capital, before and after the end of June 2021. Each interval is a 95% bootstrap interval with the two spans resampled apart.

| Member | 2016 to June 2021 | July 2021 to 2026 | Change |
| --- | --- | --- | --- |
| Commodity index | 0.4 | 0.8 | 0.4 (−1.6 to 2.4) |
| Trend | 2.0 | 0.3 | −1.8 (−3.9 to 0.3) |
| Platinum | 0.7 | 1.4 | 0.7 (−1.4 to 2.9) |
| Relegation bets | 1.1 | −1.4 | −2.4 (−4.5 to −0.6) |
| The pool | 4.2 | 1.2 | −3.0 (−8.7 to 2.2) |

![Figure 4: each member's summed return over bills in the pool, built up over time](media/members.svg)

**Figure 4.** Each member's summed excess return in the pool, in percent of the pool's capital, at each month's end. The figure builds up in six stages. The vertical line marks July 2021.

The fall is not evidence that the pool stopped working. The interval for the change in the pool's return is −8.7 to +2.2 points, and for the change in its ratio −1.66 to +0.46. Both include zero by a wide margin. The change in the bets has an interval below zero, but it rests on very few events. The bets settled on 13 days in the first span and made money on 8 of them. In the second they settled on 11 days and made money on 3. A block bootstrap on so few days understates the doubt, and the dates were chosen after the results were known. Over the whole record the bets lost, so the five good years to 2021 are the exception that needs an explanation, not the years after them. The ratio of 0.80 to June 2021 was thus flattered by a good run in a member that loses. Without the bets it was 0.67.

Trend fell for a different reason. In the years from 2016 to June 2021 it had its best span, with a ratio of 1.11, and 5.6 points of the pool's return in 2020 alone. From July 2021 its ratio was 0.14. It lost 1.4 points in 2022, when stocks and bonds fell together. A rule that is long only can leave a falling market, but it cannot gain from one.

## How much of the result is hindsight?

The whole excess return comes from the two members that the thesis added because their records were good. The two members that the draw suggested, the index and the bets, have a ratio of 0.00 on their own. The probability that their true ratio is above zero is 0.51, no better than a coin. The thesis says openly that trend and platinum were added because their records passed the project's test for a shared pool. A pool of such members will look good on the years that selected them.

The DSR does not see this choice. It counts one trial, because the portfolio was tested once. The trend rule, however, is one of 35 trials in its family. With those counted, its DSR is 0.765 and its own verdict is "rejected". The platinum rule is one of two, and its verdict is "candidate". A rejected strategy can serve in a pool, because a weak but independent source has value there. Yet the search that found it is part of the evidence for the pool, and a count of one leaves it out. How to count such choices is an open issue of the project (#1554). Until it is settled, the DSR of 0.985 should be read as an upper bound.

The same caution applies to our best mix. Trend and platinum alone have a higher ratio than the pool, but we looked at 15 mixes to find that out. We do not propose that pair as a portfolio, and a test of it on these years would show nothing new.

## Discussion

The case shows how a portfolio can meet a statistical standard while half of it does nothing useful. The test asks whether the sum could be luck, and two members carried the sum over the line. A test of each member's contribution would have asked the other question. Such a test is not easy to pass or to fail: over 29 years of daily returns, only trend's contribution has an interval that excludes zero. Yet the point estimates were available before the portfolio was built. The thesis listed the bets with a ratio of −0.11, and still gave them a quarter of the risk.

The arithmetic of the thesis hid this. Doubling the mean ratio of four independent members is correct, but the same formula gives more without the bets. With the thesis's own inputs, the index, trend and platinum would have an expected ratio of $(0.15 + 0.66 + 0.43)/\sqrt{3} = 0.72$, against 0.565 with the bets. An independent member with a negative expected ratio lowers the ratio of any mix that earns money. The check is easy to make before a test: compute the expected ratio without each member, and question any whose removal raises it. The check is not a rule for choosing a portfolio. Applied again to the three that remain, it would also drop the index and leave trend and platinum, the mix with the most hindsight. It reads past ratios, and so it inherits every fault of the records that it reads.

Other explanations deserve weight. The index's ratio was 0.44 to 2006 and −0.17 from 2007 to 2015, the years after Gorton and Rouwenhorst (2006) was published. That may be decay after publication, or the long fall in commodity prices after 2011, and one such cycle cannot separate them. From July 2021 the index had a ratio of 0.42. A reader who chose the members on the last five years would keep the index and drop trend, the opposite of what the full record suggests. This instability is the strongest argument against any mix chosen on past ratios, ours included.

**What could make it fail.** The pool's return now depends on trend and platinum. The trend rule gains nothing in a market that turns often, or in one that falls. The platinum rule's [own paper](../platinum-cheap-against-gold/README.md) finds that its lead comes from a few years, and a lasting change in the demand for platinum could keep the ratio high with no recovery. Capacity is not a limit for the futures, whose markets are deep for a pool of this size, but bookmakers can limit a winning customer's stakes, as Kaunitz et al. (2017, [review](../../docs/literature/beating-the-bookies.md)) report. Crowding could also lower the premium of the index or of trend, which we did not test. A live ratio below zero over several years, or a fall of more than 15% against bills, would refute the use of the pool.

**What paper trading must show.** [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) finds that a test of a positive annual ratio $S$, at a one-sided 5% level with 80% power, needs about $6.18/S^2$ years. At the pool's monthly ratio of 0.39, that is 40 years. It is 21 years at the ratio from 2016, and 109 years at the ratio from July 2021. A correction for serial correlation (Lo, 2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) leaves the monthly ratio at 0.40, so it does not change these lengths. No practical paper trade can settle whether this pool earns its return. A paper trade of one to two years can still check three things. Futures fills and rolls must cost what the model charges, and each member must trade on its own signal. Each member's live volatility must also stay near the 2% that its size assumes. The project cannot yet run one for a pool that sizes its members from their past (#3754). We recommend that the pool does not go live on the strength of this record.

## Limitations

- **Tax on gains.** The returns in this paper are before UK tax on gains. The verdict's check is after it (#3970). In the record of 24 December 2026, the tax lowers the pool's monthly Sharpe ratio over bills from 0.11 to 0.09, which is 0.37 to 0.30 a year. The pool still passes the check. The p-value of the check rises from 0.02 to 0.05, still under its level of 0.10. The record includes two corrections to the harness's tax on futures (#4000, #4033). Since the second one, each roll of a future realises its gain, so the tax comes sooner.
- **Diagnostics and not trials.** The smaller pools and the reruns without shared contracts were made after the result was known. They explain the record, and none of them is evidence for another portfolio.
- **Few bets.** The relegation member settled bets on 57 days in 26 years. Its part of each span rests on a handful of matches, and its daily volatility is a poor measure of its risk.
- **Continuous futures.** Yahoo's front-month series roll on the provider's day, and the platinum series lacks about half of its bars from 2006 to 2009 (#2219). The platinum member joined the pool in those years.
- **The split is linear.** The formula for the gap treats each member's sized return as one series over the whole span. Members that joined late have zeros before they joined, which lowers their volatility and their ratio on the full run.
- **The block length.** The interval and the studentised test both use one block length for each frequency. We did not calibrate it with the algorithm of Ledoit and Wolf (2008), and another length would move the p-values. Tables 2 and 3 hold 20 daily comparisons, so one interval could exclude zero by chance.
- **The source of one member was not read.** Huang and Kilic (2019) was not available to us, and the review of Elaad et al. (2018) is open (#1499).

## Conclusion

The portfolio passed its test because 29 years of data make a Sharpe ratio of 0.40 unlikely to be luck, and it failed its claim because the claim asked for 0.50. Two-thirds of the shortfall against the expected 0.57 comes from correlation among three long-only futures rules, and most of the rest from the years before trend and platinum joined. The shared contracts of the index and the trend rule explain most of their correlation, but the record does not show a clear gain from removing them. The larger fault is in the choice of members. The commodity index and the relegation bets took 44% of the risk and earned nothing between them, so trend and platinum alone did better, by 0.21. The thesis added those two for their records, which leaves the portfolio with no excess return that is free of hindsight. The fall after June 2021 is mostly the end of a good run in the bets and of a strong one in trend, and it is within chance. The verdict "paper trade" is correct by its rule, but it is weak support for holding this mix.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Elaad, G., Krumer, A., & Kantor, J. (2018). *Corruption and sensitive soccer games: Cross-country evidence*. The Journal of Law, Economics, and Organization, 34(3), 364–394. [doi.org/10.1093/jleo/ewy013](https://doi.org/10.1093/jleo/ewy013).
- Gorton, G., & Rouwenhorst, K. G. (2006). *Facts and fantasies about commodity futures*. Financial Analysts Journal, 62(2), 47–68. [doi.org/10.2469/faj.v62.n2.4083](https://doi.org/10.2469/faj.v62.n2.4083).
- Huang, D., & Kilic, M. (2019). *Gold, platinum, and expected stock returns*. Journal of Financial Economics, 132(3), 50–75. [doi.org/10.1016/j.jfineco.2018.11.004](https://doi.org/10.1016/j.jfineco.2018.11.004).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Kaunitz, L., Zhong, S., & Kreiner, J. (2017). *Beating the bookies with their own numbers - and how the online sports betting market is rigged*. arXiv preprint. [arXiv:1710.02824](https://arxiv.org/abs/1710.02824).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [Working paper](http://www.thierry-roncalli.com/download/erc.pdf).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).

## Appendices

### Reproduce

The backtest had one run. The study replays its members at the time of the record from a local store that holds every member's series and the football match tables, and it stops if the replay does not give the record:

```bash
uv run python scripts/relegation_pool_study.py --store <the store>
uv run python scripts/paper_figures.py
uv run pytest tests/test_relegation_pool.py tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

The study writes `papers/futures-monthly-commodity-trend-relegation-pool/results.jsonl`, with seed 0 for each bootstrap. The pools are in `scripts/relegation_pool.py`. The rows with `kind` set to `gap`, `versus`, `overlap` and `fall` hold the split, Table 2, Table 3 and Table 4. The `evidence` rows hold the probabilities, and the `path` rows the monthly series of Figures 1 and 4. Claude (Anthropic) wrote the portfolio's thesis, ran its backtest, and wrote this paper and its study.

## Addenda

### 2026-12-31

**The verdict is now *candidate* (#5044).** The evaluator caps a portfolio whose members were chosen by their records until later returns pass the checks (#4253). Two members were chosen because their records passed the pool test, but the specification did not set the date. It now sets `chosen_by_results: 2026-12-20`. No period of the record ends after that date, so `member selection` fails. The returns, the DSR, every other check, and the findings above are unchanged.
