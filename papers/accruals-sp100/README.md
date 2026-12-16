# Low Accruals in the S&P 100: The Ranking Beat Random Books, but Amazon and Meta Carried Most of Its Lead Over the Market

Sloan (1996) found that firms whose earnings come more from cash than from accruals earn more in later years. We test a quarterly rule that holds, in equal shares, the ten S&P 100 members with the highest cash from operations less net income, over total assets, as filed by then. From October 2009 to December 2026, net of costs, the rule grew 1 to 32, with a Sharpe ratio over bills of 0.99 and a maximum drawdown of 32%. Buy-and-hold of its universe grew 1 to 16, with a Sharpe ratio of 0.86. The repository's harness gives the rule the verdict "paper trade". Of 1,000 books of ten names drawn at random each quarter from the same scored members, only one reached the rule's Sharpe ratio. The ten members with the highest accruals reached 0.69. So the ranking carries information in this universe, and the rule passes the test that its thesis set before the run: a Sharpe ratio above that of 1/N, at 0.74. But Amazon was in the book in 57 of 69 quarters and Meta in 33. From April 2010, when the book first held ten names, the rule's Sharpe ratio is 0.95 against buy-and-hold's 0.83, and without those two names it is 0.88. Adding depreciation back to the score leaves the Sharpe ratio at 0.97 over the whole record, so depreciation does not explain the result. The rule's lead over buy-and-hold has a 95% bootstrap interval from −0.15 to 0.38. A paper trade would need about 66 years to test that lead, and about 13 years to test the lead over every scored member.

**Status:** Preprint. Work left: #2390 (a review page for Sloan, 1996).

## Note of 17 December 2026: pay in shares added back

The `sec-xbrl` dataset now has a field for pay in shares, `share_based_compensation` (#2398). It reads the add-back on the cash-flow statement (`ShareBasedCompensation`), or else the expense (`AllocatedShareBasedCompensationExpense`). A new diagnostic adds back both large non-cash charges: its score is (cash from operations − net income − depreciation, depletion and amortisation − pay in shares) / total assets. Seven of the universe's 165 CIK series tag neither concept, so their members have no score in this diagnostic: Exxon, Chevron, Altria, International Paper, Simon Property and Berkshire Hathaway.

These numbers come from a new run of the study on the record of 16 December 2026, from 2 October 2009 to 14 December 2026 (`results-2026-12-17.jsonl`). The paper's record of 9 December 2026 can't be run again. Since then, #2531 (Exxon's two CIKs) and #2615 (a window for each membership symbol) changed the rule's books from January 2010. So the numbers below differ a little from those in the text. In this run, the rule's Sharpe ratio is 0.98, and buy-and-hold's is 0.89.

**Amazon and Meta are no longer the names that the book holds most often.** With both charges added back, the book held Amazon in 21 of 69 quarters and Meta in 18, against 57 and 32 for the rule, and 32 and 31 with depreciation alone added back. It held both in the same quarter only once. The names that it held most were Gilead (33 quarters), AbbVie (29), Colgate-Palmolive (26) and Booking (24). Only 58% of its names were also in the rule's book, on average, against 67% with depreciation alone added back.

**The result is almost the same.** The Sharpe ratio with both charges added back is 0.96, against 0.98 for the rule and 0.99 with depreciation alone added back. The rule's lead over it is 0.02, with a 95% bootstrap interval from −0.18 to 0.21. Only 0.2% of the 1,000 random books of ten from the same scored members reached its Sharpe ratio. Its quarterly lead over every scored member is 1.12 points (t = 2.66, 67 quarters from April 2010). Its yearly return is lower, 20.1% against the rule's 22.1%, but its maximum drawdown is also lower, 25.6% against 34.4%. As with depreciation alone added back, it did better than the rule in the first half (Sharpe ratio 1.20 against 1.06) and worse in the second (0.74 against 0.91).

So pay in shares explains why the score chose Amazon and Meta, but it does not explain the ranking's result. A score without the two non-cash charges ranks almost as well against random books, and it holds mostly other names. This answers the doubt in *Does depreciation explain the result?*. The rule's lead over buy-and-hold did not come only from the two firms' non-cash charges. But the lead of each form of the score over buy-and-hold is still less than one standard error. A registered revision with this score would be a new trial and would need its own record. The body of the paper below is unchanged.

## Note of 16 December 2026

On the rerun under protocol version 13 (#3118) of 16 December 2026, the rule's Sharpe ratio after tax trails buy-and-hold's by 0.0018 a day. Its mean excess over buy-and-hold is $+0.0077\%$ a day. So its verdict is *candidate* again. Protocol 13 adds a cap on the maximum drawdown, which the rule passes at 34.4%, so it is not the cause. #3174 checks why the gap changes sign between reruns. The text below gives the record of protocol version 10.

## Note of 15 December 2026

On the rerun under protocol version 12 (#3123) of 15 December 2026, the rule's Sharpe ratio after tax beats buy-and-hold's by 0.0013 a day. Its mean excess over buy-and-hold is $+0.0105\%$ a day. So its verdict is *paper trade* again. Protocol 12 changes only the position check of discrete event runs, so it is not the cause. The returns are the same as before up to 9 December 2026. #3174 checks why the gap changed sign. The text below gives the record of protocol version 10.

## Note of 14 December 2026

From protocol version 11 (#2948), the verdict's check of the excess after costs and tax reads the Sharpe ratio over the bills, not the mean return. The rule passes it when its Sharpe ratio after costs and tax beats its benchmark's. On the rerun of 14 December 2026, the rule's mean excess over buy-and-hold is still $+0.0079\%$ a day, but its Sharpe ratio after tax trails buy-and-hold's by 0.0016 a day. So its verdict is now *candidate*. The returns did not change, and the text below gives the record of the earlier protocol.

## Introduction

Earnings are the sum of cash from operations and accruals. Accruals are estimates, such as a rise in receivables or a charge for depreciation. Sloan (1996) showed that the accrual part of earnings persists less than the cash part. He also showed that stock prices act as if investors "fixate" on earnings and do not see the difference, so that firms with low accruals earn more in the following year. The effect is now thirty years old. McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) find that published predictors lose much of their return after publication, and lose more in large, liquid stocks. So the S&P 100 is a hard place for it.

The rule tested here is [`accruals-sp100`](https://open-familyoffice.com/strategies/accruals-sp100.html), from this repository's registry. Each quarter it scores each member of the S&P 100 by its latest annual cash from operations less its latest annual net income, over its latest total assets, each from the company's XBRL filings as filed by then. It holds the ten highest scores in equal shares. Its recorded backtest gives it the verdict "paper trade", which lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper. This paper is that record, and it bears on [question 13](../../docs/research-questions.md) of the project: what have the strategies with the verdict "paper trade" found?

The strategy's own write-up names the main doubt. Its lead over buy-and-hold is less than one standard error, and two large technology firms, Amazon and Meta, were in its book often. Their charges for depreciation and for pay in shares are large and are not cash, so their cash from operations is far above their net income. A score that favours them may have ridden their rise since 2010, not the accrual effect. This paper asks three questions. Does the ranking by accruals beat other books of the same size from the same members? Does the result survive without Amazon and Meta? And does it survive a score that adds depreciation back?

The contributions are these:

- A replication of the recorded backtest from the harness's own market, policy and simulation, which matches the record on each of 4,322 days.
- A comparison of the rule with every scored member in equal shares, with the ten highest accruals, and with 1,000 random books of ten from the same members.
- Two diagnostics that each change one thing in the rule: a score with depreciation added back, and a universe without Amazon and Meta.
- The rule's results in each half of the record and from the first quarter with a full book, its costs and factor loadings, and the length of paper trade that each of its leads would need.

## Related work

Sloan (1996) measured accruals from the balance sheet: the change in non-cash current assets, less the change in current liabilities other than short-term debt and taxes payable, less depreciation. He scaled each part by average total assets. On 40,679 firm-years of NYSE and AMEX firms from 1962 to 1991, the coefficient of next year's earnings on the accrual part was 0.765, against 0.855 on the cash part. A hedge portfolio long the lowest-accrual decile and short the highest earned 10.4% in the first year after formation, size-adjusted (t = 4.71), and was positive in 28 of the 30 years. The long side alone earned 4.9% (t = 2.65). When he split accruals into their parts, the change in current assets predicted the next year's return most strongly (coefficient −0.35, t = −4.81), and depreciation did not predict it at all (−0.14, t = −0.57). Sloan measured returns from four months after the fiscal year-end, and excluded banks and insurers, for which Compustat had no data to compute accruals. Our test differs in six ways. It reads the cash-flow statement, not the balance sheet, so its accruals include pay in shares, deferred taxes and impairments. Its earnings are net income, whereas Sloan's were operating income after depreciation, which leaves out non-recurring items. It scales by the latest total assets, not their average. It trades at the quarter after each filing, not at a fixed lag. It holds only the long side. And it trades among the hundred largest US stocks, banks included, from 2009, eighteen years after Sloan's sample ends.

Later work places accruals among the inputs of broader scores. Piotroski (2000, [review](../../docs/literature/piotroski-f-score.md)) uses one accrual test, cash from operations above net income, as one of nine signals of a value stock's strength, and he notes that his signals draw on results documented before his paper. His test of the score against 1,000 random portfolios of the same size is the model for this paper's random books. Asness et al. (2019, [review](../../docs/literature/quality-minus-junk.md)) count low accruals as one input of profitability in their measure of quality. Jensen et al. (2023, [review](../../docs/literature/jkp-replication-crisis.md)) group accruals as one of 13 themes of factors, and they find that most factors in the US replicate out of sample, although their alphas fall by about a third after the original sample. Lou et al. (2019, [review](../../docs/literature/overnight-intraday-tug-of-war.md)) find that accruals earn their premium intraday, not overnight. In this repository, `piotroski-f-score-sp100` holds the same universe by the F-score and was rejected, and `asset-growth-sp100` holds it by low growth of assets and has the verdict "candidate". This paper adds a test of the accrual signal alone in a universe of large stocks, with controls for the names that carry it.

## Method

**Terms.** A day's *excess return* is the book's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times $\sqrt{252}$, because US stocks trade on about 252 days a year. Its standard error is the one that Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) gives for independent, normal returns, and the scaling by $\sqrt{252}$ also assumes independent returns. The *maximum drawdown* is the largest fall of wealth from a past peak. *Turnover* is the mean of the summed absolute changes in the weights, each day. A member's *score* is its latest annual cash from operations less its latest annual net income, over its latest total assets. A high score is low accruals. A member is *scored* in a quarter when all three values were filed by then.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014, [review](../../docs/literature/deflated-sharpe-ratio.md)). It also needs StepM (Romano & Wolf, 2005, [review](../../docs/literature/stepwise-multiple-testing.md)) to reject a zero alpha at a 10% family-wise error, and a positive mean excess over the benchmark after costs and tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and fails the run if it does not catch it. *Data snooping* is the choice of a rule after tests of many rules on the same data, and the DSR allows for it by counting the trials of the strategy's family. *Survivorship bias* is the error that comes from a universe that leaves out the firms that failed. *In-sample* data is data that the rule's source could have seen, and *out-of-sample* data came later.

**The market and the data.** The rule trades US stocks on their primary exchanges, from daily closes. The prices come from Yahoo Finance, and the prices of 17 departed members from Alpha Vantage. The fundamentals come from the SEC's XBRL filings (`sec-xbrl`). Each value is public from the day after its filing, and a later filing that restates it is a new vintage, so the rule reads only what was filed by then. The universe is 140 tickers: the members of the S&P 100 that the registry holds, with past members that it could price. A ticker can be held only while it is a member of the index as known then, from the registry's `index-history` dataset. The sample runs from 2 October 2009 to 8 December 2026: 4,322 days and 69 quarters, the last of them in progress.

**The rule.** At the first daily bar of each calendar quarter, the rule scores each member, and holds the ten highest scores in equal shares. The weights then drift until the next quarter. A member that lacks any of the three values has no score. XBRL filing began in about 2009, so on 2 October 2009 only one member, Amazon, was scored, and on 4 January 2010 only six. From April 2010 the book held ten names. The registry's XBRL fields include no change in receivables, inventory or payables, so the score is total accruals from the cash-flow statement, not Sloan's measure from the balance sheet. Like Sloan's, it counts depreciation as an accrual. Unlike his, it also counts stock-based pay, deferred taxes, impairments and gains on sales.

**The family and its trials.** The rule is the first trial of its family, so the DSR counts one trial. No other parameter set was tried, and the count of ten names came from the thesis before the test. The thesis also set its own test before the run: the rule is refuted by a Sharpe ratio at or below that of 1/N, or by the verdict "rejected". The registry holds other strategies on the same universe, such as `piotroski-f-score-sp100` and `asset-growth-sp100`. Their trials are not counted in this family, although a researcher who tries many signals on one universe snoops in the sense above.

**Costs and tax.** Each fill pays the cost model's commission for Interactive Brokers' US stocks, and half of the stock's spread. From 2013, the spread is a quote from the SEC's file of spreads for that year, about 2.5 basis points for these stocks. Before 2013 the harness estimates it from daily highs and lows. The returns in this paper are net of costs and before tax. The harness applies the United Kingdom's tax regime in its check of the excess over the benchmark, with open positions not sold at the end.

**The benchmarks.** The verdict's benchmark is the harness's buy-and-hold of the 140 tickers. It shares its capital at the start among the tickers that are listed then, and never adds one that lists later. It also holds members that left the index. The harness also reports 1/N, which resets equal weights in each listed ticker each day (DeMiguel et al., 2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)). Neither benchmark follows the index's membership, so neither is the rule's own universe.

**The split at the source's date.** Sloan's paper was published in July 1996, and the XBRL filings start in 2009. So the whole record is after the source, and the harness's check of the out-of-sample period has no period before the split. We split the record by hand at the start of 2018, into 2,076 days before and 2,246 after, to see whether the result rests on the early years. We also report each run from 1 April 2010, the first quarter in which the book held ten names. Before it, the rule held Amazon alone for one quarter and six names for another.

**The replication and the runs.** The script `scripts/accruals_study.py` builds the harness's market from the shared local store, with the recorded run's time. It runs the harness's own policy and simulation. Its net daily returns equal the recorded backtest's on each of 4,322 days, to within $10^{-6}$. It keeps the rule's book at each quarter's first day. Each diagnostic changes one thing in the registered rule, and runs on the same market, at the same quarters, with the same costs:

- *Every scored member*: the rule with a count of names above the universe's, so that it holds each scored member in equal shares.
- *The highest accruals*: the score negated, so that the ten members with the highest accruals are held.
- *Depreciation added back*: the score (cash from operations − net income − depreciation, depletion and amortisation) / total assets. This leaves mostly working-capital accruals and the other non-cash charges. A member that files no depreciation has no score.
- *Without Amazon and Meta*: the rule on a universe with the two tickers removed, so that the eleventh and twelfth names take their places. In the fourth quarter of 2009, Amazon was the only scored member, so this book held cash in that quarter while the rule held Amazon alone.
- *Random books*: 1,000 runs, each of which draws ten names at random each quarter from that quarter's scored members, with seed 0. In the first two quarters, each holds every scored member.

No run is recorded as a backtest, so none adds a trial to the family. The diagnostics are not trials either. A registered revision with depreciation added back would be a new trial.

**The tests.** The block bootstrap draws circular blocks of 20 trading days (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)), with 5,000 replicates and seed 0, and takes the same days for both runs in each replicate. It gives percentile intervals, not the studentized intervals that Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) recommend for a difference of Sharpe ratios, so its coverage may differ from the nominal 95%. The quarterly comparison takes each run's compound return over each quarter from April 2010, when the book first held ten names. It gives the mean gap of two runs and a paired t-statistic over 67 quarters.

**The figures.** Figure 1 moves: it adds the quarters one year at a time, because its argument is the order in which the rule took up its main names. The other figures are still.

## Which names did the rule hold?

The rule's book was concentrated in a few names that it held for years. Figure 1 shows the eight names that it held most. Amazon was in 57 of the 69 books, every quarter from the first to 2021, and again from 2023 to 2025. Meta was in 33: in short runs from 2014, and in every quarter from mid-2022. The energy firms ConocoPhillips and Occidental were in 35 and 27, Intel in 28 and Verizon in 24. Booking was in 23, and UPS in 22.

![Figure 1: which of eight names the rule held in each quarter](media/held.svg)

**Figure 1.** The eight names that the rule held most, with a filled square for each quarter in which the name was in the book of ten. The figure adds the quarters one year at a time, and then gives each name's count.

These names fall into two groups. Energy and telecom firms, such as ConocoPhillips, Occidental, Devon and Verizon, have large charges for depreciation and depletion, which the thesis expected. Amazon and Meta have large charges for depreciation and, by their own cash-flow statements, for pay in shares, so their cash from operations was far above their net income. This paper does not measure the split between the two charges, because the registry had no field for pay in shares. The Note of 17 December 2026 adds one (#2398). Both groups have low accruals by the score's definition. Only the second group had a large rise in price over the record. The universe also holds two share classes of Alphabet, and the rule held both in 10 of its 69 quarters, so in those quarters one company had a fifth of the book.

## Does the ranking beat other books of the same members?

The ranking by accruals did better than the other ways to hold the same scored members. Table 1 gives each run's results over the whole record. The rule's Sharpe ratio over bills is 0.99, against 0.80 for every scored member in equal shares and 0.69 for the ten highest accruals. The quarterly mean gap between the rule and every scored member is 1.70 points (t = 2.88), and the rule did better in 61% of the 67 quarters. The gap between the rule and the highest accruals is also 1.70 points a quarter (t = 2.00).

**Table 1.** Each run over the whole record, from 2 October 2009 to 8 December 2026, net of costs and before tax, and its Sharpe ratio from 1 April 2010, when the book first held ten names. The Sharpe ratio is over bills, with Lo's standard error. The diagnostics change one thing in the rule and are not trials.

| Run | Growth of 1 | A year | Volatility | Sharpe ratio | Maximum drawdown | Sharpe ratio from April 2010 |
| --- | --- | --- | --- | --- | --- | --- |
| The rule | 31.7 | 22.3% | 20.9% | 0.99 $\pm$ 0.24 | 32.3% | 0.95 |
| Depreciation added back | 27.1 | 21.2% | 20.3% | 0.97 | 30.9% | 0.92 |
| Without Amazon and Meta | 16.9 | 17.9% | 19.3% | 0.87 | 34.1% | 0.88 |
| Every scored member | 11.6 | 15.4% | 18.1% | 0.80 | 34.1% | 0.73 |
| The highest accruals | 10.7 | 14.8% | 21.0% | 0.69 | 39.0% | 0.61 |
| Buy-and-hold of the universe | 16.1 | 17.6% | 19.1% | 0.86 | 30.8% | 0.83 |
| 1/N of the universe | 9.3 | 13.9% | 17.6% | 0.74 | 38.1% | 0.71 |

Random books of the same size show that the rule's result is far in the tail. Figure 3 gives the Sharpe ratios of 1,000 books of ten names, drawn at random each quarter from the scored members. Their median is 0.72, and 90% of them lie from 0.58 to 0.88. Only one of the 1,000, 0.1%, reached the rule's 0.99. The book of every scored member, at 0.80, beat the median random book because it is more diversified. The book of the highest accruals, at 0.69, sits near the middle of the random books, so it does not show the reverse effect that Sloan's short side would predict. The rule also passes the test that its thesis set: its Sharpe ratio is above 1/N's 0.74, by 0.25 with an interval from 0.00 to 0.48 (Table 2).

## Does the result depend on Amazon and Meta?

Most of the rule's lead over the market depends on Amazon and Meta. Over the whole record, without the two names, the rule's Sharpe ratio is 0.87 and its growth is 1 to 17, against buy-and-hold's 0.86 and 1 to 16 (Table 1, Figure 2). But that comparison includes the fourth quarter of 2009, in which the rule held Amazon alone and gained 46.5%, while the book without it held cash. That one quarter is 0.38 of the rule's log gap of 0.63 over the book without the two names. From April 2010, the book without them has a Sharpe ratio of 0.88, against the rule's 0.95 and buy-and-hold's 0.83. So the two names carried about 0.07 of the rule's lead of 0.11 over buy-and-hold in that span, and the rest of the book carried 0.05. The book without them kept 86% of the rule's names, on average.

![Figure 2: the growth of 1 in the rule, its two diagnostics and buy-and-hold](media/growth.svg)

**Figure 2.** The growth of 1, net of costs and before tax, each week, on a log scale, for the rule, the score with depreciation added back, the rule without Amazon and Meta, and buy-and-hold of the universe. The book without Amazon and Meta held cash in the fourth quarter of 2009, when the rule held Amazon alone.

The ranking still has some value without the two names. Over the whole record, the book without them beats 94.6% of the random books, which can hold Amazon and Meta, although in 2009 it held cash while each random book held Amazon. From April 2010, its Sharpe ratio of 0.88 is above every scored member's 0.73. So the accrual ranking selects better than chance among the rest of the members. Its lead over the market's own buy-and-hold, which the verdict reads, is small. The rule's lead over buy-and-hold, 0.13 in the Sharpe ratio, has an interval from −0.15 to 0.38, and from April 2010 its lead of 0.11 has an interval from −0.16 to 0.38. The quarterly gap of 0.70 points has a t-statistic of only 1.02.

## Does depreciation explain the result?

Depreciation does not explain the result. With depreciation, depletion and amortisation added back to the score, the Sharpe ratio is 0.97, against the rule's 0.99 (Table 1). The gap has an interval from −0.18 to 0.22 (Table 2), and only 0.2% of the random books reach the diagnostic's ratio (Figure 3). The diagnostic shares only 66% of the rule's names, on average. It held fewer energy and telecom firms, and Amazon and Meta in 34 and 33 quarters. The quarterly gap between it and every scored member is 1.37 points (t = 2.48).

![Figure 3: the rule's Sharpe ratio among random books of ten from the same members](media/placebo.svg)

**Figure 3.** The Sharpe ratios over bills, net of costs, of 1,000 books of ten names drawn at random each quarter from the scored members. The vertical lines mark the rule and its diagnostics. In the fourth quarter of 2009 every book held Amazon alone, except the book without Amazon and Meta, which held cash.

So the test that the strategy's issue proposed does not separate Amazon and Meta from the accrual effect. Their low accruals likely come in part from pay in shares, which the score with depreciation added back still counts. Adding depreciation back moves the score towards the parts of accruals in which Sloan found the effect: in his Table 7, the changes in current assets and liabilities predicted returns, and depreciation did not. The registry had no field for pay in shares, so the test of that charge had to wait for one. The Note of 17 December 2026 gives that test (#2398).

**Table 2.** The rule's Sharpe ratio less each other run's, over bills, with a 95% interval from a circular block bootstrap of 20 days, 5,000 replicates and seed 0, and the share of replicates at or below zero. The log gap is the log of the rule's final wealth over the other run's. The last two columns start on 1 April 2010.

| Against | Gap in the Sharpe ratio | 95% interval | At or below zero | Log gap | Gap from April 2010 | 95% interval from April 2010 |
| --- | --- | --- | --- | --- | --- | --- |
| Every scored member | 0.20 | −0.01 to 0.40 | 3.2% | 1.00 | 0.22 | −0.02 to 0.43 |
| The highest accruals | 0.30 | 0.01 to 0.61 | 2.1% | 1.09 | 0.33 | 0.01 to 0.65 |
| Depreciation added back | 0.02 | −0.18 to 0.22 | 43.4% | 0.16 | 0.02 | −0.19 to 0.24 |
| Without Amazon and Meta | 0.12 | −0.01 to 0.27 | 4.1% | 0.63 | 0.07 | −0.04 to 0.17 |
| Buy-and-hold of the universe | 0.13 | −0.15 to 0.38 | 18.5% | 0.67 | 0.11 | −0.16 to 0.38 |
| 1/N of the universe | 0.25 | 0.00 to 0.48 | 2.3% | 1.22 | 0.24 | −0.01 to 0.46 |

## Did the result hold in both halves of the record?

The rule did better than every scored member in both halves, but it beat buy-and-hold only in the second. Table 3 gives each run's Sharpe ratio before and after the start of 2018. From 2009 to 2017, the rule's ratio was 1.07, against buy-and-hold's 1.14 and every scored member's 1.01. Without Amazon and Meta, it was 0.89, below every scored member. From 2018 to 2026, the rule's ratio was 0.93, against 0.71 for buy-and-hold and 0.60 for every scored member. Without the two names it was 0.87, still above both.

**Table 3.** Each run's Sharpe ratio over bills and its return a year, in each half of the record. The standard error of each Sharpe ratio is about 0.35.

| Run | 2009–2017 Sharpe | 2009–2017 a year | 2018–2026 Sharpe | 2018–2026 a year |
| --- | --- | --- | --- | --- |
| The rule | 1.07 | 22.0% | 0.93 | 22.6% |
| Depreciation added back | 1.30 | 26.2% | 0.71 | 16.8% |
| Without Amazon and Meta | 0.89 | 14.8% | 0.87 | 20.9% |
| Every scored member | 1.01 | 18.4% | 0.60 | 12.7% |
| The highest accruals | 0.99 | 19.3% | 0.45 | 10.8% |
| Buy-and-hold of the universe | 1.14 | 17.8% | 0.71 | 17.4% |
| 1/N of the universe | 0.97 | 15.1% | 0.58 | 12.8% |

The halves tell two stories that differ. In the first half, the ranking helped only through Amazon and Meta, mostly Amazon, and the book without them lagged, in part because it held cash in its first quarter. The drawdown of the book without Amazon and Meta reached its trough in January 2016, after the fall in oil prices, which suggests that its energy names cost it most. In the second half, the ranking helped with or without the two names, and the highest accruals did worst of all. The diagnostic with depreciation added back did best in the first half and no better than buy-and-hold in the second. With standard errors of 0.35 in each half, no gap in Table 3 is precise.

## What do costs, drawdowns and factors show?

Costs are a small part of the result. The rule trades once a quarter, and its turnover is 0.83% of the book a day. It pays about 0.17% of its capital a year in commissions and spreads, which take 0.8% of its Sharpe ratio before costs. The spreads before 2013 are estimates from daily highs and lows, and later spreads are one year's quotes, so the costs are uncertain but small at any plausible size.

The rule's drawdowns are those of a book of large stocks. Its largest fall, 32.3%, came in the crash of March 2020, as did those of every scored member and the score with depreciation added back. The harness's own record notes that the test covers that crash, but not the financial crisis of 2008. The harness also warns that the lower tail exponent of the rule's returns is 2.80 $\pm$ 0.19. So the Sharpe ratio's errors, which assume a finite kurtosis, may be too small.

The factors explain about two thirds of the rule's daily variance. We take the fits from the record, on the 4,296 days on which the Fama–French factors are published. On the five factors with momentum, the rule's loading on the market is 0.97 ($\pm$ 0.01), on size −0.12 ($\pm$ 0.02) and on momentum −0.17 ($\pm$ 0.02). Its loadings on profitability, 0.01 ($\pm$ 0.04), and on investment, 0.05 ($\pm$ 0.06), are near zero. Its alpha after the factors is 8.5% a year ($\pm$ 3.0%). The negative loading on momentum means that the book often held stocks that had fallen. The profitability factor ranks firms by operating profitability and holds no measure of accruals, so the near-zero loading does not contradict Asness et al. (2019), whose profitability includes low accruals among six inputs. The alpha is large, but a large part of it may be the return of two stocks, Amazon and Meta, which a factor model does not span.

## What could make it fail?

Four things could make the rule fail. First, capacity is not likely to be a limit for a private book, because the rule trades the largest US stocks four times a year. Second, the result may be a coincidence of a few stocks. Most of its lead over the market rests on two firms whose large non-cash charges came with a large rise in price, and the next decade's stocks with low accruals may not rise as they did. Third, a change in the rules of accounting could change the score. The treatment of stock-based pay, leases or capitalised software in the cash-flow statement moves cash from operations without a change in the business. Fourth, crowding: accruals are an input of widely used quality scores, so the effect among the largest stocks may already be priced. McLean and Pontiff (2016) find that decay after publication is largest where trading is cheapest.

The thesis set its own refutation before the run: a Sharpe ratio at or below 1/N's, or the verdict "rejected". The rule passed that test in this record. This paper adds a harder test, which the thesis did not set: a Sharpe ratio no better than that of every scored member, in the quarters after this record. The comparison should be the same as here, with the book of every scored member run beside the rule each quarter. A rule that beats random books in sample and then lags every scored member would show that its past lead came from a few names. A clear lead of the book without Amazon and Meta over buy-and-hold would support the accrual effect. That lead is small in this record, which is the main reason to doubt that the rule beats the market.

## What must a paper trade show?

A paper trade can check that the rule runs as specified, but it can test only some of its leads in a useful time. The [paper-trading-length paper](../paper-trading-length/README.md) gives the length that a test needs. A one-sided test at 5% with 80% power needs about $(z_{0.95} + z_{0.80})^2 / S^2$ years, where $S$ is the true yearly Sharpe ratio of the series under test. At the rule's 0.99 over bills, that is 6.3 years, but a book of large stocks would beat bills with no signal. A lead over another run is a test of the daily difference, so its $S$ is the information ratio: the mean daily difference over its standard deviation, times $\sqrt{252}$. The rule's information ratio over every scored member is 0.70, which needs about 12.6 years. Over 1/N it is 0.64, which needs about 15 years. Over buy-and-hold it is 0.31, which needs about 66 years, and 120 years at the ratio of 0.23 from April 2010. Over the book without Amazon and Meta it is 0.45, which needs about 30 years. McLean and Pontiff (2016) add that a published signal may show little decay in its first year after a sample, so a short paper trade would also say little about decay.

The paper trade should therefore check what can be checked. First, the rule's book must match the backtest's on the same data, each quarter, with each filed value as known at the quarter's first day. Second, it should run the book of every scored member and the book without Amazon and Meta beside the rule, so that each quarter adds one pair to the comparisons in this paper. Third, it should report the score's three inputs for each name held, so that a reader can see whether the book still rests on non-cash pay. The rule should not go live on the strength of the accrual effect until its book without its largest names beats the market.

## Discussion

The verdict "paper trade" holds by the harness's rules, the rule passes the test that its thesis set, and the ranking by accruals did carry information in this universe. Among the same scored members, the rule beat 999 of 1,000 random books, the book of every member, and the book of the highest accruals. In the second half of the record the ranking helped with or without Amazon and Meta. This agrees in sign with Sloan (1996), whose long side earned 4.9% a year over size-matched firms. It is also consistent with the replication of accruals by Jensen et al. (2023).

The rule's lead over the market is a different matter. The verdict reads buy-and-hold, and the rule's lead over it is 0.13 in the Sharpe ratio, with an interval that includes zero. From April 2010, without Amazon and Meta, the lead falls from 0.11 to about 0.05. Two firms that the score favoured for their non-cash charges also had large rises in price. The score likely did not choose them for the reason that Sloan's mechanism gives. In his words, investors "will tend to overprice (underprice) stocks in which the accrual component is relatively high (low)", because "the lower persistence of earnings performance attributable to the accrual component of earnings is not fully anticipated" (Sloan, 1996, p. 292). His Table 7 locates that effect in working-capital accruals, not in depreciation. Amazon and Meta were held for low accruals that came in large part from non-cash charges, which his tests do not tie to returns.

Other explanations fit some of the facts. The rule's negative loading on momentum suggests that it often bought stocks after a fall, although its loading on value is near zero. Low accruals in this universe may also mark firms that invest heavily, whose depreciation is high. Such firms often grow their assets fast, which is the opposite of the tilt of `asset-growth-sp100`, which holds low growth of assets in the same universe. Finally, the survivorship of the universe may flatter all the runs. The harness found that at least 9 of the index's members in October 2009 had no prices in its data.

The book with depreciation added back is closer to working-capital accruals, the part in which Sloan found the effect, and it held its result. But its first half did much better and its second half worse than the rule, and the gap between the two has an interval of about 0.2 on each side. So this paper cannot say which form of the score is better. A registered revision would need its own trial and its own record.

## Limitations

- **Survivors.** The universe leaves out members that were delisted or whose symbol now names another company. At least 9 members in October 2009 had no prices. Survivors flatter every run, and may flatter a ranked book more than an equal one.
- **A different measure.** The score is total accruals from the cash-flow statement, from net income, scaled by the latest total assets. Sloan's is working-capital accruals less depreciation, from the balance sheet, from operating income, scaled by average total assets. The registry has no field for the changes in working capital. It had none for pay in shares until #2398 (see the Note of 17 December 2026).
- **A first quarter of one stock.** In the fourth quarter of 2009 the rule held Amazon alone, because no other member had filed all three values. That quarter is a large part of its gaps over the whole record, so the paper also reports them from April 2010.
- **A short history.** XBRL filing began in 2009, so the record has 69 quarters, and none before the source or in the crisis of 2008.
- **Few names carry the result.** Two firms carry most of the rule's lead over the market, and one share-class pair doubled one company's weight in 10 quarters.
- **One trial, and others not counted.** The DSR counts one trial. It does not count the other signals that the registry has tried on the same universe.
- **The cost model.** The spreads before 2013 are estimates from daily highs and lows, and later spreads are one year's quotes.
- **Serial correlation and fat tails.** The Sharpe ratios scale daily ratios by $\sqrt{252}$, which assumes independent returns. The tail exponent of 2.80 suggests that errors based on kurtosis may be too small.

## Conclusion

The rule's ranking by accruals selected better than chance among the scored members of the S&P 100. Its Sharpe ratio of 0.99 beat 999 of 1,000 random books of ten, every scored member's 0.80 and the highest accruals' 0.69, and it passed its thesis's test against 1/N. Most of its lead over buy-and-hold, which earned it the verdict "paper trade", rests on Amazon and Meta. From April 2010, the rule's Sharpe ratio is 0.95, the book without the two names 0.88, and the market 0.83. Depreciation does not explain the result, because a score with it added back keeps a ratio of 0.97 and still holds the two firms. A paper trade of about 13 years could test the lead over every scored member, but the lead over the market would need decades.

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
uv run python scripts/accruals_study.py --out papers/accruals-sp100/results-2026-12-17.jsonl  # the note of 17 December 2026
uv run python scripts/paper_figures.py             # the figures
```

The study stops if the rule's net run differs from the recorded backtest by more than $10^{-6}$ on any day, or if the rule's books, replayed, differ from the rule. It also stops if a diagnostic decides at other times or runs on other days. The bootstrap uses 5,000 replicates with seed 0, and the random books 1,000 draws with seed 0. No run is recorded, so none adds a trial.

### Sloan's text

The passages of Sloan (1996) cited here come from a scanned copy of the journal article, read with its text layer. Its account of the mispricing is on page 292, its measure of accruals and its sample on page 293, and the scaling and the start of the returns on page 294. The coefficients of persistence are on page 298, and the returns of the hedge portfolio and of its two sides on page 306. The count of positive years is on page 308, and the regressions on the parts of accruals (Table 7, panel B) on page 310. The repository's review page for the paper waits on #2390.

### The models used

Claude Opus 5.5 ran the study, wrote this paper and drew its figures, from the strategy that an earlier session of the same model proposed and tested. A separate session of the same model reviewed the citations.
