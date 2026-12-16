# A Month of Variance Forecast Crypto's Next Quarter Worse Than Ninety Days

Moreira and Muir scale a portfolio by the inverse of last month's variance, on the premise that a recent month forecasts the risk to come. We test that window on a quarterly book of spot Bitcoin and Ether from 2016 to 2026, net of Coinbase fees and spreads. The rule reads the book's variance over the last 30 days, not 90. The repository's harness gives it the verdict "paper trade", with a Sharpe ratio over bills of 1.15 and a deflated Sharpe ratio of 0.999 over six trials. But the 30-day window starts the test one quarter before its relatives, and Bitcoin rose 81% in that quarter. On the span that all members share, the rule has a Sharpe ratio of 1.05 $\pm$ 0.30 and a 64.2% drawdown. The same rule on 90 days has 1.10 and 53.1%. The premise fails too: a month's volatility forecasts the next quarter's volatility with a rank correlation of 0.45, against 0.58 for 90 days. So the strategy's thesis is refuted. No paper trade of practical length could measure the gap between the two windows.

**Status:** Preprint. Work left: #1919 (crypto factors).

## Note of 16 December 2026

From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 64.2%. Its benchmark is cash, so there is no volatility to target, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Introduction

A volatility-managed portfolio holds less of an asset when its recent risk was high. The rule rests on a forecast. Moreira and Muir (2017) scale each factor by $c/\hat\sigma^2_t$, where $\hat\sigma^2_t$ is the realised variance of the previous month. They argue that last month's volatility predicts this month's volatility well and barely predicts its return. The gain of the rule depends on that forecast. When the variance in the denominator is a poor forecast of the variance to come, the scale cuts the wrong periods.

The forecast has two choices: how much past to read, and how long to hold. Moreira and Muir (2017) read a month and hold a month, and Cederburg et al. (2020) keep that pairing in their tests. A book that rebalances each quarter must choose. A short window is fresh, so it should see a change of regime first. A long window averages more returns, so it carries less noise. Which effect wins over a quarter is an empirical question, and it is the question of this paper.

This paper reports the evidence on one strategy of this repository, [`crypto-vol-managed-variance-30d`](https://open-familyoffice.com/strategies/crypto-vol-managed-variance-30d.html). It revises [`crypto-vol-managed-variance`](https://open-familyoffice.com/strategies/crypto-vol-managed-variance.html), which the [paper on the variance scale](../crypto-vol-managed-variance/README.md) describes. The revision changes one thing: the trailing window is 30 days in place of 90. The recorded backtest gives the strategy the verdict "paper trade". The project's rule is that each strategy with that verdict gets a paper, which states the claim, the test and what paper trading must show before any capital goes in. This paper is that record.

The contributions are:

- A replication of the recorded backtest through the harness's own simulation, day by day, and a comparison of the members of the family on the span that they share.
- The finding that the strategy's whole-span Sharpe ratio rests on one quarter that no other member trades.
- A direct test of the premise on 43 quarters and about 128 month starts. The 30-day window is the worse forecast at each horizon tested, including the next 30 days.
- A sweep of the window from 14 to 120 days for the variance scale and for the volatility scale, which shows the shortest windows to be the worst for both.
- Results by crypto cycle and by half of the sample, and the length of paper trade that the measured gaps imply.

The paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found.

## Related work

Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) scale each factor's monthly excess return by $c/\hat\sigma^2_t$, where $\hat\sigma^2_t$ is the previous month's realised variance from 22 daily returns. Their rule rebalances each month and levers up in calm months. The rule tested here takes their window, a month of 30 calendar days because crypto trades each day. It differs from their rule in three ways: it never holds more than its capital, it rebalances each quarter, and its test window, from October 2015, starts in the last quarter of their sample.

Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) test the variance scale on 103 strategies. The scaled strategy has the higher Sharpe ratio in 53 cases and the lower one in 50. They trace the large alphas to combinations of the scaled and the unscaled factor with weights set on the whole sample. Their result is why this paper compares the rule with runs at the same exposure, and not only with the coins held in full. Harvey et al. (2018, [review](../../docs/literature/impact-of-volatility-targeting.md)) scale each asset to a constant volatility, and find a higher Sharpe ratio for equities and credit only. Their estimate has a half-life of 10 to 90 days, 20 by default, and slower half-lives trade less with about the same Sharpe ratio. Corsi (2009, [review](../../docs/literature/corsi-har-rv.md)) forecasts realised volatility from daily, weekly and monthly averages together, because no single window holds all of the information about the volatility to come.

Four earlier papers of this project bear on this one. The [paper on the root of the family](../crypto-vol-managed/README.md) found that its volatility scale over 90 days cut the drawdown more than it raised the Sharpe ratio. The [paper on the variance scale](../crypto-vol-managed-variance/README.md) found that, at the same risk, the volatility scale beat the variance scale on both measures. It also found that volatile quarters paid only a fifth less per unit of risk than calm ones. Two other revisions, a [trend condition](../crypto-vol-managed-trend/README.md) and an [hourly scale](../crypto-vol-managed-hourly/README.md), lost to the root on the Sharpe ratio. The hourly paper is the nearest earlier test of a short window. It found that a week of hourly bars explains more of the next week's variance than 90 daily bars do. But over the next 90 days, its loss was two to three times as large. [How long must a paper trade run?](../paper-trading-length/README.md) gives the length of forward test that a Sharpe ratio needs.

The evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). The tests of this paper use the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) and the test of a difference of two Sharpe ratios of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)).

## Method

**Terms.** A day's *excess return* is the strategy's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. Crypto trades every day, so a year has 365 daily periods. The *Sharpe ratio over bills* is the mean daily excess return over its standard deviation, times $\sqrt{365}$. Its standard error is that of Lo (2002) for independent, normal returns. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. The *Calmar ratio* is the yearly return over the maximum drawdown. The *CVaR* is the mean of the worst 5% of daily returns. *Gross exposure* is the sum of the absolute weights in the coins on a day. The rest of the capital earns the bill rate.

The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict *paper trade* needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis. The verdict also needs StepM to reject a zero alpha at a 10% family-wise error, and a positive mean excess return after costs and UK tax. *Look-ahead bias* is the use of data that was not public at the time of the trade. The harness plants an oracle that reads the future, and it fails the run if it does not catch the oracle.

**The rule.** The strategy holds spot Bitcoin (`BTC-USD`) and Ether (`ETH-USD`), long only, and acts on the first day of each calendar quarter. Each coin's weight is in proportion to $1/\sigma_i$, the standard deviation of its daily returns over the past $L$ days, and the weights sum to 1. Then the rule scales the book by

$$
s = \min\left(1, \frac{0.16}{\sigma_B^2}\right),
$$

where $\sigma_B$ is the yearly volatility of the weighted book over the same $L$ days. The rule sets $L = 30$. Its parent, which this paper calls *the 90-day rule*, is the same rule with $L = 90$. The family's *root* scales the 90-day book by $\min(1, 0.40/\sigma_B)$, a volatility scale. The grammar of the registry gives one window to the weights and to the scale, so the 30-day rule also weights the two coins over 30 days.

The strategy's thesis claims that a month's variance forecasts the risk to come better than 90 days' variance, so the scale cuts the volatile quarters and not the ones that were. It names its refutation in advance: a Sharpe ratio at or below the higher of the 90-day rule's and the root's, in the same rerun of the family.

**Trials.** The family `crypto-vol-managed` has six recorded trials: the root, a 90-day and a 365-day trend condition, an hourly scale, the 90-day rule, and this rule. The DSR counts all six. The thesis took its window from the [registry write-up of the 90-day rule](../../registry/strategies/crypto-vol-managed-variance.md), which named the month as what that rule did without. That is hindsight from the family's earlier trials, and the sixth trial counts it.

**Data, venue and costs.** The prices are daily closes of `BTC-USD` and `ETH-USD` from Coinbase Exchange, from July 2015 for Bitcoin and May 2016 for Ether. Before Ether trades on Coinbase, the book holds Bitcoin alone. Each fill pays the fee of Coinbase Advanced's lowest tier and half of a spread that the harness estimates from the bars' high-low range. The harness also caps each fill at a share of the bar's traded volume. The tax regime is the United Kingdom's, with open positions not sold at the end. The harness reads each series as the market knew it at each time.

**Two spans.** The harness starts a run on the first day on which the rule can hold a position. The 30-day rule can do so from 2 October 2015, and the 90-day members from 2 January 2016. So the recorded backtest of this rule has 4,087 days, and those of its relatives have 3,995. The *whole span* is the rule's own. The *shared span* runs from 2 January 2016 to 9 December 2026. Every comparison between members in this paper uses runs that start on 2 January 2016 from the same capital.

**The replication.** The script `scripts/cryptovol_window_experiments.py` rebuilds the market, the policies and the simulation with the harness's own functions. Over the whole span, its net daily returns match the recorded backtest to within $5 \times 10^{-8}$ on every day. On the shared span, the runs of the 90-day rule and the root match their own records to the same precision. The 30-day rule's run from 2 January 2016 differs from its own record on 268 days, from 2 October 2016 to 2 July 2017, by at most 0.33% a day. The recorded run gained 81% in its extra quarter, so it trades more money. In the fourth quarter of 2016, the volume cap cut its purchase of Ether, which then traded thinly: it held 21.7% in Ether, against 27.0% in the run from 2 January 2016.

**The runs at the same risk.** A run that holds less crypto on average usually has a smaller volatility and a smaller drawdown, with or without any timing. So the comparisons include runs held at another member's mean exposure. *The rule at 47%* is the rule's weights at each rebalance, times a constant share, so that its mean gross exposure is that of the 90-day rule. *The root at 52%* is the root's weights, scaled in the same way to the rule's mean exposure. The other nulls are quarterly *1/N* in the two coins and Bitcoin held. Each null pays the same costs.

**The tests.** The test of a difference of two Sharpe ratios is that of Ledoit and Wolf (2008), with a heteroskedasticity and autocorrelation consistent error. It gives the gap, its standard error and a two-sided $p$-value. Ledoit and Wolf note that this version can be liberal in small samples, so it errs toward finding a gap. The spanning regression of the rule's daily excess return on a null's,

$$
r^{\text{rule}}_t - r^f_t = \alpha + \beta\,(r^{\text{null}}_t - r^f_t) + \varepsilon_t,
$$

uses Newey–West standard errors at 10 lags (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)). A positive $\alpha$ is return that the null's exposure does not explain.

**The forecasts.** The premise is a claim about forecasts, so we test it on the book alone, before any scale and before costs. The book is the 30-day rule's weighted pair of coins. At each quarter's start, the forecast is the book's trailing volatility over 30 or over 90 days, and the outcome is the book's realised volatility in that quarter. At each month's start, the outcome is the realised volatility over the next 30 or the next 90 days. The month starts overlap, so their measures are descriptive and carry no test. Each forecast has three measures: the rank correlation with the outcome, the $R^2$ of the line of the log outcome on the log forecast, and the mean absolute difference of the two logs.

**The sweep.** To see whether the result is about 30 days in particular, we run the variance scale and the root's volatility scale with trailing windows of 14, 30, 45, 60, 90 and 120 days, on the shared span. These 12 runs are a diagnostic. They are not recorded as trials, and the verdict reads only the registered window.

**Figures.** Figure 1 moves: it builds the wealth and drawdown paths up one year at a time. The argument is about when each window falls, in time order.

## Does the rule pass the harness?

The recorded backtest gives the rule the verdict "paper trade" (Table 1). The DSR is 0.999 over six trials, StepM rejects a zero alpha at a 10% family-wise error, and the mean excess return over bills after costs and UK tax is 0.108% a day. Of its 4,087 days, 3,996 fall after 31 December 2015, the end of Moreira and Muir's sample. The harness catches its planted look-ahead oracle.

**Table 1.** The recorded backtest's gates and warnings (`backtests/crypto-vol-managed-variance-30d.json`, run on 2026-12-10). A warning does not change the verdict.

| Check | Result | Note |
| --- | --- | --- |
| Look-ahead oracle | pass | the harness caught the planted oracle |
| Deflated Sharpe ratio | pass | 0.999 against 0.95, over 6 trials |
| StepM on alpha | pass | rejects zero at a 10% family-wise error |
| Excess after costs and tax | pass | +0.108% a day over bills |
| Position | pass | mean gross exposure 52.9% |
| After the source | pass | 3,996 days after Moreira and Muir's 2015 sample end |
| Pool candidate | no | 88.9% of random exposure paths do worse, below the 95% needed |
| Trading speed | warning | costs take 5% of the Sharpe ratio before costs, within the limit of one third |
| Tail exponent | warning | lower tail exponent 2.12 $\pm$ 0.15, below 4 |
| Competitor | warning | mean excess over BTC held is $-0.078\%$ a day |
| Crisis windows | warning | covers the Covid crash, not 1998 or 2008 |
| Bad ticks | warning | 76 daily moves above 4 trailing standard deviations |

The pool-candidate check draws random paths of exposure with the rule's mean, and asks how many the rule beats. The rule beats 88.9% of them. The paper on the 90-day rule reports 89.8% for that rule and 96.3% for the root. So by the harness's own measure, the timing of the 30-day window is the weakest of the three.

## What did the extra quarter contribute?

Over its whole span, the rule earns 49.6% a year with a Sharpe ratio over bills of 1.15 and a 64.2% drawdown. Its first 92 days, from 2 October 2015 to 1 January 2016, are a quarter that no other member trades. Ether was not yet listed, the book held Bitcoin alone, and its trailing volatility was low enough for the scale to hold it in full. Bitcoin rose 80.6% in that quarter, and so did the rule. The quarter's Sharpe ratio over bills is 3.88, with a standard error of 2.01.

Without that quarter, the recorded run has a Sharpe ratio of 1.05 on the shared span. The run that starts on 2 January 2016 from the same capital as the other members has the same ratio, 1.05, and the same drawdown, 64.2% (Table 2). So the whole-span figure of 1.15 is higher only because of the quarter before the shared span. That quarter is evidence about Bitcoin in late 2015, not about the window.

## Does a month's window beat ninety days?

On the shared span, the 30-day rule turns 1 into 50.5 net of costs, and the 90-day rule turns it into 42.6 (Table 2 and Figure 1). The 30-day rule earns more because it holds more crypto: 51.8% on average against 46.9%. Per unit of risk it earns less. Its Sharpe ratio over bills is 1.05 against 1.10, and its drawdown is 64.2% against 53.1%. Its thesis named a Sharpe ratio at or below the higher of its relatives' as a refutation. Both relatives are above it, so the thesis is refuted.

**Table 2.** Each run's measures, 2016-01-02 to 2026-12-09, 3,995 days, net of costs. Sharpe ratios are over bills, with Lo's standard errors. Drawdowns have bootstrap standard errors. "At 47%" and "at 52%" are runs held at another member's mean exposure.

| Run | Yearly return | Volatility | Sharpe ratio | Sortino ratio | Maximum drawdown | Calmar ratio | CVaR, 5% daily | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BTC held | 54.1% | 66.9% | 0.95 $\pm$ 0.30 | 1.46 | 83.8% $\pm$ 9.9% | 0.65 | $-8.11\%$ | 100% |
| 1/N | 69.1% | 74.4% | 1.05 $\pm$ 0.30 | 1.61 | 88.0% $\pm$ 8.8% | 0.79 | $-8.86\%$ | 100% |
| Root | 53.8% | 46.6% | 1.11 $\pm$ 0.30 | 1.73 | 61.0% $\pm$ 11.0% | 0.88 | $-5.48\%$ | 66.3% |
| Root at 52% | 45.8% | 37.6% | 1.13 $\pm$ 0.30 | 1.79 | 51.0% $\pm$ 10.7% | 0.90 | $-4.41\%$ | 52.5% |
| 90-day rule | 40.9% | 34.5% | 1.10 $\pm$ 0.30 | 1.78 | 53.1% $\pm$ 10.7% | 0.77 | $-3.96\%$ | 46.9% |
| Rule at 47% | 40.4% | 35.8% | 1.06 $\pm$ 0.30 | 1.71 | 59.2% $\pm$ 10.7% | 0.68 | $-4.25\%$ | 47.1% |
| **30-day rule** | **43.1%** | **39.1%** | **1.05 $\pm$ 0.30** | **1.68** | **64.2% $\pm$ 10.9%** | **0.67** | $\mathbf{-4.65\%}$ | **51.8%** |

The comparisons at the same exposure point the same way. Held at the 90-day rule's mean exposure, the 30-day rule has a Sharpe ratio of 1.06 and a drawdown of 59.2%, against 1.10 and 53.1%. The root held at the 30-day rule's exposure has a Sharpe ratio of 1.13 and a drawdown of 51.0%, against 1.05 and 64.2%. So at either level of risk, the shorter window did worse on both measures.

![On the shared span, the 30-day rule ends with more wealth than the 90-day rule, but with the deepest drawdown of the three runs.](media/wealth.svg)

**Figure 1.** Wealth of 1 on a log scale (top) and the fall from the last peak (bottom), net of costs, one point a week, from 2 January 2016. The 30-day rule is blue, the 90-day rule orange, and the root's volatility scale at the 30-day rule's mean exposure grey. The paths build up one year at a time, and the last frame holds the whole sample. A label at each path's end gives its final wealth.

None of these gaps is significant (Table 3). The Sharpe gap to the 90-day rule is $-0.046$ with a standard error of 0.095, a $p$-value of 0.63. The gap to the root at 52% is $-0.077$ with a standard error of 0.115, a $p$-value of 0.50. The spanning regression on the 90-day rule gives the same answer. The 30-day rule's alpha over the 90-day rule's exposure is 0.5% a year with a standard error of 3.9%, and the 90-day rule explains 90% of the 30-day rule's daily variance.

**Table 3.** The 30-day rule's Sharpe ratio less each null's, with the test of Ledoit and Wolf (2008), and the spanning regressions of the rule on three nulls, with Newey–West errors at 10 lags. All runs are net of costs, over 3,995 days. The second row tests the rule at 47% against the 90-day rule.

| Null | Sharpe gap | Standard error | $p$-value | Alpha a year | t-statistic | Beta | $R^2$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 90-day rule | $-0.046$ | 0.095 | 0.63 | 0.5% | 0.12 | 1.07 | 0.90 |
| 90-day rule, against the rule at 47% | $-0.038$ | 0.095 | 0.69 | | | | |
| Root | $-0.056$ | 0.114 | 0.63 | 1.0% | 0.21 | 0.78 | 0.86 |
| Root at 52% | $-0.077$ | 0.115 | 0.50 | | | | |
| 1/N | +0.003 | 0.172 | 0.99 | 7.0% | 1.04 | 0.44 | 0.69 |
| BTC held | +0.104 | 0.204 | 0.61 | | | | |

The standard error of the gap to the 90-day rule, 0.095, is larger than the 0.072 that the paper on the variance scale found between the variance and the volatility scales. The two windows hold the same coins, but they disagree more often about how much to hold.

## Does a month's volatility forecast the next quarter better?

The thesis rests on one claim: a month's variance is the better forecast of the risk to come. The book's own volatility tests that claim without any trading (Table 4 and Figure 2). At the 43 quarter starts that both windows can read, the 30-day volatility has a rank correlation of 0.45 with the quarter's realised volatility. The 90-day volatility has 0.58, close to the 0.61 that the paper on the root found for the 90-day volatility of its own book. On logs, the 30-day forecast explains 18% of the variance of the outcome, and the 90-day forecast 22%. Its mean absolute error is 0.37 on the log scale, against 0.27, so a typical 30-day forecast is off by a factor of about 1.45, and a 90-day forecast by about 1.31.

**Table 4.** How well each trailing window of the book's volatility forecasts its realised volatility to come, before any scale and before costs. The month starts overlap, so their measures are descriptive.

| Forecast made at | Outcome | Forecasts | Window | Rank correlation | $R^2$ of logs | Slope on logs | Mean absolute log error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Quarter start | the quarter | 43 | 30 days | 0.45 | 0.18 | 0.29 $\pm$ 0.10 | 0.37 |
| Quarter start | the quarter | 43 | 90 days | 0.58 | 0.22 | 0.47 $\pm$ 0.14 | 0.27 |
| Month start | the next 30 days | 128 | 30 days | 0.39 | 0.16 | 0.39 $\pm$ 0.08 | 0.37 |
| Month start | the next 30 days | 128 | 90 days | 0.44 | 0.17 | 0.50 $\pm$ 0.10 | 0.33 |
| Month start | the next 90 days | 126 | 30 days | 0.40 | 0.15 | 0.29 $\pm$ 0.06 | 0.34 |
| Month start | the next 90 days | 126 | 90 days | 0.50 | 0.19 | 0.42 $\pm$ 0.08 | 0.28 |

![A month's volatility forecasts the next quarter's worse than 90 days' do, and worse at each horizon tested.](media/forecast.svg)

**Figure 2.** The book's trailing volatility over 30 days (blue) and over 90 days (orange) as a forecast of its realised volatility to come. Left: the rank correlation. Right: the mean absolute error of the log forecast. The horizons are the quarter after each quarter's start, and the 30 and 90 days after each month's start.

The 90-day window also wins on the next 30 days, the horizon that the thesis argued favours a fresh window. Its rank correlation there is 0.44 against 0.39. This agrees with the hourly paper, whose short window also forecast worse over a longer hold. Over these 11 years, the extra noise of an estimate from 30 returns cost more than the freshness gained. The slopes on logs are well below 1 for both windows, 0.29 and 0.47 at the quarter. So both forecasts overstate how far the next quarter's volatility moves from its usual level, and the 30-day forecast overstates it more. A scale that divides by the forecast's square then moves the book further than the risk to come justifies.

The scale moves accordingly. From one quarter to the next, the 30-day rule's exposure changed by 31 percentage points on average, against 19 for the 90-day rule. In 43% of the 42 moves it changed by more than 25 points, against 29%. Those larger moves follow the noise of a month's estimate, and they also cost more to trade. The costs take 2.2% a year from the rule's return and 5.0% of its Sharpe ratio, against the 3.5% that the paper on the 90-day rule found.

## Which quarters did the 30-day scale cut?

A scale gains only if the quarters that it cuts pay less for their risk. We sort the 43 quarters into thirds by the book's trailing 30-day volatility (Table 5 and Figure 3). The pattern is not the one that the variance scale assumes. The calm third paid 0.69 per unit of risk and the most volatile third 0.58, but the middle third paid nothing, $-0.01$. The volatile third had the highest mean return, 44.4%, although its median was only 11.0%.

**Table 5.** The 43 quarters in thirds by the trailing 30-day volatility of the book before any scale, before costs. The pay is the third's mean return over its mean realised volatility. The quarterly Sharpe ratio is the mean return over its standard deviation across the third's quarters, not yearly. The exposures are each rule's after the rebalance. The share of risk is each rule's share of its summed quarterly variance.

| Third | Quarters | Trailing volatility | Next volatility | Mean return | Median return | Quarterly Sharpe ratio | Pay | 30-day rule's exposure | 90-day rule's exposure | 30-day rule's share of risk | 90-day rule's share of risk |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Calm | 15 | 24%–50% | 56% | 38.7% | 38.8% | 0.66 | 0.69 | 91% | 72% | 71% | 64% |
| Middle | 14 | 51%–76% | 72% | $-0.8\%$ | $-10.8\%$ | $-0.02$ | $-0.01$ | 42% | 39% | 24% | 25% |
| Volatile | 14 | 82%–196% | 77% | 44.4% | 11.0% | 0.54 | 0.58 | 18% | 24% | 4% | 11% |

![The 30-day rule held most in calm quarters and least in volatile ones, which paid almost as much per unit of risk.](media/thirds.svg)

**Figure 3.** The 43 quarters in thirds by the book's trailing 30-day volatility, from calm to volatile. Left: each rule's mean exposure after the rebalance, the 30-day rule in blue and the 90-day rule in orange. Right: each third's pay per unit of risk, before any scale.

The 30-day rule held 91% of its book in the calm third and 18% in the volatile third, a ratio of 5.2. The 90-day rule, which read a longer window, held 72% and 24% in the same quarters, a ratio of 3.0. So the 30-day rule put 71% of its risk in 15 quarters, and 4% in the 14 volatile ones. The volatile third realised 77% volatility on average, not the 107% that the trailing month showed, and it paid 0.58 per unit of that risk. A scale that read the trailing month at face value cut those quarters by more than their risk to come warranted.

## Is 30 days a bad choice, or are short windows bad?

The sweep runs both scales at six windows on the shared span (Table 6 and Figure 4). The two scales give the same order. Both have their lowest Sharpe ratios at 14 and 30 days and their highest at 45 and 60 days. The variance scale's Sharpe ratio is 1.07 at 14 days, 1.05 at 30, 1.20 at 45, 1.14 at 60, 1.10 at 90 and 1.07 at 120. Its drawdown is deepest at 14 and 30 days, 69.5% and 64.2%, and shallowest at 60 days, 46.3%.

**Table 6.** Each scale at each trailing window, on the shared span, net of costs. The registered windows are in bold. The sweep is a diagnostic, not trials.

| Scale | Window | Realised volatility | Sharpe ratio | Yearly return | Maximum drawdown | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- |
| Variance | 14 days | 43.7% | 1.07 | 48.3% | 69.5% | 59.3% |
| **Variance** | **30 days** | **39.1%** | **1.05** | **43.1%** | **64.2%** | **51.8%** |
| Variance | 45 days | 36.5% | 1.20 | 48.4% | 51.0% | 50.7% |
| Variance | 60 days | 35.4% | 1.14 | 44.0% | 46.3% | 47.1% |
| **Variance** | **90 days** | **34.5%** | **1.10** | **40.9%** | **53.1%** | **46.9%** |
| Variance | 120 days | 33.8% | 1.07 | 38.9% | 55.1% | 45.5% |
| Volatility | 14 days | 51.9% | 1.09 | 57.1% | 72.9% | 73.4% |
| Volatility | 30 days | 48.6% | 1.07 | 52.7% | 66.0% | 68.6% |
| Volatility | 45 days | 47.1% | 1.15 | 57.6% | 57.1% | 68.1% |
| Volatility | 60 days | 46.7% | 1.13 | 55.4% | 58.2% | 66.0% |
| **Volatility** | **90 days** | **46.6%** | **1.11** | **53.8%** | **61.0%** | **66.3%** |
| Volatility | 120 days | 45.9% | 1.09 | 52.1% | 60.8% | 65.4% |

![Both scales do worst on the shortest windows, and the best window is one of six tried after the fact.](media/sweep.svg)

**Figure 4.** Each scale at trailing windows of 14 to 120 days, net of costs, on the shared span, plotted against the window on a log scale. Left: the Sharpe ratio over bills. Right: the maximum drawdown. The variance scale is blue and the volatility scale orange. The ringed points are the registered windows of the 30-day rule, the 90-day rule and the root.

So the result is not about the variance scale alone. The volatility scale shows the same pattern, so the short windows are worse for both forms of the scale. The peak at 45 days should not be read as a better rule. It is the best of six windows chosen after the data were seen, the gaps between windows are about one standard error of a Sharpe gap or less, and the curve is not smooth. A rule that took 45 days now would be a seventh trial, with a DSR that counts it.

## Where did the 30-day window gain and lose?

The 30-day rule did best in the two bear markets (Table 7). In 2018–2019 it gained 62.4% while the 90-day rule gained 9.2% and the root at 52% lost 9.1%. Most of that gap came in one quarter. In the second quarter of 2019, the book's trailing 30-day volatility had fallen to 34%, so the rule held its book in full, whereas the 90-day rule held 48%. The book then rose 143%. In 2022–2023 the rule gained 54.4% against 32.9%.

**Table 7.** Total return and maximum drawdown by crypto cycle, net of costs, on the shared span. The last cycle ends on 9 December 2026.

| Cycle | 30-day rule | Its drawdown | 90-day rule | Its drawdown | Root at 52% | Its drawdown | Root | 1/N | BTC held | Bills |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016–2017 | +785% | 23.3% | +788% | 24.1% | +1,131% | 27.7% | +1,940% | +9,150% | +3,032% | +1.3% |
| 2018–2019 | +62.4% | 34.0% | +9.2% | 37.5% | $-9.1\%$ | 51.0% | $-17.8\%$ | $-67.9\%$ | $-48.3\%$ | +4.1% |
| 2020–2021 | +160% | 39.3% | +213% | 33.3% | +309% | 37.9% | +452% | +1,360% | +545% | +0.4% |
| 2022–2023 | +54.4% | 31.9% | +32.9% | 23.9% | +19.9% | 32.4% | +17.9% | $-23.5\%$ | $-8.5\%$ | +7.4% |
| 2024–2026 | $-12.4\%$ | 64.2% | +5.6% | 53.1% | +13.3% | 47.2% | +2.2% | $-5.3\%$ | +19.3% | +13.6% |

The same feature cost the rule its deepest fall. Both variance rules peaked on 4 October 2025 and reached their troughs on 5 December 2026. The 30-day rule fell 64.2% and the 90-day rule 53.1%. At the start of each quarter of that fall, a calm month let the 30-day rule hold more. It held 100% at the start of the fourth quarter of 2025, then 93% in the first quarter of 2026, where the 90-day rule held 65%. The book lost 24.9% and 24.7% in those two quarters. At the start of the fourth quarter of 2026 it held 87%, and the book fell 41.6%. A short window reads a pause in a fall as calm.

The two halves of the sample show the same turn. From 2016 to 2020, the 30-day and the 90-day rules both have a Sharpe ratio of 1.74, with drawdowns of 39.3% and 37.5%. From 2021 to 2026, the Sharpe ratios are 0.41 and 0.48, and the drawdowns 64.2% and 53.1%. The root at 52% has 0.51 and 47.2% in the second half.

## What do the factors say?

The recorded backtest fits the rule's daily excess return on the Fama–French five factors plus momentum, with a weekend's return joined to the next Monday's. Over 2,786 such days, the factors explain 7.0% of the variance. The rule loads 0.40 ($\pm$ 0.10) on the US stock market, 0.23 ($\pm$ 0.08) on size and $-0.47$ ($\pm$ 0.10) on profitability. Its alpha after the factors is 45.1% a year ($\pm$ 12.6%), and Carhart's four factors give 44.2%. US stock factors do not explain the return, which says only that the rule is not a US equity tilt. A test against crypto factors is open (#1919).

## Discussion

The thesis assumed that a fresher estimate is a better forecast. On these data, it is not. Over the quarter that the rule holds, and even over the next 30 days, 90 days of returns forecast the book's volatility better than 30 days. The estimate from 30 returns is noisy, and the slopes below 1 show that the volatility to come moves back toward its usual level. So the 30-day window often reads a short burst, or a short pause, as a new level of risk. The variance scale then squares that error. The result is a scale that moves more, costs more, and cuts quarters that pay almost as well as calm ones.

The finding is consistent with the paper on the variance scale. That paper found the variance scale too aggressive at 90 days, because volatile quarters paid only a fifth less per unit of risk. A shorter window makes the scale more aggressive still, because its forecasts spread wider than the outcomes. Both results point to the same cause: in this book, the return per unit of risk does not fall nearly as fast as a variance scale assumes. A noisy forecast amplifies that error, and the larger moves cost more to trade.

The result does not contradict Moreira and Muir (2017) for their own setting. They read a month and hold a month, on factors whose volatility they found persistent at that horizon, and they rebalance twelve times a year. Here the hold is a quarter, the assets are two coins, and the period is 2016 to 2026. The 90-day rule's write-up set the month's window aside, to change one thing at a time. This paper measures that choice, and the 90-day window wins.

**The claim and who loses.** The thesis claimed that holders who keep full exposure into a volatile month lose to the rule. The rule did avoid the falls of 2018 and 2022 better than its relatives. But it also cut the volatile quarters that paid well, and it held more into the fall of 2025 and 2026. On the whole span the gains and losses roughly cancel, and the rule has the lowest Sharpe ratio of the three members.

**Other explanations.** The gap could be noise in either direction. The standard error of the Sharpe gap to the 90-day rule is 0.095, twice the gap. The bear-market gains of 2018–2019 rest on one quarter, and the deepest fall rests on one episode. The forecast test is less noisy, because it reads volatility, which is far more predictable than return. Its order holds at each horizon tested. But this paper does not test the gap between the rank correlations of 0.45 and 0.58, and 43 quarters may not be enough to tell it from chance.

**Capacity.** The volume cap of the harness bound in late 2016, when Ether traded thinly. At the record's capital, the run that started a quarter earlier and had grown 81% could not buy its full weight of Ether. This shows that the capacity of the rule in its first years was small. Bitcoin and Ether now trade in far larger volume, and the rule trades four times a year, so capacity and crowding are small risks today.

**What could make it fail.** The rule shares its family's risks: the forecast could weaken if crypto's volatility became less persistent, and a crash after a calm month hits it at full weight. The second risk is larger for this rule than for the 90-day rule, because one calm month after a burst is enough to return it to full weight (Appendix B). A change in the rules for crypto, such as a ban on a venue or a change in tax, is a larger risk.

**What would refute it.** The thesis is already refuted: its Sharpe ratio is below both relatives' on the shared span. The verdict "paper trade" stands, because it is a verdict against bills, not against the relatives. A paper trade would refute the rule's case for capital if its drawdown in the next fall of crypto is not smaller than the 90-day rule's at the same exposure. It would also refute it if the trailing month keeps forecasting the next quarter's volatility worse than 90 days do.

**What paper trading must show.** The paper-trading-length paper of this project gives the set length of a forward test as $6.18/S^2$ years, for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the measured 1.05 on the shared span, that is 5.6 years. At the 0.41 of the second half, it is 36.6 years. The gap to the 90-day rule is the question that matters for this rule, and a paper trade cannot answer it. At the measured gap of 0.046 and its error of 0.095 over 10.9 years, a test of the gap would need about 290 years. Against the root at 52%, it would need about 150 years. So a paper trade of this rule should run only beside the 90-day rule and the root. If the windows differ by less than the noise, the 90-day window should be preferred, because its forecast is the better one.

## Limitations

- **Two survivors.** Bitcoin and Ether were chosen knowing that they are the two largest coins. The value-weighted survivorship bias of Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) is under 1% a year, but a choice of two coins is not an index.
- **One window for two jobs.** The grammar of the registry gives the weights and the scale one window. So the 30-day rule also weights the two coins over 30 days, and the test cannot separate the window of the scale from the window of the weights.
- **A quarterly hold.** The test keeps the quarterly rebalance of the family. Moreira and Muir's monthly rebalance, with a month's estimate, is a different rule that this paper does not test.
- **One short sample.** Eleven years hold four cycles. The first half's Sharpe ratios are more than three times the second half's, for every run.
- **No leverage.** The harness caps a crypto book at its capital, so this test is of the cut only.
- **Fat tails.** The lower tail exponent is 2.12, so the Sharpe ratio's standard error from Lo (2002), which assumes normal and independent returns, is likely too small.
- **Estimated spreads.** The spreads are range estimates from daily bars. Costs take 5.0% of the Sharpe ratio, so the order of the windows does not depend on them.
- **US equity factors only.** Crypto factors, such as a market and a momentum factor of the coins, are open (#1919).

## Conclusion

Reading a month of variance in place of 90 days did not improve the quarterly variance-managed Bitcoin and Ether book. The rule passes the harness with the verdict "paper trade", but its whole-span Sharpe ratio of 1.15 owes its edge to a quarter that no relative trades. On the shared span, its Sharpe ratio is 1.05 against 1.10 for the 90-day rule and 1.11 for the root, and its drawdown is the deepest, 64.2%. The premise fails directly: a month's volatility forecasts the next quarter's worse than 90 days' volatility does, and worse over the next 30 days too. Short windows were the worst for both the variance and the volatility scale. The gap between the windows is inside the noise, and no paper trade of practical length could measure it.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Corsi, F. (2009). *A simple approximate long-memory model of realized volatility*. Journal of Financial Econometrics, 7(2), 174–196. [doi.org/10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls Coinbase's `BTC-USD` and `ETH-USD` bars and FRED's `DTB3` into the unit's local store, and records the run. The experiments then rebuild the rule over its whole span, and the rule, the 90-day rule and the root over the shared span, from the stores of the rule and of the 90-day rule. They check each run against its record, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py crypto-vol-managed-variance-30d --family
uv run python scripts/cryptovol_window_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_cryptovol_window.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if a rebuilt net run differs from its record by more than $10^{-6}$ on any day it is checked on. The 30-day rule's run from the shared start is checked against its run over the whole span instead, and the results record the days on which the two differ. The bootstrap uses seed 0. The code is in [`scripts/cryptovol_window_model.py`](../../scripts/cryptovol_window_model.py), [`scripts/cryptovol_window_experiments.py`](../../scripts/cryptovol_window_experiments.py) and [`scripts/cryptovol_window_figures.py`](../../scripts/cryptovol_window_figures.py), and the results are in [`results.jsonl`](results.jsonl).

### Appendix B: The quarters of the last fall

**Table 8.** The 30-day and the 90-day rules' exposure after each rebalance, and the book's return in the quarter, before any scale and costs, from 2024 to 2026.

| Quarter | Trailing 30-day volatility | 30-day rule's exposure | 90-day rule's exposure | The book's return |
| --- | --- | --- | --- | --- |
| 2024Q3 | 32% | 100% | 60% | $-11.1\%$ |
| 2024Q4 | 45% | 78% | 47% | +38.8% |
| 2025Q1 | 51% | 62% | 58% | $-25.4\%$ |
| 2025Q2 | 76% | 26% | 46% | +32.4% |
| 2025Q3 | 44% | 97% | 56% | +26.9% |
| 2025Q4 | 33% | 100% | 100% | $-24.9\%$ |
| 2026Q1 | 40% | 93% | 65% | $-24.7\%$ |
| 2026Q2 | 54% | 52% | 37% | $-19.2\%$ |
| 2026Q3 | 50% | 63% | 91% | +54.2% |
| 2026Q4 | 43% | 87% | 82% | $-41.6\%$ |

Table 8 gives the quarters behind the last fall in Figure 1. The 2026Q4 row ends on 9 December.
