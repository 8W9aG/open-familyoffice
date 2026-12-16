# Scaling Bitcoin and Ether by Variance Took Less Risk, Not Better Risk

A volatility-managed portfolio can hold less of an asset in inverse proportion to its recent variance, as Moreira and Muir propose, or to its recent volatility. We test that change on a quarterly book of spot Bitcoin and Ether from 2016 to 2026, net of Coinbase fees and spreads. The variance scale earns 40.9% a year with a Sharpe ratio over bills of 1.10 $\pm$ 0.30 and a 53.1% maximum drawdown. Its parent, the same book scaled by volatility, earns 1.11 with a 61.0% drawdown. The repository's harness gives the variance rule the verdict "paper trade", with a deflated Sharpe ratio of 0.998 over five trials of its family. But the variance rule holds less crypto than its parent, 47% against 66% on average. The parent held at that same exposure has the same volatility, 34.5%, a Sharpe ratio of 1.135 and a drawdown of 47.1%. So at the same risk, the variance scale is slightly worse on both measures, and its strategy's thesis is refuted. The quarters show why. The calmest third of quarters paid 0.48 per unit of risk, against 0.38 in the most volatile third, but the variance scale put 63% of its risk into that calm third. A paper trade cannot tell the two scales apart: the measured gap would need about 267 years to test.

**Status:** Preprint. Work left: #1919 (crypto factors).

## Note of 16 December 2026

From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 53.1%. Its benchmark is cash, so there is no volatility to target, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Introduction

Volatility clusters in equity factors (Moreira & Muir, 2017) and in crypto: in the parent's paper, a quarter's trailing volatility has a rank correlation of 0.61 with the next quarter's. A quarter of large price moves is usually followed by another. Moreira and Muir (2017) turned this into a rule: hold a factor in inverse proportion to its recent variance. Their stated reason is that recent volatility predicts future volatility and barely predicts the return. In our reading, which is our step and not theirs, this is the mean-variance weight, the expected return over the variance. If the expected return does not change when volatility rises, the weight should fall with the variance. A rule that scales by volatility instead, as volatility targeting does, then cuts too little when risk rises.

Few of the studies of timing that this paper cites test the choice between the two scales on its own. Moreira and Muir compare the scaled factor with the unscaled one. Cederburg et al. (2020) and Harvey et al. (2018) do the same, for the variance scale and for the volatility scale. A comparison of the two scales at the same risk answers a narrower question: if a book must hold less in volatile quarters, by how much less? The answer depends on how the return per unit of risk changes with volatility. A rule that scales by variance bets that this return falls in proportion to the volatility. A rule that scales by volatility bets that it stays the same.

This paper reports the evidence on one strategy of this repository, [`crypto-vol-managed-variance`](https://open-familyoffice.com/strategies/crypto-vol-managed-variance.html). It is a revision of [`crypto-vol-managed`](https://open-familyoffice.com/strategies/crypto-vol-managed.html), which the [paper on its parent](../crypto-vol-managed/README.md) describes. The revision changes one thing: the scale is $0.16/\sigma^2$ in place of $0.40/\sigma$. The strategy's recorded backtest gives it the verdict "paper trade". The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test and what paper trading must show before any capital goes in. This paper is that record.

The contributions are:

- A replication of the recorded backtests of the rule and of its parent through the harness's own simulation, day by day.
- A test of the thesis at equal risk. The parent held at the rule's mean exposure has the rule's volatility, and it beats the rule on the Sharpe ratio and on the drawdown.
- A sweep of both scales over six targets, which shows the same order over most of the range of risk.
- A test of the mechanism on 43 quarters. The return per unit of risk falls from calm to volatile quarters, but too little to pay for the risk that the variance scale moves into the calm quarters.
- Results by crypto cycle and by half of the sample, and the length of paper trade that the measured gaps imply.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) scale each factor's monthly excess return by $c/\hat\sigma^2_t$, where $\hat\sigma^2_t$ is the previous month's realised variance from 22 daily returns. They argue that last month's volatility predicts this month's volatility well and barely predicts its return, so that the inverse of the variance raises the Sharpe ratio. Their rule levers up in calm months. The rule tested here differs in three ways: it never holds more than its capital, it rebalances each quarter, and it reads 90 days of returns. Its test window, from 2016, starts after their sample ends in 2015.

Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) test the variance scale on 103 strategies. The scaled strategy has the higher Sharpe ratio in 53 cases and the lower one in 50. For the US market, the scaled Sharpe ratio is 0.51 against 0.42, with a $p$-value of 0.30 for the difference. They trace the large alphas to combinations of the scaled and the unscaled factor with weights set on the whole sample. Their result is the reason that this paper compares the rule with runs at the same exposure, and not only with the coins held in full.

Harvey et al. (2018, [review](../../docs/literature/impact-of-volatility-targeting.md)) scale each asset to a constant volatility. They find a higher Sharpe ratio for equities and credit, and none for bonds, currencies or commodities. They explain the gain in risk assets with the leverage effect: volatility rises after losses, so a scaled position falls after losses. Baur and Dimpfl (2018, [review](../../docs/literature/asymmetric-volatility-cryptocurrencies.md)) find the opposite asymmetry in most large coins: gains raise volatility by more than losses do. For Bitcoin and Ether, the asymmetry is not significant in either direction (the $p$-values of their asymmetry term are 0.90 and 0.64). So in this book, a gain from either scale likely does not come from the leverage effect. It would have to come from the pay per unit of risk in calm and volatile quarters.

Four earlier papers of this project bear on this one. The [paper on the parent](../crypto-vol-managed/README.md) found that its gain over equal weights is a smaller drawdown, not a higher Sharpe ratio. Two later revisions of the parent, a [trend condition](../crypto-vol-managed-trend/README.md) and an [hourly scale](../crypto-vol-managed-hourly/README.md), lost to the parent on the Sharpe ratio. [Volatility scaling of SPY](../volatility-managed-spy/README.md) tested both scales on SPY with a cap of 1. The variance scale had a Sharpe ratio of 0.63 and the volatility scale 0.62, at mean exposures of 83% and 89%. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

The nearest test of the choice itself is cross-sectional. Paleologo (2021, [review](../../docs/literature/advanced-portfolio-management.md)) sizes simulated stock positions by $\kappa\alpha/\sigma$ or by $\kappa\alpha/\sigma^2$, where $\alpha$ is a position's expected return. In his simulations of 100 stocks, the variance rule has a Sharpe ratio of 1.07 against 1.46 for the volatility rule. When the stocks' volatilities spread widely, the variance rule falls to 1.1 against 3.3 for a rule that ignores volatility. Dividing by the variance helps only when the signal already predicts the return per unit of risk. This paper asks the same question across time in one book, rather than across stocks.

The evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). The tests of this paper use the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) and the test of a difference of two Sharpe ratios of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)).

## Method

**Terms.** A day's *excess return* is the strategy's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. Crypto trades every day, so a year has 365 daily periods. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times $\sqrt{365}$. Its standard error is that of Lo (2002) for independent, normal returns. The *Sortino ratio* uses a target return of zero. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. The *Calmar ratio* is the yearly return over the maximum drawdown. The *CVaR* is the mean of the worst 5% of daily returns. *Turnover* is the mean of each rebalance's summed absolute weight changes. *Gross exposure* is the sum of the absolute weights in the coins on a day. The rest of the capital earns the bill rate.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis. This is the protocol's correction for multiple testing. The verdict also needs StepM to reject a zero alpha at a 10% family-wise error, and a positive mean excess return after costs and UK tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle. *Survivorship bias* is a sample that keeps only assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data. *In-sample* data is the data that the rule's source had, and *out-of-sample* data came later.

**The rule.** The strategy holds spot Bitcoin (`BTC-USD`) and Ether (`ETH-USD`), long only, and acts on the first day of each calendar quarter. Each coin's weight is in proportion to $1/\sigma_i$, the standard deviation of its daily returns over the past 90 days, and the weights sum to 1. Then the rule scales the book by

$$
s_{\text{var}} = \min\left(1, \frac{0.16}{\sigma_B^2}\right),
$$

where $\sigma_B$ is the yearly volatility of the weighted book over the same 90 days. The parent scales the same book by

$$
s_{\text{vol}} = \min\left(1, \frac{0.40}{\sigma_B}\right).
$$

The two scales are equal when $\sigma_B$ is 40% or less. Above that, the variance scale cuts harder: at a trailing volatility of 64%, it holds 39% of the book, where the volatility scale holds 62.5%. The strategy's thesis set $0.16 = 0.40^2$ from the parent before any test, so that the change is to the scale's form and not to its level. The thesis claims that the variance scale raises the Sharpe ratio and cuts the drawdown. It names its own refutation in advance: a Sharpe ratio at or below the parent's, or a drawdown not below 61%.

**Trials.** The family `crypto-vol-managed` has five recorded trials: the parent, a 90-day trend condition, a 365-day trend condition, an hourly scale, and this rule. The DSR counts all five. The thesis took its premise from the parent's write-up in the registry, which sorted 47 quarters of 1/N, from 2014, by trailing volatility. That table is in-sample for this rule, and the fifth trial counts it.

**Data, venue and costs.** The prices are daily closes of `BTC-USD` and `ETH-USD` from Coinbase Exchange, a venue that holds New York's BitLicense ([review](../../docs/literature/crypto-wash-trading.md)), from July 2015 (Bitcoin) and May 2016 (Ether). The backtest runs from 2 January 2016 to 9 December 2026, 3,995 days. Before Ether trades on Coinbase, the book holds Bitcoin alone. Each fill pays the fee of Coinbase Advanced's lowest tier and half of a spread that the harness estimates from the bars' high-low range. The tax regime is the United Kingdom's, with open positions not sold at the end. The harness reads each series as the market knew it at each time. The parent's record was rerun on the same day as the rule's, on the same bars, so its numbers here (a 61.0% drawdown and a 66.3% mean exposure) differ from those in its own paper, which used an earlier run.

**The replication.** The script `scripts/cryptovol_variance_experiments.py` rebuilds the market, the policies and the simulation with the harness's own functions. Its net daily returns match the recorded backtests of the rule and of the parent to within $5 \times 10^{-8}$ on every day. The gross run takes away the spreads and the fees from the same market.

**The runs at the same risk.** A run that holds less crypto on average has a smaller volatility and, usually, a smaller drawdown, with or without any timing. So the thesis can only be judged against a run that takes the same risk. The main comparison is *the parent at 47%*: the parent's weights at each rebalance, times a constant share, so that its mean gross exposure is the rule's. Its realised volatility, 34.5%, is the rule's to three figures. The other nulls are the parent in full, quarterly *1/N* in the coins, 1/N at the rule's mean exposure, the parent's book with no scale, and Bitcoin held. Each null pays the same costs.

**The tests.** The test of a difference of two Sharpe ratios is that of Ledoit and Wolf (2008), with a heteroskedasticity and autocorrelation consistent (HAC) error, a Parzen kernel and an automatic bandwidth. It gives the gap, its standard error and a two-sided $p$-value. The spanning regression of the rule's daily excess return on a null's,

$$
r^{\text{rule}}_t - r^f_t = \alpha + \beta\,(r^{\text{null}}_t - r^f_t) + \varepsilon_t,
$$

uses Newey–West standard errors at 10 lags (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)). A positive $\alpha$ is return that the null's exposure does not explain.

**The sweep.** To compare the two scales over a range of risk, we run each with six targets: 20%, 30%, 40%, 50%, 60% and 80% volatility, squared for the variance scale. Each run gives a realised volatility, a Sharpe ratio and a drawdown. A straight line between the volatility scale's two nearest runs then reads its measures at the realised volatility of each variance run. These 12 runs are a diagnostic. They are not recorded as trials, and the verdict reads only the registered target.

**The quarters.** The mechanism is a claim about quarters: the quarters with high trailing volatility pay least for their risk. We test it on the 43 quarters from 2016Q2 to 2026Q4, the last of which ends on 9 December, with the book before any scale and before costs. A quarter's *pay* is its return over its realised volatility. A scale's *share of risk* in a group of quarters is the sum of $(w_q \sigma_q)^2$ over those quarters, over the same sum for all 43. Here $w_q$ is the scale's exposure in quarter $q$, and $\sigma_q$ is the book's realised volatility in it. The harness rebalances at the close of a quarter's first day, so each quarter's exposure is read on its second day.

**Figures.** Figure 1 moves: it builds the wealth and drawdown paths up one year at a time. The argument is about when each scale falls, in time order.

## Does the rule pass the harness?

The recorded backtest gives the rule the verdict "paper trade" (Table 1). The DSR is 0.998 over five trials, StepM rejects a zero alpha at a 10% family-wise error, and the mean excess return over bills after costs and UK tax is 0.090% a day. Every one of the 3,995 days falls after 31 December 2015, the end of Moreira and Muir's sample, so the whole test is out-of-sample for its source. The harness catches its planted look-ahead oracle.

**Table 1.** The recorded backtest's gates and warnings (`backtests/crypto-vol-managed-variance.json`, run on 2026-12-10). A warning does not change the verdict.

| Check | Result | Note |
| --- | --- | --- |
| Look-ahead oracle | pass | the harness caught the planted oracle |
| Deflated Sharpe ratio | pass | 0.998 against 0.95, over 5 trials |
| StepM on alpha | pass | rejects zero at a 10% family-wise error |
| Excess after costs and tax | pass | +0.090% a day over bills |
| Position | pass | mean gross exposure 46.9% |
| After the source | pass | 3,995 days after Moreira and Muir's 2015 sample end |
| Pool candidate | no | 89.8% of random exposure paths do worse, below the 95% needed |
| Trading speed | warning | costs take 3% of the Sharpe ratio before costs, within the limit of one third |
| Tail exponent | warning | lower tail exponent 2.47 $\pm$ 0.17, below 4 |
| Competitor | warning | mean excess over BTC held is $-0.084\%$ a day |
| Crisis windows | warning | covers the Covid crash, not 1998 or 2008 |
| Bad ticks | warning | 76 daily moves above 4 trailing standard deviations |

The pool-candidate check is the most useful line for this paper. It draws random paths of exposure with the rule's mean, and asks how many the rule beats. The rule beats 89.8% of them. The parent's record (`backtests/crypto-vol-managed.json`), run on the same day, beats 96.3%. So by the harness's own measure, the timing of the variance scale is weaker than that of the volatility scale.

## Does the variance scale beat the volatility scale?

Over the 3,995 days, the rule turns 1 into 42.6 net of costs, and the parent turns it into 111.4 (Table 2). The rule's Sharpe ratio over bills is 1.10 and the parent's is 1.11. The rule's maximum drawdown is 53.1% against the parent's 61.0%. On its face, this is the result that the thesis named as a refutation: a lower Sharpe ratio and a smaller drawdown. The rule took less risk, but no evidence shows that it took better risk.

**Table 2.** Each run's measures, 2016-01-02 to 2026-12-09, 3,995 days, net of costs. Sharpe ratios are over bills, with Lo's standard errors. Drawdowns have bootstrap standard errors. "At 47%" is a run held at the rule's mean exposure.

| Run | Yearly return | Volatility | Sharpe ratio | Sortino ratio | Maximum drawdown | Calmar ratio | CVaR, 5% daily | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BTC held | 54.1% | 66.9% | 0.95 $\pm$ 0.30 | 1.46 | 83.8% $\pm$ 9.9% | 0.65 | $-8.11\%$ | 100% |
| 1/N | 69.1% | 74.4% | 1.05 $\pm$ 0.30 | 1.61 | 88.0% $\pm$ 8.8% | 0.79 | $-8.86\%$ | 100% |
| Book, no scale | 65.9% | 71.8% | 1.04 $\pm$ 0.30 | 1.57 | 87.0% $\pm$ 9.2% | 0.76 | $-8.64\%$ | 100% |
| Parent | 53.8% | 46.6% | 1.11 $\pm$ 0.30 | 1.73 | 61.0% $\pm$ 11.0% | 0.88 | $-5.48\%$ | 66.3% |
| 1/N at 47% | 46.1% | 38.4% | 1.12 $\pm$ 0.30 | 1.78 | 57.1% $\pm$ 11.0% | 0.81 | $-4.54\%$ | 49.2% |
| Parent at 47% | 42.7% | 34.5% | 1.14 $\pm$ 0.30 | 1.81 | 47.1% $\pm$ 10.4% | 0.91 | $-4.03\%$ | 47.8% |
| **Rule** | **40.9%** | **34.5%** | **1.10 $\pm$ 0.30** | **1.78** | **53.1% $\pm$ 10.7%** | **0.77** | $\mathbf{-3.96\%}$ | **46.9%** |

The parent at 47% is the fair comparison, because it has the rule's volatility to three figures, 34.5%. Against it, the rule is worse on every measure but the CVaR. Its Sharpe ratio is 0.036 lower, its drawdown is 6.0 points deeper, and its Calmar ratio is 0.77 against 0.91. The parent at 47% ends with 48.8 times its capital, against the rule's 42.6 (Figure 1).

![At the same risk, the volatility scale ends with more wealth and a smaller drawdown than the variance scale.](media/wealth.svg)

**Figure 1.** Wealth of 1 on a log scale (top) and the fall from the last peak (bottom), net of costs, one point a week. The variance scale is blue, the volatility scale at the same mean exposure is orange, and the volatility scale in full is grey. The paths build up one year at a time, and the last frame holds the whole sample. A label at each path's end gives its final wealth.

None of these gaps is significant (Table 3). The Sharpe ratio's gap to the parent at 47% is $-0.036$ with a standard error of 0.072, a $p$-value of 0.61. The error is small because the two runs hold the same coins at similar times: their daily returns are close to collinear. Even so, the gap is half of one standard error. The spanning regression on the parent gives the same answer. The rule's alpha over the parent's exposure is 0.9% a year with a standard error of 2.5%, a t-statistic of 0.36, and the parent explains 94% of the rule's daily variance.

**Table 3.** The rule's Sharpe ratio less each null's, with the HAC test of Ledoit and Wolf (2008), and the spanning regressions of the rule on three nulls, with Newey–West errors at 10 lags. All runs are net of costs, over 3,995 days.

| Null | Sharpe gap | Standard error | $p$-value | Alpha a year | t-statistic | Beta | $R^2$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Parent | $-0.010$ | 0.074 | 0.89 | 0.9% | 0.36 | 0.72 | 0.94 |
| Parent at 47% | $-0.036$ | 0.072 | 0.61 | | | | |
| 1/N | +0.049 | 0.152 | 0.75 | 6.7% | 1.32 | 0.40 | 0.74 |
| 1/N at 47% | $-0.020$ | 0.145 | 0.89 | | | | |
| Book, no scale | | | | 7.1% | 1.38 | 0.41 | 0.75 |
| BTC held | +0.150 | 0.194 | 0.44 | | | | |

The spanning alphas on 1/N and on the unscaled book, 6.7% and 7.1% a year, are larger than the alpha on the parent, but not significant at the 5% level. They measure the whole of the scaling, as the parent's paper did, and not the change from volatility to variance.

## Does the result hold at other levels of risk?

The comparison at 47% rests on one level of risk. The sweep repeats it at six targets for each scale (Figure 2). Four of the variance runs have a realised volatility inside the range of the volatility runs, so that the two scales can be read at the same risk (Table 4). At all four, the volatility scale has the higher Sharpe ratio. At three of the four, it has the smaller drawdown.

![At the variance rule's volatility, the volatility scale has the higher Sharpe ratio and the smaller drawdown.](media/sweep.svg)

**Figure 2.** Each scale at targets of 20% to 80% volatility, net of costs, plotted at its realised volatility. Left: the Sharpe ratio over bills. Right: the maximum drawdown. The variance scale is blue and the volatility scale orange. The ringed points are the registered targets of the rule and of the parent. The vertical line is the rule's volatility, and the orange dot on it is the volatility scale read at that volatility. The sweep is a diagnostic, not trials.

**Table 4.** Each variance run beside the volatility scale read at the same realised volatility, net of costs.

| Variance target | Realised volatility | Variance scale: Sharpe ratio | Volatility scale: Sharpe ratio | Variance scale: drawdown | Volatility scale: drawdown |
| --- | --- | --- | --- | --- | --- |
| $0.40^2$ (registered) | 34.5% | 1.10 | 1.15 | 53.1% | 45.9% |
| $0.50^2$ | 45.5% | 1.08 | 1.11 | 65.0% | 59.7% |
| $0.60^2$ | 55.8% | 1.07 | 1.08 | 69.9% | 71.9% |
| $0.80^2$ | 66.6% | 0.98 | 1.02 | 85.2% | 83.8% |

The line read from the sweep at the rule's volatility gives a Sharpe ratio of 1.15 and a drawdown of 45.9%. These are close to the 1.14 and 47.1% of the parent at 47%, which takes the same risk by another route. The two lowest variance targets, 20% and 30%, hold only 13.1% and 28.5% of their capital on average, below any volatility run. Their Sharpe ratios are 1.10 and 1.14. At 30%, a volatility scale would need a lower target than the sweep ran to compare. So the sweep shows no level of risk at which the variance scale is clearly better.

## Do volatile quarters pay less for their risk?

The thesis rests on one claim about the quarters: those with high trailing volatility pay least for their risk. If the pay falls in proportion to the volatility, the variance scale is the efficient one. If the pay does not change, the volatility scale is. We sort the 43 quarters into thirds by the book's trailing 90-day volatility (Table 5).

**Table 5.** The 43 quarters in thirds by the trailing 90-day volatility of the book before any scale, before costs. The pay is the third's mean return over its mean realised volatility. The quarterly Sharpe ratio is the mean return over its standard deviation across the third's quarters, not yearly. The exposures are each scale's after the rebalance. The share of risk is each scale's share of its summed quarterly variance.

| Third | Quarters | Trailing volatility | Next volatility | Mean return | Median return | Quarterly Sharpe ratio | Pay | Rule's exposure | Parent's exposure | Rule's share of risk | Parent's share of risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Calm | 15 | 31%–58% | 53% | 25.5% | 26.4% | 0.44 | 0.48 | 74% | 85% | 63% | 42% |
| Middle | 14 | 59%–73% | 70% | 29.3% | 4.6% | 0.43 | 0.42 | 40% | 63% | 27% | 36% |
| Volatile | 14 | 74%–127% | 81% | 31.3% | 5.9% | 0.37 | 0.38 | 20% | 45% | 9% | 23% |

The pay falls from the calm third to the volatile third, from 0.48 to 0.38, so the claim has the right sign. But it falls by a fifth, while the next quarter's volatility rises by half, from 53% to 81%. The mean return rises with the volatility, from 25.5% to 31.3%. The variance scale is efficient only if the mean return stays the same, so these thirds lie between the two scales' assumptions. Across single quarters, neither slope is significant. A regression of the quarter's return on its trailing volatility has a slope of +0.28 with a t-statistic of 0.63. A regression of the pay has a slope of +0.20 with a t-statistic of 0.34. The rank correlation of the trailing volatility with the pay is $-0.02$, whereas with the next quarter's volatility it is 0.60.

![The variance scale put 63% of its risk in the calmest third of quarters, which paid a little more per unit of risk.](media/thirds.svg)

**Figure 3.** The 43 quarters in thirds by the book's trailing volatility, from calm to volatile. Left: each scale's mean exposure after the rebalance. Right: each scale's share of its summed quarterly variance. The variance scale is blue and the volatility scale orange.

The variance scale acted on the claim much more strongly than the evidence supports (Figure 3). It held 74% of the book in the calm third and 20% in the volatile third, a ratio of 3.6. The volatility scale held 85% and 45%, a ratio of 1.9. So the variance scale put 63% of its risk into the 15 calm quarters, and 9% into the 14 volatile ones. A book whose risk sits in fewer quarters needs a larger gap in pay between quarters to earn the same Sharpe ratio, because its quarters diversify each other less. A gap of 0.48 against 0.38 was not large enough.

## Where does the variance scale fall harder?

The variance scale's deepest fall is recent. Its wealth peaked on 4 October 2025 and fell 53.1% by 5 December 2026. The book's trailing volatility was 42% at the start of 2025Q4, so the rule held 100%, and the book fell 24.7% in that quarter. At the start of 2026Q4 the trailing volatility was 45%, and the rule held 82% before the book fell 41.4%. The parent's deepest fall, 61.0%, came in 2018, when the variance scale held much less. This is the cost of a scale that is right about volatile quarters: it is also more exposed in calm quarters that turn into falls.

**Table 6.** Total return and maximum drawdown by crypto cycle, net of costs. The last cycle ends on 9 December 2026.

| Cycle | Rule | Rule drawdown | Parent at 47% | Its drawdown | Parent | Parent drawdown | 1/N | BTC held | Bills |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016–2017 | +788% | 24.1% | +922% | 26.2% | +1,940% | 32.0% | +9,150% | +3,032% | +1.3% |
| 2018–2019 | +9.2% | 37.5% | $-6.5\%$ | 47.1% | $-17.8\%$ | 61.0% | $-67.9\%$ | $-48.3\%$ | +4.1% |
| 2020–2021 | +213% | 33.3% | +266% | 35.3% | +452% | 44.9% | +1,360% | +545% | +0.4% |
| 2022–2023 | +32.9% | 23.9% | +20.0% | 29.4% | +17.9% | 41.1% | $-23.5\%$ | $-8.5\%$ | +7.4% |
| 2024–2026 | +5.6% | 53.1% | +16.1% | 42.6% | +2.2% | 59.8% | $-5.3\%$ | +19.3% | +13.6% |

The variance scale did what its thesis expected in the two bear markets (Table 6). In 2018–2019 it gained 9.2% while the parent at 47% lost 6.5%, and in 2022–2023 it gained 32.9% against 20.0%. It gained less in the three other cycles. In 2024–2026 it earned 5.6%, less than the 13.6% of bills, with a drawdown of 53.1% against 42.6%. The two halves of the sample show the same turn. From 2016 to 2020, the rule's Sharpe ratio is 1.74 against 1.72 for the parent at 47%, and its drawdown is 37.5% against 47.1%. From 2021 to 2026, the Sharpe ratios are 0.48 and 0.52, and the drawdowns 53.1% and 42.6%. The first half supports the thesis on the drawdown, and the second half reverses it. The Sharpe ratio of crypto itself fell by more than two thirds between the halves, for every run.

## What do costs and the factors say?

Costs take 1.39% a year from the rule's return. Its Sharpe ratio over bills is 1.139 before costs and 1.099 after them, so costs take 3.5% of it. The harness reports 3%. Costs therefore do not explain the gap to the parent at 47%, which pays the same fees and spreads.

The recorded backtest fits the rule's daily excess return on the Fama–French five factors plus momentum, with a weekend's return joined to the next Monday's. Over 2,723 such days, the factors explain 7.6% of the variance. The rule loads 0.38 ($\pm$ 0.08) on the US stock market, 0.18 ($\pm$ 0.07) on size and $-0.40$ ($\pm$ 0.08) on profitability. Its alpha after the factors is 37.1% a year ($\pm$ 10.8%). Carhart's four factors give 36.2%. US stock factors do not explain the return, which says only that the rule is not a US equity tilt. A test against crypto factors is open (#1919).

## Discussion

The variance scale is the efficient scale under one assumption: that a quarter's expected return does not change with its volatility. On these data, the assumption does not hold. The mean return of the volatile third of quarters is higher than that of the calm third, and the pay per unit of risk falls by only a fifth, while the volatility rises by half. Under that pattern, the efficient scale lies between the two. The variance scale overshoots it, and the volatility scale undershoots it by less. The measured result is consistent with this: at the same risk, the volatility scale has the higher Sharpe ratio and the smaller drawdown, but by margins well inside the noise.

This fits the rest of the evidence, which finds small and unstable gains. Cederburg et al. (2020) found that the variance scale alone raises the Sharpe ratio about as often as it lowers it. The SPY paper of this project found the variance scale 0.01 above the volatility scale in the Sharpe ratio, with a cap of 1, but not at equal risk. Paleologo's (2021) simulations found the variance rule behind the volatility rule across stocks. And the strategy's own premise, a quarterly Sharpe ratio of 0.50 in volatile quarters against 0.85 and 1.30 in the others, came from an earlier sort in the parent's write-up. That sort used 47 quarters of 1/N from 2014, on another source of prices. The parent's paper, on Coinbase prices, had already found 0.46, 0.43 and 0.37. In this test the three thirds have quarterly Sharpe ratios of 0.44, 0.43 and 0.37. The premise was weaker than the thesis assumed.

**The claim and who loses.** The thesis claimed that holders who keep full exposure through volatile quarters lose to the rule, because those quarters pay least. The data give that claim a small, insignificant edge. The rule does not need anyone to lose to reduce its risk, but its specific claim, that the variance scale reduces it better than the volatility scale, is refuted.

**Other explanations.** The gap could be noise in either direction. The standard error of the Sharpe gap to the parent at 47% is 0.072, twice the gap. The 43 quarters hold four crypto cycles, and one recent episode, late 2025 to the end of 2026, gives the rule its deepest fall. A different split of the sample, or two more years, could change the order of the drawdowns.

**What could make it fail.** The rule shares its parent's risks: the mechanism could weaken if crypto's volatility became less persistent, and a crash inside a calm quarter hits it at full weight. The second risk is larger for this rule than for its parent, because the variance scale holds more in calm quarters, relative to its mean exposure, than the volatility scale does. Capacity and crowding are small risks, because Bitcoin and Ether are the two most liquid coins and the rule trades four times a year. A change in the rules for crypto, such as a ban on a venue or a change in tax, is a larger risk.

**What would refute it.** The thesis is already refuted by its own rule: its Sharpe ratio is not above the parent's. The verdict "paper trade" stands, because it is a verdict against bills, not against the parent. A paper trade would refute the rule's case for capital if its drawdown in the next fall of crypto is not smaller than that of the parent at the same exposure. It would also refute it if the pay per unit of risk in volatile quarters is no lower than in calm ones.

**What paper trading must show.** The paper-trading-length paper of this project gives the set length of a forward test as $6.18/S^2$ years, for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the measured 1.10, that is 5.1 years. At the 0.482 of the second half, it is 26.6 years. The gap to the parent at 47% is the question that matters for this rule, and a paper trade cannot answer it. The gap's standard error falls with the root of the years. A one-sided test at 5% with 80% power needs the error to fall to $1/2.49$ of the gap. At the measured gap of 0.036 and its error of 0.072 over 10.9 years, that takes about 267 years. So a paper trade of this rule should run only beside its parent, at the same mean exposure, and track the drawdown of each in the next bear market. If the two scales differ by less than the noise, the simpler parent should be preferred.

## Limitations

- **Two survivors.** Bitcoin and Ether were chosen knowing that they are the two largest coins. The value-weighted survivorship bias of Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) is under 1% a year, but a choice of two coins is not an index.
- **One short sample.** Eleven years hold four cycles. The first half's Sharpe ratios are more than three times the second half's, for every run.
- **No leverage.** Moreira and Muir's rule levers up in calm months. The harness caps a crypto book at its capital, so this test is of the cut only. The cap binds whenever the trailing volatility is under 40%.
- **Fat tails.** The lower tail exponent is 2.47, so the Sharpe ratio's standard error from Lo (2002), which assumes normal and independent returns, is likely too small.
- **Estimated spreads.** The spreads are range estimates from daily bars, which the parent's paper notes likely overstate Bitcoin's cost. Costs take only 3.5% of the Sharpe ratio, so the result does not depend on them.
- **A diagnostic sweep.** The sweep reads the volatility scale by straight lines between targets. The comparison at 47% needs no such line, and it agrees.
- **US equity factors only.** Crypto factors, such as a market and a momentum factor of the coins, are open (#1919).

## Conclusion

Scaling the quarterly Bitcoin and Ether book by its trailing variance, in place of its volatility, passes this repository's harness with the verdict "paper trade", but its own thesis is refuted. The rule took less risk than its parent, not better risk. Held at the rule's mean exposure, the parent has the same volatility, a Sharpe ratio of 1.135 against 1.099, and a drawdown of 47.1% against 53.1%. The sweep of both scales shows the same order at most levels of risk. Volatile quarters paid a little less per unit of risk than calm ones, but much less than the variance scale assumes, so the scale put too much of its risk into calm quarters. The gap between the two scales is far inside the noise, and no paper trade of practical length could measure it.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Baur, D. G., & Dimpfl, T. (2018). *Asymmetric volatility in cryptocurrencies*. Economics Letters, 173, 148–151. [doi.org/10.1016/j.econlet.2018.10.008](https://doi.org/10.1016/j.econlet.2018.10.008).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Paleologo, G. A. (2021). *Advanced portfolio management: A quant's guide for fundamental investors*. John Wiley & Sons. ISBN 978-1-119-78979-6. [Publisher's page](https://www.wiley.com/en-us/Advanced+Portfolio+Management%3A+A+Quant%27s+Guide+for+Fundamental+Investors-p-9781119789796).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls Coinbase's `BTC-USD` and `ETH-USD` bars and FRED's `DTB3` into the unit's local store, and records the run. The experiments then rebuild the rule and its parent from the same store, check both against their records, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py crypto-vol-managed-variance --family
uv run python scripts/cryptovol_variance_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_cryptovol_variance.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if a rebuilt net run differs from its record by more than $10^{-6}$ on any day. The bootstrap uses seed 0. The code is in [`scripts/cryptovol_variance_model.py`](../../scripts/cryptovol_variance_model.py), [`scripts/cryptovol_variance_experiments.py`](../../scripts/cryptovol_variance_experiments.py) and [`scripts/cryptovol_variance_figures.py`](../../scripts/cryptovol_variance_figures.py), and the results are in [`results.jsonl`](results.jsonl).

### Appendix B: The sweep

**Table 7.** Each run of the sweep, net of costs. The registered targets are in bold. The variance scale's target is the square of the volatility in the first column.

| Scale | Target volatility | Realised volatility | Sharpe ratio | Yearly return | Maximum drawdown | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- |
| Variance | 20% | 12.0% | 1.10 | 15.9% | 14.4% | 13.1% |
| Variance | 30% | 23.4% | 1.14 | 30.0% | 30.7% | 28.5% |
| **Variance** | **40%** | **34.5%** | **1.10** | **40.9%** | **53.1%** | **46.9%** |
| Variance | 50% | 45.5% | 1.08 | 50.5% | 65.0% | 64.8% |
| Variance | 60% | 55.8% | 1.07 | 59.1% | 69.9% | 79.7% |
| Variance | 80% | 66.6% | 0.98 | 56.5% | 85.2% | 93.8% |
| Volatility | 20% | 26.3% | 1.16 | 34.2% | 35.3% | 35.0% |
| Volatility | 30% | 37.2% | 1.15 | 46.6% | 49.4% | 51.4% |
| **Volatility** | **40%** | **46.6%** | **1.11** | **53.8%** | **61.0%** | **66.3%** |
| Volatility | 50% | 54.8% | 1.08 | 58.9% | 70.7% | 78.8% |
| Volatility | 60% | 61.7% | 1.06 | 62.5% | 78.5% | 88.1% |
| Volatility | 80% | 68.7% | 1.00 | 60.7% | 86.1% | 96.6% |

Table 7 gives the numbers behind Figure 2.
