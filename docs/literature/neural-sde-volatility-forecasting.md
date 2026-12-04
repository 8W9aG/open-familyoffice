# Mean-Reverting Neural Controlled SDEs for Financial Volatility Forecasting

**Citation.** Sayan Dhan, Aryan Bhambu and Selvaraju Natarajan. The first affiliation is the Department of Mathematics, Indian Institute of Technology Guwahati. The second is the IITB-Citadel Securities Quantitative Research Lab, Indian Institute of Technology Bombay. It doesn't say which author belongs to the second. "Mean-Reverting Neural Controlled Stochastic Differential Equations for Financial Volatility Forecasting". [arXiv:2612.05357](https://arxiv.org/abs/2612.05357) v1, 3 December 2026, cs.LG with q-fin.CP and stat.ML. It has 24 pages, 5 figures and 7 tables. Preprint, no venue given. The paper links no code. The data is from Yahoo Finance. Funding is "Not applicable". The authors say that "LLMs were used only as supporting tools for language polishing", and also helped a little with code. **A mismatch:** the issue and the digest spell the authors "Dhana", "Bhambub" and "Natarajana". **A second mismatch:** the two copies of the abstract differ. The arXiv page says the models "achieve the two lowest mean squared errors". The HTML says they "consistently outperform all competing methods in mean squared error".

**Status.** **Not applicable.** The paper compares its models only with other neural networks and one zero-shot foundation model. It has no HAR, GARCH, EWMA or random-walk baseline, so the repo's question stays open: does it beat a trailing window? It also has no economic test. The repo's own SPY result suggests that a better variance forecast moves a volatility-targeted strategy's net Sharpe ratio very little.

**Read.** Read on 2026-12-04 through a `web-fetch` subagent, from the arXiv abstract page and the v1 HTML, fetched in four parts by offset. It returned in the source's own text both abstracts, Sections 1 to 8 with Algorithm 1, Tables 1 to 7 and the Declarations. No section came back only as a summary. I didn't see the five figures, only their captions and the text about them. I didn't see the appendix with the proofs, or the PDF. The equations below are the subagent's transcription of the rendered HTML.

## Summary

**Claim.** A neural controlled SDE with a learned mean reversion in its latent drift forecasts realised volatility better than other neural differential-equation models. A second model adds a latent variance process in the style of a continuous-time GARCH limit. It has the lowest QLIKE on most of the series.

**Method.**

- **ReC-SDE.** The latent state follows dZ = [−α ⊙ Z + g(t, Z) Ẋ(t)] dt + diag[σ(t) ⊙ Z] dW. Here α is a positive, learned mean-reversion rate for each coordinate. Ẋ is the derivative of a cubic spline through the observed path.
- **HReC-SDE.** The latent state H has the same kind of drift. √S scales its diffusion, where dS = ϑ(γ − S) dt + ρS dW. S doesn't read the observed path. The authors call S "a latent stochastic scale rather than a direct estimate of observed market volatility".
- **The decoder and the loss.** A shared affine map reads the last 10 latent states as the 10 forecasts. Training minimises the mean squared error of the path, with one Brownian path a step. The optimiser is AdamW, with early stopping on the validation loss.
- **The target.** "The 21 trading day rolling sample standard deviation of the log returns" of daily closes. Per the subagent, the printed formula sums 21 terms but divides by 20.
- **The data.** Six daily series from Yahoo Finance, each modelled alone: the S&P 500, the Dow Jones, the NIFTY 50, and gold, silver and natural-gas futures. They run from 4 January 2016 to 30 June 2026. The split is 70/10/20 in time order, with no split dates given. Each sample reads 50 values of the target and forecasts the next 10.
- **Baselines.** Ten models: Neural ODE (a GRU-ODE), Neural CDE, Neural SDE, the three Stable Neural SDEs (LSDE, LNSDE, GSDE), ANCDE, LEAP, Continuum Dropout and Chronos-2 zero-shot.
- **Tuning.** Optuna, 30 trials for each model and series, on the validation MSE.
- **Losses.** MSE, MAE, QLIKE and a Gaussian CRPS on the test set. The mean and standard deviation are over four seeds. A Friedman test and one-sided Wilcoxon tests run across the six series.

**Findings, as the paper reports them.** The test-set MSE (×10⁻⁵), the mean over four seeds, from Table 2a. The strongest baseline is the one with the lowest MSE on that series.

| Series | Strongest baseline | Its MSE | ReC-SDE | HReC-SDE | Paper's reduction |
| --- | --- | --- | --- | --- | --- |
| S&P 500 | ANCDE | 1.591 ± 0.147 | 1.435 ± 0.027 | 1.427 ± 0.059 | 10.31% |
| Dow Jones | ANCDE | 1.470 ± 0.510 | 0.951 ± 0.059 | 1.041 ± 0.154 | 35.31% |
| NIFTY 50 | Neural LNSDE | 1.085 ± 0.346 | 1.028 ± 0.052 | 1.027 ± 0.057 | 5.35% |
| Gold | Neural CDE | 3.097 ± 0.272 | 2.590 ± 0.102 | 2.661 ± 0.187 | 16.37% |
| Silver | ANCDE | 19.370 ± 4.217 | 17.718 ± 1.959 | 18.010 ± 2.974 | 8.53% |
| Natural gas | Neural CDE | 65.395 ± 8.015 | 51.828 ± 2.086 | 50.846 ± 0.769 | 22.25% |

Other results, from the text and Tables 3 to 6:

| Result | Setting |
| --- | --- |
| HReC-SDE has the lowest QLIKE on 4 of 6 series | Not on the NIFTY 50 (LNSDE) or natural gas (LSDE) |
| ReC-SDE beats every baseline on MSE on all 6 series | One-sided exact Wilcoxon, p = 0.0156, "without multiplicity adjustment" |
| Friedman test across 12 models: χ²(11) = 51.821, p = 2.94 × 10⁻⁷ | MSE ranks over 6 series |
| ReC-SDE vs HReC-SDE: 3 wins, 3 losses, p = 0.4219 | The authors say neither "establishes a statistically supported advantage" |
| Without the path derivative Ẋ, MSE rises about 86% (ReC) and 93% (HReC) | Ablation on the S&P 500 |
| Without the mean reversion, MSE rises 5.4% (ReC) and 5.3% (HReC) | Ablation on the S&P 500 |

## Where the claims go beyond the evidence

**No econometric baseline.** The introduction motivates HReC-SDE by GARCH limits. But no GARCH, HAR, EWMA or random-walk model is in the tables. HAR (Corsi, 2009) is the standard benchmark for realised volatility. So the results show only a ranking among neural models.

**The mean reversion adds little.** The title names mean reversion, but the ablation finds that it cuts MSE by about 5% on the S&P 500. The path derivative, which every controlled-differential-equation baseline already has, matters far more.

**The target is smooth by construction.** The target is a 21-day rolling standard deviation, and the model reads 50 past values of it. Next-day values share 20 of their 21 returns with today's. So the origin already holds most of each forecast, and the windows overlap heavily. The effective test sample is much smaller than the number of windows.

**The statistics are across six series.** The Wilcoxon test runs on six numbers, one a series, so p = 1/64 is its smallest value. All ten baselines reach it. No test runs on the forecast errors through time, such as a Diebold–Mariano test or a model confidence set. Several gaps are within one standard deviation over four seeds, for example ANCDE against ReC-SDE on the Dow Jones.

**One test period.** The test is the last 20% of 2016–2026, by my count about two years, with no split dates. The authors tuned each model for each series, but on the validation set. Per the subagent, the sensitivity and ablation results are on the test set, with the tuned settings held fixed.

**The QLIKE is not the usual one.** Per the subagent, the paper's QLIKE form isn't shifted to be zero at a perfect forecast, so its values are negative. Values of several hundred for some baselines suggest forecasts near zero. These numbers can't be set beside QLIKE values in other papers.

**Chronos-2 is not a like-for-like baseline.** It runs zero-shot, while every other model is tuned for each series.

**Credit.** The authors state their limits. They say that MSE training "does not explicitly optimize predictive calibration". They say S "should not be interpreted as an estimate of market volatility". They call the run time a trade-off, not an advantage. They give the search space and the selection rule, and the tables give every model's numbers.

## Use in this repo

**The issue's first point: series, horizons and baselines.** Six daily series, three equity indices and three commodity futures, with a 10-day horizon from 50 days of history. Ten neural baselines, and no HAR, GARCH or EWMA. So whether the gain survives a simple HAR baseline is not tested.

**The issue's second point: does a better forecast change a net result?** The paper has no trading, sizing or cost test. The repo has a direct answer for SPY. In [`volatility-managed-spy`](../../papers/volatility-managed-spy/README.md), Table 1, an AR(1) forecast of log variance replaced last month's realised variance. At a 1.5× cap, the excess Sharpe ratio was 0.64 ± 0.17 against 0.63 ± 0.17. Neither beat SPY held, after costs and tax. In [`crypto-vol-managed`](../../papers/crypto-vol-managed/README.md), trailing 90-day volatility already has a rank correlation of 0.61 with the next quarter's volatility. Across windows from 30 to 180 days, the Sharpe ratio stays within 0.2. So a forecast that is 10% better in MSE is unlikely to change a verdict here.

**The repo's estimate is a trailing window.** `target_volatility` and `inverse_volatility` in `interpreter.size` read the σ over the last `window` bars. A neural forecaster would be a model fitted inside a strategy, with its own tuning trials (`trials.py`, #7). It would also need a new fit at each forecast origin.

**The four-point checklist still holds.** [`wavelet-arima-garch-volatility.md`](wavelet-arima-garch-volatility.md) asks a volatility forecast for a stated proxy, MSE or QLIKE, simple baselines, and a test of the difference (`scoring.compare`). This paper meets the first two. It fails the third and the fourth.

**No follow-up issue.** #1429 changes how strategies size by volatility, not how they forecast it. Nothing in this paper changes that plan. A volatility forecast beyond a trailing window is worth a test only when a strategy's net result depends on it.
