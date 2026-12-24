# Do ETFs Increase Volatility?

**Citation.** Itzhak Ben-David (Ohio State University and NBER), Francesco Franzoni (USI Lugano and Swiss Finance Institute), and Rabih Moussawi (Villanova University). "Do ETFs Increase Volatility?" *The Journal of Finance*, Vol. 73, No. 6, December 2018, pp. 2471–2535. DOI: `https://doi.org/10.1111/jofi.12727`. The journal page links no public code archive.

**Status.** **used** — Explains why exchange-traded fund arbitrage propagates non-fundamental liquidity shocks into underlying stocks and creates negative short-horizon autocorrelation. It motivates `docs/tickers/SOXX.md`, `soxx-vix-trend-vol-target`, and `soxx-lag1-etf-reversion`.

**Read.** Read on 2026-12-24 through published journal abstract, working-paper summary, and citation records. The abstract, core empirical mechanism, and headline estimates come from indexed academic summaries. Full tables, robustness appendices, and intraday tick filters were not read verbatim.

## Summary

- **Claim.** Stocks with higher exchange-traded fund (ETF) ownership exhibit significantly higher intraday and daily volatility than otherwise similar stocks. ETF arbitrage transmits non-fundamental demand shocks from ETF markets into constituent equities.
- **Method.** The authors link CRSP and TAQ stock returns to Thomson Reuters and Compustat ETF ownership shares across U.S. equities. They use Russell 1000 and Russell 2000 index-reconstitution cutoffs as an exogenous instrument for ETF ownership changes. They measure daily and intraday volatility, price-autocorrelation departures from a random walk, and monthly return premia.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Daily stock volatility | +1 SD increase in ETF ownership (U.S. equities) | Approximately +16% higher daily volatility |
| Arbitrage channel | Low bid-ask spread and low short-lending fee stocks | Stronger volatility spillover where arbitrage costs are lower |
| Price dynamics | Intraday and daily constituent returns | Negative autocorrelation consistent with transient order-flow reversals |
| Expected return premium | Cross-section of high ETF ownership stocks | Up to 56 bps per month risk premium for non-fundamental volatility |

## Where the claims go beyond the evidence

- **Russell cutoff scope.** The sharpest causal identification comes from stocks near the Russell 1000/2000 boundary. Large-cap semiconductor constituents inside `SOXX` sit far above that size cutoff.
- **Sample era.** The main sample precedes the post-2020 surge in zero-commission retail trading, single-stock leveraged ETFs, and 0DTE index options.
- **Portfolio-level netting.** Negative lag-1 autocorrelation at the constituent or ETF level does not guarantee a tradable strategy after bid-ask spreads and tax drag.

## Use in this repo

- **Explains `SOXX`'s return signature.** In `docs/tickers/SOXX.md`, `SOXX` shows a statistically significant lag-1 daily autocorrelation of −0.057 (Bartlett SE 0.013) alongside strong volatility clustering (lag-1 absolute autocorrelation 0.233). That pattern matches the arbitrage-induced reversal and volatility-propagation channel documented here.
- **Tests short-horizon reversal and volatility scaling.** `soxx-lag1-etf-reversion` tests whether buying `SOXX` after short-term pullbacks in an uptrend earns net Sharpe after spreads and UK tax. `soxx-vix-trend-vol-target` tests whether volatility targeting cuts non-fundamental turbulence during high-VIX stress.
- **Broader ETF relevance.** The mechanism also bears on `SMH`, `QQQ`, and `SPY`, where leveraged-ETF rebalancing and market-maker arbitrage drive short-horizon noise.
