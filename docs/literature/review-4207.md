# How Far Down the Backtest Leaderboard Should You Trust? Search Width, Reporting Bias, and Decision Quality

## Citation

Haochuan Wang, Preprints.org 202610.1262 v1, 14 October 2026, preprint. [How Far Down the Backtest Leaderboard Should You Trust? Search Width, Reporting Bias, and Decision Quality](https://www.preprints.org/manuscript/202610.1262).

## Status

**Not applicable.** The draw process does not sample a fixed pool uniformly.

## Read

On 2026-12-31, AI read the HTML abstract, rank argument and test plan. I did not rerun the code.

## Summary

**Claim.** A wider search can increase selection bias while improving the net result of the selected strategy.

**Method.** For a random subset of a fixed pool, weight each held-out payoff by the chance its rank wins the subset. The tests delay orders one day and charge spreads.

| Setting | Finding |
| --- | --- |
| 652 mechanical signals | US mega-caps in 2010–25 and industry and size/value portfolios in 1970–25 |
| Diversified panels | Wider searches favour cheaper slow momentum. No width reliably earns positive net returns |

## Where the claims go beyond the evidence

**Limits.** Researchers adapt later candidates to earlier results. Uniform sampling from a fixed pool cannot capture that dependence. A proposed sealed test supplies no result yet.

## Use in this repo

**Application.** Keep the trial count and deflated Sharpe calculation. An audit could freeze `backtests/` by horizon, rank on training data and report every rank on a fresh period. Final verdicts alone cannot reconstruct that experiment.
