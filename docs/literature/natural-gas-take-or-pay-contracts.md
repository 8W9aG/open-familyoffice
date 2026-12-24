# Efficient Adaptation in Long-Term Contracts: Take-or-Pay Provisions for Natural Gas

**Citation.** Scott E. Masten (University of Michigan) and Keith J. Crocker (University of Virginia). "Efficient adaptation in long-term contracts: Take-or-pay provisions for natural gas". *American Economic Review* 75(5), December 1985, pp. 1083–1093. [jstor.org/stable/1813356](https://www.jstor.org/stable/1813356).

**Status.** **Used.** Motivates the contracted cash-flow analysis of Cheniere Energy (`LNG`) in `docs/tickers/LNG.md`, plus `lng-credit-spread-regime` and `lng-midstream-duopoly-spread`.

**Read.** Read on 2026-12-24 from the published abstract and bibliographic summary. The publisher gates the full journal PDF, so contract-level regression tables were not inspected verbatim.

## Summary

**Claim.** Take-or-pay clauses in long-term natural gas contracts act as liquidated-damage mechanisms that align buyer breach incentives with true social costs and prevent post-investment hold-up.

**Method.**

- **Contract sample.** U.S. interstate natural gas supply contracts signed between producers and pipelines under relationship-specific capital investments.
- **Theoretical model.** Compares fixed-price requirements contracts against minimum-bill take-or-pay obligations when demand varies and outside resale alternatives are costly.
- **Empirical test.** Tests how take-or-pay percentages vary with the availability of alternative buyers, regional market density, and regulatory price ceilings.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Primary economic role | Prevent bilateral hold-up | Protects irreversible, site-specific gas capital |
| Optimal take-or-pay share | Rises when outside buyers are scarce | Higher obligation when resale options are thin |
| Demand-shock adaptation | Efficient breach penalty | Buyer cancels only when spot value falls below salvage cost |
| Pricing rigidity effect | Higher take-or-pay under regulated prices | Substitutes for flexible price adjustment |

## Where the claims go beyond the evidence

- **Counterparty credit stress:** Take-or-pay clauses shift volume risk to buyers, but severe sovereign or utility distress can still trigger force-majeure disputes or renegotiation.
- **Regulatory and export policy shifts:** The 1985 sample covers U.S. domestic pipelines rather than cross-border LNG liquefaction terminals subject to export permitting.
- **Merchant tail exposure:** Liquefaction operators still sell uncontracted capacity into volatile spot markets, creating a hybrid of contracted fees and merchant spreads.

## Use in this repo

- **LNG business-model baseline:** Explains why Cheniere Energy (`LNG`) funds multi-billion-dollar Gulf Coast trains on 20-year fixed-fee Sale and Purchase Agreements (SPAs) in `docs/tickers/LNG.md`.
- **Testable strategies:** Motivates testing whether `LNG` behaves like credit-sensitive contracted infrastructure (`lng-credit-spread-regime`) or midstream peers (`lng-midstream-duopoly-spread`) rather than a pure natural gas producer.
