# The Term Structure as a Predictor of Real Economic Activity

## Citation

Arturo Estrella and Gikas A. Hardouvelis. Journal of Finance 46(2), 555–576, June 1991. [The Term Structure as a Predictor of Real Economic Activity](https://hardouvelis.gr/wp-content/uploads/2017/12/JF_June_1991_462_555-76_HQ-1.pdf#page=1).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the PDF introduction, series definitions, regressions and sensitivity discussion on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** A steeper Treasury curve predicts faster subsequent real activity.

**Method.** The authors regress annualized cumulative and marginal real GNP growth on quarterly average ten-year Treasury yields minus three-month bill rates. They add monetary policy and leading indicators.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Quarterly US sample | 1955 through 1988 |
| Table I, four-quarter cumulative growth | 1.70% intercept and 1.30 slope in percentage point units |
| Curve spread of 100 basis points | Predicted annual growth 3.0% |

## Where the claims go beyond the evidence

**Revisions.** The study uses revised output. A negative slope can still imply positive growth because the intercept is positive. Overlapping outcomes reduce independent information.

## Use in this repo

**Connection.** `registry/strategies/kalshi-gdp-yield-curve.md` needs threshold probabilities for a specific GDP release. The paper estimates GNP growth. The related recession question in #1802 uses another endpoint.

**Test.** Average `T10Y3M` from `registry/datasets/fred.yaml` over completed quarters. Fit only on released outcomes. Compare two through four quarter errors with an expanding historical mean before scoring contract probabilities.
