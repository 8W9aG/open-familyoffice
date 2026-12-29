# Macro Factors in Bond Risk Premia

## Citation

Sydney C. Ludvigson (New York University and NBER) and Serena Ng (Columbia University). "Macro Factors in Bond Risk Premia." *The Review of Financial Studies*, Vol. 22, No. 12, pp. 5027-5067, December 2009. DOI: <https://doi.org/10.1093/rfs/hhp081>. Working paper: NBER Working Paper No. 11703 (<https://www.nber.org/papers/w11703>).

## Status

**used** — Shows that macroeconomic factors forecast U.S. Treasury excess returns beyond yield-curve spreads. Motivates macro-gated strategies on `GOVT` (`docs/tickers/GOVT.md`).

## Read

Read on 2026-12-28 from published bibliographic records, the NBER working-paper abstract, and academic summaries of the *Review of Financial Studies* article. We did not read the full PDF tables verbatim.

## Summary

- **Claim:** Macroeconomic factors extracted from a large U.S. panel predict one-year Treasury excess returns beyond forward-rate spreads and reveal countercyclical bond risk premia.
- **Method:** Dynamic factor analysis on 132 monthly U.S. macroeconomic series from 1964 to 2003, paired with Fama-Bliss two- to five-year Treasury excess returns. The authors regress annual excess bond returns on estimated macro factors alone and jointly with the Cochrane-Piazzesi forward-rate factor.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Macro factors alone (1-year excess bond returns) | Explain 21% to 26% of return variance across two- to five-year Treasuries |
| Macro factors plus forward-rate factor | Adjusted R-squared reaches up to 44% to 45% in historical regressions |
| Primary economic drivers | A real-activity factor (output and employment) and an inflation factor drive the forecast power |
| Cyclicality of risk premia | Including macro factors uncovers strong countercyclical bond premia that peak in recessions |

## Where the claims go beyond the evidence

- **Full-sample factor extraction.** Principal-component macro factors estimated over the full sample use future covariance structure unless re-estimated recursively.
- **Data revisions and publication lags.** Monthly macroeconomic releases undergo substantial revisions that real-time investors do not observe at month end.
- **Pre-2004 disinflation sample.** The 1964 to 2003 sample excludes the zero-lower-bound decade and the 2022 inflation shock.
- **Gross bond returns.** Zero-coupon regressions omit ETF expense ratios, bid-ask spreads, and rebalancing turnover.

## Use in this repo

- **Explains why yield-curve signals alone are incomplete.** `GOVT` holds 1- to 30-year U.S. Treasuries (`docs/tickers/GOVT.md`), whose returns depend on both term spreads and real-economy regimes.
- **Complements pure yield-curve literature.** Pairs with [Bond Risk Premia](bond-risk-premia.md) and [The Information in Long-Maturity Forward Rates](fama-bliss-forward-rates.md) to justify testing macro regime gates alongside yield-curve rules.
- **Guides `govt-*` strategy design.** Motivates testing FRED macro gates (such as `T10Y2Y` curve slope, `VIXCLS` stress, and credit spreads) on `GOVT` with strict point-in-time lags.
