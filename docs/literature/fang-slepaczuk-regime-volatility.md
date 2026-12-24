# Volatility Forecasting and Return Prediction under Market Regimes

**Citation.** Xinyue Fang and Robert Ślepaczuk (corresponding author), Quantitative Finance Research Group, Faculty of Economic Sciences, University of Warsaw. "Volatility Forecasting and Return Prediction under Market Regimes: Evidence from High-Frequency Chinese Equity Data." arXiv:2606.09478v1 (q-fin.TR), submitted 8 June 2026, 41 pages, CC BY-NC-ND 4.0. [arxiv.org/abs/2606.09478](https://arxiv.org/abs/2606.09478). Preprint, no venue given. The paper says that its replication code is in "the accompanying GitHub repository", but it gives no URL, and the arXiv page links no code. The CSI 300 intraday data come from the Wind terminal and the authors can't redistribute them. The text has no funding, competing-interest or AI-tool disclosure.

**Mismatches.** The paper names five benchmarks, among them a volatility-managed buy-and-hold and two regime-only rules, but gives no rule for any of them. The low-volatility gate multiplies the signal by κ in high-volatility periods, but the text gives no value for κ. Table 7 prints bootstrap intervals with no stated level. The feature list has an "OPEN p_t" term that the paper doesn't define.

**Status.** **Planned.** #1532 will add a past-only regime model to the spec grammar and test it against the volatility target of #1429. This paper is one of the three regime sources that #1532 names, and *Use in this repo* gives its implications for that study.

**Read.** Read on 2026-12-08 through a `web-fetch` subagent, from the arXiv abstract page and the v1 HTML. The subagent fetched the HTML again at four offsets for the source's own text. That text covers Sections 1 to 7, Tables 1 to 21, the data and code statement and the references. It saw the 16 figures only through their captions. It did not fetch the PDF. The text refers to an appendix of hyperparameter choices, which the HTML doesn't contain. A model read the paper for me. I took every number below from its copy of the tables.

## Summary

**Claim.** A two-state Markov-switching GJR-GARCH on HARQ residuals gives a filtered high-volatility probability. Added to HARQ, it improves one-day volatility forecasts on the CSI 300. Return forecasts from XGBoost are weak alone. A strategy that combines them with volatility scaling, low-volatility gating and turnover controls cuts drawdowns against buy-and-hold after 5 bp costs.

**Method.**

- **Data.** CSI 300 index, 5-minute prices from Wind, 8 April 2005 to 31 May 2023, trading sessions only. Daily realised variance (RV) is the sum of squared 5-minute returns. Realised quarticity (RQ) and a signed jump come from the same series. The volatility target is log RV.
- **Stage 1, volatility.** HARQ regresses log RV on its lag, its 5-day and 22-day means, and log RQ. The authors fit a two-state Markov-switching GJR-GARCH with Student-t errors (MSGARCH, Ardia et al. 2019) to the HARQ residuals. The high-volatility state is the one with the larger probability-weighted conditional volatility in each window. The model uses only the filtered probabilities p_t. The regime model adds γ·p_t to HARQ. Variants use a hard indicator D_t or an interaction.
- **Stage 2, returns.** XGBoost predicts the next day's return from 12 features: the stage-1 forecast, lags of RV and returns, RQ, the jump, p_t and its lags. Validation correlation chooses one of four settings. The paper states no seed.
- **Windows.** Expanding window, one step ahead. The default refit is every 3 months. Refits at 1 and 6 months are robustness checks. The volatility test runs 21 August 2013 to 29 May 2023 (N = 2,326). The return test runs 17 December 2014 to 26 May 2023 (N = 2,004).
- **Strategy, "Low-vol Gated Weekly Signal×Risk".** The signal is s_t = r̂_{t+1} / σ̂_{t+1}. If p_t > 0.5, the gate multiplies the signal by κ ∈ [0, 1]. A threshold sets to zero each signal below the walk-forward 60th percentile of |s|. A walk-forward constant scales the mean absolute weight to about 0.5, and a clip holds each weight within ±0.6. Rebalancing is weekly, with a no-trade band of 0.02. The cost is 5 bp one way, with checks from 0 to 15 bp. The strategy can go short.
- **Tests.** For volatility: MSE, QLIKE and LMAE on log RV, Mincer–Zarnowitz regressions, and Diebold–Mariano (DM) tests, also split by volatility level. For the strategy: Sharpe ratio with no risk-free rate, Sortino, maximum drawdown and break-even cost. A circular block bootstrap (block 20) tests Sharpe ratios and their differences. White's Reality Check and Hansen's SPA test the choice of configuration.

**Findings, as the source reports them.**

Volatility forecasts (Tables 2, 4 and 11):

| Setting | Baseline HARQ | HARQ + p_t |
| --- | --- | --- |
| Main window, N = 2,326: MSE / QLIKE / LMAE (log RV) | 0.2799 / 0.1710 / 0.4105 | 0.2673 / 0.1623 / 0.4027 |
| Mincer–Zarnowitz R² | 0.5215 | 0.5398 |
| QLIKE DM, top 25% of RV days (N = 582) | — | gain 0.0221, p = 0.0195 |
| QLIKE DM, below the median RV (N = 1,163) | — | gain 0.0023, p = 0.0824 |
| Common window, N = 2,269, QLIKE at 1M / 3M / 6M refits | 0.1731 / 0.1731 / 0.1731 | 0.1648 / 0.1641 / 0.1640 |
| DM p at 1M / 3M / 6M refits | — | 0.0013 / 0.0007 / 0.0008 |

Return forecasts (Table 5, 3-month refits): correlation 0.0449 and hit ratio 53.49% over the full sample (N = 2,004). In low-volatility periods (p_t ≤ 0.5, N = 1,620) the correlation is 0.0638 (HAC p = 0.0013). In high-volatility periods (N = 384) it is −0.0617 (p = 0.1928).

Strategies, net of 5 bp, 17 December 2014 to 26 May 2023 (Tables 6 and 7):

| Strategy | Annual return | Volatility | Max drawdown | Sharpe | Bootstrap p (Sharpe ≤ 0) |
| --- | --- | --- | --- | --- | --- |
| Buy-and-hold | −1.11% | 23.38% | −50.60% | −0.047 | 0.413 |
| Volatility-managed buy-and-hold, weekly | −0.44% | 10.04% | −24.94% | −0.043 | 0.482 |
| Regime-only long-flat | −2.25% | 10.69% | −34.55% | −0.210 | 0.679 |
| Regime-only long-short | −4.75% | 11.69% | −45.49% | −0.407 | 0.846 |
| Momentum, weekly | 2.13% | 11.68% | −26.71% | 0.182 | 0.225 |
| Low-vol gated Signal×Risk | 1.93% | 7.56% | −14.52% | 0.255 | 0.182 |

The gated strategy is flat 66.77% of the time. Checks of the gated strategy, on the main window unless the row says otherwise:

| Setting | Sharpe, net of 5 bp | Note |
| --- | --- | --- |
| Without the regime features ("No Regime", Table 17) | 0.180 | difference 0.075, p = 0.41 (Table 18) |
| Without the volatility forecast (Table 17) | 0.090 | difference 0.165, p = 0.28 |
| Volatility-only, weight ∝ 1/σ̂, same pipeline (Table 19) | −0.073 | |
| Return-only, s = r̂ (Table 19) | 0.086 | |
| Naive Signal×Risk, no gate, band or weekly rebalance (Table 21) | 0.176 | 0.444 gross, turnover 0.2649 |
| Common window, N = 1,947, 3M / 1M / 6M refits (Table 13) | 0.226 / −0.378 / −0.634 | break-even 8.96 bp at 3M |
| Common window, 3M, at 0 / 10 bp (Table 14) | 0.518 / −0.059 | |
| Reality Check / SPA over 3 refit frequencies (Table 15) | p = 0.4636 / 0.3948 | about 0.50 over the q × b grid |

## Where the claims go beyond the evidence

**The regime forecast beats one baseline at one horizon.** The only competitor is HARQ. There is no plain HAR, no GARCH and no forecast from the switching model alone. Every forecast is one day ahead, so the paper says nothing about the weekly or monthly horizons at which a strategy rebalances.

**The trading result isn't significant.** The gated strategy's Sharpe ratio of 0.255 has a bootstrap p of 0.182. No ablation difference is significant. The Reality Check and SPA p-values are 0.46 and 0.39. The paper itself calls the 3-month choice "economically suggestive rather than statistically definitive".

**The result depends on the refit frequency.** Volatility forecasts are nearly the same at 1, 3 and 6 months. The strategy's Sharpe ratio is 0.226 at 3 months, but −0.378 at 1 month and −0.634 at 6 months. One of three settings works, and the paper reports that setting as the main result.

**The benchmarks have no rules.** The volatility-managed buy-and-hold and the regime-only rules are the comparisons that matter most, but the paper doesn't define them. A reader can't tell their target volatility, their threshold or their rebalancing.

**One index in a falling sample.** Buy-and-hold lost 1.11% a year over the test. Any rule that is often flat looks good against it. The paper gives no random-signal or exposure-matched benchmark. China's limits on short sales may bind more than the model assumes, and the authors say so.

**Code promised but not linked, and κ and the seed not stated.** The replication files have no URL. The gate's κ and the XGBoost seed are not in the text.

**Credit.** The authors use filtered probabilities only, refit on an expanding window and state their baseline settings before the robustness checks. They run a block bootstrap, the Reality Check and SPA, and report the strategy's failures at other refit frequencies. They state the limits of 5-minute RV, of the generated regressor and of the cost model.

## Use in this repo

**The regime design matches the repo's.** `open_familyoffice/evaluation/conditions.py` refits every `REFIT = 63` trading days on an expanding window and reads filtered probabilities only. `econometrics.regimes` does the same for Markov switching. The paper's 3-month refit is the same as `REFIT`. Its model has two states, and `conditions.STATES` is 4. The paper's regime comes from the asset's own volatility. The study in #1532 uses FRED `VIXCLS` and `T10Y2Y` levels instead.

**Implication 1 for #1532: don't expect B or C to beat D on forecast accuracy.** The regime term improves one-day QLIKE by about 5% (0.1710 to 0.1623) against HARQ. Most of the gain is on the most volatile days. A volatility target (#1429) already cuts exposure on those days. So variant C, scaled by `calm(markov)`, should track variant D closely. The regime is unlikely to add much to the volatility forecast that D already uses.

**Implication 2: the hard gate is the weakest variant.** The paper's regime-only long-flat rule is close to #1532's variant B on buy-and-hold. Its Sharpe ratio is −0.210, against −0.043 for the volatility-managed buy-and-hold, which is close to variant D. B loses to D there, although the two rules are not defined. Keep B, but write this expectation on #1532 before the run.

**Implication 3: the regime helped as a conditioner of a signal, not of exposure.** The gated strategy gained because the return forecast works in calm periods (correlation 0.064) and fails in volatile ones (−0.062). Volatility-only sizing in the same pipeline lost (Sharpe −0.073). So the study should ask whether a strategy's own signal is better in calm conditions. Add a variant E: D's volatility target, then scaled by `calm(markov)`. E against D tests directly what the regime adds to D. Also report each strategy's hit rate by condition from the stress table.

**Implication 4: hold the frequency fixed, and count it.** Volatility forecasts were stable across refit frequencies, but trading results changed sign. Keep `REFIT = 63` and don't search over it. Use the same rebalancing and the same no-trade buffer (#1429, step 3) in B, C, D and E. In the paper, 5 bp costs cut the naive rule's Sharpe ratio by 0.268 (Table 21). With weekly rebalancing, the threshold and the band, they cut it by 0.086 (Table 19). So a buffer in only one variant would decide the result.

**Implication 5: judge on a paired Sharpe difference, not on point values.** Every Sharpe difference in the paper is within noise, over about 8.5 years of daily data. `papers/volatility-managed-spy/` found the same on SPY. Capped volatility scaling raised excess Sharpe from 0.56 to between 0.61 and 0.66, each ± 0.17, and 11 of 12 variants trailed an exposure-matched SPY. #1532 should test B − D and C − D with the paired test of [`sharpe-ratio-difference-test.md`](sharpe-ratio-difference-test.md). It should also deflate over all variants and add an exposure-matched benchmark.

**Implication 6: drop a long-short regime variant, and check overlap before the run.** The regime-only long-short rule was the worst rule in the paper (Sharpe −0.407), so #1532 shouldn't add a short leg. `calm(markov)` on `VIXCLS` may be almost the inverse of D's volatility forecast. #1532 should report their correlation first. If the correlation is near 1, C and D are one trial, and only E is a real test.

**What can't be copied.** The repo has no free intraday data, so it can't compute 5-minute RV or RQ. HARQ needs both. A daily HAR on a range proxy is the nearest form, as in [`corsi-har-rv.md`](corsi-har-rv.md). The XGBoost return stage is a search over many free choices with a correlation of 0.045. It shouldn't become a strategy here. No new issue: the six implications go to #1532 as a comment.
