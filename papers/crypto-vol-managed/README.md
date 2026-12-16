# Does Quarterly Volatility Targeting of Bitcoin and Ether Earn Its Paper Trade?

Volatility-managed portfolios hold less of an asset when its recent volatility is high, because volatility persists while expected returns do not rise to match it. We test one such rule on spot Bitcoin and Ether from 2016 to 2026. At each quarter's start, it weights the two coins by inverse 90-day volatility and scales the book down to a 40% volatility target, with the rest in Treasury bills. Net of Coinbase fees and spreads, it earns 59.9% a year with a Sharpe ratio over bills of 1.11 $\pm$ 0.30 and a 69.0% maximum drawdown. The repository's harness gives it the verdict "paper trade": its deflated Sharpe ratio is 1.000 over one trial, and every period falls after its source's sample. Against simple nulls, however, the gain is a smaller drawdown, not a higher Sharpe ratio. Quarterly equal weights in the two coins earn a Sharpe ratio of 1.07 with an 88.0% drawdown. The same equal weights held at the rule's mean exposure of 77% earn 1.10 with a 77.7% drawdown. The timing alpha over the rule's own unscaled book is 4.5% a year with a t-statistic of 1.19. Trailing volatility predicts the next quarter's volatility (rank correlation 0.61) but not its return ($-0.04$). Costs take 2.3% of the Sharpe ratio, not the 63% that the harness's speed check reports. A paper trade at the measured Sharpe ratio needs 5.0 years to check the edge, and 20 years if the live Sharpe ratio is half as large.

**Status:** Preprint. Work left: #1919 (crypto factors).

## Note of 16 December 2026

From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 61.0%. Its benchmark is cash, so there is no volatility to target, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Introduction

Volatility clusters. A month or a quarter of large price moves is usually followed by another, while the mean return changes little. Moreira and Muir (2017) turned this into a rule: hold a factor in inverse proportion to its recent variance. Across nine equity and currency factors, the managed factors earned positive alphas over the unmanaged ones in most cases, including the market, value and momentum. Cederburg et al. (2020) then showed that the alphas came mostly from in-sample combinations of the scaled and the unscaled factor, and that a real-time version usually lost. Harvey et al. (2018) found that volatility targeting raised the Sharpe ratio of equities and credit, but not of bonds, currencies or commodities, while it cut the left tail in every asset class.

Spot cryptocurrencies are a natural test of the idea. Their volatility swings over a wide range (Table 4), from below 40% a year in quiet quarters to above 100% in crashes. Their history is short, and it holds four boom and bust cycles. Most published work on volatility management uses equity factors with long histories. So it leaves open whether the rule helps an asset whose costs are high, and whose volatility is three to four times that of equities. Bitcoin's volatility is 66.6% here, against 18.6% for SPY in the [SPY paper](../volatility-managed-spy/README.md).

This paper reports the evidence on one strategy of this repository, [`crypto-vol-managed`](https://open-familyoffice.com/strategies/crypto-vol-managed.html). The strategy's recorded backtest gives it the verdict "paper trade", the verdict that the evaluation protocol gives to a strategy that may run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test and what paper trading must show before any capital goes in. This paper is that record.

The contributions are:

- A replication of the recorded backtest through the harness's own simulation, day by day, and a decomposition of its result into the inverse-volatility weights, the volatility target and the costs.
- Five nulls that hold the same coins without the target, or at the same mean exposure with no timing. Against these nulls, the rule's Sharpe ratio is within 0.14 of every one, and only its drawdown is clearly smaller than that of the fully invested nulls.
- A direct test of the mechanism on 43 quarters: trailing volatility predicts the next quarter's volatility, and does not predict its return.
- A measure of the costs in Sharpe-ratio units, which showed that the harness's trading-speed warning overstated them by about 27 times for a strategy whose capital compounds. #1873 fixed the check.
- Results by crypto cycle, by half of the sample and over 25 parameter pairs, and the length of paper trade that the measured Sharpe ratio implies.

The paper bears on research question 10 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks whether volatility scaling beats holding the asset after costs.

## Related work

Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) scale each factor's monthly excess return by $c/\hat\sigma^2_t$, where $\hat\sigma^2_t$ is the previous month's realised variance. Their 2016 working paper (NBER w22208) regresses the managed US market on the unmanaged one, from 1926 to 2015. It reports an annualised alpha of 4.86% with a standard error of 1.56%, and a beta of 0.61. Their argument is that variance is predictable while the mean return is not, so that the managed factor takes more risk when the reward per unit of risk is higher. The rule in this paper differs from theirs in four ways. It targets volatility, not variance. It never levers up. It rebalances quarterly, not monthly. And it runs on two coins whose history starts after their sample ends.

Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) test 103 strategies, with samples that start in 1926 or later and end in 2016. Scaled strategies beat the unscaled ones on the Sharpe ratio in 53 cases and lose in 50. For the US market, the scaled Sharpe ratio is 0.51 against 0.42, with a $p$-value of 0.30 for the difference. They trace the positive spanning alphas to combinations of the scaled and unscaled factor with weights set on the whole sample, and find that the combinations built in real time mostly fail. Their result is the reason that this paper compares the rule with exposure-matched nulls, and not only with the coins held in full.

Harvey et al. (2018, [review](../../docs/literature/impact-of-volatility-targeting.md)) scale each asset to a constant volatility, with a daily estimate that uses only returns up to two days before. On US equities from 1927 to 2017, the Sharpe ratio after costs rises from 0.40 to 0.49, and the mean of the worst 1% of months falls from $-11.4\%$ to $-9.0\%$. They explain the gain for risk assets with the leverage effect: volatility rises after losses, so the scaled position falls after losses, which acts like momentum. They report no gain for bonds, currencies or commodities. Crypto is not in their sample.

Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)) show that three factors, the crypto market, size and momentum, price the cross-section of weekly coin returns from 2014 to 2018. In their 2019 working paper, the coin market index has a weekly standard deviation of 0.117, close to Bitcoin's 0.114. That is a yearly volatility of about 84%, which shows how far crypto risk sits above that of equities. The strategy's thesis also names Liu and Tsyvinski (2021) for the risk and return of cryptocurrencies. That paper's review is still open (#1158), so this paper does not rest any claim on it.

Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find that a third of the coins traded from 2014 to 2021 left the market, most at a total loss. A sample of survivors overstates the equal-weighted crypto return by 62% a year, but the value-weighted return by under 1%. Bitcoin and Ether are the two largest survivors, so this test has the bias of a choice made with hindsight, even though the bias in a value-weighted index is small.

The repository's evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). Two earlier papers of this project bear on this one. [Volatility scaling of SPY](../volatility-managed-spy/README.md) found that none of 12 variants reached the verdict "paper trade" against SPY held. They failed on the mean excess return after costs, margin and UK tax. Its capped rules cut drawdowns while their Sharpe gains stayed within one standard error, and 11 of 12 variants trailed an exposure-matched SPY portfolio. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is the strategy's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. Crypto trades every day, so a year has 365 daily periods. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times $\sqrt{365}$. Its standard error is Lo's (2002) error for independent, normal returns, $\sqrt{(1 + SR^2/2)/T}$ for a daily ratio $SR$ over $T$ days, times $\sqrt{365}$. The *Sortino ratio* uses a target return of zero. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. The *Calmar ratio* is the yearly return over the maximum drawdown. The *CVaR* is the mean of the worst 5% of daily returns. *Turnover* is the mean of each rebalance's summed absolute weight changes. *Gross exposure* is the sum of the absolute weights in the coins on a day. The rest of the capital earns the bill rate.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs, among other checks, a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return after costs and UK tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle. *Survivorship bias* is a sample that keeps only assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data. The DSR allows for it by counting the trials. *In-sample* data is the data that the rule's source had. *Out-of-sample* data came later.

**The rule.** The strategy holds spot Bitcoin (`BTC-USD`) and Ether (`ETH-USD`), long only, and acts at the first day of each calendar quarter. On that day, each coin's weight is in proportion to $1/\sigma_i$, the standard deviation of its daily returns over the past 90 days, and the weights sum to 1. Then the rule scales the book by

$$
s = \min\left(1, \frac{0.40}{\sigma_B}\right),
$$

where $\sigma_B$ is the yearly volatility of the weighted book over the same 90 days. So the rule holds less crypto when the book's recent volatility is above 40%, and never holds more than its capital. The rest earns the bill rate. Before Ether trades on Coinbase in May 2016, the book holds Bitcoin alone. The strategy's thesis set the window and the target before any test, as a quarter of 24-hour trading and about half of crypto's unconditional volatility. This is the only parameter pair that the repository records for the strategy, so its family has one trial.

**Data, venue and costs.** The prices are daily closes of `BTC-USD` and `ETH-USD` from Coinbase Exchange, a regulated venue that holds New York's BitLicense ([review](../../docs/literature/crypto-wash-trading.md)), from July 2015 (Bitcoin) and May 2016 (Ether) to 2 December 2026. The backtest runs from 2 January 2016 to 2 December 2026, 3,988 days. Each fill pays the fee of Coinbase Advanced's US Intro tier, 0.5% of the fill's value for a maker and 0.9% for a taker, and half of a spread that the harness estimates each month from the bars' high-low range. The median spread estimate is 0.99% for Bitcoin and 1.42% for Ether. The tax regime is the United Kingdom's, with open positions not sold at the end. The harness reads each series as the market knew it at each time, so no day uses a later revision.

**The replication.** The script `scripts/cryptovol_experiments.py` rebuilds the strategy's market, its policy and its simulation with the harness's own functions. Its net daily returns match the recorded backtest to within $10^{-6}$ on every one of the 3,988 days, which is the rounding of the record. The gross runs then take away the spread or the fee, or both, from the same market. So the comparisons in this paper are of the same rule, on the same days, under the same costs.

**The nulls.** A null holds the same coins without some part of the rule. Each null runs through the same simulation and pays the same costs.

- *BTC held:* Bitcoin bought on the first day and held.
- *1/N:* equal weights in the coins listed, rebalanced each quarter.
- *The inverse-volatility book:* the rule's weights with no target, so fully invested.
- *1/N at 77%* and *the book at 77%:* the same two portfolios scaled to a constant gross exposure of 76.5%, the rule's mean, with the rest in bills.

The two exposure-matched nulls answer the question of Cederburg et al. (2020) for this rule: does timing the exposure add anything over holding less crypto all the time? The test of the timing is a regression of the rule's daily excess return on that of a null,

$$
r^{\text{rule}}_t - r^f_t = \alpha + \beta\,(r^{\text{null}}_t - r^f_t) + \varepsilon_t,
$$

with Newey–West standard errors at 10 lags (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)). A positive $\alpha$ is return that the null's exposure does not explain. It is the spanning test of Moreira and Muir (2017), on daily data.

**The parameter grid.** To show how much the result depends on the window and the target, we run the rule with five windows (30, 60, 90, 180 and 365 days) and five targets (30%, 40%, 50%, 60% and 80%). These 25 runs are a diagnostic. They are not recorded in the trial ledger, they do not change the strategy, and the verdict reads only the registered pair.

**Figures.** Figure 1 moves: it builds the wealth and drawdown paths up one year at a time, because the argument is about when the rule falls less, in time order.

## Does the rule pass the harness?

The recorded backtest gives the strategy the verdict "paper trade" (Table 1). The DSR is 1.000 over one trial, StepM rejects a zero alpha at a 10% family-wise error, and the mean excess return over bills after costs and UK tax is 0.147% a day. Every one of the 3,988 days falls after 31 December 2015, the end of Moreira and Muir's sample, so the whole test is out-of-sample for its source. The harness catches its planted look-ahead oracle.

**Table 1.** The recorded backtest's gates and warnings (`backtests/crypto-vol-managed.json`, run on 2026-12-03). A warning does not change the verdict.

| Check | Result | Note |
| --- | --- | --- |
| Look-ahead oracle | pass | the harness caught the planted oracle |
| Deflated Sharpe ratio | pass | 1.000 against 0.95, over 1 trial |
| StepM on alpha | pass | rejects zero at a 10% family-wise error |
| Excess after costs and tax | pass | +0.147% a day over bills |
| Position | pass | mean gross exposure 76.5% |
| After the source | pass | 3,988 days after Moreira and Muir's 2015 sample end |
| Crisis windows | warning | covers the Covid crash, not 1998 or 2008 |
| Trading speed | warning | 63% of the Sharpe ratio before costs, 2% after the fix in #1873 (see Section "What do costs take?") |
| Tail exponent | warning | lower tail exponent 2.66 $\pm$ 0.19, below 4 |
| Competitor | warning | mean excess over BTC held is $-0.030\%$ a day |
| Bad ticks | warning | 73 daily moves above 4 trailing standard deviations |

Three warnings matter for what follows. The tail exponent of 2.66 says that daily losses have fat tails, so the standard errors that assume finite kurtosis may be too small. The competitor warning says that the rule's mean daily excess is below that of Bitcoin held, which is the expected price of holding 23% less crypto on average. The trading-speed warning is the subject of a later section, because it is wrong for this strategy. The bad ticks are large real moves, such as the 39% fall of Bitcoin on 12 March 2020, and not data errors.

## Does the rule beat holding the coins?

Over the 3,988 days, the rule turns 1 into 169 net of costs. Quarterly 1/N turns 1 into 355, and Bitcoin held turns it into 133 (Figure 1). The rule's yearly return is 59.9%, against 71.2% for 1/N and 56.5% for Bitcoin (Table 2). Its volatility is 53.0%, against 74.2% and 66.6%, so the target cuts 26% of the unscaled book's 71.6%, and the rule's realised volatility is above the 40% target because the rule sets the scale once a quarter.

![The rule ends with less wealth than 1/N, but its worst fall is 69%, not 88%, and its Sharpe ratio is about the same.](media/wealth.svg)

**Figure 1.** Wealth of 1 on a log scale (top) and the fall from the last peak (bottom), net of costs, one point a week. The rule is blue, quarterly 1/N in Bitcoin and Ether is orange, and Bitcoin held is grey. The paths build up one year at a time, and the last frame holds the whole sample. A label at each path's end gives its final wealth.

**Table 2.** Each run's measures, 2016-01-02 to 2026-12-02, 3,988 days, net of costs. Sharpe ratios are over bills, with Lo's standard errors. Drawdowns have bootstrap standard errors.

| Run | Yearly return | Volatility | Sharpe ratio | Sortino ratio | Maximum drawdown | Calmar ratio | CVaR, 5% daily | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BTC held | 56.5% | 66.6% | 0.97 $\pm$ 0.30 | 1.50 | 83.8% $\pm$ 10.3% | 0.67 | $-8.04\%$ | 100% |
| 1/N | 71.2% | 74.2% | 1.07 $\pm$ 0.30 | 1.64 | 88.0% $\pm$ 9.2% | 0.81 | $-8.82\%$ | 100% |
| Inverse-volatility book | 67.9% | 71.6% | 1.05 $\pm$ 0.30 | 1.60 | 87.0% $\pm$ 9.5% | 0.78 | $-8.60\%$ | 100% |
| 1/N at 77% | 64.3% | 58.5% | 1.10 $\pm$ 0.30 | 1.71 | 77.7% $\pm$ 10.7% | 0.83 | $-6.91\%$ | 77.7% |
| Book at 77% | 61.5% | 56.3% | 1.09 $\pm$ 0.30 | 1.68 | 76.4% $\pm$ 10.8% | 0.80 | $-6.74\%$ | 77.7% |
| **Rule** | **59.9%** | **53.0%** | **1.11 $\pm$ 0.30** | **1.72** | **69.0% $\pm$ 10.9%** | **0.87** | $\mathbf{-6.24\%}$ | **76.5%** |

The rule has the highest Sharpe, Sortino and Calmar ratios of the six runs, but the margins are small (Figure 2). Its Sharpe ratio of 1.11 is 0.04 above 1/N's and 0.14 above Bitcoin's, and each standard error is 0.30. Its maximum drawdown of 69.0% is 19 points below 1/N's 88.0% and 15 points below Bitcoin's 83.8%. These gaps are larger than the drawdowns' standard errors of about 10 points, but the standard errors of the drawdowns are not independent, because the runs fall in the same crashes. Magdon-Ismail and Atiya (2004, [review](../../docs/literature/maximum-drawdown.md)) show that the expected maximum drawdown depends on the mean, the volatility and the length of the record. All runs here share the length, so the drawdowns differ mostly through the volatility, which the target lowers.

![Every null's Sharpe ratio is within 0.14 of the rule's, and holding 77% in 1/N gives 54% of the rule's smaller drawdown.](media/compare.svg)

**Figure 2.** The rule beside its five nulls. Left: the Sharpe ratio over bills, net of costs, with $\pm 1.96$ standard errors. Right: the maximum drawdown with $\pm 1.96$ bootstrap standard errors. The rule is blue, 1/N orange, the other nulls grey.

## Is the gain timing, or only less exposure?

A rule that holds 77% in crypto on average will fall less than one that holds 100%, whether or not it times its exposure. The exposure-matched nulls separate the two parts. 1/N at a constant 77% falls 77.7% at its worst, against 88.0% for 1/N in full and 69.0% for the rule (Table 2). So a constant lower exposure gives 10.3 of the 19.0 points of drawdown that the rule saves, or 54%, and the timing gives the rest. On the Sharpe ratio, the exposure-matched nulls earn 1.10 and 1.09, against the rule's 1.11. Scaling a portfolio by a constant does not change its Sharpe ratio over bills, as Moreira and Muir (2017) also note for their constant $c$. So these small gaps come from the quarterly rebalancing.

The spanning regressions give the same answer (Table 3). On its own unscaled book, the rule's net alpha is 4.5% a year with a standard error of 3.8%, a t-statistic of 1.19. Before costs, it is 5.0% with a t-statistic of 1.31. On 1/N, the alpha is 4.2% with a t-statistic of 1.03. None of the three is significant at the 5% level. Moreira and Muir's 4.86% for the US market is not a like-for-like comparison, because their alpha is at a leverage set on the whole sample. Here the error is more than twice theirs, and 11 years is a short sample.

**Table 3.** Spanning regressions of the rule's daily excess return on a null's, 3,988 days, with Newey–West standard errors at 10 lags. The alpha is yearly.

| Rule | Null | Alpha | Standard error | t-statistic | Beta | $R^2$ |
| --- | --- | --- | --- | --- | --- | --- |
| Before costs | Book before costs | 5.0% | 3.8% | 1.31 | 0.72 | 0.94 |
| Net | Book, net | 4.5% | 3.8% | 1.19 | 0.72 | 0.94 |
| Net | 1/N, net | 4.2% | 4.1% | 1.03 | 0.69 | 0.93 |

So the rule's case rests on its drawdown, not on its Sharpe ratio. About half of the drawdown it saves would come from holding less crypto at all times, which needs no rule. The other half comes from the timing, and it is the part that the paper trade must accept.

## Does trailing volatility predict the next quarter?

The mechanism of Moreira and Muir (2017) has two parts: volatility persists, and the mean return does not rise with it. We test both on the 43 full quarters from 2016Q2 to 2026Q4, using the inverse-volatility book before the target, before costs (Figure 3). At each quarter's start, the trailing 90-day volatility is the volatility that the rule reads.

![A quarter's trailing volatility predicts its volatility (rank correlation 0.61), but not its return (-0.04).](media/quarters.svg)

**Figure 3.** For each of 43 quarters, the inverse-volatility book's trailing 90-day volatility at the quarter's start, against the quarter's realised volatility (left) and its return (right), before costs. The large blue dots are the means of each third of the quarters, sorted by trailing volatility.

The first part holds. The rank correlation of the trailing volatility with the next quarter's volatility is 0.61. In the third of quarters with the lowest trailing volatility, the mean trailing volatility is 46% and the next quarter's is 52%. In the highest third, they are 96% and 81% (Table 4). The second part also holds, in the sense that matters for the rule. The rank correlation of the trailing volatility with the next quarter's return is $-0.04$. The mean quarterly return rises a little from the low third to the high third, from 26% to 31%, but the volatility rises more, so the return per unit of risk falls, from 0.46 to 0.37.

**Table 4.** The 43 quarters in thirds by trailing 90-day volatility of the inverse-volatility book, before costs. The quarterly Sharpe ratio is the mean return over its standard deviation across the third's quarters, not yearly. The exposure is the rule's mean over the third's quarters, after the rebalance at the close of each quarter's first day.

| Third | Quarters | Trailing volatility range | Mean trailing volatility | Next volatility | Mean return | Median return | Quarterly Sharpe ratio | Rising quarters | Rule's exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Low | 15 | 31%–58% | 46% | 52% | 26.0% | 26.4% | 0.46 | 60% | 95% |
| Middle | 14 | 59%–73% | 64% | 70% | 29.3% | 4.6% | 0.43 | 50% | 76% |
| High | 14 | 74%–127% | 96% | 81% | 31.3% | 5.9% | 0.37 | 57% | 54% |

The fall in the return per unit of risk is small. With 14 or 15 quarters in each third, it is well within the noise. The medians tell a more useful story: the median quarter in the low third rose 26.4%, while the medians of the other two thirds were 4.6% and 5.9%. The mean of the high third rests on two very large quarters, the second and the fourth of 2017, which give 98% of the third's summed return. The rule holds 58% and 42% in those quarters, so it keeps about half of their gain. This is why the rule's return is only 11 points a year below 1/N's, although its volatility is 21 points lower.

## What do costs take?

The rule trades four times a year. Its turnover is small, but Coinbase's fees for a small account and the spread estimated from the daily range are large. Over the 3,988 days, costs take 1.49% a year from the return. The yearly Sharpe ratio over bills is 1.137 before costs and 1.109 after them, so costs take 2.3% of it. The daily costs sum to 2.4% of the summed gross returns: 1.25 points from the fees and 1.13 points from the spreads.

The harness's trading-speed check reported instead that costs take 63% of the Sharpe ratio before costs, above the harness's limit of one third (#391, from Carver's trading speed limit, [review](../../docs/literature/advanced-futures-trading-strategies.md)) (Table 1). The check divided the total cost in currency by the starting capital, and compared it with the sum of the daily returns. The capital grows 169 times over the sample, so the costs in currency grow with it, while the summed returns do not compound. The total cost is 11.4 times the starting capital, although each day's cost is a small share of that day's capital. So the check's 63% is about 27 times the 2.3% that the two Sharpe ratios give. The check was wrong for any strategy whose capital grows many times. Issue #1873 fixed it: the check now sums each period's cost as a share of that period's capital, and reports that costs take 2% of the Sharpe ratio before costs, within the limit. The fix did not change the verdict, because the check is a warning.

The cost estimate itself is likely too high for Bitcoin. A median spread of 0.99% is a range estimate from daily bars, and the quoted spread on Coinbase's main Bitcoin book is far smaller. The strategy records a wanted dataset of quoted spreads, which would replace the range estimate. At a cost share of 2.3%, however, the result does not depend on it.

## Do the results hold across cycles and halves?

The sample has four crypto cycles and part of a fifth (Table 5). In the two bear markets, 2018–2019 and 2022–2023, the rule lost 26.8% and gained 9.8%, while 1/N lost 67.9% and 23.5%. In the two bull markets, 2016–2017 and 2020–2021, the rule gained less than 1/N: 27.6 times its capital against 92.5 times, and 7.1 times against 14.6 times. In 2024–2026, the rule and 1/N both gained 7%, Bitcoin held gained 39%, and bills gained 13.5%.

**Table 5.** Total return and maximum drawdown by crypto cycle, net of costs. The last cycle ends on 2 December 2026.

| Cycle | Rule | Rule drawdown | 1/N | 1/N drawdown | BTC held | BTC drawdown | Bills |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2016–2017 | +2,657% | 35.5% | +9,150% | 50.8% | +3,032% | 36.3% | +1.3% |
| 2018–2019 | $-26.8\%$ | 69.0% | $-67.9\%$ | 88.0% | $-48.3\%$ | 81.4% | +4.1% |
| 2020–2021 | +612% | 50.5% | +1,360% | 58.2% | +545% | 53.2% | +0.4% |
| 2022–2023 | +9.8% | 49.0% | $-23.5\%$ | 68.6% | $-8.5\%$ | 67.0% | +7.4% |
| 2024–2026 | +7.1% | 55.6% | +7.0% | 60.6% | +39.2% | 53.1% | +13.5% |

The two halves of the sample differ more than the rule and its nulls do. From 2016 to 2020, the rule's Sharpe ratio over bills is 1.71 and 1/N's is 1.60. From 2021 to 2026, they are 0.51 and 0.50. So the Sharpe ratio of crypto itself fell by two thirds, and the rule's gap over 1/N stayed small in both halves. The rule's drawdown in the second half, 58.7%, is again well below 1/N's 76.5% and Bitcoin's 76.7%. The whole sample's Sharpe ratio of 1.11 is thus a mean of a very strong first half and a weak second half, and the second half is the better guide to the near future.

## How much do the parameters matter?

The registered window of 90 days and target of 40% are not the best of the 25 pairs in the grid, and not the worst (Figure 4). The Sharpe ratio over bills runs from 0.88 to 1.18, and the registered pair's 1.11 ranks eighth. A lower target gives a smaller drawdown in every row: at a 30% target, the drawdown is 51% to 57%, and at 80% it is 83% to 87%. A one-year window is the worst in every column, which suggests that a year of history reacts too slowly to crypto's volatility. The windows from 30 to 180 days give Sharpe ratios within 0.2 of each other.

![Across 25 windows and targets the Sharpe ratio stays between 0.88 and 1.18, and a lower target trades return for a smaller drawdown.](media/grid.svg)

**Figure 4.** The net Sharpe ratio over bills (upper number) and maximum drawdown (lower) of the rule with each of five trailing windows and five volatility targets. The ringed cell is the registered rule. Darker cells have a higher Sharpe ratio. The grid is a diagnostic, not trials, and the verdict reads only the registered cell.

The grid does not support a search for a better pair. The best cell, a 180-day window with a 30% target, beats the registered one by 0.08 in the Sharpe ratio, a quarter of one standard error. A rule chosen from the grid would need its 25 trials counted in the DSR. The grid does show that the result is not an accident of one pair: every pair with a window of 180 days or less earns a Sharpe ratio from 0.99 to 1.18, and every one cuts the drawdown below 1/N's.

## What do the Fama–French factors explain?

We fit the rule's daily excess return over bills on the Fama–French five factors plus momentum (#1842). A weekend's return joins the next Monday's, because the factors have weekdays only. Over 2,701 such days, the factors explain 9% of the variance. The rule loads 0.71 ($\pm$ 0.13) on the US stock market, 0.27 ($\pm$ 0.11) on size and −0.54 ($\pm$ 0.13) on profitability. Its alpha after the factors is +55.7% a year ($\pm$ 16.4%, t 3.4). Carhart's four factors give +54.4% (t 3.3). So US stock factors don't explain the rule's return. That says only that the rule is not a US equity tilt. It doesn't say which crypto premium the rule earns, which needs crypto factors (#1919).

## Discussion

The rule does what volatility management does in the equity literature, and no more. Crypto volatility is persistent from quarter to quarter, and the return does not rise to match it. A rule that holds less in volatile quarters therefore falls less in crashes. On this sample, however, the gain in the Sharpe ratio over 1/N is 0.04, about one seventh of a standard error, and about half of the drawdown it saves would come from holding less crypto at a constant weight. This agrees with Cederburg et al. (2020), who found that scaling alone raises the Sharpe ratio about as often as it lowers it. It also agrees with the SPY paper of this project, in which capped rules cut drawdowns while their Sharpe gains stayed inside one standard error.

**The claim and who loses.** The claim is not that the rule earns more than crypto held. It is that it earns about the same return per unit of risk with a smaller worst loss. The investors on the other side are those who hold or add to crypto exposure after it becomes volatile, often with leverage. When such holders must sell in a crash, the rule has already cut its exposure at the quarter's start. The rule does not need anyone to lose for it to work, however. If the return per unit of risk is the same in calm and volatile quarters, the rule loses nothing by its timing. It still has a smaller drawdown, because it holds less.

**What could make it fail.** Four things could break it. First, the mechanism could weaken. If crypto's volatility became less persistent, for example as exchange-traded funds bring in slower money, the rule would scale by a volatility that no longer forecasts the next quarter. Second, the high-volatility quarters could become the best ones, as they were in 2017 and 2020. The rule holds 54% in them on average, so a market whose gains come mostly in volatile bursts would cost it return without a matching gain in drawdown. Third, a crash inside one quarter is out of the rule's reach. The rule acts only four times a year, so a crash in the middle of a calm quarter, such as March 2020, hits it at full weight. Fourth, capacity and crowding are small risks: Bitcoin and Ether are the two most liquid coins, and four rebalances a year at the sizes of a family office do not move them. A change in the rules for crypto, such as a ban on a venue or a tax change, is a larger risk than crowding.

**What would refute it.** The paper trade refutes the claim if the rule's drawdown in a crypto bear market is not clearly smaller than that of 1/N at the same mean exposure. It is also refuted if trailing volatility stops predicting the next quarter's volatility, which the paper trade can measure each quarter. A Sharpe ratio below that of 1/N in full would not alone refute it, because the measured gap is far inside the noise.

**What paper trading must show.** The paper-trading-length paper of this project gives the set length of a forward test as $6.18/S^2$ years, for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the measured 1.11, that is 5.0 years. At half of it, 0.554, close to the 0.51 of the last six years, it is 20.1 years. The same paper finds that a sequential test decides earlier, with a median of 3.3 to 3.6 years at $S = 1$, but that both rules find only 34% to 41% of edges that are half as large as planned. So the paper trade is unlikely to settle the Sharpe ratio in a useful time. It can settle the drawdown claim faster, because a bear market tests it directly. The paper trade should run until it sees at least one quarter of trailing volatility above 75%, the high third of Table 4, and at least one fall of 1/N of more than 50%. It should also track the rule against 1/N at the same mean exposure, since that null is what the timing must beat.

## Limitations

- **Two survivors.** Bitcoin and Ether were chosen in 2026, knowing that they are the two largest coins. The value-weighted survivorship bias of Ammann et al. (2022) is under 1% a year, but a choice of two coins is not an index.
- **One short sample.** Eleven years hold four cycles, and the first half's Sharpe ratio is more than three times the second's. Every standard error in this paper assumes that the sample is typical of the future, which it may not be.
- **Fat tails.** The lower tail exponent is 2.66, so the Sharpe ratio's standard error from Lo (2002), which assumes normal and independent returns, is likely too small.
- **Estimated spreads.** The spreads are range estimates from daily bars, which likely overstate Bitcoin's cost. The fees are those of Coinbase's lowest tier. A larger account would pay less.
- **US equity factors only.** The factor fit uses US stock factors (#1842). Crypto factors, such as a market and a momentum factor of the coins, are open (#1919).
- **A past-only regime model doesn't help.** In [the regime study](../../docs/analyses/regimes-for-strategies.md) (#1532), a gate on the two calmest market conditions cuts the Sharpe ratio from 1.07 to 0.52 over 2016–2026. Sizing by the probability of the calmest condition cuts it to 0.12. A 10% volatility target leaves it at 1.07. Neither regime variant passes the study's paired test against that target, so the strategy stays as it is.
- **No crisis before 2016.** The sample has the Covid crash, but neither the 2008 financial crisis nor earlier ones. Crypto did not trade on a regulated venue then.

## Conclusion

Quarterly volatility targeting of Bitcoin and Ether passes this repository's harness with the verdict "paper trade", on 11 years of data that all fall after its source's sample. Its gain is a smaller drawdown, 69.0% against 88.0% for equal weights, and not a higher Sharpe ratio: the rule's 1.11 is within 0.14 of every null's, and its timing alpha has a t-statistic of 1.19. About half of the drawdown it saves would come from holding less crypto at all times. Trailing volatility predicts the next quarter's volatility and not its return, as the theory needs, and costs take only 2.3% of the Sharpe ratio. The paper trade should judge the drawdown claim against an exposure-matched null, because the Sharpe ratio would need 5 to 20 years to accept.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Liu, Y., & Tsyvinski, A. (2021). *Risks and returns of cryptocurrency*. The Review of Financial Studies, 34(6), 2689–2727. [doi.org/10.1093/rfs/hhaa113](https://doi.org/10.1093/rfs/hhaa113).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Magdon-Ismail, M., & Atiya, A. F. (2004). *Maximum drawdown*. Risk, 17(10). [SSRN 874069](https://ssrn.com/abstract=874069).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls Coinbase's `BTC-USD` and `ETH-USD` bars and FRED's `DTB3` into the local store, and records the run. The experiments then rebuild the run from the same store, check it against the record, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py crypto-vol-managed
uv run python scripts/cryptovol_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_cryptovol.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt net run differs from `backtests/crypto-vol-managed.json` by more than $10^{-6}$ on any day. The bootstrap uses seed 0. The code is in [`scripts/cryptovol_model.py`](../../scripts/cryptovol_model.py), [`scripts/cryptovol_experiments.py`](../../scripts/cryptovol_experiments.py) and [`scripts/cryptovol_figures.py`](../../scripts/cryptovol_figures.py), and the results are in [`results.jsonl`](results.jsonl).

### Appendix B: The parameter grid

**Table 6.** Each grid cell's net Sharpe ratio over bills, yearly return, maximum drawdown and mean gross exposure. The registered cell is in bold.

| Window | Target | Sharpe ratio | Yearly return | Maximum drawdown | Mean exposure |
| --- | --- | --- | --- | --- | --- |
| 30 days | 30% | 1.11 | 52.7% | 54.1% | 63.7% |
| 30 days | 40% | 1.05 | 55.6% | 64.5% | 77.0% |
| 30 days | 50% | 0.99 | 54.8% | 76.0% | 86.4% |
| 30 days | 60% | 0.99 | 57.8% | 78.4% | 92.3% |
| 30 days | 80% | 1.02 | 63.1% | 82.8% | 97.8% |
| 60 days | 30% | 1.17 | 54.5% | 54.1% | 60.4% |
| 60 days | 40% | 1.11 | 59.8% | 66.2% | 75.8% |
| 60 days | 50% | 1.07 | 62.9% | 76.0% | 86.7% |
| 60 days | 60% | 1.03 | 62.2% | 81.6% | 93.4% |
| 60 days | 80% | 1.03 | 64.0% | 86.2% | 98.4% |
| 90 days | 30% | 1.15 | 52.9% | 56.8% | 60.7% |
| **90 days** | **40%** | **1.11** | **59.9%** | **69.0%** | **76.5%** |
| 90 days | 50% | 1.08 | 64.6% | 78.6% | 88.2% |
| 90 days | 60% | 1.03 | 62.1% | 84.1% | 94.4% |
| 90 days | 80% | 1.03 | 64.3% | 87.1% | 98.9% |
| 180 days | 30% | 1.18 | 53.2% | 51.7% | 57.8% |
| 180 days | 40% | 1.14 | 61.5% | 62.6% | 73.8% |
| 180 days | 50% | 1.13 | 67.9% | 71.9% | 85.3% |
| 180 days | 60% | 1.08 | 67.7% | 79.9% | 91.9% |
| 180 days | 80% | 1.08 | 70.1% | 86.0% | 97.1% |
| 365 days | 30% | 0.95 | 37.0% | 51.1% | 53.1% |
| 365 days | 40% | 0.94 | 43.9% | 61.5% | 69.2% |
| 365 days | 50% | 0.94 | 48.5% | 70.1% | 79.8% |
| 365 days | 60% | 0.92 | 49.6% | 77.4% | 87.0% |
| 365 days | 80% | 0.88 | 47.3% | 87.0% | 92.9% |

Table 6 gives the numbers behind Figure 4.

## Addenda

### 2026-12-11

**The volatility target now counts 365 days a year (#2401, #2415).** The harness used to annualise the 40% target as if crypto traded on weekdays only. So the rule's daily target was too high, and it held more of the coins than its rule says. #2401 counts 365 days a year for a series that trades every day. We reran the backtest and `scripts/cryptovol_experiments.py` on 2026-12-11. The rebuilt net run matches the new record to within $10^{-6}$ on every day. The rerun also adds the days up to 10 December 2026, so the sample now has 3,996 days. `results.jsonl` and Figures 1 to 4 now give the rerun. The tables and the text above give the run of 2026-12-03.

| | Before #2401 | After #2401 |
| --- | --- | --- |
| Mean exposure | 77% | 66% |
| Sharpe ratio over bills | 1.11 $\pm$ 0.30 | 1.10 $\pm$ 0.30 |
| Yearly return | 59.9% | 53.1% |
| Maximum drawdown | 69.0% | 61.0% |
| DSR | 1.000 over 1 trial | 0.998 over 6 trials |
| 1/N: Sharpe ratio, drawdown | 1.07, 88.0% | 1.04, 88.0% |
| 1/N at the rule's mean exposure: Sharpe ratio, drawdown | 1.10, 77.7% | 1.10, 71.7% |
| Timing alpha over the unscaled book | 4.5% a year, $t = 1.19$ | 5.2% a year, $t = 1.34$ |
| Rank correlation of trailing volatility with the next quarter's volatility, return | 0.61, $-0.04$ | 0.60, $-0.04$ |
| Share of the Sharpe ratio that costs take | 2.3% | 2.5% |
| Years of paper trade at the measured Sharpe ratio, at half of it | 5.0, 20.1 | 5.1, 20.5 |

The DSR is lower because the family now counts six trials, not because of the fix. The verdict is still "paper trade".

**No conclusion changes.** The gain is still a smaller drawdown and not a higher Sharpe ratio. The rule's Sharpe ratio is now 0.06 above that of 1/N, and within 0.16 of every null's, which is less than one standard error. The timing alpha is still not significant. With the fixed target, the rule holds less, so it saves more of the drawdown of 1/N: 27.0 points, not 19.0. Holding 1/N at the rule's mean exposure saves 16.3 of these points, which is about 60% of the saving, not about half. So most of the saving still comes from holding less crypto at all times. In the high third of quarters by trailing volatility, the rule now holds 45% on average, not 54%. The paper trade must still judge the drawdown claim against 1/N at the same mean exposure.

**Table 4's exposure column gave each quarter the last quarter's exposure (#2506).** The harness rebalances at the close of a quarter's first day, so the book held over that day is still the last quarter's. `scripts/cryptovol_experiments.py` read the exposure on that day. It now reads the exposure after the rebalance, as the paper on `crypto-vol-managed-variance` does (#2501). We reran the script on the run of 2026-12-03 and on the run after #2401. Table 4 and the text above now give the exposures after the rebalance in the run of 2026-12-03, and `results.jsonl` gives those of the run after #2401. Nothing else in either run changes.

| Third by trailing volatility | Before #2401, first table | Before #2401, after the rebalance | After #2401, after the rebalance |
| --- | --- | --- | --- |
| Low | 88% | 95% | 85% |
| Middle | 72% | 76% | 63% |
| High | 66% | 54% | 45% |

The new exposures are close to $\min(1, \text{target}/\sigma)$ at each third's mean trailing volatility $\sigma$. The rule now cuts its exposure more steeply from the low to the high third than the first table showed. So it keeps less of the gain of the most volatile quarters, about half and not two thirds. The rule's return, Sharpe ratio and drawdown do not change, so no conclusion changes.
