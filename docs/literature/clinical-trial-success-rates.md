# Estimation of clinical trial success rates and related parameters

**Citation.** Chi Heem Wong, Kien Wei Siah, and Andrew W. Lo (MIT Sloan School of Management and MIT CSAIL). "Estimation of clinical trial success rates and related parameters." *Biostatistics*, Vol. 20, No. 2, pp. 273–286, April 2019 (corrigendum in Vol. 20, No. 2, p. 366). [DOI 10.1093/biostatistics/kxx069](https://doi.org/10.1093/biostatistics/kxx069), [PubMed Central PMC6409418](https://pmc.ncbi.nlm.nih.gov/articles/PMC6409418/).

**Status.** **used**. The report [IBB](../tickers/IBB.md) uses these phase-transition probabilities to explain why biotech indices carry high dispersion, fat tails, and cap-weight versus equal-weight return gaps.

**Read.** Read on 2026-12-25 via web search summaries of the *Biostatistics* publication and PMC6409418 abstract, methods, and main tables, plus the published corrigendum. Figures and supplementary appendices remain unread.

**Summary.**

- **Claim:** Prior industry studies understated clinical trial success rates because they used small, selectively reported datasets. A larger dataset yields an aggregate 13.8% probability of success from Phase 1 to approval, with wide dispersion across disease areas and biomarker use.
- **Method:** The authors analyse 406,038 clinical trial entries covering 21,143 drug compounds from Citeline TrialTrove and PharmaProjects between 2000-01-01 and 2015-10-31. They compute phase transition probabilities (Phase 1 to 2, Phase 2 to 3, and Phase 3 to approval). They also estimate overall approval odds by disease area, sponsor, and biomarker use.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| :--- | :--- | ---: |
| Sample size | 2000-01-01 to 2015-10-31 | 406,038 trials / 21,143 compounds |
| Phase 1 to Phase 2 transition | All indications, industry-sponsored | 66.4% |
| Phase 2 to Phase 3 transition | All indications, industry-sponsored | 58.3% |
| Phase 3 to approval transition | All indications, industry-sponsored | 59.0% |
| Overall Phase 1 to approval | All indications | 13.8% |
| Overall Phase 1 to approval | Oncology | 3.4% |

**Where the claims go beyond the evidence.**

- **Corrigendum adjustments.** The authors issued a corrigendum shortly after publication to correct spreadsheet formatting errors in Tables 1 and 2. Readers must check the corrected tables rather than early preprints.
- **Sample window ends in 2015.** The dataset stops before mRNA platforms, GLP-1 metabolic therapies, and post-2016 FDA breakthrough pathways changed clinical attrition rates.
- **No direct equity return mapping.** The paper estimates clinical transition probabilities rather than stock returns, so translating trial odds into index alpha requires separate valuation and market-expectation models.
- **Missing trials and censoring.** Even Citeline data miss stopped early-stage programmes that sponsors never publish, which can bias Phase 1 success estimates upward.

**Use in this repo.**

- **Explains the IBB versus XBI dispersion.** Large-cap commercial biotech firms inside `IBB` diversify across approved drugs and late-stage pipelines. Equal-weight holdings inside `XBI` concentrate binary Phase 1 and Phase 2 failure risk.
- **Supports the clinical-catalyst literature gap.** Alongside [biopharmcatalyst.md](biopharmcatalyst.md), this paper shows why single-stock binary clinical risk is hard to time without point-in-time trial registries. Index-level rotation between `IBB`, `XBI`, and large pharma instead captures aggregate funding cycles.
- **No protocol change.** This review informs strategy hypotheses and ticker analysis without changing the decision rules in `docs/PROTOCOL.md`.
