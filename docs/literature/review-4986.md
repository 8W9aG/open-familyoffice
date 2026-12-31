# Option Returns: A Tale of the Expiration Rollover Day

## Citation

Pedro A. Garcia-Ares and Dmitriy Muravyev. Working paper, 20 June 2025. [Option Returns: A Tale of the Expiration Rollover Day](https://www.fma.org/assets/docs/Derivatives2025/GarciaAres.pdf).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the PDF introduction, order flow analysis, quote rules and S&P 500 subgroup discussion. It did not obtain proprietary orders on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Concentrated selling around standard expiration can account for much of the apparent predictability of individual stock option returns.

**Method.** The authors study delta-hedged, nonexpiring contracts around expiration Friday and the next Monday. They compare 18 anomaly portfolios and customer imbalances.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| May 2005 through December 2021 | Typical imbalance around +1%, falling to −12% on the following Monday |
| All stocks, expiration window versus earlier monthly interval | −0.430% versus +0.188% |
| S&P 500 members, average long minus short anomaly return | −0.10% over the month, t of −1.78. Rollover alone −0.14%, t of −11.20 |
| Significant member anomalies | 16 of 18 during rollover versus four monthly |

## Where the claims go beyond the evidence

**Execution.** Member stock options differ from index contracts. End-of-day midpoint marks do not establish a Friday morning fill. A full sample ending in 2021 does not establish persistence in a late subsample.

## Use in this repo

**Connection.** The proposal in #4986 transfers the dates to index options. Customer composition, market depth and settlement can change the effect.

**Test.** Use time stamped index quotes and actual roll rules. Compare Thursday close, Friday open and published benchmark timing at bid and ask. Hold out years after 2021 and charge hedge costs.
