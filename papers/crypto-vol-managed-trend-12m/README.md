# A Year-Long Trend Condition Still Misses the Recoveries: The 12-Month Revision of a Volatility-Managed Crypto Book

A trend condition that reads one quarter of prices turns off after a single bad quarter, and so can miss the first quarter of a recovery. A condition that reads a full year might avoid that error. We test such a condition on spot Bitcoin and Ether from October 2016 to December 2026. Each quarter, the rule holds a coin only after a rise over the last 365 days, at inverse-volatility weights and a 40% volatility target, with the rest in Treasury bills. The repository's harness gives the rule the verdict "paper trade": it earns 26.0% a year net of costs, with a Sharpe ratio over bills of 0.72 $\pm$ 0.31 and a deflated Sharpe ratio of 0.955 over four trials. The claim behind the rule is nevertheless refuted. On the same days, the same rule without the condition has a Sharpe ratio of 1.10 and a maximum drawdown of 61.0%, against the rule's 72.9%. The gap of $-0.38$ in the Sharpe ratio has a $p$-value of 0.049. Of 5,000 random gates that close as often as the condition, 67% have a Sharpe ratio at least as high, and 75% reach the deflated Sharpe ratio that the verdict asks for. The longer window did not keep the recoveries. Each recovery after a long bear market, in 2019, 2023 and 2026, started while the past year was still negative, and these quarters, with Ether's short early history, explain most of the shortfall. As for the 90-day version, the verdict measures the coins' premium over bills, not the value of the condition.

**Status:** Preprint. Work left: #1919 (crypto factors).

## Introduction

A rule that is long a volatile asset or in cash can pass a test against cash with no skill at all, if the asset rose enough over the sample. The informative test for a new condition on such a rule is against the same rule without the condition. This paper applies that test to a second trend condition on the same crypto book, after an earlier paper found that the first condition added nothing that could be measured.

The strategy is [`crypto-vol-managed-trend-12m`](https://open-familyoffice.com/strategies/crypto-vol-managed-trend-12m.html), from this repository's registry. It is a revision of [`crypto-vol-managed-trend`](https://open-familyoffice.com/strategies/crypto-vol-managed-trend.html), which held a coin only if the coin rose over the last 90 days. Both revise [`crypto-vol-managed`](https://open-familyoffice.com/strategies/crypto-vol-managed.html), which we call the *parent*. The parent holds Bitcoin and Ether at inverse-volatility weights, scaled down to a 40% volatility, and has [a paper of its own](../crypto-vol-managed/README.md). The 90-day revision also has [a paper](../crypto-vol-managed-trend/README.md), which found that its condition could not be told from a random gate. Its strategy's write-up blamed the short window: the first quarter of a recovery follows a quarter of losses, so a 90-day condition is off when the recovery starts.

The thesis of the 12-month revision, written before its test, made the obvious change. A condition over 365 days stays on through a short fall inside a rising year, and turns off only in a bear market that has lasted most of a year. The thesis claimed that the rule would therefore keep the recoveries, still avoid the long bear markets of 2018 and 2022, and beat the parent on both the Sharpe ratio and the drawdown. It also stated that a pass against bills alone would not support the claim.

The recorded backtest gives the strategy the verdict "paper trade", and the project's rule is that each strategy with that verdict gets a paper. The strategy's write-up already reports that its thesis was refuted. The questions here are why the longer window failed, whether the failure is more than chance, and what the verdict says.

The contributions are these:

- A replication of the recorded backtests of the rule and of its parent on the rule's 3,720 days.
- A comparison with the parent and with equal weights, each at full size and at the rule's own mean exposure, and tests of each gap in the Sharpe ratio.
- A split of the gap to the parent by quarter and by the state of the gate, which shows where the 12-month window lost.
- A comparison with 5,000 random gates, which gives the chance distribution of the condition and the share of random rules that the harness's deflated Sharpe ratio would pass.
- A test of whether a coin's last year predicts its next quarter, and a diagnostic of other lookbacks, trading frequencies and quarterly calendars on the same days.
- A note on the trial itself: the paper on the 90-day rule had already reported a quarterly 365-day condition, as a diagnostic, before this rule was drawn.

The paper bears on research questions 10 and 13 in [`docs/research-questions.md`](../../docs/research-questions.md), on volatility scaling and on the strategies with the verdict "paper trade".

## Related work

The condition is the 12-month rule of time-series momentum. Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) find that, in each of 58 futures contracts, the past 12 months' excess return predicts the next month's, before costs. They report that the persistence lasts up to 12 months and partly reverses after that. The 12-month lookback is their main case, and their sample ends in 2009, before crypto traded. This rule differs from theirs in three ways. It holds for a quarter, not a month. It is long or in bills, never short. And it trades two coins, not 58 contracts. The step from their futures to a quarterly gate on two coins is the strategy's, not theirs.

Huang et al. (2020, [review](../../docs/literature/time-series-momentum-is-it-there.md)) dispute the evidence for time-series momentum. Asset by asset, they find significant predictability in few contracts. With equal weights, a rule that takes the sign of each asset's historical mean, with no predictability, earns nearly as much as the trend rule, although with volatility weights the trend rule earns more ($p = 0.07$). Hurst et al. (2017, [review](../../docs/literature/century-of-trend-following.md)) give the opposite weight of evidence: a simple trend rule made money in every decade from 1880 to 2016, after estimated costs. The concern of Huang et al. applies with more force here. A long-or-bills rule on two coins that rose greatly earns much of their premium whatever its timing. The random gates in this paper test the same concern by a different route.

The volatility scale comes from the parent. Harvey et al. (2018, [review](../../docs/literature/impact-of-volatility-targeting.md)) find that targeting a constant volatility raises the Sharpe ratio of equities and credit, and explain the gain by the leverage effect, in which volatility rises after losses. Baur and Dimpfl (2018, [review](../../docs/literature/asymmetric-volatility-cryptocurrencies.md)) report that, for most of the 20 large cryptocurrencies that they study, positive shocks raise volatility by more than negative ones, although few of the estimates are significant. Their estimates for Bitcoin and Ether are not significant, as the [90-day paper](../crypto-vol-managed-trend/README.md) reports from their full text. Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) give the regression of a managed portfolio on its unmanaged version, which we use. Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) find that volatility scaling lowers the Sharpe ratio about as often as it raises it, which is why the comparison with the unmanaged and the ungated versions matters.

Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find that a third of the coins traded from 2014 to 2021 left the market, most at a total loss. Bitcoin and Ether are survivors, chosen with hindsight. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)) report momentum across coins at horizons of weeks, which is a different horizon and a comparison across many coins, so it does not imply that one coin's last year predicts its next quarter.

The evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)), and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). For the difference between two Sharpe ratios, we use the test of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)). An earlier paper of this project, [How long must a paper trade run?](../paper-trading-length/README.md), gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is a run's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. Crypto trades every day, so a year has 365 daily periods. The *Sharpe ratio* in this paper is over bills: the mean daily excess return over its standard deviation, times $\sqrt{365}$. Its standard error is Lo's (2002) error for independent, normal returns. The *Sortino ratio* is the mean daily return over the downside deviation, with a target return of zero, times $\sqrt{365}$. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. *Gross exposure* is the sum of the weights in the coins on a day, and the rest of the capital earns the bill rate. *Turnover* is the mean of the summed absolute weight changes.

**The verdict.** The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). The verdict also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and tax. This strategy's benchmark is cash, as for the rest of its family, so each of these tests is against bills. *Look-ahead bias* is the use of data that was not public at the time of a trade, and the harness fails a run whose planted oracle that reads the future goes uncaught. *Survivorship bias* is a sample that keeps only the assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data, and the DSR allows for it by counting the trials. *In-sample* data is the data that a rule's source had, and *out-of-sample* data came later.

**The rule.** The strategy trades spot Bitcoin (`BTC-USD`) and Ether (`ETH-USD`), long only, at the first daily bar of each calendar quarter. Let $P_{i,t}$ be the close of coin $i$ on day $t$. The condition, which we also call the *gate*, is open for coin $i$ when

$$
\frac{P_{i,t}}{P_{i,t-365}} - 1 > 0.
$$

The open coins are weighted in proportion to $1/\sigma_i$, where $\sigma_i$ is the standard deviation of the coin's daily returns over the last 90 days, and the weights sum to 1. The book is then scaled by $\min(1, 0.40/\sigma_B)$, where $\sigma_B$ is the yearly volatility of the weighted book over the same 90 days. When one coin is open, it takes the whole book before the scale. When none is open, the book is in bills. The parent is the same rule with the gate always open.

**The span.** The 365-day window delays the rule's first trade to 2 October 2016, nine months after the parent's first. Ether trades on Coinbase from 18 May 2016, so it has no 365-day window until May 2017. In the first three quarters, the rule could therefore hold at most Bitcoin, whereas the parent held both coins. All comparisons in this paper use the rule's 3,720 days, from 2 October 2016 to 8 December 2026, and every null runs on the same days. The parent's figures therefore differ from those in its own paper, which starts in January 2016.

**The trials.** The lookback of 365 days is the main window of Moskowitz et al. (2012), and the thesis set it before the test. The family `crypto-vol-managed` has four trials: the parent, an hourly version, the 90-day revision and this rule. The DSR counts all four. The thesis was not blind to the sample. Its author had read the quarter-by-quarter results of the 90-day revision and of two rejected trend rules on these coins. The diagnostic grid of the 90-day paper, published on 8 December 2026, also included a quarterly 365-day condition, with a Sharpe ratio of 0.67 over that paper's longer span. That grid was not a trial, and the thesis does not cite it, but the result of this rule was in effect already public when it was drawn.

**Data, costs and tax.** The prices are daily closes from Coinbase Exchange. Each fill pays the fee of Coinbase Advanced's lowest US tier and half of a spread, as in the [parent's paper](../crypto-vol-managed/README.md). The harness estimates the spread each month from daily closes, highs and lows, with the estimator of Abdi and Ranaldo (2017, [review](../../docs/literature/abdi-ranaldo-chl-spread.md)). The returns in this paper are net of costs and before tax. The harness applies the tax regime of the United Kingdom in its check of the mean excess return, with open positions not sold at the end.

**The split at the source's date.** The rule's source, Moskowitz et al. (2012), has a sample that ends in 2009, so all of the test is out of sample for the source. We also split the sample at the end of 2017, where the family's other source, Harvey et al. (2018), ends its samples. That split also marks the end of the quarters in which Ether had no 365-day window.

**The nulls.** Each null holds the same coins through the same simulation, at the same costs.

- *The parent:* the same rule with no gate.
- *The parent at 77%:* the parent's weights times 0.766, the ratio of the two rules' mean exposures, with the rest in bills.
- *1/N:* equal weights in the coins that trade, reset each quarter, the naive benchmark of DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)).
- *1/N at 51%:* the same, at the rule's mean exposure, with the rest in bills.
- *Bitcoin held:* Bitcoin bought on the first day.

We also run the gate with no volatility target, to separate the two parts of the rule.

**The random gates.** A random gate takes the real gate's states, each one the set of coins that are open in a quarter, and deals them to the quarters in a random order. It therefore holds both coins, one coin and no coin in exactly as many quarters as the real gate. Only the timing is random. The first three quarters keep their own states, because Ether has no 365-day window then. In each quarter, a random gate holds the weights that the parent's rule gives to the open coins at that quarter's start. Each of the 5,000 gates runs through the full simulation with its own fills and costs. Run in the same way, the real gate gives the rule's returns exactly. For each random gate we also compute the harness's DSR, as if that gate and the parent were the family's only two trials.

**The asymmetry of volatility.** For each coin and each day $t$, let $\sigma^{+}_t$ be the volatility over the next 30 days, $\sigma^{-}_t$ the volatility over the 365 days before, and $z_t$ the day's return in units of that earlier volatility. The regression is

$$
\log \sigma^{+}_t = a + b \log \sigma^{-}_t + u \max(z_t, 0) + d \max(-z_t, 0) + \varepsilon_t.
$$

The leverage effect is $d > u$. The standard errors are those of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) with 30 lags, because the windows ahead overlap.

**Figures.** Figure 1 moves: it adds the quarters one year at a time, because its argument is about when the condition lost.

## Does the rule pass the harness?

The rule passes every check that decides the verdict (Table 1). Its DSR is 0.955 over four trials, just above the level of 0.95. StepM rejects a zero alpha, and the mean excess return over bills after costs and UK tax is 0.069% a day.

**Table 1.** The recorded backtest's checks (`backtests/crypto-vol-managed-trend-12m.json`, run on 2026-12-09). A warning does not change the verdict.

| Check | Result | Note |
| --- | --- | --- |
| Look-ahead oracle | pass | the harness caught the planted oracle |
| Deflated Sharpe ratio | pass | 0.955 against 0.95, over 4 trials |
| StepM on alpha | pass | rejects zero at a 10% family-wise error |
| Excess after costs and tax | pass | +0.069% a day over bills |
| Position | pass | mean gross exposure 50.8% |
| After the source | pass | all 3,720 days, mean excess +0.078% a day |
| Trading speed | pass | costs take 6% of the Sharpe ratio before costs |
| Crisis windows | pass | covers the Covid crash, not 1998 or 2008 |
| Shared pool | fail | in the market, it does not beat random entries at the same exposure ($p = 0.80$) |
| Tail exponent | warning | lower tail exponent 2.41 $\pm$ 0.18, below 4 |
| Competitor | warning | mean excess over Bitcoin held is $-0.104\%$ a day |
| Data quality and bad ticks | warning | 2 suspect moves a coin, 76 large daily moves |

None of these checks compares the rule with its parent. Two of them point at the problem without deciding the verdict. The rule's mean return is 0.037% a day below that of a fixed holding of the coins at the same mean exposure. And its returns while it is in the market do not beat random entries at the same exposure, so the rule does not qualify for the shared pool. The tail exponent adds a caution. At 2.41, the fourth moment of the returns may not exist, so the DSR, which uses the kurtosis, may overstate its confidence. With a DSR this close to the level, that caution matters.

## Does the condition improve the parent?

The condition fails the test that the thesis set for it, on both counts. The rule's Sharpe ratio is 0.72, against 1.10 for the parent over the same days, and its maximum drawdown is 72.9%, against 61.0% (Table 2). The thesis expected a Sharpe ratio above the parent's and a drawdown under 60%. The rule turns 1 into 10.6, and the parent turns 1 into 81.5.

**Table 2.** Each run from 2016-10-02 to 2026-12-08, 3,720 days, net of costs. Sharpe ratios are over bills. The last column is the final wealth from 1.

| Run | Yearly return | Volatility | Sharpe ratio | Sortino ratio | Maximum drawdown | Mean exposure | Wealth |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Rule** | **26.0%** | **39.7%** | **0.72 $\pm$ 0.31** | **1.12** | **72.9% $\pm$ 12.4%** | **50.8%** | **10.6** |
| Parent | 54.0% | 47.2% | 1.10 $\pm$ 0.31 | 1.72 | 61.0% $\pm$ 11.3% | 66.4% | 81.5 |
| Parent at 77% | 45.7% | 37.5% | 1.13 $\pm$ 0.31 | 1.79 | 50.2% $\pm$ 10.8% | 51.7% | 46.4 |
| Gate, no target | 24.8% | 64.1% | 0.63 $\pm$ 0.31 | 0.96 | 92.3% $\pm$ 10.1% | 76.1% | 9.5 |
| 1/N | 67.4% | 75.2% | 1.03 $\pm$ 0.31 | 1.58 | 88.0% $\pm$ 9.3% | 100% | 190.4 |
| 1/N at 51% | 49.5% | 41.8% | 1.11 $\pm$ 0.31 | 1.77 | 60.5% $\pm$ 11.1% | 53.2% | 60.2 |
| Bitcoin held | 52.9% | 67.7% | 0.93 $\pm$ 0.31 | 1.44 | 83.8% $\pm$ 10.2% | 100% | 76.0 |

The nulls at the rule's mean exposure make the comparison sharper. An investor who wanted less risk than the parent could have held 77% of it in every quarter. That book has about the rule's exposure, a yearly return of 45.7% against 26.0%, and a drawdown of 50.2% against 72.9%. Every null except the gate with no target has a higher Sharpe ratio than the rule, and each null at the rule's exposure also has a smaller drawdown. The gate with no target is the worst run in the table, which shows that the volatility scale, not the condition, is what limits the rule's losses.

Unlike the 90-day condition, the 12-month condition did measurable harm. The gap in the Sharpe ratio to the parent is $-0.38$ with a standard error of 0.19, and the HAC version of the test of Ledoit and Wolf (2008) gives a $p$-value of 0.049. Its authors note that this version can be liberal in small samples, which matters for a $p$-value this close to 0.05. To the parent at 77%, the gap is $-0.40$ ($p = 0.037$), and to 1/N at 51%, $-0.39$ ($p = 0.058$). These are five tests on one sample, so a $p$-value near 0.05 is weak evidence on its own. The regression of the rule's daily excess return on the parent's gives a beta of 0.68 and an alpha of $-6.7\%$ a year, with a standard error of 7.5% (Table 3). The rule is a smaller holding of its parent with a negative alpha that the sample cannot separate from zero.

**Table 3.** Regressions of the rule's daily excess return on a null's, 3,720 days, with Newey–West standard errors at 10 lags. The alpha is yearly.

| Null | Alpha | Standard error | t-statistic | Beta | $R^2$ |
| --- | --- | --- | --- | --- | --- |
| Parent | $-6.7\%$ | 7.5% | $-0.89$ | 0.68 | 0.65 |
| 1/N | $-4.1\%$ | 7.8% | $-0.52$ | 0.42 | 0.64 |
| Bitcoin held | $-2.3\%$ | 7.0% | $-0.33$ | 0.49 | 0.70 |

The longer window also did worse than the shorter one. Over the same 3,720 days, the registered 90-day condition has a Sharpe ratio of 0.85 and a drawdown of 63.2% (Table 6). Both trend windows lower the parent's Sharpe ratio, and the one that the thesis chose to improve on the other lowers it more.

## Where did the 12-month condition lose?

The condition lost in two places: in the first five quarters, when Ether had no 365-day window, and in the quarters that it spent in bills at the start of a recovery (Figure 1). Let the gap of a quarter be the rule's log return less the parent's. The gaps sum to $-2.04$ over the sample. The five quarters before 2018 give $-0.98$, and the first quarter of 2017 alone gives $-0.94$: the parent gained 186% in that quarter, and the rule, which could hold only Bitcoin, gained 12%.

![The 12-month condition lost 2.04 of log wealth against its parent: 0.98 before 2018, and 0.86 net in the 10 quarters that it spent wholly in bills.](media/gap.svg)

**Figure 1.** The gap in log wealth between the rule and its parent, net of costs. Top: each quarter's gap. A bar that points up is a loss avoided, and a bar that points down is a gain missed. Bottom: the running sum. The quarters appear one year at a time, and the last frame holds the whole sample.

The early loss is partly an effect of the data. Coinbase's Ether series starts in May 2016, so the 365-day condition could not be true for Ether until May 2017, whatever Ether did. In those quarters the gate held Bitcoin alone, and Ether led the rise. Without the first quarter of 2017, the Sharpe ratios are 0.72 for the rule and 0.92 for the parent, so the gap falls from 0.38 to 0.20. A longer history of Ether, from another venue, would change this part of the result, but not the rest.

From 2018, the condition avoided losses worth 0.94 of log wealth in 7 quarters, and missed gains worth 2.01 in 15 quarters. The net is $-1.07$, and the Sharpe ratio over those 3,264 days is 0.29 $\pm$ 0.33 for the rule and 0.58 $\pm$ 0.33 for the parent. So, unlike the 90-day condition, which was level with its parent from 2018, the 12-month condition lost in the later years too.

The quarters in bills explain most of that later loss. In the 10 quarters in which no coin was open, the gaps sum to $-0.86$. Three of them carry the losses: the second quarter of 2019 ($-0.68$), the first quarter of 2023 ($-0.33$) and the third quarter of 2026 ($-0.39$). Each started after a year of losses, and in each the parent gained between 41% and 98%. The two quarters in bills that paid, the first and the fourth of 2026, gave $+0.23$ and $+0.53$, and the fourth quarter is not complete. The thesis expected the 12-month window to keep the recoveries that the 90-day window missed. It did not: a recovery that follows a long bear market starts while the past year is still negative. A longer window moves the missed quarters from the recoveries after short falls to the recoveries after long ones, and in this sample the latter were the larger.

The thesis also named its own risk: a 12-month condition is late at a top. In the 19 quarters in which the gate held the same coins as the parent, the gaps sum to $+0.01$. These include the falls of the first quarter of 2018 and the fourth of 2025, which the rule took in full. In the falls of the fourth quarter of 2018 and the second of 2022, the gate held one coin, and the rule lost as much as the parent or more. In the 12 quarters in which the gate left one coin open, the gaps sum to $-1.20$, of which $-0.99$ falls in the first three quarters.

**Table 4.** Total return and maximum drawdown by crypto cycle, net of costs. The first cycle starts on 2 October 2016, and the last ends on 8 December 2026.

| Cycle | Rule | Rule drawdown | Parent | Parent drawdown | Bitcoin held | Bitcoin drawdown | Bills |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2016–2017 | +493% | 29.6% | +1,473% | 32.0% | +2,128% | 36.3% | +1.0% |
| 2018–2019 | $-59\%$ | 67.1% | $-18\%$ | 61.0% | $-48\%$ | 81.4% | +4.1% |
| 2020–2021 | +333% | 38.3% | +452% | 44.9% | +545% | 53.2% | +0.4% |
| 2022–2023 | $-17\%$ | 47.9% | +18% | 41.1% | $-8\%$ | 67.0% | +7.4% |
| 2024–2026 | +21% | 41.0% | $-3\%$ | 59.8% | +12% | 65.5% | +13.6% |

Table 4 shows the same pattern by cycle. In 2018 and 2019 the rule lost 59% against the parent's 18%, because it held through the fall of 2018 and was in bills for the rally of 2019. Its worst drawdown therefore ran from January 2018 into March 2020, and did not recover before the Covid crash. Only in the last cycle did the condition do what the thesis hoped. It was in bills for the falls of early and late 2026, and its drawdown in that cycle is 41.0% against the parent's 59.8%.

## Is the condition better than a random gate?

The condition's timing is no better than chance, and slightly worse than the typical random gate (Figure 2). The random gates have a median Sharpe ratio of 0.81, and 5% and 95% points of 0.47 and 1.13. The rule's 0.72 is below the median, and 67% of the random gates do at least as well. On the drawdown, 90% of them do at least as well as the rule's 72.9%. Only 7% of the random gates have a higher Sharpe ratio than the parent, so a gate that closes at random usually costs something, and this one cost a little more.

![67% of random gates that close as often do at least as well as the trend condition, and 75% of them reach the deflated Sharpe ratio that the verdict asks for.](media/placebo.svg)

**Figure 2.** The net Sharpe ratio over bills of 5,000 random gates. Each holds the parent's weights, with the real gate's states dealt to the quarters in a random order. The first three quarters keep their own states. The lines mark the rule and its parent.

The same draws show what the DSR measures here. Of the random gates, 75% reach a DSR of 0.95 in a family of two trials with the parent. In that family, the rule's own DSR is 0.967. These gates have no information about the future, by construction. They pass because they hold Bitcoin and Ether in about three quarters of the quarters, and the coins' premium over bills was large in this sample. The DSR is not wrong: the Sharpe ratio of such a rule over bills was probably above zero. It answers a different question from the one that the thesis asked. The share of 75% is for the DSR alone, in a family of two. We did not run StepM or the tax check on each random gate, and the recorded family has four trials, so the share that would receive the whole verdict is smaller.

## Does a coin's last year predict its next quarter?

The mechanism of the thesis is that a coin's return over the last year predicts its return over the next quarter. We find no clear sign of it at this horizon (Figure 3, left). Across the 79 coin-quarters, one coin at one quarter's start, the rank correlation between the two is $+0.05$. If the coin-quarters were independent, its standard error would be about 0.11, and the two coins move together, so the true error is larger.

![A coin's last 365 days do not predict its next quarter (rank correlation +0.05), and are not tied to its volatility over the same days (+0.15).](media/coins.svg)

**Figure 3.** Each mark is one coin at the start of one quarter, before costs. Left: the coin's log return over the next quarter against its log return over the last 365 days. Right: its yearly volatility over the last 365 days against the same return. The condition holds the coins to the right of the vertical line at 0.

The two sides of the gate differ in their means but not in their medians (Table 5). After a rising year, the mean return over the next quarter is 23.0%, against 15.5% after a falling year, and the mean log returns are 9.1% and 5.2%. The difference survives the removal of the largest value on each side: 19.3% against 10.5%. But the median is the same on both sides, 5.3% and 5.6%, and the coin rose in 52% of the quarters after a rising year against 62% after a falling one. So the open side had the larger gains when it gained, whereas the closed side gained more often. This is weak evidence for the mechanism, and less than it seems, because the coin-quarters on the closed side include the three recoveries in which the rule lost most.

**Table 5.** The 79 coin-quarters, by the sign of the coin's return over the last 365 days, before costs. The last quarter is not complete.

| Last 365 days | Coin-quarters | Mean next return | Median next return | Mean log return | Share that rose | Mean trailing volatility |
| --- | --- | --- | --- | --- | --- | --- |
| Rose (gate open) | 50 | 23.0% | 5.3% | 9.1% | 52% | 77% |
| Fell (gate closed) | 29 | 15.5% | 5.6% | 5.2% | 62% | 76% |

Even if the open side does earn more on average, a gate earns its keep only if the closed side earns less than bills. Here the closed side earned a mean of 15.5% a quarter, far above the bill rate. A long-or-bills rule gives up that return in full. This is the direct reason that the condition did not pay, whatever its ranking power: in this sample, a coin after a falling year was still a better holding than bills.

We also measured the response of volatility to gains and losses, with the 365-day window in place of the 90-day one. A daily loss of one standard deviation raises the log of the next 30 days' volatility by 0.110 for Bitcoin and 0.093 for Ether, and a gain of the same size raises it by 0.098 and 0.079. The differences, $-0.012$ ($t = -0.91$) and $-0.014$ ($t = -1.24$), point to a leverage effect, but neither is significant. As in the 90-day paper, the data show no significant asymmetry in either direction.

## Is the failure only a matter of window or lag?

The two trend windows that the family has tried both failed, so we check the rule at other lookbacks and trading frequencies, and with the quarter's start moved by one and two months. These runs are a diagnostic on the rule's own days. They are not recorded as trials, and the verdict reads only the registered rule.

![After costs the condition beats its parent in 5 of 20 settings, and before costs in 14. Moving the quarter's start moves the rule's Sharpe ratio from 0.72 to 1.02.](media/speed.svg)

**Figure 4.** Net Sharpe ratios over bills on the rule's days. Left: the condition at five lookbacks, with their lengths in days (dots), and the parent (bars), for four trading frequencies. Right: the registered rule and its parent when the quarters start in January, February or March. The large dots are the rule as registered.

No lookback rescues the quarterly rule (Figure 4, left, and Table 6). At a quarterly frequency, each of the five lookbacks, from 30 to 365 days, has a lower Sharpe ratio than the parent's 1.10, both after costs and before them. The 365-day window is not the worst of them, but it is below the 90-day window that it was meant to improve. A different window would not have changed the verdict on the thesis.

At higher frequencies the picture is the one that the 90-day paper reports. After costs, the condition beats its parent in 5 of 20 settings, all of them monthly, weekly or daily. The 365-day window beats the parent when it acts weekly (0.90 against 0.87) or daily (0.82 against 0.77), and ties it when it acts monthly. Before costs, the condition beats its parent in 14 of 20 settings (Table 7). So a coin's trend seems to carry information over days and weeks, which a rule that acts four times a year cannot use, and costs take most of it from a rule that acts fast enough. These comparisons share one sample with each other and with the 90-day paper's, so to choose a setting from them now would be data snooping.

The calendar matters as much as the condition (Table 8). With quarters that start a month later, the rule's Sharpe ratio is 0.92, and two months later, 1.02. The parent's moves only between 0.98 and 1.11. The rule makes 41 decisions, and a shift of their dates moves its Sharpe ratio by 0.30, nearly as much as the gap to the parent. The rule is below its parent on each of the three calendars, so the failure does not rest on the calendar, but its size does.

## What do costs and equity factors explain?

Costs matter a little more for the rule than for its parent, and they do not decide the result. The rule's turnover is 1.4 times the parent's, because the gate sells and buys back whole positions. The Sharpe ratio is 0.77 before costs and 0.72 after them, so costs take 6.5% of it, and 2.0% a year of the return. The parent's Sharpe ratio before costs is 1.13, so the rule fails before costs too.

The harness fits the rule's excess return on the Fama–French five factors plus momentum (#1842), over 2,534 days, with each weekend's return joined to the next weekday's. The factors explain 7% of the variance. The rule loads 0.47 ($\pm$ 0.09) on the US stock market, 0.20 ($\pm$ 0.09) on size and $-0.37$ ($\pm$ 0.10) on profitability. Its loading on US stock momentum is 0.08 ($\pm$ 0.04), small but about two standard errors from zero, which is the one trace of a trend exposure in the factor fit. The alpha is 23.3% a year ($\pm$ 12.4%). As for the parent, the alpha says only that the rule is not a tilt of US equities. It holds the premium of crypto itself, which needs crypto factors to describe (#1919).

## Discussion

The results fit the account that the 90-day paper gives, with one difference. Bitcoin and Ether earned a very large premium over bills from 2016 to 2026, most of it in a few quarters. A rule that held them for about three quarters of the time often earned enough of that premium to pass a test against bills: 75% of random choices of quarters reached the DSR that the verdict needs. The 12-month condition's own choice of quarters was slightly worse than the median random choice. The difference from the 90-day condition is that the 12-month condition also lost after 2018, because it sat in bills through the first quarter of each recovery that followed a long fall.

**Why the longer window failed.** The thesis treated the 90-day condition's misses as noise that a longer window would smooth out. They were not noise. A gate on the sign of a trailing return is off at the start of any recovery that follows a fall as long as its window. Lengthening the window changes which recoveries it misses, not whether it misses them. In a market whose largest quarters come at the turn from a bear market, as Bitcoin's and Ether's did in 2019, 2023 and 2026, every long-or-bills trend gate pays that cost. This agrees with Huang et al. (2020), whose point is that a trend rule can earn its assets' mean return without any predictability. Moskowitz et al. (2012) find that returns persist for up to 12 months and partly reverse beyond, which gives no reason to expect a window longer than 12 months to do better.

**The claim and who loses.** The thesis named the losers as holders who keep a coin through a year-long bear market, and sellers who leave a bull market after one bad quarter. For the first group to lose to this rule, a coin after a falling year must earn less than bills over the next quarter. In this sample it earned a mean of 15.5% a quarter, and rose in 62% of the quarters. At this horizon, the holders through the bear market were the winners.

**What the verdict means.** The verdict "paper trade" follows from the protocol, which tests this family against cash. It should be read as a statement about a holding of crypto with a volatility target, for which the parent is the better and simpler version. The DSR of 0.955 is also close to the level, over a family that has grown to four trials, and the fat lower tail makes it less certain than it looks. The harness's report of the excess over a fixed holding at the same exposure, and its pool check, both point at the problem, but neither is a gate. For a revision of an existing strategy, the informative comparisons are with the parent, with the parent at the same exposure, and with random gates that act as often.

**What could make it fail.** The first risk is the one that the sample shows: the condition may go on missing the first quarter of each recovery, in which case the rule is a smaller holding of its parent with lower returns. Second, the rule holds at full size through a fall that comes after a rising year, as in 2018 and 2025. Third, the premium of crypto over bills may be smaller than it was. The parent's Sharpe ratio fell from 3.68 before 2018 to 0.58 after. Fourth, a change in the market's rules, such as a ban on a venue or a new tax on gains, would reach this rule sooner than a holder, because it realises its gains more often. Capacity and crowding are small risks by comparison. The rule trades the two most liquid coins four times a year, and we have no sign that its timing holds an edge that others could crowd out.

**What would refute it, and what already has.** The thesis named two refutations before the test: a Sharpe ratio that is not above the parent's, or a drawdown that is not smaller. Both occurred, by margins of 0.38 and 11.9 points. The first gap is at the edge of significance on its own.

**What paper trading must show.** The paper-trading-length paper gives a fixed length of $6.18/S^2$ years for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the rule's 0.72, that is 11.9 years, and at the 0.29 since 2018, it is 75 years. Even that test would show only that the rule beats bills. To show that the condition adds to the parent, the paper trade must compare the two. If the true gap were the $-0.38$ measured here, and its error shrank with time as in this sample, a test that the condition harms the parent would need about 16 years. A paper trade cannot settle the question in a useful time, and the rule should not go live on the evidence of this backtest. If the rule is traded on paper, three things should be recorded each quarter beside it: the parent, the parent at the rule's exposure, and the return of each coin that the gate left out. The condition would gain support only if the coins that it leaves out did worse than bills, over enough quarters for the difference to exceed chance.

## Limitations

- **Two survivors.** Bitcoin and Ether were chosen in 2026, knowing that they are the two largest coins. Their premium over bills, which drives every result against bills, is the premium of winners.
- **A short Ether history.** Ether has no 365-day window on Coinbase until May 2017, which explains about half of the gap to the parent. A longer Ether series, from an unregulated venue, would add two quarters.
- **Few decisions.** The sample has 41 quarters and 79 coin-quarters, and the two coins move together. Three recoveries carry most of the later gap. The tests have little power against a small effect of either sign.
- **A trial already run.** The 90-day paper's diagnostic grid had reported a quarterly 365-day condition before this rule was drawn. The DSR counts the four recorded trials of the family, not the grid's settings or the trend rules that the thesis's author had read.
- **Fat tails.** The lower tail exponent is 2.41, so the standard errors from Lo (2002), and the DSR's allowance for kurtosis, are likely too confident.
- **Estimated spreads.** The spreads are range estimates from daily bars, which likely overstate the cost of Bitcoin. The registered rule fails before costs too, but the faster versions do not, so their net results depend on these estimates.
- **The random gates keep the marginal states only.** A random order breaks the persistence of the real gate from one quarter to the next. The share of 75% counts the DSR alone, in a family of two.
- **US equity factors only.** Crypto factors are open (#1919).

## Conclusion

A 12-month trend condition on a quarterly, volatility-managed holding of Bitcoin and Ether has the verdict "paper trade", and its thesis is refuted. Over the same days, its Sharpe ratio of 0.72 is below the 1.10 of the same rule without the condition ($p = 0.049$), and its drawdown of 72.9% is above the parent's 61.0%. It is also below the 90-day condition that it was meant to improve. The longer window did not keep the recoveries: each recovery after a long bear market started while the past year was negative, so the rule was in bills for it. About half of the gap comes from Ether's short history in 2016 and 2017. The condition's timing is slightly worse than the median of random gates that close as often, and 75% of those gates reach the deflated Sharpe ratio that the verdict asks for. The verdict came from the coins' premium over bills. Two trend windows have now lowered the parent's Sharpe ratio, and a further window would be one more trial with less reason to expect a gain.

## References

- Abdi, F., & Ranaldo, A. (2017). *A simple estimation of bid-ask spreads from daily close, high, and low prices*. The Review of Financial Studies, 30(12), 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084).
- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Baur, D. G., & Dimpfl, T. (2018). *Asymmetric volatility in cryptocurrencies*. Economics Letters, 173, 148–151. [doi.org/10.1016/j.econlet.2018.10.008](https://doi.org/10.1016/j.econlet.2018.10.008).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Hurst, B., Ooi, Y. H., & Pedersen, L. H. (2017). *A century of evidence on trend-following investing*. Journal of Portfolio Management, 44(1), 15–29. [doi.org/10.3905/jpm.2017.44.1.015](https://doi.org/10.3905/jpm.2017.44.1.015).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls Coinbase's `BTC-USD` and `ETH-USD` bars and FRED's `DTB3` into the local store, and records the rule and the rest of its family. The experiments then rebuild the rule and its parent from the same store, check them against the records, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py crypto-vol-managed-trend-12m --family
uv run python scripts/cryptovol_trend_experiments.py crypto-vol-managed-trend-12m
uv run python scripts/paper_figures.py
uv run pytest tests/test_cryptovol_trend.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt run of the rule differs from its record by more than $10^{-6}$ on any day, and likewise for the parent on every day after the rule's first. On that first day the parent's rebuilt run buys its book from cash, whereas its recorded run, which starts nine months earlier, only rebalances it. The largest difference on a compared day is $5.0 \times 10^{-8}$, the rounding of the records. The random gates and the bootstrap use seed 0. The record counts the periods in a year from the span of the data, and this paper uses 365, so the last digit of a yearly figure can differ. The record's Sortino ratio is lower than this paper's, because this paper's is not over bills. The code is in [`scripts/cryptovol_trend_model.py`](../../scripts/cryptovol_trend_model.py), [`scripts/cryptovol_trend_experiments.py`](../../scripts/cryptovol_trend_experiments.py), [`scripts/cryptovol_trend_figures.py`](../../scripts/cryptovol_trend_figures.py) and [`scripts/cryptovol_trend12_figures.py`](../../scripts/cryptovol_trend12_figures.py), and the results are in [`results.jsonl`](results.jsonl).

Claude models, working as agents in this repository, wrote the strategy's thesis, the experiments and this text.

### Appendix B: The diagnostic runs

**Table 6.** The net Sharpe ratio over bills and the maximum drawdown of the rule at each trading frequency and lookback, and of the parent at the same frequency, on the rule's days. The registered setting is in bold.

| Frequency | Parent | 30 days | 60 days | 90 days | 180 days | 365 days |
| --- | --- | --- | --- | --- | --- | --- |
| Quarterly | 1.10, 61.0% | 0.49, 72.7% | 0.56, 75.7% | 0.85, 63.2% | 0.78, 72.7% | **0.72, 72.9%** |
| Monthly | 0.94, 62.3% | 0.90, 49.3% | 0.79, 65.1% | 0.89, 55.1% | 1.05, 52.6% | 0.94, 51.7% |
| Weekly | 0.87, 64.3% | 1.04, 63.6% | 0.72, 60.4% | 0.72, 58.4% | 1.03, 51.0% | 0.90, 64.3% |
| Daily | 0.77, 65.2% | 0.11, 86.1% | 0.41, 77.1% | 0.43, 74.8% | 0.71, 60.8% | 0.82, 60.3% |

**Table 7.** The Sharpe ratio over bills in the same settings before costs, with no fee and no spread. The registered setting is in bold.

| Frequency | Parent | 30 days | 60 days | 90 days | 180 days | 365 days |
| --- | --- | --- | --- | --- | --- | --- |
| Quarterly | 1.13 | 0.56 | 0.63 | 0.93 | 0.84 | **0.77** |
| Monthly | 0.99 | 1.11 | 0.95 | 1.02 | 1.15 | 1.01 |
| Weekly | 0.94 | 1.54 | 1.10 | 0.98 | 1.23 | 1.04 |
| Daily | 0.93 | 1.57 | 1.32 | 1.15 | 1.21 | 1.13 |

**Table 8.** The registered rule and its parent on three quarterly calendars, net of costs.

| Quarters start in | Rule: Sharpe ratio | Rule: yearly return | Rule: drawdown | Parent: Sharpe ratio | Parent: yearly return | Parent: drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| January (registered) | 0.72 | 26.0% | 72.9% | 1.10 | 54.0% | 61.0% |
| February | 0.92 | 36.3% | 64.1% | 0.98 | 45.6% | 65.8% |
| March | 1.02 | 41.0% | 63.8% | 1.11 | 53.9% | 63.2% |
