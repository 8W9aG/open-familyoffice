# Commodity ETFs weighted by inverse volatility and scaled to a 10% hourly target

Draw `draw-1214205057`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## The claim

A long-only basket of gold (`GLD`), silver (`SLV`), and crude oil (`USO`) ETFs weighted by inverse trailing hourly volatility and scaled each hour to a 10% annualised volatility target earns a higher net Sharpe ratio and a materially smaller maximum drawdown than an unscaled 1/N buy-and-hold basket of the same three funds.

## The mechanism

Volatility in commodities clusters sharply during market stress—such as the 2008 global financial crisis, the 2014–2015 oil collapse, the April 2020 crude crash, and the 2026 precious-metals reversal—yet expected returns do not rise proportionally with short-horizon volatility. Two channels work together here:

1. **Cross-asset risk balance (`inverse_volatility`).** Crude oil (`USO`) and silver (`SLV`) are far more volatile than gold (`GLD`). An equal-weight basket lets oil and silver dominate portfolio variance and drawdowns. Weighting each ETF inversely by its trailing 35-bar (one-week) hourly volatility equalises risk contributions across the three commodities and shifts capital away from whichever contract is undergoing an acute volatility spike.
2. **Portfolio volatility targeting (`target_volatility: 0.10`).** Harvey et al. (2018) show that scaling both individual assets and the overall portfolio to a 10% volatility target cuts the volatility of volatility and the left tail across all asset classes, including commodities, even though single-asset commodities do not share equities' uniform leverage effect (where volatility rises primarily after losses). Measuring volatility on 35 hourly bars (five regular trading sessions of seven bars) reacts within a day or two to sudden commodity crashes rather than waiting weeks as a daily estimator must. Idle capital sits in three-month US Treasury bills (`DTB3`), which earns positive carry during turbulent regimes.
3. **Turnover control (`buffer: 0.25`).** Hourly re-estimation would otherwise generate continuous small trades and pay wide range-estimated spreads (especially on `USO`, which has no quoted spread, and on `GLD` and `SLV` before 2024). Holding existing weights whenever the target is within 25% of the current share keeps trading low while still responding to genuine volatility surges.

Who loses to it: unscaled commodity investors and constant-weight index holders who remain fully exposed to high-volatility contracts through crash clusters and absorb the full left tail, as well as counterparties demanding liquidity when volatility spikes.

## The sources

- **Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., and Van Hemert, O. (2018).** *The Impact of Volatility Targeting.* The Journal of Portfolio Management 45(1), Fall 2018, 14–33. Reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md). Sample end: `2017`; published: `2018` (as stated in the source). Its headline finding is that 10% volatility targeting raises the Sharpe ratio of equities and credit through the leverage effect, does not reliably raise the Sharpe ratio of bonds, currencies, or commodities on average, and cuts the volatility of volatility and left-tail losses in every asset class. It also notes that intraday volatility measurement and two-level (asset plus portfolio) scaling are distinct trials to test.
- **Moreira, A. and Muir, T. (2017).** *Volatility-Managed Portfolios.* The Journal of Finance 72(4), 1611–1644. Reviewed in [`docs/literature/volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md). Sample end: `2015`; published: `2017`.
- **Cederburg, S., O'Doherty, M. S., Wang, F., and Yan, X. (2020).** *On the Performance of Volatility-Managed Portfolios.* Reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md). Warns that real-time out-of-sample volatility-managed gains often weaken relative to full-sample spanning alphas.
- **Gorton, G. and Rouwenhorst, K. G. (2006).** *Facts and Fantasies about Commodity Futures.* Financial Analysts Journal 62(2), 47–68. Reviewed in [`docs/literature/commodity-futures-facts.md`](../../docs/literature/commodity-futures-facts.md). Notes positive monthly skewness in broad commodity futures indices, whereas `docs/tickers/GLD.md` (section 4) documents negative daily skewness (−0.31) and heavier loss tails in `GLD`, making the commodity leverage/tail effect an empirical question on this basket.
- **Related repo units:** [`spy-vol-target-hourly`](spy-vol-target-hourly.md) applied 35-bar hourly volatility targeting with a 25% buffer to `SPY` (Sharpe +0.46 vs +0.40, drawdown −41% vs −56%; candidate). [`crypto-vol-managed-hourly`](crypto-vol-managed-hourly.md) combined hourly inverse-volatility weights with a volatility target and 25% buffer on spot crypto. Neither has been tested on hourly commodity ETFs.

## What the dependency graph says

- `docs/tickers/GLD.md` (section 4, `data_through: 2026-12-10`) reports that the latest dependency graph build has **no usable edge into `GLD`**. No ticker research reports exist yet for `SLV` or `USO` in `docs/tickers/`.
- In the historical 2020-01-01 build (`registry/graphs/suggested-edges.json`, `all-2020-01-01`), five Granger edges point into these tickers: `fred/CP0000EZ19M086NEST -> yahoo-finance/GLD` (monthly, lag 1, sign −1), `fred/CP0000EZ19M086NEST -> yahoo-finance/USO` (monthly, lag 5, sign −1), and three daily equity-to-silver edges (`yahoo-finance/NQ=F`, `yahoo-finance/EEM`, and `yahoo-finance/QQQ -> yahoo-finance/SLV`, lag 1, sign +1).
- This thesis **uses none of those edges**. It reads only each commodity ETF's own trailing hourly return volatility.

## The exact rule

- **Tickers:** `GLD`, `SLV`, and `USO` — all three regulated NYSE Arca commodity ETFs with Alpha Vantage hourly regular-session bars (`alpha-vantage-intraday`, seven bars per regular session, back to 2004–2006; `GLD`, `SLV`, and `USO` share the span from 2006 to 2026). The first bar of each session includes the overnight return.
- **Horizon:** `hourly`, reviewed at every hourly bar.
- **Score:** `price` (all three ETFs are always eligible).
- **Sizing:** `weights: inverse_volatility`, `side: long`, `window: 35` (five regular sessions = one week of hourly bars, matching `spy-vol-target-hourly`), `target_volatility: 0.10` (Harvey et al. 2018's 10% annual target; scaled down only, never above gross 1.0, with idle capital earning three-month US Treasury bills `DTB3`), and `buffer: 0.25` (matching `spy-vol-target-hourly` and `crypto-vol-managed-hourly`).
- **Benchmark:** default 1/N buy-and-hold of `GLD`, `SLV`, and `USO`.
- **Parameters:** fixed ahead of the test with no search (`window: 35`, `target: 0.10`, `buffer: 0.25`). This is one trial.

## The result expected, and what refutes it

**Expected:** a substantially lower maximum drawdown and realised volatility than 1/N buy-and-hold of `GLD`, `SLV`, and `USO`, with low annual turnover thanks to the 25% buffer. Because Harvey et al. (2018) warn that commodities do not share equities' uniform leverage effect, any net Sharpe gain over 1/N buy-and-hold is expected to come primarily from inverse-volatility cross-asset balancing (de-weighting `USO` and `SLV` during their crashes) combined with rapid hourly de-risking into bills during extreme commodity volatility regimes, rather than a large pure timing alpha. Mean annual return will be lower than buy-and-hold whenever average exposure is below 1.

**Refuted if:** the net Sharpe ratio after costs is at or below 1/N buy-and-hold's over the full 2006–2026 sample, or after Harvey et al.'s sample end (`2017-12-31`), or if maximum drawdown is not materially reduced relative to 1/N buy-and-hold. The harness's deflated Sharpe ratio and checks decide the verdict label.
