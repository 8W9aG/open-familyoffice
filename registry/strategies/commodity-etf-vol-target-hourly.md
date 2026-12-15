# Commodity ETFs at a 12% volatility target, measured on a week of hourly bars

Draw `draw-1215015904`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## The claim

Scaling an equal-weighted basket of the three commodity ETFs with long hourly histories (`GLD`, `SLV`, and `USO`) each hour to a 12% annualised volatility target — measured on the trailing 35 hourly bars (five sessions), capped at 1 with idle cash in three-month US Treasury bills, and held within a 25% rebalance buffer — cuts the basket's maximum drawdown materially and tests whether fast hourly volatility scaling raises the net Sharpe ratio over the unscaled 1/N basket, where Harvey et al. (2018) found no Sharpe gain on daily commodity futures.

## The mechanism

Volatility clusters in commodities, as in equities: in [`docs/tickers/GLD.md`](../../docs/tickers/GLD.md), `GLD`'s daily absolute returns have autocorrelation of 0.136 to 0.170 at lags 1 to 21, and its loss tail is heavier than its gain tail (tail exponent 2.74 against 3.29). Cutting exposure when trailing volatility rises keeps the book small during turbulent crashes — such as the 2008 commodity collapse, the 2011–2015 metals bear market, the April 2020 crude oil shock, and the 2026 gold selloff — while holding a larger share in calm spells.

The mechanism has an explicit theoretical tension in commodities. Harvey et al. (2018) attribute the Sharpe ratio gain of volatility targeting in equities and credit to the leverage effect: volatility rises after losses while expected returns do not, so scaling down after volatility spikes acts like short-horizon trend following. They find no Sharpe ratio gain in bonds, currencies, or commodities, where volatility often spikes during *rallies* (supply shocks in oil, safe-haven surges in gold and silver — an inverse leverage effect), so cutting exposure when volatility jumps can give up upside as well as downside. Even there, they find that volatility targeting cuts the volatility of volatility and the left tail.

Why hourly: a daily 20- to 60-day volatility window reacts slowly to sudden commodity shocks, staying fully exposed through the worst days of a selloff. Thirty-five hourly bars (five regular US trading sessions on Alpha Vantage's 7-bar-per-day grid) detect a regime shift within a day or two. Rebalancing each hour without friction control would churn on intraday noise, so a 25% buffer holds the current shares unless the target share moves by more than a quarter.

Who loses to it: buy-and-hold commodity holders who stay fully exposed through clustered volatility spikes, and counterparties who absorb risk as the scaled book trims into turbulence. Conversely, when volatility spikes during a commodity rally, the scaled rule loses upside relative to unscaled holders.

## The sources

- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., and Van Hemert, O. (2018). *The Impact of Volatility Targeting.* The Journal of Portfolio Management 45(1), Fall 2018, 14–33. Reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md). Reports Sharpe gains for equities (0.40 to 0.49, 1927–2017) but not for bonds, currencies, or commodities, while cutting the volatility of volatility and left-tail losses across all asset classes. Sample end: 2017; published: 2018.
- Moreira, A. and Muir, T. (2017). *Volatility-Managed Portfolios.* The Journal of Finance 72(4), 1611–1644. Reviewed in [`docs/literature/volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md).
- Cederburg, S., O'Doherty, M. S., Wang, F., and Yan, X. (2020). *On the Performance of Volatility-Managed Portfolios.* The Journal of Financial Economics 138(1), 95–117. Reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md). Shows that real-time volatility-managed mixes often fail to beat unscaled benchmarks out of sample.
- Gorton, G. and Rouwenhorst, K. G. (2006). *Facts and Fantasies about Commodity Futures.* Financial Analysts Journal 62(2), 47–68. Reviewed in [`docs/literature/commodity-futures-facts.md`](../../docs/literature/commodity-futures-facts.md). Notes positive skewness and roll-yield drag in futures-based commodity exposure (`USO` holds front-month WTI futures, unlike physical bullion trusts `GLD` and `SLV`).
- Repo precedent: [`spy-vol-target-hourly`](spy-vol-target-hourly.md) applied these exact parameters (`window: 35`, `target: 0.12`, `buffer: 0.25`) to hourly `SPY` and earned a candidate verdict (Sharpe +0.46 against +0.40, drawdown −41% against −56%). [`crypto-vol-managed-hourly`](crypto-vol-managed-hourly.md) applied hourly volatility management to `BTC-USD` and `ETH-USD`. No hourly strategy in the registry yet tests volatility targeting on commodity ETFs.

## Dependency graph

- `docs/tickers/GLD.md` (section 4, data through 2026-12-10) reports that the latest dependency graph build (`all`) has no usable edge into `GLD`. `SLV` and `USO` do not yet have ticker research reports in `docs/tickers/`.
- The `all-2020-01-01` build (`registry/graphs/suggested-edges.json`) lists five Granger edges into these tickers: monthly euro-area HICP (`fred/CP0000EZ19M086NEST`) predicting `GLD` (lag 1, sign −1) and `USO` (lag 5, sign −1), and daily `NQ=F`, `EEM`, and `QQQ` predicting `SLV` (lag 1, sign +1).
- This thesis uses **none** of those edges. Volatility targeting scales total exposure using the basket's own trailing realised volatility rather than forecasting return direction from external series.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares), `SLV` (iShares Silver Trust), and `USO` (United States Oil Fund) — all three registered commodity ETFs with long hourly bars from `alpha-vantage-intraday` (from 2004–2006 to 2026, seven regular-session bars per day; `DBA`, `DBB`, and `DBE` have only Yahoo's ~730 days of hourly bars, too short to judge).
- Score: `price`, so every listed ticker in the basket is held in equal target shares before volatility scaling.
- Sizing: `weights: equal`, `side: long`, `window: window` (`35` hourly bars, five regular sessions), `target_volatility: target` (`0.12`, 12% annualised portfolio volatility, scaled down only and never levered above 1.0, with idle cash in three-month US Treasury bills `DTB3`), and `buffer: buffer` (`0.25`, keeping held shares while the target share is within 25% of them).
- Horizon: `hourly`, reviewed each hour of the regular US session.
- Benchmark: equal-weight buy-and-hold of the universe (`GLD`, `SLV`, `USO`, default when `benchmark` is omitted), matching Harvey et al.'s direct comparison of volatility-targeted against unscaled exposure.
- Parameters are copied verbatim from [`spy-vol-target-hourly`](spy-vol-target-hourly.md) before any test and are not tuned.

## The result expected, and what refutes it

Expected: a markedly smaller maximum drawdown (by at least 10 percentage points) and lower realised volatility than the unscaled 1/N basket of `GLD`, `SLV`, and `USO`, alongside a lower compound annual return because the unlevered cap holds less than 100% exposure on average. On Sharpe ratio, Harvey et al.'s cross-asset boundary makes the prior cautious: hourly measurement may add a small Sharpe gain by cutting exposure faster during crashes like 2008 and April 2020, or may leave Sharpe flat or lower if volatility spikes during commodity rallies cut upside.

Refuted as a Sharpe-improving strategy if the net Sharpe ratio after costs is at or below the unscaled 1/N basket's over the full sample, or after Harvey et al.'s sample end (2018 onward), or if the deflated Sharpe ratio does not pass the harness's threshold. Refuted as a tail-risk control if the maximum drawdown is not meaningfully smaller than the unscaled basket's.
