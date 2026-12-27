# Platinum When It Is Cheap Against Gold and in an Uptrend: Less Risk, Not a Better Rule

A monthly rule holds platinum futures when two conditions hold: the ratio of the gold price to the platinum price is above its mean over the last three years, and platinum's return over the last twelve months is positive. Otherwise it holds Treasury bills. The rule is the second trial of its family. The first trial used the ratio alone, and the second adds the trend condition to avoid long falls of a cheap platinum. We test it from January 2004 to December 2026 on Yahoo Finance's back-adjusted continuous futures, net of costs. By the harness's estimator, the rule earned 7.3% a year with a Sharpe ratio of 0.40, against 0.19 for platinum held and 0.42 for the first trial. Its deflated Sharpe ratio over two trials was 0.971, and the evaluator gave it the verdict "paper trade". The trend condition halved the time in platinum and cut the maximum drawdown from 62.9% to 45.6%. But the first trial held at the same volatility, with the rest of the book in bills, has a drawdown of 47.2% and a slightly higher Sharpe ratio. Against platinum, the rule's lead rests on 2008. With platinum's returns in that year alone, its lead in Sharpe ratio falls from 0.24 to 0.03. After the end of 2019, the rule's Sharpe ratio was 0.31, below platinum's 0.34 and the first trial's 0.67. Random gates of the same size inside the first trial's months match the trend condition in 11% of draws. The record suggests that the trend condition bought less risk at the price of less return, much as a smaller position would, and that it adds no timing that the record can detect.

**Status:** Preprint. Work left: #2216 (the review of the source, Huang and Kilic, 2019).

## Note of 27 December 2026

From protocol version 18 (#4029), a future's daily roll moves to a near session that has a jump above 5% and more than 5 times the stated bar's gap. That rule moves five rolls in `PL` between 2008 and 2009. On the rerun at the record's time, the rule's Sharpe ratio over bills falls from 0.393 to 0.227, and its largest drawdown rises from 44.3% to 48.4%. Its deflated Sharpe ratio falls from 0.967 to 0.843 over 2 trials, so its verdict changes from *candidate* to *rejected*. The text below gives the record of the earlier protocol.

## Note of 25 December 2026

Yahoo gives platinum a volume of 0 on about 1,800 days, and the harness made no fill on such a day. It now reads that volume as unknown and makes the fill (#4191). On the rerun at the record's time, the rule's Sharpe ratio over bills rises from 0.332 to 0.393. Its deflated Sharpe ratio rises from 0.936 to 0.967, and its largest drawdown falls from 51.4% to 44.3%. So its verdict changes from *rejected* to *candidate*. The text and figures below are from the first run.

## Note of 22 December 2026

Protocol version 15 (#3492) charges square-root price impact (`Y = 0.5`) on each price fill and each futures roll. On the rerun at the record's time, the rule's Sharpe ratio over bills falls from 0.403 to 0.332, and its deflated Sharpe ratio falls from 0.971 to 0.936. So its verdict changes from *candidate* to *rejected*.

## Note of 20 December 2026

From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the rule's monthly Sharpe ratio over the bills, after costs and tax, beats its benchmark's by 0.048, with a one-sided p-value of 0.23 over 264 months. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Introduction

A rule that buys an asset because it is cheap can hold it through a long fall, while it stays cheap and gets cheaper. We call this a value trap. One remedy is to require a positive trend as well, so that the rule waits until the price has turned. Asness et al. (2013) find that value and momentum correlate negatively across asset classes, and that an equal mix of the two is nearly immune to shocks to funding liquidity. Moskowitz et al. (2012) find that a future's return over the past twelve months predicts its return in the next month. These findings suggest a rationale for a trend condition on a value rule, although the step from them to a filter on one rule is ours. Whether it improves a given rule, or only makes the rule hold less, is an empirical question.

This paper studies one such revision. The strategy `platinum-cheap-against-gold` holds platinum futures when platinum is cheap against gold, by the ratio of their prices. A paper on it ([Platinum When It Is Cheap Against Gold](../platinum-cheap-against-gold/README.md)) found that its lead over platinum came from a few years, and that it held platinum through the long fall from 2011 to 2020. The revision, `platinum-cheap-against-gold-uptrend`, adds a twelve-month trend condition. Its page is at [strategies/platinum-cheap-against-gold-uptrend.html](https://open-familyoffice.com/strategies/platinum-cheap-against-gold-uptrend.html). Its thesis was written before its test, and its recorded backtest gave it the verdict "paper trade". The project's rule is that each strategy with that verdict gets a paper. The paper states the claim, the test, the results, what could make the rule fail, and what a paper trade must show.

The thesis expected three things: a lower drawdown, a higher Sharpe ratio than the first trial's, and a positive excess over platinum after the source's date. The record gives the first and not the other two. So this paper asks three questions. What did the trend condition change, year by year, against the first trial? Is the drawdown that it cut more than a smaller position would cut? And is any timing left, against platinum or against the first trial, outside the few years of large swings?

Our contributions are:

- An account of the rule's return by calendar year against platinum held and against the first trial, which shows where the trend condition gained and where it lost.
- A comparison with the first trial held at the rule's volatility, which separates the effect of a lower exposure from the effect of better timing.
- A test of the trend condition inside the first trial's months: platinum's return in the months that the condition kept and in those that it dropped, and a null of random gates of the same size.
- The tests of the first trial's paper, repeated for this rule: a leave-out test, a test of platinum's return in the months held against the months out, a block bootstrap and a random-months null.
- What a paper trade can and cannot show for this rule.

The paper bears on question 13 in [`docs/research-questions.md`](../../docs/research-questions.md): what the strategies with the verdict "paper trade" have found, and how far each result can be trusted.

## Related work

Huang and Kilic (2019) is the source that the family's thesis names for the ratio of gold to platinum. The paper's title says that it relates the two metals' prices to expected stock returns. We could not read the paper, and the project's review of it waits in #2216. So this paper makes no claim about what Huang and Kilic found. The use of the ratio to time platinum, the three-year mean and the threshold at zero are the family's own. The step from Huang and Kilic to this rule is ours.

Asness et al. (2013) study value and momentum in eight markets and asset classes, among them 27 commodity futures. They measure value in commodities as the reversal of the price over 4.5 to 5.5 years. Value and momentum factors correlate at −0.60 across all classes (their Table I). Funding liquidity shocks load negatively on value and positively on momentum. The rule's first condition, a ratio against its three-year mean, is a relative value signal. It compares platinum with gold, not with platinum's own past price, so it is related to their measure but not the same. Its second condition is a momentum signal, although their momentum signal skips the most recent month and ours does not. Our rule differs from their combination in one important way. Asness et al. hold value and momentum as two books side by side. Our rule requires both signals at once, so it holds platinum only when they agree. That is a filter, not a mix, and it lowers the time in the market.

Moskowitz et al. (2012) find that, in each of 58 futures, the past twelve months' excess return predicts the next month's. The persistence lasts up to twelve months and partly reverses after that. Their rule takes long and short positions, each scaled by the contract's volatility. Our rule uses only the sign of platinum's twelve-month return, long or flat, with no scaling. So it borrows the lookback, not the whole rule. Their finding that the best returns of trend come in extreme markets bears on our result, because the rule's largest gain came in 2008. Hurst et al. (2017) also find that trend following did best in large up and down years. But a rule that is long or flat cannot earn from a fall, as their long-short rules can. It can only avoid the fall.

The evidence for a trend in one asset is weaker than the pooled evidence. Huang et al. (2020) find that, asset by asset, a 12-month past return rarely predicts the next month's return. They find that the pooled result comes from mean returns that differ across assets. This rule trades one contract, so their critique applies to it directly. It suggests that a trend condition on platinum alone may add little timing, which is what our tests find.

The evaluation follows the project's protocol. The deflated Sharpe ratio of Bailey and López de Prado (2014) adjusts the Sharpe ratio for the number of trials and for the skewness and kurtosis of returns. The StepM procedure of Romano and Wolf (2005) controls the family-wise error of the test of a zero alpha across the trials of a family. Lo (2002) shows that serial correlation changes how a Sharpe ratio scales with time. The paper on paper-trading length in this repository ([How long must a paper trade run?](../paper-trading-length/README.md)) gives the length of a forward test that can detect a given Sharpe ratio.

Two papers in this series tested a revision against its parent. The paper on [a trend condition on bitcoin and ether](../crypto-vol-managed-trend/README.md) found that random gates matched the trend condition, and that the parent held at the same exposure had a smaller drawdown. The paper on [scaling bitcoin and ether by variance](../crypto-vol-managed-variance/README.md) found that the revision took less risk, not better risk. This paper uses the same comparisons, and it finds the same pattern in a commodity future.

## Method

**The rule.** Let $G_t$ and $P_t$ be the closing prices of gold and platinum futures on trading day $t$, and let $q_t = G_t / P_t$ be the gold-to-platinum ratio. The rule computes the z-score of the newest ratio against the last 756 daily ratios, about three years:

$$z_t = \frac{q_t - \bar{q}_t}{s_t},$$

where $\bar{q}_t$ and $s_t$ are the mean and the standard deviation of those 756 ratios. It also computes platinum's return over the last 252 daily bars, about twelve months:

$$r_t = \frac{P_t}{P_{t-252}} - 1.$$

At each monthly decision, the rule holds platinum futures long with the whole book for the month when $z_t > 0$ and $r_t > 0$. Otherwise it holds three-month Treasury bills. Gold is read and never held. The first trial, `platinum-cheap-against-gold`, has the first condition only. The window of 756 bars and the threshold come from the first trial. The lookback of 252 bars comes from Moskowitz et al. (2012). None was tuned.

**Data and venue.** The prices are Yahoo Finance's continuous front-month futures: `PL=F` for NYMEX platinum, and `GC=F` for COMEX gold. Both trade on regulated exchanges. Since protocol version 10, the harness back-adjusts each series at its rolls, by the ratio of the new contract's first price to the old contract's last close. The record runs from 6 January 2004 to 14 December 2026, which gives 5,158 daily returns. The record's days are platinum's days. The first trial's record, run again on 15 December 2026, has the same days, the same bill returns and the same platinum returns. Idle cash earns the three-month Treasury bill rate, FRED series `DTB3`. Each fill pays the cost model of the harness's default venue, with half the spread. The tax regime is the United Kingdom's, with open positions not sold at the end.

**The measures.** The Sharpe ratio is the mean daily return over bills divided by its standard deviation, times $\sqrt{252}$. The return a year compounds the total return over the calendar span. The maximum drawdown is the largest fall of compounded wealth from a peak, as a share of the peak. Turnover is the mean absolute change of weight a day. The tables give each series net of costs and before tax, from the daily series in the records. The records' own summaries use the harness's estimator. It gives a Sharpe ratio of 0.40 for the rule and 0.42 for the first trial, where the daily series give 0.44 and 0.45.

**The verdict.** The project's evaluator gives one of three verdicts: rejected, candidate, or paper trade. A paper trade is a forward test with no money at risk, on data that the rule has not seen, before any capital is committed. The verdict "paper trade" needs three things. The deflated Sharpe ratio over the trials of the family must be at least 0.95. StepM must reject a zero alpha at a family-wise error of 10%. The Sharpe ratio over bills, after costs and tax, must beat the benchmark's. The harness also checks the rule against a planted look-ahead oracle. Look-ahead bias is the use of information that was not public at the time of the trade. Data snooping is the search of many rules on one sample, and the trial count and the deflated Sharpe ratio adjust for it. This rule is the second of two trials in its family.

**The split at the source's date.** The harness splits the record at 31 December 2019, the end of the year of the volume in which Huang and Kilic (2019) was published. The article's identifier suggests that it was online in late 2018, so the split is, if anything, late. Before that date the record is in-sample for the source, and after it the record is out-of-sample. The thesis of this rule was written in December 2026, after the first trial's record was known. So neither part of the record is out-of-sample for the choice of the trend condition.

**The episodes.** We call 2008, 2025 and 2026 the episodes, as in the first trial's paper. In 2008 both rules were out of platinum before its fall in the financial crisis. In 2025 platinum rose by 131%, and in 2026 it fell by 37%. We keep the first paper's choice, so that the tests of the two rules are on the same years. The choice was made after the first record was seen, so the tests without the episodes describe the record. They do not test a hypothesis set in advance.

**The tests.** The leave-out test gives the rule platinum's daily returns in the named years, as if it had held platinum then, and compares the Sharpe ratios. The signal test compares platinum's mean monthly return over bills in the months at whose end the rule held platinum with that in the other months, with Welch's t-statistic. The bootstrap resamples the paired daily returns of two series in circular blocks of 63 days, 5,000 times with seed 0. The random-months null holds platinum in as many whole months as the rule did, chosen at random, and bills in the rest, before costs. We draw 10,000 such paths with seed 0.

**The tests of the trend condition.** Because the rule holds platinum only when the first trial does, the trend condition can only drop months from the first trial. So we test it inside the first trial's months. The gate's signal test compares platinum's return in the months that the condition kept with that in the months that it dropped. The random-gates null keeps as many of the first trial's months as the rule did, chosen at random, and holds bills in the rest. A trend condition with no timing should do no better than such a random gate. The scaled first trial holds the first trial with a share of the book equal to the ratio of the two rules' volatilities, and bills with the rest. It has the rule's volatility, so it shows what a smaller position in the first trial would have done.

**What this paper does not run.** It tests no other window, lookback or threshold, because each would be a new trial. It runs no harness on new data. Figure 1 animates the build-up of the three records over time, so that the reader can watch the lines part in each period.

## What did the trend condition change?

Over the whole record, the rule beat platinum held, but not the first trial (Table 1). It earned 7.3% a year against platinum's 3.2% and the first trial's 9.3%. Its Sharpe ratio on the daily series was 0.44, against 0.20 for platinum and 0.45 for the first trial. Its volatility was 16.4%, against 23.4% for the first trial. So the rule gave up about a fifth of the first trial's return a year and about 30% of its volatility, and the ratio of the two barely moved.

**Table 1.** The rule, the first trial and platinum held, net of costs and before tax, from 6 January 2004 to 14 December 2026 (5,158 daily returns), and in three periods. The Sharpe ratio is over bills, a year, from the daily series.

| | Whole record | 2004–2009 | 2010–2019 | 2020–2026 |
| --- | --- | --- | --- | --- |
| Rule: return a year | 7.3% | 19.3% | 2.3% | 4.9% |
| Rule: Sharpe ratio | 0.44 | 1.32 | 0.21 | 0.19 |
| Rule: maximum drawdown | 45.6% | 17.6% | 38.7% | 40.7% |
| First trial: return a year | 9.3% | 21.8% | −2.3% | 17.0% |
| First trial: Sharpe ratio | 0.45 | 1.24 | −0.06 | 0.60 |
| First trial: maximum drawdown | 62.9% | 30.4% | 54.0% | 41.5% |
| Platinum: return a year | 3.2% | 12.3% | −3.8% | 5.9% |
| Platinum: Sharpe ratio | 0.20 | 0.61 | −0.12 | 0.26 |
| Platinum: maximum drawdown | 71.4% | 62.5% | 60.4% | 54.8% |
| Days | 5,158 | 895 | 2,512 | 1,751 |

The three periods tell different stories. From 2004 to 2009, the rule and the first trial were close, and both were far ahead of platinum. From 2010 to 2019, the trend condition did what the thesis wanted. The rule earned 2.3% a year where the first trial lost 2.3%, and its drawdown in that period was 38.7% against 54.0%. From 2020 to 2026, the trend condition cost the rule most of the first trial's gains. The rule earned 4.9% a year against the first trial's 17.0%, with a Sharpe ratio of 0.19 against 0.60.

Figure 1 shows the three records over time. The rule ends at 5.02 times its start, the first trial at 7.65 and platinum at 2.04. At the end of 2019 the rule was at 3.60 and the first trial at 2.57, so the rule led by about 40%. That lead was gone by the end of 2020.

![Figure 1: the growth of 1 for the rule, the first trial and platinum held, built up over time](media/growth.svg)

**Figure 1.** The growth of 1 at each month end, net of costs and before tax, from January 2004 to December 2026. The rule is trial 2, and trial 1 is the first trial. Shaded months are the months at whose end the rule held platinum. The animation adds the lines for 2004 to 2009, 2010 to 2019 and 2020 to 2026 in turn, and the last frame shows them all.

The account by calendar year shows where the condition gained and lost (Figure 2). The rule held platinum on 36% of days, where the first trial held it on 74%. In the years from 2004 to 2007 the two rules were the same. The trend condition gained most in 2015, when it kept the rule out of platinum all year, where the first trial held it and lost 26.8%. It also gained in 2008 (+32.4% against +16.9%), in 2010, 2011, 2013 and 2018. In 2008 both rules left platinum in March, but the first trial went back into platinum in October, before more of the fall, and the rule did not.

![Figure 2: the rule's return less platinum's and less the first trial's in each calendar year, with each rule's share of days held](media/years.svg)

**Figure 2.** Each calendar year: the rule's return less platinum's, and less the first trial's, net of costs, in percentage points. Under each pair is the share of the year's days in which the rule, and the first trial, held platinum.

The losses came in the years after a sharp fall, when platinum turned up before its twelve-month return did. In 2009 the rule earned +17.8% against the first trial's +50.5%, because it waited until April to go back into platinum. In 2020 the rule lost 28.0%, while the first trial gained 10.5%. The rule held platinum through the crash of March 2020, and it was in bills for most of the recovery that followed. In 2025 the rule earned +60.3% against the first trial's +78.9%. Smaller losses came in 2012 (−19.8 points), 2016 (−11.7), 2023 (−13.7) and 2024 (−6.8). This is the cost that the thesis named: a twelve-month trend condition comes back late after a trough. The record shows that the cost was as large as the gain.

## Is the lower drawdown more than a smaller position?

The rule's maximum drawdown was 45.6%, against the first trial's 62.9%, which meets the thesis's goal. But a rule that holds platinum half as often would have a lower drawdown even with no timing at all. The fair comparison is the first trial held at the rule's volatility. That holds the first trial with 70% of the book and bills with the rest.

The scaled first trial has a Sharpe ratio of 0.45, a return of 7.5% a year and a maximum drawdown of 47.2%. The rule has a Sharpe ratio of 0.44, a return of 7.3% a year and a maximum drawdown of 45.6%. So, at the same volatility, the two are nearly the same over the whole record. The trend condition gave the rule a drawdown 1.6 points lower and a return 0.2 points a year lower. A fixed position of 70% in the first trial would have bought nearly all of the risk reduction that the trend condition bought.

The largest falls also have the same dates. The rule's maximum drawdown runs from 22 August 2011 to 19 March 2020, the same peak and trough as the first trial's. So the trend condition made the long fall from 2011 to 2020 shallower, but it did not avoid it. The fall ended in the crash of March 2020, through which the rule held platinum. A monthly rule with a twelve-month lookback could not leave platinum before a fall that took a few weeks.

The block bootstrap gives the uncertainty of the difference between the two rules. Over the whole record, the rule's Sharpe ratio less the first trial's is −0.02, with a 95% interval of −0.33 to 0.30. From 2004 to 2019, it is +0.27, with an interval of −0.11 to 0.64, and 7.9% of replicates are at or below zero. From 2020 to 2026, it is −0.41, with an interval of −0.88 to 0.03, and 96.3% of replicates are at or below zero. So the record cannot tell the two rules apart as a whole. Its two halves point in opposite directions, and each half has a wide interval.

## Does the trend condition time platinum?

The trend condition dropped 1,964 of the first trial's 3,838 days in platinum. Over those days, platinum rose by 62.2% in all, while bills earned 12.6%. Platinum's Sharpe ratio over bills on the dropped days was 0.31. On the days that both rules held platinum it was 0.72. So the days that the condition kept were better than the days it dropped, but the days it dropped still paid more than bills.

By month, the result is the same. In the 185 months at whose end the first trial held platinum, the rule held it in 89. Platinum earned +1.63% a month over bills in those 89 months, and +0.32% in the 96 months that the condition dropped. The difference of 1.30 points has a t-statistic of 1.24. The random-gates null puts this in context (Figure 3, left). The rule's months in platinum had a Sharpe ratio before costs of 0.54. Random gates that keep 89 of the 185 months had a mean of 0.32, and 11.2% of them matched or beat the rule. That is weak evidence that the condition chose better months than chance. It is not enough to tell the condition from a random gate of the same size.

![Figure 3: random gates inside the first trial's months against the trend condition, and the leave-out test](media/tests.svg)

**Figure 3.** Left: the Sharpe ratio over bills, before costs, of 10,000 paths that each hold platinum in 89 of the 185 months in which the first trial held it, chosen at random, and bills in the rest. The vertical line is the trend condition's own months. Right: the rule's Sharpe ratio less platinum's, net of costs, as recorded and with the named years given platinum's returns. The bar marked +2008 adds 2008 to the bar for 2025 and 2026.

## Is there any timing against platinum?

Against platinum held, the rule's lead rests on one year. The leave-out test measures how much of the lead each year holds (Figure 3, right). On the daily series, the rule's Sharpe ratio is 0.24 above platinum's. With platinum's returns in 2008 alone, the lead falls to 0.03. With platinum's returns in 2025 and 2026, it is 0.13, and with 2008, 2025 and 2026 together it is −0.03. With platinum's returns in 2015, the lead is 0.14. With platinum's returns in 2020, the lead rises to 0.34, because the rule did worse than platinum in that year.

In 2008, the rule earned +32.4% while platinum lost 34.4%. Part of platinum's loss is one bar of −38.2%. Yahoo's platinum series has no bar from 29 July to 29 September 2008, so the record holds the fall over those two months in one return. Both rules held bills on that bar. With the bar's return set to zero, the rule's 2008 would be +32.0% and platinum's +6.2%. So the bar makes 41 points of the rule's 67-point lead in 2008. The first trial's paper ran the harness with the hole bridged, on a geometric path and on a front path. On both paths the first trial stayed in bills through the hole. This rule holds platinum only when the first trial does, so on those paths it also stays in bills. The fall itself is not an artefact, and the rule was out of platinum before the hole began. But the lead of 2008 is large partly because one bar holds two months of the fall.

The other tests agree. Over the whole record, platinum earned +1.63% a month over bills in the 89 months held, against −0.21% in the 175 months out. The difference of 1.84 points has a t-statistic of 1.90. Without 2008, 2025 and 2026, platinum earned +0.60% a month in the 79 months held and +0.25% in the 152 months out. The difference of 0.34 points has a t-statistic of 0.41. Over the whole record, random months matched the rule's months in 2.2% of draws. Without the episodes, they matched them in 35.3% of draws. The block bootstrap gives the rule's Sharpe ratio less platinum's as 0.24, with a 95% interval of −0.18 to 0.64. Without the episodes it is −0.002, with an interval of −0.37 to 0.38. So outside the episodes, the rule shows no timing against platinum.

The record's own split agrees. Before 31 December 2019, the rule's Sharpe ratio was 0.67 against platinum's 0.20. After that date, it was 0.31 against 0.34, with a mean excess of −0.023% a day. The first trial, over the same days after the split, had a Sharpe ratio of 0.67. So the trend condition turned a lead after the source's date into a shortfall.

We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum, from the record. Over 5,123 days the factors explain 3.4% of the variance. The rule's loading on the stock market is 0.14 ($\pm$ 0.03), and its loading on momentum is 0.07 ($\pm$ 0.04). Its alpha after the factors is 4.9% a year ($\pm$ 3.5%). The equity factors explain little of a commodity rule's return, so this alpha mostly restates the record, 2008 included.

## What must a paper trade show?

A paper trade would test a rule whose record against platinum rests on one year, and whose record against its parent changes sign at 2020. In most years the rule holds platinum for a few months and bills for the rest. So a paper trade of a few years would measure mostly platinum's return in those months, and the rate on bills.

By the first-order length of the paper on paper-trading length, a one-sided test at 5% with 80% power needs about $6.2/S^2$ years, where $S$ is the live annual Sharpe ratio. For the rule's return over bills, the whole record's Sharpe ratio of 0.44 needs 32.1 years. The Sharpe ratio of 0.22 outside the episodes needs 126.5 years, and the 0.19 from 2020 needs 167.1 years. For the rule's return less platinum's, which is the timing alone, the Sharpe ratio of the whole record is 0.05, which needs about 2,600 years. Outside the episodes and from 2020, that ratio is below zero. The rule's return less the first trial's has a Sharpe ratio below zero over the whole record. None of these is a useful length. A paper trade can still check that the rule reads both front months and computes both conditions as the backtest does. It cannot test the edge in any useful time.

The results suggest what a paper trade should watch for instead. The question that matters is not whether the rule beats bills, but whether the trend condition beats a smaller position in the first trial. A paper trade should run the rule beside the first trial at the same volatility, and record each month that the trend condition drops. Two results would refute the thesis. The first is a run of years in which the scaled first trial has a smaller drawdown than the rule. The second is a longer history, from a dataset of individual contracts with no holes, on which the months that the condition drops pay as much as the months it keeps.

## Discussion

The results fit one reading. The trend condition made the rule hold platinum less, and so it took less risk and earned less. Over the whole record, the trade between risk and return was close to the trade of a smaller position, and the drawdown fell by about as much as a smaller position would cut it. The condition chose months that were somewhat better than average for platinum, but not by enough to tell it from a random gate of the same size. Against platinum held, the rule's lead rests on 2008, as the first trial's lead did, and a hole in the data holds much of that year's fall.

Two other readings must be weighed. The first is that the trend condition works, but only in some regimes. From 2010 to 2019, platinum fell for years, and the condition kept the rule out of much of that fall. Its Sharpe ratio less the first trial's was +0.27 from 2004 to 2019. This reading is ours. Asness et al. (2013) study a mix of value and momentum, not a filter, but the negative correlation that they find means that the two signals often disagree. A filter that waits for both would then skip the long stretches in which value is wrong. On this reading, 2020 to 2026 was a regime of sharp falls and fast recoveries, in which a twelve-month lookback is always late. The record cannot tell this reading from luck, because the regimes are only two, and the reading was formed after the record was seen.

The second reading is that the gain from 2010 to 2019 came from a few years too. The trend condition's gains against the first trial were largest in 2015 (+26.9 points) and 2018 (+19.1), and its losses were largest in 2020 (−38.5) and 2009 (−32.7). A rule that changes position a few times a year gives few independent decisions. Its record over 23 years is a small number of swings, and the sign of their sum can turn on one or two of them. This reading fits the wide intervals of the bootstrap, and the result of the random gates.

What could make the rule fail on clean data is also clear. The rule trades NYMEX platinum futures a few times a year, so capacity is unlikely to be its first limit, although we did not measure the market's depth. A crash that takes weeks, as in March 2020, cannot be avoided by a monthly rule with a twelve-month lookback. A recovery that starts at a trough is missed by design. A lasting change in platinum's demand could also hold the ratio of gold to platinum away from its mean for years, as after 2011. The trend condition helps in such a regime only when platinum's fall is slow.

## Limitations

- **A revision chosen after its parent's record.** The thesis of this rule was written after the first trial's record and paper were known, and it named the drawdown from 2011 to 2020 as its target. The deflated Sharpe ratio counts two trials. It cannot count what the author knew of the parent's record.
- **Episodes chosen after the fact.** We kept the first paper's choice of 2008, 2025 and 2026, which was made after its record was seen. The tests without them describe the record and do not test a hypothesis set in advance.
- **A thin platinum series before 2010.** Yahoo's platinum series has about half of its daily bars from 2006 to 2009, and no bar in some whole months from 2004 to 2009 (#2219). The rule's best period, 2004 to 2009, is the period of the thinnest data. The bridges of the first trial's paper test only the hole of 2008. The registered datasets that keep each contract, `norgate-futures` and `databento-cme`, are paid, and no fetcher pulls them.
- **The source not read.** We could not read Huang and Kilic (2019), and the project's review of it is open (#2216).
- **The scaled first trial is not tradable as computed.** It changes its weight in platinum every day to keep a fixed share in the first trial, and it pays no extra costs for that. A monthly rebalance would differ a little.
- **Serial correlation.** The Sharpe ratios scale daily ratios by $\sqrt{252}$, which assumes independent returns. Lo (2002) shows that serial correlation can bias the scaled ratio, and the record's Ljung–Box test rejects independence. Stale prices, such as platinum's before 2010, are one source of such correlation. The record's lower tail exponent is 1.92 ($\pm$ 0.12), so errors that rest on kurtosis may not hold. The paper-trade lengths also assume independent returns.

## Conclusion

The rule that holds platinum when it is cheap against gold and in a twelve-month uptrend earned a Sharpe ratio of 0.40 against platinum's 0.19 from 2004 to 2026, and the evaluator gave it the verdict "paper trade". Its trend condition cut the maximum drawdown from 62.9% to 45.6%, as its thesis wanted. But a smaller position in the first trial, at the same volatility, would have cut it to 47.2% with a slightly higher Sharpe ratio. The condition helped from 2010 to 2019 and hurt from 2020 to 2026, and random gates of the same size match it in 11% of draws. Against platinum, the rule's lead rests on 2008. The trend condition bought less risk, not a better rule, and a paper trade would need decades to show otherwise.

## References

- Asness, C. S., Moskowitz, T. J., & Pedersen, L. H. (2013). *Value and momentum everywhere*. Journal of Finance, 68(3), 929–985. [doi.org/10.1111/jofi.12021](https://doi.org/10.1111/jofi.12021).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Huang, D., & Kilic, M. (2019). *Gold, platinum, and expected stock returns*. Journal of Financial Economics, 132(3), 50–75. [doi.org/10.1016/j.jfineco.2018.11.004](https://doi.org/10.1016/j.jfineco.2018.11.004).
- Hurst, B., Ooi, Y. H., & Pedersen, L. H. (2017). *A century of evidence on trend-following investing*. Journal of Portfolio Management, 44(1), 15–29. [doi.org/10.3905/jpm.2017.44.1.015](https://doi.org/10.3905/jpm.2017.44.1.015).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtests of both trials and their records, then the study, which reads the two records, with seed 0 for the bootstraps and the random draws:

```bash
uv run python scripts/backtest.py platinum-cheap-against-gold
uv run python scripts/backtest.py platinum-cheap-against-gold-uptrend
uv run python scripts/platinum_uptrend_study.py
uv run python scripts/paper_figures.py
```

The study reads the records of protocol version 11, on back-adjusted prices. It stops if the two records differ in their days, their bill returns or platinum's returns. It writes `papers/platinum-cheap-against-gold-uptrend/results.jsonl`. Its lines with `kind` set to `record`, `full`, `period`, `year`, `leave out`, `signal`, `bootstrap`, `timing`, `gate`, `gate signal`, `gate timing`, `hole`, `drawdown`, `scaled` and `paper trade` hold every number in the text. The `path` lines hold the growth of 1 for Figure 1.

### Appendix B: Models

Claude, a model by Anthropic, wrote the thesis, ran the study, drew the figures and wrote this paper. The maintainer set the rule that each unit with the verdict "paper trade" gets a paper.
