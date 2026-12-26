# Volatility-managed S&P 100 at the open, HAR forecast (#2092)

The baseline of a family of two pre-registered trials. Both were committed before any backtest of them ran.

## In brief

- **Claim:** Sizing each large US stock by the inverse of its forecast variance beats SPY after costs.
- **Rule:** At each open, hold each S&P 100 member at 1.5/N times min(1, 0.0000825 over its forecast variance).
- **Result:** Sharpe +0.38 against buy-and-hold's +0.95 from 2024 to 2026, with a drawdown of 12% against 20%; rejected.

## The claim

A portfolio that holds less of a stock when its forecast variance is high earns more for its risk than SPY, after costs and margin interest. This strategy is also the baseline for `har-news-vol-managed-open`.

## The mechanism

Volatility clusters, so past ranges predict the next day's range. Moreira and Muir (2017) hold less when the variance is high, and report a higher Sharpe ratio.

## The sources

- Moreira and Muir (2017), *Volatility-managed portfolios* (`docs/literature/volatility-managed-portfolios.md`).
- Corsi (2009), the HAR model (`docs/literature/corsi-har-rv.md`).
- The project's paper on overnight news and volatility (`papers/news-count-volatility/`, #2076).

## The exact rule

- **Universe:** 132 current and former S&P 100 stocks with GDELT news since 2023. A stock must be a member on the day.
- **Timing:** It decides at 09:30 New York time and fills at that day's open (`fill: open`).
- **Forecast:** One regression over all the tickers of the log of Parkinson's daily variance, on its last day, its 5-day mean and its 22-day mean. It uses every day since 2023-01-03 and is refit every 21 days.
- **Sizing:** The gross is at most 1.5. A position is kept while its target is within 25% of it.
- **Benchmark:** `SPY`, which also fills at the open.
- **Family:** `har-vol-managed-open`, with 2 trials.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than SPY, or a smaller drawdown with a similar return. Refuted if it fails the verdict's tests against SPY.

## The result

**Note, 2026-12-26 (#4316): rerun with its family, still rejected.** The news counts of five companies changed (`docs/analyses/gdelt-company-names.md`). This rule reads no news, so its rerun is the baseline for the rules that do. On the 746 days that both records share, the net return a year is +7.67%, against +7.68% before. The test now ends on 2026-12-24. Over the whole test, the return a year is +7.9% and the Sharpe ratio is +0.38, against +17.3% and +0.95 for buy-and-hold. The DSR is 0.614 over 5 trials. The numbers below are from the earlier runs.

**Note, 2026-12-23 (#3811): rerun beside the strategies that read the news, still rejected.** This rule reads no news, so the new `gdelt` series of six brands don't change it. Its returns are the same on the 740 days that both records share. The test now ends on 2026-12-22. Over the whole test, the return a year is +7.7% and the Sharpe ratio is +0.36, against +16.9% and +0.93 for buy-and-hold. The DSR is 0.603 over 5 trials. The numbers below are from the earlier runs.

**Note, 2026-12-12 (#2600): rerun with 4 trials in the family, still rejected.** Two strategies with an open-to-open target joined the family, so the DSR now counts 4 trials: 0.754 under protocol 9. The rerun was evaluated at the time of the 2026-12-09 run, on this machine's store, whose bars differ slightly from that run's. The Sharpe ratio is now +0.430, scaled by Lo's η(q), and the return a year 8.36%. The paper *Does Forecasting the Whole Holding Period Rescue the News Count?* (`papers/news-volatility-open-to-open/`) compares the four strategies.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 16.4% of the starting capital, against 32.0% before. The Sharpe ratio is +0.40, against −0.11, and the return a year is 8.1%, against 2.8%. Buy-and-hold has a Sharpe ratio of +0.77. The DSR is 0.751 over 2 trials, against 0.417. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test has 735 daily periods, with IBKR costs, estimated spreads, margin interest and UK tax.

**Verdict: rejected.** It fails the deflated Sharpe ratio (DSR 0.417 against 0.95), StepM on alpha, and the excess over SPY after costs and tax.

| Metric | Strategy (net) | SPY |
| --- | --- | --- |
| Total return | +8.4% | +57.7% |
| Return a year | +2.81% | +16.85% |
| Volatility | 9.94% | 16.02% |
| Sharpe ratio | −0.109 | 0.781 |
| Sortino ratio | −0.146 | 1.117 |
| Maximum drawdown | −12.95% | −19.80% |

- **Costs:** 32.0% of the starting capital, with a turnover of 6.46% a rebalance. Costs take 75% of its Sharpe ratio before costs.
- **Financing:** 0.24% of the starting capital. The mean gross exposure was 91.2%.
- **Before costs:** the return was 13.83% a year, with a Sharpe ratio of 0.912. That return is below SPY's, but the Sharpe ratio is above SPY's.

**What the result means.** The strategy cut volatility and drawdown mostly by holding less risk. Small daily trades in about 100 stocks cost more than the sizing earned. The paper *Does a Better Volatility Forecast Make a Better Portfolio?* (`papers/news-managed-volatility/`) compares the two strategies.

## What it did without

- **Current quoted spreads.** The harness uses one quoted spread from 2013 for each stock (#2302).
- **Some members.** On the first day, it has 93 S&P 100 members. Most of the others, such as JNJ and PG, had no full news history.
- **Delisted stocks.** The universe has only stocks that still trade.
- **A crisis.** The period has none of the harness's crisis windows.
- **Matching factor returns.** The factor regressions compare close-to-close factors with open-to-open returns, so their loadings are not reliable.
