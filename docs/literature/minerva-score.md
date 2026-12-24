# The MinervaScore as a Statistical Robustness Grade

**Citation.** Maria Laura Santoni, Vincent Jouanne and Matthew L. Scullin (Minerva, Minerva1.com). "Equity Strategy Backtesting: Luck or Edge? The MinervaScore as a Statistical Robustness Grade". arXiv 2608.23808 [q-fin.ST], v2, 26 August 2026 (v1: 24 August 2026). [arxiv.org/abs/2608.23808](https://arxiv.org/abs/2608.23808). Preprint, no venue given. The abstract page lists full first names, while the body uses initials. All three authors work at Minerva, whose commercial platform runs the score. The Reproducibility section cites scripts, a repository and a frozen commit, but gives no URL. Neither the abstract nor the body gives a funding statement, conflict-of-interest section or AI disclosure.

**Status.** **Not applicable.** The repo keeps separate named verdict checks instead of one composite grade. In the paper's own validation, corrected DSR alone ties or beats the composite grade, and the real-market study finds no predictive power.

**Read.** Read on 2026-12-01, through a reading agent, from the arXiv abstract page and full HTML of v2 in five contiguous passes. Every section from the abstract through Section 10, Reproducibility and References came back verbatim. Figures 1 to 6 are images, so the agent read their captions and body text only. The PDF and unlinked external scripts were not fetched.

## Summary

**Claim.** Combining five backtest validation checks into one correlation-adjusted, verdict-consistent 0–100 grade preserves strict pass/fail certification while ranking failing and passing strategies smoothly.

**Method.**

- **Search pipeline:** A genetic algorithm (population 50, 20 generations, crossover 0.7, mutation 0.1) tunes strategy parameters inside Combinatorial Purged Cross-Validation (CPCV). MinervaScore runs once after selection and never enters the search objective.
- **Five gates and the Seal:** A strategy earns the binary Robustness Seal only when all five pass at once:
  - Deflated Sharpe Ratio (DSR, Bailey & López de Prado 2014) at least 0.95, with i.i.d. Mertens moments, decorrelated effective trial count and Lo's null sampling variance $1/\mathrm{years}$.
  - Probability of Backtest Overfitting (PBO, CSCV) at most 0.50.
  - Hansen's Superior Predictive Ability (SPA, circular-block bootstrap) p-value at most 0.10.
  - History length $T$ at least Minimum Track Record Length (MinTRL, Bailey & López de Prado 2012) at $\alpha = 0.05$.
  - A Minerva regime-stability metric $\rho$ at least 0.60, combining positive-window share (0.5), window Sharpe dispersion (0.3) and logistic minimum Sharpe (0.2).
- **Evidence floor:** A separate "insufficient evidence" flag catches too few trades, candidates or windows without entering the score. The paper omits its numeric cutoffs.
- **Margins and aggregation:** DSR uses its unbounded pre-$\Phi$ z-statistic $u$ (failing closed when $u$ is absent). PBO, SPA and $\rho$ use clamped logits ($\varepsilon = 10^{-6}$). MinTRL uses $\tanh$. A correlation-adjusted weighted sum $S = w^\top z / \sqrt{w^\top \Sigma_{\mathrm{eff}} w}$ with weights $(0.35, 0.25, 0.20, 0.10, 0.10)$ maps through $r = \Phi(S - 0.5)$.
- **Two-band output:** Failing rows map via their empirical CDF into 0–79, and Sealed rows map linearly into 80–100. Thus the shown score is at least 80 if and only if all five gates pass.
- **Calibration and tests:** The authors calibrate $\sigma_k$ and $\Sigma_{\mathrm{eff}}$ on 359,062 production rows (536 runs, 516 winners). They test the score on synthetic ground-truth searches ($n = 2,000$, 50% pure noise, $T = 1,260$ daily bars). They also run a pre-registered US equity study on 352 S&P 500 and MidCap 400 tickers. It uses 5-minute bars (2016–2018 in-sample, 2018–2020 out-of-sample) with Bollinger and Kalman models.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Production Seal rate | 359,062 rows / 536 runs | 3,848 rows (1.07%), concentrated in 6 daily runs |
| Run-winner Seal rate | 516 run winners | 1 winner (0.2%), 88% score 50 or higher |
| Synthetic genuine-edge AUROC | MinervaScore / DSR alone / GT-Score proxy / gates count ($n = 2,000$) | 0.9890 / 0.9880 / 0.9860 / 0.9597 |
| Synthetic OOS survival AUROC ($\mathrm{SR} > 0.5$) | Same four scorers | 0.863 / 0.862 / 0.862 / 0.850 |
| Worst-case AUROC regret | $3 \times 2$ difficulty grid ($n = 1,000$/cell) | DSR 0.009, MinervaScore 0.021, GT-Score 0.071, gates 0.138 |
| Synthetic probability calibration | Headline cell, raw score $r$ | Expected Calibration Error 0.174 |
| Synthetic DSR null-variance correction | Lo $1/\mathrm{years}$ vs constant $\mathrm{Var} = 1$ | DSR AUROC 0.9735 to 0.9880, genuine TPR 1% to 41% |
| Synthetic sibling-variance ablation | Per-family empirical variance fallback | AUROC collapses from 0.96 to 0.50 |
| Pre-registered real-market correlation | Pooled $n = 352$ (locked pre-correction score) | Spearman $\rho_s = 0.013$, 95% CI $[-0.094, 0.121]$, $p = 0.40$ |
| Pre-registered real-market AUROC | $\mathrm{Sharpe}_{\mathrm{OOS}} > 0$, 0/352 Sealed | 0.496 (median OOS Sharpe $-0.15$, 45% positive) |
| Post-hoc re-scoring with corrected DSR | $n = 340$ subset | $\rho_s = 0.011$, $p = 0.42$, AUROC 0.503 |
| Realized gate shares vs nominal weights | Population mean abs share / ceiling share | DSR 76.9% / 32.7% (weight 0.35), regime $\rho$ 7.6% / 39.2% (weight 0.10) |
| Boundary sensitivity (E4) | Tightening all 5 thresholds by $0.05\sigma_k$ | Flips 311 of 3,848 Sealed rows (8.1%) |

## Where the claims go beyond the evidence

**No real-market predictive power.** The pre-registered equity study produces a null ($\rho_s = 0.013$, $p = 0.40$, AUROC 0.496). Post-hoc re-scoring with the corrected DSR leaves it null ($\rho_s = 0.011$, $p = 0.42$). The authors report this honestly and note that the sample had few real edges. Still, the paper shows no evidence that the score ranks real strategies out of sample.

**Corrected DSR alone matches or beats the composite.** In the synthetic benchmark, DSR alone ties MinervaScore on genuine-edge AUROC (0.9880 against 0.9890, a 0.0010 gap). DSR alone also beats it on worst-case regret (0.009 against 0.021). The composite adds no proven discrimination over its strongest single gate.

**One grade hides which gate failed and distorts weights.** Collapsing five margins into one number hides diagnostic detail. Eighteen Seal-failing rows reach raw $r \ge 0.90$ yet sit below 80 with no sign of which gate failed. Realized influence departs sharply from nominal weights. DSR drives 76.9% of population variation on a 0.35 weight, while the ad-hoc regime score $\rho$ drives 39.2% of the ceiling on a 0.10 weight.

**Ad-hoc regime gate and untested qualitative choices.** The regime metric $\rho$ sets three sub-weights (0.5, 0.3, 0.2), a scale $\sigma_{\mathrm{ref}} = 2$ and a 0.60 cutoff by hand. Yet the synthetic environment draws stationary returns with no regime shifts. The authors leave out the evidence-floor cutoffs and platform fee numbers. One could test those weights and cutoffs with proper scoring rules or forward paper-trading outcomes.

**Survivorship in the real-market universe.** Section 7.3 explains that the 2016–2020 study started from current S&P 500 and S&P 400 constituent lists and dropped tickers with under 90% history coverage. That omits historical delistings and creates survivorship bias without naming it as such.

**Missing public code, commercial affiliation and minor mismatches.** All authors work at Minerva, and the paper links no public repository despite citing "a released script" and "the repository". Minor figures vary across sections. Table 2 gives the Sealed raw range as 0.3915–0.9999, Section 5 gives 0.39–0.9998 and Section 8.4 gives 0.391–0.9998. Also, 536 runs yield 516 winners without explaining the 20-run gap.

**Credit.** The authors pre-registered the equity study, reported the null result openly and rejected a score-inflating variance fallback via synthetic ground-truth testing. Their warning on adaptive querying (Section 9.2) and their E5 check comparing nominal and realized weights are strong audit practices.

## Use in this repo

**Keep separate checks instead of one grade.** Issue #467 asks whether one composite grade loses information that the verdict keeps. This paper shows that it does. `open_familyoffice/evaluation/verdict.py` (`PROTOCOL_VERSION = 4`) runs five separate named checks. They check the look-ahead oracle, DSR at 0.95, StepM on alpha at 10% FWER, positive excess after costs and tax, and exposure at least 1%. It reports PBO (`open_familyoffice/evaluation/stats/overfitting.py`) and MinTRL (`open_familyoffice/evaluation/stats/metrics.py`, `open_familyoffice/site/tearsheet.py`) beside the verdict without collapsing them. Keeping separate checks lets the strategy page (#960) show exactly why a strategy failed. It also avoids opaque weight distortion and gives up no discrimination over DSR alone.

**Where the repo already goes further.** The paper's DSR uses i.i.d. Mertens moments without serial correlation, treats StepM as an audit field only, omits tax and discloses no transaction-cost numbers. This repo enforces studentized StepM with Newey–West HAC errors (`open_familyoffice/evaluation/stats/selection.py`), models broker fees, spreads and tax (`docs/soundness.md`) and uses a planted look-ahead oracle in every run.

**Synthetic ground-truth testing supports #485.** The paper's strongest tool is its synthetic search benchmark with known noise and signal arms (Section 6), which caught a variance-collapse bug before release. That backs #485, which runs a strategy's search on noise as a placebo beside DSR's expected maximum.

**Pre-$\Phi$ DSR boundary collapse.** The paper documents that 60% to 95% of raw DSR values equal floating-point 0.0 because $\Phi(u)$ saturates in the left tail. `open_familyoffice/evaluation/stats/metrics.py` (`psr_from`, `dsr`) returns $\Phi(u)$ only. Because this repo does not rank rejected strategies by a composite score, the verdict boundary at 0.95 stays unaffected. A reader comparing weak runs sees `sharpe` and `sharpe, excess` instead of a clamped zero.

**Question for the maintainer: DSR's trial-variance floor.** Section 6.6 replaces Lo's null sampling variance ($1/T$ per period) with empirical variance across sibling trials. That change collapsed synthetic AUROC from 0.96 to 0.50 when trials clustered closely. In `open_familyoffice/autoeval.py` (`trials_before`), `metrics.expected_max` receives the empirical variance of the family's ledger Sharpe ratios (`statistics.variance(ratios)`). When a family has only a few closely related variants, that variance can fall below $1/T$ and under-deflate DSR. Flooring DSR's variance at $1/T$ (or adopting the 2026 DSR form in `docs/soundness.md`) would change the decision rule and bump `PROTOCOL_VERSION`. So it stays a question for the maintainer.
