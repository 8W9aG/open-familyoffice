# Technological Innovation, Resource Allocation, and Growth

**Citation.** Leonid Kogan (MIT Sloan), Dimitris Papanikolaou (Northwestern Kellogg), Amit Seru (Stanford GSB), and Noah Stoffman (Indiana Kelley), *"Technological Innovation, Resource Allocation, and Growth."* *The Quarterly Journal of Economics*, Vol. 132, No. 2 (May 2017), pp. 665–712. DOI: `10.1093/qje/qjw040`.

**Status.** **used**: motivates the patent-valuation and creative-destruction discussion in `docs/tickers/QCOM.md` and relative-strength strategies pairing `QCOM` with semiconductor rivals.

**Read.** Read on 2026-12-29 via the NBER working paper summary, MIT data appendix overview and academic summaries of Kogan, Papanikolaou, Seru and Stoffman (2017). Full structural tables and proofs were not inspected verbatim.

## Summary

- **Claim:** Stock-market reactions around patent grant dates measure private innovation value better than raw patent counts. Those reactions also reveal strong creative destruction across rivals.
- **Method:** The authors parse 7.8 million Google Patents records (6.2 million granted from 1926 to 2010) and match 1.9 million patents to CRSP public firms. They filter daily abnormal returns around grant dates to estimate each patent's dollar value. They then test its link to firm growth, rival shrinkage, and aggregate TFP.
- **Findings, as the source reports them:**

| Portfolio / Test | Setting | Reported result |
| --- | --- | --- |
| Matched patent database | US public firms, 1926–2010 | 1.9 million matched patents, including 523,301 not in legacy NBER data |
| Firm and industry growth | Market-implied patent value | Stronger predictor of firm growth and TFP than raw patent counts |
| Creative destruction | Same-industry rivals | Capital and labor reallocate from non-innovators toward high-value innovators |

## Where the claims go beyond the evidence

- **Grant-date timing:** Patent applications often become public 18 months after filing, so grant-date returns capture only the surprise component of allowance rather than total value.
- **Noise filtering:** Extracting patent value from daily stock volatility requires distributional assumptions about the signal-to-noise ratio on grant days.
- **Post-2010 structural shift:** The core 1926–2010 sample precedes modern fabless AI-silicon cycles, where licensing renewals and foundry capacity rival patent grants as value catalysts.

## Use in this repo

- **Relevant to QCOM's competitive cycle:** Creative destruction in semiconductors shifts capital rapidly between winners (`NVDA`, `AVGO`) and mature wireless leaders (`QCOM`, `INTC`, `TXN`).
- **Testable implication:** Relative-strength rotation between `QCOM`, `SMH` and fabless/foundry peers (`NVDA`, `AVGO`, `AMD`, `TSM`, `AAPL`) tests whether capital reallocation creates persistent relative trends.
- **Data gap:** Our store does not ingest the KPSS patent-value series or daily USPTO grant feeds.
