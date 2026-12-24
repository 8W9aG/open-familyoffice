# Economic Links and Predictable Returns

**Citation.** Lauren Cohen (Harvard Business School) and Andrea Frazzini (University of Chicago Graduate School of Business). "Economic Links and Predictable Returns." *The Journal of Finance*, Vol. 63, No. 4, pp. 1977–2011, August 2008. DOI: [10.1111/j.1540-6261.2008.01379.x](https://doi.org/10.1111/j.1540-6261.2008.01379.x).

**Status.** **used** — motivates customer-supplier momentum strategies (`asml-foundry-customer-lead`, `asml-wafer-capex-rotation`) and the economic-driver analysis in `docs/tickers/ASML.md`.

**Read.** Read bibliographic metadata, abstract, and empirical findings via web search summaries on 2026-12-24. We did not inspect the full PDF or appendix tables verbatim.

## Summary

- **Claim:** Investor inattention causes supplier stock prices to lag public return shocks at their principal customers. A monthly long-short customer-momentum portfolio earns significant risk-adjusted alpha.
- **Method:** The authors match U.S. firms to principal customers reporting at least 10% of revenue under SFAS 131 in Compustat segment files (1980–2004). Each month they sort suppliers into quintiles by the prior-month return of their linked customers and compute Fama-French and Carhart alphas.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Sample period | Compustat SFAS 131 customer-supplier links | 1980–2004 |
| Monthly long-short alpha | Quintile customer-momentum portfolio (unverified exact decimals) | > 150 bps/month (> 18%/yr) |
| Mechanism | Limited attention to cross-firm supply-chain news | Delayed price discovery |

## Where the claims go beyond the evidence

- **U.S. SFAS 131 sample only.** The panel covers U.S. domestic segment disclosures from 1980 to 2004 and predates algorithmic cross-asset news parsing.
- **Gross of trading costs and shorting fees.** Small suppliers drive much of the equal-weighted spread, where bid-ask spreads and borrow fees erode net alpha.
- **Single-month horizon focus.** The headline sort uses one-month customer returns, leaving longer capital-equipment lead times untested.
- **Post-publication decay risk.** Public dissemination of supply-chain databases after 2008 likely compressed simple one-month customer-momentum spreads.

## Use in this repo

- **Matches our ASML customer-lead thesis.** ASML derives most system revenue from a concentrated set of logic and memory chipmakers, making customer momentum directly testable in `asml-foundry-customer-lead` and `asml-wafer-capex-rotation`.
- **Complements existing cross-predictability reviews.** This paper pairs with [Market Segmentation and Cross-Predictability of Returns](market-segmentation-cross-predictability.md) and [Customer-Base Concentration](customer-base-concentration.md).
- **Applies only as a long-only or rotational signal.** Our registry tests liquid equity proxies (`NVDA`, `INTC`, `MU`, `EWY`) with explicit transaction costs and deflated Sharpe hurdles rather than illiquid small-cap short legs.
