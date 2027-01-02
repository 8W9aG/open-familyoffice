# Cross-Business Information Technology Integration and Acquirer Value Creation

**Citation.** Hüseyin Tanriverdi (UT Austin) and Vahap Bülent Uysal (University of Oklahoma), "Cross-Business Information Technology Integration and Acquirer Value Creation in Corporate Mergers and Acquisitions". *Information Systems Research*, Vol. 22, No. 4, December 2011, pp. 703–720. DOI: <https://doi.org/10.1287/isre.1090.0250>.

**Status.** **used** — informs Broadcom's infrastructure-software roll-up analysis in [AVGO.md](../tickers/AVGO.md) and the `avgo-*` strategy family.

**Read.** Read on 2027-01-02 from INFORMS abstract records and RePEc/IDEAS summaries. We did not read the full PDF or event-study regression tables. Every sample number below comes from verified bibliographic summaries.

**Summary.**

- **Claim**: Acquirers with strong cross-business IT integration (CBITI) capabilities earn positive announcement returns and superior long-run operating performance, especially in complementary cross-industry deals.
- **Method**: The authors run short-run event studies (cumulative abnormal returns) and long-run operating performance tests on 141 acquisitions by 86 Fortune 1000 firms. They compare same-industry related deals against different-industry complementary deals across levels of acquirer IT integration capability.
- **Findings, as the source reports them**:

| Metric | Setting | Result |
| --- | --- | --- |
| Sample size | Fortune 1000 corporate M&A | 141 acquisitions by 86 firms |
| Short-run CAR | Announcement window for high-CBITI acquirers | Positive and statistically significant |
| Related vs. complementary CAR | Announcement reaction by industry match | Similar positive valuation across both deal types |
| Long-run operating performance | Post-merger abnormal operating gains for high-CBITI firms | Larger gains in complementary cross-industry deals |

**Where the claims go beyond the evidence.**

- **Small Fortune 1000 sample.** Only 141 deals across 86 large firms enter the sample, limiting statistical power across sub-sectors.
- **Pre-cloud era.** The data come from pre-2011 enterprise IT architectures before modern hybrid-cloud virtualization platforms like VMware Cloud Foundation.
- **No trading rule.** The authors measure CBITI capability from proprietary survey indices that our daily store lacks.

**Use in this repo.**

- **Context for Broadcom's software pillar.** Broadcom acquired CA Technologies (2018), Symantec Enterprise Security (2019), and VMware (2023). Tanriverdi and Uysal explain why disciplined cross-business IT and billing integration can create value even across hardware and software boundaries.
- **Existing coverage.** [serial-acquirers-returns.md](serial-acquirers-returns.md) documents negative average announcement returns for public-target acquirers. This study identifies the IT-integration condition under which diversifying deals outperform.
- **Strategy design.** We do not build a CBITI factor because the store lacks firm-level IT capability scores. Instead, we test whether Broadcom's cash-generative hardware-plus-software profile pairs cleanly with uncorrelated macro hedges (`GLD`, `VGIT`, `GOVT`).
