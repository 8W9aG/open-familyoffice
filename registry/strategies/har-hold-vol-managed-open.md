# Volatility-managed S&P 100 at the open, open-to-open forecast (#2600)

The baseline of the second pair of pre-registered trials in the family `har-vol-managed-open`. It is `har-vol-managed-open` with an open-to-open target. Both strategies of the pair were committed before any backtest of them ran.

## In brief

- **Claim:** Sizing each large US stock by the inverse of its forecast open-to-open variance beats SPY after costs.
- **Rule:** At each open, hold each S&P 100 member at 1.5/N times min(1, 0.000112 over its forecast open-to-open variance).
- **Result:** Sharpe +0.42 against buy-and-hold's +0.95 from 2024 to 2026, with a drawdown of 11% against 20%; rejected.

## The claim

A portfolio that holds less of a stock when its forecast variance is high earns more for its risk than SPY, after costs and margin interest. This strategy is also the baseline for `har-news-hold-vol-managed-open`.

## The mechanism

A position that fills at the open is held to the next open. Its risk is the session's variance plus the variance of the night's gap. `har-vol-managed-open` forecast the session alone. This strategy forecasts both, so it sizes by the risk that the position carries.

## The sources

- Moreira and Muir (2017), *Volatility-managed portfolios* (`docs/literature/volatility-managed-portfolios.md`).
- Corsi (2009), the HAR model (`docs/literature/corsi-har-rv.md`).
- Parkinson (1980), the range variance (`docs/literature/parkinson-extreme-value-variance.md`).

## The exact rule

- **Universe:** 132 current and former S&P 100 stocks with GDELT news since 2023. A stock must be a member on the day.
- **Timing:** It decides at 09:30 New York time and fills at that day's open (`fill: open`).
- **Target:** `log_hold`, the log of the session's range variance plus the squared gap from the close to the next open. A dividend is added back to the next open.
- **Forecast:** One regression over all the tickers of `log_hold` on the log range variance of the last day, its 5-day mean and its 22-day mean. It uses every day since 2023-01-03 whose next open is known by the fit's last day, and is refit every 21 days.
- **Sizing:** The gross is at most 1.5. The cap constant is the median 2023 open-to-open variance, 0.000168, over 1.5. A position is kept while its target is within 25% of it.
- **Benchmark:** `SPY`, which also fills at the open.
- **Family:** `har-vol-managed-open`, with 4 trials.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than SPY, or a smaller drawdown with a similar return. Refuted if it fails the verdict's tests against SPY.

## The result

**Note, 2026-12-26 (#4316): rerun with its family, still rejected.** The news counts of five companies changed (`docs/analyses/gdelt-company-names.md`). This rule reads no news, so its rerun is the baseline for the rules that do. On the 746 days that both records share, the net return a year is +8.05%, against +8.05% before. The test now ends on 2026-12-24. Over the whole test, the return a year is +8.2% and the Sharpe ratio is +0.42, against +17.3% and +0.95 for buy-and-hold. The DSR is 0.637 over 5 trials. The numbers below are from the earlier runs.

**Note, 2026-12-23 (#3811): rerun beside the strategies that read the news, still rejected.** This rule reads no news, so the new `gdelt` series of six brands don't change it. Its returns are the same on the 740 days that both records share. The test now ends on 2026-12-22. Over the whole test, the return a year is +8.0% and the Sharpe ratio is +0.40, against +16.9% and +0.93 for buy-and-hold. The DSR is 0.627 over 5 trials. The numbers below are from the earlier runs.

The test has 736 daily periods, from 2024-01-03 to 2026-12-08, with IBKR costs, quoted spreads from 2013, margin interest and UK tax. It was evaluated at 2026-12-09T03:05Z, the time of the first pair's runs, so the four strategies read the same bars.

**Verdict: rejected.** It fails the deflated Sharpe ratio (DSR 0.773 against 0.95, over 4 trials, protocol 9), StepM on alpha, and the excess over SPY after costs and tax.

| Metric | Strategy (net) | SPY |
| --- | --- | --- |
| Total return | +27.7% | +57.8% |
| Return a year | +8.71% | +16.84% |
| Volatility | 9.94% | 16.01% |
| Sharpe ratio | 0.467 | 0.941 |
| Sortino ratio | 0.643 | 1.345 |
| Maximum drawdown | −11.22% | −19.80% |

- **Costs:** 15.3% of the starting capital, with a turnover of 5.99% a rebalance.
- **Exposure:** the mean gross exposure was 91.1%, in the market on every day.
- **Before costs:** the return was 13.78% a year, with a Sharpe ratio of 0.908, scaled by √252. That return is below SPY's.

**What the result means.** Before costs, the open-to-open target changed nothing against `har-vol-managed-open` (−0.005 bp a day, t = −0.10). After costs, it added 0.139 bp a day (t = 2.62), because turnover fell from 6.56% to 5.99% a rebalance. The strategy still earns less than SPY before any cost. The paper *Does Forecasting the Whole Holding Period Rescue the News Count?* (`papers/news-volatility-open-to-open/`) compares the four strategies.

## What it did without

- **Current quoted spreads.** The harness uses one quoted spread from 2013 for each stock (#2302).
- **Some members.** On the first day, it has 93 S&P 100 members. Most of the others, such as JNJ and PG, had no full news history.
- **Delisted stocks.** The universe has only stocks that still trade.
- **A crisis.** The period has none of the harness's crisis windows.
- **Matching factor returns.** The factor regressions compare close-to-close factors with open-to-open returns, so their loadings are not reliable.
