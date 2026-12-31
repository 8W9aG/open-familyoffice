# News Sentiment and Commodity Futures Investing

## Citation

Yeguang Chi and Lina El-Jahel, University of Auckland, and Thanh Vu, Auckland University of Technology. Journal of Futures Markets 45(10), 1740–1756, October 2025. The authors report no specific funding. [News Sentiment and Commodity Futures Investing](https://openrepository.aut.ac.nz/server/api/core/bitstreams/90d2efd6-4b85-4c20-bdfe-4eca92cc321c/content).

## Status

**planned**. #5063 would compare a dated public news proxy with standard futures factors.

## Read

An AI assistant read the article’s abstract, data, portfolio construction, transaction cost and factor results on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Weekly news tone helps distinguish the next week’s futures winners and losers.

**Method.** Refinitiv MarketPsych aggregates news by commodity. Each week the authors buy the six highest scores and sell the six lowest. Costs depend on ticks and contract size.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| January 1998 to December 2021 | 24 commodities, one week holding period |
| Annualized spread after costs | 8.280%, t statistic 2.173 |
| Comparable basis and momentum sorts | 10.387% and 10.561% |
| Spanning tests | Annual abnormal return above 7% |

## Where the claims go beyond the evidence

**Data dependency.** The commercial feed determines the news universe and timestamps. Testing several factors complicates interpretation of a single t statistic. A free classifier changes the measure.

## Use in this repo

**Connection.** `registry/datasets/norgate-futures.yaml` supplies futures data. It cannot recreate the news archive.

**Test.** Match archived GDELT articles to contracts with fixed aliases and publication cutoffs. Deduplicate syndication and use the next tradable quote. Compare against basis and momentum after rolls and costs on new dates.
