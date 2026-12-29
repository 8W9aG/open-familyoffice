# Yield Spreads and Interest Rate Movements: A Bird's Eye View

## Citation

John Y. Campbell (Princeton University and NBER) and Robert J. Shiller (Yale University and NBER). "Yield Spreads and Interest Rate Movements: A Bird's Eye View." *The Review of Economic Studies*, Vol. 58, No. 3, pp. 495-514, May 1991 (NBER Working Paper No. 3153, November 1989). DOI: <https://doi.org/10.2307/2298008>. No public replication code accompanies the original article.

## Status

**used** — Establishes the empirical failure of the expectations hypothesis across U.S. Treasury maturities from 1 month to 10 years. Motivates `docs/tickers/VGIT.md` and yield-curve-gated duration strategies.

## Read

Read on 2026-12-29 from published bibliographic records, the NBER working-paper abstract, and academic summaries of the *Review of Economic Studies* article. We did not read the full PDF tables verbatim.

## Summary

- **Claim:** Steep yield spreads forecast falling long-term Treasury yields over short horizons, contradicting the strict expectations hypothesis while forecasting rising short-term rates over long horizons.
- **Method:** Linear regressions and vector-autoregression tests on postwar U.S. Treasury zero-coupon yields (McCulloch term-structure data) from January 1952 through February 1987 across maturities from 1 month to 10 years.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Expectations-hypothesis benchmark slope | Theoretical regression slope equals +1.0 for both long-yield changes and future short-rate averages |
| Short-horizon long-yield change regressions (1952-1987) | Estimated slopes turn negative across most maturities, showing high spreads predict falling long yields |
| Long-horizon short-rate change regressions (1952-1987) | Estimated slopes stay positive, showing steep spreads roughly forecast higher future short rates |
| Economic interpretation | Results match time-varying term premiums correlated with expected short-rate paths, or overreaction in long yields |

## Where the claims go beyond the evidence

- **Single postwar U.S. sample.** The 1952 to 1987 sample stops before inflation targeting, the 2008 financial crisis, and the 2020 to 2022 rate shock.
- **Small-sample inference on persistent spreads.** Yield spreads exhibit high persistence, which can bias ordinary least-squares slopes and standard errors in finite samples.
- **No trading implementation.** The regressions study theoretical zero-coupon yield changes without ETF expenses, roll turnover, or taxes.

## Use in this repo

- **Directly informs `VGIT` duration timing.** Because steep curves historically precede falling intermediate yields and rising bond prices, positive `T10Y2Y` regimes favor holding `VGIT` over cash (`docs/tickers/VGIT.md`).
- **Extends short-end forward-rate evidence.** Bridges [The Information in Long-Maturity Forward Rates](fama-bliss-forward-rates.md) (1 to 5 years) to the full 3- to 10-year maturity window of `VGIT`.
- **Motivates curve-conditioned sleeves.** Supports testing `T10Y2Y` steep-curve filters and `VGIT` versus `TLT` maturity rotation in the `vgit-*` suite.
