# SPACs

**Citation.** Minmo Gahng (Cornell University), Jay R. Ritter (University of Florida), and Donghang Zhang (University of South Carolina), "SPACs". *The Review of Financial Studies*, Vol. 36, No. 9, September 2023, pp. 3463–3501. DOI: <https://doi.org/10.1093/rfs/hhad019>.

**Status.** **used** — informs the SPAC origin, dilution structure, and post-merger return risks in [HIMS.md](../tickers/HIMS.md) and the `hims-*` strategy family.

**Read.** Read on 2027-01-02 from published bibliographic records, Oxford Academic abstracts, and verified SEC and university summaries of the 2023 paper. We did not read the full PDF or online appendix tables. Every number below comes from verified summaries of the published study.

**Summary.**

- **Claim**: Going public through a SPAC costs far more than a traditional IPO. Pre-merger SPAC IPO investors earn high annualized returns, whereas post-merger public shareholders suffer negative market-adjusted returns.
- **Method**: The authors analyze U.S. SPAC IPOs, redemptions, sponsor promotes, warrants, and post-merger de-SPAC equity returns from January 2010 through December 2021. They separate SPAC-period returns (IPO to merger or liquidation) from de-SPAC buy-and-hold returns against CRSP benchmarks.
- **Findings, as the source reports them**:

| Metric | Setting | Result |
| --- | --- | --- |
| Sample window | U.S. SPAC IPOs and de-SPAC lifecycles | January 2010 to December 2021 |
| Pre-de-SPAC annualized return | Equally weighted SPAC IPO investor mean (~22-month hold) | About +15.9% a year |
| Post-merger 1-year return | Equally weighted de-SPAC buy-and-hold public shares | About -11.3% to -15.6% |
| Structural dilution | Sponsor promotes, warrants, and underwriter fees | Public holders absorb most dilution cost |

**Where the claims go beyond the evidence.**

- **2020–2021 boom dominates.** The surge in 2020–2021 SPAC issuance drives much of the post-merger underperformance sample.
- **Wide cross-sectional dispersion.** Average de-SPAC losses hide rare survivors that scale revenue after clearing early warrant overhang.
- **No direct single-stock timing rule.** The paper documents cohort-level de-SPAC drag rather than a daily trading signal for one survivor.

**Use in this repo.**

- **Context for Hims & Hers.** Hims & Hers listed via the Oaktree Acquisition Corp SPAC merger in January 2021 and dropped steeply through 2022 before rebounding. Gahng, Ritter, and Zhang explain both the early post-SPAC drawdown and the acute survivorship bias of studying `HIMS` in 2027.
- **Existing coverage.** No prior review in `docs/literature/` covers SPAC dilution and de-SPAC post-merger returns.
- **Strategy design.** Because post-SPAC small- and mid-cap equities carry extreme volatility and drawdown risk, this paper motivates volatility-managed and regime-gated `hims-*` sleeves rather than unhedged holding.
