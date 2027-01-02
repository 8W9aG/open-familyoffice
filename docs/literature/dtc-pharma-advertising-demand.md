# Ask Your Doctor? Direct-to-Consumer Advertising of Pharmaceuticals

**Citation.** Michael Sinkinson (Yale University) and Amanda Starc (Northwestern University), "Ask Your Doctor? Direct-to-Consumer Advertising of Pharmaceuticals". *The Review of Economic Studies*, Vol. 86, No. 2, March 2019, pp. 836–881. DOI: <https://doi.org/10.1093/restud/rdy038>.

**Status.** **used** — informs customer-acquisition elasticity and branded-pharma competition in [HIMS.md](../tickers/HIMS.md) and the `hims-*` strategy family.

**Read.** Read on 2027-01-02 from NBER working paper records, RePEc summaries, and published *Review of Economic Studies* bibliographic abstracts. We did not read the full PDF or structural estimation appendix. Every elasticity below comes from verified abstract summaries.

**Summary.**

- **Claim**: Direct-to-consumer (DTC) pharmaceutical advertising expands total category demand by attracting new patients while also stealing market share from rival advertised brands.
- **Method**: The authors combine Truven MarketScan commercial claims with a 10% Medicare Part D sample across 189 Designated Market Areas over 17 months (2007–2008). They instrument television ad exposure using political-campaign ad crowd-out and a regulatory shock.
- **Findings, as the source reports them**:

| Metric | Setting | Result |
| --- | --- | --- |
| Geographic and time scope | U.S. statin prescription claims | 189 DMAs, 17 months (2007–2008) |
| Own-advertising elasticity | Revenue response to a 10% own-ad increase | +0.76% revenue |
| Rival-advertising elasticity | Revenue response to a 10% rival-ad increase | -0.55% revenue (business stealing) |
| Category spillover | Non-advertised rivals from a 10% category-ad increase | +0.20% revenue |

**Where the claims go beyond the evidence.**

- **Statin TV era, not digital social ads.** The sample uses 2007–2008 television advertising for statins rather than digital performance marketing for GLP-1s or lifestyle telehealth.
- **No margin or equity test.** The paper estimates revenue elasticity and health welfare rather than marketing payback periods or stock returns.
- **Insured claims focus.** Commercial and Medicare Part D claims differ from cash-pay DTC subscription funnels.

**Use in this repo.**

- **Context for Hims & Hers.** Hims & Hers uses DTC advertising to acquire cash-pay subscribers and benefits from pharma category spillovers like GLP-1 awareness. Margin swings widen when rival ad spend or FDA rules tighten.
- **Existing coverage.** [pharma-generic-entry-competition.md](pharma-generic-entry-competition.md) and [market-size-pharma-innovation.md](market-size-pharma-innovation.md) cover drug competition and market size. This page adds causal DTC advertising elasticity.
- **Strategy design.** Advertising-driven customer acquisition links `HIMS` directly to branded pharma peers (`LLY`, `XLV`) and consumer-staple defensives (`XLP`), motivating orthogonal healthcare-spread and macro-regime strategies in `hims-*`.
