# Bond Risk Premia

**Citation.** John H. Cochrane and Monika Piazzesi (both then at the University of Chicago Graduate School of Business and NBER). "Bond risk premia". *American Economic Review* 95(1), 2005, pp. 138–160. [doi.org/10.1257/0002828053828581](https://doi.org/10.1257/0002828053828581). The journal details come from Crossref, and the published text is on [Cochrane's site](https://www.johnhcochrane.com/s/cochrane_piazzesi_bonds_aer.pdf). An earlier version is NBER working paper w9178 (2002). The bond prices are the Fama–Bliss zero-coupon data from CRSP. An online appendix holds the unrestricted regressions. No code is shared.

**Status.** **Planned.** #659 would test the factor out of sample, from 2004, on FRED's Treasury yields, and run a trade on a Treasury ETF. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the published text on Cochrane's site, 23 pages. I extracted its text and read the introduction, Sections I to IV and the start of Section V. I read Tables 1, 3 and 6 in the source's own figures. I didn't read the online appendix or the rest of Section V closely, and I didn't see the figures.

## Summary

**Claim.** One tent-shaped combination of five forward rates forecasts the one-year excess return on Treasury bonds. It does so for every maturity from 2 to 5 years, with an R² up to 0.44. Longer bonds load more on the same factor. The factor is countercyclical, forecasts stock returns too, and isn't the level, slope or curvature of the yield curve.

**Method.**

- **Data.** Fama–Bliss prices of 1- to 5-year zero-coupon Treasury bonds, monthly, 1964 to 2003.
- **The regression.** Each bond's excess return over the next 12 months is regressed on the 1-year yield and the forward rates for years 2 to 5. The excess is over the 1-year yield. Returns overlap, because a 12-month return starts each month.
- **The single factor.** The average excess return across maturities is regressed on the five rates. That gives the factor $\gamma^\top f_t$. Each bond's return is then regressed on the factor, which gives its loading $b_n$.
- **Statistics.** The standard errors come from four methods:
  - Hansen–Hodrick with 12 lags, and a simplified form of it.
  - Newey–West with 18 lags.
  - non-overlapping annual data.

  Small-sample intervals come from simulations of a 12-lag VAR of yields.
- **Checks.** Regressions on forward rates lagged 1 or 2 months test for measurement error. A history of the forecast covers the large rate moves of 1964 to 2003.

**Findings, as the source reports them.** Monthly observations of annual returns, 1964 to 2003.

| Setting | Number | Value |
| --- | --- | --- |
| The factor, on the mean excess return (Table 1A) | R² | 0.35 |
| The same, 12-lag VAR (small sample) | 95% interval for R² | 0.22 to 0.56 |
| No predictability, the expectations hypothesis | 95% interval for R² | 0.00 to 0.17 |
| The coefficients, $\gamma_1$ to $\gamma_5$ | estimates | −2.14, 0.81, 3.00, 0.80, −2.08 |
| Joint test, Hansen–Hodrick, 12 lags | χ²(5), 1% critical value 15.1 | 811.3 |
| Joint test, Newey–West, 18 lags | χ²(5) | 105.5 |
| Joint test, non-overlapping data | χ²(5) | 22.6 |
| Bonds of 2 to 5 years (Table 1B) | loadings $b_n$ | 0.47, 0.87, 1.24, 1.43 |
| Bonds of 2 to 5 years | R² | 0.31 to 0.37 |
| Fama–Bliss forward spread, for comparison | R² | about 0.18 |
| With lagged forward rates, to reduce measurement error | R² | up to 0.44 |

## Where the claims go beyond the evidence

**The R² comes from overlapping returns.** Each month starts a new 12-month return, so 11 of every 12 months are shared with the next. The joint test falls from 811 to 105 when the error method changes, and to 22.6 with no overlap. The authors call 811 "suspiciously large" themselves. The non-overlapping test still rejects at 1%, but it has only about 40 annual observations.

**No out-of-sample test is shown.** The coefficients are fitted on all of 1964 to 2003. The authors say the forecast from real-time regressions, "from 1964 to t", is "quite similar", but they don't show it. Five coefficients with alternating signs can fit a sample closely. The tent shape is clear in the full sample, but that is not evidence that the same coefficients would have forecast after 2003.

**One country, one sample, and special data.** The data are US Treasuries in a period of high inflation and then falling rates. The Fama–Bliss prices are zero-coupon prices that CRSP builds from coupon bonds. The authors test measurement error with lags, but not other ways to build the curve.

**The single-factor model is rejected.** The GMM tests reject the restriction that one factor explains all the coefficients, at lag 0 and under every error method (Table 6). The authors report this openly, and the restriction loses little R².

**Credit.** The authors report four error methods side by side, with small-sample intervals and the interval for no predictability. They report the rejection of their own single-factor model. They show the forecast in the major episodes, not only in the regression.

## Use in this repo

**The factor and its forecast (point 1).** The paper's evidence is a forecast of a year's return, not a trade. A strategy here would hold bonds when the factor forecasts a high excess return, and cash otherwise. The rule is simple:

- **Signal:** $\gamma^\top f_t$ from the 1-year yield and the 2- to 5-year forwards, at the month's end.
- **Position:** long a 3- to 7-year Treasury ETF when the forecast is above zero, and in cash otherwise.
- **Rebalance:** monthly, with a 12-month forecast horizon.

**FRED's yields and the point in time (point 2).** The registry has `DGS10` from FRED, and FRED also publishes `DGS1`, `DGS2`, `DGS3` and `DGS5`. Those are constant-maturity par yields, not zero-coupon prices. So the forward rates from them differ from the paper's, and the 4-year yield must be interpolated. That changes the factor, so the paper's coefficients are only an approximation on FRED's data. I expect FRED's daily Treasury yields to be rarely revised, so the point-in-time store (#295) may need only the release date. #659 checks this in ALFRED.

**The overlap, and a test without it (point 3, #192).** The repo's regressions use a Newey–West error (`open_familyoffice/evaluation/betas.py`) with at most 5 lags. That is too few for overlapping 12-month returns, which need at least 12, and the paper uses 18. Issue #659 tests the factor from 2004, after the paper's sample. It reports the out-of-sample R² on non-overlapping annual returns, and on monthly returns with at least 12 lags. Out of sample, the test asks whether fixed coefficients still forecast. It also asks whether coefficients fitted only on past data do. These count as two trials (#7).

**Bond ETFs and their costs (point 4).** The registry has TLT, a 20-year-plus Treasury ETF. The paper's bonds are 2 to 5 years, closer to a 3–7-year Treasury ETF. `corporate-bond-transaction-costs.md` notes that bond ETFs trade on exchanges at spreads of a few basis points. Its costs for individual bonds don't apply. A monthly switch between an ETF and cash costs little at that spread. The bigger cost is the forecast's own error: an R² of 0.35 in sample still leaves most of a year's return unforecast.

**A diversifier for the pool.** The paper finds that the factor is high in recessions, and that it forecasts stock returns too (Table 3). So a bond strategy on it may not diversify a stock pool as much as a constant bond holding. The pool score's crash tests (`crash.py`) would show it.
