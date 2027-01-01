# Trends Research — Strategy 183, IG VoV Quad Sharpened

## Citation

Lucas Joly, INSEEC Lyon, MSc thesis and public research repository, 2026, commit cd7ec03. [Trends Research — Strategy 183, IG VoV Quad Sharpened](https://github.com/Lucas-Joly-GH/trends-research/tree/cd7ec03).

## Status

**Planned.** #5065 will test the incremental volatility signal on the registered universe.

## Read

On 2026-12-31, AI read the README, English thesis methodology and Annex 2, S183 report, signal and testing code. Proprietary NorgateData and loaders prevented replication. I did not execute third-party code.

## Summary

**Claim.** Four futures signals retain a positive historical Sharpe after a multiple-testing adjustment.

**Method.** The portfolio weights trend, carry, negative skew and volatility of volatility equally across 62 futures. It targets 20% annual volatility and waits 1,280 sessions per instrument. The performance measure subtracts 13-week bill returns.

| Setting | Finding |
| --- | --- |
| S183 report, January 1990 to January 2026 | Raw Sharpe 0.9725, BHY 0.7771 for 118 variants, deflated test z = 4.28 |
| README | 15.5% compound annual growth, 12.9% volatility, 21.6% maximum drawdown |
| Thesis Exhibit 133, January to May 2026 | Sharpe 0.44, annualised arithmetic return 7.33%, volatility 8.56%, drawdown 4.33% |

**Rules.** The [implementation](https://github.com/Lucas-Joly-GH/trends-research/blob/cd7ec03/flagship_S183/ig_strategy_183.py) splits trend equally between two components. One averages exponential moving average differences at 16/64, 32/128 and 64/256 days. The other standardises ranks of 256-day normalised returns across markets. Carry uses raw front and next contracts. Skew reverses the sign of 256-day skewness.

For volatility of volatility, take the 64-day standard deviation of rolling 21-day volatility. Divide by its 256-day mean. Invert the signal and apply the sign of the 64-day return. The pooled correlation multiplier clips reciprocal portfolio forecast volatility to one through two. It uses a 512-day exponential span and requires 256 observations.

**Execution.** The [thesis](https://github.com/Lucas-Joly-GH/trends-research/blob/cd7ec03/thesis/Memoire_EN.pdf) specifies next-open fills, daily dollar conversion and static commissions and slippage at 2026 rates. Other signals use backward-adjusted continuous series. The public files lack the mapping needed to check every roll, margin call and financing charge.

**Alternative signals.** The [library](https://github.com/Lucas-Joly-GH/trends-research/tree/cd7ec03/alpha_library) has 45 files with the single-alpha prefix. One computes correlations between strategies. A file count cannot establish 45 independent signals. Even the standalone ensemble and final trend use different speeds. See the linked implementations for the individual alternatives.

## Where the claims go beyond the evidence

**Limits.** The author acknowledges low power. Exhibit 133 counts 145 trading days from 2 January through 26 May. That is exactly 145 calendar days including weekends. Annex 2 starts on 3 January. The historical test includes 2 January. Check timestamps and overlap before annualising.

**Selection.** The [report](https://github.com/Lucas-Joly-GH/trends-research/blob/cd7ec03/thesis/S183_Final_Report.pdf) counts about 71 variants in the lineage and 118 in the correction table. The broader thesis discusses 256. These counts require a ledger. Keeping the direction overlay after inspecting its removal creates selection even with fixed lookbacks.

**Inference.** The testing code multiplies the p-value by the trial count and its harmonic sum, then converts back to Sharpe. Its deflated statistic subtracts the expected maximum standard score from the daily Sharpe divided by a skewness and kurtosis adjusted standard error. Neither step reconstructs hidden trials.

**Synthetic paths.** Thesis Exhibit 131 reports trend Sharpe of 0.457 with frozen positions and −0.470 after recomputing signals. The author cautions against inference from generated paths. This sensitivity gives no independent evidence beyond the 21-day block bootstrap.

## Use in this repo

**Application.** `registry/strategies/commodity-futures-skewness-quarterly.yaml` ranks 16 commodities over 252 days and buys four against four. Compare the extra signal with identical contracts, gross risk and execution assumptions. Count every attempted direction and window in `open_familyoffice/evaluation/trials.py`.
