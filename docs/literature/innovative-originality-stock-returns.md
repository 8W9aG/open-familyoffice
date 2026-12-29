# Innovative Originality, Profitability, and Stock Returns

**Citation.** David Hirshleifer (UC Irvine), Po-Hsuan Hsu (University of Hong Kong), and Dongmei Li (University of South Carolina), *"Innovative Originality, Profitability, and Stock Returns."* *The Review of Financial Studies*, Vol. 31, No. 7 (July 2018), pp. 2553–2605. DOI: `10.1093/rfs/hhx101`.

**Status.** **used**: motivates the patent-moat and profitability-persistence discussion in `docs/tickers/QCOM.md` and long-horizon trend tests around `QCOM`.

**Read.** Read on 2026-12-29 via the Oxford University Press abstract, RePEc record and academic summaries of Hirshleifer, Hsu and Li (2018). Full regression tables and online appendices were not inspected verbatim.

## Summary

- **Claim:** Firms whose patents cite diverse prior technology classes earn higher, more persistent, and less volatile future profitability. Those firms also earn positive abnormal stock returns.
- **Method:** Annual July-to-June portfolio sorts and regressions on US equities from July 1982 to June 2008. Patent citation data runs from January 1976 to December 2006. Innovative originality measures how widely a firm's patents draw across distinct technology classes.
- **Findings, as the source reports them:**

| Portfolio / Test | Setting | Reported result |
| --- | --- | --- |
| High minus low innovative originality | US equities, Jul 1982–Jun 2008 | Positive, significant monthly abnormal returns across standard factor models |
| Operating fundamentals | Future profitability | Higher, more persistent and less volatile profitability for high-originality firms |
| Mechanism tests | Analyst dispersion, limited attention | Stronger alpha among firms with higher complexity and valuation uncertainty |

## Where the claims go beyond the evidence

- **Citation-class construction:** Originality depends on USPTO technology classification boundaries, which shift over decades and differ across hardware and software domains.
- **Single-stock translation:** Portfolio sorts average across hundreds of firms. A single wireless-patent leader like `QCOM` still carries severe customer-concentration and litigation risk.
- **Transaction costs:** Annual July rebalancing across smaller high-originality names faces spread and implementation drag not modeled in gross factor spreads.

## Use in this repo

- **Relevant to QCOM's diversification:** Qualcomm is extending cellular and RF intellectual property into automotive, edge IoT and AI data-center inference, a cross-domain originality test.
- **Testable implication:** Multi-month trend and relative-strength filters on `QCOM` against `SPY`, `SMH` and semiconductor peers test whether multi-quarter profitability shifts produce tradable persistence.
- **Data gap:** Our store holds prices, `sec-xbrl` fundamentals and `sec-edgar` filings, but lacks USPTO patent-citation class matrices.
