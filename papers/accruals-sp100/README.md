# Low Accruals in the S&P 100: The Ranking Beat Random Books, but Amazon and Meta Carried Its Lead Over the Market

Sloan (1996) found that firms whose earnings come more from cash than from accruals earn more in later years. We test a quarterly rule that holds, in equal shares, the ten S&P 100 members with the highest cash from operations less net income, over total assets, as filed by then. From October 2009 to December 2026, net of costs, the rule grew 1 to 32, with a Sharpe ratio over bills of 0.99 and a maximum drawdown of 32%. Buy-and-hold of its universe grew 1 to 16, with a Sharpe ratio of 0.86. The repository's harness gives the rule the verdict "paper trade". Of 1,000 books of ten names drawn at random each quarter from the same scored members, only one reached the rule's Sharpe ratio. The ten members with the highest accruals reached 0.69. So the ranking carries information in this universe. But Amazon was in the book in 57 of 69 quarters and Meta in 33. Without those two names, the rule's Sharpe ratio falls to 0.87, the same as buy-and-hold's. Adding depreciation back to the score, which the issue proposed as a test of non-cash charges, leaves the Sharpe ratio at 0.97. The rule's lead over buy-and-hold has a 95% bootstrap interval from −0.15 to 0.38, and a paper trade cannot test it in a useful time.

**Status:** Preprint. Work left: #2390 (a review page for Sloan, 1996).

## Introduction

Earnings are the sum of cash from operations and accruals. Accruals are estimates, such as a rise in receivables or a charge for depreciation, and they reverse in later years. Sloan (1996) showed that the accrual part of earnings persists less than the cash part. He also showed that stock prices act as if investors do not see the difference, so that firms with low accruals earn more in the following year. The accrual anomaly is one of the best known in accounting research. It is also old, and the stocks that analysts follow most closely are those where a public anomaly should be weakest.

The rule tested here is [`accruals-sp100`](https://open-familyoffice.com/strategies/accruals-sp100.html), from this repository's registry. Each quarter it scores each member of the S&P 100 by its latest annual cash from operations less its latest annual net income, over its latest total assets, each from the company's XBRL filings as filed by then. It holds the ten highest scores in equal shares. Its recorded backtest gives it the verdict "paper trade", which lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper. This paper is that record, and it bears on [question 13](../../docs/research-questions.md) of the project: what have the strategies with the verdict "paper trade" found?

The strategy's own write-up names the main doubt. Its lead over buy-and-hold is less than one standard error, and two large technology firms, Amazon and Meta, were in its book often. Their charges for depreciation and for stock-based pay are large and are not cash, so their cash from operations is far above their net income. A score that favours them may have ridden their rise since 2010, not the accrual effect. This paper asks three questions. Does the ranking by accruals beat other books of the same size from the same members? Does the result survive without Amazon and Meta? And does it survive a score that adds depreciation back?

The contributions are these:

- A replication of the recorded backtest from the harness's own market, policy and simulation, which matches the record on each of 4,322 days.
- A comparison of the rule with every scored member in equal shares, with the ten highest accruals, and with 1,000 random books of ten from the same members.
- Two diagnostics that each change one thing in the rule: a score with depreciation added back, and a universe without Amazon and Meta.
- The rule's results in each half of the record, its costs and factor loadings, and the length of paper trade that its edge would need.

## Related work

Sloan (1996) measured accruals from the balance sheet: the change in non-cash current assets, less the change in current liabilities other than short-term debt and taxes payable, less depreciation. He scaled each part by average total assets. On 40,679 firm-years of NYSE and AMEX firms from 1962 to 1991, the coefficient of next year's earnings on the accrual part was 0.765, against 0.855 on the cash part. A hedge portfolio long the lowest-accrual decile and short the highest earned 10.4% in the first year after formation, size-adjusted (t = 4.71), and was positive in 28 of the 30 years. The long side alone earned 4.9% (t = 2.65). Sloan formed the portfolios four months after the fiscal year-end, and excluded banks and insurers, for which Compustat had no data to compute accruals. Our test differs in four ways. It reads the cash-flow statement, not the balance sheet, so its accruals include stock-based pay, deferred taxes and impairments. It scales by the latest total assets, not their average. It holds only the long side. And it trades among the hundred largest US stocks, banks included, from 2009, eighteen years after Sloan's sample ends.

Later work places accruals among the inputs of broader scores. Piotroski (2000, [review](../../docs/literature/piotroski-f-score.md)) uses one accrual test, cash from operations above net income, as one of nine signals of a value stock's strength, and he notes that the signal was a known anomaly before his paper. Asness et al. (2019, [review](../../docs/literature/quality-minus-junk.md)) count low accruals as one input of profitability in their measure of quality. Jensen et al. (2023, [review](../../docs/literature/jkp-replication-crisis.md)) group accruals as one of 13 themes of factors, and they find that most factors in the US replicate out of sample. Lou et al. (2019, [review](../../docs/literature/overnight-intraday-tug-of-war.md)) find that accruals earn their premium intraday, not overnight. In this repository, `piotroski-f-score-sp100` holds the same universe by the F-score and was rejected, and `asset-growth-sp100` holds it by low growth of assets and has the verdict "candidate". This paper adds a test of the accrual signal alone in a universe of large stocks, with controls for the names that carry it.

## Method

**Terms.** A day's *excess return* is the book's return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times $\sqrt{252}$, because US stocks trade on about 252 days a year. Its standard error is the one that Lo (2002) gives for independent, normal returns, and the scaling by $\sqrt{252}$ also assumes independent returns. The *maximum drawdown* is the largest fall of wealth from a past peak. *Turnover* is the mean of the summed absolute changes in the weights, each day. A member's *score* is its latest annual cash from operations less its latest annual net income, over its latest total assets. A high score is low accruals. A member is *scored* in a quarter when all three values were filed by then.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess over the benchmark after costs and tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and fails the run if it does not catch it. *Data snooping* is the choice of a rule after tests of many rules on the same data, and the DSR allows for it by counting the trials of the strategy's family. *Survivorship bias* is the error that comes from a universe that leaves out the firms that failed. *In-sample* data is data that the rule's source could have seen, and *out-of-sample* data came later.

**The market and the data.** The rule trades US stocks on their primary exchanges, from daily closes. The prices come from Yahoo Finance, and the prices of 17 departed members from Alpha Vantage. The fundamentals come from the SEC's XBRL filings (`sec-xbrl`). Each value is public from the day after its filing, and a later filing that restates it is a new vintage, so the rule reads only what was filed by then. The universe is 140 tickers: the members of the S&P 100 that the registry holds, with past members that it could price. A ticker can be held only while it is a member of the index as known then, from the registry's `index-history` dataset. The sample runs from 2 October 2009 to 8 December 2026: 4,322 days and 69 quarters, the last of them in progress.

**The rule.** At the first daily bar of each calendar quarter, the rule scores each member, and holds the ten highest scores in equal shares. The weights then drift until the next quarter. A member that lacks any of the three values has no score. XBRL filing began in about 2009, so on 2 October 2009 only one member, Amazon, was scored, and on 4 January 2010 only six. From April 2010 the book held ten names. The registry's XBRL fields include no change in receivables, inventory or payables, so the score is total accruals from the cash-flow statement, not Sloan's measure from the balance sheet. Like Sloan's, it counts depreciation as an accrual. Unlike his, it also counts stock-based pay, deferred taxes, impairments and gains on sales.

**The family and its trials.** The rule is the first trial of its family, so the DSR counts one trial. No other parameter set was tried, and the count of ten names came from the thesis before the test. The registry holds other strategies on the same universe, such as `piotroski-f-score-sp100` and `asset-growth-sp100`. Their trials are not counted in this family, although a researcher who tries many signals on one universe snoops in the sense above.

**Costs and tax.** Each fill pays the cost model's commission for Interactive Brokers' US stocks, and half of the stock's spread. From 2013, the spread is a quote from the SEC's file of spreads for that year, about 2.5 basis points for these stocks. Before 2013 the harness estimates it from daily highs and lows. The returns in this paper are net of costs and before tax. The harness applies the United Kingdom's tax regime in its check of the excess over the benchmark, with open positions not sold at the end.

**The benchmarks.** The verdict's benchmark is the harness's buy-and-hold of the 140 tickers. It shares its capital at the start among the tickers that are listed then, and never adds one that lists later. It also holds members that left the index. The harness also reports 1/N, which resets equal weights in each listed ticker each day (DeMiguel et al., 2009). Neither benchmark follows the index's membership, so neither is the rule's own universe.

**The split at the source's date.** Sloan's paper was published in July 1996, and the XBRL filings start in 2009. So the whole record is after the source, and the harness's check of the out-of-sample period has no period before the split. We split the record by hand at the start of 2018, into 2,076 days before and 2,246 after, to see whether the result rests on the early years.

**The replication and the runs.** The script `scripts/accruals_study.py` builds the harness's market from the shared local store, with the recorded run's time. It runs the harness's own policy and simulation. Its net daily returns equal the recorded backtest's on each of 4,322 days, to within $10^{-6}$. It keeps the rule's book at each quarter's first day. Each diagnostic changes one thing in the registered rule, and runs on the same market, at the same quarters, with the same costs:

- *Every scored member*: the rule with a count of names above the universe's, so that it holds each scored member in equal shares.
- *The highest accruals*: the score negated, so that the ten members with the highest accruals are held.
- *Depreciation added back*: the score (cash from operations − net income − depreciation, depletion and amortisation) / total assets. This leaves mostly working-capital accruals and the other non-cash charges. A member that files no depreciation has no score.
- *Without Amazon and Meta*: the rule on a universe with the two tickers removed, so that the eleventh and twelfth names take their places.
- *Random books*: 1,000 runs, each of which draws ten names at random each quarter from that quarter's scored members, with seed 0. In the first two quarters, each holds every scored member.

No run is recorded as a backtest, so none adds a trial to the family. The diagnostics are not trials either. A registered revision with depreciation added back would be a new trial.

**The tests.** The block bootstrap draws circular blocks of 20 trading days, with 5,000 replicates and seed 0, and takes the same days for both runs in each replicate. It gives percentile intervals, not the studentized intervals that Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) recommend for a difference of Sharpe ratios, so its intervals may be too narrow. The quarterly comparison takes each run's compound return over each quarter from April 2010, when the book first held ten names. It gives the mean gap of two runs and a paired t-statistic over 67 quarters.

**The figures.** Figure 1 moves: it adds the quarters one year at a time, because its argument is the order in which the rule took up its main names. The other figures are still.

## Which names did the rule hold?

The rule's book was concentrated in a few names that it held for years. Figure 1 shows the eight names that it held most. Amazon was in 57 of the 69 books, every quarter from the first to 2021, and again from 2023 to 2025. Meta was in 33: in short runs from 2014, and in every quarter from mid-2022. The energy firms ConocoPhillips and Occidental were in 35 and 27, Intel in 28 and Verizon in 24. Booking was in 23, and UPS in 22.

![Figure 1: which of eight names the rule held in each quarter](media/held.svg)

**Figure 1.** The eight names that the rule held most, with a filled square for each quarter in which the name was in the book of ten. The figure adds the quarters one year at a time, and then gives each name's count.

These names fall into two groups. Energy and telecom firms, such as ConocoPhillips, Occidental, Devon and Verizon, have large charges for depreciation and depletion, which the thesis expected. Amazon and Meta have large charges for depreciation and for stock-based pay, so their cash from operations was far above their net income. Both groups have low accruals by the score's definition. Only the second group had a large rise in price over the record. The universe also holds two share classes of Alphabet, and the rule held both in 10 of its 69 quarters, so in those quarters one company had a fifth of the book.

## Does the ranking beat other books of the same members?

The ranking by accruals did better than the other ways to hold the same scored members. Table 1 gives each run's results over the whole record. The rule's Sharpe ratio over bills is 0.99, against 0.80 for every scored member in equal shares and 0.69 for the ten highest accruals. The quarterly mean gap between the rule and every scored member is 1.70 points (t = 2.88), and the rule did better in 61% of the 67 quarters. The gap between the rule and the highest accruals is also 1.70 points a quarter (t = 2.00).

**Table 1.** Each run over the whole record, from 2 October 2009 to 8 December 2026, net of costs and before tax. The Sharpe ratio is over bills, with Lo's standard error. The diagnostics change one thing in the rule and are not trials.

| Run | Growth of 1 | A year | Volatility | Sharpe ratio | Maximum drawdown |
| --- | --- | --- | --- | --- | --- |
| The rule | 31.7 | 22.3% | 20.9% | 0.99 $\pm$ 0.24 | 32.3% |
| Depreciation added back | 27.1 | 21.2% | 20.3% | 0.97 | 30.9% |
| Without Amazon and Meta | 16.9 | 17.9% | 19.3% | 0.87 | 34.1% |
| Every scored member | 11.6 | 15.4% | 18.1% | 0.80 | 34.1% |
| The highest accruals | 10.7 | 14.8% | 21.0% | 0.69 | 39.0% |
| Buy-and-hold of the universe | 16.1 | 17.6% | 19.1% | 0.86 | 30.8% |
| 1/N of the universe | 9.3 | 13.9% | 17.6% | 0.74 | 38.1% |

Random books of the same size show that the rule's result is far in the tail. Figure 3 gives the Sharpe ratios of 1,000 books of ten names, drawn at random each quarter from the scored members. Their median is 0.72, and 90% of them lie from 0.58 to 0.88. Only one of the 1,000, 0.1%, reached the rule's 0.99. The book of every scored member, at 0.80, beat the median random book because it is more diversified. The book of the highest accruals, at 0.69, sits near the middle of the random books, so it does not show the reverse effect that Sloan's short side would predict.

## Does the result depend on Amazon and Meta?

The rule's lead over the market depends on Amazon and Meta. Without the two names, the rule's Sharpe ratio is 0.87 and its growth is 1 to 17, against buy-and-hold's 0.86 and 1 to 16 (Table 1, Figure 2). The book without them kept 86% of the rule's names, on average, so the rest of the book was much the same. The two names thus added 0.12 to the Sharpe ratio, with a 95% bootstrap interval from −0.01 to 0.27 (Table 2).

![Figure 2: the growth of 1 in the rule, its two diagnostics and buy-and-hold](media/growth.svg)

**Figure 2.** The growth of 1, net of costs and before tax, each week, on a log scale, for the rule, the score with depreciation added back, the rule without Amazon and Meta, and buy-and-hold of the universe.

The ranking still has some value without the two names. The book without them beats 94.6% of the random books, which can hold Amazon and Meta, and its Sharpe ratio is above that of every scored member. So the accrual ranking selects better than chance among the rest of the members. But it does not beat the market's own buy-and-hold, which the verdict reads. The rule's lead over buy-and-hold, 0.13 in the Sharpe ratio, has an interval from −0.15 to 0.38, and the quarterly gap of 0.70 points has a t-statistic of only 1.02.

## Does depreciation explain the result?

Depreciation does not explain the result. With depreciation, depletion and amortisation added back to the score, the Sharpe ratio is 0.97, against the rule's 0.99 (Table 1). The gap has an interval from −0.18 to 0.22 (Table 2), and only 0.2% of the random books reach the diagnostic's ratio (Figure 3). The diagnostic shares only 66% of the rule's names, on average. It held fewer energy and telecom firms, and Amazon and Meta in 34 and 33 quarters. The quarterly gap between it and every scored member is 1.37 points (t = 2.48).

![Figure 3: the rule's Sharpe ratio among random books of ten from the same members](media/placebo.svg)

**Figure 3.** The Sharpe ratios over bills, net of costs, of 1,000 books of ten names drawn at random each quarter from the scored members. The vertical lines mark the rule and its diagnostics.

So the issue's proposed test does not separate Amazon and Meta from the accrual effect. Their low accruals come from stock-based pay as much as from depreciation. Adding depreciation back moves the score away from Sloan's measure, which counts depreciation as an accrual, and towards working-capital accruals and other non-cash items. The registry has no field for stock-based pay, so the test of that charge has to wait for one.

**Table 2.** The rule's Sharpe ratio less each other run's, over bills, with a 95% interval from a circular block bootstrap of 20 days, 5,000 replicates and seed 0, and the share of replicates at or below zero. The log gap is the log of the rule's final wealth over the other run's.

| Against | Gap in the Sharpe ratio | 95% interval | At or below zero | Log gap |
| --- | --- | --- | --- | --- |
| Every scored member | 0.20 | −0.01 to 0.40 | 3.2% | 1.00 |
| The highest accruals | 0.30 | 0.01 to 0.61 | 2.1% | 1.09 |
| Depreciation added back | 0.02 | −0.18 to 0.22 | 43.4% | 0.16 |
| Without Amazon and Meta | 0.12 | −0.01 to 0.27 | 4.1% | 0.63 |
| Buy-and-hold of the universe | 0.13 | −0.15 to 0.38 | 18.5% | 0.67 |
| 1/N of the universe | 0.25 | 0.00 to 0.48 | 2.3% | 1.22 |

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

The halves tell two stories that differ. In the first half, the ranking helped only through Amazon, and the book without it lagged. The drawdown of the book without Amazon and Meta reached its trough in January 2016, after the fall in oil prices, which suggests that its energy names cost it most. In the second half, the ranking helped with or without the two names, and the highest accruals did worst of all. The diagnostic with depreciation added back did best in the first half and no better than buy-and-hold in the second. With standard errors of 0.35 in each half, no gap in Table 3 is precise.

## What do costs, drawdowns and factors show?

Costs are a small part of the result. The rule trades once a quarter, and its turnover is 0.83% of the book a day. It pays about 0.17% of its capital a year in commissions and spreads, which take 0.8% of its Sharpe ratio before costs. The spreads before 2013 are estimates from daily highs and lows, and later spreads are one year's quotes, so the costs are uncertain but small at any plausible size.

The rule's drawdowns are those of a book of large stocks. Its largest fall, 32.3%, came in the crash of March 2020, as did those of every scored member and the score with depreciation added back. The harness's own record notes that the test covers that crash, but not the financial crisis of 2008. The harness also warns that the lower tail exponent of the rule's returns is 2.80 $\pm$ 0.19. So the Sharpe ratio's errors, which assume a finite kurtosis, may be too small.

The factors explain about two thirds of the rule's daily variance. We take the fits from the record, on the 4,296 days on which the Fama–French factors are published. On the five factors with momentum, the rule's loading on the market is 0.97 ($\pm$ 0.01), on size −0.12 ($\pm$ 0.02) and on momentum −0.17 ($\pm$ 0.02). Its loadings on profitability, 0.01 ($\pm$ 0.04), and on investment, 0.05 ($\pm$ 0.06), are near zero. Its alpha after the factors is 8.5% a year ($\pm$ 3.0%). The negative loading on momentum means that the book often held stocks that had fallen. The near-zero loading on profitability is notable, because Asness et al. (2019) count low accruals as a part of profitability. The alpha is large, but a large part of it may be the return of two stocks, Amazon and Meta, which a factor model does not span.

## What could make it fail?

Four things could make the rule fail. First, capacity is not likely to be a limit for a private book, because the rule trades the largest US stocks four times a year. Second, the result may be a coincidence of a few stocks. Its lead over the market rests on two firms whose large non-cash charges came with a large rise in price, and the next decade's stocks with low accruals may not rise as they did. Third, a change in the rules of accounting could change the score. The treatment of stock-based pay, leases or capitalised software in the cash-flow statement moves cash from operations without a change in the business. Fourth, crowding: accruals are an input of widely used quality scores, so the effect among the largest stocks may already be priced.

The result that would refute the rule is a Sharpe ratio no better than that of every scored member, in the quarters after this record. The comparison should be the same as here, with the book of every scored member run beside the rule each quarter. A rule that beats random books in sample and then lags every scored member would show that its past lead came from a few names. A lead of the book without Amazon and Meta over buy-and-hold would support the accrual effect; its absence in this record is the main reason to doubt it.

## What must a paper trade show?

A paper trade can check that the rule runs as specified, but it cannot test its edge in a useful time. The paper-trading-length paper gives the length that a Sharpe ratio needs. A one-sided test at 5% with 80% power needs about $(z_{0.95} + z_{0.80})^2 / S^2$ years, where $S$ is the true yearly Sharpe ratio over bills. At the rule's 0.99, that is 6.3 years. That length tests whether the rule earns more than bills, which a book of large stocks would do with no signal. The rule's lead over every scored member, 0.20, would need about 160 years at the same power, and its lead over buy-and-hold, 0.13, about 370.

The paper trade should therefore check what can be checked. First, the rule's book must match the backtest's on the same data, each quarter, with each filed value as known at the quarter's first day. Second, it should run the book of every scored member and the book without Amazon and Meta beside the rule, so that each quarter adds one pair to the comparisons in this paper. Third, it should report the score's three inputs for each name held, so that a reader can see whether the book still rests on non-cash pay. The rule should not go live on the strength of the accrual effect until its book without its largest names beats the market.

## Discussion

The verdict "paper trade" holds by the harness's rules, and the ranking by accruals did carry information in this universe. Among the same scored members, the rule beat 999 of 1,000 random books, the book of every member, and the book of the highest accruals. In the second half of the record the ranking helped with or without Amazon and Meta. This agrees in sign with Sloan (1996), whose long side earned 4.9% a year over size-matched firms. It is also consistent with the replication of accruals by Jensen et al. (2023).

The rule's lead over the market is a different matter. The verdict reads buy-and-hold, and the rule's lead over it is 0.13 in the Sharpe ratio, with an interval that includes zero. Without Amazon and Meta, the lead is gone. Two firms that the score favoured for their non-cash charges also rose more than almost any other large stock. The score did not choose them for a reason that Sloan's mechanism predicts. His mechanism is that accruals reverse, so that high accruals are bad news; Amazon and Meta were held for low accruals that came from pay in shares and from investment, not from a reversal of past accruals.

Other explanations fit some of the facts. The rule's negative loading on momentum and its many energy names in its first half suggest a value tilt, which did poorly from 2010 to 2020. Low accruals in this universe may also mark firms that invest heavily, whose depreciation is high; that is the opposite of the asset-growth effect, which `asset-growth-sp100` tests. Finally, the survivorship of the universe may flatter all the runs. The harness found that at least 9 of the index's members in October 2009 had no prices in its data.

The book with depreciation added back is closer to working-capital accruals, and it held its result. But its first half did much better and its second half worse than the rule, and the gap between the two has an interval of about 0.2 on each side. So this paper cannot say which form of the score is better. A registered revision would need its own trial and its own record.

## Limitations

- **Survivors.** The universe leaves out members that were delisted or whose symbol now names another company. At least 9 members in October 2009 had no prices. Survivors flatter every run, and may flatter a ranked book more than an equal one.
- **A different measure.** The score is total accruals from the cash-flow statement, scaled by the latest total assets. Sloan's is working-capital accruals less depreciation, from the balance sheet, scaled by average total assets. The registry has no field for stock-based pay or for the changes in working capital.
- **A short history.** XBRL filing began in 2009, so the record has 69 quarters, and none before the source or in the crisis of 2008.
- **Few names carry the result.** Two firms carry the rule's lead over the market, and one share-class pair doubled one company's weight in 10 quarters.
- **One trial, and others not counted.** The DSR counts one trial. It does not count the other signals that the registry has tried on the same universe.
- **The cost model.** The spreads before 2013 are estimates from daily highs and lows, and later spreads are one year's quotes.
- **Serial correlation and fat tails.** The Sharpe ratios scale daily ratios by $\sqrt{252}$, which assumes independent returns. The tail exponent of 2.80 suggests that errors based on kurtosis may be too small.

## Conclusion

The rule's ranking by accruals selected better than chance among the scored members of the S&P 100: its Sharpe ratio of 0.99 beat 999 of 1,000 random books of ten, every scored member's 0.80 and the highest accruals' 0.69. Its lead over buy-and-hold, which earned it the verdict "paper trade", rests on Amazon and Meta. Without them, the rule's Sharpe ratio is 0.87, the same as the market's 0.86. Depreciation does not explain the result, because a score with it added back keeps a ratio of 0.97 and still holds the two firms. A paper trade can check the rule's book each quarter and add quarters to the comparison with every scored member, but it cannot test the edge within a few years.

## References

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2019). *Quality minus junk*. Review of Accounting Studies, 24(1), 34–112. [doi.org/10.1007/s11142-018-9470-2](https://doi.org/10.1007/s11142-018-9470-2).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Jensen, T. I., Kelly, B. T., & Pedersen, L. H. (2023). *Is there a replication crisis in finance?* Journal of Finance, 78(5), 2465–2518. [doi.org/10.1111/jofi.13249](https://doi.org/10.1111/jofi.13249).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lou, D., Polk, C., & Skouras, S. (2019). *A tug of war: Overnight versus intraday expected returns*. Journal of Financial Economics, 134(1), 192–213. [doi.org/10.1016/j.jfineco.2019.03.011](https://doi.org/10.1016/j.jfineco.2019.03.011).
- Piotroski, J. D. (2000). *Value investing: The use of historical financial statement information to separate winners from losers*. Journal of Accounting Research, 38, 1–41. [doi.org/10.2307/2672906](https://doi.org/10.2307/2672906).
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

The study stops if the rule's net run differs from the recorded backtest by more than $10^{-6}$ on any day, if the rule's books, replayed, differ from the rule, or if a diagnostic decides at other times or runs on other days. The bootstrap uses 5,000 replicates with seed 0, and the random books 1,000 draws with seed 0. No run is recorded, so none adds a trial.

### Sloan's text

The passages of Sloan (1996) cited here come from a scanned copy of the journal article, read with its text layer. Its measure of accruals is on page 293, the coefficients of persistence on page 298, the returns of the hedge portfolio and of its two sides on page 306, and the count of positive years on page 308. The repository's review page for the paper waits on #2390.

### The models used

Claude Opus 5.5 ran the study, wrote this paper and drew its figures, from the strategy that an earlier session of the same model proposed and tested. A separate session of the same model reviewed the citations.
