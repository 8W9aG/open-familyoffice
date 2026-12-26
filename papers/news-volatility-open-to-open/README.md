# Does Forecasting the Whole Holding Period Rescue the News Count? An Open-to-Open Target for a Volatility-Managed S&P 100 Book

A portfolio that trades at the open holds each position until the next open, so it bears the session and the night that follows it. An earlier paper sized such a portfolio of S&P 100 stocks with a forecast of the session's range alone, and found that a count of overnight news gave almost no gain after costs. This paper asks whether that result came from the target of the forecast. We register two more strategies, with and without the count, whose forecast is of the variance from one open to the next: the session's range variance plus the squared gap to the next open. We then replay both pairs on the same prices, from January 2024 to December 2026 (736 daily returns). With the new target, the count adds 0.17 basis points a day before costs ($t = 2.6$) and raises the Sharpe ratio by 0.040 (bootstrap $p = 0.030$). The count also raises turnover by 9.3%, so the gain is gone once a trade costs about 31 basis points of its value (95% interval 7 to 60). With USD 100,000, a trade costs about 29 basis points, and 0.03 basis points a day remain ($t = 0.4$). So the news-sized portfolio does not beat the plain one after costs, and the rejection did not come from the target. The target helps in another way. It lowers turnover by 9%, and so it adds 0.14 basis points a day after costs to the portfolio without the count ($t = 2.6$), although it adds nothing before costs. All four strategies are rejected by the project's evaluation protocol, because each earns less than the index fund SPY.

**Status:** Published 2026-12-12. Changes since are in the addenda at the end.

## Introduction

A volatility forecast that sizes positions must forecast the risk of the position that it sizes. Volatility-managed portfolios hold less of an asset when its forecast variance is high (Moreira & Muir, 2017, [review](../../docs/literature/volatility-managed-portfolios.md)). A portfolio that is formed at a close bears the risk from one close to the next. A portfolio that reads news published overnight cannot be formed then, because the news is complete only at the open. It trades at the open and holds the position until the next open. Its risk is the variance of the session plus that of the price gap of the following night.

The [earlier paper](../news-managed-volatility/README.md) of this project tested such a portfolio. It sized each stock of the S&P 100 with a forecast of the stock's range variance in one session, from its high and low (Parkinson, 1980, [review](../../docs/literature/parkinson-extreme-value-variance.md)). A count of the night's news articles about the stock improved that forecast by 1.21% in a statistical test. In the portfolio, the count raised the Sharpe ratio before costs and gave almost nothing after the costs of a small account. That paper named one possible cause in its limitations: the forecast was for the session, and the position also bears the next night. A count of news could help most where the gap matters, so a forecast that leaves out the gap could waste it.

This paper tests that cause. It keeps every part of the earlier design and changes only the target of the forecast. It asks whether the count then pays for its trades. The paper makes four contributions.

- We define a variance from one open to the next, from daily prices, that covers exactly the period that a position at the open is held.
- We register two strategies with this target, with and without the news count, before any backtest of them. With the earlier pair, the family has four trials.
- We replay both pairs on the same prices, so that the comparison of the targets does not depend on a revision of the data.
- We separate two effects of the target: its effect on the value of the count, and its effect on the cost of the portfolio without the count.

The question is part of the [research questions](../../docs/research-questions.md) on news and trading.

## Related work

Moreira and Muir (2017) report that portfolios scaled by the inverse of their recent variance have higher Sharpe ratios than the unscaled factors, from monthly data. Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) find that this gain is fragile out of sample across many factors. Both studies scale a portfolio from one month to the next. Our portfolios scale each stock every day, and they trade at the open, so the period of each forecast and the period of each position must match day by day.

The forecast follows the HAR model of Corsi (2009, [review](../../docs/literature/corsi-har-rv.md)), which predicts realised volatility from its own means over a day, a week and a month. Like the earlier paper, we apply its form to the logarithm of a range variance. Parkinson (1980) gives the variance of a period from its high and low. A daily high and low cover only the hours of trading, so the estimator misses the gap from one close to the next open, as our [review](../../docs/literature/parkinson-extreme-value-variance.md) of it notes. Patton (2011, [review](../../docs/literature/patton-volatility-forecast-comparison.md)) shows that the QLIKE loss ranks forecasts correctly with a noisy proxy of the variance, when the proxy is conditionally unbiased. The earlier paper used that loss to measure the count's gain. A forecast that wins on a loss for the session can still size a position badly when the position covers a longer period. Wołyniak and Ślepaczuk (2026, [review](../../docs/literature/forecast-error-to-trading-outcomes.md)) make the general point that a smaller forecast error need not give a better trading result.

The cost of acting on a fast signal is the subject of Gârleanu and Pedersen (2009, [review](../../docs/literature/dynamic-trading-transaction-costs.md)), who show that an investor who pays to trade gives less weight to a signal that decays fast. The news count of one night is such a signal. Our test measures its value after costs with one fixed rule, and does not search for a rule that trades it more slowly.

## Method

**Terms.** A *trading day* is a session of the New York Stock Exchange. A *basis point* (bp) is 0.01%. *Turnover* is the sum of the absolute changes of the weights at a rebalance. The *gross exposure* is the sum of the absolute weights. The *Sharpe ratio* is the mean daily return over three-month Treasury bills divided by its standard deviation, times $\sqrt{252}$. The *maximum drawdown* is the largest fall of the wealth from an earlier peak. A *trial* is one registered test of a fixed design. *Look-ahead bias* is the use of data that was not public at the time of a decision.

**Universe and timing.** The universe and the timing are those of the earlier paper. The tickers are 132 current and former members of the S&P 100 that still trade and that have news counts since 2023. On each day, a strategy can hold only the stocks that were members of the index then. It decides at 09:30 New York time on day $t$ and trades at the opening price of day $t$. It reads daily prices to day $t - 1$, and news to 09:30 on day $t$.

**The two targets.** Let $H_{i,t}$, $L_{i,t}$, $O_{i,t}$ and $C_{i,t}$ be the high, the low, the open and the close of stock $i$ on day $t$, and $D_{i,t}$ a dividend that goes ex on day $t$. The range variance of the session is

$$
r_{i,t} = \frac{(\ln H_{i,t} - \ln L_{i,t})^2}{4 \ln 2}.
$$

The earlier pair forecasts $y_{i,t} = \ln r_{i,t}$. A position bought at the open of day $t$ is held to the open of day $t + 1$. The new pair therefore forecasts

$$
h_{i,t} = \ln\!\left(r_{i,t} + g_{i,t}^2\right), \qquad g_{i,t} = \ln \frac{O_{i,t+1} + D_{i,t+1}}{C_{i,t}}.
$$

The gap $g_{i,t}$ is the change from the close of day $t$ to the next open. The dividend is added back, so that a stock that goes ex overnight does not show a fall. All prices are on the share basis of the time of the reading, so a split shows no gap. In 2023, the median of $\exp(h_{i,t})$ was $1.68 \times 10^{-4}$, against $1.25 \times 10^{-4}$ for $r_{i,t}$, over the same 31,999 stock-days.

**The forecast.** Each forecast is one regression over all stocks, on the same inputs as before:

$$
\hat z_{i,t} = \beta_0 + \beta_d \, y_{i,t-1} + \beta_w \, \bar y_{i,t-1}^{(5)} + \beta_m \, \bar y_{i,t-1}^{(22)} + \delta \, \beta_a a_{i,t},
$$

where $z$ is $y$ for the earlier pair and $h$ for the new pair, $\bar y^{(k)}$ is the mean of $y$ over $k$ days, and $a_{i,t}$ is the abnormal overnight news count of the earlier paper. Here $\delta$ is 1 for the strategy with the count and 0 for the strategy without it. We kept the inputs, so that the target is the only change. A lag of $h$ as an input would be one day older than a lag of $y$, because $h_{i,t-1}$ needs the open of day $t$. Each regression uses the days since 3 January 2023, and is refit every 21 trading days. A day enters a fit of the new pair only when the open after it is known by the last day of the fit. So a fit reads no data that was not known at its time, and a run that starts later makes the same fits.

**The size of each position.** With $N$ tickers of the universe in the index on the day, the weight of stock $i$ is

$$
w_{i,t} = \frac{1.5}{N} \min\!\left(1, \frac{c}{\exp(\hat z_{i,t})}\right).
$$

The constant $c$ is the median 2023 value of the target divided by 1.5. It is $8.25 \times 10^{-5}$ for the earlier pair and $1.12 \times 10^{-4}$ for the new pair, so a stock with the median variance of its target has a weight of $1/N$ in both. The new constant was set from 2023 data, before the first forecast. A position is not traded while its target weight is within 25% of it.

**Trials.** The two new strategies, with every parameter above, were committed before any backtest of them ran. With the earlier pair, the family has four trials, and the deflated Sharpe ratio of each strategy counts four.

**Data and the replays.** All four backtests are evaluated at one time, 03:05 UTC on 9 December 2026, the time of the first run of the earlier pair. A backtest sees only the prices and news stored by that time. The test therefore runs from 3 January to 8 December 2026 for all four strategies. The store of prices that we used on 12 December 2026 differs slightly from the store of the first run, so the earlier pair's records changed a little. Its rerun is described in an [addendum](../news-managed-volatility/README.md#addenda) to the earlier paper. Every comparison here uses the rerun, so both pairs read the same prices.

**Costs and the verdict.** The costs and the verdict are those of the earlier paper. The harness charges the fixed pricing plan of Interactive Brokers, with a minimum of USD 1 an order, half of each stock's quoted spread from 2013, and margin interest at the bill rate plus 1.5% a year. The starting capital is USD 100,000. The protocol rejects a strategy that fails any of three tests. The first is a deflated Sharpe ratio of at least 0.95 (Bailey & López de Prado, 2014, [review](../../docs/literature/deflated-sharpe-ratio.md)). The second is a stepwise test of the alpha (Romano & Wolf, 2005, [review](../../docs/literature/stepwise-multiple-testing.md)). The third is a positive mean excess return over SPY after costs and tax.

**The paired comparisons.** Two portfolios that differ in one input hold nearly the same stocks, so their daily returns have a correlation above 0.998. We test the daily difference of their returns. Its standard error is that of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)), with 6 lags, from the rule $\lfloor 4 (n/100)^{2/9} \rfloor$ for $n = 736$ days. The interval of the difference in the Sharpe ratio comes from 10,000 circular block bootstrap samples with blocks of 22 days (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)). Its $p$-value comes from the studentized test of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)), with 999 samples and the same blocks of 22 days (seed 2092). As in the earlier paper, we replay each strategy with the costs added one at a time, with one flat cost on each trade from 0 to 40 bp, and with USD 1 million and USD 10 million. These replays use the same rules as the earlier paper's, which were chosen after its first results. They are diagnostic and carry no verdict.

**Figures.** Figure 2 moves. It adds one cost at a time, because its argument is the order in which the costs remove the gain.

## Do the four strategies beat the index?

All four strategies are rejected (Table 1). Each fails the deflated Sharpe ratio, the stepwise test of the alpha and the excess return over SPY. Under the project's protocol, version 9, the deflated Sharpe ratios are 0.754, 0.747, 0.773 and 0.776, far from 0.95. Over the same days, SPY returned 16.84% a year, with a drawdown of −19.8%. No strategy comes near that return, even before costs (Table 2), so the rejection does not depend on the costs.

**Table 1.** The four recorded backtests from 3 January 2024 to 8 December 2026 (736 daily returns), after all trading costs and margin interest, with USD 100,000. The deflated Sharpe ratio counts four trials.

| Strategy | Target | Count | Return a year | Volatility | Sharpe ratio | Maximum drawdown | Costs | Turnover |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `har-vol-managed-open` | session | no | 8.36% | 9.95% | 0.419 | −11.5% | 16.5% | 6.56% |
| `har-news-vol-managed-open` | session | yes | 8.22% | 9.99% | 0.405 | −11.6% | 17.6% | 6.96% |
| `har-hold-vol-managed-open` | open to open | no | 8.74% | 9.96% | 0.454 | −11.2% | 15.3% | 5.99% |
| `har-news-hold-vol-managed-open` | open to open | yes | 8.81% | 10.01% | 0.458 | −11.5% | 16.6% | 6.54% |

The costs are shares of the starting capital over the whole test, and the turnover is the mean at a rebalance. With the new target, the net Sharpe ratio is higher with the count than without it, whereas with the old target it is lower. Both differences are small. The new target has the higher net Sharpe ratio with and without the count, and the lower turnover. The next two sections ask how much of each difference survives a test.

**Table 2.** The same strategies before any cost.

| Strategy | Return a year | Sharpe ratio | Maximum drawdown |
| --- | --- | --- | --- |
| `har-vol-managed-open` | 13.79% | 0.910 | −10.1% |
| `har-news-vol-managed-open` | 14.01% | 0.927 | −10.1% |
| `har-hold-vol-managed-open` | 13.78% | 0.908 | −10.0% |
| `har-news-hold-vol-managed-open` | 14.27% | 0.948 | −10.1% |

## What does the news count add with each target?

With the new target, the count adds a gain before costs that a test can find. The book with the count earns 0.172 bp a day more than the book without it (standard error 0.067, $t = 2.56$), and its Sharpe ratio is higher by 0.040 (95% interval 0.006 to 0.077, $p = 0.030$). With the old target, on the same prices, the gain before costs is 0.077 bp a day ($t = 0.67$), and the difference in the Sharpe ratio is 0.017 ($p = 0.61$). Figure 1 shows both pairs.

![Four rows of a dot and a whisker. With the session target, the count adds 0.077 bp a day before costs and −0.050 after them. With the open-to-open target, it adds 0.172 before costs and 0.027 after them.](media/news.svg)

**Figure 1.** The mean daily return of the book with the news count less that of the book without it, for each target, before costs and after all costs, with USD 100,000. The whiskers are 95% intervals from the Newey-West standard error. Only the gain of the open-to-open target before costs has an interval above zero.

After the costs of USD 100,000, little of the gain remains. With the new target, the count adds 0.027 bp a day ($t = 0.39$), and the difference in the Sharpe ratio is 0.005 ($p = 0.78$). With the old target it subtracts 0.050 bp a day ($t = -0.47$). Figure 2 shows where the gain goes. The quoted spread takes little of it, and the commissions take nearly all the rest. Margin interest changes almost nothing.

![Four rows of a dot and a whisker, shown one at a time: 0.040 before costs, 0.037 after the spread, 0.005 after commissions and 0.005 after margin interest.](media/stages.svg)

**Figure 2.** The yearly Sharpe ratio of the book with the news count less that of the book without it, with the open-to-open target, as each cost is added, with 95% block bootstrap intervals. The figure adds one cost at a time.

The count costs more trades than it earns with a small account. It raises the turnover from 5.99% to 6.54% a rebalance, by 9.3%, and the number of fills from 15,586 to 16,789. The mean fill is about USD 340, so the minimum commission of USD 1 is about 29 bp of a fill. Half of the quoted spread is under 2 bp. The same gain before costs, with these extra fills, is therefore mostly paid to the broker.

The gain before costs is not spread evenly over the years. It is 0.151 bp a day in 2024, 0.036 in 2025 and 0.340 in 2026. The test has three years, so a single year can change the sign of a small difference.

## At what cost of trading does the count stop paying?

The gain of the count falls in a straight line as the cost of a trade rises (Figure 3). With the new target, it reaches zero at a flat cost of about 31 bp of the value traded, with a 95% bootstrap interval from 7 to 60 bp. The cost that the harness charges a USD 100,000 account is about 29 bp of the value traded, so the account is close to the point where the gain ends. With USD 1 million, the commission is a smaller share of each fill, and a trade costs about 4 bp. The count then adds 0.150 bp a day ($t = 2.22$), and the net Sharpe ratio is 0.867 with it and 0.833 without it. With USD 10 million, it adds 0.159 bp a day ($t = 2.36$).

![A falling line from 0.17 bp a day at no cost to −0.05 bp a day at 40 bp. It crosses zero near 31 bp.](media/breakeven.svg)

**Figure 3.** The mean daily return of the book with the count less that of the book without it, with the open-to-open target, when every trade pays one flat cost of its value and nothing else. The thin vertical line is the share of a trade that the quoted spread costs.

With the old target, on the same prices, the line reaches zero near 21 bp. Its interval, from −130 to 66 bp, is wide, because the gain before costs is itself not different from zero.

## What does the target change by itself?

The target also changes the portfolio without the count. Table 3 pairs each strategy with its twin of the other target. Before costs, the new target adds nothing to the book without the count: −0.005 bp a day ($t = -0.10$). After costs, it adds 0.139 bp a day ($t = 2.62$), and its Sharpe ratio is higher by 0.035 (bootstrap $p = 0.012$). Figure 4 shows these differences.

**Table 3.** The mean daily return of each strategy with the open-to-open target less that of its twin with the session target, in bp a day, with USD 100,000.

| Strategies | Before costs | $t$ | After all costs | $t$ |
| --- | --- | --- | --- | --- |
| Without the count | −0.005 | −0.10 | 0.139 | 2.62 |
| With the count | 0.090 | 0.83 | 0.216 | 2.15 |

![Four rows of a dot and a whisker. Without the count, the new target adds −0.005 bp a day before costs and 0.139 after them. With the count, it adds 0.090 before costs and 0.216 after them.](media/target.svg)

**Figure 4.** The mean daily return of each strategy with the open-to-open target less that of its twin with the session target, with 95% Newey-West intervals.

The gain after costs comes from fewer trades. The new target lowers the turnover of the book without the count from 6.56% to 5.99% a rebalance, by 8.8%, and its costs from 16.5% to 15.3% of the starting capital. Adding $g^2$ to the target adds a part of the variance that the range does not track day by day. The forecast of $h$ may therefore move less from one day to the next than the forecast of $y$, although we did not measure this directly. Fewer weights then cross the band of 25%, and fewer trades follow. This gain was not the hypothesis of the trial, and it rests on one cost model and three years.

## Discussion

The target of the forecast mattered for the value of the count before costs, and it did not change the answer after costs. With the session target and the same prices, the count's gain before costs was too small to tell from zero. With the open-to-open target, it was 0.17 bp a day, with a $t$-statistic of 2.6. This is consistent with the idea that the count helps most where the gap matters. One possible mechanism is that news about a stock continues for more than one night, so that a busy night comes before a wider gap on the following night too. We did not test this mechanism, and the paper gives no evidence for it beyond the gain itself.

The earlier paper's gain before costs did not survive the change of data. On the bars of its first records, the count added 0.16 bp a day ($t = 2.4$) with the session target. On the bars of 12 December 2026, it adds 0.08 bp a day ($t = 0.7$). The two stores differ by about $10^{-6}$ on most days, and by more on a few. A gain that a small revision of the data can halve is a fragile gain, and the gain of the new target may be fragile too. We report both on the same bars, so the comparison of the two targets is fair. But neither number should be read as precise.

After costs, the answer to the question is no. With USD 100,000, the news-sized portfolio earns 0.03 bp a day more than the plain one, with a $t$-statistic of 0.4. The count raises turnover by 9.3%, and the minimum commission makes each extra trade cost about 29 bp. The break-even cost, 31 bp, is close to that cost. The rejection of the earlier pair therefore did not come from the target alone. It came from a small gain and from costs that are large for a small account. This resembles the argument of Gârleanu and Pedersen (2009) that a signal which decays fast is worth less to an investor who pays to trade. Their result assumes costs that grow with the square of a trade, whereas our costs are mostly a fixed minimum per order, so the link is an analogy and not a test.

The verdict of the protocol does not depend on any of this. All four portfolios earn less than SPY before any cost, so they fail the test of the excess return whatever the cost of a trade. Their Sharpe ratios before costs, near 0.91 to 0.95, are above the 0.78 of SPY on the same scale, and their drawdowns are about half of SPY's. That is a lower-risk portfolio with a lower return, which a leverage of 1.5 did not lift above the index. Our [review](../../docs/literature/volatility-managed-portfolios.md) of Moreira and Muir (2017) notes the same problem: a scaled strategy with a large alpha and a lower mean than SPY fails the project's test of the excess return.

## Limitations

- **Three years and no crisis.** The test runs from January 2024 to December 2026. It has none of the protocol's crisis windows.
- **One revision of the data changed the earlier result.** The prices that we used differ from those of the earlier records, and the earlier pair's gain before costs halved. The same could happen to the new pair's gain.
- **The universe overlaps that of the forecast study.** The news count's gain in a forecast was found on most of these stocks over almost the same days, so this is not independent evidence that the gain exists.
- **Survivorship bias.** The universe has only stocks that still trade, and on the first day it has 93 members of the S&P 100.
- **One input set.** The new target kept the old inputs. A forecast that also reads past gaps could forecast $h$ better, but it would read data one day older, and it would be another trial.
- **The opening auction.** The harness fills each trade at the opening price, with half of a quoted spread from 2013. It has no model of the price impact in the auction.
- **The gain from lower turnover was not the hypothesis.** It came out of the comparison of the targets, which we chose after we saw the results.
- **Diagnostic replays.** The cost stages, the flat costs and the larger accounts were chosen after the first results of the earlier paper.

## Conclusion

A forecast of the whole holding period made the overnight news count worth more before costs. It did not make the news-sized portfolio better after the costs of a USD 100,000 account. With a target of the variance from one open to the next, the count added 0.17 bp a day before costs ($t = 2.6$), against 0.08 bp ($t = 0.7$) with the session target on the same prices. After costs, 0.03 bp a day remained ($t = 0.4$), because the count raised turnover by 9.3% and the minimum commission made each extra trade costly. The rejection of the earlier pair therefore did not come from the target. The new target did lower turnover by about 9%, and so it raised the net return of the portfolio without the count by 0.14 bp a day. All four strategies are rejected, because none earns as much as SPY.

## References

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

The backtests pull daily prices from Yahoo Finance and news counts from GDELT to a private local store. Yahoo's prices are not redistributed, so the repository holds only derived results. The four records were made with `backtest.run(..., at=...)` and `backtest.record` at 2026-12-09T03:05:10Z, in the two passes of `scripts/backtest.py --family`: each member alone, then each with the family. The command below runs the same family at the present time instead. The second command replays both pairs, and the bootstrap seed is 2092.

```bash
uv run python scripts/backtest.py har-vol-managed-open --family
uv run python scripts/newsvol_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_newsvol.py tests/test_overnight.py tests/test_paper_figures.py
```

The new strategies are [`har-hold-vol-managed-open`](../../registry/strategies/har-hold-vol-managed-open.yaml) and [`har-news-hold-vol-managed-open`](../../registry/strategies/har-news-hold-vol-managed-open.yaml). The target is the rule input `log_hold` in [`open_familyoffice/overnight/reads.py`](../../open_familyoffice/overnight/reads.py), and the rule that keeps a fit from reading a later open is in [`open_familyoffice/overnight/panel.py`](../../open_familyoffice/overnight/panel.py). The replays are in [`scripts/newsvol_experiments.py`](../../scripts/newsvol_experiments.py), and the figures in [`scripts/newsvol_hold_figures.py`](../../scripts/newsvol_hold_figures.py). The rows of every table are in [`results.jsonl`](results.jsonl), each with its pair: `range` for the session target and `hold` for the open-to-open target. The rows of the experiment `target` compare the two pairs.

### Appendix B: Models

Claude Opus 5.5, a language model, proposed the design of the two strategies from the issue, wrote the code and ran the backtests, and wrote this paper. The maintainer opened the issue.

## Addenda

### 2026-12-12

**A rerun without three leaked prices changes the main result (#2842).** The four records above were made at the pinned time 2026-12-09 03:05 UTC, on 12 December. Before #2834, such a rerun stamped the bars that it pulled on 12 December as seen at the pinned time. So three stocks (BKNG, WMB and WMT) had a bar for 8 December 2026 that the backtest could not have seen. The other stocks were carried flat on that day. Only `har-vol-managed-open` read those bars. Its return on 8 December was −0.11%, against −0.67% with the real bars. Its twin `har-news-vol-managed-open` did not read them. So the paired test of the session target had one false gap of −0.57% on one day. Both records of the open-to-open pair read the leaked bars, so in that pair the error cancelled.

We reran all four strategies on 12 December 2026 at the present time, from new stores. #2834 removed the leaked lines from the store, and a pull now refuses a time earlier than the last pull. The new records run from 3 January 2024 to 11 December 2026 (739 daily returns). On the days before 8 December, their returns differ from the records above by less than 0.011 percentage points. The replays of the new records are in [`rerun.jsonl`](rerun.jsonl). The text, tables and figures above, and `results.jsonl`, describe the first records and do not change.

**The news count gives the same gain before costs with both targets.** With the session target, the count now adds 0.165 bp a day before costs (standard error 0.068, $t = 2.42$). Its Sharpe ratio is higher by 0.040 (95% interval 0.004 to 0.074, $p = 0.023$). With the open-to-open target, it adds 0.171 bp a day ($t = 2.55$), and the Sharpe ratio is higher by 0.040 (0.007 to 0.078, $p = 0.022$). The paper reported 0.077 bp a day ($t = 0.67$) for the session target. That value came from the false gap. The new value agrees with the result of the earlier paper, 0.160 bp a day ($t = 2.36$). So the open-to-open target does not rescue the count. The count did not need a rescue, and its gain is the same with either target.

After all costs with USD 100,000, the count adds 0.029 bp a day with the session target ($t = 0.43$, $p = 0.70$), and 0.026 with the open-to-open target ($t = 0.38$, $p = 0.79$). The paper reported −0.050 for the session target. With the session target, the gain reaches zero at a flat cost of 34 bp of the value traded (95% interval 5 to 66 bp), not 21 bp (−130 to 66). With the open-to-open target, the break-even cost is 31 bp (7 to 61), as before. With USD 1 million, the count adds 0.144 bp a day with the session target ($t = 2.12$) and 0.148 with the open-to-open target ($t = 2.21$). With USD 10 million, it adds 0.153 ($t = 2.25$) and 0.158 ($t = 2.35$).

**The target by itself.** Without the count, the open-to-open target adds 0.000 bp a day before costs ($t = 0.01$) and 0.144 after all costs ($t = 2.73$). Its net Sharpe ratio is higher by 0.036 ($p = 0.012$). It lowers the turnover from 6.46% to 5.89% a rebalance, and the costs from 16.5% to 15.2% of the capital. With the count, the target adds 0.006 bp a day before costs ($t = 0.11$), not 0.090, and 0.141 after all costs ($t = 2.43$), not 0.216. So the target's gain after costs comes from fewer trades, with and without the count, and the target adds nothing before costs.

**The new records.** All four strategies are still rejected. The deflated Sharpe ratios are 0.709, 0.714, 0.731 and 0.734 over four trials. Over the same days, SPY returned 15.56% a year, with a drawdown of −19.8%. The gain of the count before costs with the open-to-open target is 0.151 bp a day in 2024, 0.036 in 2025 and 0.333 in 2026. Table A1 replaces Table 1. The three days to 11 December lowered every return, so each Sharpe ratio is lower than in Table 1.

**Table A1.** The four rerun backtests from 3 January 2024 to 11 December 2026 (739 daily returns), after all trading costs and margin interest, with USD 100,000. The Sharpe ratios are scaled by $\sqrt{252}$, as in Table 1. The values before any cost are in brackets.

| Strategy | Return a year | Volatility | Sharpe ratio | Maximum drawdown | Costs | Turnover |
| --- | --- | --- | --- | --- | --- | --- |
| `har-vol-managed-open` | 7.47% (12.82%) | 9.97% | 0.336 (0.824) | −11.5% | 16.5% | 6.46% |
| `har-news-vol-managed-open` | 7.55% (13.29%) | 10.00% | 0.343 (0.863) | −11.6% | 17.6% | 6.95% |
| `har-hold-vol-managed-open` | 7.86% (12.82%) | 9.98% | 0.372 (0.823) | −11.2% | 15.2% | 5.89% |
| `har-news-hold-vol-managed-open` | 7.93% (13.31%) | 10.03% | 0.377 (0.862) | −11.5% | 16.5% | 6.44% |

To reproduce the rerun, run `uv run python scripts/backtest.py har-vol-managed-open --family` and then `uv run python scripts/newsvol_experiments.py`, which writes `rerun.jsonl`.

### 2026-12-14

**A rerun under protocol version 11 moves the numbers of the addendum of 2026-12-12 a little (#2948).** Protocol version 11 changes the verdict's excess check, so every record was run again. The four records were run at their earlier pinned times, from 3 January 2024 to 11 December 2026 (739 daily returns). The store of prices and news on 14 December differs from the store of 12 December in the last bars, on 10 and 11 December 2026. So the two strategies with the news count changed on those days. The two without it changed by less than 0.0001 in their Sharpe ratios. [`rerun.jsonl`](rerun.jsonl) now holds the replays of the new records. The text of the addendum of 2026-12-12 is kept as it was. The new values are below.

With the session target, the count adds 0.159 bp a day before costs ($t = 2.33$), and its Sharpe ratio is higher by 0.038 (95% interval 0.002 to 0.073, $p = 0.027$). With the open-to-open target, it adds 0.166 bp a day ($t = 2.46$), and the Sharpe ratio is higher by 0.038 (0.005 to 0.077, $p = 0.025$). After all costs with USD 100,000, the count adds 0.023 bp a day with the session target ($t = 0.34$) and 0.021 with the open-to-open target ($t = 0.30$). The break-even flat cost is 33 bp (3 to 65) with the session target and 30 bp (5 to 60) with the open-to-open target. Without the count, the open-to-open target adds 0.000 bp a day before costs and 0.144 after all costs ($t = 2.73$), as before. So each conclusion of the addendum of 2026-12-12 stands. All four strategies are still rejected, with deflated Sharpe ratios of 0.592, 0.596, 0.617 and 0.620 over the family's five trials.

**Table A2.** The four backtests of 14 December 2026, as Table A1.

| Strategy | Return a year | Volatility | Sharpe ratio | Maximum drawdown | Costs | Turnover |
| --- | --- | --- | --- | --- | --- | --- |
| `har-vol-managed-open` | 7.47% (12.82%) | 9.97% | 0.336 (0.824) | −11.5% | 16.5% | 6.46% |
| `har-news-vol-managed-open` | 7.53% (13.27%) | 10.00% | 0.341 (0.861) | −11.6% | 17.6% | 6.95% |
| `har-hold-vol-managed-open` | 7.86% (12.82%) | 9.98% | 0.372 (0.823) | −11.2% | 15.2% | 5.89% |
| `har-news-hold-vol-managed-open` | 7.91% (13.29%) | 10.03% | 0.376 (0.861) | −11.5% | 16.5% | 6.44% |

### 2026-12-15

**A rerun under protocol version 12 moves the numbers of the addendum of 2026-12-14 a little (#3123).** Protocol version 12 changes only the position check of betting and prediction-market runs, so it does not change these four strategies. But every record was run again. The four records were run at their pinned times, from 3 January 2024 to 11 December 2026 (739 daily returns). The store of 15 December differs from the store of 14 December in the last bars, on 10 and 11 December 2026, and in small revisions to the benchmark's bars. So the two strategies with the news count changed a little. The two without it kept their Sharpe ratios to 0.0001. [`rerun.jsonl`](rerun.jsonl) now holds the replays of the new records. The text of the earlier addenda is kept as it was. The new values are below.

With the session target, the count adds 0.165 bp a day before costs ($t = 2.43$), and its Sharpe ratio is higher by 0.040 (95% interval 0.004 to 0.074, $p = 0.023$). With the open-to-open target, it adds 0.171 bp a day ($t = 2.55$), and the Sharpe ratio is higher by 0.040 (0.007 to 0.078, $p = 0.022$). After all costs with USD 100,000, the count adds 0.029 bp a day with the session target ($t = 0.43$) and 0.026 with the open-to-open target ($t = 0.38$). The break-even flat cost is 34 bp (5 to 66) with the session target and 31 bp (7 to 61) with the open-to-open target. Without the count, the open-to-open target adds 0.000 bp a day before costs and 0.144 after all costs ($t = 2.73$), as before. So each conclusion of the addendum of 2026-12-12 stands. All four strategies are still rejected, with deflated Sharpe ratios of 0.591, 0.596, 0.617 and 0.621 over the family's five trials.

**Table A3.** The four backtests of 15 December 2026, as Table A1.

| Strategy | Return a year | Volatility | Sharpe ratio | Maximum drawdown | Costs | Turnover |
| --- | --- | --- | --- | --- | --- | --- |
| `har-vol-managed-open` | 7.47% (12.82%) | 9.97% | 0.336 (0.824) | −11.5% | 16.5% | 6.46% |
| `har-news-vol-managed-open` | 7.55% (13.29%) | 10.00% | 0.343 (0.863) | −11.6% | 17.6% | 6.95% |
| `har-hold-vol-managed-open` | 7.86% (12.82%) | 9.98% | 0.372 (0.823) | −11.2% | 15.2% | 5.89% |
| `har-news-hold-vol-managed-open` | 7.93% (13.31%) | 10.03% | 0.377 (0.862) | −11.5% | 16.5% | 6.44% |

### 2026-12-16

**A rerun under protocol version 13 adds one day and keeps each conclusion (#3118).** Protocol version 13 adds a cap on the maximum drawdown of a paper trade. These four strategies are rejected, so the cap does not change them. But every record was run again. The four records now run from 3 January 2024 to 14 December 2026 (740 daily returns). [`rerun.jsonl`](rerun.jsonl) now holds the replays of the new records. The text of the earlier addenda is kept as it was. The new values are below.

With the session target, the count adds 0.166 bp a day before costs ($t = 2.44$), and its Sharpe ratio is higher by 0.040 ($p = 0.022$). With the open-to-open target, it adds 0.169 bp a day ($t = 2.53$), and the Sharpe ratio is higher by 0.039 ($p = 0.022$). After all costs with USD 100,000, the count adds 0.031 bp a day with the session target ($t = 0.45$) and 0.025 with the open-to-open target ($t = 0.36$). The break-even flat cost is 35 bp with the session target and 31 bp with the open-to-open target. Without the count, the open-to-open target adds 0.001 bp a day before costs and 0.145 after all costs ($t = 2.74$). So each conclusion of the addendum of 2026-12-12 stands. All four strategies are still rejected, with deflated Sharpe ratios of 0.587, 0.593, 0.611 and 0.616 over the family's five trials.

### 2026-12-23

**A rerun with page titles counted for six brands keeps each conclusion (#3811).** GDELT rarely names Amazon, Apple, Tesla, Uber, Nike and Cisco as organisations, so the count missed most of their news. An article now also counts for them when its page title has the brand (#3447). Issue #3811 read GDELT's archive again from January 2023, so the six series have one definition over the whole test. The four records now run from 3 January 2024 to 22 December 2026 (746 daily returns). The two strategies without the count have the same returns as before on every shared day. So on those days, only the new news changes the other two. Their net returns a year on those days fall by 0.01 to 0.02 percentage points. [`rerun.jsonl`](rerun.jsonl) now holds the replays of the new records. The text of the earlier addenda is kept as it was. The new values are below.

With the session target, the count adds 0.173 bp a day before costs ($t = 2.63$), and its Sharpe ratio is higher by 0.040 ($p = 0.022$). With the open-to-open target, it adds 0.173 bp a day ($t = 2.60$), and the Sharpe ratio is higher by 0.040 ($p = 0.040$). After all costs with USD 100,000, the count adds 0.032 bp a day with the session target ($t = 0.48$) and 0.015 with the open-to-open target ($t = 0.22$). The break-even flat cost is 34 bp with the session target and 29 bp with the open-to-open target. Without the count, the open-to-open target adds −0.007 bp a day before costs and 0.138 after all costs ($t = 2.61$). So each conclusion of the addendum of 2026-12-12 stands. All four strategies are still rejected, with deflated Sharpe ratios of 0.603, 0.608, 0.627 and 0.628 over the family's five trials.

### 2026-12-26

**With better news counts for five companies, the gain before costs is weaker (#4316).** GDELT writes some company names in another way than the project's registry did, so the count missed almost all of the news of Bank of America, T-Mobile, Cognizant, Booking and SLB. The registry now has the names that a labelled sample supports ([analysis](../../docs/analyses/gdelt-company-names.md)), and issue #4316 read GDELT's archive again from January 2023. The four records now run from 3 January 2024 to 24 December 2026 (748 daily returns). On the 746 days that the records share with the earlier ones, the two strategies without the count change by at most 0.01 percentage points a year. The two strategies with the count lose 0.04 points with the session target and 0.07 with the open-to-open target. [`rerun.jsonl`](rerun.jsonl) now holds the replays of the new records. The text of the earlier addenda is kept as it was. The new values are below.

With the session target, the count adds 0.146 bp a day before costs ($t = 2.13$), against 0.173 on 23 December. Its Sharpe ratio is higher by 0.034 ($p = 0.055$), against 0.040 ($p = 0.022$). With the open-to-open target, it adds 0.133 bp a day ($t = 2.03$), and the Sharpe ratio is higher by 0.030 ($p = 0.080$), against 0.040 ($p = 0.040$). So the count still adds to the mean return before costs, but the gain in the Sharpe ratio is no longer significant at 5% with either target. A gain that shrinks when the count gets more complete is weaker evidence for the count.

After all costs with USD 100,000, the count adds 0.009 bp a day with the session target ($t = 0.13$) and −0.011 with the open-to-open target ($t = -0.17$). The break-even flat cost is 30 bp with the session target (95% interval 1 to 60) and 25 bp with the open-to-open target (0 to 55). Without the count, the open-to-open target adds −0.009 bp a day before costs and 0.136 after all costs ($t = 2.58$). So the other conclusions stand: the count gives nothing after costs, the target does not rescue it, and the target's own gain comes from fewer trades. All four strategies are still rejected, with deflated Sharpe ratios of 0.614, 0.615, 0.637 and 0.634 over the family's five trials.
