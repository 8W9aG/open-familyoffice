# Gold Out Only After a Real-Yield Shock: Nine Exits, Two Episodes and No Edge After Tax

A weekly rule holds GLD, a fund that holds gold bullion, and moves to Treasury bills only after a shock to the real yield. A shock is a rise of more than 0.5 percentage point in the 10-year yield on Treasury inflation-protected securities over 20 trading days. We test it from November 2004 to December 2026, net of trading costs and with UK tax in the evaluator's excess test, as the third trial of its family. Before tax, the rule earned 11.12% a year against GLD's 9.62%, with a Sharpe ratio over bills of 0.58 against 0.49 and a maximum drawdown of 37.8% against 45.6%. Its deflated Sharpe ratio over the family's four trials was 0.979, but its mean return over GLD after costs and UK tax is just below zero, so the evaluator gives it the verdict "candidate". The rule held GLD on 97.8% of days and left it in only nine spells, 131 days in all. Spells of the same lengths placed at random matched the rule in 1 of 10,000 draws, so the timing of the exits is unlikely to be chance on this path. But the edge rests on few events. With the spells of October 2008 and of 2013 put back in gold, the rule's Sharpe ratio less GLD's falls from 0.085 to 0.012. UK tax on the gains that each exit realises takes all of the mean daily gap over GLD. GLD became an HMRC reporting fund only in October 2011, and a gain on a holding from before then is taxed as income. The 0.5-point level was set by an author who knew of the 2013 and 2022 episodes, and those two years give 77% of the gap. The rule leaves gold about 0.41 times a year, so a paper trade of one year has a 66% chance to see no exit at all. A paper trade can check that the rule runs as specified, but it cannot test the edge in any useful time.

**Status:** Preprint. Work left: #1066 (the review of the source, Barsky et al., 2021).

## Note of 23 December 2026

Protocol version 15 (#3492) charges square-root price impact on each price fill. On the rerun at the record's time, the rule earns 11.08% a year, against 11.09% before. Its Sharpe ratio stays 0.58, its deflated Sharpe ratio stays 0.979, and its verdict stays *candidate*. The figures show the rerun. The text below gives the record before impact.

## Note of 20 December 2026

From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the rule's monthly Sharpe ratio over the bills, after costs and tax, beats its benchmark's by 0.001, with a one-sided p-value of 0.49 over 266 months. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Note of 14 December 2026

From protocol version 11 (#2948), the verdict's check of the excess after costs and tax reads the Sharpe ratio over the bills, not the mean return. The rule passes it when its Sharpe ratio after costs and tax beats GLD's. On the rerun of 14 December 2026, the rule's mean excess over GLD after tax is still just below zero, but its Sharpe ratio after tax beats GLD's by 0.00004 a day. So its verdict is now *paper trade*. The margin is thin, and the evidence in this paper about the few exits that carry the edge stands. The text below gives the record of the earlier protocol.

## Introduction

Gold pays no coupon. Barsky et al. (2021) state the consequence: "A rise in expected real rates, all else being equal, should drive down the price of gold." Their Figure 4 is a multiple regression on annual data from 1971 to 2019. With its other factors held fixed, "a percentage point rise in the long-term real interest rate lowers the real gold price by 13.1%". They also find that "from 2001 on, however, long-term real interest rates and pessimism about future economic activity appear as the dominant factors". Their regressions relate gold and the real rate in the same period. They do not say whether a change in the real rate forecasts gold's return over the next weeks, and they warn that their analysis "reveals correlations in the data, but does not in itself establish causality".

A rule that trades gold on the real yield must forecast. This project's first two trials of such a rule held gold only while the 10-year real yield was below its level of 20 or 252 trading days before. Both were out of gold about half the time, gave up much of gold's premium, and were rejected. The third trial, which this paper studies, changes the question. It asks whether a large rise in the real yield, not any rise, is followed by weeks in which gold does badly. The rule is the strategy `gold-real-yield-shock-exit`, whose page is at [strategies/gold-real-yield-shock-exit.html](https://open-familyoffice.com/strategies/gold-real-yield-shock-exit.html). Its thesis was written before its test, and its recorded backtest gave it the verdict "paper trade". A rerun under the UK tax rules for offshore funds (#2746) lowered the verdict to "candidate", and this paper reports that rerun. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test, the results, what could make the rule fail, and what a paper trade must show.

Our contributions are:

- A test of the rule from 2004 to 2026 against GLD bought and held and against GLD held at the rule's own mean exposure, with the evaluator's correction for the family's trials.
- An account of each of the nine spells out of gold, and of how much of the rule's gap over GLD each one gives.
- A random-placement null that holds bills in spells of the rule's own lengths, placed at random. It separates the value of the exits' timing from the value of being out of gold on 131 days.
- A test of how far the edge survives when the spells that the thesis's author could have known of are put back in gold.
- The cost of UK tax to the rule's excess, and the length of paper trade that the measured edge implies.

The paper bears on question 13 in [`docs/research-questions.md`](../../docs/research-questions.md): what the strategies with the verdict "paper trade" have found, and how far each result can be trusted.

## Related work

Barsky et al. (2021) is the source of the mechanism. Their daily regression, from 7 January 2003 to 12 February 2021, relates the change in the log nominal price of gold to the changes in the 10-year TIPS yield and in the 10-year break-even inflation rate on the same day. The TIPS coefficient is −0.011, with a standard error of 0.004, significant at 1%, and the regression's $R^2$ is 0.012. In their annual regression the real rate is the 10-year Treasury yield less the Federal Reserve Board's survey-based ten-year inflation expectation (PTR), not the TIPS yield. In their quarterly series from 1971, they report that the negative relation between the real rate and the real gold price "does not show up in these data before 2001". The step from a relation in the same period to a forecast over the following weeks is ours, and the letter does not test it. The letter also says nothing about large shocks, and its data end before the rate rises of 2022. The project's review of the letter waits in #1066, so this paper rests on our own reading of the letter's web text.

The evaluation follows the project's protocol. The deflated Sharpe ratio of Bailey and López de Prado (2014) adjusts the Sharpe ratio for the number of trials and for the skewness and kurtosis of returns. The StepM procedure of Romano and Wolf (2005) controls the family-wise error of the test of a zero alpha across the trials of a family. The interval on the difference of two Sharpe ratios uses the circular block bootstrap of Politis and Romano (1992), which keeps the dependence of returns within each block. Their theorems are for the sample mean, and they give no rule for the block's length, so the use for a difference of Sharpe ratios and the block of 63 days are our choices. Lo (2002) shows that serial correlation changes how a Sharpe ratio scales with time, so the annual figures here, which assume independent daily returns, may be biased. The paper on paper-trading length in this repository ([How long must a paper trade run?](../paper-trading-length/README.md)) gives the length of a forward test that can detect a given Sharpe ratio. Among this project's other rules on gold, `gold-real-value` and `gold-vix-safe-haven` time gold on other signals, and a trend rule on gold would exit after a fall, not after a rise in the real yield. The paper on [high-yield bonds and lending standards](../hyg-lending-standards/README.md) found a similar pattern in another market: a filter that leaves an asset rarely, whose record rests on a few crises.

## Method

**The rule.** Let $y_t$ be the 10-year TIPS yield in percent on trading day $t$, FRED series `DFII10`, as it was known on that day in ALFRED's vintages. Once a week, the rule holds GLD with the whole book when

$$y_t - y_{t-20} < 0.5,$$

and holds three-month Treasury bills otherwise. The rule has two parameters: the window of 20 trading days, about four weeks, and the level of 0.5 percentage point. The window is the same as in the family's first trial. The thesis gives the level as a round number, and states that it was not tuned.

**Data and venue.** GLD's daily prices come from Yahoo Finance, adjusted for distributions, from 23 November 2004 to 11 December 2026, which gives 5,548 daily returns. GLD trades on NYSE Arca, a regulated venue, and charges a fee of 0.40% a year inside its price, by the issuer's [product page](https://www.ssga.com/us/en/intermediary/etfs/spdr-gold-shares-gld). Idle cash earns the three-month Treasury bill rate, FRED series `DTB3`. Each fill pays the fixed fee of Interactive Brokers for US stocks and half the spread. The spread is the issuer's quoted 1 basis point from 2024, and the harness's estimate from the daily high, low and close before then. The tax regime is the United Kingdom's, with open positions not sold at the end. GLD has been on HMRC's list of reporting funds only since 1 October 2011, so the harness taxes a gain on a holding that started before that day as an offshore income gain, at the income rate.

**The measures.** The Sharpe ratio is the mean daily return over bills divided by its standard deviation, times $\sqrt{252}$. The return a year compounds the total return over the calendar span. The maximum drawdown is the largest fall of compounded wealth from a peak, as a share of the peak. Turnover is the mean absolute change of weight a day. The tables give the rule net of costs and before tax. The evaluator's excess test, below, is after tax.

**The verdict.** The project's evaluator gives one of three verdicts: rejected, candidate, or paper trade. A paper trade is a forward test with no money at risk, on data that the rule has not seen, before any capital is committed. The verdict "paper trade" needs three things. The deflated Sharpe ratio over the trials of the family must be at least 0.95. StepM must reject a zero alpha at a family-wise error of 10%. The mean excess return over the benchmark, after costs and tax, must be above zero. The harness also checks the rule against a planted look-ahead oracle. Look-ahead bias is the use of information that was not public at the time of the trade. Data snooping is the search of many rules on one sample, and the trial count and the deflated Sharpe ratio adjust for it.

**The trials.** The family `gold-real-yield` has three trials, on the same data. The first held GLD while `DFII10` was below its level 20 days before. The second used 252 days. The third is this rule. The parameters of the third were chosen after the results of the first two were known. Each record counts all three trials. A fourth trial, `gold-two-year-yield-shock-exit` (2026-12-12), leaves gold after a shock to the 2-year nominal yield and is checked monthly. Its parameters came from this rule. The records now count four trials, and the deflated Sharpe ratios here are from that rerun.

**Spells.** A day is out of gold when the rule's daily return differs from GLD's by more than $10^{-9}$. A spell is a run of such days. A spell includes the day on which the rule sells GLD and the day on which it buys GLD back, so the rule's return over a spell is not the bills' return alone.

**The comparisons.** GLD bought and held is the benchmark. The exposure-matched null holds GLD at the rule's mean gross exposure, 97.8%, and bills for the rest, every day. Its Sharpe ratio equals GLD's, because its excess returns are GLD's times a constant. The random-placement null holds bills in nine spells of the rule's own lengths, placed at random in the record and apart from each other, and GLD on every other day, with no costs. We draw 10,000 such paths with seed 0, and compare each path's Sharpe ratio less GLD's with that of the rule's own spells, also with no costs. The leave-out test gives the days of some spells GLD's returns, as if the rule had stayed in gold then, and measures the rule's Sharpe ratio less GLD's again. The bootstrap interval on that difference resamples the paired daily returns in circular blocks of 63 days, about one quarter, with 5,000 replicates and seed 0.

**What this paper does not run.** Every number here comes from the recorded backtest, `backtests/gold-real-yield-shock-exit.json`, and from the records of the family's other two trials. The study reruns no backtest, so it adds no trial to the family. In particular, it does not test other levels or windows, because each would be a new trial. Figure 1 animates the build-up of the rule's lead over GLD, one cluster of spells at a time.

## Does the rule beat GLD over the whole record?

Over the whole record, the rule beat GLD on each measure in Table 1, by a small margin. It earned 11.12% a year against GLD's 9.62%, with a little less volatility, so its Sharpe ratio over bills was 0.58 against 0.49. Its maximum drawdown was 37.8% against 45.6%. Holding GLD at the rule's exposure did not do the same: the exposure-matched null earned 9.48% a year, with GLD's Sharpe ratio and a drawdown of 44.7%. So the rule's lead does not come from holding less gold.

**Table 1.** The rule net of costs and before tax, GLD bought and held, and GLD held at the rule's mean exposure of 97.8% with bills for the rest, from 23 November 2004 to 11 December 2026 (5,548 daily returns). The Sharpe ratio is over bills, a year.

| | The rule, net | GLD bought and held | GLD at the rule's exposure |
| --- | --- | --- | --- |
| Total return | +923.6% | +658.1% | +637.4% |
| Return a year | 11.12% | 9.62% | 9.48% |
| Volatility a year | 17.87% | 18.38% | 17.98% |
| Sharpe ratio | 0.58 | 0.49 | 0.49 |
| Maximum drawdown | 37.8% | 45.6% | 44.7% |

One of the evaluator's checks that set the verdict failed, so the verdict is "candidate". The deflated Sharpe ratio over the family's four trials was 0.979, above the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. But the mean excess over GLD after costs and tax was $-0.00003\%$ a day, not above zero. The harness's own exposure null, which holds GLD at random for the same share of time, puts the rule at its 99th percentile (p = 0.011). Costs, summed over the run as a share of capital, were 13.8%, and they take 2% of the Sharpe ratio before costs. The turnover was 0.34% a day, against 4.80% for the family's first trial.

The competitor check, which compares the rule with GLD after tax, warns for the same reason. Three more checks warn without changing the verdict. The bad-tick check flags 28 of GLD's daily moves, because each is more than four standard deviations, and the data-quality check flags one suspect move, on 15 April 2013. The 28 moves include the fall of 15 April 2013 (−8.78%) and the fall of 30 January 2026 (−10.27%). We read them as real moves of the gold price, not bad prints, but we did not check each one against a second source. The lower tail exponent of the returns is 2.82, under 4, so errors that rest on kurtosis may not hold.

The split at the source's date gives no clean test of the rule. The evaluator splits the record at 31 December 2021, the end of the year in which Barsky et al. (2021) was published. In the 1,241 days after it, the rule's Sharpe ratio was 0.91 against GLD's 0.81, and before it 0.61 against 0.52. But the thesis was written in December 2026, after the 2022 rate rises that it names. So the days after the source are not days that the author had not seen.

## Where does the lead come from?

The lead comes from nine spells, and Table 2 lists them. Outside them, the rule held GLD and earned GLD's return less a small cost. GLD fell in seven of the nine spells. The largest fall was 14.5%, from 7 October to 11 November 2008, when the rule lost 3.2%. In three spells of 2013, from June to September, GLD fell 2.4%, 6.6% and 5.5%, and the rule lost 1.3%, 0.1% and 0.2%. In two spells of 2022, GLD fell 4.5% and 3.1%, and the rule lost 0.02% and gained 1.2%.

**Table 2.** Each spell out of gold: the days on which the rule's return differs from GLD's, including the days of each switch. The returns are over the spell, net of costs and before tax. The share is the spell's sum of the rule's daily return less GLD's, over that sum for the whole record.

| Spell | Days | GLD | The rule | Bills | Share of the gap |
| --- | --- | --- | --- | --- | --- |
| 2008-10-07 to 2008-11-11 | 26 | −14.5% | −3.2% | +0.07% | 41% |
| 2010-12-14 to 2010-12-21 | 6 | −0.5% | −0.3% | +0.00% | 1% |
| 2013-06-04 to 2013-06-11 | 6 | −2.4% | −1.3% | +0.00% | 4% |
| 2013-06-18 to 2013-07-16 | 20 | −6.6% | −0.1% | +0.00% | 23% |
| 2013-09-10 to 2013-09-17 | 6 | −5.5% | −0.2% | +0.00% | 19% |
| 2020-03-24 to 2020-03-31 | 6 | +1.2% | −3.3% | −0.00% | −17% |
| 2022-04-12 to 2022-05-03 | 15 | −4.5% | −0.02% | +0.05% | 16% |
| 2022-09-07 to 2022-11-01 | 40 | −3.1% | +1.2% | +0.53% | 15% |
| 2026-09-29 to 2026-10-06 | 6 | +1.2% | +0.8% | +0.09% | −1% |

Figure 1 shows the same pattern over time. The rule's wealth over GLD's is flat between spells, because the rule then holds GLD. It steps up in October 2008, in three steps in 2013 and in two steps in 2022. It steps down in March 2020, when the rule sold GLD after a fall and GLD rose while the rule held bills. It ends at 1.35: the rule ends with 35% more wealth than GLD, before tax. Figure 2 sets each spell's return for GLD beside the rule's.

![Figure 1: the rule's wealth over GLD's at each month end, built up one cluster of spells at a time](media/ratio.svg)

**Figure 1.** The rule's wealth over GLD's at each month end, from November 2004 to December 2026, net of costs and before tax. The ticks under the line mark the start of each spell out of gold. The animation adds the line to 2008, 2010, 2013, 2020, 2022 and 2026 in turn, and the last frame shows it all.

![Figure 2: GLD's return and the rule's in each of the nine spells out of gold](media/spells.svg)

**Figure 2.** The return over each spell of GLD and of the rule, net of costs and before tax. The rule's return includes the days of each switch.

Two spells give 63% of the gap: October 2008 gives 41%, and the spell from June to July 2013 gives 23%. The years 2013 and 2022 together give 77%. These are the years that the thesis named as the shocks it expected to avoid.

## Is the timing better than chance?

On this one path, the timing of the exits is better than chance. The rule's own spells, with no costs, give a Sharpe ratio 0.105 above GLD's. The 10,000 paths with spells of the same lengths at random places give a mean of −0.006, with a standard deviation of 0.031 and a 95th percentile of 0.045. Only 1 of the 10,000 reaches the rule (Figure 3, left). Random exits from gold cost a little, because gold earned a premium over bills on most days. The rule's exits gained, because they fell in weeks when gold fell.

The bootstrap agrees. Resampled in blocks of a quarter, the rule's Sharpe ratio less GLD's is 0.085, with a 95% interval from 0.001 to 0.183, and 2.3% of the replicates are at zero or below. The interval is narrow because the rule and GLD have the same returns on 97.6% of days, so most of the noise is shared.

![Figure 3: random spells against the rule's spells, and the edge left when spells go back in gold](media/tests.svg)

**Figure 3.** Left: histogram of the Sharpe ratio less GLD's, before costs, of 10,000 paths that hold bills in nine spells of the rule's lengths placed at random. The vertical line is the rule's own spells, before costs. Right: the rule's Sharpe ratio less GLD's, net of costs and before tax, as recorded and with the named spells' days given GLD's returns.

## How much rests on 2008 and 2013?

Nearly all of the edge rests on the spells of 2008 and 2013. Table 3 puts spells back in gold, one group at a time. With October 2008 put back, the rule's Sharpe ratio less GLD's falls from 0.085 to 0.048. With the three spells of 2013 put back, it falls to 0.049. With both, it falls to 0.012, and the mean daily gap over GLD before tax falls from 0.0050% to 0.0007%. Putting back the two spells of 2022 cuts the difference to 0.061. Putting back the spells of 2013 and 2022, the episodes that the thesis named in advance, cuts it to 0.025. The spell of March 2020 is the only one whose removal helps the rule: without it, the difference rises to 0.096.

**Table 3.** The rule's Sharpe ratio less GLD's, net of costs and before tax, when the named spells take GLD's returns, and the mean daily gap over GLD.

| Spells put back in gold | Spells | Sharpe ratio less GLD's | Mean daily gap |
| --- | --- | --- | --- |
| None (as recorded) | 0 | 0.085 | 0.0050% |
| 2008 | 1 | 0.048 | 0.0030% |
| 2013 | 3 | 0.049 | 0.0027% |
| 2022 | 2 | 0.061 | 0.0035% |
| 2020 | 1 | 0.096 | 0.0059% |
| 2013 and 2022 | 5 | 0.025 | 0.0012% |
| 2008 and 2013 | 4 | 0.012 | 0.0007% |

The random-placement null and the leave-out test answer different questions. The null asks whether nine spells this well placed could come from chance, and the answer is that they rarely do. The leave-out test asks how many independent events carry the result, and the answer is about four, in two episodes. A rule that avoided two large falls of gold by luck would also pass the null, because the null does not count how few events there are. So the two tests together show a rule whose exits were well timed in two episodes, not a rule with a measured rate of success over many.

The drawdown tells the same story. Both the rule's largest fall and GLD's run from 22 August 2011 to 17 December 2015. The rule fell 37.8% and GLD 45.6%, and the difference comes from the three spells of 2013 inside that fall.

## What does tax take?

UK tax takes all of the rule's excess. Before tax, the rule's mean daily return was 0.0050% above GLD's. After tax, the evaluator's measure is $-0.00003\%$, so tax takes 101% of the gap. The cause is the exits. Each sale of GLD realises the gain since the last purchase, and the tax on it is due that tax year. GLD bought and held realises nothing, because the harness does not sell open positions at the end. The tax on each sale also depends on when the holding started. GLD has been an HMRC reporting fund only since 1 October 2011. A gain on a holding that started before that day is an offshore income gain, taxed at the income rate, with no annual exempt amount and no offset from capital losses (#2746). The rule's exits of October 2008, December 2010 and June 2013 each sold a holding that started before that day, and the first two sold gains of several years. GLD held from 2004 has no such sale. Summed over the tax years, the rule's extra tax was 28% of its equity. When the harness taxed all of GLD's gains as capital gains, tax took 76% of the gap, and the excess after tax was 0.0012% a day, which gave the verdict "paper trade". An investor in a tax-free account would keep the gap before tax, but the project's verdict is for a UK taxpayer, and for that taxpayer the rule does not beat GLD.

## What do the factors explain?

We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum. Over 5,519 days, the factors explain 2.0% of the variance. The rule loads 0.06 ($\pm$ 0.02) on the stock market and 0.10 ($\pm$ 0.02) on momentum. Its alpha after the factors is 9.9% a year ($\pm$ 3.7%). That alpha is mostly gold's own return over bills, which the equity factors do not explain. It is not a measure of the rule's edge over GLD, which holds the same asset on 97.8% of days. The rule's beta to GLD is 0.94.

## What must a paper trade show?

With the verdict "candidate", the rule does not start a paper trade. This section says what a paper trade would have to show if the verdict went back to "paper trade". HMRC's election for funds that become reporting funds does not do that: it raises this rule's tax (#2915). A paper trade cannot test the rule's edge in a useful time. By the first-order length of the paper on paper-trading length, a one-sided test at 5% with 80% power needs about $6.2/S^2$ years, where $S$ is the live annual Sharpe ratio. At the full-record Sharpe ratio of 0.58, that is 18.5 years. At the Sharpe ratio after the source's date, 0.91, it is 7.5 years. Both numbers test the rule's Sharpe ratio over bills, which is mostly gold's own. A test of the edge over GLD would need far longer, because that difference, 0.085, is a small part of either Sharpe ratio.

The edge also needs events, and they are rare. The rule left gold nine times in 22.0 years, about 0.41 times a year, in six calendar years. If the exits came at that rate and at random, a paper trade of one year would see no exit with a chance of 66%, of two years 44%, and of three years 29%. The exits came in clusters, as in 2013 and 2022, so the true chance of a quiet year is probably higher.

The paper trade should therefore check what can be checked. First, the rule must read `DFII10` each week as it is published, and compute the 20-day change on the values then known. Second, its fills and costs must match the backtest's within the spread. Third, each week its position must match the backtest's decision on the same data. It should run until it has made at least one exit and one return to gold, so that both switches are tested. The rule should go live only as GLD with an exit, sized as a gold holding, and not as a source of excess return. Two results would refute the thesis. The first is a rise of more than 0.5 point in the real yield after which gold rises in the following weeks, as in March 2020, repeated over several spells. The second is an excess over GLD after tax at or below zero over a period with several exits.

## Discussion

The results fit one reading. The rule is GLD with a rare exit, and the exits were well timed in two episodes: the autumn of 2008 and the summer of 2013. The random-placement null shows that nine spells of these lengths seldom fall this well by chance. The leave-out test shows that four of them carry the result. Both can be true at once, and together they mean that the record shows a rule that worked twice, not a rule with a known rate of success.

Two other readings must be weighed. The first is hindsight. The thesis names the rise in real yields of mid-2013 and the 2022 rate rises as the shocks it expected to avoid, and its author knew the family's earlier results and gold's history. The level of 0.5 point was not tuned on a grid, but a round number chosen with those episodes in mind is still a choice that saw the data. The deflated Sharpe ratio counts the trials of the family. It does not count the author's knowledge. Without the 2013 and 2022 spells, the edge falls to 0.025. The second reading is that the mechanism and the events do not match. The thesis says that a large rise in the real yield comes from a change in the Federal Reserve's expected path, which the gold market prices slowly. On the thesis's reading, the 2013 and 2022 episodes fit that story, but this paper does not test what caused them. October 2008 and March 2020, the two shocks that came in markets under stress, gave the largest gain and the largest loss. We read those two as episodes of forced selling, in which the TIPS yield and gold moved for reasons other than news about policy, but we did not test this reading. If it is right, the rule's best spell came from a cause that its thesis does not claim.

Barsky et al. (2021) give the reason to expect gold to fall when the real yield rises, on the same day. The rule needs more: that gold keeps falling for weeks after a large rise. The record is consistent with that in 2013 and 2022, and in 2008, but the source does not support the lag, and nine events cannot establish it.

What could make the rule fail is clear. The rule trades one large exchange-traded fund about twice a year, so capacity is unlikely to be a limit. Crowding would show as gold that falls faster after a shock, so the rule's weekly check would sell after most of the fall. A change in the relation itself would also break it. The letter reports that the relation does not show up in its data before 2001, so it may not be stable. If gold's buyers came to care less about the US real yield, a shock would no longer move gold, and the rule would sell into rises such as March 2020.

## Limitations

- **Few independent events.** GLD starts in November 2004, so the test has nine spells in two episodes that matter. No statistic on this record can show that the rule will time the next shock. Spot gold from before 2004 would add the real-rate shocks of earlier decades, but `DFII10` starts in January 2003 ([FRED](https://fred.stlouisfed.org/series/DFII10)), so an earlier test would need another measure of the real rate.
- **Hindsight in the level.** The thesis's author knew of the 2013 and 2022 episodes when choosing 0.5 point. No test on this record can remove that knowledge. Only shocks after December 2026 are free of it.
- **No other levels.** The study tests no other level or window, because each would be a new trial of the family. So it cannot say whether 0.5 point sits on a plateau of good levels or on a peak.
- **The source read in its web text.** We read the letter's web page, not its PDF, and the project's review of it is open (#1066). The step from a relation in the same period to a forecast over weeks is ours.
- **The tax model.** The UK tax regime decides whether the excess is above zero. The first version of this paper taxed GLD's gains as capital gains, and gave the verdict "paper trade". HMRC's list of approved reporting funds shows that SPDR Gold Trust has been a reporting fund only since 1 October 2011, so the harness now taxes a gain on a holding from before that day as income (#2746). The model starts a holding at the buy that opens a position from flat. HMRC lets a holder elect a deemed disposal at market value on 30 September 2011, the day before GLD became a reporting fund (SI 2009/3001, reg 48). The harness now makes that election where it lowers the tax (#2915). For this rule, the election raises the tax, so the harness does not make it, and the verdict stays "candidate". On 30 September 2011, the rule held 2,531 units bought on 20 December 2010 at 135.11. It sold them on 3 June 2013 at 136.51, a small income gain. The election would tax the gain to that day's close of 158.06 as income, and leave a capital loss after it. Over the run, the rule's tax would rise from 98,903 to 132,328 in currency. Each later holding started after 1 October 2011, so its gains were capital gains already.
- **GLD, not gold.** GLD charges 0.40% a year, which both the rule and the benchmark pay when they hold it.
- **Serial correlation.** The Sharpe ratios scale daily ratios by $\sqrt{252}$, which assumes independent returns. Lo (2002) shows that serial correlation can bias the scaled ratio.

## Conclusion

The rule held GLD except in the weeks after the 10-year real yield rose by more than half a point in 20 trading days. It beat GLD from 2004 to 2026, with a Sharpe ratio of 0.58 against 0.49, and a drawdown of 37.8% against 45.6%. Its nine exits were better placed than random exits of the same lengths in all but 1 of 10,000 draws. But the edge rests on the spells of October 2008 and of 2013, without which it is near zero. UK tax, which treats some of the gains on GLD as income, takes all of what is left, so the verdict is "candidate". The level that defines a shock was chosen by an author who knew of the episodes that give most of the gain. The rule is best read as GLD with an exit that worked twice. A paper trade can show that it runs as specified, but only shocks after the thesis can show whether the exit works.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Barsky, R., Epstein, C., Lafont-Mueller, A., & Yoo, Y. (2021). *What drives gold prices?* Chicago Fed Letter, No. 464. [doi.org/10.21033/cfl-2021-464](https://doi.org/10.21033/cfl-2021-464).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest and its record, then the family's rerun, which counts every trial of the family in each record:

```bash
uv run python scripts/backtest.py gold-real-yield-shock-exit
uv run python scripts/backtest.py gold-real-yield --family
```

The paper's results and figures, from the records, with seed 0 for the bootstrap and the random-placement null:

```bash
uv run python scripts/gold_shock_study.py
uv run python scripts/paper_figures.py
```

The study writes `papers/gold-real-yield-shock-exit/results.jsonl`. Its lines with `kind` set to `record`, `tax`, `full`, `family`, `spell`, `leave out`, `bootstrap`, `timing`, `drawdown`, `exits` and `paper trade` hold every number in the text that the study computes. The rest come from the records in `backtests/`: the tail exponent, the suspect moves, the costs' share of the Sharpe ratio, and the first trial's turnover. The `path` lines hold the growth of 1 for Figure 1.

### Appendix B: The family

**Table 4.** The four trials of the family `gold-real-yield`, each from its record, from 23 November 2004 to 10 December 2026, or to 11 December 2026 for the third trial. The fourth trial, `gold-two-year-yield-shock-exit`, runs from 2 December 2004 to 11 December 2026 and is checked monthly. Each deflated Sharpe ratio counts four trials. The Sharpe ratio is over bills, a year. GLD's is 0.49, and its drawdown is 45.6%.

| Trial | Window | Level | Time in gold | Sharpe ratio | Maximum drawdown | DSR | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `gold-real-yield` | 20 days | 0 | 50.1% | 0.47 | 39.2% | 0.931 | rejected |
| `gold-real-yield-12m` | 252 days | 0 | 51.7% | 0.24 | 43.9% | 0.647 | rejected |
| `gold-real-yield-shock-exit` | 20 days | 0.5 | 97.8% | 0.58 | 37.8% | 0.979 | candidate |
| `gold-two-year-yield-shock-exit` | 20 days, `DGS2` | 0.5 | 97.3% | 0.52 | 45.6% | 0.954 | candidate |
