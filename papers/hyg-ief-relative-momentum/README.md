# High Yield or Treasuries by Six-Month Return: One Crisis and No Edge Since 2010

A monthly rule holds HYG, a fund of high-yield corporate bonds, or IEF, a fund of 7–10 year Treasury bonds, whichever had the higher total return over the last 126 trading days. We test it net of trading costs, with UK tax in the evaluator's excess test, against both funds held in equal shares. The rule could first choose HYG in November 2007, and from then to December 2026 it earned 5.25% a year against the benchmark's 3.33%. Its Sharpe ratio over bills was 0.54 against 0.33, but its maximum drawdown was 25.6% against 17.3%. Its deflated Sharpe ratio was 0.991 over one trial, so the evaluator gave it the verdict "paper trade". The lead comes from one episode. The rule held IEF from November 2007 to April 2009 and gained 17.2% in 2008, when the benchmark lost 1.4%. With 2007 to 2009 given the benchmark's returns, the rule's Sharpe ratio less the benchmark's falls from 0.22 to 0.02. From 2010 the rule's Sharpe ratio was 0.36 against 0.35. Its choice beat the other fund in 54.9% of months, with a t-statistic of 1.04, and random months in HYG matched it in 11% of draws. In 2022, when both funds fell, the rule lost 20.7% against 13.4%. A paper trade cannot test an edge this small: at the gap's Sharpe ratio since 2010, a test needs about 487 years.

**Status:** Preprint. Work left: #1838 (IEF's quoted spread, which lowers the cost of each switch, and the rerun of this record).

## Note of 20 December 2026

From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the rule's monthly Sharpe ratio over the bills, after costs and tax, beats its benchmark's by 0.016, with a one-sided p-value of 0.37 over 287 months. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Introduction

Time-series momentum is the finding that an asset's own past return predicts its next return. Moskowitz et al. (2012) report it in each of 58 futures markets from 1985 to 2009, government bonds among them. Their markets are futures on one asset each, and they do not test credit, nor the return of one bond fund over another. A rule that holds whichever of two bond funds has the stronger recent return applies their idea to the gap between the funds. Between a high-yield fund and a Treasury fund, that gap is mainly the return of the credit spread, less a gap in duration, so the rule bets that the spread's recent direction persists.

The thesis behind the rule names a mechanism. The default cycle is slow, and downgrades, fund outflows and forced sales of bonds that fall below a mandate's rating come in waves. So a widening of the spread that has gone on for months should go on for another month. The holders who would lose to the rule are the forced sellers of high yield late in a widening, and the investors who stay in Treasuries through a long recovery of credit. Treasuries also tend to gain in a flight to safety, so the rule should hold the safer fund in most of the months when credit fails.

What earlier work leaves open is whether such a switch earns anything outside a credit crisis, after costs, on funds that an investor can buy. The record that the project's harness produced passes every check that sets the verdict, so the rule is to be paper traded. This paper asks where its lead comes from, and whether a paper trade can tell a real edge from the one crisis in its sample. The question belongs to the project's research question on whether a paper-trade verdict survives a closer look at its record (`docs/research-questions.md`).

The paper makes four contributions:

- It shows that the rule's lead over the benchmark comes from 2008, when it held Treasuries through the credit crisis, and that it is near zero without the years 2007 to 2009.
- It measures the rule's monthly choice from 2010: a hit rate of 54.9%, a t-statistic of 1.04, and a Sharpe ratio that random months in HYG match in 11% of draws.
- It gives two likely causes of the rule's larger loss than the benchmark's in 2022: both funds fell, so the rule had no safe choice, and its signal measured rates as much as credit.
- It gives the length of a paper trade that could detect the edge, and finds it far beyond any useful horizon.

## Related work

Moskowitz et al. (2012) is the rule's source. They run pooled regressions of each futures contract's return on its own lagged return, and build a diversified portfolio of the signs of past 12-month returns, with a gross Sharpe ratio above 1 from 1985 to 2009. They note that the portfolio lost sharply from March to May 2009, as the crisis ended, after large gains in late 2008. This rule differs from theirs in five ways. It trades two funds, not 58 futures. It ranks one fund against the other, where they take a position in each asset by its own sign. It uses six months, not twelve. It does not scale its position to a target volatility, where they scale each position to 40% a year. And it is always invested, with no position in cash. So it is a relative momentum rule on one pair, which the source does not test.

Huang et al. (2020) argue that the evidence for time-series momentum is weak asset by asset. Of 55 assets, the 12-month return predicts the next month significantly at 5% in only 3, and a rule that holds each asset by the sign of its historical mean earns about as much. With positions scaled by volatility, time-series momentum earns more than that rule, by 0.42% a month (p = 0.07). Their critique bears on this paper directly. A rule that holds HYG most of the time earns HYG's higher mean return, whether or not the recent return predicts anything, so the test of the signal must separate the two. The random-timing null below does that: it keeps the rule's count of months in HYG and moves them at random.

Hurst et al. (2017) report a trend-following portfolio from 1880 to 2016 that was positive in 8 of the 10 largest drawdowns of a portfolio of 60% stocks and 40% bonds. Their trend rule did best in large up and down years for stocks, and this rule also made its lead in a crisis, in 2008. They also report a Sharpe ratio of 0.41 from 2010 to 2016, about half that of their full sample, so trend rules in general were weaker after the crisis. A short sample with one crisis gives little evidence on a rule's return outside crises. Asness et al. (2013) find cross-sectional momentum in ten government bond markets, but with a Sharpe ratio of only 0.17, among the lowest of their eight markets. That weak result is a reason to expect little from momentum in bonds, before any test of this rule.

Earlier rules in this project's registry tested nearby ideas, and each was rejected. `bond-etf-tsmom-12m` held bond funds by their own 12-month returns, with a Sharpe ratio of 0.20 against 0.23 for its benchmark. `bond-etf-risk-adj-momentum` ranked bond funds by risk-adjusted momentum, with 0.14 against 0.21. `hyg-total-return-trend` held HYG above its 20-day mean, with 0.08 against 0.24. This rule differs from them by ranking only two funds whose gap is mainly credit, and by never holding cash.

The evaluation follows the project's protocol. The deflated Sharpe ratio of Bailey and López de Prado (2014) adjusts the Sharpe ratio for the number of trials and for the skewness and kurtosis of returns. The StepM procedure of Romano and Wolf (2005) controls the family-wise error of the test of a zero alpha. The interval on the difference of two Sharpe ratios uses the circular block bootstrap of Politis and Romano (1992). Their theorems are for the sample mean, so the use for a difference of Sharpe ratios, and the block of 63 days, are our choices. Lo (2002) shows that serial correlation changes how a Sharpe ratio scales with time. The harness annualises its own Sharpe ratios with his correction, but the tables here assume independent daily returns. The paper on [paper-trading length](../paper-trading-length/README.md) gives the length of a forward test that can detect a given Sharpe ratio. The paper on [high-yield bonds and lending standards](../hyg-lending-standards/README.md) found that a filter on HYG also earned most of its lead by staying out of HYG in 2008.

## Method

**The rule.** Let $P^{k}(t)$ be the price of fund $k$ on trading day $t$, with distributions reinvested, where $k$ is $H$ for HYG or $I$ for IEF. At the start of each month, on day $t$, the rule scores each fund by its total return over the last 126 trading days, about six months:

$$s^{k}(t) = \frac{P^{k}(t)}{P^{k}(t-126)} - 1, \quad k \in \{H, I\}.$$

It then holds the fund with the higher score, with the whole book, for the month. It never holds cash. The rule has two parameters, the window of 126 days and the choice of the top one fund. The thesis gave one value of each before the test, and no other value was tried. HYG lists on 11 April 2007. Until it has 126 daily returns, the rule can hold only IEF. Its first choice is at the start of November 2007.

**Data and venue.** Daily prices come from Yahoo Finance, adjusted for distributions, from 4 February 2003 to 11 December 2026, 6,003 daily returns. HYG trades on NYSE Arca and IEF on Nasdaq, both regulated venues. Idle cash earns the three-month Treasury bill rate, FRED series `DTB3`, but the rule never holds it. Each fill pays the fixed fee of Interactive Brokers for US stocks and half the spread. HYG's spread is the issuer's quoted 1 basis point from 2024, and the harness's estimate from the daily high, low and close before then. IEF has no quoted spread in the registry, so each of its trades pays the estimate, which is mostly the bar's volatility, not the spread. Issue #1838 would register IEF's quoted spread of 1 basis point and rerun this record.

**Tax.** The tax regime is the United Kingdom's, with open positions not sold at the end. A fund that is not on HMRC's list of reporting funds is taxed on its gains as income, at the holder's marginal rate. HYG is not on [HMRC's list](https://www.gov.uk/government/publications/approved-offshore-reporting-funds), and IEF has been on it only since March 2024. So the harness taxes most of the rule's gains as income. The daily returns of the record are net of costs and of the US tax withheld on distributions, which the harness credits on their pay dates. The benchmark's are net of the same. The evaluator's excess test is after all tax.

**The measures.** The Sharpe ratio is the mean daily return over bills divided by its standard deviation, times $\sqrt{252}$. The return a year compounds the total return over the calendar span. The maximum drawdown is the largest fall of compounded wealth from a peak, as a share of the peak. Turnover is the mean absolute change of weight a day. The tables give the rule net of costs and before the tax on gains. HYG and IEF alone are given as total returns, before any cost or tax. They show what each fund earned, not what an investor kept.

**The verdict.** The project's evaluator gives one of three verdicts: rejected, candidate, or paper trade. A paper trade is a forward test with no money at risk, on data that the rule has not seen, before any capital is committed. The verdict "paper trade" needs three things. The deflated Sharpe ratio over the trials of the family must be at least 0.95. StepM must reject a zero alpha at a family-wise error of 10%. The mean excess return over the benchmark, after costs and tax, must be above zero. The harness also checks the rule against a planted look-ahead oracle. Look-ahead bias is the use of information that was not public at the time of the trade. Data snooping is the search of many rules on one sample. The trial count and the deflated Sharpe ratio adjust for it. This rule is the only trial of its family. Its author knew the history of 2008 when the thesis was written, so the count of one trial understates the selection.

**The benchmark.** The benchmark holds HYG and IEF in equal shares, reset to equal shares each month. Before HYG lists, it holds IEF only. The harness splits the record at 31 December 2009, the end of the sample of Moskowitz et al. (2012). The days after that date are out of sample for the source, although not for the author of the thesis, who knew the history.

**Holdings.** The record gives the rule's daily return and the benchmark's, but not the fund held. On most days the rule's return equals one fund's, so the study gives each day to the nearer fund. A run of fewer than five days in one fund is a day on which both funds moved alike, so it takes the fund of the run before it. The result matches the held fund's total return within 0.01 percentage point on 99.4% of the days that are neither the first day of a month nor the day of a switch. On those other days, the rule pays costs, the tax withheld on a distribution, or part of each fund's return.

**The span.** From February 2003 to April 2007, the rule and the benchmark both hold IEF only. From April to October 2007, the benchmark also holds HYG, but the rule cannot yet choose it. So those years add nothing to a test of the rule's choice. The tables below start in November 2007, the rule's first choice, and give 4,808 daily returns. The harness's own figures, which start in 2003, are quoted as such.

**The tests.** The monthly signal is the chosen fund's return in the month less the other fund's. Its hit rate is the share of months in which it is positive, and its t-statistic is its mean over its standard error. A regime is a group of months by the signs of the two funds' returns in the month. The groups are ex post: they show where the gains and losses came from, not what the rule could know. The random-timing null holds HYG in as many whole months as the rule did, chosen at random, and IEF in the other months, with no costs. We draw 10,000 such paths with seed 0, and compare each path's Sharpe ratio with that of the rule's own months, also with no costs. The leave-out test gives the days of some years the benchmark's returns, as if the rule had held both funds then, and measures the rule's Sharpe ratio less the benchmark's again. The bootstrap interval on that difference resamples the paired daily returns in circular blocks of 63 days, about one quarter, with 5,000 replicates and seed 0.

**What this paper does not run.** Every return here comes from the recorded backtest, `backtests/hyg-ief-relative-momentum.json`. The funds' adjusted closes serve only to find the fund held and to give HYG's and IEF's own returns. The study reruns no backtest, so it adds no trial to the family, and it tests no other window. Figure 1 animates the build-up of the four series, one period at a time, because the argument is about when the lead was made.

## Does the rule beat the benchmark?

Over the span from its first choice, the rule beat the benchmark on return and on Sharpe ratio, but not on drawdown (Table 1). It earned 5.25% a year against 3.33%, with more volatility, so its Sharpe ratio over bills was 0.54 against 0.33. Its maximum drawdown was 25.6% against 17.3%. It also beat each fund alone on Sharpe ratio: HYG earned 4.67% a year with a Sharpe ratio of 0.34 and a drawdown of 34.2%, and IEF earned 2.97% with 0.24. On these numbers, the switch looks better than either fund and better than a fixed mix of the two.

**Table 1.** The rule net of costs and before the tax on gains, the benchmark, and each fund alone, from 1 November 2007 to 11 December 2026 (4,808 daily returns). HYG and IEF are total returns before any cost or tax. The Sharpe ratio is over bills, a year.

| | The rule, net | HYG and IEF in equal shares | HYG | IEF |
| --- | --- | --- | --- | --- |
| Total return | +165.8% | +86.9% | +139.3% | +74.9% |
| Return a year | 5.25% | 3.33% | 4.67% | 2.97% |
| Volatility a year | 7.19% | 6.09% | 10.83% | 6.98% |
| Sharpe ratio | 0.54 | 0.33 | 0.34 | 0.24 |
| Maximum drawdown | 25.6% | 17.3% | 34.2% | 23.9% |

Every check that sets the verdict passed. Over the harness's full record from 2003, the rule's Sharpe ratio was 0.48 against the benchmark's 0.28, and its deflated Sharpe ratio was 0.991 over one trial. StepM rejects a zero alpha at a family-wise error of 10%. The harness's exposure null puts the rule at its top percentile (p = 0.001). Before the tax on gains, the rule's mean excess over the benchmark was 0.0063% a day. After UK tax it was 0.0020% a day, still above zero, so tax takes about two thirds of the gap. Costs, summed over the run as a share of capital, were 16.1%, and they take 5% of the Sharpe ratio before costs. The turnover was 1.28% a day: the rule switched funds 38 times, about twice a year.

Four checks warn without changing the verdict. The bad-tick check flags 50 daily moves of the two funds as more than four standard deviations. They include HYG's moves of September and October 2008 and of March 2020, which we read as real moves in a crisis, not bad prints. We did not check each move against a second source. The lower tail exponent of the returns is 2.92, under 4, so errors that rest on kurtosis may not hold. The benchmark-tickers check notes that HYG lists late. The data-quality check flags two suspect moves in HYG, the first on 17 September 2008.

The equity factors explain almost nothing of the rule's returns. On the five factors of Fama and French and momentum, from Kenneth French's library, the rule's alpha is 3.1% a year with a standard error of 1.4%, and the $R^2$ is 0.023. The loadings on size (+0.046) and on value (−0.064) are significant but small. The factors include no credit or term factor, which would explain most of a bond fund's returns. Issue #1919 holds factor sets for markets other than US stocks.

## Where does the lead come from?

The lead comes from 2007 to 2009, and mostly from 2008. Figure 1 builds up the growth of 1 one period at a time. By the end of 2009, the rule was 30% ahead of the benchmark in wealth. It ended 42% ahead, so the 17 years after 2009 added less than the 26 months before. Table 2 gives each period. From November 2007 to December 2009, the rule earned 17.6% a year against 4.0%. From 2010 to 2019, it earned more than the benchmark but with more risk, and its Sharpe ratio was lower, 0.84 against 1.04. From 2020 to 2026, it earned 0.96% a year against 1.07%.

![Figure 1, animated: the growth of 1 in the rule, the benchmark, HYG and IEF from November 2007, built up one period at a time, with the months in HYG shaded.](media/growth.svg)

**Figure 1.** The growth of 1 at each month end, from November 2007, the rule's first choice. The rule is net of costs. The shaded months are those in which the rule held HYG. The animation adds 2007–2009, then 2010–2019, then 2020–2026. The last frame shows every period.

**Table 2.** The rule and the benchmark by period, net of costs and before the tax on gains. The Sharpe ratio is over bills, a year.

| Period | Days | Return a year, rule | Return a year, benchmark | Sharpe ratio, rule | Sharpe ratio, benchmark | Maximum drawdown, rule | Maximum drawdown, benchmark |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Nov 2007–2009 | 546 | 17.61% | 4.03% | 1.45 | 0.32 | 8.3% | 16.2% |
| 2010–2019 | 2,516 | 5.76% | 4.77% | 0.84 | 1.04 | 8.7% | 6.7% |
| 2020–2026 | 1,746 | 0.96% | 1.07% | −0.25 | −0.26 | 25.6% | 17.3% |
| 2010–2026 | 4,262 | 3.76% | 3.24% | 0.36 | 0.35 | 25.6% | 17.3% |

The harness's split at the source's date tells the same story. Before 31 December 2009, the rule's Sharpe ratio was 1.04 against the benchmark's 0.52. After it, 0.60 against 0.62. These two pairs differ from Table 2, because the harness's split measures total returns, not returns over bills, and starts in 2003. Both measures agree that the rule's lead is gone after the source's sample end.

The year 2008 alone gives most of the lead (Figure 2). The rule held IEF through the whole year, because IEF's six-month return was the higher at each month's start. IEF gained 17.9% and HYG lost 17.6%, so the rule gained 17.2% and the benchmark lost 1.4%. In 2009 the rule moved to HYG in May and caught most of HYG's recovery, for a lead of 7.6 percentage points. In the 17 years after 2009, the yearly gap was between −7.3 and +5.7 points. Those 17 gaps sum to +11.5 points, against +28.9 points in the 26 months to December 2009.

![Figure 2: the rule's return less the benchmark's in each calendar year from 2007 to 2026, with the share of each year's days in HYG.](media/years.svg)

**Figure 2.** The rule's return less the benchmark's in each calendar year, net of costs, in percentage points. The year 2007 starts in November. Under each bar is the share of the year's days on which the rule held HYG.

The leave-out test measures how much the lead rests on these years (Figure 3, right). Over the span from November 2007, the rule's Sharpe ratio less the benchmark's is 0.22. With 2008 given the benchmark's returns, it falls to 0.08. With 2007 to 2009 given the benchmark's returns, it falls to 0.02. Taking out 2020 leaves 0.18, and taking out 2022 raises it to 0.30, because 2022 was the rule's worst year. So the rule's whole edge over the span is the credit crisis, less the loss of 2022.

## Does the monthly choice predict the next month?

The signal of the rule is the choice of a fund each month, and Table 3 measures it. Over all 230 months from November 2007, the chosen fund beat the other in 56.5% of months, by a mean of 0.40 percentage point, with a t-statistic of 1.82. In the 26 months to December 2009, the hit rate was 69.2% and the mean gap 2.08 points. From 2010, the hit rate was 54.9% and the mean gap 0.19 point, with a t-statistic of 1.04. From 2020, the t-statistic was 0.26. None of these t-statistics reaches the level of 1.96 that a two-sided test at 5% needs.

**Table 3.** The chosen fund's return in each month less the other fund's, by period. The gap is twice the gap of the choice over an equal split of the two funds. The returns are total returns before costs.

| Period | Months | Months in HYG | Hit rate | Mean gap a month | t-statistic |
| --- | --- | --- | --- | --- | --- |
| Nov 2007–2026 | 230 | 145 | 56.5% | 0.40% | 1.82 |
| Nov 2007–2009 | 26 | 8 | 69.2% | 2.08% | 1.58 |
| 2010–2019 | 120 | 71 | 55.0% | 0.27% | 1.10 |
| 2020–2026 | 84 | 66 | 54.8% | 0.07% | 0.26 |
| 2010–2026 | 204 | 137 | 54.9% | 0.19% | 1.04 |

The random-timing null asks whether the rule's months in HYG were better placed than chance (Figure 3, left). From 2010, the rule held HYG in 137 of 204 months. Before costs, its own months gave a Sharpe ratio of 0.54. Paths that held HYG in 137 months chosen at random gave a mean of 0.37, with a standard deviation of 0.14. They reached the rule's value in 11.5% of draws. Over the whole span from November 2007, the rule's months gave 0.71, and random months reached it in only 0.39% of draws. The difference between the two spans is the crisis of 2007 to 2009. From 2010, the rule's timing is not distinguishable from chance at the 5% level.

![Figure 3: left, a histogram of the Sharpe ratios of random months in HYG from 2010, with the rule's line in its right tail. Right, the rule's Sharpe ratio less the benchmark's, as recorded and with named years given the benchmark's returns.](media/tests.svg)

**Figure 3.** Left: the Sharpe ratio over bills, before costs, of 10,000 paths that hold HYG in 137 of the 204 months from 2010, chosen at random, and IEF in the rest. The line marks the rule's own months. Right: the rule's Sharpe ratio less the benchmark's, net of costs, from November 2007, as recorded and with the named years given the benchmark's returns.

The bootstrap gives the same answer for the net returns. Over the span from November 2007, the 95% interval on the rule's Sharpe ratio less the benchmark's runs from −0.18 to +0.63, and 15.8% of replicates are at or below zero. From 2010, the difference is 0.02, with an interval from −0.35 to +0.38, and 47.4% of replicates are at or below zero. So the full span's lead is not significant at 5% by this test either, although the deflated Sharpe ratio passed. The deflated Sharpe ratio tests the rule's Sharpe ratio over bills, which is mostly the return of holding bonds, whereas the bootstrap tests the difference from the benchmark. With one trial, the deflated Sharpe ratio is in effect the probability that the rule's Sharpe ratio is above zero, so it says little about the choice of fund.

## In which months does the rule gain or lose?

Grouping the months by the signs of the two funds' returns shows where the gap over the benchmark comes from (Table 4). In the 39 months of credit stress, when HYG fell and IEF rose, the rule held HYG in only 36% of them, and it gained 0.96 point a month over the benchmark. Those months give a summed gap of 37.6 points. In the 84 months when both funds rose, the rule lost 0.25 point a month, a summed loss of 21.1 points, because it often held the fund that rose less. The 62 months when HYG rose and IEF fell gave almost nothing.

**Table 4.** The months from November 2007, grouped by the signs of HYG's and IEF's total returns in the month. The gap is the rule's monthly return less the benchmark's, net of costs. The groups are ex post.

| Months in which | Months | Share in HYG | Mean gap a month | Summed gap |
| --- | --- | --- | --- | --- |
| HYG fell and IEF rose: credit stress | 39 | 36% | +0.96 points | +37.6 points |
| Both fell | 45 | 71% | +0.41 points | +18.7 points |
| Both rose | 84 | 74% | −0.25 points | −21.1 points |
| HYG rose and IEF fell | 62 | 60% | +0.01 points | +0.6 points |

The pattern agrees with the thesis in one respect. In months of credit stress, the rule was mostly in Treasuries, and it gained. But most of those months are in 2008, and the rest of the gain is spread thinly. In calm months, the rule's switching costs it a little, because six-month leadership between the two funds turns over before the next month pays.

## What happened in 2022?

The rule's largest drawdown is 25.6%, from 15 September 2021 to 9 November 2022, against the benchmark's 17.3% over almost the same dates. In 2022 the Federal Reserve raised rates quickly, and both funds fell: HYG by 11.0% and IEF by 15.2%. The rule lost 20.7%, more than either fund. It held HYG on 83% of the year's days, and it switched five times in the year. A rule that ranks two funds against each other must hold one of them, so it has no defence when both fall. The thesis expected a smaller loss than the benchmark because it considered only credit crises, in which Treasuries gain.

A second likely cause is in the funds' durations. IEF holds Treasury bonds of 7 to 10 years, and the thesis gives its duration as about 7.5 years, against about 4 for HYG. So HYG's return less IEF's is the spread's return plus a bet against duration. When rates rise, HYG tends to beat IEF even if the spread does not change. So in 2022 the rule's signal measured rates as much as credit. That is a different bet from the one the thesis describes.

## What could make it fail?

Capacity and crowding are unlikely to be the risks. Both funds trade on regulated exchanges every day, and HYG's issuer quotes a spread of 1 basis point, so a family office's trades twice a year are small against their markets. What could make the rule fail is the market itself. The rule's edge is the gap between credit and Treasuries in a credit crisis. If the next large fall in credit comes with rising rates, as in 2022, Treasuries will not protect, and the rule will lose more than the benchmark. If the next crisis is short, as in March 2020, a six-month window reacts too late: the rule moved to IEF in February 2020, but back to HYG only in October.

The result that would refute the thesis is already in the record. The thesis stated three tests: a higher Sharpe ratio than the benchmark, a smaller largest loss, and an edge after 2009. The first passes, the second fails, and the third fails. A paper trade would refute it again if the rule's monthly gap over the benchmark is not positive across a full credit cycle.

## What must a paper trade show?

A paper trade cannot test this rule's edge in a useful time. By the first-order length of the paper on paper-trading length, a one-sided test at 5% with 80% power needs about $6.2/S^2$ years, where $S$ is the live annual Sharpe ratio. At the rule's Sharpe ratio over bills from November 2007, 0.54, that is 21 years, and at its Sharpe ratio from 2010, 0.36, it is 47 years. Both numbers test the rule's return over bills, which is mostly the return of holding bonds. The edge over the benchmark is smaller. The Sharpe ratio of the rule's daily return less the benchmark's was 0.29 from November 2007, which needs 73 years, and 0.11 from 2010, which needs 487 years.

So a paper trade can check only that the rule runs as specified: that it switches at each month's start to the fund with the higher six-month return, and that its fills and costs match the backtest. It cannot show an edge before the rule goes live. The one result that a paper trade could give quickly is a crisis. If credit falls hard while Treasuries rise, a rule that holds Treasuries through the fall would show the mechanism again. If it does not, the thesis is refuted. Without a crisis, a paper trade of any length that the project can wait for leaves the question open.

## Discussion

The record's verdict and this paper's reading of it differ for a clear reason. The evaluator tests the rule's Sharpe ratio over bills, and its excess over the benchmark after costs and tax. Both pass over the full record, because 2008 gave the rule a large lead that later years did not take back. But the lead is one episode. A reader in 2009 knew that holding Treasuries through 2008 was right, and the source of the rule was published in 2012. From 2010, the rule earned the same Sharpe ratio as the benchmark. Its choice of fund beat the other in 55% of months, and random months in HYG did as well in one draw in nine.

Two other explanations fit the result as well as the thesis does. First, the rule may simply have held the fund with the higher mean return more often, as Huang et al. (2020) argue for time-series momentum in general. The rule held HYG in 67% of months from 2010, and HYG alone earned a Sharpe ratio of 0.45 from 2010, more than the rule's 0.36. Second, the rule's gain in 2008 may be a property of any defensive rule that holds Treasuries in a crisis, not of the six-month window. The paper on [high-yield bonds and lending standards](../hyg-lending-standards/README.md) found the same: its filter's lead over HYG came from staying out in 2008. Hurst et al. (2017) report a similar pattern over a century: trend rules did best in large market moves, and gained in most of the largest drawdowns of a stock and bond portfolio. The present record has one such crisis, so it cannot separate a rule that times credit from a rule that was lucky in one year.

The weak result agrees with what the literature leads one to expect from bonds. Asness et al. (2013) find a Sharpe ratio of 0.17 for cross-sectional momentum in government bonds, among the weakest of their markets. A switch between two bond funds is a narrow bet. With 38 switches in 19 years, it has few independent decisions to show an edge.

## Limitations

- **One crisis.** HYG starts in 2007, so the record contains one full credit crisis and two short ones. The ICE BofA high-yield total-return index would give the spread's return from the 1980s, through the defaults of 1990 and 2001, but it is not a fund that an investor could have held.
- **The cost of IEF.** IEF's trades pay the harness's estimate from the daily range, not its quoted spread of about 1 basis point. This overstates the cost of each switch, and #1838 would fix it. The costs take only 5% of the Sharpe ratio before costs, so the fix would not change the reading of this paper.
- **Inferred holdings.** The record does not store the fund held. The study infers it from the daily returns, and it matches 99.4% of the days on which the rule does not trade.
- **Total returns for the funds.** HYG and IEF alone are total returns before costs and before the tax withheld on distributions, so they are slightly higher than an investor's net returns. The rule and the benchmark are net of both.
- **The annualisation.** The tables assume independent daily returns. The harness annualises with Lo's (2002) correction for serial correlation, and its numbers differ slightly from those here.
- **The factors.** The factor regression uses equity factors only. A credit and a term factor would explain more of the rule's returns, and #1919 holds that work.
- **The regimes.** The groups of Table 4 are ex post, and they say nothing about what the rule could have known.

## Conclusion

The rule that holds HYG or IEF by the higher six-month return beat its benchmark from 2007 to 2026, and the evaluator gave it the verdict "paper trade". But nearly all of its lead comes from November 2007 to 2009: it held Treasuries through 2008, then caught HYG's recovery in 2009. Without the years 2007 to 2009, its Sharpe ratio less the benchmark's is 0.02. From 2010, its monthly choice is not distinguishable from chance, and in 2022 it lost more than the benchmark because it could not leave both funds. No edge is left outside the 2008 crisis that this record can detect, and a paper trade cannot detect one in a useful time.

## References

- Asness, C. S., Moskowitz, T. J., & Pedersen, L. H. (2013). *Value and momentum everywhere*. Journal of Finance, 68(3), 929–985. [doi.org/10.1111/jofi.12021](https://doi.org/10.1111/jofi.12021).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Hurst, B., Ooi, Y. H., & Pedersen, L. H. (2017). *A century of evidence on trend-following investing*. Journal of Portfolio Management, 44(1), 15–29. [doi.org/10.3905/jpm.2017.44.1.015](https://doi.org/10.3905/jpm.2017.44.1.015).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest and its record, then the study and the figures. The study reads HYG's and IEF's adjusted closes from the shared local pull cache, which the backtest fills, and it stops if they no longer match the record:

```bash
uv run python scripts/backtest.py hyg-ief-relative-momentum
uv run python scripts/hyg_ief_study.py
uv run python scripts/paper_figures.py
```

The study's seed is 0 for the bootstrap and for the random-timing null. The unit's page is [strategies/hyg-ief-relative-momentum.html](https://open-familyoffice.com/strategies/hyg-ief-relative-momentum.html), and its thesis is `registry/strategies/hyg-ief-relative-momentum.md`.

### Appendix B: Each year

**Table 5.** Each calendar year's total return of the rule and the benchmark, net of costs, and of HYG and IEF before costs, with the share of the year's days in HYG. The year 2007 starts in November.

| Year | The rule | Benchmark | HYG | IEF | Days in HYG |
| --- | --- | --- | --- | --- | --- |
| 2007 | +3.9% | +1.2% | −1.2% | +4.1% | 0% |
| 2008 | +17.2% | −1.4% | −17.6% | +17.9% | 0% |
| 2009 | +16.7% | +9.1% | +28.5% | −6.6% | 67% |
| 2010 | +3.3% | +9.8% | +11.9% | +9.4% | 58% |
| 2011 | +12.1% | +10.6% | +6.8% | +15.6% | 58% |
| 2012 | +11.4% | +6.8% | +11.1% | +3.7% | 59% |
| 2013 | +4.8% | −0.9% | +5.8% | −6.1% | 100% |
| 2014 | +4.9% | +4.9% | +1.9% | +9.1% | 58% |
| 2015 | −4.1% | −2.2% | −5.0% | +1.5% | 17% |
| 2016 | +11.8% | +6.5% | +13.4% | +1.0% | 42% |
| 2017 | +3.3% | +3.8% | +6.1% | +2.6% | 92% |
| 2018 | +2.4% | −1.0% | −2.0% | +1.0% | 93% |
| 2019 | +8.7% | +10.5% | +14.1% | +8.0% | 17% |
| 2020 | +12.5% | +7.2% | +4.5% | +10.0% | 33% |
| 2021 | −0.0% | −0.2% | +3.8% | −3.3% | 92% |
| 2022 | −20.7% | −13.4% | −11.0% | −15.2% | 83% |
| 2023 | +10.4% | +6.8% | +11.5% | +3.6% | 91% |
| 2024 | +7.0% | +2.9% | +8.0% | −0.6% | 100% |
| 2025 | +3.1% | +7.6% | +8.6% | +8.0% | 66% |
| 2026 | −1.6% | −1.7% | −0.8% | −1.4% | 87% |
