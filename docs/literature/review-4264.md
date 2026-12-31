# Empirical Exchange Rate Models of the Seventies — Do They Fit Out of Sample?

## Citation

Richard Meese and Kenneth Rogoff, Journal of International Economics 14, 1983, 3–24. [Empirical Exchange Rate Models of the Seventies — Do They Fit Out of Sample?](https://www.ssc.wisc.edu/~bhansen/390/MeeseRogoff.pdf#page=1).

## Status

**Not applicable.** The exercise supplies no positive dollar trading rule.

## Read

On 2026-12-31, AI read the PDF introduction, data, rolling design and forecast comparisons. I did not reproduce the vintage data.

## Summary

**Claim.** An unchanged exchange rate is hard to beat even when a model knows future fundamentals.

**Method.** Re-estimate monetary and asset models monthly. Compare forecast errors with a random walk, forward rates and time series alternatives. Inputs include M1-B, M2 and the reserve-adjusted base. The sterling comparison substitutes M3 for unavailable UK M2.

| Setting | Finding |
| --- | --- |
| March 1973 to June 1981 | First estimation ends in November 1976 |
| 1, 3, 6 and 12 months | Structural models fail to establish consistent superiority |

## Where the claims go beyond the evidence

**Limits.** Realised future inputs favour the models. A small floating-rate sample cannot establish that every currency signal fails.

## Use in this repo

**Application.** For `registry/strategies/fx-dollar-money-growth.yaml`, a quarter matches the three-month horizon. Compare spot error with unchanged spot and net investment return with bills separately. Require release dates on both sides of each pair.
