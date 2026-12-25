# The Calm Coins Were the Large Ones: A Monthly Low-Volatility Rule on Fourteen Coinbase Coins

Among stocks, the least volatile assets have earned more per unit of risk than the most volatile, and a recent study reports the same among liquid cryptocurrencies. We test a long-only rule that, at the start of each month, holds in equal shares the four of 14 Coinbase coins with the lowest volatility over the last 180 days. From February 2016 to December 2026, net of costs, it grew 1 to 835, with a Sharpe ratio over Treasury bills of 1.15 $\pm$ 0.30 and a maximum drawdown of 91.2%. The repository's harness gives it the verdict "paper trade", with a deflated Sharpe ratio of 1.000 over one trial. The rule's Sharpe ratio is 0.44 above that of 1/N of the 14 coins ($p < 0.001$) and 0.65 above that of the four most volatile coins. It is only 0.19 above that of bitcoin held ($p = 0.33$), and 0.23 above a fixed monthly book of bitcoin, ether and litecoin ($p = 0.06$). The rule held bitcoin in all 131 months, ether in 96 and litecoin in 76, and until March 2019 it could rank no more than four coins, so it chose nothing. In the 94 months in which it chose, its Sharpe ratio of 0.92 was above that of every one of 2,000 books that held four random rankable coins (median 0.14). After the source's sample end it was 0.56, against 0.30 for bitcoin. The evidence for a low-volatility effect is therefore real but narrow. The choice among the smaller coins added value, while most of the return came from holding the largest coins, and the test cannot separate low volatility from size without market values.

**Status:** Preprint. Work left: #2421 (the review of Burggraf and Rudolf).

## Note of 25 December 2026

When the volume cap cut a sale, the harness still filled the purchase beside it in full, so a run could hold more than its capital. Now the purchase waits for the sale (#4243). On the rerun at the record's time, the rule's Sharpe ratio over bills goes from 1.161 to 1.151. Its return a year goes from 81.1% to 79.3%, and its largest drawdown stays at 91.3%. The rerun also counts the units that remain after each cost (#4000). Its verdict stays *candidate*. The text and figures below are from the first run.

## Note of 16 December 2026

From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 91.2%. The rule is already less volatile than its benchmark, so vol-targeting does not scale it down, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Introduction

In US equities, a portfolio built for the least variance had about three quarters of the market's risk and no lower return (Clarke et al., 2006, [review](../../docs/literature/minimum-variance-us-equity.md)), so the calm assets earned more per unit of risk. Its usual explanation is a constraint on leverage. Investors who want more risk, and will not or cannot borrow, buy volatile assets instead and bid up their prices (Frazzini & Pedersen, 2014). Spot cryptocurrency is a natural place to test that account. A buyer of spot coins on a regulated US venue can borrow little, although offshore futures venues offer leverage to those who use them. A recent letter reports that concentrated portfolios of the calmest liquid coins earn returns that it calls significant (Kaya & Mostowfi, 2022), although no long portfolio in its main table reaches $t = 2$. Earlier work leaves open whether the effect survives a universe that a US investor can trade, monthly trading costs, and the years after the study's sample. It also leaves open whether the effect is distinct from the obvious alternative in crypto, that the calmest coins are simply the largest. The source's universe of 35 coins had some small calm coins, but it did not test size.

The strategy is [`crypto-low-volatility-monthly`](https://open-familyoffice.com/strategies/crypto-low-volatility-monthly.html), from this repository's registry. Its thesis, written before its test, claimed that the four calmest of the 14 coins that Coinbase listed by 2019 would earn a higher Sharpe ratio than 1/N of those coins, after costs and after the source's sample end. It also named the rival explanation: a book that only matches bitcoin bought and held would say that the rule is a size tilt and adds nothing of its own. The recorded backtest gives the strategy the verdict "paper trade", and the project's rule is that each strategy with that verdict gets a paper. The questions here are what the result rests on, how far it can be trusted, and what a paper trade must show.

The contributions are these:

- A replication of the recorded backtest, day by day, from the harness's own market, and a policy for the nulls that reproduces the rule's run exactly.
- Comparisons of the rule with 1/N, bitcoin held, a fixed book of the three largest coins, the four most volatile coins and the four coins of the largest dollar volume. Each gap in the Sharpe ratio is tested.
- A split of the run at the first month in which the rule could choose, and at the source's sample end, with the rule's holdings month by month.
- A comparison with 2,000 books that hold four random coins of those that the rule could rank, which isolates the value of the rule's choice.
- A comparison with the source's Table 1, and a diagnostic grid of windows and numbers of coins.
- What paper trading must show, and for how long.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), on the strategies with the verdict "paper trade".

## Related work

The rule's main source is Kaya and Mostowfi (2022, [review](../../docs/literature/kaya-mostowfi-low-volatility-crypto.md)). On 35 coins from January 2017 to June 2021, they rank coins by historical volatility over a look-back of 1 to 12 months, and hold the 3 to 9 calmest in equal weights for 1 to 12 months. They report that long portfolios with a six- to twelve-month look-back and holding period earn the highest returns, and that a stop-loss reduces the drawdown. The repository's review of their full text qualifies the claim in four ways that matter here. First, the cell nearest to this rule, a six-month look-back held one month, is among their weakest: 0.045 a month ($t = 1.09$) with three coins and 0.044 ($t = 1.24$) with five, neither significant. Second, their portfolios without a stop-loss have maximum drawdowns of about 75% to 95%. Third, they make no allowance for the search over many settings, and their stars match one-sided tests. Fourth, their universe screen, coins over USD 1 bn on 1 January 2017, cannot give 35 coins, because only bitcoin was above USD 1 bn that day. The rule differs from the source in its universe, its holding period and its lack of a stop-loss, and the source's text was read only after the rule was set, so the rule took its settings from the abstract alone.

The mechanism comes from the equity literature. Frazzini and Pedersen (2014, [review](../../docs/literature/betting-against-beta.md)) argue that investors who cannot use leverage buy high-beta assets instead of levering low-beta ones, so that high-beta assets earn less per unit of risk. They find a positive risk-adjusted return to a factor long low-beta and short high-beta assets in every asset class they study. The rule ranks on total volatility rather than beta, and is long only, so it takes the long side of that argument in a market that the study does not cover. The step from their asset classes to crypto is the strategy's, not theirs. Their result is weakest among the largest assets: within size deciles of US stocks, the excess return of their factor falls from 1.91% a month for the smallest to 0.13% for the largest, whose alpha is not significant. A rule that holds the largest coins is therefore where the equity evidence is thinnest.

The rival account is size. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)), in the working paper that the review read, find that a crypto market factor, a size factor and a momentum factor price the cross-section of weekly coin returns. They also find that the smallest fifth of coins by market value earned more than the largest. If small coins earn more, a rule that selects large coins should earn less, which works against the thesis. In a universe of 14 listed coins, however, the calmest coins are also the largest and the most liquid, so the two accounts are hard to separate. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find that a third of the coins traded from 2014 to 2021 left the market, most at a total loss, and that a sample of survivors overstates the size premium by half. This rule's universe keeps the coins that Coinbase later delisted, so it avoids that bias within Coinbase, though not the bias of choosing a regulated US venue that listed few coins.

The benchmark 1/N is the naive diversification that DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) find hard to beat out of sample. The evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). It also uses the standard error of the Sharpe ratio of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)), and the test of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) for the difference between two Sharpe ratios. An earlier paper of this project, [How long must a paper trade run?](../paper-trading-length/README.md), gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is a run's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. Crypto trades every day, so a year has 365 daily periods. The *Sharpe ratio* in this paper is over bills: the mean daily excess return over its standard deviation, times $\sqrt{365}$. Its standard error is Lo's (2002) error for independent, normal returns. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. *Turnover* is the mean of the summed absolute weight changes a day. *Volatility*, as the rule uses it, is the sample standard deviation of a coin's simple daily changes over its last 180 daily bars. The figures show it times $\sqrt{365}$, as a yearly figure.

**The verdict.** The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). The verdict also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and tax. For this rule the harness's benchmark is bitcoin bought and held, because the other coins list later. *Look-ahead bias* is the use of data that was not public at the time of a trade, and the harness fails a run whose planted oracle that reads the future goes uncaught. *Survivorship bias* is a sample that keeps only the assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data, and the DSR allows for it by counting the trials. *In-sample* data is the data that a rule's source had, and *out-of-sample* data came later.

**The rule.** The universe is the 14 coins of an earlier strategy in the registry. It holds each Coinbase Exchange coin quoted in US dollars that traded in the 300 days to 31 December 2019, delisted ones included. It leaves out stablecoins, wrapped coins and XRP, whose suspension from 2021 to 2023 left two and a half years of frozen prices. The coins are ALGO, BCH, BTC, DASH, EOS, ETC, ETH, LINK, LTC, OXT, REP, XLM, XTZ and ZRX. At the first daily bar of each month, the rule ranks each coin that has at least 181 daily bars before that bar, by the volatility of its last 180 daily changes:

$$
\sigma_{i,t} = \operatorname{sd}\left(\frac{P_{i,s}}{P_{i,s-1}} - 1 : s = t-180, \dots, t-1\right),
$$

where $P_{i,s}$ is the close of coin $i$ on day $s$. It holds the four coins with the lowest $\sigma_{i,t}$ in equal shares, long only, until the next month. When four or fewer coins can be ranked, it holds every coin that can. A coin is *rankable* in a month when it has the 181 bars. The rule has no stop-loss.

**The span and the data.** The prices are daily closes from Coinbase Exchange. The run starts on 2 February 2016, when bitcoin first had 181 bars, and ends on 8 December 2026, 3,963 days. Ether, litecoin and the later coins enter the ranking as they reach 181 bars. Each fill pays the fee of Coinbase Advanced's lowest US tier and half of a spread. The harness estimates each coin's spread each month from its daily closes, highs and lows, with the estimator of Abdi and Ranaldo (2017, [review](../../docs/literature/abdi-ranaldo-chl-spread.md)). The returns in this paper are net of costs and before tax. The harness applies the tax regime of the United Kingdom in its check of the mean excess return, with open positions not sold at the end.

**The trials.** This is the first trial of its family, so the DSR counts one trial. The rule's settings were not chosen on this sample: the universe and the count of four are those of the earlier strategy, and the window of 180 days is the short end of the abstract's six to twelve months. The thesis was written after its author had read the source's abstract, but not its tables. Later, #2470 added two trials to the family, from the source's tables. Over the three trials, the rerun of 2026-12-10 gives this rule a DSR of 0.993, and the verdict is still "paper trade".

**The split at the source's date.** The source's sample ends on 30 June 2021, and the letter was online in September 2021. The harness splits the record at that date. We also split at 1 March 2019, the first month in which more than four coins were rankable, so that the rule chose among them.

**The nulls.** Each null runs through the harness's simulation on the rule's days, at the same costs.

- *1/N:* equal shares of every listed coin, reset each month. The harness's own 1/N, which the record reports, resets every day.
- *Bitcoin held:* bitcoin bought on the first day.
- *The three large coins:* equal shares of bitcoin, ether and litecoin, the three coins that the rule held most, reset each month. The choice of these three uses the rule's own holdings, so it is a description, not a rule that could have been set in 2016.
- *The most volatile four:* the rule with the ranking reversed, the long leg of the source's short portfolio.
- *The most traded four:* the four rankable coins with the largest mean dollar volume, close times volume, over the same 180 days. Coinbase is a regulated venue, whose reported volume shows none of the signs of wash trading that inflate the volume of unregulated venues (Cong et al., 2023, [review](../../docs/literature/crypto-wash-trading.md)). It is still a proxy for size, not a market value.

The rule and the last two nulls share one policy, whose run with the rule's ranking matches the harness's own run of the rule on every day. The gap in the Sharpe ratio between the rule and each null is tested with the method of Ledoit and Wolf (2008), with a heteroskedasticity- and autocorrelation-consistent error.

**The random books.** A random book holds, each month, four coins drawn at random from those that the rule could rank, in equal shares. When four or fewer are rankable, it holds them all, as the rule does. It therefore differs from the rule only in the months in which the rule chooses, and only in which coins it chooses. Each of 2,000 books runs through the full simulation with its own fills and costs, with seed 0.

**The animation.** Figure 2 moves through the start of each year, because the argument about the rule is about which coins it held over time. Each frame is a measured month.

## Does the rule pass the harness?

The recorded backtest gives the verdict "paper trade" (Table 1). The DSR is 1.000 over one trial. StepM rejects a zero alpha against bitcoin held, and the mean excess over bitcoin after costs and tax is 0.055% a day. The harness caught its planted look-ahead oracle. The rule is in the market on every day, with a mean gross exposure of 94.6%, because idle cash from rounding and costs earns the bill rate.

**Table 1.** The recorded backtest, net of costs, from 2 February 2016 to 8 December 2026 (3,963 days). The record's Sharpe ratio is over bills and counts the periods in a year from the span of the data. Its 1/N resets every day.

| | The rule | Bitcoin held | 1/N, daily |
| --- | --- | --- | --- |
| Return a year | 85.9% | 56.1% | 19.5% |
| Sharpe ratio | 1.15 | 0.97 | 0.60 |
| Maximum drawdown | 91.2% | 83.8% | 93.5% |

Our rebuilt run matches the record on every day, within the rounding of the record. Its Sharpe ratio over bills is 1.15 $\pm$ 0.30, and its yearly return is 85.8% with a volatility of 78.5% a year. The harness raised two warnings that do not change the verdict. The lower tail exponent of the daily returns is 2.77 $\pm$ 0.20, so the errors that rest on kurtosis, the DSR's among them, may be too confident. And the run covers the Covid crash, but no earlier crisis. The costs take 5.1% of the Sharpe ratio before costs by the returns, and the harness's own measure puts the share at 7%, within its limit of a third. The rule turns over about 1.0% of the book a day, or about 31% a month.

**The thesis held in part.** The rule's Sharpe ratio is above that of 1/N, as the thesis claimed, but its drawdown of 91.2% is not smaller than 1/N's in any useful sense, and it is larger than bitcoin's 83.8%. The drawdown is in line with the source's: its portfolios without a stop-loss fell by about 75% to 95% (Kaya & Mostowfi, 2022).

## Is the rule more than its largest coins?

Against 1/N of the 14 coins and against the four most volatile, the rule's advantage is large and significant (Table 2). The most volatile four, the source's short portfolio, lost 99.3% at its worst and earned 6.8% a year. Against the books that hold the largest coins, the gap is smaller. The rule's Sharpe ratio is 0.19 above that of bitcoin held, with $p = 0.33$, and 0.23 above that of the three large coins, with $p = 0.06$. The most traded four, a proxy for the largest coins that is set month by month without hindsight, has a Sharpe ratio of 0.90, 0.25 below the rule's ($p = 0.03$).

**Table 2.** The rule and its nulls on the rule's 3,963 days, net of costs. The Sharpe ratio is over bills, $\pm$ one standard error. The gap is the rule's Sharpe ratio less the null's, with the $p$-value of the test of Ledoit and Wolf (2008).

| | Return a year | Sharpe ratio | Maximum drawdown | Gap | $p$ |
| --- | --- | --- | --- | --- | --- |
| The rule | 85.8% | 1.15 $\pm$ 0.30 | 91.2% | | |
| 1/N, monthly | 30.2% | 0.71 $\pm$ 0.30 | 92.3% | 0.44 | < 0.001 |
| Bitcoin held | 56.0% | 0.97 $\pm$ 0.30 | 83.8% | 0.19 | 0.33 |
| BTC, ETH and LTC, monthly | 54.6% | 0.92 $\pm$ 0.30 | 88.8% | 0.23 | 0.06 |
| The most volatile four | 6.8% | 0.50 $\pm$ 0.30 | 99.3% | 0.65 | < 0.001 |
| The most traded four | 52.8% | 0.90 $\pm$ 0.30 | 91.2% | 0.25 | 0.03 |

![Figure 1](media/wealth.svg)

**Figure 1.** Wealth from 1 in the rule, in bitcoin held, in the three large coins and in 1/N of the 14 coins, net of costs, on a log scale. The vertical lines mark March 2019, the first month in which the rule chose among more than four coins, and 30 June 2021, the end of the source's sample.

Figure 1 shows where the advantage arose. Up to 2019, the rule and the three large coins move together, because the rule could rank only bitcoin, ether and litecoin. The gap opens after 2021, when 1/N and the three large coins fell further than the rule in 2022, and the rule rose faster in 2023 and 2024.

## When could the rule choose?

The rule held bitcoin in all 131 months, ether in 96 and litecoin in 76 (Figure 2). Stellar, bitcoin cash and Ethereum Classic follow, with 37, 36 and 32 months. Litecoin was the third coin to reach 181 bars on Coinbase, and the fifth coin reached them only in March 2019. In the 37 months before that, the rule held every rankable coin, so it was a 1/N book of bitcoin, ether and litecoin, and made no choice. In the 94 months from March 2019, it chose four of 5 to 14 coins. Over all 131 months, it held the three large coins together in 57, and on average 67.7% of the coins that it held were among the three. Its holdings shared 66.6% of their coins with the most traded four.

![Figure 2](media/ranking.svg)

**Figure 2.** Each coin's volatility over the last 180 days, as a yearly figure, at the start of each January and of the last month. A filled dot is a coin that the rule held that month, and an open dot one that it could rank but did not hold. The frames step through the years.

Table 3 splits the run. Before March 2019, the rule's Sharpe ratio of 1.63 came from the rise of ether and litecoin in 2017. In those months the rule is the same as the most volatile four and the most traded four, because none of them could choose. From March 2019, the rule's Sharpe ratio is 0.92, against 0.79 for bitcoin held, 0.65 for the three large coins and 0.43 for 1/N. After the source's sample end, the rule's Sharpe ratio of 0.56 is above that of bitcoin, 0.30. The record gives 0.62 against 0.37 for the same split, because its ratios there are not over bills. The rule's ratio is also and well above that of the three large coins, 0.12, and of 1/N, −0.04. In relative terms, the edge was larger after the source than before.

**Table 3.** The Sharpe ratio over bills, net of costs, in each part of the run.

| Part | Days | The rule | Bitcoin held | BTC, ETH and LTC | 1/N, monthly | Most volatile four | Most traded four |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Before March 2019 | 1,123 | 1.63 | 1.34 | 1.50 | 1.31 | 1.63 | 1.63 |
| From March 2019 | 2,840 | 0.92 | 0.79 | 0.65 | 0.43 | 0.06 | 0.56 |
| To 30 June 2021 | 1,976 | 1.58 | 1.45 | 1.50 | 1.28 | 1.34 | 1.55 |
| From 1 July 2021 | 1,987 | 0.56 | 0.30 | 0.12 | −0.04 | −0.52 | 0.02 |

The calendar years tell the same story in more detail (Appendix B, Table 6). The rule beat bitcoin in four of the eight years from 2019 and tied it in 2024. It did worse than bitcoin in the strong years 2019, 2020 and 2023, and lost less than bitcoin in the falling years 2022 and 2026. Its best relative year was 2022, when it lost less than every null.

## Is the choice better than chance?

The random books separate the rule's choice of coins from the coins that it could choose from. They hold the same number of coins, from the same pool, at the same times, and differ only in which four coins they hold when there are more than four. Over the whole run, the rule's Sharpe ratio of 1.15 is above all 2,000 random books, whose median is 0.59 (Figure 3). From March 2019, when the choice began, the rule's Sharpe ratio of 0.92 is above all of them, against a median of 0.14 and a 95th percentile of 0.34.

![Figure 3](media/placebo.svg)

**Figure 3.** The Sharpe ratio over bills of each of 2,000 books that hold four random rankable coins each month, net of costs, over the whole run and from March 2019. The vertical line is the rule.

The choice of the calmest coins therefore beat the choice of random coins from the same pool, by a wide margin. This test, however, does not tell low volatility from size. A random book holds the small coins as often as the large ones, whereas the rule holds mostly the large ones. The random books show that the rule's choice was better than chance, not why.

## Is it low volatility or size?

Three comparisons bear on the question, and none settles it. First, the three large coins, held in fixed equal shares, account for most of the rule's return: their Sharpe ratio of 0.92 is 0.23 below the rule's, a gap with $p = 0.06$. Second, the most traded four, which proxy for size month by month, share two thirds of their coins with the rule and have a Sharpe ratio 0.25 below it ($p = 0.03$). Third, the most volatile four did far worse than every other book, which fits a low-volatility effect, but also fits a size effect, because the most volatile coins in this universe are the smallest.

The gaps to the size proxies suggest that volatility added something beyond size in this sample, because a rule that held the largest coins by either measure did worse than the rule. They are not strong evidence. The three-coin book was chosen with hindsight from the rule's own holdings, and dollar volume is not a market value: a coin can trade heavily while it is small. The repository has no record of each coin's market value as it was known each day, which the strategy lists as the data that it wants. With that record, a test within size groups would answer the question. The loadings on equity factors do not help. The Carhart regression gives a loading of 0.37 $\pm$ 0.16 on SMB, the US equity size factor. But the factors explain only 6.9% of the variance of the rule's daily returns, and an equity size factor says little about coins.

## How does the rule compare with its source?

Kaya and Mostowfi (2022) report mean monthly log returns before any risk-free rate. Over their sample months, January 2017 to June 2021, the rule's mean monthly log return was 9.0% with $t = 2.18$ (54 months), against 6.9% ($t = 1.65$) for 1/N of the 14 coins. Its mean simple return was 14.4% ($t = 3.01$). The source's nearest cell, a six-month look-back held one month, gives 4.5% ($t = 1.09$) with three coins and 4.4% ($t = 1.24$) with five. The rule's figure is higher than the source's because its universe is different: until March 2019 it held only bitcoin, ether and litecoin, and 2017 was the year of their largest rise. After June 2021, the rule's mean monthly log return fell to 1.6% ($t = 0.70$, 66 months), against −1.9% for 1/N and −5.9% for the most volatile four. The mean simple returns were 3.6% ($t = 1.26$), 0.2% and −3.6%. The ordering held out of sample. The rule's mean was not significant on its own, whereas the most volatile four lost significantly ($t = -2.28$ for the log mean).

The diagnostic grid (Appendix B, Table 5) varies the window and the number of coins. It is not a set of trials: no run is recorded, and the registered setting was fixed before the grid was run. All nine settings have Sharpe ratios from 0.77 to 1.16 and drawdowns from 88% to 91%. The 180-day window is the best of the three, and the 365-day window the worst, which is the opposite of the source's finding that longer look-backs do better. #2470 tested the source's preferred twelve-month look-back and holding period, with and without its 5% stop-loss, as two more trials in the family. The harness rejected both. Their Sharpe ratios are +0.71 and +0.19, against this rule's +1.16, so the source's preferred setting does worse here than the rule's.

## Discussion

The results support a narrow form of the thesis. Among the coins that a US investor could trade on Coinbase, a book of the four calmest coins beat 1/N, the most volatile coins and random books from the same pool, before and after the source's sample end. Its advantage over the largest coins was smaller, and over bitcoin alone it was not significant. Most of the rule's return was the return of bitcoin, ether and litecoin, and much of it came in 2017, before the rule could choose.

**The claim and the mechanism.** The thesis named the losers as the buyers of the most volatile small coins, who pay too much for the chance of a large gain. The most volatile four lost 99.3% at their worst and earned 6.8% a year over a decade in which bitcoin earned 56%, which fits that account. The constraint on leverage that Frazzini and Pedersen (2014) propose fits a spot market in which buyers on a regulated venue can borrow little. A simpler account fits equally well: the small coins of 2019, such as OXT, REP and ZRX, lost most of their value as the market moved to other coins, and the rule avoided them because they were volatile. On that account, the rule's edge is an avoidance of coins that later failed, which a volatility screen identifies early. The two accounts make different predictions only where calm coins are small. This universe has few such coins, whereas the source's wider universe had some, so a wider universe with market values could separate them.

**What could make it fail.** The first risk is concentration in the largest coins. The rule's return depends on bitcoin and ether, and a fall in their premium over bills would reach it directly. The second is the drawdown. Without a stop-loss, the rule fell 91.2%, and nothing in its design limits a repeat. The third is the universe. The 14 coins are fixed as of 2019, and the coins that Coinbase has listed since then are not in the ranking, so the rule will hold the same few coins for as long as they stay calm. A rule that refreshed its universe would face a new choice each year among coins with short histories. The fourth is a change in the market's rules, such as the suspension of a coin, which froze XRP's price from 2021 to 2023 and is why XRP is not in the universe. Capacity and crowding are small risks by comparison: the rule trades the largest coins on a regulated venue once a month.

**What would refute it.** The thesis named three refutations before the test: a Sharpe ratio at or below 1/N's, an edge only before the source's sample end, and a book that only matches bitcoin held. The first two did not occur. The third is not settled: the rule's Sharpe ratio is above bitcoin's, but not significantly. A paper trade in which the rule does no better than bitcoin, or no better than the three large coins, would support the size account.

**What paper trading must show.** The paper-trading-length paper gives a fixed length of $6.18/S^2$ years for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the rule's 1.15 over the whole run, that is 4.7 years. At the 0.56 since the source's sample end, it is 19.6 years. Both lengths test only whether the rule beats bills. To show that the rule beats 1/N, the gap of 0.61 since the source's sample end would need about 16.8 years. No paper trade of useful length can settle these questions alone. If the rule is traded on paper, three books should be recorded beside it each month: bitcoin held, the three large coins, and the most traded four. A rule that keeps beating the size proxies would support a low-volatility effect. A rule that matches them would show that its edge is size.

## Limitations

- **Few choices.** The rule made no choice for its first 37 months, and in the 94 months after that it held bitcoin and ether in most months. The evidence for the choice itself rests on the smaller coins that it held in a minority of months.
- **No market values.** Dollar volume and a fixed book of three coins are proxies for size. The three-coin book uses the rule's own holdings, chosen with hindsight.
- **A universe of 2019.** The coins are those that Coinbase listed by 2019. They include the coins that it later delisted, but they exclude every coin listed since, and every coin that only unregulated venues listed.
- **A different source design.** The rule holds for one month without a stop-loss, where the source prefers twelve months and a stop-loss. Its universe has 14 coins on a regulated US venue, against 35 in the source, many of which no regulated US venue listed. A test of the source's preferred setting did worse than this rule (#2470).
- **Fat tails.** The lower tail exponent is 2.77, so the standard errors from Lo (2002), and the DSR's allowance for kurtosis, are likely too confident.
- **Estimated spreads.** Each coin's spread is an estimate from its daily range. The costs take about 5% of the Sharpe ratio, so the result does not depend on them.
- **A source against the claim.** The strategy's page names a study of about 1,000 coins in which a low-volatility long-short book lost money, and the more volatile coins earned more. We could not read its text, so we do not cite it here, and its review is open (#2421).

## Conclusion

A monthly rule that holds the four calmest of 14 Coinbase coins earned a Sharpe ratio over bills of 1.15 from 2016 to 2026, net of costs, and has the verdict "paper trade". It beat 1/N of the coins, the four most volatile coins, and every one of 2,000 random books of four rankable coins in the months in which it chose, and its edge over 1/N held after the source's sample end. It did not beat bitcoin held by a significant margin, and most of its return came from bitcoin, ether and litecoin. The calm coins in this universe were the large ones, and the test cannot tell a low-volatility effect from a size effect without each coin's market value. A paper trade should be judged against the largest coins, not only against 1/N.

## References

- Abdi, F., & Ranaldo, A. (2017). *A simple estimation of bid-ask spreads from daily close, high, and low prices*. The Review of Financial Studies, 30(12), 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084).
- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Clarke, R., de Silva, H., & Thorley, S. (2006). *Minimum-variance portfolios in the U.S. equity market*. The Journal of Portfolio Management, 33(1), 10–24. [doi.org/10.3905/jpm.2006.661366](https://doi.org/10.3905/jpm.2006.661366).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [doi.org/10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Frazzini, A., & Pedersen, L. H. (2014). *Betting against beta*. Journal of Financial Economics, 111(1), 1–25. [doi.org/10.1016/j.jfineco.2013.10.005](https://doi.org/10.1016/j.jfineco.2013.10.005).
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
uv run python scripts/backtest.py crypto-low-volatility-monthly
uv run python scripts/crypto_lowvol_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_crypto_lowvol.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt run of the rule differs from its record by more than $10^{-6}$ on any day, or if the shared policy of the nulls gives a different run from the harness's rule. The largest difference from the record is $5.0 \times 10^{-8}$, the rounding of the record, and the shared policy matches the harness's run exactly. A coin is ranked on the bars before the month's first bar, because each daily bar is stamped at its start and is not known until the day ends. The random books and the bootstrap use seed 0. The record counts the periods in a year from the span of the data, and this paper uses 365, so the last digit of a yearly figure can differ. The code is in [`scripts/crypto_lowvol_model.py`](../../scripts/crypto_lowvol_model.py), [`scripts/crypto_lowvol_experiments.py`](../../scripts/crypto_lowvol_experiments.py) and [`scripts/crypto_lowvol_figures.py`](../../scripts/crypto_lowvol_figures.py), and the results are in [`results.jsonl`](results.jsonl).

Claude models, working as agents in this repository, wrote the strategy's thesis, the experiments and this text.

### Appendix B: The diagnostic runs

**Table 4.** The months in which the rule held each coin, of 131.

| Coin | Months |
| --- | --- |
| Bitcoin (BTC) | 131 |
| Ether (ETH) | 96 |
| Litecoin (LTC) | 76 |
| Stellar (XLM) | 37 |
| Bitcoin cash (BCH) | 36 |
| Ethereum Classic (ETC) | 32 |
| Orchid (OXT) | 12 |
| Tezos (XTZ) | 11 |
| 0x (ZRX) | 11 |
| Dash (DASH) | 10 |
| EOS (EOS) | 7 |
| Chainlink (LINK) | 7 |
| Augur (REP) | 5 |
| Algorand (ALGO) | 1 |

**Table 5.** The Sharpe ratio over bills and the maximum drawdown of the rule with other windows and numbers of coins, net of costs, on the rule's days. The registered setting is in bold.

| Window | 3 coins | 4 coins | 5 coins |
| --- | --- | --- | --- |
| 90 days | 1.00, 88.4% | 1.03, 89.5% | 1.02, 90.3% |
| 180 days | 1.16, 88.8% | **1.15, 91.2%** | 1.10, 91.2% |
| 365 days | 0.82, 88.8% | 0.83, 88.8% | 0.77, 88.8% |

**Table 6.** The Sharpe ratio over bills in each calendar year, net of costs. 2016 starts on 2 February, and 2026 ends on 8 December.

| Year | The rule | Bitcoin held | BTC, ETH and LTC | 1/N, monthly | Most volatile four | Most traded four |
| --- | --- | --- | --- | --- | --- | --- |
| 2016 | 2.21 | 2.55 | 1.08 | 1.08 | 2.21 | 2.21 |
| 2017 | 4.37 | 3.27 | 4.21 | 4.21 | 4.37 | 4.37 |
| 2018 | −1.27 | −1.20 | −1.21 | −1.42 | −1.27 | −1.27 |
| 2019 | 0.80 | 1.26 | 0.81 | 0.29 | 0.56 | 0.82 |
| 2020 | 2.10 | 2.25 | 2.12 | 1.53 | 0.92 | 1.86 |
| 2021 | 1.34 | 0.98 | 1.33 | 1.34 | 1.21 | 1.27 |
| 2022 | −0.77 | −1.32 | −0.85 | −1.22 | −1.56 | −0.90 |
| 2023 | 1.93 | 2.23 | 1.32 | 1.28 | −0.10 | 1.26 |
| 2024 | 1.65 | 1.65 | 1.11 | 0.96 | 0.12 | 0.87 |
| 2025 | 0.30 | −0.04 | 0.03 | −0.47 | −1.20 | −0.11 |
| 2026 | −0.77 | −1.15 | −1.24 | −0.85 | −0.08 | −1.21 |
