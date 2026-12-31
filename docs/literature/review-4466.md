# Time-Varying Risk Premiums and the Output Gap

## Citation

Ilan Cooper and Richard Priestley, Review of Financial Studies 22, July 2009, 2801–2833. [Time-Varying Risk Premiums and the Output Gap](https://academic.oup.com/rfs/article-abstract/22/7/2801/1599467). [DOI](https://doi.org/10.1093/rfs/hhn087).

## Status

**Used.** The strategy cites the gap as its economic rationale.

## Read

On 2026-12-31, AI read the publisher abstract and a [secondary account](https://www.cxoadvisory.com/economic-indicators/industrial-production-as-a-predictor-of-stock-returns/). The regression tables and vintage protocol were unavailable.

## Summary

**Claim.** Industrial activity relative to trend predicts risk premiums without using market prices in the predictor.

**Method.** The authors compare forecasts within and outside the estimation sample. The secondary account describes a residual from log industrial production against linear and quadratic time trends.

| Setting | Finding |
| --- | --- |
| Publisher abstract | Evidence for US stocks, international equities and US bonds |
| Secondary account only, 1948–2005 | Quarterly adjusted R² around 0.05, unverified |

## Where the claims go beyond the evidence

**Limits.** An R² supplies neither the regression slope nor the trading payoff. I could not establish whether every forecast re-estimates the trend or uses first releases. A full-sample fit leaks future production.

## Use in this repo

**Application.** `registry/strategies/index-futures-output-gap.yaml` uses a 24-month change and 120-month history. This differs from a quadratic residual. Compare expanding trend estimates with that proxy using original releases. See #4467 for a forecast-error alternative.
