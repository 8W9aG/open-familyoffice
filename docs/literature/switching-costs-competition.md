# Competition when Consumers have Switching Costs

**Citation.** Paul Klemperer (Nuffield College, Oxford University). "Competition when Consumers have Switching Costs: An Overview with Applications to Industrial Organization, Macroeconomics, and International Trade." *The Review of Economic Studies*, Vol. 62, No. 4 (October 1995), pp. 515–539. DOI: <https://doi.org/10.2307/2298075>. No code or data appendix applies because this is a theoretical survey.

**Status.** **used** — `docs/tickers/PLTR.md` and the `pltr-*` strategies use its invest-versus-harvest framework to interpret enterprise software lock-in and Palantir's land-and-expand pricing.

**Read.** Read on 2026-12-30 from published bibliographic records and academic summaries of the *Review of Economic Studies* article. I did not read the full PDF proofs or the macroeconomics appendix verbatim.

**Summary.**

- **Claim**: Switching costs turn current market share into a durable asset. Firms cut prices early to win new customers and raise prices later to harvest locked-in buyers.
- **Method**: Game-theoretic synthesis of two-period duopoly models and infinite-horizon overlapping-generations models. Klemperer classifies switching costs into transaction, learning, compatibility, contractual, uncertainty, and artificial loyalty costs. He compares steady-state prices and welfare against a frictionless oligopoly baseline.
- **Findings, as the source reports them**:

| Model setting | Mechanism | Theoretical result |
| --- | --- | --- |
| Two-period duopoly | Invest in period 1, harvest in period 2 | Period-1 prices fall below the no-switching-cost benchmark, and period-2 prices rise above it |
| Infinite-horizon overlapping generations | Old locked-in buyers coexist with new buyers | Firms trade off harvesting old cohorts against winning new cohorts |
| Mature markets with high switching costs | Muted competition for rival customers | Average prices and industry profits can exceed the frictionless oligopoly level |
| Multi-product and compatibility choice | Bundling and proprietary interfaces | Incumbents can raise switching barriers by limiting compatibility with rivals |

**Where the claims go beyond the evidence.**

- **Purely theoretical survey.** The paper presents equilibrium models and stylized examples rather than an econometric test on firm-level margins or equity returns.
- **Ambiguous net price effect.** Whether switching costs raise or lower lifetime customer costs depends on discount rates, buyer growth, and whether firms can price-discriminate between new and existing buyers.
- **Exogenous cost structure.** Most models in the survey treat switching costs as fixed parameters, although real enterprise vendors can alter migration costs through tooling and open standards.

**Use in this repo.**

- **Software lock-in and valuation dispersion.** `docs/tickers/PLTR.md` applies Klemperer's invest-versus-harvest trade-off to Palantir's Gotham, Foundry, and AIP platforms. Low-friction AIP bootcamps act as the investment phase, while ontology integration creates high compatibility and learning switching costs in the harvest phase.
- **Portfolio construction, not a direct signal.** Switching costs explain why high-growth enterprise software can swing from deep losses during customer acquisition to rapid margin expansion at scale. That fundamental convexity drives extreme right-tail equity volatility, which the `pltr-*` strategies manage through inverse-volatility sizing and uncorrelated diversifiers rather than switching-cost factor scores.
- **Related repo literature.** Complements [Competition in Two-Sided Markets](competition-two-sided-markets.md) and [Platform Competition in Two-Sided Markets](platform-competition-two-sided-markets.md), which cover cross-side network effects rather than single-buyer lock-in.
