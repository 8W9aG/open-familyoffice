# Open Source Cross-Sectional Asset Pricing

**Citation.** Andrew Y. Chen (Federal Reserve Board) and Tom Zimmermann (University of Cologne). "Open source cross-sectional asset pricing". *Critical Finance Review* 11(2), 2022, pp. 207–264. [doi.org/10.1561/104.00000112](https://doi.org/10.1561/104.00000112). The journal details come from Crossref. The project's own site cites it as volume 27, which is wrong. The open version is [FEDS working paper 2021-037](https://doi.org/10.17016/FEDS.2021.037), March 2021, first posted to SSRN in May 2020. The code is on [GitHub](https://github.com/OpenSourceAP/CrossSection), and the data on [openassetpricing.com](https://www.openassetpricing.com/), now hosted on Hugging Face. The signals are built from CRSP, Compustat, IBES, OptionMetrics and 13F data, through WRDS. The site credits the Deutsche Forschungsgemeinschaft for support.

**Status.** **Planned.** The long-short returns could be a dataset here, as benchmarks and as a check on the project's own builds (#299). `peer-review-vs-data-mining.md` uses these predictors. No code in the repo uses the data yet.

**Read.** Read on 2026-11-29 from the FEDS working paper, March 2021, 66 pages. The published version is paywalled, so its text may differ. I extracted the text and read the abstract, the introduction and Section 2 on method, in the source's own text. I also read the data site's home page, data page and FAQ, which describe the releases up to October 2026. I didn't read the results tables closely or see the figures.

## Summary

**Claim.** Open code reproduces nearly all published cross-sectional stock return predictors. Of 161 characteristics that were clearly significant in their original papers, 98% of the reproduced long-short portfolios have t-statistics above 1.96. The reproduced t-statistics track the originals, with a slope of 0.90 and an R² of 83%.

**Method.**

- **Characteristics.** 319, from earlier meta-studies, each built from the original paper's description. Annual accounting data are lagged 6 months and quarterly data one quarter, with a few exceptions. Price and exchange filters are left to the portfolio step.
- **Portfolios.** Each predictor's long-short return follows the original paper's sort and weighting, such as equal-weighted quintiles. Alternatives with other rebalancing, liquidity screens and value weights are also released, "not as closely examined".
- **Categories.** Clear predictors, likely predictors with mixed evidence, and others that were insignificant originally or are variants from Hou, Xue and Zhang (2020).
- **Releases.** Data and code are versioned, and the authors commit to an annual update.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Clearly significant in the original papers | count | 161 |
| The same, reproduced | share with t above 1.96 | 98% |
| Characteristics that fail to reproduce significance | count, of 319 | 3 |
| Mixed evidence originally | count, mean reproduced t | 44, about 2 |
| Reproduced on original t-statistics | slope, R² | 0.90, 83% |
| Decile k beats decile k − 2 | probability | about 96% |
| The October 2026 release | predictors with non-trivial revisions | 26 of 212 |

## Where the claims go beyond the evidence

**Reproduction isn't out-of-sample evidence.** The paper reproduces each original result on its original sample, with the original weighting. That shows the code is right and the papers' numbers are real. It doesn't show that the predictors still work, which is the question in `peer-review-vs-data-mining.md` and `post-publication-decay.md`.

**The original weightings favour microcaps.** Many original papers use equal weights, and the reproduction follows them. `replicating-anomalies.md` (Hou, Xue and Zhang) finds most anomalies fail with value weights and NYSE breakpoints. The paper notes that HXZ's own failure rate falls to 43.1% with equal weights and breakpoints that include NASDAQ.

**The 6-month lag is conservative, not point in time.** Annual data are lagged 6 months past the fiscal year end, and then used for 12 months. So a number can predict returns 18 months later. The FAQ says this "may not be the best nowadays". It avoids look-ahead, but it isn't the date each number became known.

**Credit.** The authors publish all code, hand-collected results from the original papers and every past release. They state their deviations from each paper. They also fixed and announced a look-ahead bug in one signal (AnnouncementReturn, October 2024).

## Use in this repo

**A dataset of predictor returns (point 1, #299).** The monthly long-short returns of about 200 predictors would give the repo many benchmark strategies at once. They would also check the project's own builds: a strategy here that rebuilds momentum should track the dataset's momentum portfolio. For a portfolio of strategies (#299), they are a large set of strategies to test the pool score on.

**Storage and the site (point 2, #330).** Fetched data stays private on the Modal Volume, as for the French library. The site shows only results derived from it (#330). So the dataset would be registered like `registry/datasets/french-library.yaml`, with its release version on each line.

**What can be rebuilt from free data (point 2).** Price-based signals, such as momentum, short-term reversal and volatility, need only daily prices, which Yahoo gives. But Yahoo has no delisted stocks, so a rebuilt cross-section would have survivorship bias. Accounting signals need annual and quarterly statements. `registry/datasets/sec-xbrl.yaml` gives them from XBRL, which starts around 2009. So a free rebuild is possible only for a short, recent sample, and only for listed stocks.

**Point in time (point 3).** The released returns aren't point in time, for two reasons:

- **The history is rebuilt each release.** The October 2026 release revised 26 of 212 predictors, mostly from bug fixes and CRSP's new format. The October 2024 release fixed a look-ahead bug. So past values change between releases.
- **The underlying data are revised too.** OptionMetrics revisions stopped some predictors at December 2022.

The fetcher would store each release as a vintage, with the release date as the time it became known, as the French library's lines do. A backtest would then use the release that existed at each date. Before 2020 there is none, so any earlier test uses data known only later.

**Terms (point 4).** The data stays private and the site shows only derived results, as above, so this needs no new decision.
