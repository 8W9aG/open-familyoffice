# Comps chosen on financial ratios against industry comps, on the S&P 100 (#1976)

Jiang, Johnson and O'Cofaigh (2026) find that comps chosen on financial similarity fit valuation multiples far better than comps from the same industry ([the review](../literature/financial-vs-industry-comparables.md)). Their model is a transformer on 78 Compustat items. This study tests the simple form on what the repo has: the 5 nearest firms on seven ratios from 10-K filings, as filed by then.

## Decisions

**Financial comps fit better, and industry comps fit worse than no comps at all.** Over 67 quarter-ends from 2010-03-31 to 2026-09-30, the mean R² of financial comps is 0.225 for log P/S and 0.262 for log P/B. The mean R² of industry comps is -0.052 and -0.229. Financial comps fit better in 64 of 67 quarters for P/S and in all 67 for P/B. So the issue's step 4 is due: one strategy that holds the firms most below their comps' multiple. That needs a rule operator for comps, so it is #2533.

## The method

`scripts/comps_study.py` reads the shared local store that `scripts/backtest.py` fills. `--pull` fills it from the Modal Volume first.

- **The firms.** The tickers of `graham-defensive-count`, which include past S&P 100 members, one firm a CIK. At each calendar quarter-end, the cross-section has the S&P 100 members by `index-history` that have a close and the 10-K values below. It leaves out financial firms (SIC 6000 to 6999), as the paper does. 118 firms qualify at least once. A cross-section has 56 to 81 firms for P/S, 72 on average, and 46 to 67 for P/B, 61 on average.
- **The ratios.** Revenue, operating income, net income, operating cash flow, equity and long-term debt, each over assets, and revenue growth over the year before. Each is the value of the newest fiscal year known by the quarter-end, in its newest vintage then (`sec-xbrl`'s `known`). A value older than about 15 months is not used. The study standardises each ratio across the cross-section and clips it at ±3. A missing ratio gets the cross-section's mean. Long-term debt is missing in 23% of the firm-quarters, operating income in 20% and equity in 9%. The others are missing in 2% or fewer.
- **The multiples.** Market cap is the 10-K's weighted-average diluted shares times the close on the quarter-end, both on the share basis of today. The cover page's count (`shares_outstanding`) takes their place when the diluted count is below one million, because some filers tag it in millions (#2532). The cover page's count is not the first choice because `sec-xbrl` keeps one share class of it, which halves a firm such as Alphabet. Market caps match known values: Apple USD 2.33 trillion and NVIDIA USD 323 billion at 2020-12-31, Tesla USD 625 billion across its 2020 split. y is log(market cap / revenue) or log(market cap / equity). A firm with equity of zero or less has no P/B.
- **The comps.** Each firm's estimate ŷ is the mean of its comps' y, and the firm is never its own comp.
  - **Financial:** the 5 nearest firms by Euclidean distance on the standardised ratios. The issue fixed K = 5 in advance, and the study tried no other K.
  - **Industry:** every other firm with the same two-digit SIC code. With none, the firms of the same SIC division. The SIC code is today's, from EDGAR's submissions file, not the code at the quarter-end.
  - **Random:** 5 random other firms, the mean R² of 200 draws. The paper has no such null.
  - **All:** the mean of every other firm.
- **The fit**, the paper's Eq. 2: R² = 1 − Σ(y − ŷ)² / Σ(y − ȳ)² in each quarter, and the mean over the quarters.

The quarters and the firms with their SIC codes are in [financial-comps.jsonl](financial-comps.jsonl).

## The results

| Comps | P/S, mean R² | P/S, median | P/B, mean R² | P/B, median |
| --- | --- | --- | --- | --- |
| Financial, 5 nearest | 0.225 | 0.174 | 0.262 | 0.285 |
| Industry, SIC | -0.052 | -0.128 | -0.229 | -0.222 |
| 5 random firms | -0.216 | -0.216 | -0.219 | -0.218 |
| All other firms | -0.029 | -0.029 | -0.034 | -0.033 |

- **Both halves agree.** For P/S, the mean R² of financial comps is 0.184 in 2010 to 2017 and 0.263 in 2018 to 2026. For P/B, it is 0.236 and 0.285. Industry comps stay below zero in both halves.
- **Where industry comps win.** For P/S, only in 2015-03-31, 2015-09-30 and 2015-12-31. For P/B, in no quarter.
- **Financial comps cross industries.** 15% of the financial comps for P/S share the target's two-digit SIC group, and 15% for P/B, against 7% for a random other firm. The paper finds 11% against 3%, with GICS.

## What the results mean

The paper's ranking holds on a much smaller universe and a much simpler model. Its levels don't. The paper's Forma-Comps reaches 68.8% and its industry-with-profitability comps 32.5%, both on about 1,400 firms held out. Here 5 nearest neighbours on seven ratios reach about 25%. The universe of 60 to 80 large firms has fewer close comps, and the ratios are far fewer than 78 items.

Industry comps do worse than the mean of all firms. In the S&P 100 a two-digit SIC group often has one to three other firms, and their mean is as noisy as 5 random firms. The paper's industry median comps reach 14.7%, with many more firms in each GICS industry.

**Limits.** Today's SIC code stands for the code at each date. The universe has the survivorship bias of `graham-defensive-count`'s tickers. XOM is out of every cross-section, because its registry CIK has no filings before July 2026 (#2531). The R² is in sample in one way. The study standardises the ratios over the same cross-section whose multiples they fit. But no multiple enters a firm's own estimate. The study fits multiples. It doesn't test whether the gap predicts returns. #2533 does that, as one strategy and one trial: `financial-comps-sp100`, with the `comps` rule operator, which takes `standardised` and `nearest` from the same module as this study. Its Sharpe ratio is 0.53, against 0.96 for buy and hold of the universe. It loads on value (HML 0.32) and against momentum (-0.36), with no alpha.
