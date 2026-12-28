# The Pollution Premium

**Citation.** Po-Hsuan Hsu (National Tsing Hua University), Kai Li (Peking University HSBC Business School), and Chi-Yang Tsou (Alliance Manchester Business School). "The Pollution Premium." *The Journal of Finance*, Vol. 78, No. 3, June 2023, pp. 1343–1392. DOI: `https://doi.org/10.1111/jofi.13217`.

**Status.** **used** — Establishes that environmental regulatory regime-shift risk earns a cross-sectional return spread between high-emission and low-emission firms. It frames `docs/tickers/GRID.md` alongside `docs/literature/dissecting-green-returns.md` and `docs/literature/global-carbon-transition-risk.md`.

**Read.** Read on 2026-12-28 through the published journal abstract, RePEc record, and indexed empirical summaries. The published 4.42% annual return spread and factor-model robustness results come from indexed summaries. Full cross-sectional regression tables and equilibrium proofs were not read verbatim.

## Summary

- **Claim.** Firms with high toxic emission intensity earn higher average returns than low-emission industry peers. Investors demand compensation for environmental policy regime-shift risk.
- **Method.** The authors measure firm-level toxic chemical emissions using US Environmental Protection Agency Toxic Release Inventory data scaled by output or assets. They sort US stocks into value-weighted emission portfolios within industries and test spreads against CAPM and Fama-French models. They proxy regulatory regime risk with growth in environmental litigation penalties.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| --- | --- | --- |
| High-minus-low emission spread | Value-weighted within-industry US portfolios | `+4.42%` average annual raw return spread |
| Factor-model robustness | Controlled for CAPM and Fama-French 3- and 5-factor models | Alpha spread stays economically and statistically significant |
| Non-risk explanations | Controls for sentiment, governance, and political ties | Does not explain away the emission return spread |
| Risk mechanism | Growth in environmental litigation penalties | Prices the cross-section of emission-sorted portfolios |

## Where the claims go beyond the evidence

- **US manufacturing scope.** EPA Toxic Release Inventory filings cover US industrial facilities rather than global grid-equipment makers or carbon-dioxide emissions alone.
- **Expected vs. realized returns.** A positive ex-ante risk premium on dirty firms can coexist with clean-transition outperformance. Realized gains follow positive climate or power-grid demand surprises.
- **Policy-proxy noise.** Aggregate environmental litigation penalties capture realized enforcement shifts with lag and may not isolate forward-looking grid-subsidy or tariff shocks.

## Use in this repo

- **Separates expected premium from transition windfalls.** Alongside `docs/literature/dissecting-green-returns.md`, Hsu et al. warn against assuming clean-labeled baskets carry permanent positive risk premia. Realized gains in `GRID` reflect positive demand surprises such as AI power buildouts rather than guaranteed green alpha.
- **Motivates trend and regime discipline.** Policy and capex surprises cut both ways. Strategies trading `GRID` should rely on trend, volatility, or cross-asset relative-strength filters rather than a static buy-and-hold green thesis.
