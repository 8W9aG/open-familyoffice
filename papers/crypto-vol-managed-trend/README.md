# A Trend Condition That Random Gates Match: What a "Paper Trade" Verdict Against Bills Does Not Show

Volatility targeting earns part of its gain in equities because volatility rises after losses, so that the position falls after losses, as a momentum rule's would. If cryptocurrencies lack that pattern, a trend condition might supply it. We test such a condition on spot Bitcoin and Ether from 2016 to 2026. Each quarter, the rule holds a coin only after a rise over the last 90 days, at inverse-volatility weights and a 40% volatility target, with the rest in Treasury bills. The repository's harness gives the rule the verdict "paper trade": it earns 31.6% a year net of costs, with a Sharpe ratio over bills of 0.81 $\pm$ 0.30 and a deflated Sharpe ratio of 0.990. The claim behind the rule is nevertheless refuted. Its parent, the same rule without the condition, has a Sharpe ratio of 1.07, and its maximum drawdown is 69.0% against the rule's 67.3%. Holding 63% of the parent at all times gives the rule's mean exposure with a higher Sharpe ratio, 1.12, and a drawdown of only 49.8%. Of 5,000 random gates that close as often as the condition, 36% have a Sharpe ratio at least as high, and 62% reach the deflated Sharpe ratio that the verdict asks for. We find no sign that a coin's last 90 days predict its next quarter (rank correlation $-0.01$), and no difference in how its volatility responds to gains and to losses. Nearly all of the shortfall against the parent comes from 2016 and 2017, and since 2018 the two rules have been level. Faster versions of the condition beat their parent before costs, but rarely after them. The verdict therefore measures the return of holding crypto over this sample, not the value of the condition.

**Status:** Preprint. Work left: #1919 (crypto factors).

## Introduction

A test against cash asks whether a rule earned more than cash. When the asset itself rose a hundredfold, many rules that held it for much of the time pass such a test. The test then says little about the part of the rule that is new. This paper studies a case in which the difference is large: a strategy that passes every gate of an evaluation harness, although the condition that defines it added nothing that we can measure.

The strategy is [`crypto-vol-managed-trend`](https://open-familyoffice.com/strategies/crypto-vol-managed-trend.html), from this repository's registry. It is a revision of [`crypto-vol-managed`](https://open-familyoffice.com/strategies/crypto-vol-managed.html), which we call its *parent*. The parent holds Bitcoin and Ether at inverse-volatility weights, scaled down to a 40% volatility, and has [a paper of its own](../crypto-vol-managed/README.md). The revision adds one condition: it holds a coin only if the coin rose over the last 90 daily bars. The thesis, which was written before the test, claimed that the condition would raise the Sharpe ratio above the parent's and cut the drawdown below 60%. It also stated that a pass against bills alone would not support the claim, because any rule that held these coins over this span beat bills.

The recorded backtest gives the strategy the verdict "paper trade", the verdict that lets a strategy run forward on live data with no money at risk. The project's rule is that each strategy with that verdict gets a paper. The strategy's own write-up already reports that its thesis was refuted. So the questions here are why the condition failed, whether its failure is more than chance, and what the verdict does and does not say.

The contributions are these:

- A replication of the recorded backtests of the rule and of its parent, which matches both on each of 3,993 days.
- A comparison with the parent and with equal weights, each at full size and at the rule's own mean exposure.
- A test of the two steps in the thesis's mechanism, which the thesis did not measure: whether crypto volatility responds differently to gains and losses, and whether a coin's past quarter predicts its next one.
- A comparison with 5,000 random gates, which gives the chance distribution of the condition and the share of random rules that the harness's deflated Sharpe ratio would pass.
- A split of the gap to the parent by quarter, and a diagnostic of other lookbacks, trading frequencies and quarterly calendars.

The paper bears on research questions 10 and 13 in [`docs/research-questions.md`](../../docs/research-questions.md), on volatility scaling and on the strategies with the verdict "paper trade".

## Related work

Harvey et al. (2018, [review](../../docs/literature/impact-of-volatility-targeting.md)) scale positions to a constant volatility. On US equities from 1927 to 2017, the Sharpe ratio after costs rises from 0.40 to 0.49. They explain the gain in equities and credit by the leverage effect: volatility rises after losses, so the scaled position falls after losses, which works like momentum. They find no gain in the Sharpe ratio of bonds, currencies or commodities. Crypto is not in their sample. The strategy takes its argument from this result: if crypto has no leverage effect, add the momentum directly. That step is the strategy's, not theirs.

The thesis took its reason to doubt a leverage effect in crypto from the abstract of Baur and Dimpfl (2018, [review](../../docs/literature/asymmetric-volatility-cryptocurrencies.md)), which reports that positive shocks raise the volatility of the 20 largest cryptocurrencies by more than negative ones. The full text, which we read after the test, exempts the two coins of this paper. On daily data from April 2013 (Bitcoin) and August 2015 (Ether) to August 2018, the asymmetry term of their threshold GARCH model is $-0.004$ for Bitcoin (p = 0.90) and $-0.028$ for Ether (p = 0.64). Their second measure, from quantile regressions, has the opposite sign for both. The authors call the evidence for these two coins weak. Their work thus supports the absence of a leverage effect in Bitcoin and Ether, but not its inverse. This paper measures the asymmetry on its own data.

The condition is a form of time-series momentum. Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) find that, in 58 futures contracts, the past 12 months' excess return predicts the next month's, before costs. Huang et al. (2020, [review](../../docs/literature/time-series-momentum-is-it-there.md)) dispute the evidence. Asset by asset, they find significant predictability in few contracts. A rule that takes the sign of each asset's historical mean, and so needs no predictability, earns 0.25% a month at equal weights, against 0.39% for the trend rule, and the difference is not significant. The gap is larger when positions are scaled by volatility. Their concern applies here too. A rule that is long or in bills, on two coins that rose greatly, can earn a high return with no predictability at all. The random gates in this paper are a different test with the same aim. We did not run their historical-mean rule, which this project's [paper on time-series momentum](../time-series-momentum/README.md) runs on other instruments.

In cryptocurrencies, Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)) report momentum in the cross-section: in the working-paper version, coins with high returns over three weeks went on to earn more in the next week than coins with low returns, from 2014 to 2018. That is a different horizon and a comparison across many coins, so it does not imply that one coin's last quarter predicts its next one. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) find that a third of the coins traded from 2014 to 2021 left the market, most at a total loss. Bitcoin and Ether are survivors, chosen with hindsight.

Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) compare 103 volatility-managed strategies with their unscaled versions, and find that scaling raises the Sharpe ratio in 53 cases and lowers it in 50. Their work is the reason that this paper compares the rule with its own untimed version, and not only with cash. The regression of a managed portfolio on its unmanaged version, which we use in Table 3, is the test of Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)), the source that the parent names.

The evaluation rests on the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) and the Sharpe ratio's standard error of Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)). For the difference between two Sharpe ratios, we use the test of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)). An earlier paper of this project, [How long must a paper trade run?](../paper-trading-length/README.md), gives the length of forward test that a Sharpe ratio needs.

## Method

**Terms.** A day's *excess return* is a run's net return less the day's return on three-month Treasury bills, from FRED's `DTB3` series. Crypto trades every day, so a year has 365 daily periods. The *Sharpe ratio* in this paper is over bills: the mean daily excess return over its standard deviation, times $\sqrt{365}$. Its standard error is Lo's (2002) error for independent, normal returns. The *Sortino ratio* is the mean daily return over the downside deviation, with a target return of zero, times $\sqrt{365}$. The *maximum drawdown* is the largest fall of wealth from a past peak. Its standard error comes from a circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)) with 30-day blocks, 300 draws and seed 0. *Gross exposure* is the sum of the absolute weights in the coins on a day, and the rest of the capital earns the bill rate. *Turnover* is the mean of the summed absolute weight changes.

**The verdict.** The evaluation protocol of this repository gives each strategy one of three verdicts: *rejected*, *candidate* or *paper trade*. A *paper trade* runs the strategy forward on new data with no money at risk. The verdict "paper trade" needs a *deflated Sharpe ratio* (DSR) of at least 0.95. The DSR is the probability that the true Sharpe ratio is above the best that the number of trials would give by chance, with an allowance for skewness and kurtosis (Bailey & López de Prado, 2014). It also needs StepM (Romano & Wolf, 2005) to reject a zero alpha at a 10% family-wise error, and a positive mean excess return over the benchmark after costs and tax. This strategy's benchmark is cash, as its parent's is, so each of these tests is against bills. *Look-ahead bias* is the use of data that was not public at the time of a trade. The harness plants an oracle that reads the future, and fails the run if it does not catch the oracle. *Survivorship bias* is a sample that keeps only the assets that survived. *Data snooping* is the choice of a rule after tests of many rules on the same data, and the DSR allows for it by counting the trials. *In-sample* data is the data that a rule's source had, and *out-of-sample* data came later.

**The rule.** The strategy trades spot Bitcoin (`BTC-USD`) and Ether (`ETH-USD`), long only, at the first daily bar of each calendar quarter. Let $P_{i,t}$ be the close of coin $i$ on day $t$. The condition, which we also call the *gate*, is open for coin $i$ when

$$
\frac{P_{i,t}}{P_{i,t-90}} - 1 > 0.
$$

The open coins are weighted in proportion to $1/\sigma_i$, where $\sigma_i$ is the standard deviation of the coin's daily returns over the last 90 days, and the weights sum to 1. The book is then scaled by $\min(1, 0.40/\sigma_B)$, where $\sigma_B$ is the yearly volatility of the weighted book over the same 90 days. When one coin is open, it takes the whole book before the scale. When none is open, the book is in bills. The parent is the same rule with the gate always open. Ether has its first full window in the fourth quarter of 2016, and both rules hold at most Bitcoin before that.

**The trials.** The lookback of 90 days is the family's own window, and the thesis fixed it before the test. The family has two trials, the parent and this rule, and the DSR counts both. The thesis was not blind to the sample. Its author had read the results of other trend rules on these coins.

**Data, costs and tax.** The prices are daily closes from Coinbase Exchange, from July 2015 for Bitcoin and May 2016 for Ether. The test runs from 2 January 2016 to 7 December 2026, 3,993 days. Each fill pays the fee of Coinbase Advanced's lowest US tier and half of a spread that the harness estimates each month from daily highs and lows, as in the [parent's paper](../crypto-vol-managed/README.md). The parent's paper ends on 2 December 2026, and this one on 7 December. The falls in those five days lower the parent's Sharpe ratio from 1.11 to 1.07, which is why its figures differ between the two papers. The returns in this paper are net of costs and before tax. The harness applies the tax regime of the United Kingdom in its check of the mean excess return, with open positions not sold at the end.

**The split at the source's date.** The strategy names Harvey et al. (2018) as its source, whose samples end in 2017. So the 3,263 days from 2018 are out-of-sample for the source, and the 730 days before are not. The split is not a clean test of the thesis, whose author knew the later history of both coins.

**The nulls.** Each null holds the same coins through the same simulation, at the same costs.

- *The parent:* the same rule with no gate.
- *The parent at 63%:* the parent's weights times 0.631, the ratio of the two rules' mean exposures, with the rest in bills.
- *1/N:* equal weights in the coins that trade, reset each quarter.
- *1/N at 48%:* the same, at the rule's mean exposure, with the rest in bills.
- *Bitcoin held:* Bitcoin bought on the first day.

We also run the gate with no volatility target, to separate the two parts of the rule.

**The random gates.** A random gate takes the real gate's states, each one the set of coins that are open in a quarter, and deals them to the quarters in a random order. It therefore holds both coins, one coin and no coin in exactly as many quarters as the real gate. Only the timing is random. The first three quarters keep their own states, because Ether has no window then. In each quarter, a random gate holds the weights that the parent's rule gives to the open coins at that quarter's start. Each of the 5,000 gates runs through the full simulation with its own fills and costs. Run in the same way, the real gate gives the rule's returns exactly. For each random gate we also compute the harness's DSR, as if that gate and the parent were the family's two trials.

**The asymmetry of volatility.** For each coin and each day $t$, let $\sigma^{+}_t$ be the volatility over the next 30 days, $\sigma^{-}_t$ the volatility over the 90 days before, and $z_t$ the day's return in units of that earlier volatility. The regression is

$$
\log \sigma^{+}_t = a + b \log \sigma^{-}_t + u \max(z_t, 0) + d \max(-z_t, 0) + \varepsilon_t.
$$

The leverage effect is $d > u$. The opposite pattern is $u > d$. The standard errors are those of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) with 30 lags, because the windows ahead overlap.

**Figures.** Figure 1 moves: it adds the quarters one year at a time, because its argument is about when the condition lost.

## Does the rule pass the harness?

The rule passes every check that decides the verdict (Table 1). Its DSR is 0.990 over two trials, StepM rejects a zero alpha, and its mean excess return over bills after costs and UK tax is 0.081% a day. After the end of the source's samples, the mean excess is still positive, at 0.062% a day.

**Table 1.** The recorded backtest's checks (`backtests/crypto-vol-managed-trend.json`, run on 2026-12-08). A warning does not change the verdict.

| Check | Result | Note |
| --- | --- | --- |
| Look-ahead oracle | pass | the harness caught the planted oracle |
| Deflated Sharpe ratio | pass | 0.990 against 0.95, over 2 trials |
| StepM on alpha | pass | rejects zero at a 10% family-wise error |
| Excess after costs and tax | pass | +0.081% a day over bills |
| Position | pass | mean gross exposure 48.3% |
| After the source | pass | 3,263 days from 2018, mean excess +0.062% a day |
| Trading speed | pass | costs take 9% of the Sharpe ratio before costs |
| Crisis windows | pass | covers the Covid crash, not 1998 or 2008 |
| Tail exponent | warning | lower tail exponent 2.27 $\pm$ 0.16, below 4 |
| Competitor | warning | mean excess over Bitcoin held is $-0.091\%$ a day |
| Data quality and bad ticks | warning | 2 suspect moves a coin, 76 large daily moves |

None of these checks compares the rule with its parent. The harness does report that the rule's mean return is 0.005% a day below that of a fixed holding of the coins at the same mean exposure, but no gate reads that number. The tail exponent adds a further caution. At 2.27, the fourth moment of the returns may not exist, so the DSR, which uses the kurtosis, may overstate its confidence.

## Does the condition improve the parent?

The condition fails the test that the thesis set for it. The rule's Sharpe ratio is 0.81, against 1.07 for the parent, and its maximum drawdown is 67.3%, against 69.0% (Table 2). The thesis expected a Sharpe ratio above the parent's and a drawdown under 60%. The rule turns 1 into 20, and the parent turns 1 into 141.

**Table 2.** Each run from 2016-01-02 to 2026-12-07, 3,993 days, net of costs. Sharpe ratios are over bills.

| Run | Yearly return | Volatility | Sharpe ratio | Sortino ratio | Maximum drawdown | Mean exposure |
| --- | --- | --- | --- | --- | --- | --- |
| **Rule** | **31.6%** | **42.3%** | **0.81 $\pm$ 0.30** | **1.26** | **67.3% $\pm$ 12.4%** | **48.3%** |
| Parent | 57.2% | 53.3% | 1.07 $\pm$ 0.30 | 1.66 | 69.0% $\pm$ 11.0% | 76.6% |
| Parent at 63% | 43.0% | 35.6% | 1.12 $\pm$ 0.30 | 1.77 | 49.8% $\pm$ 10.8% | 49.6% |
| Gate, no target | 36.2% | 60.8% | 0.77 $\pm$ 0.30 | 1.20 | 86.4% $\pm$ 11.2% | 65.7% |
| 1/N | 68.3% | 74.4% | 1.04 $\pm$ 0.30 | 1.60 | 88.0% $\pm$ 9.1% | 100% |
| 1/N at 48% | 46.9% | 39.4% | 1.11 $\pm$ 0.30 | 1.77 | 58.4% $\pm$ 11.1% | 50.6% |
| Bitcoin held | 53.3% | 66.8% | 0.94 $\pm$ 0.30 | 1.45 | 83.8% $\pm$ 9.9% | 100% |

The nulls at the rule's mean exposure make the comparison sharper. An investor who wanted less risk than the parent could have held 63% of it in every quarter. That book has about the rule's exposure, a yearly return of 43.0% against 31.6%, and a drawdown of 49.8% against 67.3%. So the condition did not reduce the worst loss for the exposure it gave up. The comparison is of equal exposure, not of equal volatility. Magdon-Ismail and Atiya (2004, [review](../../docs/literature/maximum-drawdown.md)) show that the expected maximum drawdown depends on the mean, the volatility and the length of a record. The parent at 63% has the lower volatility and the higher mean, because it holds both coins and holds some in every quarter.

The rule's own drawdown depends on the last days of the sample. Up to 2 December 2026 it was 59.2%, which is below the 60% that the thesis expected and 10 points below the parent's 69.0%. The falls of 3 to 5 December took it to 67.3%, and the sample ends two days later, so the drawdown may not be over. The failure of the drawdown forecast therefore rests on three days. The failure of the forecast for the Sharpe ratio does not: up to 2 December, the ratios were 0.85 for the rule and 1.11 for the parent. Nor does the comparison at equal exposure, because the parent at 63% had a drawdown of 49.8% on both dates.

The evidence that the condition did harm is weaker than the evidence that it did not help. The gap in the Sharpe ratio to the parent is $-0.27$ with a standard error of 0.21, and the test of Ledoit and Wolf (2008) gives a $p$-value of 0.20. To the parent at 63%, the gap is $-0.31$ with a $p$-value of 0.13. A regression of the rule's daily excess return on the parent's gives a beta of 0.61 and an alpha of $-0.8\%$ a year, with a standard error of 9.1% (Table 3). The rule is thus a smaller and noisier holding of its parent, with no return of its own that we can detect.

**Table 3.** Regressions of the rule's daily excess return on a null's, 3,993 days, with Newey–West standard errors at 10 lags. The alpha is yearly.

| Null | Alpha | Standard error | t-statistic | Beta | $R^2$ |
| --- | --- | --- | --- | --- | --- |
| Parent | $-0.8\%$ | 9.1% | $-0.09$ | 0.61 | 0.59 |
| 1/N | 0.8% | 9.2% | 0.09 | 0.43 | 0.57 |
| Bitcoin held | 4.6% | 9.4% | 0.49 | 0.47 | 0.55 |

## When did the condition lose?

The condition lost in 2016 and 2017, and it has been level since (Figure 1). Let the gap of a quarter be the rule's log return less the parent's. The gaps sum to $-1.94$ over the sample, of which $-1.89$ falls in the first eight quarters. Three of them, the second and fourth quarters of 2016 and the first of 2017, give $-1.86$. In the first quarter of 2017 alone, the parent gained 186.8% and the rule 7.8%.

![The condition lost 1.89 of log wealth against its parent in 2016 and 2017. Since then, the losses it avoided and the gains it missed cancel.](media/gap.svg)

**Figure 1.** The gap in log wealth between the rule and its parent, net of costs. Top: each quarter's gap. A bar that points up is a loss avoided, and a bar that points down is a gain missed. Bottom: the running sum. The quarters appear one year at a time, and the last frame holds the whole sample.

From 2018, the condition avoided losses worth 1.76 of log wealth in 10 quarters, and missed gains worth 1.82 in 18 quarters. The net is $-0.05$. The Sharpe ratio over those 3,263 days is 0.57 $\pm$ 0.33 for the rule and 0.56 $\pm$ 0.33 for the parent, with drawdowns of 67.3% and 69.0%. The whole-sample result therefore has two parts: a large loss in a period when both coins rose steeply, and a long period with no effect in either direction.

Much of the early loss came from concentration, not from bills. In seven quarters the gate left one of two coins open, and the whole book went into that coin before the scale. These quarters give $-1.54$ of the total gap, against $-0.25$ for the 15 quarters in which no coin was open. The other 22 quarters, with the same coins as the parent, give $-0.14$, mostly from buying back in after a quarter in bills. In the fourth quarter of 2016 the rule held Ether alone and lost 17.7%, while the parent gained 31.3%. In the next quarter it held Bitcoin alone, and Ether led the rise. A condition that is applied coin by coin is thus also a bet on one coin against the other.

A result that rests on so few quarters is fragile in both directions. Without the first quarter of 2017, the Sharpe ratios are 0.81 for the rule and 0.92 for the parent, so the gap falls from 0.27 to 0.11.

**Table 4.** Total return and maximum drawdown by crypto cycle, net of costs. The last cycle ends on 7 December 2026.

| Cycle | Rule | Rule drawdown | Parent | Parent drawdown | Bitcoin held | Bitcoin drawdown | Bills |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2016–2017 | +318% | 45.5% | +2,657% | 35.5% | +3,032% | 36.3% | +1.3% |
| 2018–2019 | $-3.5\%$ | 59.2% | $-26.8\%$ | 69.0% | $-48.3\%$ | 81.4% | +4.1% |
| 2020–2021 | +616% | 31.6% | +612% | 50.5% | +545% | 53.2% | +0.4% |
| 2022–2023 | $-17.2\%$ | 28.9% | +9.8% | 49.0% | $-8.5\%$ | 67.0% | +7.4% |
| 2024–2026 | $-15.3\%$ | 67.3% | $-10.8\%$ | 65.7% | +12.1% | 65.5% | +13.6% |

Table 4 shows what the condition can do. In the three cycles from 2018 to 2023, the rule's drawdown is 10 to 20 points smaller than the parent's. It avoided the fourth quarter of 2018 and the second quarter of 2022. In the last cycle, however, the gate was open in the fourth quarter of 2025 and again in the fourth quarter of 2026, when the rule lost 25.3% and 45.9%, and its drawdown is the larger one.

## Is the condition better than a random gate?

The condition's timing cannot be told from chance (Figure 2). The random gates have a median Sharpe ratio of 0.72, and 5% and 95% points of 0.31 and 1.12. The rule's 0.81 is above the median, and 36% of the random gates do at least as well. On the drawdown, 45% of them do at least as well as the rule's 67.3%. Only 7% of the random gates have a higher Sharpe ratio than the parent, so a gate that closes at random usually costs something.

![36% of random gates that close as often do at least as well as the trend condition, and 62% of them reach the deflated Sharpe ratio that the verdict asks for.](media/placebo.svg)

**Figure 2.** The net Sharpe ratio over bills of 5,000 random gates. Each holds the parent's weights, with the real gate's states dealt to the quarters in a random order. The lines mark the rule and its parent.

The same draws show what the DSR measures here. Of the random gates, 62% reach a DSR of 0.95 in a family of two trials with the parent. These gates have no information about the future, by construction. They pass because they hold Bitcoin and Ether in about two thirds of the quarters, and the coins' own premium over bills was large in this sample. The DSR is not wrong: the Sharpe ratio of such a rule over bills was probably above zero. It answers a different question from the one that the thesis asked. The same holds for the correction for multiple trials, which allows for a search among rules, but not for a premium that every rule in the search shares.

The share of 62% is for the DSR alone. We did not run StepM or the tax check on each random gate, so the share that would receive the whole verdict may be smaller.

## Does the mechanism hold?

The thesis has two steps: crypto lacks the leverage effect, and a trend condition replaces the momentum that the leverage effect gives. The data are consistent with the first step, and they give no support to the second.

On the first step, we find no asymmetry in either direction (Table 5). A daily gain of one standard deviation raises the log of the next 30 days' volatility by 0.083 for Bitcoin and 0.080 for Ether, and a loss of the same size raises it by 0.085 and 0.084. The differences are far inside their standard errors. So we find no leverage effect in this sample, as the thesis supposed, although a difference of up to about 0.026, a third of the responses themselves, is not excluded. We did not run the same regression on an equity index, where the effect is known. We also do not find the opposite pattern, which Baur and Dimpfl (2018) report for most of the 20 largest coins. This agrees with their own estimates for Bitcoin and Ether, which are not significant. Our estimator and our dates differ from theirs, and we have none of the smaller coins, so this is not a test of their main result.

**Table 5.** The response of the next 30 days' log volatility to a one-standard-deviation daily gain and loss, given the last 90 days' volatility. Newey–West standard errors with 30 lags.

| Coin | Days | After a gain, $u$ | After a loss, $d$ | $u - d$ | Standard error | t-statistic |
| --- | --- | --- | --- | --- | --- | --- |
| Bitcoin | 4,038 | 0.083 | 0.085 | $-0.002$ | 0.013 | $-0.13$ |
| Ether | 3,735 | 0.080 | 0.084 | $-0.004$ | 0.013 | $-0.31$ |

The same holds at the rule's own horizon. Across the 85 coin-quarters, one coin at one quarter's start, the rank correlation between a coin's return over the last 90 days and its volatility over the same days is $+0.06$ (Figure 3, right). We therefore see no sign that a volatility target on these coins acts as a momentum rule.

![A coin's last 90 days do not predict its next quarter, and are not tied to its volatility over the same days.](media/coins.svg)

**Figure 3.** Each mark is one coin at the start of one quarter, before costs. Left: the coin's log return over the next quarter against its log return over the last 90 days. Right: its yearly volatility over the last 90 days against the same return. The condition holds the coins to the right of the vertical line at 0.

On the second step, we find no sign that the past quarter predicts the next one (Figure 3, left). The rank correlation is $-0.01$. After a rise, the next quarter's mean return is 32.2%, against 26.9% after a fall, but the median is lower, 2.4% against 8.1%, and the coin rose in 50% of the quarters against 63% (Table 6). In logs, which compound, the two means are 11.6% and 10.3%. The means rest on single coin-quarters, both of them Ether's in early 2017: a gain of 419% on the open side and of 520% on the closed side. Without the largest value on each side, the mean returns are 24.3% and 12.4%, and the mean log returns 8.4% and 5.2%. The ranking by the mean thus favours the open side once the largest values are out, whereas the median and the share that rose favour the closed side. No measure separates the two sides clearly. The quarters that the gate gave up included gains large enough to outweigh the losses that it avoided, and this is the direct reason that the condition did not pay.

**Table 6.** The 85 coin-quarters, by the sign of the coin's return over the last 90 days, before costs. The last quarter is not complete.

| Last 90 days | Coin-quarters | Mean next return | Median next return | Mean log return | Share that rose | Mean trailing volatility |
| --- | --- | --- | --- | --- | --- | --- |
| Rose (gate open) | 50 | 32.2% | 2.4% | 11.6% | 50% | 76% |
| Fell (gate closed) | 35 | 26.9% | 8.1% | 10.3% | 63% | 73% |

The sample is small. If the coin-quarters were independent, the standard error of the rank correlation would be about 0.11, and the two coins move together, so the true error is larger. A modest momentum effect at this horizon would not be visible here. The result is that the sample gives no evidence of one, not that none exists.

## Is the failure only a matter of lag?

The strategy's write-up blames the lag of a rule that acts four times a year. We check this with the same rule at four trading frequencies and five lookbacks, and with the quarter's start moved by one and two months. These runs are a diagnostic. They are not recorded as trials, they do not change the strategy, and the verdict reads only the registered rule.

![After costs the condition beats its parent in 3 of 20 settings, and before costs in 13. Moving the quarter's start moves the rule's Sharpe ratio from 0.81 to 1.12.](media/speed.svg)

**Figure 4.** Net Sharpe ratios over bills. Left: the rule at five lookbacks, with their lengths in days (dots), and the parent (bars), for four trading frequencies. Right: the registered rule and its parent when the quarters start in January, February or March. The large dots are the rule as registered.

Faster trading does not rescue the condition after these costs (Figure 4, left, and Table 7). Against a parent that trades at the same frequency, the rule has the higher net Sharpe ratio in 3 of 20 settings: at 180 days when it acts monthly, and at 30 and 180 days when it acts weekly. With the registered lookback of 90 days, it is below the parent at each of the four frequencies. Acting monthly does cut the drawdown, to between 55.9% and 66.0% against 68.3% for the parent, but a smaller holding of the parent would do that too.

Before costs, the picture changes. The rule then beats its parent in 13 of 20 settings: in none of the five quarterly ones, in three of the five monthly ones, and in all ten that act weekly or daily (Table 8). With a 30-day lookback and daily trading, its Sharpe ratio is 1.56 before costs, against 0.96 for the parent, and only 0.14 after them. So the write-up's account has support. A coin's trend does seem to carry information over days and weeks in this sample, and a rule that acts four times a year is too slow to use it. A rule that acts fast enough pays most of the gain to the venue at the costs assumed here, which are likely too high for Bitcoin. The registered rule fails on both counts, because it is below its parent before costs as well.

These comparisons are not evidence for a faster rule. The 20 settings share one sample, and their best net Sharpe ratio, 1.10, is only 0.02 above that of the registered parent. To choose that setting now would be data snooping. A faster rule would need its own thesis, measured spreads in place of estimated ones, and a trial that the family counts.

The calendar matters as much as the condition does (Figure 4, right, and Table 9). The registered rule acts in January, April, July and October. With quarters that start a month later, its Sharpe ratio is 0.91, and with quarters that start two months later, it is 1.12, above its parent's 1.07. Its drawdown is then 59.8%. Nothing in the thesis prefers one calendar to another, so the spread of 0.32 is a measure of the luck in the dates of 44 decisions. It is larger than the gap of 0.27 between the rule and its parent. This is a second reason, besides the test of Ledoit and Wolf, not to read the gap as proof that the condition does harm.

## What do costs and equity factors explain?

Costs matter more for the rule than for its parent, but they do not decide the result. The rule's turnover is 2.6 times the parent's, because the gate sells and buys back whole positions. The Sharpe ratio is 0.89 before costs and 0.81 after them, so costs take 9.0% of it, and 3.4% a year of the return. The parent's Sharpe ratio is 1.10 before costs, so the registered rule fails before costs too.

The harness fits the rule's excess return on the Fama–French five factors plus momentum (#1842), over 2,701 days, with each weekend's return joined to the next weekday's. The factors explain 3% of the variance. The rule loads 0.30 ($\pm$ 0.06) on the US stock market, 0.22 ($\pm$ 0.09) on size and $-0.30$ ($\pm$ 0.10) on profitability. Its loading on US stock momentum is 0.05 ($\pm$ 0.05), so the trend condition does not give it exposure to that factor. The alpha is 37.1% a year ($\pm$ 13.1%). As for the parent, the alpha says only that the rule is not a tilt of US equities. It holds the premium of crypto itself, which needs crypto factors to describe (#1919).

## Discussion

The results fit one account. Bitcoin and Ether earned a very large premium over bills from 2016 to 2026, most of it in a few quarters. A rule that held them for about two thirds of the quarters often earned enough of that premium to pass a test against bills: 62% of random choices of quarters reached the DSR that the verdict needs. The condition's own choice of quarters cannot be told from chance. In 2016 and 2017 its choices were costly, and from 2018 they were neutral. This is in line with Huang et al. (2020), whose point about futures is that a trend rule can earn the mean return of its assets without any predictability. What the sample does suggest is a trend at shorter horizons, which this rule does not trade.

**The claim and who loses.** The thesis named the losers as holders who keep or add to a falling coin, and buyers who arrive late in a trend. For such investors to lose to this rule, a fall must tend to continue into the next quarter. In this sample it did not: a coin rose in 63% of the quarters after a fall. At this horizon the rule itself was often the late buyer.

**What the verdict means.** The verdict "paper trade" follows from the protocol, which tests this family against cash. It should be read as a statement about a holding of crypto with a volatility target, for which the parent is the better and simpler version. The harness's report of the excess over a fixed holding at the same exposure does point at the problem, but it is not a gate. For a revision of an existing strategy, the informative comparisons are with the parent, with the parent at the same exposure, and with random gates that act as often.

**What could make it fail.** The first risk is the one that the sample shows: the condition may go on having no value, in which case the rule is a smaller holding of its parent with higher costs. Second, a crash that starts after a quarter of gains reaches the rule at its full size, as at the end of 2025 and of 2026. Third, the premium of crypto over bills may be smaller than it was. The Sharpe ratio of the parent fell from 3.00 in 2016 and 2017 to 0.56 after. Fourth, a change in the market's rules, such as a ban on a venue or a new tax on gains, would reach this rule sooner than a holder, because it realises its gains more often. Capacity and crowding are small risks by comparison. The rule trades the two most liquid coins four times a year, and we have no sign that the timing holds an edge that others could crowd out.

**What would refute it, and what already has.** The thesis named two refutations before the test: a Sharpe ratio that is not above the parent's, or a drawdown that is not smaller. The first occurred. The second did not, strictly, because 67.3% is below 69.0%, but the difference of 1.7 points is a small part of one standard error. The expected 60% was met until 2 December 2026, and missed three days later.

**What paper trading must show.** The paper-trading-length paper gives a fixed length of $6.18/S^2$ years for a one-sided test at 5% with 80% power, where $S$ is the live yearly Sharpe ratio. At the rule's 0.81, that is 9.5 years, and at the 0.57 since 2018, it is 18.7 years. Even that test would show only that the rule beats bills. To show that the condition adds to the parent, the paper trade must compare the two. If the condition's true gain were as large as the gap of 0.27 that it lost here, and the error of the gap shrank with time as in this sample, the comparison would need about 41 years. A paper trade cannot therefore settle the question in a useful time, and the rule should not go live on the evidence of this backtest. If the rule is traded on paper, three things should be recorded each quarter beside it: the parent, the parent at the rule's exposure, and the return of each coin that the gate left out. The condition would gain support only if the coins it leaves out did worse than the ones it holds, over enough quarters for the difference to exceed chance.

## Limitations

- **Two survivors.** Bitcoin and Ether were chosen in 2026, knowing that they are the two largest coins. Their premium over bills, which drives every result against bills, is the premium of winners.
- **The end of the sample.** The rule's drawdown grew from 59.2% to 67.3% in the last days of the data.
- **Few decisions.** The sample has 44 quarters and 85 coin-quarters, and the two coins move together. The tests have little power against a small effect of either sign.
- **A thesis with hindsight.** The strategy's author had read the results of other trend rules on these coins. The DSR counts the two trials of the family, not those rules.
- **Fat tails.** The lower tail exponent is 2.27, so the standard errors from Lo (2002), and the DSR's allowance for kurtosis, are likely too confident.
- **Estimated spreads.** The spreads are range estimates from daily bars, which likely overstate the cost of Bitcoin. The registered rule also fails before costs, but the faster versions of it do not, so their net results depend on these estimates.
- **The random gates keep the marginal states only.** A random order breaks the persistence of the real gate from one quarter to the next. The share of 62% counts the DSR alone, not the whole verdict.
- **A source read late.** The thesis rested on the abstract of Baur and Dimpfl (2018). The full text, read after the test, does not extend the abstract's claim to Bitcoin and Ether.
- **US equity factors only.** Crypto factors are open (#1919).

## Conclusion

A 90-day trend condition on a quarterly, volatility-managed holding of Bitcoin and Ether has the verdict "paper trade", and its thesis is refuted. Its Sharpe ratio of 0.81 is below the 1.07 of the same rule without the condition, and the parent held at the same exposure has a drawdown of 49.8% against its 67.3%. The condition shows no sign of predicting the next quarter, and 36% of random gates do as well. The shortfall itself comes from 2016 and 2017, and is not statistically significant, so the fair conclusion is that the condition, read four times a year, added nothing that can be measured. Faster versions add to the parent before costs, and seldom after them. The verdict came from the premium of the two coins over bills, which 62% of random gates also turned into a deflated Sharpe ratio above 0.95. A revision of a strategy should be judged against its parent.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Baur, D. G., & Dimpfl, T. (2018). *Asymmetric volatility in cryptocurrencies*. Economics Letters, 173, 148–151. [doi.org/10.1016/j.econlet.2018.10.008](https://doi.org/10.1016/j.econlet.2018.10.008).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Magdon-Ismail, M., & Atiya, A. F. (2004). *Maximum drawdown*. Risk, 17(10). [SSRN 874069](https://ssrn.com/abstract=874069).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls Coinbase's `BTC-USD` and `ETH-USD` bars and FRED's `DTB3` into the local store, and records the rule and its parent. The experiments then rebuild both runs from the same store, check them against the records, and write the results. The figures read only the results.

```bash
uv run python scripts/backtest.py crypto-vol-managed-trend --family
uv run python scripts/cryptovol_trend_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_cryptovol_trend.py tests/test_paper_figures.py tests/test_unit_papers.py
```

The experiments stop if the rebuilt run of the rule or of its parent differs from its record by more than $10^{-6}$ on any day. The largest difference is $5.0 \times 10^{-8}$, the rounding of the records. The random gates and the bootstrap use seed 0. The record counts the periods in a year from the span of the data, and this paper uses 365, so the last digit of a yearly figure can differ. The record's Sortino ratio is lower than this paper's, because this paper's is not over bills. The code is in [`scripts/cryptovol_trend_model.py`](../../scripts/cryptovol_trend_model.py), [`scripts/cryptovol_trend_experiments.py`](../../scripts/cryptovol_trend_experiments.py) and [`scripts/cryptovol_trend_figures.py`](../../scripts/cryptovol_trend_figures.py), and the results are in [`results.jsonl`](results.jsonl).

Claude models, working as agents in this repository, wrote the strategy's thesis, the experiments and this text.

### Appendix B: The diagnostic runs

**Table 7.** The net Sharpe ratio over bills and the maximum drawdown of the rule at each trading frequency and lookback, and of the parent at the same frequency. The registered setting is in bold.

| Frequency | Parent | 30 days | 60 days | 90 days | 180 days | 365 days |
| --- | --- | --- | --- | --- | --- | --- |
| Quarterly | 1.07, 69.0% | 0.42, 77.1% | 0.61, 81.9% | **0.81, 67.3%** | 0.82, 77.6% | 0.67, 80.2% |
| Monthly | 0.96, 68.3% | 0.88, 55.9% | 0.84, 66.0% | 0.91, 59.7% | 1.10, 60.4% | 0.90, 60.0% |
| Weekly | 0.89, 71.9% | 1.02, 71.0% | 0.73, 68.0% | 0.75, 66.8% | 1.07, 59.1% | 0.87, 70.4% |
| Daily | 0.82, 72.4% | 0.14, 90.9% | 0.41, 83.1% | 0.48, 80.1% | 0.79, 66.3% | 0.79, 67.2% |

**Table 8.** The Sharpe ratio over bills in the same settings before costs, with no fee and no spread. The registered setting is in bold.

| Frequency | Parent | 30 days | 60 days | 90 days | 180 days | 365 days |
| --- | --- | --- | --- | --- | --- | --- |
| Quarterly | 1.10 | 0.50 | 0.68 | **0.89** | 0.88 | 0.72 |
| Monthly | 1.00 | 1.08 | 0.99 | 1.04 | 1.19 | 0.97 |
| Weekly | 0.96 | 1.52 | 1.09 | 1.00 | 1.25 | 0.99 |
| Daily | 0.96 | 1.56 | 1.30 | 1.17 | 1.24 | 1.08 |

**Table 9.** The registered rule and its parent on three quarterly calendars, net of costs.

| Quarters start in | Rule: Sharpe ratio | Rule: yearly return | Rule: drawdown | Parent: Sharpe ratio | Parent: yearly return | Parent: drawdown |
| --- | --- | --- | --- | --- | --- | --- |
| January (registered) | 0.81 | 31.6% | 67.3% | 1.07 | 57.2% | 69.0% |
| February | 0.91 | 40.1% | 68.0% | 0.99 | 50.9% | 72.9% |
| March | 1.12 | 54.2% | 59.8% | 1.07 | 56.5% | 68.6% |

## Addenda

### 2026-12-11

**The volatility target now counts 365 days a year (#2401, #2415).** The harness used to annualise the 40% target as if crypto traded on weekdays only. So the rule and its parent held more of the coins than their rule says. #2401 counts 365 days a year for a series that trades every day. We reran the backtests and `scripts/cryptovol_trend_experiments.py` on 2026-12-11. The rebuilt runs of the rule and of its parent match their new records to within $10^{-6}$ on every day. The rerun also adds the days up to 10 December 2026, so the sample now has 3,996 days. `results.jsonl` and Figures 1 to 4 now give the rerun. The tables and the text above give the earlier run.

| | Before #2401 | After #2401 |
| --- | --- | --- |
| Rule: Sharpe ratio over bills | 0.81 $\pm$ 0.30 | 0.79 $\pm$ 0.30 |
| Rule: yearly return | 31.6% | 28.0% |
| Rule: maximum drawdown | 67.3% | 63.2% |
| Rule: DSR | 0.990 over 2 trials | 0.965 over 6 trials |
| Parent: Sharpe ratio, drawdown | 1.07, 69.0% | 1.10, 61.0% |
| Parent at the rule's exposure (63%): Sharpe ratio, drawdown | 1.12, 49.8% | 1.13, 43.2% |
| Gap to the parent (Ledoit–Wolf $p$) | $-0.27$ ($p = 0.20$) | $-0.31$ ($p = 0.13$) |
| Random gates with a Sharpe ratio at least as high | 36% | 44% |
| Random gates that reach a DSR of 0.95 | 62% | 65% |
| Settings of Figure 4 that beat their parent after costs, before costs | 3, 13 of 20 | 3, 13 of 20 |
| Since 2018: rule, parent Sharpe ratio | 0.57, 0.56 | 0.56, 0.58 |
| Years of paper trade at the rule's Sharpe ratio, at that since 2018 | 9.5, 18.7 | 10.0, 19.9 |

The DSR is lower mainly because the family now counts six trials. It is still above 0.95, and the verdict is still "paper trade".

**The conclusion is stronger.** The thesis named two refutations: a Sharpe ratio that is not above the parent's, and a drawdown that is not smaller. Before the fix, only the first occurred, and the rule's drawdown was 1.7 points below the parent's. After the fix, both occur: the rule's drawdown of 63.2% is 2.2 points above the parent's 61.0%. The shortfall of the Sharpe ratio is still not significant, and it still comes from 2016 and 2017. Random gates still match the condition. The best of the 20 faster settings now has the parent's Sharpe ratio, 1.10, not a ratio 0.02 above it. Moving the quarter's start now moves the rule's Sharpe ratio from 0.79 to 1.13, a spread of 0.34, which is still larger than the gap to the parent. The rule's drawdown on 2 December 2026 was 53.9%, not 59.2%, so it met the expected 60% until then, as before. The rule should still be judged against its parent, and the parent at the same exposure is still the better holding.
