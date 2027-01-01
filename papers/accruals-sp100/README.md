# Low Accruals in the S&P 100: The Ranking Beat Random Books, but Without Amazon and Meta It Did Not Beat the Market

Sloan (1996) found that firms whose earnings come more from cash than from accruals earn more in later years. We test a quarterly rule that holds, in equal shares, the ten S&P 100 members with the highest cash from operations less net income, over total assets, as filed by then. From October 2009 to December 2026, net of costs, the rule grew 1 to 31, with a Sharpe ratio over bills of 0.98 and a maximum drawdown of 34%. Buy-and-hold of its universe grew 1 to 16, with a Sharpe ratio of 0.89. Of 1,000 books of ten names drawn at random each quarter from the same scored members, only one reached the rule's Sharpe ratio. The ten members with the highest accruals reached 0.66. So the ranking carries information in this universe, and the rule passes the test that its thesis set before the run: a Sharpe ratio above that of 1/N, at 0.72. But Amazon was in the book in 57 of 69 quarters and Meta in 32. From April 2010, when the book first held ten names, the rule's Sharpe ratio is 0.93 against buy-and-hold's 0.86. Without those two names it is 0.85, so they carry all of the rule's lead over the market in that span. The two firms' non-cash charges do not explain the ranking's result. With depreciation added back to the score, the Sharpe ratio is 0.99. With pay in shares also added back, it is 0.96, and the book holds Amazon in only 21 quarters and Meta in 18. The rule's lead over buy-and-hold has a 95% bootstrap interval from −0.19 to 0.34. After tax, its Sharpe ratio trails buy-and-hold's by a small margin, so the repository's harness gives it the verdict "candidate", not "paper trade". A paper trade would need about 60 years to test the lead over buy-and-hold, and about 13 years to test the lead over every scored member.

**Status:** Preprint. Work left: #4097 (the studentised p-value of one comparison).

## Introduction

Earnings are the sum of cash from operations and accruals. Accruals are estimates, such as a rise in receivables or a charge for depreciation. Sloan (1996) showed that the accrual part of earnings persists less than the cash part. He also showed that stock prices act as if investors "fixate" on earnings and do not see the difference, so that firms with low accruals earn more in the following year. The effect is now thirty years old. McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) find that published predictors lose much of their return after publication, and lose more in large, liquid stocks. So the S&P 100 is a hard place for it.

The rule tested here is [`accruals-sp100`](https://open-familyoffice.com/strategies/accruals-sp100.html), from this repository's registry. Each quarter it scores each member of the S&P 100 by its latest annual cash from operations less its latest annual net income, over its latest total assets, each from the company's XBRL filings as filed by then. It holds the ten highest scores in equal shares. The first version of this paper gave the record of 9 December 2026, under which the harness gave the rule the verdict "paper trade". That verdict lets a strategy run forward on live data with no money at risk, and the project's rule is that each strategy with that verdict gets a paper. This version gives the record of 16 December 2026, under which the verdict is "candidate" (see *The verdict*). The paper bears on [question 13](../../docs/research-questions.md) of the project: what have the strategies with the verdict "paper trade" found?

The strategy's own write-up names the main doubt. Its lead over buy-and-hold is less than one standard error, and two large technology firms, Amazon and Meta, were in its book often. Their charges for depreciation and for pay in shares are large and are not cash, so their cash from operations is far above their net income. A score that favours them may have ridden their rise since 2010, not the accrual effect. This paper asks four questions. Does the ranking by accruals beat other books of the same size from the same members? Does the result survive without Amazon and Meta? Does it survive a score that adds depreciation back? And does it survive a score that also adds pay in shares back?

The contributions are these:

- A replication of the recorded backtest from the harness's own market, policy and simulation, which matches the record on each of 4,326 days.
- A comparison of the rule with every scored member in equal shares, with the ten highest accruals, and with 1,000 random books of ten from the same members.
- Three diagnostics that each change one thing in the rule: a score with depreciation added back, a score with depreciation and pay in shares added back, and a universe without Amazon and Meta.
- The rule's results in each half of the record and from the first quarter with a full book, its costs and factor loadings, and the length of paper trade that each of its leads would need.

## Related work

Sloan (1996) measured accruals from the balance sheet: the change in non-cash current assets, less the change in current liabilities other than short-term debt and taxes payable, less depreciation. He scaled each part by average total assets. On 40,679 firm-years of NYSE and AMEX firms from 1962 to 1991, the coefficient of next year's earnings on the accrual part was 0.765, against 0.855 on the cash part. A hedge portfolio long the lowest-accrual decile and short the highest earned 10.4% in the first year after formation, size-adjusted (t = 4.71), and was positive in 28 of the 30 years. The long side alone earned 4.9% (t = 2.65). When he split accruals into their parts, the change in current assets predicted the next year's return most strongly (coefficient −0.35, t = −4.81), and depreciation did not predict it at all (−0.14, t = −0.57). Sloan measured returns from four months after the fiscal year-end, and excluded banks and insurers, for which Compustat had no data to compute accruals. Our test differs in six ways. It reads the cash-flow statement, not the balance sheet, so its accruals include pay in shares, deferred taxes and impairments. Its earnings are net income, whereas Sloan's were operating income after depreciation, which leaves out non-recurring items. It scales by the latest total assets, not their average. It trades at the quarter after each filing, not at a fixed lag. It holds only the long side. And it trades among the hundred largest US stocks, banks included, from 2009, eighteen years after Sloan's sample ends.

Later work places accruals among the inputs of broader scores. Piotroski (2000, [review](../../docs/literature/piotroski-f-score.md)) uses one accrual test, cash from operations above net income, as one of nine signals of a value stock's strength, and he notes that his signals draw on results documented before his paper. His test of the score against 1,000 random portfolios of the same size is the model for this paper's random books. Asness et al. (2019, [review](../../docs/literature/quality-minus-junk.md)) count low accruals as one input of profitability in their measure of quality. Jensen et al. (2023, [review](../../docs/literature/jkp-replication-crisis.md)) group accruals as one of 13 themes of factors, and they find that most factors in the US replicate out of sample, although their alphas fall by about a third after the original sample. Lou et al. (2019, [review](../../docs/literature/overnight-intraday-tug-of-war.md)) find that accruals earn their premium intraday, not overnight. In this repository, `piotroski-f-score-sp100` holds the same universe by the F-score and was rejected, and `asset-growth-sp100` holds it by low growth of assets and has the verdict "candidate". This paper adds a test of the accrual signal alone in a universe of large stocks, with controls for the names that carry it.

## Method

**Terms.** A day's *excess return* is the book's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times $\sqrt{252}$, because US stocks trade on about 252 days a year. Its standard error is the one that Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) gives for independent, normal returns, and the scaling by $\sqrt{252}$ also assumes independent returns. The *maximum drawdown* is the largest fall of wealth from a past peak. *Turnover* is the mean of the summed absolute changes in the weights, each day. A member's *score* is its latest annual cash from operations less its latest annual net income, over its latest total assets. A high score is low accruals. A member is *scored* in a quarter when all three values were filed by then.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. Under protocol version 13, the verdict "paper trade" needs four things. First, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014, [review](../../docs/literature/deflated-sharpe-ratio.md)). Second, StepM (Romano & Wolf, 2005, [review](../../docs/literature/stepwise-multiple-testing.md)) must reject a zero alpha at a 10% family-wise error. Third, the Sharpe ratio over bills after costs and tax must beat the benchmark's. Up to protocol version 10, this check read the mean excess over the benchmark, not the Sharpe ratio (#2948). Fourth, the maximum drawdown must be at most 50% (#3118). *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and fails the run if it does not catch it. *Data snooping* is the choice of a rule after tests of many rules on the same data, and the DSR allows for it by counting the trials of the strategy's family. *Survivorship bias* is the error that comes from a universe that leaves out the firms that failed. *In-sample* data is data that the rule's source could have seen, and *out-of-sample* data came later.

**The market and the data.** The rule trades US stocks on their primary exchanges, from daily closes. The prices come from Yahoo Finance, and the prices of 17 departed members from Alpha Vantage. The fundamentals come from the SEC's XBRL filings (`sec-xbrl`). Each value is public from the day after its filing, and a later filing that restates it is a new vintage, so the rule reads only what was filed by then. The field for pay in shares, `share_based_compensation`, reads the add-back on the cash-flow statement (`ShareBasedCompensation`), or else the expense (`AllocatedShareBasedCompensationExpense`) (#2398). The universe is 157 tickers: the members of the S&P 100 that the registry holds, with past members that it could price. A ticker can be held only while it is a member of the index as known then, from the registry's `index-history` dataset. Each symbol of a member has its own window of membership (#2615), and Exxon's two CIKs are read as one company (#2531). The sample runs from 2 October 2009 to 14 December 2026: 4,326 days and 69 quarters, the last of them in progress.

**The rule.** At the first daily bar of each calendar quarter, the rule scores each member, and holds the ten highest scores in equal shares. The weights then drift until the next quarter. A member that lacks any of the three values has no score. XBRL filing began in about 2009, so on 2 October 2009 only one member, Amazon, was scored, and on 4 January 2010 only seven. From April 2010 the book held ten names. The registry's XBRL fields include no change in receivables, inventory or payables, so the score is total accruals from the cash-flow statement, not Sloan's measure from the balance sheet. Like Sloan's, it counts depreciation as an accrual. Unlike his, it also counts stock-based pay, deferred taxes, impairments and gains on sales.

**The family and its trials.** The rule is the first trial of its family, so the DSR counts one trial. No other parameter set was tried, and the count of ten names came from the thesis before the test. The thesis also set its own test before the run: the rule is refuted by a Sharpe ratio at or below that of 1/N, or by the verdict "rejected". The registry holds other strategies on the same universe, such as `piotroski-f-score-sp100` and `asset-growth-sp100`. Their trials are not counted in this family, although a researcher who tries many signals on one universe snoops in the sense above.

**Costs and tax.** Each fill pays the cost model's commission for Interactive Brokers' US stocks, and half of the stock's spread. From 2013, the spread is a quote from the SEC's file of spreads for that year, about 2.5 basis points for these stocks. Before 2013 the harness estimates it from daily highs and lows. The returns in this paper are net of costs and before tax. The harness applies the United Kingdom's tax regime in its check of the excess over the benchmark, with open positions not sold at the end.

**The benchmarks.** The verdict's benchmark is the harness's buy-and-hold of the 157 tickers. It shares its capital at the start among the 137 tickers that are listed then, and buys each of the other 20 at its listing with an equal share of the book (#1422). It also holds members that left the index. The harness also reports 1/N, which resets equal weights in each listed ticker each day (DeMiguel et al., 2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)). Neither benchmark follows the index's membership, so neither is the rule's own universe.

**The split at the source's date.** Sloan's paper was published in July 1996, and the XBRL filings start in 2009. So the whole record is after the source, and the harness's check of the out-of-sample period has no period before the split. We split the record by hand at the start of 2018, into 2,076 days before and 2,250 after, to see whether the result rests on the early years. We also report each run from 1 April 2010, the first quarter in which the book held ten names. Before it, the rule held Amazon alone for one quarter and seven names for another.

**The replication and the runs.** The script `scripts/accruals_study.py` builds the harness's market from the shared local store, with the recorded run's time, and leaves out any bar after the record's last. It runs the harness's own policy and simulation. Its net daily returns equal the recorded backtest's on each of 4,326 days, to within $10^{-6}$. It keeps the rule's book at each quarter's first day. Each diagnostic changes one thing in the registered rule, and runs on the same market, at the same quarters, with the same costs:

- *Every scored member*: the rule with a count of names above the universe's, so that it holds each scored member in equal shares.
- *The highest accruals*: the score negated, so that the ten members with the highest accruals are held.
- *Depreciation added back*: the score (cash from operations − net income − depreciation, depletion and amortisation) / total assets. This leaves mostly working-capital accruals and the other non-cash charges. A member that files no depreciation has no score.
- *Pay in shares also added back*: the score (cash from operations − net income − depreciation, depletion and amortisation − pay in shares) / total assets. This leaves out both large non-cash charges. Seven of the universe's 165 CIK series tag neither concept for pay in shares, so their members have no score here: Exxon, Chevron, Altria, International Paper, Simon Property and Berkshire Hathaway.
- *Without Amazon and Meta*: the rule on a universe with the two tickers removed, so that the eleventh and twelfth names take their places. In the fourth quarter of 2009, Amazon was the only scored member, so this book held cash in that quarter while the rule held Amazon alone.
- *Random books*: 1,000 runs, each of which draws ten names at random each quarter from that quarter's scored members, with seed 0. In the first two quarters, each holds every scored member.

No run is recorded as a backtest, so none adds a trial to the family. The diagnostics are not trials either. A registered revision with either new score would be a new trial.

**The tests.** The block bootstrap draws circular blocks of 20 trading days (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)), with 5,000 replicates and seed 0, and takes the same days for both runs in each replicate. It gives percentile intervals, whose coverage may differ from the nominal 95%. So we also give the two-sided p-value of the studentized bootstrap that Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) recommend for a difference of Sharpe ratios, with 4,999 draws in the same blocks. The book with pay in shares added back has no p-value, because its input series is no longer in the local store. The quarterly comparison takes each run's compound return over each quarter from April 2010, when the book first held ten names. It gives the mean gap of two runs and a paired t-statistic over 67 quarters.

**The figures.** Figure 1 moves: it adds the quarters one year at a time, because its argument is the order in which the rule took up its main names. The other figures are still.

## Which names did the rule hold?

The rule's book was concentrated in a few names that it held for years. Figure 1 shows the eight names that it held most. Amazon was in 57 of the 69 books, every quarter from the first to 2021, and again from 2023 to 2025. Meta was in 32: in short runs from 2014, and in every quarter from mid-2022. The energy firms ConocoPhillips and Occidental were in 33 and 24, Intel in 28 and Verizon in 24. Booking was in 23, and UPS in 22.

![Figure 1: which of eight names the rule held in each quarter](media/held.svg)

**Figure 1.** The eight names that the rule held most, with a filled square for each quarter in which the name was in the book of ten. The figure adds the quarters one year at a time, and then gives each name's count.

These names fall into two groups. Energy and telecom firms, such as ConocoPhillips, Occidental, Devon and Verizon, have large charges for depreciation and depletion, which the thesis expected. Amazon and Meta have large charges for depreciation and for pay in shares, so their cash from operations was far above their net income. Both groups have low accruals by the score's definition. Only the second group had a large rise in price over the record. The universe also holds two share classes of Alphabet, and the rule held both in 10 of its 69 quarters, so in those quarters one company had a fifth of the book.

## Does the ranking beat other books of the same members?

The ranking by accruals did better than the other ways to hold the same scored members. Table 1 gives each run's results over the whole record. The rule's Sharpe ratio over bills is 0.98, against 0.78 for every scored member in equal shares and 0.66 for the ten highest accruals. The quarterly mean gap between the rule and every scored member is 1.69 points (t = 2.96), and the rule did better in 61% of the 67 quarters. The gap between the rule and the highest accruals is 1.79 points a quarter (t = 2.16).

**Table 1.** Each run over the whole record, from 2 October 2009 to 14 December 2026, net of costs and before tax, and its Sharpe ratio from 1 April 2010, when the book first held ten names. The Sharpe ratio is over bills, with Lo's standard error. The diagnostics change one thing in the rule and are not trials.

| Run | Growth of 1 | A year | Volatility | Sharpe ratio | Maximum drawdown | Sharpe ratio from April 2010 |
| --- | --- | --- | --- | --- | --- | --- |
| The rule | 30.6 | 22.1% | 21.1% | 0.98 $\pm$ 0.24 | 34.4% | 0.93 |
| Depreciation added back | 30.5 | 22.0% | 20.7% | 0.99 | 30.9% | 0.94 |
| Pay in shares also added back | 23.1 | 20.1% | 19.3% | 0.96 | 25.6% | 0.91 |
| Without Amazon and Meta | 15.9 | 17.5% | 19.6% | 0.84 | 36.8% | 0.85 |
| Every scored member | 11.3 | 15.2% | 18.1% | 0.78 | 34.6% | 0.71 |
| The highest accruals | 9.8 | 14.2% | 21.1% | 0.66 | 39.9% | 0.58 |
| Buy-and-hold of the universe | 16.1 | 17.6% | 18.3% | 0.89 | 36.2% | 0.86 |
| 1/N of the universe | 8.8 | 13.5% | 17.7% | 0.72 | 38.1% | 0.69 |

Random books of the same size show that the rule's result is far in the tail. Figure 3 gives the Sharpe ratios of 1,000 books of ten names, drawn at random each quarter from the scored members. Their median is 0.71, and 90% of them lie from 0.56 to 0.86. Only one of the 1,000, 0.1%, reached the rule's 0.98. The book of every scored member, at 0.78, beat the median random book because it is more diversified. The book of the highest accruals, at 0.66, sits near the middle of the random books, so it does not show the reverse effect that Sloan's short side would predict. The rule also passes the test that its thesis set: its Sharpe ratio is above 1/N's 0.72, by 0.26 with an interval from 0.01 to 0.49 and a studentized p-value of 0.046 (Table 2).

## Does the result depend on Amazon and Meta?

The rule's lead over the market depends on Amazon and Meta. Over the whole record, without the two names, the rule's Sharpe ratio is 0.84 and its growth is 1 to 16, against buy-and-hold's 0.89 and 1 to 16 (Table 1, Figure 2). That comparison includes the fourth quarter of 2009, in which the rule held Amazon alone and gained 46.5%, while the book without it held cash. That one quarter is 0.38 of the rule's log gap of 0.66 over the book without the two names. From April 2010, the book without them has a Sharpe ratio of 0.85, against the rule's 0.93 and buy-and-hold's 0.86. So in that span the two names carried about 0.08 of the Sharpe ratio, more than the rule's whole lead of 0.06 over buy-and-hold, and the rest of the book trailed the market by about 0.02. The book without them kept 86% of the rule's names, on average.

![Figure 2: the growth of 1 in the rule, its three diagnostics and buy-and-hold](media/growth.svg)

**Figure 2.** The growth of 1, net of costs and before tax, each week, on a log scale. It shows the rule, the score with depreciation added back, the score with pay in shares also added back, the rule without Amazon and Meta, and buy-and-hold of the universe. The book without Amazon and Meta held cash in the fourth quarter of 2009, when the rule held Amazon alone.

The ranking still has some value without the two names. Over the whole record, the book without them beats 92.3% of the random books, which can hold Amazon and Meta, although in 2009 it held cash while each random book held Amazon. From April 2010, its Sharpe ratio of 0.85 is above every scored member's 0.71. So the accrual ranking selects better than chance among the rest of the members. But it does not beat the market's own buy-and-hold, which the verdict reads. The rule's lead over buy-and-hold, 0.09 in the Sharpe ratio, has an interval from −0.19 to 0.34 ($p = 0.56$), and from April 2010 its lead of 0.06 has an interval from −0.21 to 0.32. The quarterly gap of 0.62 points has a t-statistic of only 0.99.

## Does depreciation explain the result?

Depreciation does not explain the result. With depreciation, depletion and amortisation added back to the score, the Sharpe ratio is 0.99, against the rule's 0.98 (Table 1). The gap has an interval from −0.21 to 0.17 (Table 2), and only 0.1% of the random books reach the diagnostic's ratio (Figure 3). The diagnostic shares only 67% of the rule's names, on average. It held fewer energy and telecom firms, and Amazon and Meta in 32 and 31 quarters. The quarterly gap between it and every scored member is 1.61 points (t = 2.85).

![Figure 3: the rule's Sharpe ratio among random books of ten from the same members](media/placebo.svg)

**Figure 3.** The Sharpe ratios over bills, net of costs, of 1,000 books of ten names drawn at random each quarter from the scored members. The vertical lines mark the rule and its diagnostics. In the fourth quarter of 2009 every book held Amazon alone, except the book without Amazon and Meta, which held cash.

So the score with depreciation added back does not separate Amazon and Meta from the accrual effect, because it still holds them often. Their low accruals likely come in part from pay in shares, which that score still counts. Adding depreciation back moves the score towards the parts of accruals in which Sloan found the effect: in his Table 7, the changes in current assets and liabilities predicted returns, and depreciation did not.

## Does pay in shares explain the result?

Pay in shares explains why the score chose Amazon and Meta, but it does not explain the ranking's result. With both charges added back, the book held Amazon in 21 of 69 quarters and Meta in 18, against 57 and 32 for the rule, and 32 and 31 with depreciation alone added back. It held both in the same quarter only once. The names that it held most were Gilead (33 quarters), AbbVie (29), Colgate-Palmolive (26) and Booking (24). Only 58% of its names were also in the rule's book, on average, against 67% with depreciation alone added back.

The result is almost the same. The Sharpe ratio with both charges added back is 0.96, against 0.98 for the rule and 0.99 with depreciation alone added back. The rule's lead over it is 0.02, with an interval from −0.18 to 0.21 (Table 2). Only 0.2% of the random books reached its Sharpe ratio (Figure 3). Its quarterly lead over every scored member is 1.12 points (t = 2.66). Its yearly return is lower, 20.1% against the rule's 22.1%, but its maximum drawdown is also lower, 25.6% against 34.4%. So a score without the two non-cash charges ranks almost as well against random books, and it holds mostly other names. The rule's result did not come only from the two firms' non-cash charges. But the lead of each form of the score over buy-and-hold is still less than one standard error, and a registered revision with either score would be a new trial that needs its own record.

**Table 2.** The rule's Sharpe ratio less each other run's, over bills, with a 95% interval from a circular block bootstrap of 20 days, 5,000 replicates and seed 0. The next columns give the share of replicates at or below zero and the two-sided p-value of the studentized test. The log gap is the log of the rule's final wealth over the other run's. The last three columns start on 1 April 2010. Against the book without Amazon and Meta, the interval over the whole record just excludes zero, but the studentized test does not reject equal ratios.

| Against | Gap in the Sharpe ratio | 95% interval | At or below zero | Studentized $p$ | Log gap | Gap from April 2010 | 95% interval from April 2010 | $p$ from April 2010 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Every scored member | 0.19 | −0.02 to 0.40 | 3.8% | 0.07 | 1.00 | 0.21 | −0.03 to 0.43 | 0.07 |
| The highest accruals | 0.32 | 0.02 to 0.61 | 1.8% | 0.04 | 1.14 | 0.34 | 0.02 to 0.66 | 0.04 |
| Depreciation added back | −0.01 | −0.21 to 0.17 | 56.2% | 0.87 | 0.01 | −0.02 | −0.22 to 0.19 | 0.88 |
| Pay in shares also added back | 0.02 | −0.18 to 0.21 | 45.2% | – | 0.28 | 0.02 | −0.20 to 0.23 | – |
| Without Amazon and Meta | 0.14 | 0.00 to 0.28 | 2.2% | 0.09 | 0.66 | 0.08 | −0.02 to 0.18 | 0.14 |
| Buy-and-hold of the universe | 0.09 | −0.19 to 0.34 | 27.7% | 0.56 | 0.64 | 0.06 | −0.21 to 0.32 | 0.65 |
| 1/N of the universe | 0.26 | 0.01 to 0.49 | 2.0% | 0.046 | 1.24 | 0.24 | −0.02 to 0.46 | 0.048 |

## Did the result hold in both halves of the record?

The rule did better than every scored member in both halves, but it beat buy-and-hold only in the second. Table 3 gives each run's Sharpe ratio before and after the start of 2018. From 2009 to 2017, the rule's ratio was 1.05, against buy-and-hold's 1.16 and every scored member's 1.01. Without Amazon and Meta, it was 0.82, below every scored member. From 2018 to 2026, the rule's ratio was 0.91, against 0.73 for buy-and-hold and 0.58 for every scored member. Without the two names it was 0.86, still above both.

**Table 3.** Each run's Sharpe ratio over bills and its return a year, in each half of the record. The standard error of each Sharpe ratio is about 0.34.

| Run | 2009–2017 Sharpe | 2009–2017 a year | 2018–2026 Sharpe | 2018–2026 a year |
| --- | --- | --- | --- | --- |
| The rule | 1.05 | 22.1% | 0.91 | 22.0% |
| Depreciation added back | 1.32 | 27.2% | 0.72 | 17.5% |
| Pay in shares also added back | 1.20 | 24.3% | 0.74 | 16.3% |
| Without Amazon and Meta | 0.82 | 14.2% | 0.86 | 20.6% |
| Every scored member | 1.01 | 18.4% | 0.58 | 12.2% |
| The highest accruals | 0.98 | 19.1% | 0.41 | 9.9% |
| Buy-and-hold of the universe | 1.16 | 18.2% | 0.73 | 16.9% |
| 1/N of the universe | 0.97 | 15.0% | 0.55 | 12.2% |

The halves tell two stories that differ. In the first half, the ranking helped only through Amazon and Meta, mostly Amazon, and the book without them lagged, in part because it held cash in its first quarter. The rule and the book without the two names both had their largest falls in the first half, with the trough early in 2016, after the fall in oil prices, which suggests that their energy names cost them most. In the second half, the ranking helped with or without the two names, and the highest accruals did worst of all. The two scores with non-cash charges added back did best in the first half, and no better than buy-and-hold in the second. With standard errors of about 0.34 in each half, no gap in Table 3 is precise.

## What do costs, drawdowns and factors show?

Costs are a small part of the result. The rule trades once a quarter, and its turnover is 0.85% of the book a day. It pays about 0.18% of its capital a year in commissions and spreads, which take 0.8% of its Sharpe ratio before costs. The spreads before 2013 are estimates from daily highs and lows, and later spreads are one year's quotes, so the costs are uncertain but small at any plausible size.

The rule's drawdowns are those of a book of large stocks. Its largest fall, 34.4%, came in the fall of oil prices to early 2016, and its largest fall in the second half, 32.3%, in the crash of March 2020. Every scored member, both scores with non-cash charges added back, and buy-and-hold had their largest falls in March 2020. The harness's own record notes that the test covers that crash, but not the financial crisis of 2008. The harness also warns that the lower tail exponent of the rule's returns is 2.73 $\pm$ 0.19. So the Sharpe ratio's errors, which assume a finite kurtosis, may be too small.

The factors explain about two thirds of the rule's daily variance. We take the fits from the record, on the 4,296 days on which the Fama–French factors are published. On the five factors with momentum, the rule's loading on the market is 0.97 ($\pm$ 0.02), on size −0.12 ($\pm$ 0.03) and on momentum −0.18 ($\pm$ 0.02). Its loadings on profitability, −0.01 ($\pm$ 0.04), and on investment, 0.08 ($\pm$ 0.06), are near zero. Its alpha after the factors is 8.6% a year ($\pm$ 3.0%). The negative loading on momentum means that the book often held stocks that had fallen. The profitability factor ranks firms by operating profitability and holds no measure of accruals, so the near-zero loading does not contradict Asness et al. (2019), whose profitability includes low accruals among six inputs. The alpha is large, but a large part of it may be the return of two stocks, Amazon and Meta, which a factor model does not span.

## The verdict

The harness's verdict on the rule changed sign between reruns, on a margin far inside the error of any Sharpe ratio. The record of 9 December 2026, under protocol version 10, gave it "paper trade", because its mean excess over buy-and-hold after costs and tax was positive. From protocol version 11 (#2948), the check reads the Sharpe ratio over bills after tax. On the rerun of 14 December 2026 the rule's Sharpe ratio after tax trailed buy-and-hold's by 0.0016 a day, so the verdict became "candidate". On the rerun of 15 December, under protocol version 12 (#3123), it beat buy-and-hold's by 0.0013 a day, so the verdict was "paper trade" again. Protocol 12 changes only the position check of discrete event runs, so it is not the cause.

This paper gives the record of 16 December 2026, under protocol version 13 (#3118). In it, the rule's Sharpe ratio after tax trails buy-and-hold's by 0.0018 a day, and its mean excess over buy-and-hold is $+0.0077\%$ a day. So the verdict is "candidate". Protocol 13 adds a cap on the maximum drawdown, which the rule passes at 34.4%, so it is not the cause either. The rule passes every other check: the DSR is 1.00 over one trial, and StepM rejects a zero alpha. Between the records of 9 and 16 December, #2531 (Exxon's two CIKs) and #2615 (a window for each membership symbol) changed the rule's books from January 2010, and buy-and-hold now buys each later listing (#1422). Over the whole record, the rule's Sharpe ratio over bills fell from 0.99 to 0.98, and buy-and-hold's rose from 0.86 to 0.89. #3174 checks why the gap after tax changes sign between reruns.

## What could make it fail?

Four things could make the rule fail. First, capacity is not likely to be a limit for a private book, because the rule trades the largest US stocks four times a year. Second, the result may be a coincidence of a few stocks. All of its lead over the market from April 2010 rests on two firms whose large non-cash charges came with a large rise in price, and the next decade's stocks with low accruals may not rise as they did. Third, a change in the rules of accounting could change the score. The treatment of stock-based pay, leases or capitalised software in the cash-flow statement moves cash from operations without a change in the business. Fourth, crowding: accruals are an input of widely used quality scores, so the effect among the largest stocks may already be priced. McLean and Pontiff (2016) find that decay after publication is largest where trading is cheapest.

The thesis set its own refutation before the run: a Sharpe ratio at or below 1/N's, or the verdict "rejected". The rule passed that test in this record. This paper adds a harder test, which the thesis did not set: a Sharpe ratio no better than that of every scored member, in the quarters after this record. The comparison should be the same as here, with the book of every scored member run beside the rule each quarter. A rule that beats random books in sample and then lags every scored member would show that its past lead came from a few names. A clear lead of the book without Amazon and Meta over buy-and-hold would support the accrual effect. In this record, that book trails buy-and-hold, which is the main reason to doubt that the rule beats the market.

## What must a paper trade show?

A paper trade can check that the rule runs as specified, but it can test only some of its leads in a useful time. The [paper-trading-length paper](../paper-trading-length/README.md) gives the length that a test needs. A one-sided test at 5% with 80% power needs about $(z_{0.95} + z_{0.80})^2 / S^2$ years, where $S$ is the true yearly Sharpe ratio of the series under test. At the rule's 0.98 over bills, that is 6.5 years, but a book of large stocks would beat bills with no signal. A lead over another run is a test of the daily difference, so its $S$ is the information ratio: the mean daily difference over its standard deviation, times $\sqrt{252}$. The rule's information ratio over every scored member is 0.68, which needs about 13 years. Over 1/N it is 0.64, which needs about 15 years. Over buy-and-hold it is 0.32, which needs about 60 years, and 109 years at the ratio of 0.24 from April 2010. Over the book without Amazon and Meta it is 0.47, which needs about 28 years. McLean and Pontiff (2016) add that a published signal may show little decay in its first year after a sample, so a short paper trade would also say little about decay.

If the rule's verdict becomes "paper trade" again, the paper trade should check what can be checked. First, the rule's book must match the backtest's on the same data, each quarter, with each filed value as known at the quarter's first day. Second, it should run the book of every scored member and the book without Amazon and Meta beside the rule, so that each quarter adds one pair to the comparisons in this paper. Third, it should report the score's three inputs, with depreciation and pay in shares, for each name held, so that a reader can see whether the book still rests on non-cash charges. The rule should not go live on the strength of the accrual effect until its book without its largest names beats the market.

## Discussion

The ranking by accruals did carry information in this universe, and the rule passes the test that its thesis set. Among the same scored members, the rule beat 999 of 1,000 random books, the book of every member, and the book of the highest accruals. In the second half of the record the ranking helped with or without Amazon and Meta. This agrees in sign with Sloan (1996), whose long side earned 4.9% a year over size-matched firms. It is also consistent with the replication of accruals by Jensen et al. (2023).

The rule's lead over the market is a different matter. The verdict reads buy-and-hold, and the rule's lead over it is 0.09 in the Sharpe ratio, with an interval that includes zero. From April 2010, without Amazon and Meta, the book trails buy-and-hold. Two firms that the score favoured for their non-cash charges also had large rises in price. The score likely did not choose them for the reason that Sloan's mechanism gives. In his words, investors "will tend to overprice (underprice) stocks in which the accrual component is relatively high (low)", because "the lower persistence of earnings performance attributable to the accrual component of earnings is not fully anticipated" (Sloan, 1996, p. 292). His Table 7 locates that effect in working-capital accruals, not in depreciation. Amazon and Meta were held for low accruals that came in large part from non-cash charges, which his tests do not tie to returns.

The two scores with non-cash charges added back are closer to working-capital accruals, the part in which Sloan found the effect, and they held the ranking's result. With both charges added back, the book held Amazon and Meta much less often, and still beat 99.8% of the random books. But both scores did much better than the rule in the first half and worse in the second, and their gaps with the rule have intervals of about 0.2 on each side. So this paper cannot say which form of the score is better. A registered revision would need its own trial and its own record.

Other explanations fit some of the facts. The rule's negative loading on momentum suggests that it often bought stocks after a fall, although its loading on value is small. Low accruals in this universe may also mark firms that invest heavily, whose depreciation is high. Such firms often grow their assets fast, which is the opposite of the tilt of `asset-growth-sp100`, which holds low growth of assets in the same universe. Finally, the survivorship of the universe may flatter all the runs. The harness found that at least 9 of the index's members in October 2009 had no prices in its data.

## Limitations

- **Survivors.** The universe leaves out members that were delisted or whose symbol now names another company. At least 9 members in October 2009 had no prices. Survivors flatter every run, and may flatter a ranked book more than an equal one.
- **A different measure.** The score is total accruals from the cash-flow statement, from net income, scaled by the latest total assets. Sloan's is working-capital accruals less depreciation, from the balance sheet, from operating income, scaled by average total assets. The registry has no field for the changes in working capital.
- **Pay in shares is missing for some firms.** Six members file neither concept that the field reads, so the score with pay in shares added back cannot rank them.
- **A first quarter of one stock.** In the fourth quarter of 2009 the rule held Amazon alone, because no other member had filed all three values. That quarter is a large part of its gaps over the whole record, so the paper also reports them from April 2010.
- **A short history.** XBRL filing began in 2009, so the record has 69 quarters, and none before the source or in the crisis of 2008.
- **Few names carry the result.** Two firms carry all of the rule's lead over the market from April 2010, and one share-class pair doubled one company's weight in 10 quarters.
- **A verdict on a knife's edge.** The verdict turns on a gap in the Sharpe ratio after tax of about 0.002 a day, which changed sign between reruns (#3174).
- **One trial, and others not counted.** The DSR counts one trial. It does not count the other signals that the registry has tried on the same universe.
- **The cost model.** The spreads before 2013 are estimates from daily highs and lows, and later spreads are one year's quotes.
- **Serial correlation and fat tails.** The Sharpe ratios scale daily ratios by $\sqrt{252}$, which assumes independent returns. The tail exponent of 2.73 suggests that errors based on kurtosis may be too small.

## Conclusion

The rule's ranking by accruals selected better than chance among the scored members of the S&P 100. Its Sharpe ratio of 0.98 beat 999 of 1,000 random books of ten, every scored member's 0.78 and the highest accruals' 0.66, and it passed its thesis's test against 1/N. Its lead over buy-and-hold rests on Amazon and Meta. From April 2010, the rule's Sharpe ratio is 0.93, the book without the two names 0.85, and the market 0.86. The two firms' non-cash charges do not explain the ranking's result. With depreciation added back the ratio is 0.99. With pay in shares also added back it is 0.96, from a book that holds the two firms much less often. After tax the rule trails buy-and-hold by a small margin, so its verdict is "candidate". A paper trade of about 13 years could test the lead over every scored member, but the lead over the market would need decades.

## References

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2019). *Quality minus junk*. Review of Accounting Studies, 24(1), 34–112. [doi.org/10.1007/s11142-018-9470-2](https://doi.org/10.1007/s11142-018-9470-2).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Jensen, T. I., Kelly, B. T., & Pedersen, L. H. (2023). *Is there a replication crisis in finance?* Journal of Finance, 78(5), 2465–2518. [doi.org/10.1111/jofi.13249](https://doi.org/10.1111/jofi.13249).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lou, D., Polk, C., & Skouras, S. (2019). *A tug of war: Overnight versus intraday expected returns*. Journal of Financial Economics, 134(1), 192–213. [doi.org/10.1016/j.jfineco.2019.03.011](https://doi.org/10.1016/j.jfineco.2019.03.011).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Piotroski, J. D. (2000). *Value investing: The use of historical financial statement information to separate winners from losers*. Journal of Accounting Research, 38, 1–41. [doi.org/10.2307/2672906](https://doi.org/10.2307/2672906).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Sloan, R. G. (1996). *Do stock prices fully reflect information in accruals and cash flows about future earnings?* The Accounting Review, 71(3), 289–315. [doi.org/10.2308/tar-9608042309](https://doi.org/10.2308/tar-9608042309).

## Appendices

### Reproduce

The closes, the memberships and the filings are on the project's Modal Volume. The study reads them, with the bills, from the shared local cache that `scripts/backtest.py` fills.

```bash
uv run python scripts/backtest.py accruals-sp100   # the recorded run
uv run python scripts/accruals_study.py            # results.jsonl
uv run python scripts/paper_figures.py             # the figures
```

The study leaves out any bar after the record's last. It stops if the rule's net run differs from the recorded backtest by more than $10^{-6}$ on any day, or if the rule's books, replayed, differ from the rule. It also stops if a diagnostic decides at other times or runs on other days. The bootstrap uses 5,000 replicates with seed 0, and the random books 1,000 draws with seed 0. No run is recorded, so none adds a trial.

### Sloan's text

The passages of Sloan (1996) cited here come from a scanned copy of the journal article, read with its text layer. Its account of the mispricing is on page 292, its measure of accruals and its sample on page 293, and the scaling and the start of the returns on page 294. The coefficients of persistence are on page 298, and the returns of the hedge portfolio and of its two sides on page 306. The count of positive years is on page 308, and the regressions on the parts of accruals (Table 7, panel B) on page 310. The repository's review page for the paper waits on #2390.

### The models used

Claude Opus 5.5 ran the study, wrote this paper and drew its figures, from the strategy that an earlier session of the same model proposed and tested. A separate session of the same model reviewed the citations.

## Addenda

### 2027-01-01

**The rule no longer reads stale filings (#5136).** The rule input `filed` read a company's last value of a field, however old it was. It now gives no value once the field is more than 456 days older than the company's newest balance sheet. BKNG's net income ended in 2015, TGT's had a gap from 2012 to 2023, and TMO's from 2013 to 2021. The rule held these companies on the old number. In a rerun at the same date, the Sharpe ratio is 1.048, against 1.014, and the return is 22.6% a year, against 21.9%. The largest fall is 35.6%, against 34.4%. The verdict stays *candidate*. The numbers and figures above are from the earlier record, and the study was not run again.
