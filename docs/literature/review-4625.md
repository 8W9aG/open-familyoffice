# Where Do Betas Come From? Asset Price Dynamics and the Sources of Systematic Risk

## Citation

John Y. Campbell and Jianping Mei, NBER working paper 4329 and Review of Financial Studies 6, 1993. [Where Do Betas Come From? Asset Price Dynamics and the Sources of Systematic Risk](https://www.nber.org/system/files/working_papers/w4329/w4329.pdf). [DOI](https://doi.org/10.1093/rfs/6.3.567).

## Status

**Not applicable.** The paper offers risk attribution without a portfolio selection rule.

## Read

On 2026-12-31, AI read the PDF log-linear identity, portfolio specification and beta decomposition. I did not refit the system.

## Summary

**Claim.** Revisions to expected excess returns explain much of the market sensitivity of industry and size portfolios.

**Method.** Decompose unexpected returns into cash flow news less real rate and expected excess return news. Estimate a VAR using market returns, real bills, dividend yield, inflation and production growth. Joint moments give component betas.

| Setting | Finding |
| --- | --- |
| January 1952 to December 1987 | 12 industry portfolios and ten size portfolios |
| Market decomposition | Real rate beta about 0.01 and expected excess return news beta about −0.8 before sign reversal |

## Where the claims go beyond the evidence

**Limits.** The unobserved news depends on the forecast system. Cash flow news absorbs residual error. The decomposition alone does not rank profitable trades.

## Use in this repo

**Application.** `docs/literature/betting-against-beta.md` sorts on total sensitivity. Campbell and Vuolteenaho later distinguish the market news investors bear. Compare `docs/literature/campbell-sunderam-viceira-bonds.md` for why interest rate exposure can change. Estimate components on expanding windows before relating them to later returns.
