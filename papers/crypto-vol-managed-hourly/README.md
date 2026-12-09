# Faster Is Not Better: Hourly Volatility Targeting of Bitcoin and Ether Against Its Quarterly Parent

A volatility-managed portfolio holds less of an asset when its recent volatility is high. A recent estimate from many observations should forecast the next week's volatility better than a long one, so a rule that measures and acts each hour might control risk more tightly than one that acts each quarter. We test this claim on spot Bitcoin and Ether from 2016 to 2026. Each hour, the rule weights the two coins by their inverse volatility over the last 168 hourly bars, scales the book down to a 40% volatility target, and trades only when a position moves 25% from its target. The repository's harness gives it the verdict "paper trade": its Sharpe ratio over Treasury bills is 0.75 $\pm$ 0.30 net of costs, and its deflated Sharpe ratio is 0.984 over three trials. The claim is nevertheless refuted. Its quarterly parent, with a 90-day window, has a Sharpe ratio of 1.10, and a test of the difference gives $p = 0.01$. The hourly rule's drawdown is 72.8%, against the parent's 61.0%. A week of hourly bars explains more of the next week's variance than 90 daily bars do, but its QLIKE loss is no smaller, and over the next 90 days it is two to three times as large. Weeks of high volatility paid as much reward per unit of risk as calm weeks, so cutting them did not help. Before costs, acting each hour on a one-week window gives up 0.21 of the parent's Sharpe ratio, and costs take 0.19 more. A bad hourly bar in one copy of the data left the first recorded run with 38% more wealth.

**Status:** Preprint. Work left: #1919 (crypto factors).

## Introduction

A volatility target is one of the simplest risk controls in practice. A manager estimates an asset's recent volatility and holds less of the asset when that estimate is high. Two choices define such a rule: the window of the estimate and how often the rule acts. A short window on frequent bars reacts quickly to a change in volatility. A long window on daily bars reacts slowly, but its estimate is less noisy. Studies of volatility forecasts measure variance from intraday returns (Corsi, 2009, and Patton, 2011), whereas studies of volatility-managed portfolios mostly use monthly or daily rules. This paper asks whether the faster choice pays in a market that trades every hour.

The strategy is [`crypto-vol-managed-hourly`](https://open-familyoffice.com/strategies/crypto-vol-managed-hourly.html), from this repository's registry. It revises [`crypto-vol-managed`](https://open-familyoffice.com/strategies/crypto-vol-managed.html), which we call its *parent*. The parent weights Bitcoin and Ether by inverse 90-day volatility at each quarter's start, scales the book down to a 40% volatility, and has [a paper of its own](../crypto-vol-managed/README.md). The revision measures the same quantities on the last week of hourly bars, and acts each hour. Its thesis, written before the test, expected a realised volatility nearer to 40%, a drawdown under 60%, and a Sharpe ratio above the parent's. It also stated that a pass against bills alone would not support the claim, because any rule that held these two coins over this span beat bills.

The recorded backtest gives the strategy the verdict "paper trade", which lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper. The strategy's own write-up already reports that the backtest refuted its thesis. So the questions here are where the shortfall comes from, whether it is more than chance, and what the verdict does and does not say.

The contributions are these:

- A replication of the recorded backtest, which matches it on each of 104,488 hours, and an account of a bad hourly bar that changed the first record (#2414).
- A comparison with the parent on the 3,994 days that both cover, with a test of the difference in Sharpe ratios and a regression on the parent.
- A test of the two steps of the claim: whether a week of hourly bars forecasts variance better than 90 daily bars, and whether the reward for risk is lower in weeks of high volatility.
- A grid of 19 other windows and trading frequencies and three other buffers, before and after costs, which locates the shortfall.
- The effect of a harness defect, fixed in #2401, that annualised crypto's hourly volatility as a weekday session.

The paper bears on research questions 10 and 13 in [`docs/research-questions.md`](../../docs/research-questions.md), on volatility scaling and on the strategies with the verdict "paper trade".

## Related work

Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) scale each factor's monthly excess return by the inverse of its previous month's realised variance. Their argument is that variance is predictable while the mean return does not rise with it, so the managed factor takes more risk when the reward per unit of risk is higher. Both parts of the argument can be tested on this rule's own data. The strategy names their paper as its source. Its rule differs in four ways: it targets volatility, not variance, it never levers up, it acts each hour, and it runs on two coins in a sample that starts after theirs ends.

Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) compare 103 volatility-managed strategies with their unscaled versions, and find that scaling raises the Sharpe ratio in 53 cases and lowers it in 50. Their result is the reason that this paper compares the rule with its parent and with simple nulls, not only with bills. Harvey et al. (2018, [review](../../docs/literature/impact-of-volatility-targeting.md)) scale assets to a constant volatility with a daily estimate. They find a higher Sharpe ratio for equities and credit, and no gain for bonds, currencies or commodities. Crypto is not in their sample.

The strategy's thesis cites Patton (2011, [review](../../docs/literature/patton-volatility-forecast-comparison.md)) for the use of hourly bars. Patton's result is about how to score a forecast, not about which forecast is better. He shows that a loss ranks forecasts correctly under any conditionally unbiased proxy of the true variance only if it belongs to one class, which holds MSE and QLIKE. Under other losses, a proxy from more intraday returns distorts the ranking less. The claim that a week of hourly returns forecasts better than 90 daily returns is thus the strategy's own step, and this paper tests it with Patton's losses. Corsi (2009, [review](../../docs/literature/corsi-har-rv.md)) models daily realised volatility as a sum of daily, weekly and monthly (22-day) parts. For USD/CHF their weights are 0.352, 0.323 and 0.235, so the part beyond the last week carries about a quarter of the weight. He tests horizons of up to two weeks.

Two reviewed works bear on the claim from other sides. Baur and Dimpfl (2018, [review](../../docs/literature/asymmetric-volatility-cryptocurrencies.md)) find that in most of the 20 largest coins, positive shocks raise volatility more than negative ones, the opposite of equities, with only weak evidence for Bitcoin and Ether. Where that holds, a volatility target cuts exposure after gains, not after losses. Wołyniak and Ślepaczuk (2026, [review](../../docs/literature/forecast-error-to-trading-outcomes.md)) find on hourly Bitcoin that a lower forecast error does not give a better trading result. This paper finds the same for a forecast of variance.

Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find that a third of the coins traded from 2014 to 2021 left the market, most at a total loss. Bitcoin and Ether are the two largest survivors, chosen with hindsight. The evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). For the difference between two Sharpe ratios, we use the test of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)). Two earlier papers of this project cover the family: [the parent's](../crypto-vol-managed/README.md) and [the trend condition's](../crypto-vol-managed-trend/README.md). A third, [How long must a paper trade run?](../paper-trading-length/README.md), gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is a run's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. Crypto trades every day, so a year has 365 daily periods and 8,760 hourly ones. The *Sharpe ratio* in this paper is over bills: the mean daily excess return over its standard deviation, times $\sqrt{365}$. Its standard error is Lo's (2002) error for independent, normal returns. The *Sortino ratio* is the mean daily return over the downside deviation, with a target return of zero, times $\sqrt{365}$. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. *Gross exposure* is the sum of the absolute weights in the coins, and the rest of the capital earns the bill rate. *Turnover* is the mean of the summed absolute weight changes.

**The verdict.** The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and tax. The benchmark is cash, as for the parent, so each of these tests is against bills. *Look-ahead bias* is the use of data that was not public at the time of a trade. The harness plants an oracle that reads the future, and fails the run if it does not catch the oracle. *Survivorship bias* is a sample that keeps only the assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data, and the DSR allows for it by counting the trials. *In-sample* data is the data that a rule's source had, and *out-of-sample* data came later.

**The rule.** The strategy trades spot Bitcoin (`BTC-USD`) and Ether (`ETH-USD`), long only, at each hourly bar. Let $\sigma_i$ be the standard deviation of coin $i$'s last 168 hourly returns, times $\sqrt{8760}$. The book weights the coins in proportion to $1/\sigma_i$, and the weights sum to 1. Then the rule scales the book by

$$
s = \min\left(1, \frac{0.40}{\sigma_B}\right),
$$

where $\sigma_B$ is the yearly volatility of the weighted book over the same 168 hours. Let $w$ be a coin's target weight and $\tilde w$ its weight after the last hour's moves. The rule keeps $\tilde w$ while

$$
\left|\frac{w}{\tilde w} - 1\right| \le 0.25,
$$

and trades to $w$ otherwise. This *buffer* limits the trading. Ether has its first full window in May 2016, and the book holds at most Bitcoin before that. The parent is the same rule with a 90-day window on daily bars, acting at each quarter's first day, with no buffer.

**The trials.** The thesis fixed the window of one week, the target of 40% and the buffer of 0.25 before the test. The family `crypto-vol-managed` has three trials: the parent, the trend condition and this rule, and the DSR counts all three. The thesis was not blind to the sample, because its author read the records of the other two first.

**Data, costs and tax.** The prices are hourly bars from Coinbase Exchange, from January 2015 for Bitcoin and May 2016 for Ether. The record runs from 8 January 2015 to 9 December 2026, 104,488 hours. Each fill pays the fee of Coinbase Advanced's US Intro tier and half of a spread that the harness estimates each month from the bars' high-low range. The returns in this paper are net of costs and before tax. The harness applies the tax regime of the United Kingdom in its check of the mean excess return, with open positions not sold at the end.

**Two records.** The record that the strategy's pull request committed differs from the one in this paper. With the same rule and the same data context, a rerun on this machine changed two hours by more than two points. The bars of 2017-03-01 at 00:00 and 01:00 UTC returned +79.4% and $-17.0\%$ in the first record, and $-4.2\%$ and +4.4% in the rerun. The first pair comes from a bad Ether bar, not a Bitcoin one. Coinbase serves an ETH-USD close of 50.18 at 00:00, between two closes of 15.86. The first record's store held a copy of that bar from before the fetcher dropped it (#1698). The rule's volatility estimate rose after the spike, so it sold into it, and the two hours gained 49%. The first record ends with 38% more wealth than the rerun. The rerun's bar is also suspect, a fall of 9% between two equal closes, but its effect is small. Since #2414, the harness skips such a bar in any store, so every store gives the rerun's record. This paper uses the rerun, which the experiments rebuild to within $5 \times 10^{-8}$ in every hour (Appendix C).

**The annualisation that #2401 fixed.** The rule's first run realised a volatility of 68.5% against its 40% target. The cause was in the harness, which annualised every series as a weekday session of 1,764 hourly bars. On crypto's 8,760 hours a year, a target of 40% then acted as one of $0.40 \times \sqrt{8760/1764} \approx 89\%$. Issue #2401 fixed this before the recorded run. We report a version with an 89% target to show what the defect did.

**The daily comparison.** The harness stamps each bar at its start, so the daily close of a day is the close of its 23:00 hourly bar. We compound each day's 24 hourly returns into a daily return, and compare the rule with the parent's record on the 3,994 days that both cover, from 2 January 2016 to 8 December 2026. Each Sharpe ratio, drawdown and regression in this paper is on these days, with the parent's daily bill returns.

**The nulls.** Each null holds the same coins through the same simulation, at the same costs.

- *The parent:* its recorded run, on daily bars.
- *The parent on hourly bars:* the rule with a 2,160-hour (90-day) window, acting each quarter.
- *1/N:* equal weights in the coins that trade, reset each quarter.
- *Bitcoin held:* Bitcoin bought on the first day.

The regression of the rule's daily excess return on a null's,

$$
r^{\text{rule}}_t - r^f_t = \alpha + \beta\,(r^{\text{null}}_t - r^f_t) + \varepsilon_t,
$$

uses Newey–West standard errors at 10 lags (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)).

**The variance forecasts.** For each coin, once a week, we compute two forecasts of its yearly variance. The *hourly forecast* is the variance of the last 168 hourly returns, as the rule reads it. The *daily forecast* is the variance of the last 90 daily returns, as the parent reads it. The proxy of the true variance is the sum of squared hourly returns over the next 168 hours, or over the next 2,160 hours, made yearly (Patton, 2011). The *QLIKE* loss of a forecast $h$ against a proxy $\hat\sigma^2$ is

$$
L(\hat\sigma^2, h) = \frac{\hat\sigma^2}{h} - \log\frac{\hat\sigma^2}{h} - 1,
$$

which is 0 for a perfect forecast and penalises a forecast that is too low more than one that is too high. We also report the mean squared error (MSE) and the $R^2$ of the log proxy on the log forecast. The test of the gap in QLIKE losses uses Newey–West errors with 4 lags for the week and 13 for the next 90 days, whose windows overlap.

**The grid.** To locate the shortfall, we run the rule with four windows (24, 168, 720 and 2,160 hours) at five trading frequencies (hourly, daily, weekly, monthly and quarterly), on the same hourly bars, before and after costs. We also run the registered rule with buffers of 0, 0.1 and 0.5. These runs are a diagnostic. They are not recorded as trials, they do not change the strategy, and the verdict reads only the registered rule.

**Figures.** Figure 1 moves: it adds the quarters one year at a time, because its argument is about when the hourly rule fell behind.

## Does the rule pass the harness?

The rule passes every check that decides the verdict (Table 1). Its DSR is 0.984 over three trials, StepM rejects a zero alpha, and its mean excess return over bills after costs and UK tax is 0.0032% an hour. Almost all of the record falls after the end of its source's sample in 2015, and its Sharpe ratio there is 0.83 on the record's own hourly measure.

**Table 1.** The recorded backtest's checks (`backtests/crypto-vol-managed-hourly.json`, run on 2026-12-09). A warning does not change the verdict.

| Check | Result | Note |
| --- | --- | --- |
| Look-ahead oracle | pass | the harness caught the planted oracle |
| Deflated Sharpe ratio | pass | 0.984 against 0.95, over 3 trials |
| StepM on alpha | pass | rejects zero at a 10% family-wise error |
| Excess after costs and tax | pass | +0.0032% an hour over bills |
| Position | pass | mean gross exposure 72.3% |
| After the source | pass | 95,898 hours after 2015, Sharpe ratio 0.83 |
| Trading speed | pass | costs take 19% of the Sharpe ratio before costs |
| Crisis windows | pass | covers the Covid crash, not 1998 or 2008 |
| Tail exponent | warning | lower tail exponent 2.21 $\pm$ 0.03, below 4 |
| Competitor | warning | mean excess over Bitcoin held is $-0.0044\%$ an hour |
| Data quality | warning | 171 suspect moves in Bitcoin's hourly bars, 112 in Ether's |

None of these checks compares the rule with its parent. The harness does report that the rule's mean return is below that of a fixed holding of the coins at the same mean exposure, by 0.0018% an hour, but no gate reads that number. The tail exponent of 2.21 means that the fourth moment of the returns may not exist, so the DSR, which uses the kurtosis, may overstate its confidence. The data-quality warning counts the suspect moves, but the backtest uses the bars as they are, and one of them changed the first record.

## Does the hourly rule beat its quarterly parent?

The hourly rule fails the test that its thesis set (Table 2). Its Sharpe ratio is 0.75, against 1.10 for the parent, and its maximum drawdown is 72.8%, against 61.0%. Its realised volatility is 44.3%, against 46.5%, so it is nearer to the 40% target by only 2.2 points. The rule turns 1 into 16.9 over the 3,994 days, and the parent turns 1 into 105.8.

**Table 2.** Each run from 2016-01-02 to 2026-12-08, 3,994 days, net of costs. Sharpe ratios are over bills.

| Run | Yearly return | Volatility | Sharpe ratio | Sortino ratio | Maximum drawdown | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- |
| **Rule** | **29.5%** | **44.3%** | **0.75 $\pm$ 0.30** | **1.16** | **72.8% $\pm$ 11.7%** | **72.9%** |
| Rule, before costs | 40.6% | 44.3% | 0.94 $\pm$ 0.30 | 1.44 | 70.0% $\pm$ 11.6% | 72.9% |
| Parent | 53.1% | 46.5% | 1.10 $\pm$ 0.30 | 1.72 | 61.0% $\pm$ 11.1% | 66.3% |
| Parent on hourly bars | 56.0% | 46.7% | 1.14 $\pm$ 0.30 | 1.78 | 65.1% $\pm$ 11.1% | 66.4% |
| 1/N | 68.7% | 74.3% | 1.05 $\pm$ 0.30 | 1.60 | 88.0% $\pm$ 8.9% | 100% |
| Bitcoin held | 53.5% | 66.8% | 0.94 $\pm$ 0.30 | 1.45 | 83.8% $\pm$ 9.9% | 100% |
| Rule before #2401 | 49.2% | 64.1% | 0.91 $\pm$ 0.30 | 1.38 | 85.4% $\pm$ 9.6% | 95.2% |

The parent on hourly bars nearly reproduces the parent's record, with a Sharpe ratio of 1.14 against 1.10. So the shortfall does not come from the bars, but from the window and the frequency of the hourly rule. Its mean exposure is higher than the parent's, 72.9% against 66.3%, so the hourly rule did not simply hold less crypto. It held about as much, at worse times.

Unlike the trend condition of the family's second trial, this shortfall is unlikely to be chance. The gap in the Sharpe ratio to the parent is $-0.35$ with a standard error of 0.13, and the test of Ledoit and Wolf (2008) gives a $p$-value of 0.010. To the parent on hourly bars, the gap is $-0.38$ with $p = 0.006$, and to 1/N, $-0.29$ with $p = 0.017$. Only against Bitcoin held is the gap, $-0.19$, within chance ($p = 0.26$). A regression on the parent gives a beta of 0.85 and an alpha of $-10.1\%$ a year, with a standard error of 5.8% (Table 3). The hourly rule is thus a close copy of its parent that loses about a tenth of its capital a year to it.

**Table 3.** Regressions of the rule's daily excess return on a null's, 3,994 days, with Newey–West standard errors at 10 lags. The alpha is yearly.

| Null | Alpha | Standard error | t-statistic | Beta | $R^2$ |
| --- | --- | --- | --- | --- | --- |
| Parent | $-10.1\%$ | 5.8% | $-1.73$ | 0.85 | 0.80 |
| Parent on hourly bars | $-11.4\%$ | 6.0% | $-1.90$ | 0.84 | 0.79 |
| 1/N | $-8.7\%$ | 5.5% | $-1.58$ | 0.54 | 0.82 |
| Bitcoin held | $-2.1\%$ | 7.7% | $-0.27$ | 0.56 | 0.72 |

## When did it fall behind?

The hourly rule fell behind its parent steadily, not in one episode (Figure 1). Let the gap of a quarter be the rule's log return less the parent's. The gaps sum to $-1.83$ over 44 quarters, and the rule is behind in 29 of them. The first eight quarters give $-0.51$, most of it in the first quarter of 2017, when the parent gained 186.5% and the rule 94.7%. The 36 quarters from 2018 give $-1.32$, and the rule is behind in 24 of them.

![The hourly rule fell behind its quarterly parent in 29 of 44 quarters, by 1.83 of log wealth, 1.32 of it after 2017, in rising and in falling quarters alike.](media/gap.svg)

**Figure 1.** The gap in log wealth between the hourly rule and its parent, net of costs. Top: each quarter's gap. A bar that points up is a quarter that the hourly rule won. Bottom: the running sum. The quarters appear one year at a time, and the last frame holds the whole sample.

The rule did not protect the falls, which was the purpose of its faster scale. In the 20 quarters when the parent fell, the hourly rule fell further in 15, and these quarters give $-0.99$ of the total gap. The 24 rising quarters give $-0.84$. From 2018, the falling quarters give $-0.91$ and the rising ones $-0.41$. The largest losses in falls were in the second and third quarters of 2018, the second quarter of 2022 and the third quarter of 2024. A fall in which volatility first rises and then calms suits a slow estimate. The hourly scale cuts after the first shock and buys back in the calm that follows, before the next fall, whereas the parent's scale stays low for the whole quarter.

**Table 4.** Each year's return and volatility, from the daily returns, net of costs. 2026 ends on 8 December.

| Year | Hourly rule: return | Hourly rule: volatility | Parent: return | Parent: volatility | Bitcoin held: return |
| --- | --- | --- | --- | --- | --- |
| 2016 | +40.8% | 40.2% | +61.5% | 33.7% | +123.4% |
| 2017 | +766.6% | 45.0% | +1,163.6% | 72.1% | +1,324.2% |
| 2018 | $-64.2\%$ | 45.6% | $-47.8\%$ | 41.3% | $-73.4\%$ |
| 2019 | +19.7% | 49.0% | +57.5% | 43.3% | +94.1% |
| 2020 | +223.4% | 49.8% | +173.5% | 54.7% | +304.6% |
| 2021 | +64.6% | 43.0% | +101.6% | 50.5% | +59.4% |
| 2022 | $-52.3\%$ | 44.8% | $-38.1\%$ | 37.8% | $-64.2\%$ |
| 2023 | +88.9% | 38.4% | +90.5% | 36.0% | +155.8% |
| 2024 | +31.8% | 44.2% | +75.0% | 43.9% | +120.8% |
| 2025 | $-9.4\%$ | 41.8% | $-12.7\%$ | 41.1% | $-6.3\%$ |
| 2026 | $-43.4\%$ | 42.7% | $-36.5\%$ | 42.9% | $-46.0\%$ |

Table 4 shows the part of the claim that held. The hourly rule's yearly volatility stays between 38.4% and 49.8%, whereas the parent's ranges from 33.7% to 72.1%. So the hourly scale did control risk more tightly from year to year, as the thesis expected. But the tighter band sits above the target, and the hourly rule earned less than the parent in nine of the eleven years. The write-up of the strategy reported a volatility of 93.6% for 2017. That figure came from the bad tick of the first record, and on the rerun it is 45.0%.

Before 2018, the two rules have similar Sharpe ratios: 3.12 $\pm$ 0.71 for the hourly rule and 2.94 $\pm$ 0.71 for the parent, over 730 days. From 2018, over 3,264 days, they are 0.25 $\pm$ 0.33 and 0.58 $\pm$ 0.33, with yearly returns of 3.7% and 20.2%. The hourly rule's Sharpe ratio since 2018 is also below that of Bitcoin held, 0.50.

## Does a week of hourly bars forecast variance better?

The first step of the mechanism is that a week of hourly bars forecasts the next week's variance better than 90 daily bars. The data support it only in part (Table 5 and Figure 3). The hourly forecast explains more of the variation in the next week's log variance, with an $R^2$ of 0.48 for Bitcoin against 0.23, and 0.43 for Ether against 0.26. Its QLIKE loss, however, is about the same: 0.52 against 0.54 for Bitcoin and 0.40 against 0.38 for Ether, and neither gap is significant. On the MSE, the daily forecast is the better one for both coins.

![A week of hourly bars explains more of the next week's variance, but its loss is no smaller, and over the next 90 days, the parent's horizon, it is far worse.](media/forecasts.svg)

**Figure 3.** The mean QLIKE loss of two forecasts of each coin's variance, one forecast a week. The proxy is the sum of squared hourly returns over the next week or the next 90 days, made yearly. The labels give the $R^2$ of the log proxy on the log forecast.

**Table 5.** The two forecasts of a coin's yearly variance, one a week, from April 2015 (Bitcoin) and July 2016 (Ether) to 2026. The QLIKE gap is the hourly forecast's loss less the daily forecast's, with its Newey–West t-statistic.

| Coin | Proxy | Forecasts | QLIKE, hourly | QLIKE, daily | Gap t-statistic | $R^2$, hourly | $R^2$, daily | MSE, hourly | MSE, daily |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bitcoin | next week | 608 | 0.52 | 0.54 | $-0.35$ | 0.48 | 0.23 | 0.74 | 0.55 |
| Bitcoin | next 90 days | 597 | 1.13 | 0.38 | 3.86 | 0.18 | 0.17 | 0.57 | 0.18 |
| Ether | next week | 540 | 0.40 | 0.38 | 0.58 | 0.43 | 0.26 | 1.78 | 1.38 |
| Ether | next 90 days | 528 | 0.59 | 0.21 | 3.86 | 0.27 | 0.36 | 1.40 | 0.47 |

Patton (2011) warns that the $R^2$ of log on log does not rank forecasts correctly under a noisy proxy, so we read the QLIKE and MSE losses as the evidence. The two losses disagree with the $R^2$ because the hourly forecast is often too extreme. The slope of the log proxy on the log hourly forecast is 0.69 for Bitcoin and 0.65 for Ether, so a week with twice the usual variance predicts a next week with only about 1.6 times the usual variance. QLIKE penalises the low forecasts after a calm week heavily, because the next week often brings a jump that a calm week cannot foresee. Over the next 90 days, the hourly forecast's QLIKE loss is two to three times the daily forecast's, with t-statistics of 3.86 for both coins. This is in line with Corsi (2009), whose model gives weight to the part of volatility beyond the last week, although he tests no horizon longer than two weeks. From 2018 the pattern is the same: the gaps for the next week are 0.03 and 0.04, with t-statistics of 0.72 and 1.01, and for the next 90 days 0.43 and 0.28, with t-statistics of 2.49 and 3.85.

The write-up of the strategy also proposed that noise between hours inflated the hourly estimate. We find no sign of this on the rerun. If hourly returns tended to reverse, the volatility from daily returns would be below the volatility from hourly returns. Their ratio is between 0.90 and 1.06 in each year from 2016 for Bitcoin, and between 0.91 and 1.07 for Ether. The gap that the write-up reported came from the bad tick.

## Does the reward for risk fall when volatility is high?

The second step of the mechanism, as Moreira and Muir (2017) state it, is that the mean return does not rise with variance, so that cutting risky periods raises the reward per unit of risk. In this sample the step fails at the weekly horizon (Table 6). We split the 621 weeks by the volatility of the unscaled book over the 168 hours before each week. The book's trailing volatility predicts its next week's well, with a rank correlation of 0.65. It does not predict the next week's return (rank correlation +0.03). But the weeks of high volatility paid as much reward per unit of risk as the calm ones. The ratio of the mean weekly return to its standard deviation is 0.19 in the calm third and 0.19 in the volatile third, and lowest, 0.06, in the middle third.

**Table 6.** The 621 weeks by the unscaled book's volatility over the 168 hours before each week, before costs. The weekly Sharpe ratio is the mean weekly return over its standard deviation, not made yearly.

| Third | Trailing volatility | Next week's volatility | Mean weekly return | Median weekly return | Weekly Sharpe ratio | Share of weeks that rose | Rule's exposure |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Calm | 11% to 44% | 41.9% | 1.5% | 0.7% | 0.19 | 54% | 95% |
| Middle | 45% to 68% | 62.2% | 0.6% | 1.2% | 0.06 | 55% | 76% |
| Volatile | 68% to 464% | 85.4% | 2.2% | 1.3% | 0.19 | 61% | 46% |

The rule held 46% of its capital in the volatile third and 95% in the calm third. Since the volatile weeks were no worse a bet per unit of risk, cutting them lowered the return about as much as it lowered the risk, and the costs of the cut came on top. The parent's [paper](../crypto-vol-managed/README.md) found the same at its own horizon: trailing volatility predicted the next quarter's volatility but not its return. A volatility target on these coins thus controls risk, but does not raise the reward for it.

## Which change lost: the window, the frequency or the costs?

The grid separates the three changes from the parent (Figure 2 and Table 7). It shows that the shortfall comes from frequent action on a short window, and that costs are a little under half of it. With a 90-day window, acting each hour gives a net Sharpe ratio of 1.01, close to the parent's 1.10. With the registered one-week window, the rule falls to 0.75, and with a one-day window to $-0.82$. At each frequency, the shorter window has the lower net Sharpe ratio, except when the rule acts each quarter.

![Acting each hour on a 90-day window, the rule nearly matches its parent. On the registered one-week window it falls to 0.75, and on a one-day window it loses money.](media/grid.svg)

**Figure 2.** Net Sharpe ratios over bills, 2016 to 2026. Left: the rule with four windows (dots) at five trading frequencies, and before costs (open rings). The large dot is the registered rule. The thin line is the parent. Right: the registered rule with four buffers.

Before costs, the registered rule's Sharpe ratio is 0.94, against 1.15 for the parent on hourly bars before costs. So the hourly rule gives up 0.21 before any cost, and costs take another 0.19. Before costs, the rule's Sharpe ratio is 1.16 when it acts each quarter and 0.94 when it acts each hour with the one-week window, and 1.15 and 1.04 with the 90-day window. A rule that acts often cuts after each spike in volatility, and Table 6 shows that such cuts gave up reward, not only risk.

The buffer decides how much the costs take. With no buffer, the rule trades 3.9 times as much and its net Sharpe ratio is 0.15. With the registered buffer of 0.25 it is 0.75, and with a buffer of 0.5 it is 0.90. A wider buffer moves the rule towards the parent, because it trades less often. These comparisons are not evidence for any of these versions. The 19 other cells and three other buffers share one sample, and the best of them, a one-day window that acts each quarter, has a Sharpe ratio of 1.18, which is only 0.08 above the parent. To choose it now would be data snooping.

## What did the fix of #2401 change?

The defect that #2401 fixed made the target act as one of about 89%. With that target, the rule held 95.2% of its capital on average, its volatility was 64.1%, its drawdown 85.4%, and its Sharpe ratio 0.91 (Table 2). The fix brought the volatility down to 44.3% and the drawdown to 72.8%, but it also lowered the Sharpe ratio, to 0.75. A rule that was nearly fully invested earned nearly the coins' own premium, and Bitcoin held has a Sharpe ratio of 0.94. So the fix made the target work as designed, and that showed the design's cost.

## What do costs and equity factors explain?

Costs take 8.2% a year of the rule's return, and 19.8% of its Sharpe ratio before costs. The turnover is 0.096% of the book an hour, about 8.4 times the book a year. Most of this is the cost of acting often, because the grid's hourly rule with a 90-day window pays only 0.03 of its Sharpe ratio to costs.

The harness fits the rule's excess return on the Fama–French five factors plus momentum (#1842), over 2,970 days, with each weekend's return joined to the next weekday's. The factors explain 8.4% of the variance. The rule loads 0.52 ($\pm$ 0.07) on the US stock market, 0.19 ($\pm$ 0.08) on size and $-0.51$ ($\pm$ 0.11) on profitability. Its loading on US stock momentum is $-0.06$ ($\pm$ 0.05). The alpha is 32.3% a year ($\pm$ 13.5%). As for its parent, the alpha says only that the rule is not a tilt of US equities. It holds the premium of crypto itself, which needs crypto factors, such as those of Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)), to describe (#1919).

## Discussion

The results fit one account. A week of hourly bars sees a change in volatility sooner than 90 daily bars do, and it holds the rule's yearly volatility in a narrower band. But it forecasts the next week no better on the QLIKE loss, and the long-run level of volatility much worse. And the volatile weeks it cuts paid as much per unit of risk as the calm ones. So the faster scale moved the rule's exposure without improving its timing, and each move paid a cost. The parent's slow scale earned more because it moved less. This is in line with Cederburg et al. (2020), for whom volatility scaling is often neutral or harmful against the unscaled asset. It also suggests that the gain that Moreira and Muir (2017) report at a monthly horizon does not carry over to a weekly one in this market.

**The claim and who loses.** The thesis named as losers the holders of a fixed position, who keep their full size through each volatility spike. For such holders to lose to the rule, the spikes must be poor bets. In this sample they were not: the volatile third of weeks had the highest mean return, and the book rose in 61% of them. In falls, the hourly rule bought back in the calm between shocks, and lost more than the parent in 15 of 20 falling quarters.

**What the verdict means.** The verdict "paper trade" follows from the protocol, which tests this family against cash. It should be read as a statement about a holding of crypto with a volatility target, for which the quarterly parent is the better and the cheaper version. The verdict was also sensitive to the data. One bad hourly bar left the first record with 38% more wealth and raised its DSR from 0.984 to 0.991. A rule that resizes each hour reads every bar, so a bad bar reaches it in a way that it does not reach a quarterly rule.

**What could make it fail.** The first risk is the one that the sample shows: the rule may go on trailing its parent by about 10% a year. Second, costs may be higher than the estimate, and the rule trades about eight times its book a year. Third, bad bars: on a live feed, one spike could move the book before anyone sees it. Fourth, the premium of crypto over bills may be smaller than it was. The rule's Sharpe ratio fell from 3.12 before 2018 to 0.25 after. Fifth, a change in the market's rules, such as a new tax on each trade, would hurt this rule most in the family. Capacity is not a constraint at the sizes of this project, because the rule trades the two most liquid coins. Crowding is also unlikely to matter, because we find no edge in its timing for others to crowd out.

**What would refute it, and what already has.** The thesis named two refutations before the test: a Sharpe ratio that is not above the parent's, or a drawdown that is not smaller. Both occurred. The Sharpe ratio is 0.35 below the parent's, with $p = 0.01$, and the drawdown is 11.8 points larger.

**What paper trading must show.** The paper-trading-length paper gives a fixed length of $6.18/S^2$ years for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the rule's 0.75 that is 10.9 years, and at the 0.25 since 2018 it is 103 years. Even that test would show only that the rule beats bills. To show that it beats its parent, a paper trade would need to reverse a gap that is already significant. If the true gap had the size measured here, a paper trade of about 10.3 years would show it, but no length of paper trade would make the rule the better choice. The rule should not go live on this evidence. If it trades on paper, the record should keep two things beside it each week: the parent's return, and each hourly bar that the data-quality check flags.

## Limitations

- **Two survivors.** Bitcoin and Ether were chosen in 2026, knowing that they are the two largest coins. Their premium over bills, which drives every result against bills, is the premium of winners.
- **Bad bars.** The hourly bars before 2018 hold runs of equal closes and suspect moves, and two copies of the data differed at one hour. The harness now skips that bad Ether bar in any copy (#2414), so the record no longer depends on the copy. The Bitcoin bar at the same hour stays, and the results from 2018 lead to the same conclusion.
- **Estimated spreads.** The spreads are range estimates from the bars, not quoted spreads (#1175). Lower costs would narrow the gap by up to 0.19, but the 0.21 that the rule gives up before costs would remain.
- **One sample for the diagnostics.** The grid's 22 other versions share one sample with the rule, so their ranking carries noise. The quarterly versions vary from 1.08 to 1.18 for no reason that the thesis gives.
- **A proxy from the same bars.** The variance proxy and the hourly forecast both use hourly bars, which favours the hourly forecast if anything. The daily forecast still wins on the 90-day proxy.
- **Fat tails.** The lower tail exponent is 2.21, so the standard errors from Lo (2002), and the DSR's allowance for kurtosis, are likely too confident.
- **US equity factors only.** Crypto factors are open (#1919).

## Conclusion

Measuring the volatility of Bitcoin and Ether on a week of hourly bars, and acting each hour, did not improve on a quarterly rule with a 90-day window. The hourly rule holds its yearly volatility in a narrower band, but its Sharpe ratio is 0.75 against the parent's 1.10, with $p = 0.01$, and its drawdown is 72.8% against 61.0%. About 0.21 of the gap comes before costs, because the volatile weeks that the rule cut paid as much per unit of risk as the calm ones, and 0.19 comes from costs. The week of hourly bars forecasts the next week's variance no better on the QLIKE loss, and the next 90 days much worse. The verdict "paper trade" measures the coins' premium over bills, and a faster scale is not a better one in this market.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Baur, D. G., & Dimpfl, T. (2018). *Asymmetric volatility in cryptocurrencies*. Economics Letters, 173, 148–151. [doi.org/10.1016/j.econlet.2018.10.008](https://doi.org/10.1016/j.econlet.2018.10.008).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Corsi, F. (2009). *A simple approximate long-memory model of realized volatility*. Journal of Financial Econometrics, 7(2), 174–196. [doi.org/10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Patton, A. J. (2011). *Volatility forecast comparison using imperfect volatility proxies*. Journal of Econometrics, 160(1), 246–256. [doi.org/10.1016/j.jeconom.2010.03.034](https://doi.org/10.1016/j.jeconom.2010.03.034).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Wołyniak, J., & Ślepaczuk, R. (2026). *From forecast error to trading outcomes: A chronological decision-layer evaluation of frozen models in hourly Bitcoin*. arXiv preprint. [arXiv:2612.03609](https://arxiv.org/abs/2612.03609).

## Appendices

### Appendix A: Reproduce

The backtest pulls Coinbase's hourly `BTC-USD` and `ETH-USD` bars and FRED's `DTB3` into the local store, and records the rule. The experiments then rebuild the rule from the same store, check it against the record, and run the versions and the nulls in parallel processes. The parent comes from its own record, `backtests/crypto-vol-managed.json`. The figures read only the results.

```bash
uv run python scripts/backtest.py crypto-vol-managed-hourly
uv run python scripts/cryptovol_hourly_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_cryptovol_hourly.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt rule differs from its record by more than $10^{-6}$ in any hour. The largest difference is $5.0 \times 10^{-8}$, the rounding of the record. The runs take about ten minutes on 22 processes, and the script keeps them in a local file, so that a rerun of the measures does not run them again. The bootstrap uses seed 0. The record measures its Sharpe ratio on hourly returns over the whole span from 2015, and this paper on daily returns from 2016, so the two differ in the second digit. The code is in [`scripts/cryptovol_hourly_model.py`](../../scripts/cryptovol_hourly_model.py), [`scripts/cryptovol_hourly_experiments.py`](../../scripts/cryptovol_hourly_experiments.py) and [`scripts/cryptovol_hourly_figures.py`](../../scripts/cryptovol_hourly_figures.py), and the results are in [`results.jsonl`](results.jsonl).

Claude models, working as agents in this repository, wrote the strategy's thesis, the experiments and this text.

### Appendix B: The grid

**Table 7.** The net Sharpe ratio over bills of the rule at each trading frequency and window, with the Sharpe ratio before costs in brackets, 2016 to 2026. The registered setting is in bold.

| Frequency | 24 hours | 168 hours | 720 hours | 2,160 hours |
| --- | --- | --- | --- | --- |
| Hourly | $-0.82$ (0.91) | **0.75 (0.94)** | 0.97 (1.02) | 1.01 (1.04) |
| Daily | $-0.34$ (0.86) | 0.77 (0.96) | 0.94 (1.00) | 1.00 (1.02) |
| Weekly | 0.72 (0.90) | 0.81 (0.95) | 0.99 (1.06) | 1.04 (1.06) |
| Monthly | 0.96 (1.02) | 1.00 (1.04) | 1.01 (1.05) | 1.03 (1.05) |
| Quarterly | 1.18 (1.20) | 1.14 (1.16) | 1.08 (1.11) | 1.14 (1.15) |

**Table 8.** The registered rule with four buffers, net of costs.

| Buffer | Sharpe ratio | Yearly return | Maximum drawdown | Turnover an hour |
| --- | --- | --- | --- | --- |
| 0 | 0.15 | $-0.4\%$ | 87.3% | 0.37% |
| 0.1 | 0.67 | 24.7% | 71.4% | 0.14% |
| **0.25** | **0.75** | **29.5%** | **72.8%** | **0.10%** |
| 0.5 | 0.90 | 39.8% | 70.9% | 0.05% |

### Appendix C: The two records

**Table 9.** The record that the strategy's pull request committed ([5a46fbb8](https://github.com/8W9aG/open-familyoffice/blob/5a46fbb81be7da200c677edfa6dfda7cb07e5506/backtests/crypto-vol-managed-hourly.json)) and the record that this paper renews, on the record's own hourly measures. Both have the same fingerprint, the same data context and the verdict "paper trade".

| Measure | Committed record | Renewed record |
| --- | --- | --- |
| Run | 2026-12-09 16:32 UTC | 2026-12-09 18:41 UTC |
| Last hour | 2026-12-09 15:00 | 2026-12-09 17:00 |
| Wealth multiple | 32.1 | 23.2 |
| Yearly return | 33.8% | 30.2% |
| Volatility | 48.8% | 42.8% |
| Sharpe ratio | 0.78 | 0.78 |
| Maximum drawdown | 73.4% | 73.4% |
| Deflated Sharpe ratio | 0.991 | 0.984 |
| Return at 2017-03-01 00:00 | +79.4% | $-4.2\%$ |
| Return at 2017-03-01 01:00 | $-17.0\%$ | +4.4% |

The other hours that differ by more than $10^{-6}$ follow from the two above, through the buffer's path, until September 2026, and none of them differs by more than two points.
