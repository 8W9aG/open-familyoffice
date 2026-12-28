# Trend, dips and put-writing in stocks, daily, with equal weights

Draw `draw-1228130358`: an explore draw for a daily portfolio in the equities market. This thesis was written before any test of this portfolio.

## The claim

Three daily stock rules hold stocks for three different reasons, and leave them at different times. With a fixed third of the capital each, they give one book with a higher Sharpe ratio over bills than each rule alone, and that book earns more than its exposure to the S&P 500 explains.

## The mechanism

- **Slow trend.** `us-intl-dual-momentum-daily` holds the better of IVV and EFA over 252 days while IVV's 252-day return is above 0. Whole markets have tended to carry on in the direction of the last year. The rule earns the equity premium outside long falls. Holders who sell late into a long fall lose to it.
- **Short dips.** `soxx-lag1-etf-reversion` holds SOXX after a five-day loss inside a 200-day uptrend, at a volatility of 20% a year. Sellers who need cash at once push a fund below its value for a few days, and a buyer who waits is paid for it. Those sellers lose to it.
- **Calm insurance.** `put-write-vix-curve` holds `CBOE-PUT` while the VIX is below the three-month index. Buyers of puts pay more than the later variance costs. They lose to it on average, and win in a crash.

**Why they should add up.** The dip rule buys in the weeks when the put rule tends to leave, since a loss over five days raises the VIX. The trend rule ignores both, and leaves only after months of losses. So the three positions should not all be large on the worst days. If each sleeve earns a premium and they don't move as one, the mix has less volatility than the mean of its sleeves, and so a higher Sharpe ratio.

**The case against it.** All three are long US stocks when they hold anything. In a fast fall from a high, such as in February 2020, all three can be in the market on the first days. If the shared exposure to stocks sets their returns, the mix is only a smaller holding of stocks, and its best sleeve or SPY does as well.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`, for the trend.
- Lehmann (1990), reviewed in `docs/literature/weekly-reversal-lehmann.md`, for reversal over a week. It ranks single stocks against each other. The sleeve times one fund, which is a weaker form.
- Carr and Wu (2009), reviewed in `docs/literature/variance-risk-premiums.md`, for the premium in index options. Its sample holds no large crash.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for equal weights.

No source tests this mix, and a portfolio spec has no `source` field. So the harness gives no split at a source's date.

**The choice carries hindsight.** I read the records of the registry's daily stock and option rules before I chose, and all three sleeves are candidates there: Sharpe ratios of +0.50, +0.38 and +0.60. The research report `docs/tickers/SOXX.md`, with data through 2026-12-23, led to the SOXX rule. So the sleeves' own returns are not evidence here. The spec sets `chosen_by_results`, so the portfolio can't earn "paper trade" until later returns pass on their own. I did not compute any correlation or any mix of the sleeves before this thesis.

The draw suggested five other strategies. I used its weighting, `equal`, and not its strategies: two hold Treasuries, one is hourly, and the two others are weekly and monthly. The draw is for daily stock rules.

I left out `pead-sp100-sue`, the other daily stock candidate. Its own write-up finds no drift in its releases before costs.

## What the dependency graph says

Only `SOXX` has a research report. Its section 4 says that the latest build has no usable edge into `SOXX`. No sleeve rests on an edge, and this portfolio adds none.

## The exact rule

- **Sleeves, unchanged:** `us-intl-dual-momentum-daily` (IVV and EFA), `soxx-lag1-etf-reversion` (SOXX) and `put-write-vix-curve` (`CBOE-PUT`). Each acts each day.
- **Weighting:** `equal`, a third of the capital each. There is no window and no other parameter.
- **Benchmark:** the harness's own, the tickers bought and held.

I try no other weighting and no other sleeve.

## The result expected, and what refutes it

I judge the claim on the days from the first position of the last sleeve to start, because before that the book is not the three rules. The figures come from the daily returns in the record, over bills.

Expected: a Sharpe ratio of about +0.7 and a maximum drawdown under 20%.

Refuted if one of these is true:

- The Sharpe ratio is at or below that of the best sleeve alone, on the same days.
- The alpha to SPY has a t-statistic below 2, with Newey–West errors of 21 lags. Then the book is mostly a smaller holding of stocks.
- Without the dip sleeve, an equal mix of the other two has a Sharpe ratio at least as high. Then buying dips adds nothing.
- The maximum drawdown is more than half of SPY's.
