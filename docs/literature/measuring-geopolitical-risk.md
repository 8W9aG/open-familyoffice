# Measuring Geopolitical Risk

**Citation.** Dario Caldara and Matteo Iacoviello (Federal Reserve Board). "Measuring Geopolitical Risk." *American Economic Review*, Vol. 112, No. 4, pp. 1194–1225, April 2022. DOI: [10.1257/aer.20191823](https://doi.org/10.1257/aer.20191823). Data portal: [matteoiacoviello.com/gpr.htm](https://www.matteoiacoviello.com/gpr.htm).

**Status.** **used** — motivates geopolitical and export-control regime filters (`asml-china-decoupling-regime`, `asml-vix-capex-vol-target`) and the risk analysis in `docs/tickers/ASML.md`.

**Read.** Read bibliographic metadata, index construction details, and macro-financial findings via web search summaries on 2026-12-24. We did not inspect the full PDF or online appendix verbatim.

## Summary

- **Claim:** Adverse geopolitical events and threats depress real economic activity, fixed investment, and stock returns while raising downside risk.
- **Method:** The authors build a monthly Geopolitical Risk (GPR) index from articles mentioning war, terrorism, and geopolitical tensions across 10 major newspapers since 1985. They also construct a Historical GPR index (GPRH) from 3 newspapers starting in 1900 and estimate structural VARs and firm-level investment regressions.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Benchmark GPR coverage | 10 major English-language newspapers | 1985–present |
| Historical GPRH coverage | 3 major U.S. newspapers | 1900–present |
| Macro and equity response | Structural VAR shock to GPR | Lower fixed investment and stock returns |

## Where the claims go beyond the evidence

- **English-language press bias.** The 10-newspaper corpus tilts toward U.S., U.K., and Canadian outlets and may undercount European or East Asian trade disputes.
- **War and terror focus over export controls.** The baseline dictionary emphasizes military conflict rather than semiconductor export-control statutes or licensing rules.
- **Aggregate index granularity.** Monthly newspaper counts lag intraday legislative shocks and require equity-market or regional-ETF proxies for daily trading rules.

## Use in this repo

- **Motivates export-control regime filters for ASML.** ASML faces acute geopolitical risk from U.S. and Dutch export restrictions on China, tested via `MCHI` and `VIXCLS` proxies in `asml-china-decoupling-regime` and `asml-vix-capex-vol-target`.
- **Pairs with semiconductor geopolitics literature.** This review complements [Chip War](chip-war.md) by providing a quantitative framework linking geopolitical shocks to fixed-investment contractions.
- **Direct GPR series not yet registered.** Our local store does not yet ingest the monthly GPR CSV, so strategies test real-time market proxies instead.
