# Does Slowing Inflation Time High-Yield Bonds? One Rule on One Fund Since 1980

A rise in inflation is bad news for high-yield bonds, because it moves both interest rates and the costs of their issuers. So a slowdown of inflation may tell an investor when to hold them. We test one rule on this idea. At the start of each quarter, it holds the Vanguard High-Yield Corporate Fund (VWEHX) when the US consumer price index rose less over its last three months than a quarter of its rise over twelve. Otherwise it holds Treasury bills. From April 1980 to December 2026, net of costs, the rule earns 5.78% a year with a Sharpe ratio over bills of 0.46 $\pm$ 0.15 and a 12.7% maximum drawdown. The fund held earns 6.41% with 0.43 and 31.4%. The repository's harness gives the rule the verdict "paper trade" on the days after 1 January 2020 alone, with a deflated Sharpe ratio of 0.963 over one trial. Over the whole span, the rule's mean return over the fund after costs and UK tax is below zero, because the fund is not an HMRC reporting fund and its gains are taxed as income. The other evidence is weak, however. The rule's alpha over the fund is 0.65% a year (t = 1.26), 7.5% of the circular shifts of its quarters reach its Sharpe ratio, and the fund held at the rule's mean exposure of 48% earns 0.44. Before 2020, the span that its source saw, the rule trails the fund (0.43 against 0.51). Its lead comes from 2008, 2020 and 2022, and only 2021 and 2022 were a sustained rise of inflation with a fall in high yield. A paper trade would need 29 years to settle the Sharpe ratio, so it can test only whether the rule steps out of the next such episode. Under protocol version 9, which allows for the returns' autocorrelation, the verdict is "rejected", with a DSR of 0.921 (see the addendum).

**Status:** Preprint. Work left: #1919 (credit and term factors).

## Introduction

Inflation affects a high-yield bond in two ways. A bond with a fixed coupon loses value when yields rise, and yields tend to rise when inflation speeds up and the market expects a higher policy rate. A high-yield issuer also has thin margins, so a rise in its costs before its own prices can widen its credit spread. When inflation slows, both effects reverse. The consumer price index (CPI) for a month becomes public some days after the month ends, and the repository's data record when each value became public. If high-yield prices take longer than that to reflect the news, a rule that reads the CPI may hold the fund in the better quarters. An investor who holds high-yield bonds through a rise of inflation would then lose to the rule. This reasoning is the strategy's own thesis, and no paper that we read states it.

This paper reports the evidence on one strategy of this repository, [`vwehx-cpi-easing`](https://open-familyoffice.com/strategies/vwehx-cpi-easing.html). Its recorded backtest gives it the verdict "paper trade", the verdict that the evaluation protocol gives to a strategy that may run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper. The paper states the claim, the test, and what paper trading must show before any capital goes in.

The strategy did not come from a paper. It came from the repository's dependency graph, a map of which public series help to predict which others (see [Which macro and market series predict which?](../dependency-graph/README.md)). The graph's build as of 1 January 2020 held an edge from the CPI to the fund's return three months later, with a negative sign. The latest build has no usable edge from the CPI. The question is whether the edge held after the build, and whether it holds as a rule that an investor can follow.

The contributions are these:

- A replication of the recorded backtest from the harness's own functions, to within $10^{-6}$ on each of 11,768 days. A rebuild of the rule's input agrees with its state in each of its 187 quarters.
- Three tests of the timing, against holding less of the fund all the time: a regression on the fund held, the circular shifts of the rule's quarters, and random orders of them.
- The result by span, before and after the graph's build, and with the financial crisis or the inflation of 2021 and 2022 left out.
- A count of the episodes of fast inflation in the sample, and the CPI that the rule read at each of its escapes, which show how few independent events the result rests on.
- The rule with its decision one quarter late, to test the estimated release dates of the CPI before 1994.
- The length of paper trade that the result needs.

The paper bears on research question 8 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks which public series help to predict which others.

## Related work

A companion paper of this project, [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../vwehx-lending-standards/README.md), tests a rule of the same form on the same fund. Its signal is the Federal Reserve's survey of lending standards, in place of the CPI. That rule earns a Sharpe ratio of 0.94 against the fund's 0.66 from 1990, and an alpha with a t-statistic of 2.46. Outside July 2007 to December 2009, however, its Sharpe ratio is the fund's. This paper uses the same harness, the same nulls and the same code, so the two results compare directly. The two signals differ in kind. The survey measures the supply of credit, and the CPI measures the prices that the issuers pay and that the Federal Reserve targets.

Cochrane and Piazzesi (2005, [review](../../docs/literature/bond-risk-premia.md)) show that a single combination of forward rates forecasts the one-year excess return of Treasury bonds, with an $R^2$ of up to 0.44 from 1964 to 2003. Their single factor has an $R^2$ of 0.35, and the 0.44 comes with lagged forward rates. Their result shows that bond returns are in part predictable from public data, in sample, and they show no out-of-sample test. It differs from this test in three ways: their signal is the yield curve and not inflation, their bonds are Treasuries and not high yield, and their horizon is a year and not a quarter. This paper does not test their factor. Welch and Goyal (2008, [review](../../docs/literature/welch-goyal-equity-premium.md)) test inflation, lagged by its release, among the popular predictors of the equity premium. They find that none of these predictors would have helped an investor beat the historical mean out of sample. Their result is for stocks, not high-yield bonds, but it is the closest prior on a rule that times an asset with the CPI.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). Lo (2002) also shows that serial correlation biases a Sharpe ratio that one scales up from short periods. The step from there to a fund with stale prices is ours. A bond that trades less than once a day has a stale last price, so a fund that prices such bonds each day has smooth, autocorrelated returns. The exposure-matched null is in the spirit of Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)). They show that spanning regressions are unsuitable to tell whether a managed strategy beats its original, and that a real-time investor need not get their gain. Their null matches variance and not exposure. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is the strategy's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. A year has 252.0 daily periods, the number of trading days over the calendar years that the test spans, as the harness counts them. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times the root of 252.0. Its standard error is Lo's (2002) error for independent, normal returns, $\sqrt{(1 + SR^2/2)/T}$ for a daily ratio $SR$ over $T$ days, scaled the same way. The *Sortino ratio* uses a target return of zero. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. The bootstrap's theorems cover the mean only, so this error for a path statistic is a heuristic. *Gross exposure* is the weight in the fund on a day. The rest of the capital earns the bill rate. *Turnover* is the mean of each rebalance's summed absolute weight changes.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). With one trial, chance gives no best to beat, and the harness reports the probability that the true Sharpe ratio is above zero. It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and UK tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle. *Survivorship bias* is a sample that keeps only assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials of the strategy's family. *In-sample* data is the data that the rule's source could have seen. *Out-of-sample* data came later.

**The source.** The dependency graph tests each ordered pair of its series with a Granger regression. A series $X$ is said to Granger-cause $Y$ when the past of $X$ improves the forecast of $Y$ beyond the past of $Y$ alone. The test measures prediction, not cause. The graph's build as of 1 January 2020 saw only data up to that day. It held the edge from FRED's `CPIAUCSL` to the fund at a lag of three months, with a negative sign and a q-value of $1.6 \times 10^{-55}$. A rise of the CPI predicted a lower return of the fund three months later. So the span from 2020 is out of sample for the edge. The step from the edge to a rule is the thesis's own.

**The rule.** Let $P_m$ be the CPI for month $m$, read as it was public at the start of quarter $q$, and let $m_q$ be the last month that was public then. The strategy holds the fund in quarter $q$ when

$$
\frac{P_{m_q}}{P_{m_q - 3}} - 1 < \frac{1}{4} \left( \frac{P_{m_q}}{P_{m_q - 12}} - 1 \right),
$$

that is, when the CPI's rise over its last three monthly values is less than a quarter of its rise over the last twelve. In plain words, inflation over the last quarter ran slower than its yearly rate. Otherwise the rule holds bills. It is long only, holds the whole book in the fund or none of it, and acts on the first trading day of each quarter. Its parameters, three months, twelve months and a quarter, are the usual windows for an inflation rate, and the thesis tuned none of them. The thesis set the rule before any test, and this is the first trial of its family.

**Data, venue and costs.** The fund's prices are daily closes of VWEHX from Yahoo Finance, adjusted for distributions. The backtest runs from 2 April 1980 to 10 December 2026, 11,768 days, where the fund and the CPI both have values. The thesis named 1990 as its start, so the test covers ten more years than the thesis did, and the tables give the spans from 1990 too. The harness reads each CPI value as it was public at the time, from ALFRED's vintages. Before 1994, ALFRED holds the values in one vintage. Each of these counts from an estimated release: its own month plus the series' median lag. Each fill pays the fixed fee of Interactive Brokers for US stocks. The fund is an open-end mutual fund that trades once a day at its net asset value, so it has no bid-ask spread. The fund pays the costs of its own bond trades inside that value. The harness models no redemption fee and no limit on round trips. The tax regime is the United Kingdom's, with open positions not sold at the end.

**The replication.** The script `scripts/cpi_easing_experiments.py` rebuilds the strategy's market, its policy and its simulation with the harness's own functions. Its net daily returns match the recorded backtest to within $10^{-6}$ on every one of the 11,768 days. The script also rebuilds the CPI that the rule read at each decision from the stored vintages. The condition above gives the rule's state in each of its 187 quarters. So the comparisons in this paper are of the same rule, on the same days, under the same costs.

**The nulls.** A null holds the same fund without some part of the rule.

- *VWEHX held:* the fund bought on the first day and held, the strategy's benchmark.
- *VWEHX at 48%:* the fund at a weight of 48.0%, the rule's mean exposure, reset each quarter, with the rest in bills. Its mean exposure after drift is 48.1%. It asks whether the rule does better than holding less of the fund all the time. Its weight comes from the whole sample, so a real-time investor could not have chosen it in advance.
- *Shifted timings:* the rule's sequence of 187 quarterly states, each in the fund or in bills, rotated by 1 to 186 quarters. A shift keeps the share of quarters in the fund and the length of each run, but puts each run at the wrong time.
- *Random timings:* 10,000 random orders of the same states, with seed 0. An order keeps the share of quarters in the fund but not the runs.

The shifted and random timings run before costs, so the rule's gross run is their comparison. The test of the timing against the fund held is a regression of the rule's daily excess return on the fund's,

$$
r^{\text{rule}}_t - r^f_t = \alpha + \beta\,(r^{\text{fund}}_t - r^f_t) + \varepsilon_t,
$$

with Newey–West standard errors (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)) at 10 lags, the same lags as the companion paper. A positive $\alpha$ is return that the rule's exposure to the fund does not explain.

**The late rule.** The same rule, with each decision moved one quarter later: the rule holds in quarter $q$ what it would have chosen for quarter $q-1$. It is a diagnostic of the estimated release dates. It is not a trial, it is not recorded, and the verdict does not read it.

**Episodes.** An *episode* is a run of consecutive quarters in which the rule holds bills. A long episode lasts four quarters or more. These count how often the CPI's signal held for long enough to be a rise of inflation and not one month's noise.

**Figures.** Figure 1 moves: it builds the wealth and drawdown paths up one year at a time, because the argument is about which falls the rule escaped, in time order.

## Does the rule pass the harness?

The recorded backtest of 12 December 2026 gives the verdict *paper trade*. From protocol version 8 (#2744), the harness judges a strategy that names a graph edge on the days after the build alone, so the verdict reads the 1,745 days from 2 January 2020. On those days, the DSR is 0.963 over the family's one trial, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess return over the fund, after costs and tax, is above zero, at $+0.0080\%$ a day. The rule held the fund 48.0% of the whole span, and 38.9% of the days after the build. The look-ahead oracle was caught. The universe is one named fund, so no asset can leave it, and the survivorship check does not apply.

The warnings do not change the verdict, but three of them bear on how to read it. The lower tail exponent of the returns is 1.55 $\pm$ 0.06. An exponent below 4 means that the standard errors that assume a finite kurtosis may be too small. An exponent below 2 suggests that even the variance may not be finite, which makes any Sharpe ratio unstable. The flat runs of the fund's closes may cause part of this estimate. The data-quality check counts 363 runs of five or more equal closes, the longest of 42 days, and 28 suspect moves. The harness also gives 131 warnings of a bar's move far above its trailing standard deviation. The pool-candidate check fails: the null p-value of the rule's exposure is 0.161, above its level of 0.05. That check holds the fund on random runs of days with the same count and lengths as the rule's runs in the fund. Its failure is the first sign that the timing is weak.

The harness splits the test at the build's date, 1 January 2020. Before the split (10,023 days), the rule's mean excess over the fund is below zero, at $-0.0046\%$ a day. After it (1,745 days), it is above zero, at $+0.0085\%$ a day. So the rule's edge over the fund arose only after the build, on data that the build did not see. On the build's own data, the rule lost to the fund.

## Does the rule beat holding the fund?

Table 1 sets the rule beside the fund held and the fund at the rule's mean exposure. The rule earns 0.63 percentage points a year less than the fund, with 66% of its volatility and two fifths of its drawdown. Its Sharpe ratio over bills is 0.46, against 0.43 for the fund and 0.44 for the fund at 48%. The standard errors are 0.15 each, so the differences are a fifth of a standard error or less. Holding the fund at 48% gets almost all of the rule's Sharpe ratio, and its drawdown is 15.0% against the rule's 12.7%.

These daily ratios assume independent returns, and the fund's are not independent. A high-yield fund's net asset value uses bond prices that are often stale, so the fund's daily excess returns have a first-order autocorrelation of 0.18, and the rule's have 0.14. Lo (2002) shows that positive autocorrelation inflates a Sharpe ratio that one scales up from short periods. On returns over blocks of 21 trading days, the Sharpe ratios fall to 0.37 for the rule, 0.31 for the fund, and 0.31 for the fund at 48%. So the levels in Table 1 are too high. The rule's lead is a little larger on monthly returns, but it is still well inside one standard error.

**Table 1.** The rule, two nulls and the late rule, net of costs, 2 April 1980 to 10 December 2026 (11,768 days). The Sharpe ratio is over bills, $\pm$ one standard error. The drawdown's standard error is from the block bootstrap.

| | The rule | VWEHX held | VWEHX at 48% | The late rule |
| --- | --- | --- | --- | --- |
| Return a year | 5.78% | 6.41% | 5.30% | 5.88% |
| Volatility | 3.55% | 5.42% | 2.59% | 3.80% |
| Sharpe ratio over bills | 0.46 $\pm$ 0.15 | 0.43 $\pm$ 0.15 | 0.44 $\pm$ 0.15 | 0.46 $\pm$ 0.15 |
| Sharpe ratio, monthly | 0.37 | 0.31 | 0.31 | 0.38 |
| Sortino ratio | 2.71 | 1.96 | 3.45 | 3.11 |
| Maximum drawdown | 12.7% $\pm$ 2.3% | 31.4% $\pm$ 6.6% | 15.0% $\pm$ 2.8% | 10.3% $\pm$ 2.3% |
| Mean exposure | 48.0% | 100% | 48.1% | 47.7% |

![Figure 1](media/wealth.svg)

**Figure 1.** Wealth of 1 (top) and the fall from its last peak (bottom), net of costs, for the rule, the fund held and the fund at 48%, from 1980 to 2026. The shaded quarters are those in which the rule holds bills. The figure builds up one year at a time.

Figure 1 shows where the difference comes from. The rule trails the fund from the start, and its wealth stays below that of the fund at 48% until 2008. The fund then falls 31.4% in 2007 and 2008, while the rule holds bills from July 2008 to January 2009. The rule also holds bills through the first quarter of 2020 and from October 2020 to October 2022. A capital of 1 grows to 13.8 under the rule, against 18.2 for the fund and 11.1 for the fund at 48%.

## Is the gain timing, or only less exposure?

The regression of the rule's daily excess return on the fund's gives a yearly alpha of 0.65% $\pm$ 0.51%, a t-statistic of 1.26, a beta of 0.43 and an $R^2$ of 0.43. The alpha is positive, but it is less than 1.3 standard errors from zero. More lags weaken it further. The usual rule, $\lfloor 4(T/100)^{2/9} \rfloor$ at $T$ = 11,768, gives 11 lags and a t-statistic of 1.26. At 21 lags it is 1.20, and at 63 lags 1.09. Cederburg et al. (2020) warn that such a regression can find a gain that a real-time investor does not get, so a positive alpha here would be weak evidence even if it were large.

The two timing nulls agree (Figure 4). Before costs, the rule's Sharpe ratio is 0.50. Of the 186 circular shifts of its quarters, 7.5% reach it. Their mean is 0.30, and their 95th percentile is 0.53. Of the 10,000 random orders, 9.4% reach it, with a mean of 0.30. Neither null rejects at 5%. The null timings earn less than the fund at 48%, because a book that moves between all in and all out has more variance than a book that holds a constant share.

The quarters tell the same story. In the 90 quarters that the rule holds the fund, the fund earns a mean of 0.97% over bills, and it beats bills in 62% of them. In the 97 quarters that the rule holds bills, it earns 0.29%, and beats bills in 57%. Welch's t-statistic of the difference is 1.19. Unlike the lending rule's, the fund's excess return is as variable in the rule's quarters as in the others, with a standard deviation of 3.88% against 3.89%. So the CPI picks quarters with a higher mean, by a margin that the sample cannot tell from chance, and not quarters with less risk.

## Does the edge hold across the spans and the falls?

Table 2 gives the Sharpe ratio by span. Before the build, from 1980 to 2019, the rule's Sharpe ratio is 0.43, below the fund's 0.51 and the matched fund's 0.52. That is true in the 1980s (0.06 against 0.17) and from 1990 to 2019 (0.65 against 0.74). After the build, from 2020 to 2026, the rule earns 0.66 and the fund 0.00. The rule's whole lead over 46 years comes from that span of under seven years. With July 2007 to December 2009 left out, the rule trails the fund, at 0.40 against 0.45. With 2021 and 2022 left out, it trails it too, at 0.46 against 0.48.

**Table 2.** The Sharpe ratio over bills, net of costs, by span. The build of the dependency graph saw the data to 31 December 2019.

| Span | Days | The rule | VWEHX held | VWEHX at 48% | The late rule |
| --- | --- | --- | --- | --- | --- |
| 1980 to 1989 | 2,464 | 0.06 | 0.17 | 0.18 | 0.35 |
| 1990 to 2019 | 7,559 | 0.65 | 0.74 | 0.77 | 0.61 |
| 1980 to 2019, the build's span | 10,023 | 0.43 | 0.51 | 0.52 | 0.45 |
| 2020 to 2026, after the build | 1,745 | 0.66 | 0.00 | 0.01 | 0.55 |
| 1990 to 2026, the thesis's span | 9,304 | 0.65 | 0.56 | 0.59 | 0.60 |
| All but July 2007 to December 2009 | 11,136 | 0.40 | 0.45 | 0.46 | 0.42 |
| All but 2021 and 2022 | 11,265 | 0.46 | 0.48 | 0.50 | 0.47 |

Figure 2 shows the drawdowns in six falls of high yield. The first is the fall of 1980 to 1982, and the other five are the credit cycles of the companion paper. In the three falls before 2007, the rule fell more than the fund at 48%: 8.9% against 2.3% in 1980 to 1982, 12.7% against 6.1% in 1989 to 1991, and 8.0% against 4.2% in 1998 to 2002. In the three later falls, it fell less: 8.1% against 15.0%, 2.8% against 9.5%, and 4.5% against 6.5%. Against the fund held, it fell far less in each of the three later falls, at 8.1% against 31.4%, 2.8% against 19.7% and 4.5% against 14.3%.

![Figure 2](media/cycles.svg)

**Figure 2.** The maximum drawdown in each of six falls of high yield, net of costs, of the rule, the fund held and the fund at 48%.

Figure 3 gives each year's return of the rule less the fund's. Three years stand out: 2008 (+22.9 percentage points), 2022 (+14.7) and 1984 (+11.7). The rule also led by 9.1 points in 2020. Against these, it trailed by 18.6 points in 2009 and by 8 to 10 points in each of 1980, 1981, 1991, 1993 and 2003. So 2008 and 2009 nearly cancel, and 2020 and 2022 hold most of the rest.

![Figure 3](media/years.svg)

**Figure 3.** Each calendar year's compound return of the rule, net of costs, less that of the fund held, in percentage points. The first year starts in April 1980 and the last ends on 10 December 2026.

## How many inflation cycles does the sample hold?

The rule's thesis is about rises of inflation, and a test of it has as many independent events as the sample has such rises. The rule held bills in 47 episodes. Of these, 20 lasted a single quarter, which a single month's print of the CPI can cause. Only seven lasted four quarters or more: from July 1983, October 1986, July 1999, October 2010, July 2016, October 2020 and October 2025. In five of the seven, the fund earned less than bills, which agrees with the thesis. But the fund's shortfall in four of the five was small, at 3.6% to 11.6% over a year or more. Only one long episode, from October 2020 to October 2022, was a sustained rise of inflation with a fall in high yield. In July 2022 the rule read a twelve-month rise of 8.5%, the highest that it read since January 1982. In that episode the fund earned 7.9% less than bills.

The escapes that make up most of the rule's lead were not all of this kind. Table 3 gives the CPI that the rule read at the decisions around them. In July and October 2008, the CPI's three-month rise ran at 4.8% and 7.0% a year, above its twelve-month rise of 4.1% and 5.4%, so the rule held bills through the fall of late 2008. The CPI then fell, at $-10.6\%$ a year in the three months that the rule read in January 2009, so the rule went back in. In July 2009 the twelve-month rise was negative. As the CPI recovered from its fall, its three-month rise exceeded a quarter of a negative twelve-month rise, so the rule held bills from July 2009 to April 2010, through most of the fund's recovery. That cost it 18.6 points in 2009. The escape of early 2020 came from a small rise of the CPI in 2019, read in July 2019 and January 2020, and not from any news of the pandemic. Only the episode of 2020 to 2022 is the mechanism that the thesis names.

**Table 3.** The CPI that the rule read at its decisions around the three escapes: its rise over the last three monthly values, times four, and over the last twelve, %. The rule holds the fund when the first is below the second.

| Decision | Three months, times four | Twelve months | The rule holds |
| --- | --- | --- | --- |
| 1 July 2008 | 4.8 | 4.1 | bills |
| 1 October 2008 | 7.0 | 5.4 | bills |
| 2 January 2009 | −10.6 | 1.0 | the fund |
| 1 July 2009 | −0.2 | −1.0 | bills |
| 1 October 2009 | 4.8 | −1.4 | bills |
| 1 April 2010 | 1.4 | 2.2 | the fund |
| 1 July 2019 | 3.2 | 1.8 | bills |
| 2 January 2020 | 2.6 | 2.0 | bills |
| 1 April 2020 | 1.9 | 2.3 | the fund |
| 1 October 2020 | 6.1 | 1.3 | bills |
| 1 July 2022 | 10.3 | 8.5 | bills |
| 3 October 2022 | 5.7 | 8.2 | the fund |

So the sample of 46 years holds one rise of inflation that both lasted and came with a fall in high yield. The escape of 2008 came from a rise of the CPI that ended with the crisis, and the rule gave its gain back as the CPI recovered. The escape of 2020 came before the pandemic. Neither of them was the thesis's mechanism, which suggests that part of the rule's lead is luck.

## Does the result rest on the estimated release dates?

Before 1994, the rule reads each CPI value from an estimated release date, not a recorded one. If the estimate were too early, the rule would read some values before they were public, and its result would hold look-ahead bias. A decision one quarter late reads each value at least three months after the estimate, which is later than any plausible release.

The late rule does as well as the rule (Tables 1 and 2). Its Sharpe ratio is 0.46 over the whole span, 0.35 in the 1980s, and 0.45 before the build. Its drawdown is 10.3%. So the result does not come from values read too early. The late rule does better than the rule in the 1980s and worse after 2020. This suggests that the signal's timing is loose, and that the rule's state is right or wrong in runs that a quarter's delay does not change much. The late rule is a single diagnostic, chosen after we knew the rule's result, so its Sharpe ratio is not evidence for a new strategy.

## What do costs take, and what do the factors explain?

Costs take little. Before costs the rule's Sharpe ratio is 0.50, and after costs it is 0.46. The fees sum to 0.15% a year of the capital, or 2.6% of the Sharpe ratio before costs. The harness's trading-speed check reports 3%, well under its limit of a third. The rule changed its state 93 times in 187 quarters, and the fund has no spread.

UK tax decides the sign of the rule's edge over the whole span. VWEHX has never been on HMRC's list of reporting funds. So the harness taxes each gain on a sale of the fund as an offshore income gain, at the income rate, with no annual exempt amount and no offset from capital losses (#2746). Over the whole span, the rule's mean daily return over the fund is $-0.0027\%$ before tax. After costs and tax, the harness measured $+0.0004\%$ when it taxed the gains as capital gains, and $-0.0022\%$ under the offshore-fund rules. So for a UK taxpayer the rule does not beat the fund over 46 years. On the days after the build, which the verdict reads, its excess after tax is $+0.0080\%$ a day, and the verdict holds.

The harness fits the rule's daily excess return on the Fama–French five factors plus momentum (#1842). Over 11,740 days, the factors explain 2.8% of the variance, and every loading is 0.03 or less. The rule's alpha after the factors is 1.51% a year ($\pm$ 0.62%, t 2.45), and after Carhart's four factors 1.48% (t 2.39). These alphas are larger than the alpha over the fund, because the equity factors do not hold the credit and term premia that the fund earns (#1919). So they show that the rule is not an equity tilt. They do not show that it beats high yield.

## Discussion

The results fit together, and they say less than the verdict. The rule passes the harness, and it has the higher Sharpe ratio and a much smaller drawdown than the fund held. But each test that asks whether its choice of quarters matters gives a weak answer. The alpha over the fund has a t-statistic of 1.26, the timing nulls give 7.5% and 9.4%, and the fund held at 48% matches the rule's Sharpe ratio within 0.02. Before the build, the rule trailed the fund, and with either 2008 or 2021 and 2022 left out, it trails it over the whole span.

The result is best read as follows. The CPI's signal is mostly noise in quiet times, and in those times it costs the rule a little against the matched fund. It stepped the rule out of three large falls of high yield. Only one of them, 2022, came from the mechanism that the thesis names, and the rule gave back its escape of 2008 in 2009. The verdict *paper trade* reflects the DSR over one trial, which is the probability of a Sharpe ratio above zero and deflates nothing for the search that produced the edge.

Other explanations remain. The first is the search. The dependency graph tests each ordered pair of its series, 1,056 pairs in the build that its paper reports, and the build that found this edge was one of several. The family's single trial does not count those tests, so the DSR of 0.963 overstates the evidence. The second is that the edge is a rate effect and not a credit effect. In 2022, rates rose fast as inflation rose, which lowers the price of any bond with a fixed coupon. This paper does not separate the fund's fall into its rate and credit parts. The third is the fund's stale prices, which inflate both daily Sharpe ratios and may also delay the fund's response to news, as the thesis supposes. A test on an index of high-yield bonds with dealer prices would tell these apart.

The companion rule on lending standards is a useful comparison. On the same fund and the same harness, it has a higher Sharpe ratio (0.94 from 1990), an alpha with a t-statistic of 2.46, and a timing null of 3.5%. Its edge also came mostly from 2008, 2020 and 2022. The rule on the CPI is weaker by each measure, which agrees with the latest build of the dependency graph, in which the CPI's edge to the fund did not survive.

## Limitations

- **One episode.** The sample of 46 years holds one sustained rise of inflation with a fall in high yield, from 2020 to 2022. The rule's lead rests mostly on it and on two escapes that were not about inflation.
- **The source's search is not counted.** The DSR deflates over the family's one trial. The dependency graph's tests, which found the edge, are not in that count.
- **The release dates before 1994 are estimates.** The late rule shows that the result does not need them to be right, but the rule's own decisions before 1994 rest on them. The CPI's values are also its latest, with seasonal factors revised since.
- **The fund is a mutual fund.** It trades once a day at its net asset value. The fund's own rules on frequent trading and any redemption fee are not modelled. A fill on the day of the signal is not certain.
- **The early prices are not clean.** The data-quality check finds many flat runs and large moves, mostly before 1990. A fund's adjusted closes from Yahoo Finance are not a total-return index.
- **The tail is heavy and the prices are stale.** The lower tail exponent of 1.55 suggests that the variance may not be finite. The daily returns have positive autocorrelation, so the daily Sharpe ratios are too high and their standard errors, which assume independent returns, are too small. The monthly ratios are the safer reading.
- **Equity factors only.** The factor fit uses the Fama–French equity factors (#1842), not credit and term factors (#1919).
- **Past inflation only.** The rule reads past prices, which the market already knows. A measure of expected inflation, such as the Cleveland Fed's, could step out sooner. The strategy's YAML records it as a dataset that it wants.

## Conclusion

The speed of US inflation timed high-yield bonds well from 2020 to 2022, and not before. Over 46 years, the rule's Sharpe ratio is above the fund's (0.46 against 0.43, or 0.37 against 0.31 on monthly returns), with two fifths of its drawdown. But the fund held at the rule's mean exposure matches that ratio, the alpha has a t-statistic of 1.26, and 7.5% of wrong timings do as well. On the data that the dependency graph saw, the rule trailed the fund. After UK tax, which treats each gain on the fund as income, the rule trails the fund over the whole span, and leads it only after 2020. Its paper trade should expect to look like the fund held half the time, until a rise of inflation tests it.

**What could make it fail.** Capacity is a small concern: the rule trades a large public fund at most four times a year. Crowding is unlikely to matter, since the CPI is one of the most watched series in the market. That is also a strong reason to doubt the rule, because markets that watch a series closely should price its news quickly. A change of the market's rules would matter more. If Vanguard enforced its frequent-trading policy against the rule's round trips, or if the Bureau of Labor Statistics changed the CPI's timing, the rule could not run as tested. The result that would refute the claim is a rise of inflation over a year or more in which the rule holds bills and the fund beats them. A second is a fall in high yield of more than 15% while the CPI slows and the rule holds the fund.

**What paper trading must show.** The paper-trading-length paper of this project gives the set length of a forward test as $6.18/S^2$ years, for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the measured daily 0.46, that is 29.2 years, and at half of it, 116.7 years. At the monthly 0.37, which allows for the stale prices, it is 45.2 years. So a paper trade cannot settle the Sharpe ratio. It can check two things. First, in quiet times, the rule should track the fund at 48%, and fall short of it by no more than it did from 1990 to 2019. Second, the paper trade must run until the CPI's three-month rise stays above a quarter of its twelve-month rise for four quarters or more. The rule must then hold bills, and the fund must earn less than bills over that run. That is the one claim of the thesis that the sample supports, and it supports it once.

## Addendum: the verdict on the window after the build

From protocol version 8 (#2744, 11 December 2026), the harness judges a strategy that names a graph edge on the periods after the build only. The build saw every day before 1 January 2020, so only the later days are evidence. The rerun reads 1,745 days from 2 January 2020 to 10 December 2026. The verdict stays *paper trade*. The DSR over the one trial falls from 0.999 to 0.963, still above the level of 0.95. StepM still rejects a zero alpha at a family-wise error of 10%. The mean excess return over the fund after costs and tax is $+0.0080\%$ a day. The rule held the fund 38.9% of those days. The whole span stays in the record as a report, and the sections above describe it. The verdict now rests on seven years of out-of-sample data, which is short for a quarterly rule, so the case for a long paper trade in the discussion still holds.

## Addendum: the verdict under protocol version 9

From protocol version 9 (#2745, 12 December 2026), the probabilistic and deflated Sharpe ratios allow for the serial correlation of the returns. The harness now uses the variance of López de Prado et al. (2026), with the lag-1 autocorrelation $\hat\rho_1$ of the excess over bills, at the threshold and not at the estimate. Each Sharpe ratio a year is now scaled by Lo's (2002) $\eta(q)$ for AR(1) returns, not $\sqrt{q}$. The rule's returns are the same as in the version 8 rerun, the 1,745 days from 2 January 2020. Their $\hat\rho_1$ is 0.206, and the Ljung–Box test at 10 lags rejects no autocorrelation with $p < 10^{-17}$. Holding the fund on stale prices makes the days move together, which is the reason the appendices also report monthly returns. A positive $\hat\rho_1$ makes the Sharpe ratio less certain. So the DSR over the one trial falls from 0.963 to 0.921, below the level of 0.95, and **the verdict changes from *paper trade* to *rejected***. The old formula on the same returns gives 0.963 again, so the formula alone moves the verdict. At $\hat\rho_1 = 0.206$, $\eta(252)$ is 12.9, not 15.9, so a daily Sharpe ratio is 19% smaller a year than the sections above say. This agrees with their monthly ratio of 0.37 against the daily 0.46. The paper keeps its findings. The rule is not a paper trade now, and the case for a long paper trade in the discussion lapses until a longer span after the build supports it.

## Addendum: the rule on a market price

The discussion asks whether the fund's stale prices make the rule's edge, and whether the rule escaped a rate effect or a credit effect in 2022. It names an index of high-yield bonds with dealer prices as the test. The long history of the ICE BofA US High Yield Index is paid, and FRED serves only its last three years. So the test uses HYG, the iShares ETF of high-yield bonds, which trades on an exchange (#2747). The rule and its dates do not change, and only the fund does. These runs are diagnostics, not trials, and the verdict does not read them. HYG starts in 2007, so they say nothing on the crises before it. Table 4 covers the days that both funds have, from 3 July 2007 to 14 December 2026. The run on VWEHX matches the recorded backtest to within $2 \times 10^{-6}$ on each day.

**Table 4.** The rule on each fund and each fund held, net of costs, over the same 4,894 days. The Sharpe ratios are over bills, and the autocorrelation is of the daily excess returns at a lag of one day.

| | Return a year | Sharpe ratio, daily | Sharpe ratio, monthly | Autocorrelation | Maximum drawdown |
| --- | --- | --- | --- | --- | --- |
| The rule on VWEHX | 5.19% | 1.14 $\pm$ 0.23 | 0.76 | 0.29 | 8.1% |
| VWEHX held | 4.44% | 0.57 $\pm$ 0.23 | 0.38 | 0.37 | 30.8% |
| The rule on HYG | 4.69% | 0.50 $\pm$ 0.23 | 0.48 | 0.00 | 22.6% |
| HYG held | 3.81% | 0.26 $\pm$ 0.23 | 0.27 | 0.00 | 35.2% |

On HYG the daily returns have no autocorrelation, and the rule's daily Sharpe ratio is about half of its ratio on VWEHX. On daily returns the rule leads its fund by 0.57 on VWEHX and by 0.24 on HYG. On monthly returns, where staleness matters less, it leads by 0.38 and 0.21. So a little under half of this rule's monthly lead is absent on a market price. The rule's alpha over the fund is 2.49% a year on VWEHX (t = 2.78) and 2.25% on HYG (t = 1.90). Neither lead is beyond chance: the studentised test of the two monthly Sharpe ratios gives p = 0.22 on VWEHX and 0.35 on HYG. The drawdown shows where the funds differ. The rule went back into the fund at the start of January 2009. From then to 9 March, HYG held lost 17.2% and VWEHX 2.1%. So the rule's small drawdown in the crisis holds for this fund, and not for the market. HYG also holds other bonds than VWEHX, and its price can move away from the value of its bonds. This test cannot tell those causes from stale prices.

Table 5 splits HYG's loss of 2022. The Treasury part is the excess return over bills of IEF, the iShares ETF of Treasury bonds of 7 to 10 years, times the ratio of HYG's duration to IEF's. The rest is the credit part. The ratio is an assumption, because we found no published durations for 2022. [This project's paper on the two funds](../hyg-ief-relative-momentum/README.md) takes about 4 and 7.5 years, a ratio of 0.53. So the table gives three ratios around 0.5.

**Table 5.** The sum of HYG's daily excess returns in 2022, in %, as a Treasury part and a credit part, by the ratio of the durations. The last three rows cover the 189 days on which the rule held bills.

| Days | Ratio | Excess return | Treasury part | Credit part |
| --- | --- | --- | --- | --- |
| All of 2022 | 0.4 | −13.6 | −7.3 | −6.3 |
| All of 2022 | 0.5 | −13.6 | −9.1 | −4.5 |
| All of 2022 | 0.6 | −13.6 | −10.9 | −2.7 |
| The rule in bills | 0.4 | −16.3 | −6.7 | −9.6 |
| The rule in bills | 0.5 | −16.3 | −8.3 | −7.9 |
| The rule in bills | 0.6 | −16.3 | −10.0 | −6.3 |

Rates were the larger part of the year's loss: 67% of it at a ratio of 0.5, and 54% to 80% over the range. The rule held bills until the start of October, and HYG's loss over those days was larger than the year's. Rates were 51% of it, and 41% to 61% over the range. So the rule's escape of 2022 was about half a rate effect and half a credit effect.

The runs are in [`market_price.jsonl`](market_price.jsonl), and [`scripts/high_yield_market_price.py`](../../scripts/high_yield_market_price.py) makes them again from the shared local store.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Cochrane, J. H., & Piazzesi, M. (2005). *Bond risk premia*. American Economic Review, 95(1), 138–160. [doi.org/10.1257/0002828053828581](https://doi.org/10.1257/0002828053828581).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M., Lipton, A., & Zoonekynd, V. (2026). *How to use the Sharpe ratio* (ADIA Lab Research Paper Series, No. 19). [SSRN 5520741](https://ssrn.com/abstract=5520741).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Welch, I., & Goyal, A. (2008). *A comprehensive look at the empirical performance of equity premium prediction*. The Review of Financial Studies, 21(4), 1455–1508. [doi.org/10.1093/rfs/hhm014](https://doi.org/10.1093/rfs/hhm014).

## Appendices

### Appendix A: Reproduce

The backtest pulls Yahoo Finance's `VWEHX` bars and FRED's `CPIAUCSL` and `DTB3` into the local store, and records the run. The experiments then rebuild the run from the same store, check it against the record, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py vwehx-cpi-easing
uv run python scripts/cpi_easing_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_cpi_easing.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt net run differs from `backtests/vwehx-cpi-easing.json` by more than $10^{-6}$ on any day. The random timings and the bootstrap use seed 0. The code is in [`scripts/cpi_easing_experiments.py`](../../scripts/cpi_easing_experiments.py) and [`scripts/cpi_easing_figures.py`](../../scripts/cpi_easing_figures.py), which reuse [`scripts/lending_experiments.py`](../../scripts/lending_experiments.py), [`scripts/lending_model.py`](../../scripts/lending_model.py) and [`scripts/lending_figures.py`](../../scripts/lending_figures.py). The results are in [`results.jsonl`](results.jsonl).

### Appendix B: Who did the work

A draw of the repository's experiment loop proposed the edge. Claude Opus 5.5, a model of Anthropic, wrote the strategy's thesis before its test, ran the backtest and the experiments, and wrote this paper. The maintainer set the evaluation protocol and the rule that each strategy with the verdict "paper trade" gets a paper.
