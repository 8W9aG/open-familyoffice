# Misvaluing Innovation

**Citation.** Lauren Cohen (Harvard Business School), Karl Diether (Brigham Young University) and Christopher Malloy (Harvard Business School), *"Misvaluing Innovation,"* *The Review of Financial Studies*, Vol. 26, No. 3 (March 2013), pp. 635–666. DOI: `10.1093/rfs/hhs183`.

**Status.** **used**: motivates the innovation-efficiency discussion in `docs/tickers/JNJ.md` and the R&D-heavy pharma and medtech comparison strategies `jnj-pharma-peer-rotation` and `jnj-medtech-peer-rotation`.

**Read.** Read on 2026-12-24 via the Oxford University Press abstract and academic summaries of Cohen, Diether and Malloy (2013). Full regression tables and robustness appendices were not inspected verbatim.

## Summary

- **Claim:** A firm's past track record of turning R&D dollars into sales and patents is persistent. The stock market still underreacts to that track record.
- **Method:** Firm-level regressions estimating historical R&D-to-sales ability across US equities, followed by monthly portfolio sorts crossing R&D intensity with past innovation ability. The study tests both future stock returns and future real patent, citation and profitability outcomes.
- **Findings, as the source reports them:**

| Portfolio / Test | Setting | Reported result |
| --- | --- | --- |
| High-R&D, high-ability minus low-ability | US equities, monthly sort | Roughly 11% annual abnormal return |
| Real operating outcomes | Future patents and citations | High historical ability predicts stronger future patents and profits |
| Mechanism | Investor cognitive limits | Market treats R&D dollars uniformly despite persistent firm differences |

## Where the claims go beyond the evidence

- **Cross-sectional breadth:** The 11% long-short spread spans the full US equity cross-section, including small-cap firms with thin liquidity and high shorting costs.
- **Before transaction costs:** Monthly portfolio rebalancing across high-R&D small caps faces larger spreads and borrow fees than mega-cap pharma like `JNJ`.
- **Patent-data lag:** Mapping USPTO patent grants and forward citations to listed issuers in real time requires careful point-in-time entity linking.

## Use in this repo

- **Relevant to JNJ's post-Kenvue pivot:** After spinning off Kenvue in 2023, `JNJ` concentrates entirely on R&D-intensive Innovative Medicine and MedTech. Its 2026 pipeline contrasts FDA oncology approvals (`TALVEY`, `TECVAYLI`) against Phase 3 trial misses (`LIBREXIA` milvexian).
- **Testable implication:** Without a patent-citation feed, momentum rotation across R&D-intensive pharma (`JNJ`, `LLY`, `MRK`, `ABBV`, `PFE`) and medtech (`JNJ`, `ABT`, `MDT`, `ISRG`, `TMO`) tests whether market prices capture persistent innovation leaders.
- **Data gap:** `sec-xbrl` provides R&D expense for some issuers, while our store lacks USPTO patent-grant and citation series.
