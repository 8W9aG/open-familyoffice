# The GT-Score

## Citation

Alexander Pearson Sheppert, Capitol Technology University. [Code](https://github.com/shep-analytics/gt_score). The PDF has placeholder journal metadata. Issue #4371 identifies [Journal of Risk and Financial Management 19(1), 60](https://doi.org/10.3390/jrfm19010060). Preprint, [arXiv 2602.00080v1](https://arxiv.org/pdf/2602.00080v1), 22 Jan 2026. [The GT-Score](https://arxiv.org/abs/2602.00080v1).

## Status

**planned**. #5055 will audit selection across competing specifications.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the objective, inputs, validation, results and limitations. It did not rerun the study or inspect every figure.

## Summary

Sheppert compares profit, Sharpe, Sortino and GT objectives on daily Yahoo data. The search varies RSI thresholds, MACD periods and Bollinger lookback and width. It requires 50 trades. For standardized excess means above one, it minimizes the negative product of mean return, log z and R² divided by smoothed downside deviation. Lower z values receive penalties.

| Setting | Finding |
| --- | --- |
| 50 large S&P 500 names, 2010–24 | Four years of training, two of validation, 30-day gap, annual steps and nine splits |
| Walk-forward validation | GT return ratio 0.365 versus Sharpe 0.180. Validation returns 18.5% versus 17.1% |
| Monte Carlo, seeds 42–56 | GT test return 43.6% versus Sharpe 46.3%. Ratios 0.183 versus 0.117 |
| Random search | 25 evaluations per trial, 9,000 Monte Carlo trials |

## Where the claims go beyond the evidence

**The denominator creates much of the gain.** GT training return falls to 50.7% versus 95.2% for Sharpe in the rolling test. A larger ratio can accompany lower test profits. The author reports small effect sizes.

**Membership remains unclear.** The paper selects the largest companies without a clear historical selection date. Survivorship therefore remains possible. Overlapping windows and dependent trades weaken a Gaussian interpretation of z. The author acknowledges that limitation.

## Use in this repo

**Compare objectives inside training only.** Use the same parameter draws, costs, benchmark and historical membership. Preserve all attempts in `open_familyoffice/evaluation/trials.py`. Report net held-out returns alongside the ratio.

**Keep the verdict separate.** Like `docs/literature/minerva-score.md`, the composite needs incremental evidence before use. Whether to change the decision rule belongs to the maintainer. The search does not fix one universal entry threshold.
