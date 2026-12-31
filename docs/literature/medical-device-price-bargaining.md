# Price Discrimination and Bargaining: Empirical Evidence from Medical Devices

**Citation.** Matthew Grennan (Wharton School, University of Pennsylvania). "Price Discrimination and Bargaining: Empirical Evidence from Medical Devices". *American Economic Review* 103(1), February 2013, pp. 145–177. [doi.org/10.1257/aer.103.1.145](https://doi.org/10.1257/aer.103.1.145).

**Status.** **used**: motivates the hospital-pricing and margin-stability analysis in `docs/tickers/ABT.md` and the defensive healthcare allocation strategies using `ABT`.

**Read.** Read on 2026-12-31 from published AEA abstracts and bibliographic summaries of Grennan (2013). Full hospital-level transaction tables and econometric appendices were not inspected verbatim.

## Summary

**Claim.** In business-to-business medical device markets, negotiated price discrimination across hospitals interacts with bilateral bargaining power. Policies that push for uniform pricing, such as price transparency or group purchasing consolidation, can soften supplier competition and raise average device prices.

**Method.**

- **Transaction data.** The study uses a panel of hospital-manufacturer purchase prices and quantities for coronary stents across U.S. hospitals.
- **Structural bargaining model.** Grennan estimates hospital brand preferences alongside Nash bargaining weights between each hospital and each device maker.
- **Counterfactuals.** He simulates banning price discrimination (forcing uniform pricing) and shifting hospital bargaining power to measure price and surplus changes.

**Findings, as the source reports them.**

| Mechanism | Reported finding |
| --- | --- |
| Uniform pricing counterfactual | Softens manufacturer competition and raises average prices paid by hospitals |
| Price dispersion | Driven by both hospital-specific brand loyalty and heterogeneous bargaining ability |
| Supplier margin defense | Differentiated clinical franchises preserve pricing power even against large buyers |

## Where the claims go beyond the evidence

- **Single implant market.** Coronary stents have strong physician preference and high switching costs. Consumables or commodity diagnostics may give hospital buyers more leverage.
- **Static bargaining weights.** The model holds hospital-supplier bargaining parameters fixed across counterfactuals rather than modeling long-run entry or new GPO contracts.
- **No stock return test.** The study measures manufacturer margins and hospital spending, not public equity returns.

## Use in this repo

- **Pricing power for `ABT`.** Abbott sells differentiated cardiovascular devices, structural heart implants, and closed-system diagnostics where physician preference limits hospital price compression.
- **Margin resilience across cycles.** Stable B2B bargaining power reduces earnings cyclicality during macro slowdowns, supporting `ABT` as a low-beta equity sleeve.
- **Risk of payer concentration.** Where Abbott sells less differentiated products, such as nutrition or routine tests, hospital and retail consolidation can still compress margins.
