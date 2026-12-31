# Cross-Asset Signals and Time Series Momentum

## Citation

Aleksi Pitkäjärvi, Matti Suominen and Lauri Vaittinen, Journal of Financial Economics, April 2020. [Cross-Asset Signals and Time Series Momentum](https://www.sciencedirect.com/science/article/pii/S0304405X19302156).

## Status

**Used.** Two strategies cite the cross-market signs.

## Read

On 2026-12-31, AI read the publisher abstract and introduction through the US figures. I also checked the [working paper](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2891434), section on Datastream returns. Its series end in December 2016.

## Summary

**Claim.** Strong bond returns predict higher equity returns. Strong equity returns predict lower bond returns.

**Method.** Compare own-market momentum with signals from the other market across 20 countries. The international portfolios use excess returns over short rates and US dollar portfolios use one-month bills. The US illustration classifies bonds by the sign of the past year’s yield change.

| Setting | Finding |
| --- | --- |
| International diversified comparison | 45% higher Sharpe ratio than own-market momentum |
| US stock excess returns in Figure 2 | Sharpe ratio in falling-yield periods exceeds three times that in rising-yield periods |

## Where the claims go beyond the evidence

**Limits.** The US regime comparison differs from the international strategy comparison. A falling yield omits income and duration. Do not infer the final sample date from publication.

## Use in this repo

**Application.** `registry/strategies/spy-cross-asset-both-up.yaml` combines a 252-bar stock gain with falling DGS10. `tlt-cross-asset-momentum` instead asks whether TLT beat SPY. Opposite signs agree with the model but the relative return rule can trigger when both fall.
