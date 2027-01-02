# Direct-To-Consumer Telehealth May Increase Access To Care But Does Not Decrease Spending

**Citation.** J. Scott Ashwood (RAND), Ateev Mehrotra (Harvard), David Cowling (CalPERS), and Lori Uscher-Pines (RAND), "Direct-To-Consumer Telehealth May Increase Access To Care But Does Not Decrease Spending". *Health Affairs*, Vol. 36, No. 3, March 2017, pp. 485–491. DOI: <https://doi.org/10.1377/hlthaff.2016.1130>.

**Status.** **used** — informs the demand-expansion economics of direct-to-consumer telehealth in [HIMS.md](../tickers/HIMS.md) and relative-value `hims-*` strategies.

**Read.** Read on 2027-01-02 from PubMed abstracts and verified NIH/PMC summaries of the published 2017 article. We did not read the full PDF or regression appendix. Every figure below comes from verified abstract records.

**Summary.**

- **Claim**: Direct-to-consumer (DTC) telehealth expands patient access mainly by generating new utilization rather than replacing in-person visits. As a result, it raises total health spending per user.
- **Method**: The authors analyze commercial health plan claims for acute respiratory illness episodes across telehealth users and matched non-users. They estimate what share of virtual visits substitute for office or emergency visits versus creating net-new episodes.
- **Findings, as the source reports them**:

| Metric | Setting | Result |
| --- | --- | --- |
| Substitution rate | DTC telehealth visits replacing in-person care | 12% of visits |
| New utilization rate | DTC telehealth visits representing net-new care | 88% of visits |
| Net spending impact | Annual acute respiratory spending per telehealth user | +\$45 per user |

**Where the claims go beyond the evidence.**

- **Pre-pandemic acute respiratory scope.** The study predates COVID-19 and examines acute respiratory care rather than cash-pay chronic wellness or GLP-1 weight management.
- **Insurer cost lens, not platform profit.** Higher utilization raises payer costs while expanding top-line volume for a cash-pay DTC platform.
- **No equity return test.** The article measures clinical utilization and claims spending rather than stock returns.

**Use in this repo.**

- **Context for Hims & Hers.** Hims & Hers sells cash-pay subscriptions for dermatology, sexual health, mental health, and weight loss. Ashwood et al. show why convenience unlocks latent demand (88% new utilization) rather than merely stealing visits from clinics.
- **Existing coverage.** [financial-health-economics.md](financial-health-economics.md) covers broader healthcare economics. This page adds empirical DTC telehealth demand elasticity.
- **Strategy design.** Latent consumer demand ties `HIMS` closely to consumer discretionary liquidity and pharmaceutical pricing rather than traditional hospital insurers (`UNH`, `XLV`), motivating healthcare-peer relative-value and credit-regime tests in `hims-*`.
