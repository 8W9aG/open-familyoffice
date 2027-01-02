# Artificial Intelligence and Firm Exposure

## Citation

Xindi He, Alex Hsu and Yiyang Zhang (Georgia Tech) and Andrea Tamoni (Notre Dame).
[Artificial Intelligence and Firm Exposure](https://doi.org/10.2139/ssrn.7834618).
Preliminary SSRN draft of 10 December 2026, posted 17 December. No journal venue.
The authors use language models to classify funds and filings. We found no funding statement, public code or replication files.

## Status

**planned**. [Issue #5258](https://github.com/8W9aG/open-familyoffice/issues/5258) will check whether public fund reports can identify economic roles before firms disclose them.

## Read

In January 2027 a model checked the abstract and read the supplied PDF with a second model.
We used the manuscript text, tables, captions and appendices directly. We took no estimates from summaries or chart pixels.

## Summary

**Claim.** Stocks can resemble the holdings of AI funds even when those funds own none of their shares.
The authors link that resemblance to valuations, future disclosures and subsequent returns among large firms.

**Method.** Each quarter the authors fit a fresh continuous bag-of-words model to thematic ETF portfolios.
They identify 1,312 domestic equity ETFs with over 30% in one sector or theme.
They supplement CRSP holdings with ETF Global for missing reference portfolios.
Within each fund they sort stocks by portfolio weight minus CRSP market weight.
The model predicts each stock from up to three neighbors on either side with 20 negative draws.
All 32 coordinates can change. They start with 12 industry indicators, ten standardized characteristics and ten random values.
Five folds hold out portfolios within quarters. The authors select settings by average context cosine similarity across quarters.

They average stock vectors by portfolio weight and fund vectors by assets under management.
They rank US common stocks by cosine similarity to this composite and scale ranks from zero to one.
Manual checks supplement language model classifications.
Pure AI covers 29 funds and requires 100 matched US stocks per quarter from 2018 Q2.
Tech + AI adds 19 technology funds and starts in 2012 Q1.

**Findings.** Table 4 uses the previous quarter's rank in each monthly Fama–MacBeth regression.
Controls include size, book-to-market and momentum from months 12 through 2 before the return.
Large stocks meet the prior month's NYSE median size. The wider sample uses the 20th percentile.
Return slopes span the full rank range in percentage points per month. Table 4 uses Newey–West statistics with four lags.

| Source and sample | Estimate | t |
| --- | ---: | ---: |
| Table 4, April 2012 to December 2025, 165 months, Tech + AI, 907 large stocks per month on average | 0.95 | 3.23 |
| Same, wider sample of 1,723 | 0.46 | 1.78 |
| Table F.1, large stocks, seven controls, 862 stocks | 0.84 | 3.07 |
| Same, 15 controls, 219 stocks | 0.77 | 2.14 |
| Table G.1, July 2018 to December 2025, 90 months, 941 large stocks on average, Tech + AI | 0.95 | 2.37 |
| Same observations, Pure AI | 0.58 | 1.23 |
| Table 6, 15,748 unheld firm-years, log market-to-book per rank standard deviation | 0.488 | 14.83 |
| Table 6, 14,422 unheld firm-Decembers, new role disclosure within two years, percentage points per rank standard deviation | 1.17 | 3.60 |

Table 6 controls for industry by cohort in the disclosure test. The return tests lack this control.

Table 7 separates economic roles, management claims and the residual using 10-K text and industry codes.
Large-stock monthly slopes per standard deviation are 0.16, −0.01 and 0.17 percentage points respectively (t of 2.73, −0.31 and 2.85).
The residual has the strongest valuation link in Table 8.
Figure 11 shows a positive hedge fund tilt in FactSet 13F longs from 2012 Q1 through 2023 Q4.
The authors caution that filings omit shorts and leverage.

## Where the claims go beyond the evidence

**The fund list matters.** On identical observations only the broader estimate clears the usual two-sided 5% threshold.
That comparison alone cannot establish a significant difference between slopes.
The authors acknowledge that industry enters the inputs and the return regressions omit industry fixed effects.
The richest controls also shrink the sample. These slopes cannot establish net portfolio alpha.

**The boom remains unresolved.** After 2022 the sample contains three complete calendar years, 2023 through 2025.
Zero years form an independent forward test. Portfolio validation tunes similarity within the historical sample.
We found no joint exclusion of Nvidia, Microsoft and Broadcom or pre-boom estimate that settles their influence.
Repeat the same regression before 2022 and from 2022 onward, within sectors, with and without those firms.
Report each year's contribution and repeat across seeds. We found no seed or final epoch count.

## Use in this repo

**Check publication times first.** A quarter boundary cannot guarantee public access to holdings.
Issue #5258 must match N-PORT reports to first public timestamps, historical identifiers, fund mandates, closures and assets.
Rebuild ranks only after release and tune on prior quarters. Record coverage losses against CRSP before comparing results.
The manager holdings in `registry/datasets/sec-13f.yaml` cannot supply individual ETF portfolios.

**Test disclosure separately.** `registry/datasets/sec-text.yaml` dates tone and text changes at acceptance.
It lacks the paper's role labels. Compare text alone, direct ownership and embeddings on the same unheld firms.
Use the latest public 10-K at the prior month end and predict first role disclosure within two years.
As the authors note, disclosure can follow an existing activity. Freeze a second theme such as clean energy before testing transfer.

**Measure crowding directly.** Compare ownership concentration against portfolios that shuffle stocks within sector and size groups.
Follow [Lakhani and Lakhani](review-4723.md) on overlap.
The strategy map in `open_familyoffice/charts/embedding.py` compares return histories. Its clusters cannot identify common owners.
