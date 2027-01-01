# Persistent Mispricing and the Beta Anomaly

## Citation

Baris Ince (Goethe and Bilkent) and Christian Schlag (Goethe and SAFE), 15 December 2026. [SSRN preprint](https://doi.org/10.2139/ssrn.7828261). [Persistent Mispricing and the Beta Anomaly](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7828261).

## Status

**planned**. #5056 will test financing controls before attributing returns to a beta signal.

## Read

On 2026-12-31, AI read the supplied SSRN PDF’s data definitions, sentiment splits, portfolio results and robustness discussion. It did not rebuild CRSP histories.

## Summary

The authors study US common stocks at $5 or above, excluding utilities and financial firms. They sum current and lagged market slopes over 60 months with at least 36 observations. They compare extreme beta portfolios across sentiment states. Opportunistic equity issuance explains more of the difference than growth-related issuance.

| Setting | Finding |
| --- | --- |
| January 1968 through December 2022 | Baker–Wurgler median −0.05. Of 330 high months, 197 complete a run of at least 18 and 133 do not |
| High minus low beta, monthly three-factor alpha | −1.09% after persistent high sentiment versus −0.05% after shorter runs |
| Fixed groups around persistent episodes | +1.35% monthly before formation over 18 months and −0.62% over the following 36 months |
| Sensitivity | Runs of 12, 22 and 24 months |

## Where the claims go beyond the evidence

**The state uses hindsight.** The median and 85th percentile use the full history. An expanding threshold cannot fix a principal component whose weights use later observations. Consecutive months in one episode also share information.

**Shorting can be costly.** Optimistic months can coincide with expensive borrow and large interim gains in the short leg. Factor-adjusted spreads cannot establish tradable profits.

## Use in this repo

**Rebuild the state prospectively.** Estimate component weights and thresholds from earlier releases only. Compare an 18-month indicator with lagged issuance from `registry/datasets/sec-xbrl.yaml`. Share growth alone cannot isolate opportunistic issuance.

**Keep competing explanations.** Compare `docs/literature/betting-against-beta.md` and `docs/literature/betting-against-betting-against-beta.md`. Hold capitalization, weighting and borrow rules fixed across states. Preserve dates after December 2022 for evaluation.
