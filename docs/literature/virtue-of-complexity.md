# The Virtue of Complexity in Return Prediction

**Citation.** Bryan T. Kelly (Yale School of Management and NBER), Semyon Malamud (Swiss Finance Institute at EPFL) and Kangying Zhou (Yale University). "The Virtue of Complexity in Return Prediction". *Journal of Finance* 79(1), 459–503, February 2024. DOI [10.1111/jofi.13298](https://doi.org/10.1111/jofi.13298). Earlier as [NBER Working Paper 30217](https://www.nber.org/papers/w30217), July 2022, revised October 2022. WP 30217 carries an AQR Capital Management disclaimer and notes Swiss Finance Institute and Swiss National Science Foundation support for Malamud. WP 30217 gives no code or data links, though the journal version supplies replication data. To check the critique in #493, this page also reviews Stefan Nagel (University of Chicago Booth School of Business and NBER). His paper is "Seemingly Virtuous Complexity in Return Prediction", [NBER Working Paper 34104](https://www.nber.org/papers/w34104), August 2025. Chicago Booth funded it, and it gives no separate code link.

**Status.** **Planned.** The project should not build Kelly, Malamud and Zhou's random-feature market-timing rule because Nagel (2025) shows its gains collapse to volatility-timed momentum. Both papers bear on #551: out-of-sample R² must benchmark against the prevailing mean on unstandardized returns, never against zero or volatility-scaled returns. No code here uses either paper yet.

**Read.** Read on 2026-12-01 from both official NBER PDFs. WP 30217 is the October 2022 version (116 pages, with Internet Appendices A–G), and WP 34104 is August 2025 (54 pages, with Appendices A–C). Two research subagents read every line of extracted text (`pdftotext -layout`) verbatim. We did not read the paywalled 2024 *Journal of Finance* text. Numbers below come from WP 30217 and from Nagel's replication of the 2024 journal data. Nobody inspected plotted curves in Figures 1–22 (WP 30217) or Figures I–X and A.1–A.2 (WP 34104) beyond captions, axis labels and tables.

## Summary

**Claim.** Kelly, Malamud and Zhou argue that parsimony hurts return prediction when the true data-generating process is unknown. Under ridge shrinkage, expected out-of-sample R² and Sharpe ratios rise monotonically with complexity c = P / T, even when P vastly exceeds T. Nagel (2025) counters that their 12-month empirical gains do not come from learning complex nonlinear functions. Instead, high-dimensional random Fourier features collapse to a Gaussian kernel regression that acts as mechanical volatility-timed momentum.

**Method.**

- **Kelly, Malamud and Zhou theory.** A single asset's excess return follows R_{t+1} = S_t' β + ε_{t+1} with i.i.d. shocks and rotationally symmetric random coefficients β. As P and T grow with c = P / T, random matrix theory gives closed-form expected out-of-sample R² and Sharpe ratios. It covers both ridge (z > 0) and ridgeless (z → 0⁺) regressions. Under optimal shrinkage z*, both rise monotonically as the analyst adds more approximating features.
- **Kelly, Malamud and Zhou empirical rule.** Monthly CRSP value-weighted US market returns from 1926 to 2020, with the working sample starting in 1930 after a 36-month burn-in. Predictors are 15 Goyal–Welch variables: `dfy`, `infl`, `svar`, `de`, `lty`, `tms`, `tbl`, `dfr`, `dp`, `dy`, `ltr`, `ep`, `b/m`, `ntis` and one-month lagged market return. The authors divide target returns by trailing 12-month volatility and scale raw predictors by expanding-window volatility. Each month, they draw P ∈ [2, 12,000] random Fourier features sin(γ ω_i' G_t) and cos(γ ω_i' G_t) with ω_i ~ N(0, I) and γ = 2. They standardize these features inside each rolling window T ∈ {12, 60, 120} and fit ridge regressions over log10(z) ∈ [−3, 3]. Position size has no cap: π_t = R̂_{t+1}, averaged over 1,000 random draws in headline tables.
- **Benchmarks in WP 30217.** Buy-and-hold in the volatility-standardized market, rolling 15-predictor linear "kitchen sink" regressions (ridgeless and ridge), 15 univariate linear timing rules, and 12-month time-series momentum (Appendix G).
- **Nagel (2025) critique.** Nagel writes the P > T ridgeless forecast in dual form as w_t' r_t, a similarity-weighted average of the T training returns. Using KMZ's journal replication data on unstandardized returns, he approximates standardized random features (P = 12,000) with a shifted Gaussian kernel (Eq. 12). He then tests spanning against a simple volatility-timed momentum rule (Eq. 14). He also runs two falsification tests: adding return reversals and replacing predictors with heteroskedasticity-preserving wild-bootstrap noise. Finally, he derives finite-sample Sharpe bounds for KMZ's own theoretical i.i.d. model at T = 12.

**Findings, as the sources report them.**

| Source and setting | Metric | Value |
| --- | --- | --- |
| KMZ Table 1, T = 12, Linear ridgeless (z = 0⁺) | OOS R², SR, IR vs. market | −9764%, −0.11, −0.16 (t = −1.6) |
| KMZ Table 1, T = 12, Linear ridge (z = 10³) | OOS R², SR, IR vs. market | −3.8%, 0.46, 0.33 (t = 3.1) |
| KMZ Table 1, T = 12, Nonlinear (P = 12,000, z = 10³) | OOS R², SR, IR vs. market, IR vs. linear | 0.6%, 0.47, 0.31 (t = 2.9), 0.26 (t = 2.5) |
| KMZ Table 1, T = 60, Nonlinear (P = 12,000, z = 10³) | OOS R², SR, IR vs. market, IR vs. linear | 0.5%, 0.42, 0.25 (t = 2.3), 0.27 (t = 2.5) |
| KMZ Table 1, T = 120, Nonlinear (P = 12,000, z = 10³) | OOS R², SR, IR vs. market, IR vs. linear | 0.3%, 0.41, 0.24 (t = 2.2), 0.24 (t = 2.2) |
| KMZ App. G, 1931–2020 raw market, VoC on 12m momentum | annual alpha, t-stat, R² | 5.77%, 2.99, 0.17 |
| KMZ fn. 38, non-negative bets π_t ≥ 0 (T = 12, 60, 120) | Sharpe ratio | 0.54, 0.50, 0.49 |
| KMZ Sec. 6.6, second half (1975–2020) vs. first (1930–1974) | average return and IR | about half as large (no table or t-stat) |
| Nagel fn. 7, KMZ Fig. 8 replication (vol-scaled vs. raw) | t-stat, IR (T = 12, P = 12,000) | 2.811 and 0.296 vs. 2.417 and 0.255 |
| Nagel Sec. II.D, shifted kernel vs. RFF (P = 12,000) | correlation (lag-1 weight, forecast) | 0.99 and 0.93 |
| Nagel Table I, T = 12, raw returns, 1-factor (market) | IR (RFF, kernel, vol-timed mom.) | 0.255 (t = 2.417), 0.306 (2.900), 0.388 (3.684) |
| Nagel Table I, T = 12, RFF on market + kernel | annual alpha, t-stat, IR | −0.001, −0.122, −0.013 |
| Nagel Table I, T = 12, RFF on market + vol-timed mom. | annual alpha, t-stat, IR | 0.012, 0.945, 0.100 |
| Nagel Table II, T = 12, artificial return reversals | RFF alpha, t-stat, IR | −0.143, −1.835, −0.193 |
| Nagel Table III, T = 12, wild-bootstrap noise predictors | RFF alpha, t-stat, IR | 0.025, 2.161, 0.228 |
| Nagel Tables A.I–A.II, longer windows (T = 60, 120) | RFF 1-factor IR (t-stat) | 0.161 (1.498) and 0.155 (1.391) |
| Nagel Sec. IV, KMZ theoretical DGP (T = 12, P = 12,000) | annual SR (σ² = 5 vs. noiseless σ² = 0) | 0.017 vs. 0.10 |
| Nagel App. A, constant-return null, vol-scaled target | spurious monthly R², annual alpha | 0.43%, 0.24 vs. raw market |

## Where the claims go beyond the evidence

**The T = 12 empirical gains are volatility-timed momentum, not learned complexity.** Nagel proves that with persistent predictors over 12 months, Gaussian kernel similarity measures recency and declines when predictor volatility rises. The resulting forecast correlates 0.93 with a shifted kernel and has an insignificant alpha of 0.012 (t = 0.945) against market plus volatility-timed momentum. Under wild-bootstrap noise predictors that strip linear and odd-power signals, RFF still achieves IR 0.228 versus 0.255 on real data. When Nagel injects mild return reversals, RFF loses −14.3% a year (t = −1.835) because its mechanical weights never check whether recent returns continue. Even in KMZ's noiseless theoretical DGP (σ² = 0), T = 12 and P = 12,000 reach at most an annual Sharpe ratio of 0.10. That bound sits well below the empirical 0.30.

**Out-of-sample R² benchmarks against zero, not the prevailing historical mean.** WP 30217 defines R² = 1 − MSE / E[R_{t+1}²] against a zero-return null and never tests Welch and Goyal's prevailing historical mean. Because US stocks have a positive unconditional mean, un-demeaned features beat zero far more easily than they beat the historical average.

**Target volatility standardization induces spurious predictability.** Dividing R_{t+1} by trailing 12-month volatility embeds volatility management into the target before the model even runs. Nagel's Appendix A proves that under a constant expected return, this scaling alone creates 0.43% monthly R² and 0.24 annual alpha against the raw market. Removing it cuts KMZ's headline IR from 0.296 (t = 2.811) to 0.255 (t = 2.417).

**No transaction costs, no turnover and unbounded leverage.** The headline T = 12 model rebalances monthly, and KMZ's Figure 11 shows its top three drivers are the fastest-moving predictors (`lag mkt`, `ltr` and `dfr`). WP 30217 reports zero turnover or cost numbers and leaves positions π_t = R̂_{t+1} uncapped, with unconstrained shorting.

**Fixed corner hyperparameters and weak post-1975 performance.** Table 1 evaluates one grid corner (P = 12,000, z = 10³, γ = 2) without recursive cross-validation or multiple-testing correction across T, P, z and γ. In 1975–2020, KMZ state average returns and IRs fall to about half of 1930–1974 levels, without reporting a table or t-statistic. Nagel notes that almost all gains accrued before the 1970s.

**Errors and inconsistencies in WP 30217.** The introduction conflates the total Sharpe ratio (0.47, t = 4.5) with the IR against the market (0.31, t = 2.9). Section 6.4 text cites 1% monthly R² and 0.46 SR while Table 1 Panel A prints 0.6% and 0.47. Table 1's note claims c = 1000 across all panels even though Panels B and C have c = 200 and c = 100. Footnote 36's within-window RFF standardization cancels the P^{−1/2} factor in Equation 21, shifting the effective ridge scale by P. Equation 22 omits the quadratic term in cos(γ ω_i' G_t), and Appendix G's momentum denominator omits the square.

**Credit.** Kelly, Malamud and Zhou state their single-asset, homoskedastic and rotationally symmetric assumptions clearly and warn against adding arbitrary predictors. They also released replication data with the journal paper. Nagel limits his critique to small-T time-series market timing. He notes that complexity can still help in large cross-sectional panels such as Didisheim, Ke, Kelly and Malamud (2024) at T = 360.

## Use in this repo

**Within-model complexity and backtest search are different axes.** KMZ's theorem studies estimation variance inside one regularized model as P grows with ridge penalty z. The harness's trial ledger (`open_familyoffice/evaluation/trials.py`, #7) and effective trial counts (`open_familyoffice/evaluation/stats/independence.py`, #89) measure researcher search across M candidate strategies on the same history (`backtest-overfitting-ml-era.md`). Ridge shrinkage lowers variance inside one fit, and effective degrees of freedom remain capped at T. It does not remove data-snooping bias across hyperparameters, predictor sets or rules, so DSR and StepM remain essential.

**How a ridge or kernel model enters the trial ledger.** One rule with fixed (P, z, γ, T) declared in advance is one trial in `trials.py`, with those values logged in `parameters` and `choices`. Averaging across 1,000 random RFF seeds is Monte Carlo integration of one deterministic Gaussian kernel, not 1,000 trials. Any future implementation should compute the deterministic T × T dual kernel directly in O(T³) time instead of sampling 12,000 random features. By contrast, sweeping (z, γ, P, T) or tuning them inside a strategy is a multi-trial search. Every grid point counts as a trial (`machine-learning-in-asset-pricing.md`, #435).

**Do not build KMZ's RFF market-timing rule here.** Two practical barriers and Nagel's critique argue against implementing it under #425:

- **Missing point-in-time predictors.** Only FRED yields and inflation (`DTB3`, `DGS10`, `AAA`, `BAA`, `CPI`) and Yahoo `SPY` (`svar`, `lag mkt`) sit in `registry/datasets/` point in time (`welch-goyal-equity-premium.md`). CRSP `ntis`, S&P dividend and earnings ratios (`dp`, `dy`, `ep`, `de`, `b/m`) and bond returns (`ltr`, `dfr`) are absent.
- **Explicit baselines already exist and struggle after costs and caps.** `equity-premium-timing` (`backtests/equity-premium-timing.json`, Welch–Goyal term spread) earns 5.5% net a year with SR 0.49 vs. SPY's 9.5% and 0.63. It fails StepM and excess return. `volatility-managed-spy` (`backtests/volatility-managed-spy.json`) earns 8.6% net a year with SR 0.70 and passes StepM, but fails excess return under the gross ≤ 1 cap. `time-series-momentum` (`backtests/time-series-momentum.json`) earns 4.1% net a year with SR 0.40, and costs take 61% of its pre-cost Sharpe. Under `strategies.checked`'s gross ≤ 1 cap, trading costs and post-1975 decay, an RFF timer adds opaque complexity with no expected net gain.

**Concrete requirements for #551 (prevailing-mean baseline).** Both papers reinforce #551 with two safeguards:

1. Compute out-of-sample R² against the prevailing historical mean, never against zero as WP 30217 does.
2. Compute out-of-sample R² and timing alphas on **unstandardized** excess returns so trailing volatility scaling cannot manufacture spurious predictability (Nagel, Appendix A).
