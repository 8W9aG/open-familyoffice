# Buying Beauty — On Prices and Returns in the Art Market

## Citation

Luc Renneboog and Christophe Spaenjers, Management Science 59, 2013. [Buying Beauty — On Prices and Returns in the Art Market](https://pure.uvt.nl/ws/portalfiles/portal/77259442/Renneboog-BuyingBeautyPrices-2013.pdf#page=1). [DOI](https://doi.org/10.1287/mnsc.1120.1580).

## Status

**Not applicable.** The filing series lacks a market-wide panel of comparable auctions.

## Read

On 2026-12-31, AI read the Tilburg copy’s sample, hedonic model, asset comparison and fee discussion. I did not see the individual auction records.

## Summary

**Claim.** Art prices rose about as fast as corporate bonds with materially higher risk.

**Method.** Estimate year effects from more than a million auction transactions. Control for artist, medium, dimensions, subject and sale characteristics. Compare repeat sales and price quantiles.

| Setting | Finding |
| --- | --- |
| Real USD annual returns, 1957–2007 | Art 3.97%, corporate bonds 3.97%, S&P 500 6.63% |
| Annual volatility | Art 19.05% and corporate bonds 9.74% |
| Historical auction charges | Roughly 10% on each side for much of the period |

## Where the claims go beyond the evidence

**Limits.** The index omits trading and storage costs. At 10% on each side, a ten-year holding growing 3.97% annually nets about 1.90% before insurance. That illustration assumes constant fees. High price quantiles need not identify the same paintings over time.

## Use in this repo

**Application.** `masterworks-edgar` can provide acquisition costs and filing dates. Check dimensions and medium against the dated SEC exhibits. Avoid fitting artist effects to 36 exits in `docs/analyses/masterworks.md`. The 556 offerings also reflect platform selection. Compare #4509 before extrapolating price brackets.
