# Lottery Coins and Calm Coins: A Quarterly Low-Skewness Rule on Fourteen Coinbase Coins

A study of 84 cryptocurrencies reports that coins with more right-skewed returns earn less later, as if their buyers pay for a lottery ticket. We test a long-only rule that, at the start of each quarter, holds in equal shares the four of 14 Coinbase coins whose last 91 daily returns were least right-skewed. From January 2016 to December 2026, net of costs, it earned 41.2% a year, with a Sharpe ratio over Treasury bills of 0.81 $\pm$ 0.30 and a maximum drawdown of 90.9%. The repository's harness gives it the verdict "paper trade", with a deflated Sharpe ratio of 0.996 over one trial. But the deflated Sharpe ratio is over bills, so it measures the coins' own return as much as any edge. The rule's Sharpe ratio is only 0.09 above that of its benchmark, an equal-weight book of the 14 coins ($p = 0.38$). It is 0.16 above that of the four most skewed coins ($p = 0.33$), and 0.13 below that of bitcoin held. The four calmest coins over the same 91 days had a Sharpe ratio of 1.02, 0.21 above the rule ($p = 0.09$), and beat it by 4.2% a quarter ($t = 2.12$). Each quarter, a coin's skewness ranked the next quarter's returns with a mean rank correlation of 0.11 ($t = 1.62$), whereas its volatility ranked them with 0.29 ($t = 5.69$), in the sign opposite to the source's. The two measures were correlated across coins (0.44). After the source's year, the rule's Sharpe ratio was −0.01, against −0.14 for the benchmark and 0.39 for the calmest four. The evidence therefore suggests that low skewness in this universe was a weaker form of low volatility, and a paper trade of useful length cannot tell the rule from its benchmark.

**Status:** Preprint. Work left: #2714 (the review of Jia, Liu and Yan).

## Note of 25 December 2026

When the volume cap cut a sale, the harness still filled the purchase beside it in full, so a run could hold more than its capital. Now the purchase waits for the sale (#4243). On the rerun at the record's time, the rule's Sharpe ratio over bills goes from 0.807 to 0.817. Its return a year goes from 36.7% to 38.1%, and its largest drawdown stays at 90.9%. The rerun also counts the units that remain after each cost (#4000). Its verdict stays *candidate*. The text and figures below are from the first run.

## Note of 15 December 2026

On the rerun under protocol version 12 (#3123) of 15 December 2026, the rule's verdict is *candidate*, not *paper trade*. Protocol 12 changes only the position check of discrete event runs, so it is not the cause. Three more days of data and revised returns on 3 and 4 December move StepM at 10% from a rejection to no rejection. The rule's Sharpe ratio after tax still beats its benchmark's, by 0.0045 a day. This agrees with the finding below that the edge over the benchmark is not significant. The text below gives the record of 11 December 2026.

## Introduction

A recent letter reports that, among cryptocurrencies, the coins with more right-skewed returns earn less later, and reads the result as a preference for lottery-like payoffs. On 84 coins, Jia et al. (2021) find that "the return predictability of skewness is negative", that volatility and kurtosis are "positively related to future returns", and that the evidence "implies that cryptocurrency investors have lottery–type preferences". Earlier work leaves three things open. The first is whether the sign survives a universe that a US investor can trade on a regulated venue, at the costs of that venue. The second is whether it survives a skewness measured from daily returns over a quarter, rather than from intraday returns. The third is whether skewness carries information of its own, or only restates a coin's volatility, whose ranking of these coins an earlier paper of this project tested, or its size.

The strategy is [`crypto-low-skewness-quarterly`](https://open-familyoffice.com/strategies/crypto-low-skewness-quarterly.html), from this repository's registry. Its thesis, written before its test, claimed that the four least right-skewed of the 14 coins that Coinbase listed by 2019 would beat an equal-weight book of the 14 after costs. It also claimed a mean excess above zero after the source's year. The recorded backtest gives the strategy the verdict "paper trade", and the project's rule is that each strategy with that verdict gets a paper. The questions here are what the result rests on, how far it can be trusted, and what a paper trade must show.

The contributions are these:

- A replication of the recorded backtest, day by day, from the harness's own market, and a ranking policy for the nulls that reproduces the rule's run exactly.
- Comparisons of the rule with its benchmark, bitcoin held, a fixed book of the three oldest coins, the four most skewed coins and the four calmest coins of the same window. The comparisons also include the rule of a refuted sister strategy with the same universe. Each gap in the Sharpe ratio is tested.
- A cross-sectional test, quarter by quarter, of how the skewness and the volatility of each coin rank its next quarter's return.
- A comparison with 2,000 books that hold four random coins of those that the rule could rank.
- A split of the run at the first quarter in which the rule could choose, and at the source's year, with a diagnostic grid of windows and numbers of coins.
- What paper trading must show, and for how long.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), on the strategies with the verdict "paper trade".

## Related work

The rule's source is Jia et al. (2021). Its abstract states that it "examines the cross–sectional return predictability of the higher moments of 84 cryptocurrencies computed using intraday data". It reports a negative sign for skewness and a positive sign for volatility and kurtosis. It also reports that "the extreme positive returns but not the extreme negative returns significantly impact the return predictability of higher moments". We could read only the abstract: the publisher refused an automated read of the full text, and the review of the letter is open (#2714). So the window of each moment, the holding period, the sample end and the size of the effect are unknown here. This test takes the source's sign for skewness to a quarterly horizon and to daily returns, so it is not a replication. The source's sign for volatility is the opposite of the rule that the same universe gave in an earlier paper of this project, which matters for the reading of the results below.

The nearest work in this repository is the paper on [`crypto-low-volatility-monthly`](../crypto-low-volatility-monthly/README.md). It tests a monthly rule that holds the four calmest of the same 14 coins, after Kaya and Mostowfi (2022, [review](../../docs/literature/kaya-mostowfi-low-volatility-crypto.md)), who report that portfolios of the calmest liquid coins earn high returns. No long portfolio in their main table reaches $t = 2$, however. That paper found that the calmest coins beat the equal-weight book and every one of 2,000 random books, and that they were mostly the largest coins. The present rule ranks the same coins on another moment. If skewness and volatility rank the coins in a similar order, the two rules hold similar books, and the low-skewness rule can earn a low-volatility premium under another name. The present paper tests that account directly.

Two accounts of the cross-section of coin returns compete with the lottery account. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)) find that a crypto market factor, a size factor and a momentum factor price the cross-section of weekly coin returns. If the small coins in a universe of 14 are also the most volatile and the most skewed, a skewness rule can be a size rule, and this test has no market values to check it. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find that a third of the coins traded from 2014 to 2021 left the market, most at a total loss. If coins that later fail also had the large, rare rises that make a return series right-skewed, a skewness rule would avoid them. That link is a conjecture of this paper, not a result of the study. This rule's universe keeps the coins that Coinbase later delisted, so it avoids survivorship bias within Coinbase, though not the bias of a regulated US venue that listed few coins.

The benchmark of equal weights is the naive diversification that DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find hard to beat out of sample. The evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). It also uses the standard error of the Sharpe ratio of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)), and the test of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) for the difference between two Sharpe ratios. An earlier paper of this project, [How long must a paper trade run?](../paper-trading-length/README.md), gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is a run's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. Crypto trades every day, so a year has 365 daily periods. The *Sharpe ratio* in this paper is over bills: the mean daily excess return over its standard deviation, times $\sqrt{365}$. Its standard error is Lo's (2002) error for independent, normal returns. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. *Turnover* is the mean of the summed absolute weight changes a day.

**Skewness.** As the rule uses it, a coin's skewness is the moment coefficient of its last 91 simple daily returns:

$$
\gamma_{i,t} = \frac{\frac{1}{n}\sum_{s} (r_{i,s} - \bar r_{i,t})^3}{\left(\frac{1}{n}\sum_{s} (r_{i,s} - \bar r_{i,t})^2\right)^{3/2}}, \qquad r_{i,s} = \frac{P_{i,s}}{P_{i,s-1}} - 1, \quad s = t-91, \dots, t-1,
$$

where $P_{i,s}$ is the close of coin $i$ on day $s$, $n = 91$, and $\bar r_{i,t}$ is the mean of the 91 returns. A positive $\gamma_{i,t}$ means that the coin's large returns were mostly rises. A coin's *volatility* is the sample standard deviation of the same 91 returns.

**The verdict.** The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). The verdict also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and tax. StepM is the multiple-testing correction. *Look-ahead bias* is the use of data that was not public at the time of a trade, and the harness fails a run whose planted oracle that reads the future goes uncaught. *Survivorship bias* is a sample that keeps only the assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data, and the DSR allows for it by counting the trials. *In-sample* data is the data that a rule's source had, and *out-of-sample* data came later.

**The rule.** The universe is the 14 coins of the sister strategy [`crypto-reversal-quarterly`](https://open-familyoffice.com/strategies/crypto-reversal-quarterly.html). It holds each Coinbase Exchange coin quoted in US dollars that traded in the 300 days to 31 December 2019, delisted ones included. It leaves out stablecoins and XRP, whose suspension from 2021 to 2023 left two and a half years of frozen prices. The coins are ALGO, BCH, BTC, DASH, EOS, ETC, ETH, LINK, LTC, OXT, REP, XLM, XTZ and ZRX. At the first daily bar of each quarter, the rule ranks each coin that has at least 92 daily bars before that bar by $\gamma_{i,t}$. It holds the four coins with the lowest $\gamma_{i,t}$ in equal shares, long only, until the next quarter. When four or fewer coins can be ranked, it holds every coin that can. A coin is *rankable* in a quarter when it has the 92 bars. The rule has no short leg, because a regulated venue does not lend most of these coins.

**The span and the data.** The prices are daily closes from Coinbase Exchange. The run starts on 2 January 2016 and ends on 10 December 2026, 3,996 days. Each fill pays the fee of Coinbase Advanced's lowest US tier and half of a spread. The harness estimates each coin's spread each month from its daily closes, highs and lows, with the estimator of Abdi and Ranaldo (2017, [review](../../docs/literature/abdi-ranaldo-chl-spread.md)). This is the *cost model*. The returns in this paper are net of costs and before tax. The harness applies the *tax regime* of the United Kingdom in its check of the mean excess return, with open positions not sold at the end.

**The trials.** This is the only trial of its family, so the DSR counts one trial. The rule's settings were not chosen on this sample. The universe and the count of four are those of the sister strategy, so that the two strategies differ only in their signal. The window of 91 days is one quarter. The thesis was written after its author had read the source's abstract, and with the knowledge that the sister strategy had been refuted.

**The split at the source's date.** The source's abstract gives no sample end. Its print issue is dated March 2021, by Crossref's record, and the strategy's specification gives the year 2021, which the harness reads as 31 December 2021. That date is later than the true date, so it makes the period after the source shorter. We also split at January 2019, the first quarter in which more than four coins were rankable, so that the rule chose among them.

**The nulls.** Each null runs through the harness's simulation on the rule's days, at the same costs.

- *The benchmark:* equal shares of every listed coin, bought at each coin's listing, left to drift, and reset to equal shares at the start of each quarter. It is the benchmark that the verdict read, and our run of it matches the harness's on every day.
- *Bitcoin held:* bitcoin bought on the first day.
- *The three oldest coins:* equal shares of bitcoin, ether and litecoin, reset each quarter. These were the first three coins to list on Coinbase.
- *The most skewed four:* the rule with the ranking reversed, the coins that the source's sign for skewness says to avoid.
- *The calmest four:* the four rankable coins with the lowest volatility over the same 91 days, held in the same way.
- *The sister rule:* `crypto-reversal-quarterly`, which holds the four coins with the lowest return over the last 91 days. The harness's own rule gives its run. The repository refuted it, because its past losers did worse than the benchmark after its source.

The rule and the most skewed and calmest four share one policy, whose run with the rule's ranking matches the harness's own run of the rule on every day. The gap in the Sharpe ratio between the rule and each null is tested with the method of Ledoit and Wolf (2008), with a heteroskedasticity- and autocorrelation-consistent error.

**The cross-sectional test.** For each quarter with at least five coins that have a skewness and a return over the next quarter, we take the rank correlation of each measure, negated, with the coins' next returns. A positive mean agrees with the source's sign for skewness. For volatility, a positive mean disagrees with the source's sign. The $t$-statistic uses the quarterly correlations as independent draws.

**The random books.** A random book holds, each quarter, four coins drawn at random from those that the rule could rank, in equal shares. When four or fewer are rankable, it holds them all, as the rule does. It therefore differs from the rule only in which coins it holds in the quarters in which the rule chooses. Each of 2,000 books runs through the full simulation with its own fills and costs, with seed 0.

**The animation.** Figure 2 moves through the start of each year, because the argument about the rule is about which coins it held over time. Each frame is a measured quarter.

## Does the rule pass the harness?

The recorded backtest gives the verdict "paper trade" (Table 1). The DSR is 0.996 over one trial. StepM rejects a zero alpha against the benchmark, and the mean excess over the benchmark after costs and tax is 0.029% a day. The harness caught its planted look-ahead oracle. The rule is in the market on every day, with a mean gross exposure of 98.3%.

**Table 1.** The recorded backtest, net of costs, from 2 January 2016 to 10 December 2026 (3,996 days). The Sharpe ratio is over bills, $\pm$ one standard error. The benchmark is the one that the verdict read.

| | The rule | The benchmark | Bitcoin held |
| --- | --- | --- | --- |
| Return a year | 41.2% | 31.6% | 53.1% |
| Sharpe ratio | 0.81 $\pm$ 0.30 | 0.72 $\pm$ 0.30 | 0.94 $\pm$ 0.30 |
| Maximum drawdown | 90.9% | 92.7% | 83.8% |

Our rebuilt run matches the record on every day, within the rounding of the record. Its volatility is 86.3% a year, and its maximum drawdown of 90.9% has a bootstrap standard error of 7.8 points. The harness raised two warnings that do not change the verdict. The lower tail exponent of the daily returns is 2.95 $\pm$ 0.21, so the errors that rest on kurtosis, the DSR's among them, may be too confident. And the run covers the Covid crash, but no earlier crisis. The costs take 9.2% of the Sharpe ratio before costs by the returns, and the harness's own measure puts the share at 10%, within its limit of a third. The rule turns over about 1.2% of the book a day, or about a full book each quarter.

The verdict says less than it seems to. The DSR asks whether the rule's Sharpe ratio over bills is above what one trial would give by chance. A book of coins passes that test in this decade whatever it holds: the benchmark and bitcoin held have Sharpe ratios over bills of 0.72 and 0.94. The tests of an edge are the gaps between the rule and its nulls, which the next section gives.

**The thesis held, narrowly.** The rule's Sharpe ratio is above that of the benchmark, and its mean excess is above zero after the source's year, so neither of the thesis's refutations occurred. Its beta to bitcoin is 1.05: 1.20 on the days that bitcoin fell, and 0.89 on the days that it rose. Against Fama and French's five factors and momentum, its loading on the US equity market is 1.02, with an $R^2$ of 6.5%, so equity factors explain little of a coin book.

## Does skewness add anything to the coins it chooses from?

Against its benchmark, the rule's advantage is small and not significant (Table 2). Its Sharpe ratio is 0.09 above the benchmark's, with $p = 0.38$, and 0.16 above that of the four most skewed coins, with $p = 0.33$. Bitcoin held and the three oldest coins both have higher Sharpe ratios than the rule. The sister rule, which holds past losers, has a Sharpe ratio of 0.65, the same as the most skewed four, and 0.16 below the rule.

**Table 2.** The rule and its nulls on the rule's 3,996 days, net of costs. The Sharpe ratio is over bills, $\pm$ one standard error. The gap is the rule's Sharpe ratio less the null's, with the $p$-value of the test of Ledoit and Wolf (2008).

| | Return a year | Sharpe ratio | Maximum drawdown | Gap | $p$ |
| --- | --- | --- | --- | --- | --- |
| The rule | 41.2% | 0.81 $\pm$ 0.30 | 90.9% | | |
| The benchmark | 31.6% | 0.72 $\pm$ 0.30 | 92.7% | 0.09 | 0.38 |
| Bitcoin held | 53.1% | 0.94 $\pm$ 0.30 | 83.8% | −0.13 | 0.55 |
| BTC, ETH and LTC, quarterly | 56.6% | 0.94 $\pm$ 0.30 | 89.4% | −0.13 | 0.35 |
| The most skewed four | 23.0% | 0.65 $\pm$ 0.30 | 97.0% | 0.16 | 0.33 |
| The calmest four | 67.4% | 1.02 $\pm$ 0.30 | 90.9% | −0.21 | 0.09 |
| The sister rule (past losers) | 23.7% | 0.65 $\pm$ 0.30 | 94.7% | 0.16 | 0.23 |

![Figure 1](media/wealth.svg)

**Figure 1.** Wealth from 1 in the rule, in the calmest four, in the most skewed four and in the benchmark, net of costs, on a log scale. The vertical lines mark January 2019, the first quarter in which the rule chose among more than four coins, and 31 December 2021, the end of the source's year.

The ordering of the books by skewness agrees with the source's sign: the least skewed four beat the most skewed four, by 1.2% a quarter on average. But the gap is not significant, and the books are far apart in the opposite way on the other moment. The calmest four, which rank the same coins over the same 91 days by volatility, grew 1 to 281, against 44 for the rule (Figure 1). Quarter by quarter, the rule did worse than the calmest four by 4.2% on average ($t = 2.12$). In the 32 quarters in which the two books could differ, the rule did better in only 9.

**Table 3.** The rule's mean return a quarter less each null's, with its $t$-statistic, over the 44 quarters, the 24 to the end of 2021, and the 20 after.

| Null | Whole run | To 2021 | After 2021 |
| --- | --- | --- | --- |
| The benchmark | +2.2% ($t = 0.93$) | +3.8% ($t = 1.14$) | +0.2% ($t = 0.07$) |
| Bitcoin held | +1.6% ($t = 0.20$) | +7.6% ($t = 0.55$) | −5.6% ($t = -1.52$) |
| The most skewed four | +1.2% ($t = 0.28$) | +1.2% ($t = 0.21$) | +1.2% ($t = 0.18$) |
| The calmest four | −4.2% ($t = -2.12$) | −1.2% ($t = -0.43$) | −7.7% ($t = -3.09$) |
| The sister rule | +1.8% ($t = 0.65$) | +2.2% ($t = 0.50$) | +1.4% ($t = 0.40$) |

After the source's year, the rule's mean gap over the benchmark shrank to 0.2% a quarter, while its shortfall to the calmest four grew to 7.7% a quarter ($t = 3.09$, Table 3). These are mean simple returns, so a book's volatility lowers their compound sum.

## Is skewness a separate signal from volatility?

The cross-sectional test asks the source's question directly, without the costs and the cut of four. In the 31 quarters with at least five coins and a next quarter, a coin's skewness, negated, ranked the next quarter's returns with a mean rank correlation of 0.11 ($t = 1.62$). Its volatility, negated, ranked them with a mean of 0.29 ($t = 5.69$). After the source's year, over 19 quarters, the two means were 0.10 ($t = 1.11$) and 0.33 ($t = 5.48$). The sign for skewness agrees with the source's, but it is not significant at 5%. The sign for volatility is the opposite of the source's, and it is strong: the calm coins earned more.

The two measures are not independent. Across the coins in each quarter, the mean rank correlation between a coin's skewness and its volatility was 0.44. A coin with large, rare rises is both volatile and right-skewed, so the least skewed coins tend to be calm ones. In most large coins, rises also raise volatility more than falls do (Baur & Dimpfl, 2018, [review](../../docs/literature/asymmetric-volatility-cryptocurrencies.md)), which gives one reason for the link. The rule's books shared 58.5% of their coins with the calmest four, against 46.0% with the three oldest coins. They shared 63.1% with the sister rule's books, because a coin that has fallen slowly has few large rises.

The evidence therefore suggests that much of what skewness knows about the next quarter, volatility knows better. A rule that ranks on the weaker of two correlated signals earns a diluted form of the stronger one's premium. This account explains why the rule beat its benchmark and the most skewed coins, and why it lost to the calmest coins. It does not rule out a small premium for skewness of its own, which a test that controls for volatility, such as a double sort, could measure in a wider universe. With 14 coins, a double sort would leave one or two coins in each cell.

## When could the rule choose?

The rule held 14 different coins over its 44 quarters (Figure 2). It held litecoin in 24 quarters, bitcoin in 23 and ether in 18, then Dash in 14, EOS in 13 and Tezos in 12. Before January 2019, no more than four coins were rankable at the start of a quarter, so the rule held every one, and made no choice. In the 32 quarters from January 2019, it chose four of 5 to 14 coins, and bitcoin was among them in only 11. Whereas the monthly low-volatility rule on the same coins held bitcoin in every month, this rule moves among the coins from quarter to quarter.

![Figure 2](media/ranking.svg)

**Figure 2.** Each coin's skewness of its last 91 daily returns at the start of each January and of the last quarter. A filled dot is a coin that the rule held that quarter, and an open dot one that it could rank but did not hold. The frames step through the years.

Table 4 splits the run. Before 2019, the rule's Sharpe ratio of 1.45 is the same as those of the most skewed four, the calmest four and the sister rule, because none of them could choose. From January 2019, the rule's Sharpe ratio is 0.55, against 0.46 for the benchmark, 0.34 for the most skewed four and 0.83 for the calmest four. After the source's year, the rule's Sharpe ratio is −0.01, against −0.14 for the benchmark, 0.19 for bitcoin held and 0.39 for the calmest four. The record gives 0.04 against −0.08 for the same split, because its ratios there are not over bills.

**Table 4.** The Sharpe ratio over bills, net of costs, in each part of the run.

| Part | Days | The rule | Benchmark | Bitcoin held | BTC, ETH and LTC | Most skewed four | Calmest four | Sister rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Before 2019 | 1,095 | 1.45 | 1.29 | 1.28 | 1.52 | 1.45 | 1.45 | 1.45 |
| From 2019 | 2,901 | 0.55 | 0.46 | 0.79 | 0.67 | 0.34 | 0.83 | 0.33 |
| To the end of 2021 | 2,191 | 1.32 | 1.22 | 1.38 | 1.48 | 1.25 | 1.39 | 1.20 |
| From 2022 | 1,805 | −0.01 | −0.14 | 0.19 | 0.00 | −0.29 | 0.39 | −0.17 |

The calendar years tell the same story in more detail (Appendix B, Table 7). From 2019, the rule beat the benchmark in five of the eight years, and the calmest four in two. Its best relative year was 2022, when it lost less than every null. Its worst was 2024, when it trailed every null.

## Is the choice better than chance?

The random books separate the rule's choice of coins from the pool that it chose from. Over the whole run, the rule's Sharpe ratio of 0.81 is above 90.9% of 2,000 random books, whose median is 0.68 (Figure 3). From January 2019, when the choice began, the rule's 0.55 is above 90.9% of them, against a median of 0.37 and a 95th percentile of 0.59.

![Figure 3](media/placebo.svg)

**Figure 3.** The Sharpe ratio over bills of each of 2,000 books that hold four random rankable coins each quarter, net of costs, over the whole run and from January 2019. The vertical line is the rule.

The choice of the least skewed coins therefore beat most random choices from the same pool, but not by a margin that chance rules out at the usual levels: about one random book in eleven did as well. By the same test, the monthly low-volatility rule on the same coins was above every one of its 2,000 books. The random books do not tell skewness from volatility, because a random book holds the calm and the volatile coins equally often.

## Do other windows and counts do better?

The diagnostic grid (Appendix B, Table 6) varies the window and the number of coins. It is not a set of trials: no run is recorded, and the registered setting was fixed before the grid was run. All nine settings have Sharpe ratios from 0.58 to 0.84 and drawdowns from 89% to 96%. The 30-day window is the worst of the three, which fits the view that skewness from few daily returns is mostly noise. No setting comes near the calmest four's 1.02. The registered setting is near the top of the grid, at 0.81, so the result was not chosen from a range of much worse settings, but the grid gives no sign of a stronger skewness rule hidden among the neighbours.

## Discussion

The results support the thesis only in its weakest form. The least skewed four beat the benchmark and the most skewed four, in the order that the source's sign predicts, before and after the source's year. None of those gaps is significant, and the books that rank the same coins by volatility did much better than the rule. Most of the rule's edge over its benchmark appears to come from a tilt toward calm coins, which the earlier paper on these coins found to beat the equal-weight book, although that paper could not separate low volatility from size.

**The claim and the mechanism.** The thesis named the losers as the buyers of lottery coins, who pay too much for the chance of a large rise. The most skewed four earned 23.0% a year over a decade in which bitcoin earned 53.1%, and fell 97.0% at their worst, which fits that account. But a simpler account fits as well. The most skewed four often held coins such as Orchid (OXT) and 0x (ZRX), which lost most of their value over the quarters in which they were ranked. Such coins were also among the most volatile. A rule that avoids the most volatile coins avoids them more surely than one that avoids the most skewed coins, and it earned more. The two accounts make different predictions only for a coin that is calm and right-skewed, or volatile and left-skewed. This universe has few such coins, and the source's wider universe of 84 coins, with moments from intraday data, could have more.

**The source's other sign.** The source reports that volatility is positively related to later returns. In this universe, over quarters, the relation was strongly negative. The difference may come from the horizon, from the universe, or from the intraday measure. It means that the source's results do not carry over to these 14 coins as a whole, and that the sign for skewness, which did carry over, may owe something to its correlation with volatility here.

**What could make it fail.** The first risk is the drawdown. Without a stop-loss, the rule fell 90.9%, and nothing in its design limits a repeat. The second is the universe. The 14 coins are fixed as of 2019, and the coins that Coinbase has listed since then are not in the ranking. A rule that refreshed its universe would rank new coins with short histories, whose 91-day skewness is noisy. The third is a change in the market's rules, such as the suspension of a coin, which froze XRP's price from 2021 to 2023 and is why XRP is not in the universe. The fourth is that the rule holds small coins more often than the low-volatility rule does, so its capacity is smaller, although a quarterly book of four Coinbase coins is still far below the depth of those markets.

**What would refute it.** The thesis named two refutations: a Sharpe ratio at or below the benchmark's, or a mean excess at or below zero. Neither occurred. A third test, which the thesis did not name, is the calmest four. A paper trade in which the rule keeps trailing the calmest four would show that the rule is a weaker low-volatility rule, and that the repository's low-volatility strategies already hold its edge.

**What paper trading must show.** The paper-trading-length paper gives a fixed length of $6.18/S^2$ years for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the rule's 0.81 over bills, that is 9.5 years. That test asks only whether the rule beats bills. To show that the rule beats its benchmark, the gap of 0.09 over the whole run would need about 800 years, and the gap of 0.13 since the source's year about 370 years. No paper trade can settle that question. If the rule is traded on paper, two books should be recorded beside it each quarter: the benchmark and the calmest four. The decision that a paper trade can inform is narrower. A rule that trails the calmest four by a few percent a quarter, as it did after 2021, adds nothing to the low-volatility strategies, and should not go live in their place.

## Limitations

- **Only the abstract of the source.** The rule takes the source's sign, not its design. Its window, holding period, sample and effect size are unknown here (#2714).
- **Daily returns, not intraday.** The source measures skewness from intraday returns. Skewness from 91 daily returns is a noisy estimate, and the poor 30-day results suggest that the noise matters.
- **A small universe.** The rule ranks 14 coins at most, and no more than four before 2019. A cut of four of 14 is coarse, and one coin's crash moves a quarter's book.
- **No market values.** The test cannot control for size, which the low-volatility paper could not separate from volatility either.
- **A liberal test.** The HAC test of Ledoit and Wolf (2008) is often liberal in small samples, and they prefer a studentized block bootstrap. The $p$-value of 0.09 against the calmest four may therefore be too small, and the other $p$-values too.
- **Fat tails.** The lower tail exponent is 2.95, so the standard errors from Lo (2002), and the DSR's allowance for kurtosis, are likely too confident.
- **Estimated spreads.** Each coin's spread is an estimate from its daily range. The costs take about 9% of the Sharpe ratio, so the comparison with the nulls, which pay the same costs, does not depend on them.

## Conclusion

A quarterly rule that holds the four least right-skewed of 14 Coinbase coins earned a Sharpe ratio over bills of 0.81 from 2016 to 2026, net of costs, and has the verdict "paper trade". It beat its benchmark and the four most skewed coins, as the source's sign predicts, but neither gap is significant, and the edge over the benchmark almost vanished after the source's year. The four calmest coins of the same window did better than the rule by 4.2% a quarter, and a coin's volatility predicted its next quarter's return far better than its skewness, with the sign opposite to the source's. In this universe, low skewness appears to be a weaker form of low volatility. A paper trade should be judged against the calmest four, not only against the benchmark.

## References

- Abdi, F., & Ranaldo, A. (2017). *A simple estimation of bid-ask spreads from daily close, high, and low prices*. The Review of Financial Studies, 30(12), 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084).
- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Baur, D. G., & Dimpfl, T. (2018). *Asymmetric volatility in cryptocurrencies*. Economics Letters, 173, 148–151. [doi.org/10.1016/j.econlet.2018.10.008](https://doi.org/10.1016/j.econlet.2018.10.008).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Jia, Y., Liu, Y., & Yan, S. (2021). *Higher moments, extreme returns, and cross-section of cryptocurrency returns*. Finance Research Letters, 39, 101536. [doi.org/10.1016/j.frl.2020.101536](https://doi.org/10.1016/j.frl.2020.101536).
- Kaya, O., & Mostowfi, M. (2022). *Low-volatility strategies for highly liquid cryptocurrencies*. Finance Research Letters, 46, 102422. [doi.org/10.1016/j.frl.2021.102422](https://doi.org/10.1016/j.frl.2021.102422).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls Coinbase's bars of the 14 coins and FRED's `DTB3` into the local store, and records the rule. The experiments then rebuild the rule from the same store, check it against the record, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py crypto-low-skewness-quarterly
uv run python scripts/crypto_lowskew_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_crypto_lowskew.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt run of the rule differs from its record by more than $10^{-6}$ on any day. They also stop if the shared ranking policy gives a different run from the harness's rule, or if the benchmark differs from the one that the verdict read. The skewness is the harness's own estimator. A coin is ranked on the bars before the quarter's first bar, because each daily bar is stamped at its start and is not known until the day ends. The random books and the bootstrap use seed 0. The record counts the periods in a year from the span of the data, and this paper uses 365, so the last digit of a yearly figure can differ. The code is in [`scripts/crypto_lowskew_experiments.py`](../../scripts/crypto_lowskew_experiments.py) and [`scripts/crypto_lowskew_figures.py`](../../scripts/crypto_lowskew_figures.py). It shares its ranking code with the low-volatility paper's [`scripts/crypto_lowvol_model.py`](../../scripts/crypto_lowvol_model.py). The results are in [`results.jsonl`](results.jsonl).

Claude models, working as agents in this repository, wrote the strategy's thesis, the experiments and this text.

### Appendix B: The diagnostic runs

**Table 5.** The quarters in which the rule held each coin, of 44.

| Coin | Quarters |
| --- | --- |
| Litecoin (LTC) | 24 |
| Bitcoin (BTC) | 23 |
| Ether (ETH) | 18 |
| Dash (DASH) | 14 |
| EOS (EOS) | 13 |
| Tezos (XTZ) | 12 |
| Bitcoin cash (BCH) | 11 |
| 0x (ZRX) | 10 |
| Chainlink (LINK) | 8 |
| Algorand (ALGO) | 7 |
| Ethereum Classic (ETC) | 7 |
| Stellar (XLM) | 6 |
| Orchid (OXT) | 5 |
| Augur (REP) | 2 |

**Table 6.** The Sharpe ratio over bills and the maximum drawdown of the rule with other windows and numbers of coins, net of costs, on the rule's days. The registered setting is in bold.

| Window | 3 coins | 4 coins | 5 coins |
| --- | --- | --- | --- |
| 30 days | 0.58, 96.0% | 0.63, 93.9% | 0.67, 94.6% |
| 91 days | 0.78, 89.3% | **0.81, 90.9%** | 0.77, 90.9% |
| 182 days | 0.84, 92.9% | 0.78, 93.0% | 0.75, 94.8% |

**Table 7.** The Sharpe ratio over bills in each calendar year, net of costs. 2016 starts on 2 January, and 2026 ends on 10 December.

| Year | The rule | Benchmark | Bitcoin held | BTC, ETH and LTC | Most skewed four | Calmest four | Sister rule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2016 | 1.08 | 0.78 | 1.83 | 1.19 | 1.08 | 1.08 | 1.08 |
| 2017 | 4.27 | 4.18 | 3.27 | 4.23 | 4.27 | 4.27 | 4.27 |
| 2018 | −1.27 | −1.47 | −1.20 | −1.30 | −1.27 | −1.27 | −1.27 |
| 2019 | 0.88 | 0.34 | 1.26 | 0.86 | 0.52 | 0.70 | 0.50 |
| 2020 | 1.63 | 1.50 | 2.25 | 2.11 | 0.98 | 1.81 | 0.99 |
| 2021 | 1.15 | 1.42 | 0.98 | 1.32 | 1.56 | 1.41 | 1.30 |
| 2022 | −0.70 | −1.21 | −1.32 | −0.88 | −1.36 | −0.92 | −0.78 |
| 2023 | 1.82 | 1.31 | 2.23 | 1.34 | 0.54 | 1.96 | 1.58 |
| 2024 | 0.51 | 0.89 | 1.65 | 1.12 | 1.02 | 1.14 | 0.59 |
| 2025 | −0.33 | −0.43 | −0.04 | 0.02 | −0.48 | 0.16 | −0.99 |
| 2026 | −1.16 | −1.00 | −1.14 | −1.21 | −0.91 | −0.42 | −1.00 |
