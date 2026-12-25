# Which Part of a Buy-Write Before Federal Reserve Statements Earns Its Verdict?

A backtest verdict covers a whole rule, but a rule has parts, and a pass does not say which part earned it. We take apart a rule that passed. On the day of each scheduled statement of the Federal Open Market Committee (FOMC), it holds the S&P 500 with a call sold against it, but only when the VIX index is above its 20-day mean. It holds Treasury bills on every other day. From March 2002 to December 2026 it traded 83 times, earned 28 basis points over bills each time after costs, and received the verdict "paper trade". We find that the verdict needs neither the VIX condition nor the call. The same rule without the condition also gets it, and before costs the condition lowers the Sharpe ratio. The condition did select the better days: they beat the other statement days by 27 basis points, and those other days would not pass alone. Whether it can do so again is open. On 66 earlier statement days that the rule never saw, the gap is 5 basis points with a standard error of 20, which neither supports the condition nor rules it out. Over all days from 1994, the gap is 22 (p = 0.03), and a few days in 2008 and 2011 make much of it. The return beyond the index's own move is 4 to 8 basis points, about the cost of a trade. A paper trade would need about 23 years to confirm the return, so its use is to measure costs.

**Status:** Published 2026-12-25. Changes since are in the addenda at the end.

## Introduction

A trading rule is often built by revision. A first version fails, its author adds a condition that the failure suggests, and the second version passes. The pass is then read as support for the condition. That reading is an error unless the version without the condition fails on the same data, because the revision may have changed the data as well.

This paper studies such a case. The strategy `buy-write-pre-fomc-high-vix`, whose page is [strategies/buy-write-pre-fomc-high-vix.html](https://open-familyoffice.com/strategies/buy-write-pre-fomc-high-vix.html), revises a rule that sold put options on every FOMC statement day and was rejected. The revision made two changes. It added a condition on the VIX, and it moved to a sister index whose history starts five years earlier. The revised rule passed every gate. Its thesis, written before the test, gave the credit to the condition: investors demand a larger return for holding stocks into a statement when uncertainty is high, and option buyers pay more for protection.

By the project's rule (#1846), each strategy with the verdict "paper trade" gets a paper. This one asks what the verdict rests on: the statement days, the condition on the VIX, or the sold option. The answer decides what a paper trade can test, and who is on the other side. If the condition matters, the payer is an investor who sells stocks or buys protection in the days before a tense meeting. If only the statement days matter, the rule is one more way to hold the pre-FOMC drift, which others have documented, and which has weakened since 2011 (Hu et al., 2022).

Our contributions are:

- A diagnostic run of the rule without its condition on the evaluator, at the same costs. It passes too, although the days that the condition leaves out would not pass alone.
- A test of the condition on 66 statement days from 1994 to March 2002, on a closely related index with a longer history. The rule's own record leaves those days out.
- A map of the condition's gap over 40 choices of the VIX's age and window. It shows that the rule reads a VIX that is two trading days older than its trader would see.
- A split of the return into the index's move and the rest, and a count of the few days that carry it.
- An account of what a paper trade of this rule can settle, and what it cannot.

The paper bears on question 13 of [the research questions](../../docs/research-questions.md): what the units with the verdict "paper trade" show.

## Related work

**The drift before statements.** Lucca and Moench (2015, [review](../../docs/literature/pre-fomc-drift.md)) find that the S&P 500 rose by about 49 basis points on average in the 24 hours before scheduled FOMC announcements, from September 1994 to March 2011. From close to close on the announcement day, the window of the present rule, they report about 33 basis points. The numbers that we quote are from their staff report of August 2013. Our rule holds through the statement, which their main window leaves out. Two earlier papers of this project test the drift in the index itself: [as an overlay on a stock position](../pre-fomc-drift-overlay/README.md), which found that the gain had gone from 2016 on, and [on hourly bars](../pre-fomc-drift-hourly/README.md).

**Uncertainty as the cause.** Hu et al. (2022) offer an explanation. Uncertainty about the size of a statement's effect builds up in the days before it and resolves before the release, and investors earn a premium for bearing it. They read the VIX as a gauge of that uncertainty. In the draft of July 2021 that we read, they sort announcement days by the rise of the VIX over the six trading days that end on the eve. The fifth of the FOMC days with the largest rise earned 43.7 basis points before the statement, against 23.0 for the rest, from September 1994 to May 2018. The difference of 20.6 has a t-statistic of 1.82. The rule that we study takes its idea from this work, but not its measure. It compares the VIX with its own 20-day mean, it selects 42% of the days where they select 20%, and it holds until the close and not until the statement.

**The sold option.** Carr and Wu (2009, [review](../../docs/literature/variance-risk-premiums.md)) find that realised variance on the S&P 500 was on average far below the variance that options implied, so that sellers of variance earned a premium. Israelov and Nielsen (2015, [review](../../docs/literature/covered-calls-uncovered.md)) split a covered call into passive equity, short volatility and equity timing. They find that short volatility carries only 7% of the risk of a covered call at the money. Their split warns that a covered call held for one day is mostly a stock position, and our results agree.

**Decay and multiple tests.** McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) find that the returns of 97 published stock predictors were 58% lower after publication. Falck et al. (2022, [review](../../docs/literature/strategy-decay.md)) find that published US equity anomalies lost about half of their Sharpe ratio. The evaluator allows for the number of trials with the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and with the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). Neither correction asks which part of a rule earned its return. This paper adds that question.

## Method

**Terms.** A day's *excess return* is its return less that of three-month US Treasury bills (FRED series `DTB3`). A *basis point* is 0.01%. The *Sharpe ratio* is the mean daily excess return over its sample standard deviation, times $\sqrt{252}$. The *ratio per event* is the mean over the standard deviation of the returns on the days held, with no scaling. The *Sortino ratio* divides by the downside deviation below a target of zero in place of the standard deviation. The *maximum drawdown* is the largest fall of compounded wealth from an earlier peak. *Look-ahead bias* is the use of data that were not public at the time of a trade.

**The rule.** A *buy-write* holds a stock index and sells a call option on it. Cboe's BuyWrite index, BXM, holds the S&P 500 and sells a one-month call at the money on the third Friday of each month ([Cboe's methodology](https://cdn.cboe.com/resources/indices/governance/Cboe_BuyWrite_Indices_Methodology.pdf)). No one can buy BXM itself, so the rule copies it with listed options. Let $V_s$ be the VIX's close on day $s$, and let day $t$ have a scheduled statement. The rule holds the index from the close of day $t-1$, the *eve*, to the close of day $t$ when

$$
V_{e} > \frac{1}{20} \sum_{j=0}^{19} V_{e-j},
$$

where $e$ is the last day whose VIX was known. We call such a day a *high-VIX day*, and each other statement day a *low-VIX day*. The rule holds bills at all other times. The evaluator stamps a bar of the index at midnight before its day, and it counts the VIX as known two days after its date. So $e$ is two trading days before the eve on almost every event. A trader who acts at the eve's close would know that day's VIX. The rule's record is therefore free of look-ahead bias, but it tests an older signal than its thesis describes.

**Data.** BXM's daily file starts on 22 March 2002, and the record runs from 26 March 2002 to 24 December 2026, 6,226 days. The calendar of statements is this project's macro calendar, which knows each scheduled meeting from 1 January of its year. The span has 196 statement days, of which 83 are high-VIX days. One more meeting, in September 2003, is not among them: the calendar gives it two days, so the rule skipped it (#2170), and we leave it out. For the years before March 2002 we use a second Cboe index, BXMD. It follows the same plan with a call that is further out of the money, with a delta of 0.30. Its file starts in June 1986. On the 196 days, its returns have a correlation of 0.96 with those of BXM. The other series are SPY, a fund that holds the S&P 500, with its dividends, and the VIX from FRED.

**Costs.** The evaluator charges half of a spread of 4.4 basis points and a commission on each fill. The spread is an estimate, from SPY's option quotes at the monthly rolls since 2008. An entry and an exit cost 4.56 basis points together. The *tax regime* is that of a UK investor. Every return here is before tax, except in the verdict's comparison with bills.

**The verdict.** A *paper trade* runs a strategy forward on live data with no money at risk. For the verdict of that name, the evaluator needs all of the following. The run catches a planted rule that reads the future. The *deflated Sharpe ratio* (DSR), the probability that the true ratio is above the best that luck would give over the counted trials, is at least 0.95. StepM rejects a zero alpha at a 10% error rate. The monthly Sharpe ratio after costs and tax beats the benchmark's, here bills, with a one-sided p-value of at most 0.10. The drawdown is at most 50%, and the mean exposure is at least 1%. This rule is the ninth trial of its *family*, the set of rules on one idea whose trials are counted together. The source's working paper appeared at the National Bureau of Economic Research in 2019, so the evaluator calls the days after 2019 *out-of-sample*, and the earlier ones *in-sample*.

**The tests.** We compare the means of high-VIX and low-VIX days before costs. The standard error allows the two groups to have different variances, and $t$ is the gap over that error. The p-value comes from 20,000 random labellings of the same days with the same group sizes. It is one-sided, and its statistic is $t$, because the two groups' variances differ. We compare the ratios per event with a bootstrap of 20,000 draws, from each group alone. Each draw has seed 0.

**The diagnostic runs.** We rebuild the rule's days from the stored series, and they match all 83 days of the committed record. Then we run variants on the evaluator: without the condition, and on BXMD and SPY in place of BXM. Each run is judged as the ninth trial, in place of the rule. We made these runs after we knew the result, to explain it. None is recorded as a new trial or proposed as a strategy.

**Figures.** Figure 2 moves, because its point is when the gap arose.

## What did the rule earn?

The rule made 2.7% a year against 1.8% for bills, with a Sharpe ratio of 0.50, a Sortino ratio of 1.30 and a maximum drawdown of 1.6%. It was in the market on 1.3% of days, so the small drawdown reflects a small exposure and not a small risk on each day. Its DSR is 0.977. Per event it earned 32.5 basis points before costs, with a standard error of 10.9, and 27.9 after both fills. The median event earned 10.8 after costs, and 50 of 83 were positive. Its loadings on the usual stock factors are close to zero, again because it is mostly in bills. The alpha beyond five factors and momentum is 0.83% a year, with a standard error of 0.36%.

The strategy's page gives 30.2 basis points as the net mean. That figure pays for the entry only, because the evaluator books the cost of an exit on the next day. The evaluator's own measure for days in the market has the same fault (#4221). It does not affect the verdict, which reads every day.

## Does the verdict need the condition?

It does not. Without the condition, the rule holds all 196 statement days, and the evaluator still gives it "paper trade". Its DSR is 0.963, StepM rejects a zero alpha, and the comparison with bills has a p-value of 0.006. Table 1 gives this variant and others.

**Table 1.** The rule and its variants on the record's days, 26 March 2002 to 24 December 2026. The rule and BXM on every statement day were also run on the evaluator, with the same DSR. The other rows are computed from the daily returns, at the spread that the registry states for each ticker. Each DSR is after costs, and counts nine trials with the record's own variance of trials.

| Holding | Days held | Sharpe ratio before costs | Sharpe ratio after costs | DSR |
| --- | --- | --- | --- | --- |
| BXM, high-VIX days (the rule) | 83 | 0.57 | 0.50 | 0.977 |
| BXM, every statement day | 196 | 0.63 | 0.47 | 0.963 |
| BXM, low-VIX days | 113 | 0.27 | 0.06 | 0.365 |
| BXMD, high-VIX days | 83 | 0.55 | 0.50 | 0.977 |
| BXMD, every statement day | 196 | 0.58 | 0.49 | 0.968 |
| BXMD, low-VIX days | 113 | 0.24 | 0.14 | 0.530 |
| SPY, high-VIX days | 83 | 0.54 | 0.52 | 0.980 |
| SPY, every statement day | 196 | 0.53 | 0.51 | 0.972 |
| SPY, low-VIX days | 113 | 0.23 | 0.21 | 0.649 |

The condition raises the Sharpe ratio after costs by 0.01 to 0.03. The standard error of a yearly Sharpe ratio over these 24.7 years is about 0.20, from the formula of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)), so a difference of that size means nothing alone. For the two buy-writes, all of it is saved cost, because the rule trades less than half as often. Before costs, the condition lowers their ratio.

This does not mean that the condition picked days at random. The high-VIX days gave 80% of the gain of all 196 days before costs, and the low-VIX days have a DSR of only 0.365. So holding every statement day passes largely because it holds the high-VIX days too. The two facts fit together: the condition left out days that earned little for their number, but that also added little risk. What the variant shows is limited and definite. The verdict would have been the same without the condition, so the verdict is not evidence for it.

The evidence that led to the revision has the same weakness. The parent held every statement day through Cboe's put-writing index and was rejected with a DSR of 0.927. But from the parent's own first day in January 2007, BXM on every statement day has a DSR of 0.965, against 0.932 for the parent at the same variance of trials. The two indexes follow much the same plan, yet they fall on different sides of the level. The parent's rejection was therefore a near miss, which a change of index alone would have turned into a pass.

The count of trials matters more than the condition. The registry holds 35 strategies that read the FOMC calendar or belong to this family. If all of them count as trials, with the same variance, the DSR is 0.962 with the condition and 0.939 without it. This is the one place where the condition decides the label, and it needs a count that the evaluator does not use.

## Does a high VIX mark better days?

In the record it does. High-VIX days earned 32.5 basis points before costs and low-VIX days earned 5.9, a gap of 26.6 with a standard error of 11.7 (t = 2.27, p = 0.009). On other days the same split gives a gap of only 0.7, with a standard error of 2.5. So in this span the condition says something about statement days, and not about stocks in general.

The unseen days do not repeat it (Figure 1). From 1994 to March 2002, BXMD earned 20.8 basis points on 25 high-VIX days and 16.3 on 41 low-VIX days. The gap is 4.5, with a standard error of 19.7 (p = 0.41). For SPY the gap is −3.9, with a standard error of 27.4. On other days of the same years the condition did mark better returns on BXMD, by 12.2 basis points with a standard error of 4.2. That is the reverse of the record's pattern.

![Figure 1: the mean excess return of high-VIX and low-VIX statement days, by span](media/groups.svg)

**Figure 1.** Mean excess return over bills on statement days, before costs, with two standard errors each way. The unseen span has 66 statement days, and the record has 196.

This span cannot decide the question. If the true gap were the 27.2 basis points that BXMD shows in the record, a sample of the unseen span's size would find it at the 5% level with a probability of only 0.40. The two gaps are also not reliably different from each other (z = 0.93). Over all 262 days from 1994, the gap is 21.7 with a standard error of 11.9 (p = 0.03). The unseen span gives no independent support for the condition, and no refutation of it either.

High-VIX days also carry more risk. Their returns in the record have a standard deviation of 99 basis points, against 47 on low-VIX days. The ratio per event is 0.33 against 0.13, and the 95% interval of the difference is −0.07 to 0.46. From 1994 on BXMD, the difference is 0.16, with an interval of −0.08 to 0.39. A higher return in proportion to risk is therefore not established. For a strategy's Sharpe ratio, the number of days counts as well. From 1994, holding BXMD on every statement day has a Sharpe ratio of 0.50 after costs, and holding it on high-VIX days has 0.47. Over the longest history, the condition did not help.

## When did the gap arise?

Figure 2 adds up the two groups' returns over time. At the end of 2007, fourteen years after the first statement, high-VIX days had earned 11% in total and low-VIX days 9%. The lead of the high-VIX days comes from a small number of jumps after that.

![Figure 2: the summed excess return of high-VIX and low-VIX statement days, 1994 to 2026](media/paths.svg)

**Figure 2.** Summed excess return on statement days for BXMD, before costs. The figure adds four or five years at a time, and holds the full record at the end.

Table 2 gives the record's parts for BXM. The gap is positive in three of the four parts and negative from 2016 to 2019, which has only seven high-VIX days. No part separates the gap from zero alone. From April 2011, after the sample of Lucca and Moench (2015), the gap is 30.0 with a standard error of 16.2 (t = 1.85), and the low-VIX days earned only 2.2.

**Table 2.** BXM on statement days by period, before costs, in basis points over bills, with standard errors in brackets.

| Period | High-VIX days | Mean | Low-VIX days | Mean | Gap |
| --- | --- | --- | --- | --- | --- |
| March 2002 to March 2011 | 35 | 32.8 (15.1) | 36 | 13.8 (8.4) | 19.0 (17.2) |
| April 2011 to 2015 | 16 | 58.2 (34.3) | 22 | 3.0 (11.0) | 55.1 (36.0) |
| 2016 to 2019 | 7 | −22.2 (26.3) | 25 | 0.1 (5.1) | −22.2 (26.8) |
| 2020 to 2026 | 25 | 30.9 (17.8) | 30 | 3.4 (9.8) | 27.5 (20.3) |

The jumps are few. Without its two best days, 18 March 2008 and 9 August 2011, the rule's mean after costs falls from 27.9 to 18.0 basis points, and the gap falls to 16.7 (t = 1.74). The thesis named both days before the test, because they were the two largest gains of the rejected parent. So the author of the condition knew that these two days were in a crisis, when the VIX is usually high. Without the five best days the mean after costs is 10.6, and without the ten best it is 1.2. To leave out the best days of one group only is a harsh test. With the five best days left out of both groups, the gap is 14.7 (t = 1.72).

The source's sample ends in May 2018, so the years after 2019 are new to it. The high-VIX mean there, 30.9 basis points, is close to that of the whole record. This is the best evidence for the rule. It rests on 25 days, and its standard error of 17.8 does not exclude zero.

## Does the condition depend on its clock and its window?

A real effect of uncertainty should not need an old VIX. Figure 3 varies two choices: how old the VIX is, from the eve's close to four trading days before it, and how many days its mean covers.

![Figure 3: the gap by the window of the VIX's mean and by the VIX's age](media/clock.svg)

**Figure 3.** The gap between high-VIX and low-VIX statement days for BXM over the record, before costs, for 40 settings.

With a window of ten days or more, every setting gives a positive gap, from 14 to 30 basis points. So the record's gap is not an accident of one setting. The rule's setting is nevertheless among the best of them, where only 3 of the 40 give a larger gap, and a five-day window gives a gap below 8 at four of the five ages. With the eve's own VIX and the same window, the gap is 21.8, with a standard error of 11.5. The two versions agree on only 159 of the 196 days, so a paper trade that reads the live VIX at the eve's close would run a different rule from the one that was tested. It should read the same old value as the record.

The source's own measure does as well. We take the rise of the VIX over the six trading days to the eve, and call the top fifth of the 196 days high. BXM then earned 53.3 basis points on 39 high days and 8.2 on the rest, a gap of 45.1 with a standard error of 20.6. From 1994 on BXMD the gap is 30.0, with a standard error of 18.7. The cut-off uses the whole sample, so this split was not tradable. It is also not an independent test of Hu et al. (2022), because most of these days are in their sample.

## Is there an option premium?

The thesis expected the sold call to add a gain when uncertainty resolves. To test that, we subtract the index's part from each of the rule's 83 returns. The index's part is SPY's excess return on that day times a beta, the slope of BXM on SPY. Table 3 uses three betas, because the beta of a sold call changes with the index's level.

**Table 3.** The rule's return per event before costs, split into the index's part and the rest, in basis points. The total is 32.5.

| Beta measured on | Mean beta | Index's part | The rest | Standard error |
| --- | --- | --- | --- | --- |
| Days with no statement | 0.66 | 24.9 | 7.5 | 4.0 |
| The 83 days themselves | 0.75 | 28.2 | 4.3 | 3.8 |
| The 20 trading days before each event | 0.62 | 25.6 | 6.9 | 3.4 |

The index's part is between 77% and 87% of the return. The rest is positive in each row. It has a t-statistic of 1.9, 1.1 and 2.0, so the answer depends on the beta, and none of the three is strong. The first and third betas come from other days, when moves were smaller. The cost of a round trip, 4.6 basis points, is about the size of the rest. A round trip in SPY costs about a quarter of that. Table 1 shows the outcome: SPY on the same days has a slightly higher Sharpe ratio than the buy-write. The sold call lowers the risk of each day and its return in about the same proportion. A smaller position in SPY does the same with one order.

## What can a paper trade show?

A one-sided test at 5% with 80% power needs about $6.18/S^2$ years for a yearly ratio $S$ ([How Long Must a Paper Trade Run?](../paper-trading-length/README.md)). The rule trades 3.4 times a year. From its 83 returns after costs, its yearly ratio is 0.52, which gives 23 years. If the true ratio is half of that, which is the decay that Falck et al. (2022) report, it is 92 years. To confirm the gap between high-VIX and low-VIX days would take about 30 years at the record's own gap. No paper trade of a useful length can answer the question of this paper.

A paper trade can measure what the backtest assumed, which is the cost. The rule breaks even at 16.2 basis points a side, about seven times the charge of 2.3. That margin is wide, but the charge comes from new options at the money, traded at the monthly roll. The rule trades on other days, when the index's call can be far in the money or close to expiry. A useful paper trade would therefore do three things:

- Record the quoted and the paid spread of the index's own call at each entry and exit. Eight statement days a year give 16 such quotes, if quotes are also taken on low-VIX days.
- Hold a position in SPY of the same beta beside it, on the same days, to see whether the option earns its cost.
- Hold both on every statement day, and mark the days that the condition selects. This gives the comparison that the thesis needs at no extra risk, because no money is at stake.

Only one result would refute the rule early: a measured cost above 16 basis points a side. The comparison with SPY is slower. The return beyond the index's part has a standard deviation of about 35 basis points an event, so ten events, three years of the rule, give a standard error of about 11. A mean below zero over three years would not refute the rule either. At the record's ratio its probability is about 18%, and at half of that ratio about 33%.

## Discussion

One account fits the results. US stocks rose on scheduled statement days, and each S&P 500 position in Table 1, held on those days since 2002, clears the evaluator's level for the deflated Sharpe ratio. The condition on the VIX picks days with about twice the risk and, in the record, a much higher mean return. Whether that is an effect of uncertainty or of a few crisis days, these data cannot say. The sold call changes the size of the position and adds little.

Two other accounts remain possible. The first is that the premium for uncertainty is real but shows only when uncertainty is extreme, as in 2008 and 2011. The source's measure, which selects only the largest rises, gives a larger gap than the rule's. That is what this account predicts, but the number of such days is small. The second is that a high VIX marks days on which policy could surprise, and that the surprises after 2008 were mostly kind to stocks. The rule holds through the statement, so its return includes the news. Hu et al. (2022) find that the return after the statement was −3.1 basis points for their high group, which is not different from zero. Daily data cannot separate the two accounts.

The case also has a lesson for evaluation. The verdict tested the rule against bills. That is the right test for a decision to run the rule, but it cannot support the rule's thesis. The thesis itself listed three results that would refute it, and one compared high-VIX with low-VIX days. The rule passed that comparison, on a sample that its author had partly seen. A revision that adds a condition should be judged against the same rule without the condition, on the same data. Here that single run would have shown that the pass did not need the condition.

## Limitations

- **Few events.** The rule has 83 events. All of the statements about parts of the record rest on 7 to 48 of them.
- **A stand-in index.** The unseen span uses BXMD and not BXM. The two move together on statement days, but BXMD keeps more of a large rise.
- **The unseen days are unseen by the rule, not by the literature.** Lucca and Moench (2015) and Hu et al. (2022) include 1994 to 2002 in their samples. Their samples start in September 1994. Their results led to the rule.
- **A longer record on the evaluator.** On BXMD the evaluator starts in 1990 with the condition and in 1986 without it, and it rejects both, with DSRs of 0.924 and 0.930. Without the condition it also fails the comparison with bills (p = 0.18). Part of the cause is that these runs start with years that have no statement, which lower the daily ratio. The variance of the trials differs as well. From 1994, at the record's variance, the DSRs are 0.981 and 0.986. We did not separate the causes further.
- **SPY on the evaluator.** Its run starts in 1993 and is rejected with the condition and without it, with DSRs of 0.68 and 0.55. Its costs before 2001 rest on spreads estimated from daily ranges, and they are much higher than today's.
- **Costs.** The spread is an estimate for new options at the money, applied back to 2002. We have no quotes for the index's call on the rule's own days.
- **Capacity and crowding** are not measured. S&P 500 options and SPY trade in large size, but a known date invites others to trade ahead of it.
- **One day's window.** With one close a day, we cannot separate the hours before the statement from the reaction to it.

## Conclusion

The rule would have had the verdict "paper trade" without its condition on the VIX, and the index clears the level for the deflated Sharpe ratio without the option. So the verdict supports a position in US stocks on statement days, and it is not evidence for the thesis about uncertainty. The thesis is not refuted. High-VIX days earned most of the return, and their lead over low-VIX days is 27 basis points in the record and 22 over all days from 1994. But the lead rests on a few days in crises, two of which the author knew, and the 66 days that the rule never saw are too few to confirm it. The return beyond the index is about the size of the option's cost. The rule should run forward, if at all, beside its simpler versions, and to measure its costs.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Carr, P., & Wu, L. (2009). *Variance risk premiums*. Review of Financial Studies, 22(3), 1311–1341. [doi.org/10.1093/rfs/hhn038](https://doi.org/10.1093/rfs/hhn038).
- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [doi.org/10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810).
- Hu, G. X., Pan, J., Wang, J., & Zhu, H. (2022). *Premium for heightened uncertainty: Explaining pre-announcement market returns*. Journal of Financial Economics, 145(3), 909–936. [doi.org/10.1016/j.jfineco.2021.09.015](https://doi.org/10.1016/j.jfineco.2021.09.015). Draft of 28 July 2021: [en.saif.sjtu.edu.cn](https://en.saif.sjtu.edu.cn/junpan/PreAnn_20210728.pdf).
- Israelov, R., & Nielsen, L. N. (2015). *Covered calls uncovered*. Financial Analysts Journal, 71(6), 44–57. [doi.org/10.2469/faj.v71.n6.1](https://doi.org/10.2469/faj.v71.n6.1).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lucca, D. O., & Moench, E. (2015). *The pre-FOMC announcement drift*. Journal of Finance, 70(1), 329–371. [doi.org/10.1111/jofi.12196](https://doi.org/10.1111/jofi.12196).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The first command replays the committed record and fills the local store with its series. The study then rebuilds the rule's days, and stops if a day, a cost or the evaluator's own run differs from the record:

```bash
uv run python scripts/backtest.py buy-write-pre-fomc-high-vix --as-of record
uv run python scripts/buy_write_fomc_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_buy_write_fomc_study.py tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

The study writes `papers/buy-write-pre-fomc-high-vix/results.jsonl`, with seed 0 for each random draw. The measures are in `scripts/buy_write_fomc_model.py`, and the runs on the evaluator in `scripts/buy_write_fomc_runs.py`. The `trials` rows hold Table 1, the `split` rows Table 2 and Figure 1, and the `premium` rows Table 3. The `harness` rows hold the diagnostic runs with the result of each gate, the `clock` rows Figure 3, the `source` rows the split by the source's measure, and the `event` rows each statement day. Cboe's terms allow derived results only, so the file has daily returns and no index level.

### Who did the work

A draw of the project's experiment loop proposed the strategy, and a model wrote its thesis before the test. Claude Opus 5.6, a model of Anthropic, ran the study and wrote this paper. A second instance of the model, which did not write the paper, compared its citations and numbers with their sources. Its review changed the argument. The maintainer set the evaluation protocol and the rule that each strategy with the verdict "paper trade" gets a paper.

## Addenda

### 2026-12-25

**The family now has a tenth trial, and the verdict holds (`draw-1225033001`, #4220).** [`otm-buy-write-pre-fomc-high-vix`](../../registry/strategies/otm-buy-write-pre-fomc-high-vix.md) holds BXMD in place of BXM, with the same condition, from 1990. The evaluator rejects it, with a DSR of 0.927. This paper's own run of that variant gave 0.924 over 9 trials.

The rule's record was made again with 10 trials. Its days, returns and verdict are the same, and its DSR goes from 0.977 to 0.978. It rises because the Sharpe ratios of the 10 trials differ less from one another. The text, the tables and `results.jsonl` keep the count of 9 trials that the study used. A rerun of the study now counts 10 and gives slightly different DSRs.

**The evaluator's in-market figures now pay for each exit (#4221).** The text above says that the evaluator's own measure for days in the market pays for the entry only. That fault is fixed. The strategy's record now gives a net mean of 27.9 basis points for the 83 events, as this paper does, and not 30.2. Its probabilistic Sharpe ratio on those days goes from 0.996 to 0.993. The strategy still qualifies for the shared pool, and its verdict doesn't change.

### 2026-12-26

**The verdict is now *rejected*, with an eleventh trial (`draw-1225172533`).** [`buy-write-fomc-week-high-vix`](../../registry/strategies/buy-write-fomc-week-high-vix.md) keeps this rule's entry and holds the buy-write for three trading days more. It earned 6.5 basis points an event after costs, with a standard error of 22.6, and the evaluator rejects it. Its Sharpe ratio is far below those of the best trials. So the trials differ more from one another, and the bar of the DSR rises. The DSR of the rule in this paper goes from 0.978 over 10 trials to 0.924 over 11, below the level of 0.95. **The verdict changes from *paper trade* to *rejected*.** The rule's days and returns are the same, and so are the findings above. The change agrees with the text above that the count of trials matters more than the condition.

**A longer hold does not find an option premium either.** On the 83 events, the return that the index's move does not explain is +7.3 basis points on the statement day (standard error 4.0) and −8.5 on the next day (standard error 4.5). Over the four days it is −1.0 (standard error 7.6).
