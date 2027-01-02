# Technological Development and the Boundaries of the Firm

**Citation.** Jeffrey T. Macher (Georgetown University), "Technological Development and the Boundaries of the Firm: A Knowledge-Based Examination in Semiconductor Manufacturing", *Management Science*, Vol. 52, No. 6, June 2006, pp. 826–843. DOI: <https://doi.org/10.1287/mnsc.1060.0511>.

**Status.** **used** — informs the fabless versus integrated semiconductor economics in [AVGO.md](../tickers/AVGO.md) and relative-value `avgo-*` strategies.

**Read.** Read on 2027-01-02 from INFORMS abstract records, RePEc summaries, and published bibliographic metadata. We did not read the full PDF or plant-level regression tables. Qualitative findings below reflect the published abstract and verified summaries.

**Summary.**

- **Claim**: Firm boundaries in semiconductors align with problem-solving complexity. Integrated firms outperform on complex, ill-structured problems, while specialized fabless and foundry firms outperform on modular, well-structured tasks.
- **Method**: Macher tests a knowledge-based view of organizational boundaries using plant- and firm-level semiconductor manufacturing data (including VLSI Research fabrication records). He compares integrated device manufacturers (IDMs) against vertically specialized fabless designers and pure-play foundries, controlling for scale and scope economies.
- **Findings, as the source reports them**:

| Metric | Setting | Result |
| --- | --- | --- |
| Integrated advantage | Ill-structured, complex, tightly coupled process problems | Higher yield and problem-solving performance |
| Specialized advantage | Well-structured, modular design and process tasks | Superior performance via market specialization |
| Scale and scope | Capital-intensive fabrication lines | Scale and scope economies jointly shape boundary outcomes |

**Where the claims go beyond the evidence.**

- **Pre-AI-accelerator sample.** The study predates sub-5nm EUV nodes and custom AI accelerators (XPUs), where co-design with a single foundry (TSMC) dominates.
- **Operational metrics, not equity returns.** The paper measures manufacturing performance rather than stock returns, risk premia, or valuation multiples.
- **Historical plant panel.** We did not verify the exact plant count or standard errors from the full PDF.

**Use in this repo.**

- **Why Broadcom stays fabless.** Broadcom outsources leading-edge logic fabrication to pure-play foundries while focusing capital on custom XPU design and high-speed networking switches. Macher's framework explains why fabless specialization avoids foundry capex drag while preserving high operating margins.
- **Existing coverage.** [semiconductor-learning-spillovers.md](semiconductor-learning-spillovers.md) covers memory learning curves and [chip-war.md](chip-war.md) covers semiconductor geopolitics. This page adds the vertical-integration versus fabless boundary mechanism.
- **Strategy design.** The distinction between fabless design houses (`AVGO`, `NVDA`, `QCOM`) and broad semiconductor indices (`SMH`) motivates testing relative-value semiconductor spreads in the `avgo-*` family.
