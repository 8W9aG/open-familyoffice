# Volatility-managed S&P 100 at the open, open-to-open forecast (#2600)

The baseline of the second pair of pre-registered trials in the family `har-vol-managed-open`. It is `har-vol-managed-open` with an open-to-open target. Both strategies of the pair were committed before any backtest of them ran.

## In brief

- **Claim:** Sizing each large US stock by the inverse of its forecast open-to-open variance beats SPY after costs.
- **Rule:** At each open, hold each S&P 100 member at 1.5/N times min(1, 0.000112 over its forecast open-to-open variance).
- **Result:** to come.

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

To come.

## What it did without

- **Current quoted spreads.** The harness uses one quoted spread from 2013 for each stock (#2302).
- **Some members.** On the first day, it has 93 S&P 100 members. Most of the others, such as JNJ and PG, had no full news history.
- **Delisted stocks.** The universe has only stocks that still trade.
- **A crisis.** The period has none of the harness's crisis windows.
- **Matching factor returns.** The factor regressions compare close-to-close factors with open-to-open returns, so their loadings are not reliable.
