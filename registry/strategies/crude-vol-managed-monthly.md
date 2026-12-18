# Crude oil futures at a volatility target, rebalanced monthly

## The claim

At the start of each month, hold `CL` (the WTI crude oil front-month future) long at the weight `min(1.0, 0.30 / σ_21)`, where `σ_21` is the annualized volatility of `CL`'s last 21 daily returns. Keep the rest in three-month US Treasury bills (`DTB3`). This rule has a higher net Sharpe ratio than `CL` held at full weight, after costs and UK tax. It also has a lower volatility and a smaller largest loss than a fixed position in `CL` at the same mean weight.

This is an explore draw (`draw-1218034633`: strategies, explore, futures, monthly). It is the first trial in a new family.

## The mechanism

- **Volatility clusters, and the mean return does not follow it.** In `docs/tickers/CL.md` (section 4), the autocorrelation of `CL`'s absolute daily returns is 0.243, 0.223 and 0.193 at lags 1, 5 and 21. The autocorrelation of the returns themselves is near zero. So the volatility of the last month predicts the volatility of the next month, but not its return. A book that holds less after a wild month takes less of the next month's risk, and gives up a smaller part of the mean return (Moreira and Muir 2017).
- **Crude's worst days come in clusters.** Four of the ten largest falls and the six largest rises in `CL`'s history came in March to May 2020 (section 4 of the report). The 2008 crash also came after months of high volatility. A month's delay misses the first days of a cluster, but not the rest of it.
- **Who loses to it:** holders of `CL` at a fixed weight, who carry the full variance drag of a 41% volatility in the wild months. Moskowitz, Ooi and Pedersen (2012) scale each future by its own volatility for the same reason.

The rule also has a cost. A volatility spike that comes after a calm month gets the full weight until the next month starts.

## The sources

- The idea is the second in `docs/tickers/CL.md`, section 8, which read `CL`'s full history to `data_through: 2026-12-15`. So the idea carries hindsight, and the spec sets `sample_end: 2026-12-15`. No span of the backtest is after it.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. Its rule scales each future by the inverse of its ex-ante volatility.
- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644. Reviewed in `docs/literature/volatility-managed-portfolios.md`. It rebalances monthly on the last month's realized variance.
- Harvey, C. R. et al. (2018). The impact of volatility targeting. *Journal of Portfolio Management* 45(1), 14–33. Reviewed in `docs/literature/impact-of-volatility-targeting.md`. It finds that volatility targeting lowers the left tail of risk assets, and that it raises the Sharpe ratio most where volatility and return are negatively related.
- Cederburg, S. et al. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics* 138(1), 95–117. Reviewed in `docs/literature/volatility-managed-portfolios-reply.md`. It finds that the gain out of sample is often small. This is the main reason to expect a weak result.

## What the dependency graph says

Section 4 of `docs/tickers/CL.md` says that the latest build has no usable edge into `CL`. The draw's suggested edges go into `6E`, `MGC` and `HE`, not `CL`. The rule reads only `CL`'s own prices, so it uses no edge.

## The exact rule

- Ticker: `CL`, Yahoo Finance's `CL=F`, daily bars from 2000-08-23, back-adjusted at each roll by the harness.
- Horizon: `monthly`. The rule acts once, at the start of each month.
- Parameters: `window: 21`, `target_vol: 0.30`. The window is one month, as in Moreira and Muir. The target is below `CL`'s 41% long-run volatility, so the cap of 1.0 does not bind in most months. The values are fixed before the test, and are the same as `bito-vol-managed-monthly`'s. They are not tuned.
- Score: `price`. With `side: long` and `weights: equal`, the rule always holds `CL`, and only the sizing changes the weight.
- Sizing: `weights: equal`, `side: long`, `window: window`, `target_volatility: target_vol`. The book scales down to a 30% annual volatility on the last 21 daily bars, and never up. The rest earns the bill rate.
- Benchmark: the default, `CL` bought and held.

## The result expected, and what refutes it

Expected: the realized volatility falls from about 41% to about 30%, and the largest loss falls well below `CL`'s 98%. The Sharpe ratio before costs rises a little, because crude's high-volatility months (2008, 2020) had low returns. Costs stay small, because the rule trades once a month. But `CL`'s own Sharpe ratio is only about 0.2, and Cederburg et al. find small gains out of sample. So the DSR most likely fails 0.95. The most likely verdict is rejected, with the risk claim held.

Refuted if the net Sharpe ratio is at or below `CL`'s, or if the DSR is below 0.95. The risk claim is refuted if the book's volatility or largest loss is not below that of a fixed position in `CL` at the book's mean gross weight, on the same days.
