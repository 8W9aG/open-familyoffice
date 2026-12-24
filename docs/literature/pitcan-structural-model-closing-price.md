# Does a Structural Model Add Anything to the Closing Price?

**Citation.** Yannik Pitcan (no affiliation given, email `pitcany@gmail.com`). "Does a Structural Model Add Anything to the Closing Price? Calibrated forecasting, incremental information, and match leverage in the Italian Serie A". Preprint, no venue given. `arXiv:2608.11505v1`, submitted 11 August 2026. [arxiv.org/abs/2608.11505](https://arxiv.org/abs/2608.11505). Code and pipeline: [github.com/pitcany/seriea-leverage](https://github.com/pitcany/seriea-leverage) (checked HTTP 200 on 2026-12-15). Match data come from [football-data.co.uk](https://www.football-data.co.uk/data.php). The paper gives no funding or tool disclosure. Section 10 notes independent adversarial audits of four pipeline components. The issue's citation matches the arXiv record.

**Status.** **Planned.** #3067 adds the paper's out-of-sample logarithmic opinion-pool weight and Ranked Probability Score (RPS) to `open_familyoffice/evaluation/stats/scoring.py` and `open_familyoffice/betting/betting_checks.py`. The repo already implements Shin de-vigging (`open_familyoffice/betting/odds.py`), a Dixon–Coles strategy (`dixon-coles-football`), and proper scoring against closing odds (`open_familyoffice/evaluation/stats/scoring.py`). It does not yet test whether a model adds incremental information to the closing price.

**Read.** Read on 2026-12-15 from the arXiv abstract page and the full arXiv HTML (`arxiv.org/html/2608.11505`), 16 pages in the PDF. I downloaded both pages locally. I read the abstract, Sections 1 to 11, Tables 1 to 5, Equations 1 to 10, and the references in the source's own text. I saw Figures 1 to 5 only as their captions, so I report no number read from a figure. I did not inspect the PDF or the GitHub repository's code.

## Summary

**Claim.** Accuracy against uniform guessing is the wrong test for football models. The right test is the out-of-sample weight a model earns in a logarithmic opinion pool with the margin-free closing price. Over nineteen Italian Serie A seasons, both a Dixon–Coles goals model and a shots-on-target variant earn weight 0.000 against Pinnacle's closing line. The structural model is better calibrated than the market on home wins, so its use lies in season aggregation such as match leverage.

**Method.**

- **Data (Section 4).** Nineteen complete Serie A seasons (2007–08 to 2025–26, 7,220 matches) from `football-data.co.uk`, with scores, shots, shots on target, corners, and odds. Bet365 opening odds cover all seasons. Pinnacle opening and closing odds start in 2012–13. The benchmark uses Pinnacle closing odds where available.
- **Margin removal (Section 5.1).** Decimal odds $o_1, \dots, o_k$ give inverse odds $\pi_i = 1/o_i$ and book sum $\Pi = \sum_j \pi_j$. Shin (1993) implied probabilities satisfy $p_i(z) = (\sqrt{z^2 + 4(1-z)\pi_i^2/\Pi} - z) / (2(1-z))$ with $\sum_i p_i(z) = 1$, solved by bisection. Across 17,479 complete books, fitted $z$ has median 0.017 and maximum 0.061.
- **Goals model (Section 5.2).** Dixon and Coles (1997) bivariate Poisson with club attack $\alpha_j$, defence $\delta_j$, home advantage $\gamma$, and low-score correction $\tau_\rho$ on $(0,0)$, $(0,1)$, $(1,0)$, and $(1,1)$. Identifiability imposes $\sum_j \alpha_j = 0$. Unseen clubs take the exposure-weighted league mean. Matches receive exponential age weights $w(\Delta t) = \exp(-\xi \Delta t)$ with $\Delta t$ in days. L-BFGS-B refits parameters walk-forward every fortnight on strictly prior matches. Grid search on validation selects $\xi = 0.002$ per day (347-day half-life). Temperature scaling fits $T = 0.99$.
- **Shots-on-target variant (Section 5.3).** Fits the same decay-weighted Poisson model to shots on target to get shot rates $\lambda^S, \mu^S$. Multiplies them by league-wide decay-weighted finishing ratios $\kappa_H = 0.309$ and $\kappa_A = 0.317$. Drops $\tau_\rho$, so it uses independent Poisson goal rates.
- **Incremental-information test (Section 5.5).** Fits $w \in [0, 1]$ in the logarithmic opinion pool $p_i^{(w)} \propto (p_i^M)^{1-w} (p_i^S)^w$ ($i \in \{H, D, A\}$) by minimising validation log loss. Checks the full log-loss profile on $[0, 1]$ and $[-1, 1]$ on validation and test. Extends to the simplex for multi-model pools.
- **Splits, scores, and calibration (Section 5.4, 6.5).** Validation covers 2013–14 to 2018–19 ($n = 2{,}280$). Test covers 2019–20 to 2025–26 ($n = 2{,}660$), scored once. The primary score uses Ranked Probability Score (RPS) over ordered outcomes (home, draw, away), alongside log loss, Brier score, and accuracy. Means carry percentile bootstrap 95% intervals. Comparisons use paired bootstrap over matches. Calibration uses 10-bin expected calibration error (ECE) and logistic regression of the home-win indicator on forecast log-odds.
- **Betting rule and costs.** None. The paper scores probabilities directly and runs no betting simulation, stake rule, or cost model.
- **Match leverage (Section 7).** For season objective $\Omega$, $L_m = \mathbb{P}(\Omega \mid \text{win } m) - \mathbb{P}(\Omega \mid \text{lose } m)$. When fixture scoreline $S$ is independent of remaining scorelines $R$, post-hoc conditioning on one season simulation equals intervening on $m$ and resampling. The application simulates Fiorentina's remaining 12 fixtures from 1 March 2026 (16th, 24 points) 20,000 times for survival (17th or better).
- **Errata to Pitcan (2018) (Section 3).** Documents framing and arithmetic errors in the author's earlier paper. Those include a 33% uniform floor instead of the 44.1% home-win base rate, and feeding Bet365 odds as classifier features.

**Findings, as the source reports them.** All test-period numbers are on 2019–20 to 2025–26 ($n = 2{,}660$). Validation numbers are on 2013–14 to 2018–19 ($n = 2{,}280$).

| Setting | Measure | Value | Reference / interval |
| --- | --- | --- | --- |
| Table 1, test ($n = 2{,}660$) | Market (Shin) RPS / log loss / Brier / acc | 0.1905 / 0.9620 / 0.5717 / 54.8% | RPS 95% CI $[0.1856, 0.1957]$ |
| Table 1, test ($n = 2{,}660$) | Market + model pool RPS / log loss / Brier / acc | 0.1905 / 0.9620 / 0.5717 / 54.8% | Identical to market ($\hat{w} = 0.000$) |
| Table 1, test ($n = 2{,}660$) | Dixon–Coles (calibrated) RPS / log loss / Brier / acc | 0.1972 / 0.9858 / 0.5862 / 53.4% | RPS 95% CI $[0.1921, 0.2024]$ |
| Table 1, test ($n = 2{,}660$) | Shots on target RPS / log loss / acc | 0.2001 / 0.9959 / 52.9% | RPS 95% CI $[0.1959, 0.2042]$ |
| Table 1, test ($n = 2{,}660$) | Base rate / Uniform RPS | 0.2318 / 0.2340 | Base CI $[0.2292, 0.2344]$, acc 40.6% |
| Section 6.1, test ($n = 2{,}660$) | Paired RPS gap (Dixon–Coles minus market) | +0.0067 | 95% CI $[0.0046, 0.0088]$ |
| Table 2, 7 test seasons ($n = 380$ each) | Season RPS gap (goals minus market) | +0.0044 to +0.0101 | Market wins all 7 of 7 seasons |
| Section 6.3, validation and test | Constrained pool weight $\hat{w} \in [0, 1]$ | 0.000 | Log loss rises monotonically on $[0, 1]$ |
| Section 6.3, unconstrained $w \in [-1, 1]$ | $\hat{w} = -0.225$ test log loss / RPS gain | +0.00062 / +0.00021 | 95% CIs $[-0.00105, 0.00231]$ and $[-0.00029, 0.00071]$ |
| Table 3, validation ($n = 2{,}280$) | Pool weights: Goals + Shots | 0.65 / 0.35 | Shots adds information to goals |
| Table 3, validation ($n = 2{,}280$) | Pool weights: Market + Goals + Shots | 1.00 / 0.00 / 0.00 | Market absorbs both signals |
| Table 4, test ($n = 2{,}660$) | Home-win calibration slope / ECE (H, D, A) | DC: 0.995 / 0.0208, 0.0151, 0.0270 | Market: 1.103 / 0.0285, 0.0095, 0.0253 |
| Table 5, Fiorentina ($20{,}000$ sims) | Survival leverage: Lecce (A) vs Inter (H) | 0.073 vs 0.033 ($2.25\times$) | MC SE $< 0.005$ (~8 SE gap) |

## Where the claims go beyond the evidence

**Pinnacle closing odds in 2025–26 have a known data issue.** The test period includes the 2025–26 season ($n = 380$). `football-data.co.uk` notes that its Pinnacle odds became unreliable from 23 July 2025 (`docs/literature/football-data.md`). The paper does not mention this change or state whether 2025–26 used Pinnacle or fell back to another book. Table 2 shows 2025–26 had the smallest RPS gap (+0.0044), which could reflect noisier closing prices.

**One league and one structural family.** All 7,220 matches come from Italian Serie A, a liquid top-flight league. The negative pooling result does not test lower divisions or smaller leagues with thinner books. The shots variant also drops the low-score $\tau_\rho$ correction, so the goals and shots models differ in both target and dependence structure.

**Match-level bootstrap ignores within-day correlation.** The paper resamples individual matches to build confidence intervals. Matches played on the same weekend share common shocks, and club ratings depend on overlapping past fixtures. Date-level or block resampling would give wider intervals than match-level resampling.

**Calibration slope carries no uncertainty or draw/away check.** Table 4 reports calibration slope and intercept only for the home-win margin, with no standard errors or intervals. The claim that the model is better calibrated than the market rests on 0.995 versus 1.103 without a significance test. On draws and away wins, the market has lower ECE than Dixon–Coles (0.0095 vs 0.0151 on draws, and 0.0253 vs 0.0270 on away wins).

**Season simulation assumes independent fixtures and one case.** Match leverage relies on $S \perp R$, which ignores late-season incentive changes, injuries, and rotation across remaining games. Fiorentina's coherence check (41.4 expected points vs 42 actual) is one club in one season.

**No betting rule or pre-match benchmark.** The paper compares against closing prices only, never against pre-match prices where a bettor actually trades. A model that adds nothing to the closing line can still carry pre-close information if the market has not yet absorbed it.

The authors state most of the substantive limits themselves in Section 9. They note no player-level or lineup data, no expected goals, late information in the closing line, one non-stationary league, and single-objective leverage. They also document platform-dependent floating-point drift in Section 10.

## Use in this repo

**What the repo already matches.** The project already shares three core choices with Pitcan (2026):

- **Shin de-vigging.** `open_familyoffice/betting/odds.py` (`probabilities`) solves Shin (1993) by monotone bisection (`#746`, `docs/literature/shin-betting-odds.md`), matching Equation 1.
- **Proper scoring against closing odds.** `open_familyoffice/evaluation/stats/scoring.py` (`#109`) provides `log_score`, `brier`, and Newey–West Diebold–Mariano tests (`compare`). `open_familyoffice/betting/betting_checks.py` runs both against Shin de-margined closing odds (`PS`, `Avg`, `B365`) on every betting strategy.
- **Dixon–Coles negative result.** `registry/strategies/dixon-coles-football.md` tested causal Dixon–Coles across four English divisions (`E0`–`E3`, 2000–2026, $n = 28{,}221$ scored matches). It trailed Shin closing odds on log loss (1.0406 vs 1.0220, diff +0.0187, DM $z = +17.19$, $p < 0.001$). It also trailed on Brier loss (0.6255 vs 0.6129, diff +0.0125, DM $z = +17.49$, $p < 0.001$). Mean CLV was −8.44% and ROI was −10.29% (`rejected`).
- **Closing-line benchmark (RQ6, #33).** `papers/closing-line-value/README.md` tested 98,493 matches across 22 European divisions from 2012 to 2025. Realised returns rose one for one with Pinnacle closing line value (slope 1.03, 95% CI 0.94 to 1.12 under Shin). Shin also removed most of the proportional-margin bias (intercept −0.0037 vs −0.0093).

**Where the paper adds a sharper diagnostic.** `betting_checks.py` currently tests whether a strategy beats the closing line on average (DM test on log and Brier loss). A model that trails the closing line can still carry orthogonal information that improves a blend. Fitting the logarithmic opinion-pool weight $\hat{w} \in [0, 1]$ walk-forward on past matches and scoring it out of sample tests that directly. Reporting RPS alongside log and Brier loss also respects the ordered home–draw–away outcome.

**Which tests our football records can run out of sample.** Our `football-data` dataset (`registry/datasets/football-data.yaml`, `open_familyoffice/data/markets/football.py`) holds 22 European divisions from 1993/94, including Serie A (`I1`). Pinnacle closing odds start in 2012/13 (reliable through 2024/25), and all-bookmaker closing odds start in 2019/20.

- **Runnable now:** (1) Out-of-sample logarithmic opinion-pool weight $\hat{w}$ against Shin closing odds for every probabilistic football strategy (`Forecast.probs` in `open_familyoffice/betting/betting.py` already emits three-way probabilities). (2) Ordered RPS and Diebold–Mariano tests against Shin closing odds in `open_familyoffice/evaluation/stats/scoring.py`. (3) Calibration slope and ECE on test forecasts.
- **Not runnable without parser changes:** The shots-on-target variant requires `HST` and `AST` columns from `football-data.co.uk`. `open_familyoffice/data/markets/football.py` stores only `FTHG`, `FTAG`, and 1X2 odds, so it drops those columns at ingest.

**Making match leverage testable.** Pitcan frames match leverage as a club rotation tool, not a betting rule. In `project.md`'s terms, it becomes testable as a point-in-time quantitative rule. Before each match date, simulate the division table causally from a calibrated score model and compute each side's leverage $L_m$ for title, promotion, or relegation. Then back the side with higher leverage when the leverage gap exceeds a pre-registered threshold. Our binary significance rule (`registry/strategies/football-match-significance.md`, Goddard & Asimakopoulos 2004) tested a simpler version across `E0`–`E3` (3,715 bets) and lost −1.5% ROI (s.e. 2.3%, mean CLV −0.9%). Its breakdown found the relegation motive fully priced (29.6% won vs 29.8% implied), so a leverage betting rule starts with a skeptical prior. The internal club-rotation judgement itself (resting a fatigued player) cannot be tested without private squad and fitness data.

**What would change.** #3067 tracks adding RPS and the walk-forward logarithmic opinion-pool weight to `open_familyoffice/evaluation/stats/scoring.py` and `open_familyoffice/betting/betting_checks.py` as non-gating diagnostics. Neither changes the harness's gating verdict rules in `docs/PROTOCOL.md`, so this work needs no `PROTOCOL_VERSION` bump.
