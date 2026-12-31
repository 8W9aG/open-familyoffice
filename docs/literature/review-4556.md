# Auditing Collector-Generated Graduation Labels on Pump.fun — Measurement Error and Temporal Non-Generalization

## Citation

Arati Uday Kamat, independent researcher. Corrected fifth draft, [data and code archive](https://doi.org/10.5281/zenodo.20633486) version 1.5. Preprint, [arXiv 2607.02823v4](https://arxiv.org/pdf/2607.02823v4), 10 Sep 2026. [Auditing Collector-Generated Graduation Labels on Pump.fun — Measurement Error and Temporal Non-Generalization](https://arxiv.org/abs/2607.02823v4).

## Status

**planned**. #4559 needs a consistent definition of graduation across months.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the preregistration, collector state reconstruction, stability checks and limitations. It did not rerun the study or inspect every figure.

## Summary

Kamat audits a feed that polls the newest 50 tokens. A later snapshot with a true completion flag establishes the collector’s positive label. A timeout can also mean that another launch displaced the token. The author tests a locked logistic model across successive periods.

| Setting | Finding |
| --- | --- |
| 12 May to 10 June 2026 | 749,816 unique mints |
| Later completions after a gap | 42 of 43 last appeared at rank 45 or lower in the list |
| Development, 15 days | Area under the ROC curve of 0.8594 |
| Validation, 14 days | 0.4642 with 95% percentile interval 0.4112–0.5196 across 500 bootstrap replicates |
| Nine automated checks | Two passes, six failures and one indeterminate result |

## Where the claims go beyond the evidence

**The audit cannot count all missed graduations.** The 43 cases require eventual visibility. They exclude permanently missing tokens. The reconstruction uses collector observations and provides no complete chain census. Kamat explicitly limits the interpretation of timeouts.

**The ranking deteriorates.** The validation interval includes chance. Reversing the scores after seeing validation results would spend that holdout.

## Use in this repo

**Compare checks.** `docs/analyses/pumpfun.md` compares 6,000 archived launches with curve accounts. All 171 archive positives match. The chain adds two that might have completed later. This catches disagreements at the audit date but cannot recover the original completion time.

**Audit omitted launches separately.** The project samples missing transactions and estimates a 1.5% omission rate. Preserve unresolved observations and compare only labels with the same cutoff before testing prediction.
