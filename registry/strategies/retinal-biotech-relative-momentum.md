# Retinal biotech relative momentum, inverse-volatility weighted

Added alongside the registration of `KOD`, `REGN`, `EYPT`, `OCUL`, and `XBI` (#3795). This thesis was written before running the backtest.

## In brief

- **Claim:** Retinal biopharmaceutical stocks that outperform both zero and the broader biotech ETF (`XBI`) over the prior six months continue to outperform on a risk-adjusted basis over the next month, while inverse-volatility sizing dampens clinical-trial gap risk.
- **Rule:** Each month, rank `KOD`, `REGN`, `EYPT`, and `OCUL` on their trailing 126-day return relative to `XBI`; hold up to the top two whose 126-day absolute return and relative return vs. `XBI` are both strictly positive, weighted inversely by 63-day volatility and capped at 50% each, with idle cash in three-month Treasury bills.
- **Result:** Sharpe +0.22 against benchmark +0.61 from 2006 to 2026, with a maximum drawdown of −87.2% against −77.0%; rejected.

## The claim

In clinical- and commercial-stage ophthalmology biotech, multi-month relative strength against the broader biotech index (`XBI`) captures persistent clinical de-risking, pipeline repricing, and specialist institutional accumulation while filtering out macro interest-rate beta. Combining a dual absolute-and-relative momentum gate with inverse-volatility sizing should reduce catastrophic Phase 3 drawdown exposure relative to an equal-weight buy-and-hold of the four retinal biotech stocks.

## The mechanism

- **Clinical & regulatory repricing drift:** Event studies of pharmaceutical clinical readouts (Hwang, 2013; Rothenstein et al., 2011) show asymmetric reactions to trial outcomes and pre-/post-catalyst drift as institutional capital reprices approval probability and commercial share.
- **Sector-beta filtering (`XBI`):** Small- and mid-cap biotech equities carry heavy macro duration beta. Ranking `price / XBI` isolates stock-specific retinal pipeline leadership (`KOD` Zenkuda/KSI-101, `REGN` Eylea HD, `EYPT` Duravyu, `OCUL` Axpaxli) from broad biotech risk-on/risk-off waves.
- **Inverse-volatility risk control:** Commercial incumbents (`REGN`) have much lower realized volatility than single-platform clinical names (`KOD`, `EYPT`, `OCUL`). Inverse 63-day volatility weighting caps binary trial concentration while the 50% per-name cap shifts idle capital to Treasury bills during biotech bear markets.

Counter-arguments:

- **Gap risk:** Binary Phase 3 failures (such as `KOD`'s DAZZLE readout in February 2022) occur overnight; monthly rebalancing cannot exit ahead of an unannounced failure.
- **Small universe (4 stocks) and survivor/selection bias:** The four retinal stocks were chosen in 2026 around `KOD`'s peer group, so the cross-section is narrow and does not include delisted retinal biotech peers.

## The sources

- Hwang, T. J. (2013). Stock market returns and clinical trial results of investigational compounds: An event study analysis of large biopharmaceutical companies. *PLoS ONE* 8(8), e71966.
- Wong, C. H., Siah, K. W., and Lo, A. W. (2019). Estimation of clinical trial success rates and related parameters. *Biostatistics* 20(2), 273–286.

## The exact rule

- Tickers: `KOD`, `REGN`, `EYPT`, `OCUL` (traded). `XBI` is read only (`reads`).
- Horizon: `monthly`.
- Score: `return(ratio(price, ticker(XBI)), lookback)` with `lookback: 126`.
- Gate: `return(price, lookback) > $zero and return(ratio(price, ticker(XBI)), lookback) > $zero` with `zero: 0.0`.
- Sizing: `inverse_volatility` over `vol_window: 63`, `side: long`, `top: 2`, `cap: 0.50`.
- Benchmark: 1/N buy-and-hold of `[KOD, REGN, EYPT, OCUL]`.

## The result expected, and what refutes it

Expected: materially lower maximum drawdown and higher Sharpe ratio than 1/N buy-and-hold of the four stocks, because the dual gate sits in Treasury bills during prolonged biotech drawdowns (2021–2023) and inverse-volatility sizing limits exposure to pre-revenue volatility spikes.

Refuted if net Sharpe ratio does not beat 1/N buy-and-hold or if binary overnight gaps overwhelm the volatility-managed trend filter.

## The result

The test: `uv run python scripts/backtest.py retinal-biotech-relative-momentum --verbose`, on Yahoo Finance daily bars for `KOD`, `REGN`, `EYPT`, `OCUL`, and `XBI`, from 2006-09-05 to 2026-12-18 (5,105 periods), rebalanced monthly. Idle cash earned FRED's three-month Treasury bill rate (`DTB3`). It was run once (1 trial), with the rule above.

**Verdict label: rejected.** Look-ahead oracle passed, position check passed (53.47% mean gross exposure), and trading speed passed (costs took 22% of gross Sharpe). It failed deflated Sharpe ratio (0.842 vs. 0.95 over 1 trial), StepM (does not reject zero alpha at 10% FWER), excess after costs and tax (monthly Sharpe gap −0.0889, one-sided $p = 0.9557$ over 244 months), maximum drawdown (87.2% vs. 50% cap), and pool candidate (`null p = 0.986`, in-market PSR 0.851 vs. 0.95).

| Metric | Strategy, net | Benchmark (reset monthly) | 1/N buy and hold |
| --- | --- | --- | --- |
| Total | +84.8% | +5,226.8% | +3,139.7% |
| A year | +3.1% | +21.6% | +15.6% |
| Volatility | 42.7% | 53.0% | — |
| Sharpe ratio | +0.22 | +0.61 | +0.50 |
| Sortino ratio | +0.39 | +0.95 | — |
| Max drawdown | −87.2% | −77.0% | −78.8% |

- **Costs & exposure:** Costs 65.9% of capital; turnover 1.6% a rebalance; mean gross exposure 53.5%; time in market 79.6%; capital efficiency +18.1%; deflated Sharpe ratio 0.84 (1 trial); beta to benchmark 0.51; beta to market 0.48; lower tail exponent 2.32 ± 0.15.
- **After the source (Hwang, 2013, split at 2013-12-31):** Over 3,261 post-2013 periods, net Sharpe was +0.28 against the benchmark's +0.58 (mean excess −0.064% a period). Before 2013-12-31 (1,844 periods), net Sharpe was +0.22 against +0.74.

**What the result means.** Plain monthly price momentum relative to `XBI` does not tame binary clinical-stage biotech risk—the thesis is refuted. Rotating into clinical names after multi-month run-ups leaves the book exposed to overnight Phase 3 reversals (reflected in the −87.2% drawdown and heavy lower tail exponent of 2.32 ± 0.15) while missing early commercial compounding in `REGN`. Capturing the empirical edges documented in the biotech literature requires event-aware conditioning (exiting ahead of binary readouts, post-SEO anchor reversion, opportunistic Form 4/13D flows, or options IV-spread signals), tracked in #3796, #3797, #3798, and #3799.
