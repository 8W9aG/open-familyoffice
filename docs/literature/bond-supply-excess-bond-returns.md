# Bond Supply and Excess Bond Returns

## Citation

Robin Greenwood (Harvard Business School and NBER) and Dimitri Vayanos (London School of Economics, CEPR, and NBER). "Bond Supply and Excess Bond Returns." *The Review of Financial Studies*, Vol. 27, No. 3, pp. 663-713, March 2014 (earlier NBER Working Paper No. 13842, 2008). DOI: <https://doi.org/10.1093/rfs/hht133>. No public replication code accompanies the published summary.

## Status

**used** — Shows how shifts in U.S. Treasury maturity supply move term spreads and expected excess returns on intermediate and long bonds. Motivates `docs/tickers/VGIT.md` and risk-managed Treasury strategies.

## Read

Read on 2026-12-29 from published bibliographic records, the NBER working-paper abstract, and academic summaries of the *Review of Financial Studies* article. We did not read the full PDF tables verbatim.

## Summary

- **Claim:** Increases in the maturity-weighted supply of U.S. Treasury debt raise term spreads and predict higher future excess returns on longer-term bonds, especially after arbitrageur losses.
- **Method:** A preferred-habitat equilibrium model with clientele investors and risk-averse arbitrageurs, tested on monthly U.S. Treasury debt and yield-curve data from 1952 to 2007 (and 1971 to 2007 for Gürkaynak-Sack-Wright zero-coupon curves) with Newey-West standard errors.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Maturity-weighted debt-to-GDP (`MWD/GDP`) on long yields (1952-2007) | Positive effect increasing monotonically with maturity. A one-SD rise lifts long yields by roughly 40 bps |
| `MWD/GDP` forecasting 1-year excess bond returns | Positively predicts excess returns even after controlling for the term spread and the Cochrane-Piazzesi factor |
| Interaction with arbitrageur capital | Supply and term-spread predictability strengthen after periods of bond-market losses |
| Policy implication | Quantitative easing, Operation Twist, and Treasury issuance mix alter duration risk premiums |

## Where the claims go beyond the evidence

- **Pre-QE empirical window.** The main 1952 to 2007 sample ends before large-scale Federal Reserve asset purchases and post-2020 fiscal deficits.
- **Overlapping return horizons.** One-year overlapping monthly return regressions have strong serial correlation, requiring long Newey-West lags (36 months) and still carrying finite-sample uncertainty.
- **Slow-moving macro predictor.** Treasury maturity supply shifts gradually, leaving high short-term return noise for tactical ETF strategies.

## Use in this repo

- **Frames `VGIT`'s post-2020 drawdown and yield repricing.** Heavy Treasury issuance and quantitative tightening pushed duration supply onto private investors, explaining `VGIT`'s unrecovered 16.05% loss since 2020 (`docs/tickers/VGIT.md`).
- **Pairs with Treasury demand and macro-factor literature.** Complements [The Aggregate Demand for Treasury Debt](aggregate-demand-treasury-debt.md) and [Macro Factors in Bond Risk Premia](macro-factors-bond-risk-premia.md).
- **Motivates volatility-managed and equity-paired sleeves.** Because duration risk premiums vary with market stress and arbitrageur capacity, we test `VGIT` both standalone and as a safe-harbor partner in `vgit-*` strategies.
