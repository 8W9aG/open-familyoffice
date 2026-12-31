# ConformalQuant: Formally Verified Quantitative Finance

## Citation

Valery Manokhin, ConformalQuant, 2026. [Portal](https://conformalquant.com/) and vendor technical catalogue. [ConformalQuant: Formally Verified Quantitative Finance](https://github.com/valeman/conformalquant/blob/main/llms.txt).

## Status

**planned**. #5060 tests forecast calibration against historical error quantiles.

## Read

An AI assistant read the vendor’s public GitHub catalogue. It did not inspect the full executive brief, private engines or proof traces on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** The vendor claims formal guarantees for parts of its investment software and better empirical volatility forecasts.

**Method.** The catalogue separates Lean proofs from benchmark results. RobLev-Fin combines volatility at five scales, price ranges, a 1,500-bar conformal pool and nearest neighbors.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Vendor’s French 100 portfolio comparison, 2004–26 | 4,656 days. Net Sharpe at 10 basis points of 0.734 versus 0.688 for quadratic inverse shrinkage |
| 21 ETFs and SHY, 2007–26 at five basis points | Rotfeld net Sharpe 0.777 versus 0.771. Drawdown 18.31% versus 18.70% |
| ConformalHAR-X on 1,318 VIX test days, 2020–25 | Daily mean squared error 4.4684 versus 5.40 |
| RobLev-Fin v2, 160 assets over 2008–26 | 735,050 test observations. Vendor reports no quantile crossings |

## Where the claims go beyond the evidence

**Evidence boundary.** Proofs of position limits or allocation arithmetic cannot establish future Sharpe ratios. The French portfolio result differs from 0.835 in #4647. Check model and release identity before comparing. The catalogue lacks sufficient formulas and split records for replication.

## Use in this repo

**Connection.** Use `open_familyoffice/evaluation/stats/scoring.py` to assess interval width and coverage. Treat proprietary performance claims separately from reproducible calibration.

**Test.** Compare historical residual quantiles with rolling volatility normalization on `registry/datasets/cboe-indices.yaml`. Freeze training windows, score untouched dates and report all trials. Reserve Venn–Abers for binary forecasts with independent labels.
