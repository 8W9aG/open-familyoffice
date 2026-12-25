# Industry Costs of Equity

**Citation.** Eugene F. Fama (University of Chicago) and Kenneth R. French (Yale University), *"Industry Costs of Equity,"* *Journal of Financial Economics*, Vol. 43, No. 2 (February 1997), pp. 153–193. DOI: `10.1016/S0304-405X(96)00896-3`.

**Status.** **used**: motivates the factor-model uncertainty and sector-alpha analysis in `docs/tickers/VHT.md` and the sub-sector rotation tests `vht-ihe-broad-vs-pharma-switch` and `vht-ibb-broad-vs-biotech-switch`.

**Read.** Read on 2026-12-26 via the *Journal of Financial Economics* abstract and published summary records. Full 48-industry regression tables were not inspected verbatim.

## Summary

- **Claim:** CAPM and three-factor cost-of-equity estimates for US industries carry standard errors above 3% per year. Risk loadings and factor premia both move over time.
- **Method:** The authors estimate CAPM and Fama-French three-factor regressions across 48 US industry portfolios from 1963 to 1994, including Drugs, Medical Equipment, and Healthcare Services. They quantify uncertainty from both imprecise beta estimates and imprecise market and factor risk premia.
- **Findings, as the source reports them:**

| Metric | Setting | Reported result |
| --- | --- | --- |
| Industry cost-of-equity precision | 48 US industries, 1963–1994 | Standard errors exceed 3% per year |
| Healthcare and drug pricing errors | CAPM and three-factor regressions | Large positive intercepts not explained by standard factors |
| Source of estimation error | Time-varying factor loadings and premia | Both slope drift and premium uncertainty widen error bands |

## Where the claims go beyond the evidence

- **Pre-ETF sample window:** The 1963–1994 sample ends before sector ETFs (`VHT` started in 2004) and modern managed-care and GLP-1 market structure.
- **Static factor set:** The paper tests only CAPM and the three-factor model, omitting profitability, investment, and low-volatility factors added in later work.
- **Gross portfolio returns:** Value-weighted industry portfolios omit fund expenses, tracking error, and dividend-tax drag.

## Use in this repo

- **Explains healthcare's persistent beta puzzle:** `VHT` combines low market beta with strong long-run returns (`docs/tickers/VHT.md`), echoing Fama and French's positive intercepts for drug and medical industries.
- **Cautions against static factor assumptions:** Industry risk loadings drift across decades. Fixed-weight assumptions break when leadership rotates between pharma (`IHE`), biotech (`IBB`), and managed care (`UNH`).
- **Testable implication:** Comparing `VHT` against concentrated sub-sector ETFs (`vht-ihe-broad-vs-pharma-switch`, `vht-ibb-broad-vs-biotech-switch`) tests whether adaptive rotation overcomes industry estimation noise.
