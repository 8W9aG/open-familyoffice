# Institutional Investment and the Turn-of-the-Month Effect: Evidence from REITs

## Citation

Jonathan A. Wiley and Leonard V. Zumpano. Journal of Real Estate Finance and Economics 39(2), 180–201, 2009. [Institutional Investment and the Turn-of-the-Month Effect: Evidence from REITs](https://link.springer.com/article/10.1007/s11146-008-9106-6).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the Springer abstract and accessible footnotes only. The tables require a subscription on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Institutional ownership explains part of the change in monthly seasonality but leaves the strongest day unexplained.

**Method.** The authors examine REIT returns and ownership around the 1993 change in restrictions on institutional investors. They also check delisted firms.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| 1980–2004 | The effect changed significantly after the 1993 legislation |
| Day with strongest effect | No evidence of an institutional ownership impact |
| Delisting check, footnote 14 | No significant difference in the ownership relationship for delisted firms |

## Where the claims go beyond the evidence

**Unavailable estimates.** The preview omits exact event days, the strongest day’s identity, 1994–2004 effect size and cost treatment. The legislation coincided with other changes to listed property markets.

## Use in this repo

**Connection.** `registry/strategies/vnq-turn-of-month.md` applies a calendar window to a fund. The abstract alone cannot justify its day choices or show persistence after the sample.

**Test.** Use adjusted VNQ prices from `registry/datasets/yahoo-finance.yaml`. Fix the existing window before evaluation. Compare with nearby days and buy and hold after spreads. Do not optimize dates on the same returns.
