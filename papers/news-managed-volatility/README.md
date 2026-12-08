# Does a Better Volatility Forecast Make a Better Portfolio? Overnight News and a Volatility-Managed S&P 100 Book

A volatility forecast can improve in a statistical test and still earn nothing for the investor who sizes positions with it. An earlier study found that the number of news articles published about a company overnight lowers the out-of-sample loss of a standard volatility forecast by 1.21%. This paper asks whether that gain survives when the forecast sizes a portfolio. We register two long-only strategies on members of the S&P 100 that trade at the open, and that hold each stock in inverse proportion to its forecast variance. The two use the same rule, and only one forecast reads the overnight news count. From January 2024 to December 2026 (735 daily returns), both are rejected by the project's evaluation protocol after costs. The net Sharpe ratio is −0.109 without the count and −0.148 with it, against 0.781 for the index fund SPY, and the count does not reduce the maximum drawdown (−13.0% without it, −13.2% with it). Before costs, the count raises the Sharpe ratio from 0.912 to 0.950, a paired gain of 0.16 basis points a day ($t = 2.3$). The count also raises turnover by 7.5%, so the gain is gone once a trade costs about 33 basis points of its value (95% interval 4 to 64). The harness charges about 32 basis points for half of the spread, from an estimator that overstates the spread of liquid assets. Before costs, both portfolios have a higher Sharpe ratio than SPY but a lower return. The better forecast therefore has a small value before costs, and whether any of it remains depends on a cost that this study cannot measure well.

**Status:** Preprint. Work left: #2302 (quoted spreads for S&P 100 stocks).

## Introduction

Volatility is easier to forecast than returns, and investors use volatility forecasts to size positions. Moreira and Muir (2017) scale a portfolio by the inverse of its recent variance, and report higher risk-adjusted returns. If less noisy forecasts give better sizes, then each improvement of a volatility model has a value to an investor. The forecast studies that this paper builds on do not test that step. They rank models by a statistical loss, and a loss has no turnover, no spread and no commission.

The project's earlier paper, [Does News Volume Predict a Stock's Next-Day Volatility and Trading Volume?](../news-count-volatility/README.md), leaves this step open. It counts the articles that name each of 119 large US companies between the close at 16:00 and the open at 09:30 New York time. When the count joins a heterogeneous autoregressive (HAR) forecast of the day's variance, the mean QLIKE loss falls by 1.21%, with $p = 1.8 \times 10^{-9}$. QLIKE is a loss for variance forecasts that ranks two of them correctly even when the variance is measured with noise (Patton, 2011, [review](../../docs/literature/patton-volatility-forecast-comparison.md)). That paper states that a forecast-loss test cannot show whether the count survives the costs of trading at the open. This paper runs that test.

Our contributions are:

- Two pre-registered strategies with the same rule, of which one reads the news count, so that their paired difference measures the value of the count to an investor.
- A separation of that value into the part before costs and the part that each cost takes: the spread, the commission and the margin interest.
- The break-even cost of the news count, with its interval, which does not depend on the harness's own estimate of the spread.

The paper bears on research question 8 in [`docs/research-questions.md`](../../docs/research-questions.md), and closes issue #2092.

## Related work

Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) scale factor portfolios each month by the inverse of the previous month's realised variance. For the US market from 1926 to 2015, they report an annual alpha of 4.86% over the unscaled market in their working paper. Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) test the same idea on 103 equity strategies and in real time. They find that scaling alone raises the Sharpe ratio about as often as it lowers it, and that the real-time combination usually does worse than the unscaled strategy. The project's own test on SPY ([paper](../volatility-managed-spy/README.md)) found that margin interest pushed the Sharpe ratio of the rule without a cap below that of buy-and-hold. This paper differs from all three in two respects. It scales each stock by its own forecast, and it compares two scaled portfolios, so its question is the value of a better forecast and not the value of scaling.

The baseline forecast follows the HAR model of Corsi (2009, [review](../../docs/literature/corsi-har-rv.md)), which explains the next day's volatility by its values over the past day, week and month. We use the logarithm of the variance, an extension that Corsi mentions but does not estimate. The variance is the daily range estimator of Parkinson (1980, [review](../../docs/literature/parkinson-extreme-value-variance.md)).

Wołyniak and Ślepaczuk (2026, [review](../../docs/literature/forecast-error-to-trading-outcomes.md)) study the same gap between forecast error and trading outcomes, for price forecasts of hourly bitcoin. Every one of their annually selected model accounts loses money after costs. Our case is different, because our forecast improvement is statistically strong before any trade. The conclusion is similar: the loss function does not settle the question.

Gârleanu and Pedersen (2009, [review](../../docs/literature/dynamic-trading-transaction-costs.md)) study signals that predict returns, when the cost of a trade grows with the square of its size. The best portfolio then gives less weight to a signal that decays fast. We take the idea further than its source, to a signal that forecasts variance and to costs that are closer to linear. The overnight count describes one night, whereas the weekly and monthly terms of the HAR model change slowly. With linear costs, the usual remedy is a band in which the investor does not trade, and our strategies have one.

The comparison of two Sharpe ratios uses the studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)), with the circular blocks of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)). The standard error of the mean daily difference is that of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)).

## Method

**Terms.** A *trading day* is a session of the New York Stock Exchange. A *basis point* (bp) is 0.01%. The *gross exposure* is the sum of the absolute weights of the portfolio. *Turnover* is the sum of the absolute weight changes at a rebalance. The *Sharpe ratio* is the mean daily return over three-month Treasury bills divided by its standard deviation, times $\sqrt{252}$. The *Sortino ratio* replaces the standard deviation with the root mean square of the returns below zero, after the bill return is subtracted. The *maximum drawdown* is the largest fall of the wealth from an earlier peak. *Out-of-sample* days are days that a model forecasts after its fit, and a *walk-forward* test repeats the fit as time passes. *Look-ahead bias* is the use of data that was not public at the time of the decision. *Survivorship bias* is a sample that keeps only the firms that still exist. A *trial* is one registered test of a fixed design.

**Universe and timing.** The tickers are 132 current and former members of the S&P 100 that still trade and that have news counts since 2023. On each day, a strategy can hold only the stocks that were members of the index then. It decides at 09:30 New York time on day $t$, and it trades at the official opening price of day $t$. It reads daily prices to day $t - 1$ and news to 09:30 on day $t$. The benchmark, the fund SPY, also trades at the open.

**The forecast.** Let $H_{i,t}$ and $L_{i,t}$ be the high and the low of stock $i$ on day $t$. The variance and its logarithm are

$$
\sigma^2_{i,t} = \frac{(\ln H_{i,t} - \ln L_{i,t})^2}{4 \ln 2}, \qquad y_{i,t} = \ln \sigma^2_{i,t}.
$$

The baseline forecast of $y_{i,t}$ is one regression over all stocks,

$$
\hat y_{i,t} = \beta_0 + \beta_d \, y_{i,t-1} + \beta_w \, \bar y_{i,t-1}^{(5)} + \beta_m \, \bar y_{i,t-1}^{(22)},
$$

where $\bar y_{i,t-1}^{(k)}$ is the mean of $y$ over the $k$ days to $t - 1$. The second strategy adds one term, $\beta_a a_{i,t}$. Here $a_{i,t}$ is the abnormal overnight count: the logarithm of one plus the night's article rate, less the logarithm of one plus its mean over the previous 60 nights. The count comes from the Global Knowledge Graph of GDELT, and its definition is that of the [earlier paper](../news-count-volatility/README.md). The mean needs at least 40 nights with a count. A night for which GDELT served too few files reads as a normal night, $a_{i,t} = 0$, and so does a stock whose mean is under one article a day. Each regression uses the days since 3 January 2023 that came before the forecast, and we refit it every 21 trading days. The regression with the count leaves out about the first 40 nights of 2023, which have no mean yet, whereas the baseline keeps them. The two fits therefore differ in their first days of data as well as in one input. The first forecast needs 250 days of data.

This forecast is close to that of the earlier paper, but it is not the same. The earlier paper fits both models on the same company-days, and adds half of the residual variance to $\hat y$ before it takes the exponential. The strategies use $\exp(\hat y)$, so the size of each position rests on a forecast that is lower by a nearly constant factor.

**The size of each position.** With $N$ tickers of the universe in the index on that day (93 on the first day), the weight of stock $i$ is

$$
w_{i,t} = \frac{1.5}{N} \min\!\left(1, \frac{c}{\exp(\hat y_{i,t})}\right), \qquad c = 8.25 \times 10^{-5}.
$$

The gross exposure is therefore at most 1.5. The constant $c$ is the median variance of these stocks in 2023, $1.24 \times 10^{-4}$, divided by 1.5, so a stock with the median variance has a weight of $1/N$. The constant was set from data before the first forecast. A position is not traded while its target is within 25% of it, which limits small trades. The forecast covers the range of one session, from the open to the close. The position runs from one open to the next, so it also bears the price gap of the following night, which the Parkinson variance leaves out ([review](../../docs/literature/parkinson-extreme-value-variance.md)).

**Trials.** Both strategies, with every parameter above, were committed before any backtest of them ran. They are the only two trials of their family. No parameter was changed after a result.

**Costs.** The evaluation harness charges the fixed pricing plan of Interactive Brokers: USD 0.005 a share, with a minimum of USD 1 an order and a maximum of 1% of its value. Borrowed cash pays the bill rate plus 1.5% a year, and idle cash earns the bill rate. Each trade also pays half of the bid-ask spread. The stocks have no quoted spread in the project's data, so the harness estimates it for each month from daily closes, highs and lows (Abdi & Ranaldo, 2017), and uses the estimate of the month before. The starting capital is USD 100,000. The verdict also applies UK tax.

**The verdict.** The project's protocol rejects a strategy that fails its tests. Three matter here. The first is a deflated Sharpe ratio of at least 0.95. That ratio is the probability that the true Sharpe ratio is above what the best of the trials would reach by luck (Bailey & López de Prado, 2014, [review](../../docs/literature/deflated-sharpe-ratio.md)). The second is a stepwise test of the alpha, which controls the chance of any false discovery in the family (Romano & Wolf, 2005, [review](../../docs/literature/stepwise-multiple-testing.md)). The third is a positive mean excess return over the benchmark after costs and tax.

**The paired comparison.** The two portfolios hold nearly the same stocks on the same days, so their daily returns have a correlation above 0.999. We therefore test the daily difference of their returns, which removes the market risk that they share. We replay each strategy at the time of its recorded backtest, and add the costs one at a time: none, the spread, the commission, and the margin interest. Here the margin interest is the 1.5% over the bill rate, and borrowed cash pays the bill rate itself in every replay. The last replay reproduces the recorded returns. A second set of replays charges one flat cost on each trade, from 0 to 40 bp of its value, and nothing else. A third set starts with USD 1 million and USD 10 million. We chose these replays after we saw the first recorded results, so they are diagnostic and carry no verdict. Intervals come from 10,000 circular block bootstrap samples with blocks of 22 days, and the test of the Sharpe ratios uses 999 samples (seed 2092). Returns are in the currency of the stocks, before tax.

**Figures.** Figure 1 moves. It adds one cost at a time, because its argument is the order in which the costs remove the gain.

## Do the two strategies beat the index?

Neither strategy does, and the news count makes the result slightly worse. Table 1 gives the recorded backtests. Both portfolios earn less than a fifth of the index fund's yearly return, and both have a negative Sharpe ratio, because their return is below that of Treasury bills. Their volatility and maximum drawdown are lower than those of SPY, but a portfolio of SPY and bills with the same volatility would also have lower values.

**Table 1.** The two recorded backtests and the benchmark, from 3 January 2024 to 7 December 2026 (735 daily returns), after all trading costs and margin interest, with USD 100,000. The deflated Sharpe ratio counts two trials.

| Measure | HAR forecast | HAR and news | SPY |
| --- | --- | --- | --- |
| Return a year | 2.81% | 2.40% | 16.85% |
| Volatility | 9.94% | 9.97% | 16.02% |
| Sharpe ratio | −0.109 | −0.148 | 0.781 |
| Sortino ratio | −0.146 | −0.199 | 1.117 |
| Maximum drawdown | −12.95% | −13.16% | −19.80% |
| Turnover at each rebalance | 6.46% | 6.94% | |
| Trading costs, share of the starting capital | 32.0% | 34.2% | |
| Mean gross exposure | 91.2% | 91.5% | |
| Deflated Sharpe ratio | 0.417 | 0.391 | |
| Verdict | rejected | rejected | |

Both strategies fail the same three tests: the deflated Sharpe ratio, the stepwise test of the alpha, and the excess return over SPY. The last failure does not depend on the costs. Before any cost, the two portfolios earn 13.83% and 14.28% a year (Table 2), which is still less than the 16.85% of SPY. On the Sharpe ratio, the order does depend on them. Before costs the two ratios are 0.912 and 0.950, above the 0.781 of SPY, and at a flat cost of 10 bp a trade they are 0.749 and 0.775, just below it. We did not test these gaps, or recompute the other two tests at lower costs. Their gross exposure was near 91%, and they gave smaller weights to volatile stocks, which may explain part of the gap.

## What does the news count add before costs, and what do the costs take?

Before costs, the better forecast makes a slightly better portfolio. The count adds 0.159 bp a day, with a standard error of 0.068 bp ($t = 2.33$). It raises the Sharpe ratio by 0.038, from 0.912 to 0.950, with a 95% interval from 0.003 to 0.072 and $p = 0.028$ (Table 2). This gain is about 0.45 percentage points a year. It does not come from a smaller loss in the worst period, because the maximum drawdown is the same to within 0.02 percentage points.

**Table 2.** The two portfolios as each cost is added, with USD 100,000. The difference is the portfolio with the news count less the one without it. The standard error is that of Newey and West with 6 lags, and the interval is from the paired block bootstrap. The yearly returns here count 252 days a year, so they can differ from Table 1 by 0.01 percentage points.

| Costs charged | Return a year: HAR | Return a year: with news | Sharpe: HAR | Sharpe: with news | Difference, bp a day (SE) | Difference in Sharpe [95% interval] | $p$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| None | 13.83% | 14.28% | 0.912 | 0.950 | 0.159 (0.068) | 0.038 [0.003, 0.072] | 0.028 |
| Spread | 7.99% | 7.97% | 0.384 | 0.382 | −0.007 (0.069) | −0.003 [−0.040, 0.032] | 0.882 |
| Spread and commission | 2.91% | 2.50% | −0.100 | −0.139 | −0.155 (0.072) | −0.039 [−0.078, −0.002] | 0.055 |
| All, with margin interest | 2.82% | 2.41% | −0.109 | −0.148 | −0.156 (0.072) | −0.039 [−0.079, −0.002] | 0.055 |

![The difference in the Sharpe ratio at each cost stage](media/stages.svg)

**Figure 1.** The yearly Sharpe ratio of the portfolio with the news count less that of the portfolio without it, as each cost is added, with 95% block bootstrap intervals. The animation adds one cost at a time.

The costs reverse the gain because the count makes the portfolio trade more. The overnight count changes every night, so it moves the target weights of stocks whose slow HAR terms have not changed. Turnover rises from 6.46% to 6.94% at each rebalance, or by 7.5%, whereas the two portfolios differ on average by only 6.3% of the capital. The spread removes the whole gain (Figure 1). The commission then makes the difference negative, because the mean trade is only about USD 310, and the minimum of USD 1 is about 32 bp of that. The margin interest is nearly the same for both. The evidence for a net loss is borderline. The bootstrap interval of the Sharpe difference excludes zero, but the test of Ledoit and Wolf does not reject equality at 5% ($p = 0.055$).

The time path agrees with this reading. Figure 2 sums the daily differences. The gain before costs is close to zero in 2024 (0.03 bp a day) and positive in 2025 and 2026 (0.22 and 0.23 bp a day), so it rests on two of the three years. After all costs, the mean difference is negative in each of the three years.

![The running sum of the daily differences before and after costs](media/running.svg)

**Figure 2.** The sum of the daily returns of the portfolio with the news count less those of the portfolio without it, in basis points, at the end of each month. Green is before costs, blue after the spread and orange after all costs.

## At what cost of trading does the count stop paying?

The answer to this question does not need an estimate of the spread. When each trade pays a flat share of its value and nothing else, the gain from the count falls in a straight line with that share (Figure 3). It is 0.15 bp a day at 1 and at 2 bp, 0.11 bp a day at 10 bp, and 0.01 bp a day at 30 bp. It reaches zero near 33 bp, but the interval of that cost is wide, from 4 to 64 bp (paired block bootstrap, 95%). The gain is more than two standard errors above zero only while a trade costs 2 bp or less, among the costs that we tested.

![The daily gain from the news count against a flat cost of each trade](media/breakeven.svg)

**Figure 3.** The mean daily return of the portfolio with the news count less that of the portfolio without it, when each trade pays one flat cost. The thin vertical line marks the mean spread cost that the harness charges.

The harness charges about 32 bp of the value traded for half of the spread, a full spread of about 65 bp. That half is close to the break-even cost, but the interval is so wide that the closeness has no meaning. The charge is probably much too high for these stocks. The estimator cannot find a spread that is small next to the daily volatility, and the project has measured its error on funds. It puts the spread of SPY at 25 to 45 bp, where the quoted spread is about 1 bp (issue #841). A similar error for the largest US stocks is likely, although we have no quotes with which to measure it. Issue #2302 records this problem, which affects the project's other strategies on the same stocks.

The size of the account matters too, through the minimum commission. With USD 1 million and the same estimated spread, the cost of a trade falls from 62 to 35 bp, and the difference between the two portfolios is −0.02 bp a day (standard error 0.07). With USD 10 million it is −0.01 bp a day. In neither case can the two portfolios be told apart.

## Discussion

The forecast gain is real in a statistical sense, and it is small in an economic one. An improvement of 1.21% in the QLIKE loss, with a test statistic of −5.90 in the earlier paper, became about 0.45 percentage points of return a year before costs, with a $t$-statistic of 2.33. The two tests ask different things. The loss averages over 82,393 stock-days and rewards each small improvement of a forecast. The portfolio uses the forecast only through a weight that is capped, that moves only when its target is 25% away, and that is spread over about a hundred stocks. The cap, the band and the averaging over stocks may each weaken the improvement before any cost, and we did not measure their shares. The gap between the session that the forecast covers and the day that the position lasts may weaken it too.

The result also agrees with the idea that the value of a signal depends on how long it lasts. In the model of Gârleanu and Pedersen (2009), an investor who pays to trade gives less weight to a return signal that decays fast. Our sizing rule has a band against small trades, but it does not discount the count, because it treats a rise of the forecast from one busy night as it treats a rise from a month of wide ranges. A rule that discounts the count would trade less. We did not test one, because it would be a new trial designed after the result.

Two other explanations for the gain before costs deserve weight. First, the replay before costs was not a registered test. It is one of several replays that we chose after the first results, and its $p$-value of 0.028 has no correction for that choice. Second, the gain is near zero in the first of the three years. Either could mean that the true gain is smaller than the estimate. On the other side, the sign agrees with the earlier forecast test, which was registered.

For the project, the rejection stands at any cost, because the protocol also requires a higher mean return than SPY, and both portfolios earn less than SPY even with no costs. The comparison on the Sharpe ratio is different, because it depends on the spread. With trades that cost 5 bp or less, both portfolios had a higher Sharpe ratio than SPY in this sample. That is not evidence of skill, because the sample is short, the universe is selected, and no test of the gap was run. It is a reason to measure the spread before the next study of these stocks.

## Limitations

- **The spread is estimated, and probably too high.** The net results in Tables 1 and 2 depend on it, and so does the order of the Sharpe ratios of the portfolios and SPY. The break-even cost and the results before costs do not.
- **The opening auction.** The harness fills each trade at the official opening price, with half of a monthly spread. It has no model of the price impact in the auction, and the spread at the open may be wider than the monthly mean.
- **Three years and no crisis.** The test runs from January 2024 to December 2026. It has none of the crisis windows that the protocol checks, so the drawdowns come from a sample with no crisis of that size.
- **Missing members.** On the first day, the universe has 93 members of the S&P 100. Most of the missing ones, such as JNJ, PG, MCD, LOW, MMM and T, had no full news history when we fixed the universe. Several are stocks with low volatility, which an inverse-variance rule would weight most. This affects the two portfolios alike, and so it matters less for their difference than for their results against SPY.
- **Survivorship bias.** The universe has only stocks that still trade, so a member that left the market is not in it.
- **The forecast and the holding period differ.** The forecast is for the range of one session, and the position also bears the gap of the next night. A forecast of the variance from open to open could give a different result.
- **The two regressions do not start on the same day.** The one with the count leaves out about the first 40 nights of 2023.
- **The universe overlaps that of the forecast study.** The earlier paper found the 1.21% gain on 119 of these stocks over almost the same days. The portfolio test is therefore not independent evidence that the forecast gain exists. It measures what that gain was worth in the same sample.
- **One sizing rule.** We test one cap, one buffer and one leverage. A different rule could keep more of the forecast gain or less.
- **Diagnostic replays.** The cost stages, the flat costs and the larger accounts were chosen after the first results.
- **Nights without data.** A night for which GDELT served too few files reads as a normal night, so the count has no effect then.

## Conclusion

A better volatility forecast made a slightly better portfolio before costs, and not after them. The overnight news count lowered the loss of the forecast by 1.21% in an earlier test. In a volatility-managed portfolio of S&P 100 stocks, it raised the Sharpe ratio before costs from 0.912 to 0.950, and it did not reduce the maximum drawdown. It also raised turnover by 7.5%, so its gain ends when a trade costs about 33 bp of its value, with an interval from 4 to 64 bp. Under the project's cost model, the count lowered the net Sharpe ratio from −0.109 to −0.148, and both strategies were rejected. The cost model probably overstates the spread, so the sign of the net effect for a low-cost investor is open. The rejection is not open, because the protocol requires a higher return than SPY, and both portfolios earned less than SPY before any cost. Their Sharpe ratios before costs were higher than that of SPY, so a comparison on risk-adjusted return needs a better measure of the spread.

## References

- Abdi, F., & Ranaldo, A. (2017). *A simple estimation of bid-ask spreads from daily close, high, and low prices*. The Review of Financial Studies, 30(12), 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Corsi, F. (2009). *A simple approximate long-memory model of realized volatility*. Journal of Financial Econometrics, 7(2), 174–196. [doi.org/10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001).
- Gârleanu, N., & Pedersen, L. H. (2009). *Dynamic trading with predictable returns and transaction costs*. NBER Working Paper 15205. [nber.org/papers/w15205](https://www.nber.org/papers/w15205).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Parkinson, M. (1980). *The extreme value method for estimating the variance of the rate of return*. Journal of Business, 53(1), 61–65. [doi.org/10.1086/296071](https://doi.org/10.1086/296071).
- Patton, A. J. (2011). *Volatility forecast comparison using imperfect volatility proxies*. Journal of Econometrics, 160(1), 246–256. [doi.org/10.1016/j.jeconom.2010.03.034](https://doi.org/10.1016/j.jeconom.2010.03.034).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [stat.purdue.edu](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Wołyniak, J., & Ślepaczuk, R. (2026). *From forecast error to trading outcomes: A chronological decision-layer evaluation of frozen models in hourly Bitcoin*. arXiv preprint. [arXiv:2612.03609](https://arxiv.org/abs/2612.03609).

## Appendices

### Appendix A: Reproduce

The backtests pull daily prices from Yahoo Finance and news counts from GDELT to a private local store. Yahoo's prices are not redistributed, so the repository holds only derived results. The first command records both backtests, and the second replays them for the cost stages. The bootstrap seed is 2092.

```bash
uv run python scripts/backtest.py har-vol-managed-open --family
uv run python scripts/newsvol_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_newsvol.py tests/test_paper_figures.py
```

The strategies are [`har-vol-managed-open`](../../registry/strategies/har-vol-managed-open.yaml) and [`har-news-vol-managed-open`](../../registry/strategies/har-news-vol-managed-open.yaml). The forecast and the overnight count are in [`open_familyoffice/overnight/`](../../open_familyoffice/overnight/). The replays are in [`scripts/newsvol_experiments.py`](../../scripts/newsvol_experiments.py), and the figures are in [`scripts/newsvol_figures.py`](../../scripts/newsvol_figures.py). The rows of every table are in [`results.jsonl`](results.jsonl).

### Appendix B: The factor regressions

The recorded backtests include a regression on the five factors of Kenneth French's library and momentum. We do not interpret them here. The factors run from close to close, whereas the strategies' returns run from open to open, so the two cover different hours. The reported market loading, 0.17 for the baseline, is therefore probably too low. The beta of the same portfolio to SPY, with both measured from open to open, is 0.46.
