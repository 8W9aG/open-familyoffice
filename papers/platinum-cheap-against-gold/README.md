# Platinum When It Is Cheap Against Gold: A Lead Made in a Few Years

A monthly rule holds platinum futures when the ratio of the gold price to the platinum price is above its mean over the last three years, and holds Treasury bills otherwise. The thesis is that platinum is cheap against gold at those times, and that it then earns more. We test the rule from January 2004 to December 2026 on Yahoo Finance's back-adjusted continuous futures, net of costs, as the only trial of its family. The rule earned 9.4% a year with a Sharpe ratio of 0.43, against 0.20 for platinum held. Its deflated Sharpe ratio was 0.980, and the evaluator gave it the verdict "paper trade". The lead comes from three years in which the rule was out of platinum before a fall: 2008, 2021 and 2026. In 2025 the rule gave back part of it, because it was out of platinum for much of a rally. On the daily series, the rule's Sharpe ratio is 0.25 above platinum's. When the rule takes platinum's returns in 2008, 2025 and 2026, that lead falls to 0.07, and to 0.01 with 2021 as well. Outside 2008, 2025 and 2026, random months in platinum match the rule's timing in 25% of draws. Yahoo's platinum series also has a hole from 29 July to 29 September 2008, and one bar of −38.2% at its end makes 41 points of the rule's 51-point lead in 2008. Two harness runs with the hole bridged keep the rule out of platinum through it, and move its return to platinum by two days only. The record suggests that the rule avoids platinum after platinum becomes dear against gold, and that this mattered in a few large swings. It does not show a premium that the rule earns month by month, and a paper trade would need decades to show one.

**Status:** Preprint. Work left: #2216 (the review of the source, Huang and Kilic, 2019).

## Note of 27 December 2026

From protocol version 18 (#4029), a future's daily roll moves to a near session that has a jump above 5% and more than 5 times the stated bar's gap. That rule moves five rolls in `PL` between 2008 and 2009. On the rerun at the record's time, the rule's Sharpe ratio over bills falls from 0.367 to 0.278. Its deflated Sharpe ratio falls from 0.957 to 0.872 over 2 trials, so its verdict changes from *candidate* to *rejected*. The text below gives the record of the earlier protocol.

## Note of 16 December 2026

From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 62.9%. The rule is already less volatile than its benchmark, so vol-targeting does not scale it down, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Introduction

Gold and platinum are both precious metals. The rule's thesis rests on a premise that this paper does not test: that platinum has more industrial use than gold, so that its price is more exposed to the business cycle. The thesis takes the ratio of the two prices from Huang and Kilic (2019), whose title relates gold and platinum to expected stock returns. The thesis gives two readings of the ratio, which are its own conjectures. In the first, a high ratio is a time of high risk, when a risky, procyclical metal should pay a high expected return. In the second, a high ratio means that platinum is cheap against gold, and the ratio may revert. Each reading says that platinum should earn more after the ratio is high.

This paper studies a rule that tests the idea in a simple form. The rule is the strategy `platinum-cheap-against-gold`, whose page is at [strategies/platinum-cheap-against-gold.html](https://open-familyoffice.com/strategies/platinum-cheap-against-gold.html). Its thesis was written before its test, and its recorded backtest gave it the verdict "paper trade". The project's rule is that each strategy with that verdict gets a paper. The paper states the claim, the test, the results, what could make the rule fail, and what a paper trade must show.

The record's own notes warned that the lead might rest on a few years. In 2008 and in 2026, the rule was out of platinum before falls of more than a third. The notes also found a hole in Yahoo's platinum series in 2008, through which the platinum price fell by more than a third in one recorded bar. So this paper asks two questions. Is any edge left outside the years of the large swings? And how much of the lead in 2008 comes from the hole in the data?

Our contributions are:

- An account of the rule's lead by calendar year, which finds that a few years hold nearly all of it.
- A leave-out test, a test of platinum's return in the months held against the months out, a block bootstrap and a random-months null. Each runs over the whole record and without the years of the large swings.
- A measure of the hole in Yahoo's platinum series in 2008, and of the older holes before 2010, with two runs of the project's unchanged harness on copies of the data with the hole bridged.
- What a paper trade can and cannot show for this rule.

The paper bears on question 13 in [`docs/research-questions.md`](../../docs/research-questions.md): what the strategies with the verdict "paper trade" have found, and how far each result can be trusted.

## Related work

Huang and Kilic (2019) is the source that the thesis names for the ratio of gold to platinum. The paper's title says that it relates the two metals' prices to expected stock returns. We could not read the paper: the publisher's pages and the working-paper pages that we tried refused the request. The project's review of it waits in #2216. So this paper makes no claim about what Huang and Kilic found, their sample, or how they measure the ratio. The use of the ratio to time platinum, the three-year mean and the gate at zero are the thesis's own, and the step from Huang and Kilic to this rule is ours. A sibling strategy in the registry, `es-gold-platinum`, holds E-mini S&P 500 futures on the same signal with the same window. Its result was known before this rule's thesis was written, so this rule is a second test of a signal that was already chosen.

Two reviewed works place the rule among known signals. Asness et al. (2013) measure value in commodity futures as a reversal of the price over 4.5 to 5.5 years, and find that value and momentum correlate negatively. The rule's signal, a ratio against its three-year mean, is a relative value signal of a similar kind. Moskowitz et al. (2012) find that a future's return over the past 12 months predicts its next month's return. A rule that leaves platinum after platinum rises against gold can therefore work against momentum, which is one way to read its cost in 2025.

The evaluation follows the project's protocol. The deflated Sharpe ratio of Bailey and López de Prado (2014) adjusts the Sharpe ratio for the number of trials and for the skewness and kurtosis of returns. The StepM procedure of Romano and Wolf (2005) controls the family-wise error of the test of a zero alpha across the trials of a family. Lo (2002) shows that serial correlation changes how a Sharpe ratio scales with time, so the annual figures here, which assume independent daily returns, may be biased. The paper on paper-trading length in this repository ([How long must a paper trade run?](../paper-trading-length/README.md)) gives the length of a forward test that can detect a given Sharpe ratio.

Three papers in this series found that a rule's record rested on a few events. The paper on [gold after a real-yield shock](../gold-real-yield-shock-exit/README.md) found that the edge rested on two episodes. The paper on [high yield or Treasuries by six-month return](../hyg-ief-relative-momentum/README.md) found that the lead came from holding Treasuries through 2008. The paper on [lean hogs when the hog-corn ratio is low](../hog-corn-ratio-low/README.md) found that the edge came from untradable gaps at the rolls of Yahoo's futures. Its finding led the project to back-adjust Yahoo's futures at each roll (protocol version 10), and this paper's record is on those adjusted prices. This paper finds a pattern like that of the first two, and a hole in the data that touches one of its episodes.

## Method

**The rule.** Let $G_t$ and $P_t$ be the closing prices of gold and platinum futures on trading day $t$, and let $q_t = G_t / P_t$ be the gold-to-platinum ratio. On the first trading day of each month, the rule computes the z-score of the newest ratio against the last 756 daily ratios, about three years:

$$z_t = \frac{q_t - \bar{q}_t}{s_t},$$

where $\bar{q}_t$ and $s_t$ are the mean and the standard deviation of those 756 ratios. The rule holds platinum futures long with the whole book for the month when $z_t > 0$, and three-month Treasury bills otherwise. Gold is read and never held. The window and the threshold are those of `es-gold-platinum`. They were set before the test and not tuned.

**Data and venue.** The prices are Yahoo Finance's continuous front-month futures: `PL=F` for NYMEX platinum, and `GC=F` for COMEX gold. Both trade on regulated exchanges. Since protocol version 10, the harness back-adjusts each series at its rolls, by the ratio of the new contract's first price to the old contract's last close. The record runs from 6 January 2004 to 11 December 2026, which gives 5,156 daily returns. The record's days are platinum's days, so a day on which platinum has no bar is not in the record. Idle cash earns the three-month Treasury bill rate, FRED series `DTB3`. Each fill pays the cost model of the harness's default venue, with half the spread. The tax regime is the United Kingdom's, with open positions not sold at the end.

**The measures.** The Sharpe ratio is the mean daily return over bills divided by its standard deviation, times $\sqrt{252}$. The return a year compounds the total return over the calendar span. The maximum drawdown is the largest fall of compounded wealth from a peak, as a share of the peak. Turnover is the mean absolute change of weight a day. The tables give each series net of costs and before tax, computed from the daily series in the record. The record's own summary uses the harness's estimator, which gives a Sharpe ratio of 0.43 for the rule where the daily series gives 0.46.

**The verdict.** The project's evaluator gives one of three verdicts: rejected, candidate, or paper trade. A paper trade is a forward test with no money at risk, on data that the rule has not seen, before any capital is committed. The verdict "paper trade" needs three things. The deflated Sharpe ratio over the trials of the family must be at least 0.95. StepM must reject a zero alpha at a family-wise error of 10%. The mean excess return over the benchmark, after costs and tax, must be above zero. The harness also checks the rule against a planted look-ahead oracle. Look-ahead bias is the use of information that was not public at the time of the trade. Data snooping is the search of many rules on one sample, and the trial count and the deflated Sharpe ratio adjust for it. This rule is the only trial of its family.

**The episodes.** We call 2008, 2025 and 2026 the episodes. In 2008 the rule was out of platinum before platinum's fall in the financial crisis. In 2025 the rule left platinum in the middle of a large rally, and it stayed out through most of the fall in 2026. We chose these years after we saw the record, because the record's notes named 2008 and 2026, and 2025 is the rise before the fall of 2026. The tests without the episodes are therefore checks of where the lead comes from, not tests of a hypothesis set in advance.

**The tests.** The leave-out test gives the rule platinum's daily returns in the named years, as if it had held platinum then, and compares the Sharpe ratios. The signal test compares platinum's mean monthly return over bills in the months at whose end the rule held platinum with that in the other months, with Welch's t-statistic. The bootstrap resamples the paired daily returns of the rule and of platinum in circular blocks of 63 days, 5,000 times with seed 0. The random-months null holds platinum in as many whole months as the rule did, chosen at random, and bills in the rest, before costs. We draw 10,000 such paths with seed 0, and compare each path's Sharpe ratio with that of the rule's own months.

**The hole and the bridges.** Platinum has no bar in Yahoo's series from 29 July to 29 September 2008, whereas gold has 42 bars between those days. We run the project's harness, unchanged, at the record's own time and with its settings, on three copies of the stored data. The first copy is the data as stored, and its run must reproduce the record row for row, which it does. The second copy fills the hole on gold's days with a geometric path from platinum's close on 29 July to its close on 29 September. The third copy, the front path, puts the whole fall on the first day of the hole. Of the paths that stay between the two closes, the front path keeps the ratio highest through the hole, so it is the most likely to open the rule's gate in August or September. The bridges are scenarios, not data. No run changes the window or the threshold, so none adds a trial to the family.

**What this paper does not run.** It tests no other window, threshold or metal, because each would be a new trial. Figure 1 animates the build-up of both records over time, so that the reader can watch the lines part in each period.

## Where does the lead come from?

Over the whole record, the rule beat platinum held by a wide margin (Table 1). It earned 9.4% a year against 3.2%, with a Sharpe ratio of 0.46 against 0.20 on the daily series, and a drawdown of 62.9% against 71.4%. It held platinum on 74% of days. The harness's split at the end of 2019, the year of Huang and Kilic (2019), gives a Sharpe ratio of 0.40 against 0.20 before it and 0.68 against 0.35 after it. So, by the record's own tests, the lead held after the source's date.

**Table 1.** The rule and platinum held, net of costs and before tax, from 6 January 2004 to 11 December 2026 (5,156 daily returns), and in three periods. The Sharpe ratio is over bills, a year, from the daily series.

| | Whole record | 2004–2009 | 2010–2019 | 2020–2026 |
| --- | --- | --- | --- | --- |
| Rule: return a year | 9.4% | 21.8% | −2.3% | 17.3% |
| Rule: Sharpe ratio | 0.46 | 1.24 | −0.06 | 0.61 |
| Rule: maximum drawdown | 62.9% | 30.4% | 54.0% | 41.5% |
| Platinum: return a year | 3.2% | 12.3% | −3.8% | 6.2% |
| Platinum: Sharpe ratio | 0.20 | 0.61 | −0.12 | 0.27 |
| Platinum: maximum drawdown | 71.4% | 62.5% | 60.4% | 54.8% |
| Days | 5,156 | 895 | 2,512 | 1,749 |

The lead is not spread over the years (Figure 2). In 11 of the 23 years, the rule held platinum on at least 97% of days and earned within one point of what platinum earned. Four years hold the large gaps. In 2008 the rule earned +16.9% against −34.4%, and in 2021 +22.3% against −10.8%. In 2025 the rule was out of platinum for a third of the days, and out from October to the end of the year. It earned +78.9% against platinum's +130.6%. In 2026 it earned +14.9% against −36.3%. Smaller gaps came in 2005 (−12.3 points), 2006 (+9.0), 2014 (+12.8), 2022 (−8.8) and 2023 (+12.7).

![Figure 2: the rule's return less platinum's in each calendar year, with the share of days held](media/years.svg)

**Figure 2.** The rule's return less platinum's in each calendar year, net of costs, in percentage points. Under each bar is the share of the year's days in which the rule held platinum.

Figure 1 shows the two records over time. The rule ends at 7.79 times its start, and platinum at 2.08. Most of the gap opens in 2008, in 2021 and in 2026, when the rule's line goes flat while platinum's falls. From 2010 to 2020 the rule and platinum move together for most of the time. The rule's own drawdown runs from August 2011 to March 2020, when it held platinum through most of platinum's long fall.

![Figure 1: the growth of 1 for the rule and for platinum held, built up over time](media/growth.svg)

**Figure 1.** The growth of 1 at each month end, net of costs and before tax, from January 2004 to December 2026. Shaded months are the months at whose end the rule held platinum. The animation adds the lines for 2004 to 2009, 2010 to 2019 and 2020 to 2026 in turn, and the last frame shows them all.

The leave-out test measures how much of the lead each year holds (Figure 3, right). On the daily series, the rule's Sharpe ratio is 0.25 above platinum's. With platinum's returns in 2008, the lead is 0.13. With platinum's returns in 2021 alone it is 0.18, and in 2025 and 2026 together it is 0.17. With 2008, 2025 and 2026 together, the lead falls to 0.07, and with 2021 as well it is 0.01. The test treats 2025 and 2026 as one swing, because the rule's loss in the rise of 2025 belongs with its gain in the fall of 2026. So 2008, 2021 and that one swing hold nearly all of the rule's lead.

## Is there any timing left?

The tests over the whole record and without the episodes give different answers. Over the whole record, platinum earned +0.96% a month over bills in the 185 months held, against −0.86% in the 79 months out. The difference of 1.82 points has a t-statistic of 1.69. Without 2008, 2025 and 2026, platinum earned +0.55% a month in the 171 months held and −0.15% in the 60 months out. The difference of 0.70 points has a t-statistic of 0.87. Outside the episodes, the months out were not much worse for platinum than the months held.

The random-months null gives the same answer (Figure 3, left). Over the whole record, the rule's months had a Sharpe ratio before costs of 0.39, against a mean of 0.17 for random months, and random months matched it in 3.0% of draws. Without the episodes, the rule's months had a Sharpe ratio of 0.26, against a mean of 0.19, and random months matched it in 25.3% of draws. That is no evidence of timing outside the episodes.

![Figure 3: the rule's Sharpe ratio against random months outside the episodes, and the leave-out test](media/tests.svg)

**Figure 3.** Left: the Sharpe ratio over bills, before costs, of 10,000 paths that each hold platinum in 171 of the 231 months outside 2008, 2025 and 2026, chosen at random, and bills in the rest. The vertical line is the rule's own months. Right: the rule's Sharpe ratio less platinum's, net of costs, as recorded and with the named years given platinum's returns. Each bar marked + adds one year to the bar before it.

The block bootstrap puts intervals on the difference in Sharpe ratio between the rule and platinum. Over the whole record, the difference is 0.25, with a 95% interval of 0.00 to 0.51, and 2.4% of replicates have the rule's ratio at or below platinum's. Without the episodes, the difference is 0.10, with an interval of −0.04 to 0.27, and 9.9% of replicates are at or below zero. From 2020 on, the difference is 0.34, with an interval of −0.09 to 0.82. Outside the episodes, the lead is small and uncertain, and the interval includes zero.

We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum, from the record. Over 5,103 days the factors explain 4.7% of the variance, and the rule's loading on the stock market is 0.24 ($\pm$ 0.04). Its alpha after the factors is 7.4% a year ($\pm$ 4.7%). The equity factors explain little of a commodity rule's return, so this alpha mostly restates the record, episodes included.

## Does the hole in 2008 make the lead?

Yahoo's platinum series is thin before 2010. From 2006 to 2009, it has 107 to 136 bars a year, against about 250 for gold. Twelve calendar months from 2004 to 2009 have no platinum bar at all, among them August 2008. The rule decides on the first day of each month in the record, which is a day with a platinum bar. At 19 of its decisions, the newest platinum bar was 5 or more days older than the newest gold bar, so the ratio compared fresh gold with stale platinum. All 19 fall from 2004 to 2009.

The largest hole runs from 29 July to 29 September 2008. So the record holds platinum's fall over those two months as one bar of −38.2%. The rule held bills on that bar. It had held platinum to 27 March 2008, then bills until 2 October. With the bar's return set to zero for both series, the rule's 2008 would be +16.6% and platinum's +6.2%. So the bar makes 41 points of the rule's 51-point lead in 2008.

The fall itself is not an artefact. Platinum did fall over those months, and the rule was out of platinum before the hole began. What the hole could change is the rule's choices inside it, because the rule did not see platinum's price in August. The two bridged runs test this (Table 2). On the geometric path and on the front path alike, the rule stays in bills through the hole and goes back into platinum on 30 September, two days earlier than in the record. That is the one choice that the bridges change. Platinum fell on those two days, so the rule's 2008 is +13.3% on both bridges, against +16.9% as recorded. The Sharpe ratio is 0.42, the deflated Sharpe ratio 0.979 and the verdict "paper trade", as in the record.

**Table 2.** The harness's runs on the stored data and with platinum's hole in 2008 bridged, with the harness's own estimator. "After 2019" is the Sharpe ratio after the harness's split at 2019-12-31.

| | Stored | Geometric path | Front path |
| --- | --- | --- | --- |
| Rule: Sharpe ratio | 0.43 | 0.42 | 0.42 |
| Platinum: Sharpe ratio | 0.20 | 0.19 | 0.20 |
| Rule: Sharpe ratio after 2019 | 0.68 | 0.69 | 0.69 |
| Deflated Sharpe ratio | 0.980 | 0.979 | 0.979 |
| Rule in 2008 | +16.9% | +13.3% | +13.3% |
| Platinum in 2008 | −34.4% | −34.4% | −34.5% |
| Back in platinum | 2 October | 30 September | 30 September |
| Verdict | paper trade | paper trade | paper trade |

So the hole does not make the lead in 2008. The lead comes from the rule's choice to leave platinum at the end of March 2008, when the ratio was below its three-year mean, so that platinum was dear against gold. The hole means only that one bar holds two months of the fall that the rule avoided. A real path that fell below platinum's close on 29 September inside the hole could still have opened the gate earlier, and the bridges do not test it. The older holes before 2010 are a wider question, because the rule's choices from 2004 to 2009 read platinum prices that were often weeks old. The rule's best period, 2004 to 2009, with a Sharpe ratio of 1.24, is also the period of the thinnest data.

## What must a paper trade show?

A paper trade would test a rule whose record rests on rare events. The rule changes its position about twice a year, and in most years it holds platinum all year and earns platinum's return. So a paper trade of a few years would mostly measure platinum, not the rule's timing.

By the first-order length of the paper on paper-trading length, a one-sided test at 5% with 80% power needs about $6.2/S^2$ years, where $S$ is the live annual Sharpe ratio. For the rule's return over bills, the whole record's Sharpe ratio of 0.46 needs 29.4 years, and the Sharpe ratio of 0.32 outside the episodes needs 59.7 years. For the rule's return less platinum's, which is the timing alone, the Sharpe ratio of 0.26 needs 93.7 years, and the 0.17 outside the episodes needs 207 years. None of these is a useful length. A paper trade can still check that the rule reads both front months, computes the ratio on the first day of each month, and rolls its contracts on the exchange's calendar. It cannot test the edge in any useful time.

The results suggest what a paper trade should watch for instead. The rule's value, if it has any, comes in a swing in which platinum becomes dear against gold and then falls. A paper trade should record whether the rule leaves platinum before such a fall, and whether it misses a rally first, as it did in 2025. Two results would refute the thesis. The first is a large fall in platinum through which the rule holds platinum, while the ratio is below its mean. The second is a longer history, from a dataset of individual contracts with no holes, on which the rule's lead over platinum disappears outside the years of the large swings.

## Discussion

The results fit one reading. The rule is out of platinum after platinum becomes dear against gold, and that happened before a few large falls: in 2008, in 2021 and in 2026. It also happened during the rally of 2025, which cost the rule 52 points. In those years, the rule's caution paid, and the gains are large enough to give the whole record a lead over platinum held. In most other years the ratio stayed above its mean, the rule held platinum, and it earned platinum's return. When it was out in other years, the months out were not reliably worse for platinum than the months held. This is the second channel of the thesis, reversion in a dear platinum, more than the first, a premium for risk earned month by month.

Two other readings must be weighed. The first is that the reversion is real but rare. The rule's gate is at the ratio's mean, so it switches often, but large moves of platinum after a crossing came only a few times in 23 years. On that reading, the few episodes are the edge, not noise around it. The record cannot tell this reading from luck, because three or four episodes are too few to estimate how often the rule's caution pays. The 2025 rally shows the cost of the same caution: the rule was out of platinum for much of a rise of 131%, and earned 52 points less than platinum that year.

The second reading is that the data flatter the early years. The rule's best period, 2004 to 2009, is also the period in which Yahoo's platinum series misses whole months. A rule that compares fresh gold with stale platinum reads a ratio that is partly out of date. The bridges show that the largest hole did not change a choice, but the 19 stale decisions were not each tested. A series with no holes, such as one built from each contract, would settle this.

What could make the rule fail on clean data is also clear. The rule trades NYMEX platinum futures about twice a year, so capacity is unlikely to be its first limit, although we did not measure the market's depth. A lasting change in platinum's demand could hold the ratio away from its three-year mean for years, and the mean would follow such a trend late. A crowded trade on the ratio would also weaken the reversion that the rule relies on.

## Limitations

- **Episodes chosen after the fact.** We chose 2008, 2025 and 2026 after we saw the record, so the tests without them describe the record and do not test a hypothesis set in advance.
- **A thin platinum series before 2010.** Yahoo's platinum series has about half of its daily bars from 2006 to 2009, and no bar in twelve months from 2004 to 2009 (#2219). The bridges test only the hole of 2008. The registered datasets that keep each contract, `norgate-futures` and `databento-cme`, are paid, and no fetcher pulls them.
- **Bridges are scenarios.** The bridges stay between platinum's two closes on the ends of the hole. A real path that fell below the second close inside the hole is not tested.
- **The source not read.** We could not read Huang and Kilic (2019), and the project's review of it is open (#2216). We do not know its sample or its measure of the ratio.
- **A second test of a known signal.** The window and the threshold come from `es-gold-platinum`, whose result was known before this rule's thesis. The deflated Sharpe ratio counts one trial, which understates the search. With one trial it makes no correction for selection, so its 0.980 is in effect the probability that the Sharpe ratio is above zero.
- **Serial correlation.** The Sharpe ratios scale daily ratios by $\sqrt{252}$, which assumes independent returns. Lo (2002) shows that serial correlation can bias the scaled ratio, and the record's Ljung–Box test rejects independence. Stale prices, such as platinum's before 2010, are one source of such correlation. The paper-trade lengths also assume independent returns.

## Conclusion

The rule that holds platinum when it is cheap against gold earned a Sharpe ratio of 0.43 against platinum's 0.20 from 2004 to 2026, and the evaluator gave it the verdict "paper trade". Its lead comes from three years in which it was out of platinum before a fall, less what it lost in the rally of 2025. Without those four years its lead over platinum is near zero. Outside 2008, 2025 and 2026, its timing is no better than random months. The hole in Yahoo's platinum series in 2008 holds most of the year's fall in one bar, but bridged runs show that it changed the rule's return to platinum by two days only. The rule may avoid some large falls of a dear platinum, but the record cannot tell that from luck, and a paper trade would need decades to do so.

## References

- Asness, C. S., Moskowitz, T. J., & Pedersen, L. H. (2013). *Value and momentum everywhere*. Journal of Finance, 68(3), 929–985. [doi.org/10.1111/jofi.12021](https://doi.org/10.1111/jofi.12021).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Huang, D., & Kilic, M. (2019). *Gold, platinum, and expected stock returns*. Journal of Financial Economics, 132(3), 50–75. [doi.org/10.1016/j.jfineco.2018.11.004](https://doi.org/10.1016/j.jfineco.2018.11.004).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest and its record, then the study, which runs the harness again on the store that the backtest filled, with seed 0 for the bootstrap and the random months:

```bash
uv run python scripts/backtest.py platinum-cheap-against-gold
uv run python scripts/platinum_gold_study.py
uv run python scripts/paper_figures.py
```

The study reads the record of protocol version 10, on back-adjusted prices. It stops if its run on the stored data differs from the record, which happens when the store has changed since the record ran. It writes `papers/platinum-cheap-against-gold/results.jsonl`. Its lines with `kind` set to `record`, `full`, `period`, `year`, `leave out`, `signal`, `bootstrap`, `timing`, `hole`, `bridge`, `drawdown` and `paper trade` hold every number in the text. The `path` lines hold the growth of 1 for Figure 1.

### Appendix B: Models

Claude, a model by Anthropic, wrote the thesis, ran the study, drew the figures and wrote this paper. The maintainer set the rule that each unit with the verdict "paper trade" gets a paper.
