# IMFNow: The IMF Nowcasting Framework in R

## Citation

Hany Abdel-Latif, Samuele Centorrino and Max-Sebastian Dovi. International Monetary Fund Working Paper 26/240, October 2026. [R package](https://github.com/HanomicsIMF/IMFNow). [IMFNow: The IMF Nowcasting Framework in R](https://www.elibrary.imf.org/downloadpdf/view/journals/001/2026/240/001.2026.issue-240-en.pdf#page=2).

## Status

**planned**. #5060 compares interval methods on dated releases.

## Read

An AI assistant read the paper’s model descriptions, validation appendix and table 7 alongside the public repository overview. It did not run the R package on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** A common workflow can quantify model and forecast uncertainty when quarterly GDP history is short.

**Method.** The last row holds missing GDP and available predictors. The pipeline imputes predictors before scaling. The factor model uses Kalman smoothing. Circular blocks wrap at the sample boundary. A target-dependent Patton estimator sets length with a floor of four.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Nine defaults | Elastic net, partial least squares, random forest, XGBoost, Bayesian additive trees, Cubist, neural autoregression, ARIMAX and dynamic factors |
| Seven additions | Three support vector variants, nearest neighbors, decision tree, bagged trees and a multilayer perceptron |
| Tunisia / Uganda block lengths | 4 / 13. Each assessment uses up to four observations |
| Table 7 ensemble coverage at 80% nominal | 100% / 88%. Median widths 5.5 / 7.6 percentage points |
| 90% nominal | Both 100%. Median widths 50.8 / 12.1 points |
| 99% nominal | Infinite widths in both countries |

## Where the claims go beyond the evidence

**Vintage leakage.** The authors distinguish observation availability from revisions and release calendars. Circular validation can put later observations in training. Full coverage with infinite width says little about usefulness.

## Use in this repo

**Connection.** Preserve first releases in `registry/datasets/fred.yaml`. A confidence set can show which loss differences remain uncertain. It cannot replace the trading verdict in `docs/soundness.md`.

**Test.** Use rolling origins and expanding calibration scores. Compare with historical residual quantiles using `interval_score` in `open_familyoffice/evaluation/stats/scoring.py`. Report infinite widths explicitly. Treat SHAP attribution as a description of dependence.
