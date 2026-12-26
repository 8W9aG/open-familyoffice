# Volatility-managed S&P 100 at the open, open-to-open forecast and overnight news (#2600)

One of the second pair of pre-registered trials in the family `har-vol-managed-open`. It is `har-news-vol-managed-open` with an open-to-open target. Both strategies of the pair were committed before any backtest of them ran.

## In brief

- **Claim:** With a target that covers the whole hold, the overnight news count raises the net Sharpe ratio over its baseline.
- **Rule:** At each open, hold each S&P 100 member at 1.5/N times min(1, 0.000112 over its forecast open-to-open variance).
- **Result:** Sharpe +0.41 against buy-and-hold's +0.95 from 2024 to 2026, with a drawdown of 11% against 20%; rejected.

## The claim

The paper *Does a Better Volatility Forecast Make a Better Portfolio?* (`papers/news-managed-volatility/`) found that the news count added 0.16 bp a day before costs, and almost nothing after the costs of a USD 100,000 account. Its forecast covered one session, but the position also carries the next night. If the count's value was lost because the target was wrong, this strategy beats `har-hold-vol-managed-open` after costs.

## The mechanism

A position that fills at the open is held to the next open. Its risk is the session's variance plus the variance of the night's gap. A forecast of the session alone sizes a stock with large overnight gaps, such as one near its earnings, as if it were safer than it is. News at night often comes before such gaps.

## The sources

- Moreira and Muir (2017), *Volatility-managed portfolios* (`docs/literature/volatility-managed-portfolios.md`).
- Corsi (2009), the HAR model (`docs/literature/corsi-har-rv.md`).
- Parkinson (1980), the range variance (`docs/literature/parkinson-extreme-value-variance.md`).
- The project's paper on overnight news and volatility (`papers/news-count-volatility/`, #2076).

## The exact rule

- **Universe:** 132 current and former S&P 100 stocks with GDELT news since 2023. A stock must be a member on the day.
- **Timing:** It decides at 09:30 New York time and fills at that day's open (`fill: open`).
- **Target:** `log_hold`, the log of the session's range variance plus the squared gap from the close to the next open. A dividend is added back to the next open.
- **Forecast:** One regression over all the tickers of `log_hold` on the log range variance of the last day, its 5-day mean, its 22-day mean and the abnormal overnight news count. It uses every day since 2023-01-03 whose next open is known by the fit's last day, and is refit every 21 days.
- **Sizing:** The gross is at most 1.5. The cap constant is the median 2023 open-to-open variance, 0.000168, over 1.5. A position is kept while its target is within 25% of it.
- **Benchmark:** `SPY`, which also fills at the open.
- **Family:** `har-vol-managed-open`, with 4 trials.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than `har-hold-vol-managed-open`. Refuted if it isn't higher, or if it fails the verdict's tests against SPY.

## The result

**Note, 2026-12-26 (#4316): rerun with better news counts for five companies, still rejected.** The `gdelt` series of BAC, TMUS, CTSH, BKNG and SLB now have the names that GDELT gives these companies, from 2023 on. Before, they missed almost all of the articles (`docs/analyses/gdelt-company-names.md`). On the 746 days that both records share, the net return a year is +8.02%, against +8.09% before. The test now ends on 2026-12-24. Over the whole test, the return a year is +8.2% and the Sharpe ratio is +0.41, against +17.3% and +0.95 for buy-and-hold. The DSR is 0.634 over 5 trials. The numbers below are from the earlier runs.

**Note, 2026-12-23 (#3811): rerun with page titles counted for six brands, still rejected.** The `gdelt` series of AMZN, AAPL, TSLA, UBER, NKE and CSCO now count an article when its page title names the brand, from 2023 on. Before, they missed most of those articles (`docs/analyses/gdelt-title-match.md`). On the 740 days that both records share, the net return a year is +7.83%, against +7.85% before. The test now ends on 2026-12-22. Over the whole test, the return a year is +8.1% and the Sharpe ratio is +0.40, against +16.9% and +0.93 for buy-and-hold. The DSR is 0.628 over 5 trials. The numbers below are from the earlier runs.

The test has 736 daily periods, from 2024-01-03 to 2026-12-08, with IBKR costs, quoted spreads from 2013, margin interest and UK tax. It was evaluated at 2026-12-09T03:05Z, the time of the first pair's runs, so the four strategies read the same bars.

**Verdict: rejected.** It fails the deflated Sharpe ratio (DSR 0.776 against 0.95, over 4 trials, protocol 9), StepM on alpha, and the excess over SPY after costs and tax.

| Metric | Strategy (net) | SPY |
| --- | --- | --- |
| Total return | +28.0% | +57.8% |
| Return a year | +8.78% | +16.84% |
| Volatility | 9.99% | 16.01% |
| Sharpe ratio | 0.473 | 0.941 |
| Sortino ratio | 0.652 | 1.345 |
| Maximum drawdown | −11.48% | −19.80% |

- **Costs:** 16.6% of the starting capital, with a turnover of 6.54% a rebalance.
- **Exposure:** the mean gross exposure was 91.6%, in the market on every day.
- **Before costs:** the return was 14.27% a year, with a Sharpe ratio of 0.948, scaled by √252. That return is below SPY's.

**What the result means.** Before costs, the count added 0.172 bp a day against `har-hold-vol-managed-open` (t = 2.56), against 0.077 bp (t = 0.67) with the session target on the same bars. After all costs, it added 0.027 bp a day (t = 0.39), because turnover rose by 9.3%. The gain ends when a trade costs about 31 bp (95% interval 7 to 60). So the target was not why the first pair failed after costs. The paper *Does Forecasting the Whole Holding Period Rescue the News Count?* (`papers/news-volatility-open-to-open/`) compares the four strategies.

## What it did without

- **Current quoted spreads.** The harness uses one quoted spread from 2013 for each stock (#2302).
- **Some members.** On the first day, it has 93 S&P 100 members. Most of the others, such as JNJ and PG, had no full news history.
- **Delisted stocks.** The universe has only stocks that still trade.
- **A crisis.** The period has none of the harness's crisis windows.
- **Matching factor returns.** The factor regressions compare close-to-close factors with open-to-open returns, so their loadings are not reliable.
