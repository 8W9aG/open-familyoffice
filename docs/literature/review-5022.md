# The Anticipated Jump Risk Premium

## Citation

Rodrigo Hizmeri (Liverpool), Alexandros Kostakis (Liverpool and Manchester) and Lucio Sarno (Cambridge and CEPR). Written 1 December 2026 and posted 12 December. No specific grant or competing interest reported. [Author’s research page](https://rodrigohizmeri.com/research/). [SSRN preprint](https://doi.org/10.2139/ssrn.7774939). [The Anticipated Jump Risk Premium](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7774939).

## Status

**planned**. #5057 will separate jump-risk forecasts from short-term reversals.

## Read

On 2026-12-31, AI read the author’s abstract, Crossref abstract and SSRN citation. SSRN blocked the full paper. This provisional assessment cannot check the estimator, trade time or portfolio tables.

## Summary

The authors derive anticipated jump risk from S&P 500 index options with one day left. They relate changes to current and next-day excess market returns. They report robustness to the pandemic, scheduled macro announcements and weekday effects.

| Setting | Finding |
| --- | --- |
| Largest quarter of changes | The next trading days account for the full sample equity premium |
| Following those changes | Mean daily excess return of 22.4 basis points, t statistic 3.67 |

## Where the claims go beyond the evidence

**The sign matters.** The abstract does not specify whether the ranking uses signed changes or absolute shifts. A concentration in increases after losses could reflect reversal. The sample dates, threshold estimation window and error adjustment remain unverified.

**Timing matters.** Same-day explanatory power provides no executable entry. The abstract does not establish performance after switching costs and taxes.

## Use in this repo

**Check chain coverage.** `registry/datasets/optionsdx.yaml` covers end-of-day SPX chains roughly from 2010 through 2023. Count days with usable one-day expiries first. A volatility index cannot replace a jump measure without validation.

**Test competing explanations.** Obtain the original definition first. Freeze an expanding threshold and separate rises from falls. Match dates on preceding index returns, volatility and announcements. Compare SPY after costs with continuous exposure and preserve a later holdout.
