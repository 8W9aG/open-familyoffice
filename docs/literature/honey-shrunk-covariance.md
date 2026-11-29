# Honey, I Shrunk the Sample Covariance Matrix

**Citation.** Olivier Ledoit (Equities Division, Credit Suisse First Boston) and Michael Wolf (Universitat Pompeu Fabra). "Honey, I shrunk the sample covariance matrix". *Journal of Portfolio Management* 30(4), 2004, pp. 110–119. [doi.org/10.3905/jpm.2004.110](https://doi.org/10.3905/jpm.2004.110). The journal details come from Crossref. The open version is Ledoit's own copy, [ledoit.net/honey.pdf](http://www.ledoit.net/honey.pdf), dated November 2003. The data are monthly US stock returns from DataStream. The authors say they supply code that implements the formula.

**Status.** **Planned.** #614 builds the project's first three portfolios, and this page is one of the reviews it rests on. The repo has no covariance shrinkage yet.

**Read.** Read on 2026-11-29 from Ledoit's copy, November 2003, 22 pages. The published version may differ slightly. I extracted the text. I read the introduction, and Sections 2 to 4 on the problem, the estimator and the empirical study. I read Tables 2 and 3 in the source's own figures. I read Appendix B, the formula for the intensity, only in part. I didn't see Figure 1.

## Summary

**Claim.** "Nobody should be using the sample covariance matrix for the purpose of portfolio optimization." Its extreme values carry the most error, and an optimiser bets most on them. Shrinking it toward a simple target, with an intensity estimated from the data, gives better portfolios.

**Method.**

- **The estimator.** $\hat\Sigma_{shrink} = \hat\delta^* F + (1 - \hat\delta^*) S$. Here $S$ is the sample covariance matrix, and $F$ is the constant correlation target. In $F$, each asset keeps its own sample variance, and every pair gets the average sample correlation. $\hat\delta^*$ estimates the intensity that minimises the expected distance from the true matrix. Appendix B gives its formula.
- **The test.** An active manager against a value-weighted index of the $N$ largest US stocks, for $N$ = 30, 50, 100, 225 and 500. Monthly from February 1983 to December 2002, 239 months.
- **Forecasts.** The manager's forecasts are the realised excess returns plus noise, set so that the ex ante information ratio is about 1.5. Each run is repeated 50 times.
- **The optimiser.** Each month, maximise the expected excess return for a gain of 300 basis points a year. It is long-only, each stock is capped at 0.1, and $\hat\Sigma$ comes from the last 60 monthly returns.
- **Compared with.** The sample covariance matrix, single-factor shrinkage (Ledoit and Wolf, 2003) and a model of 5 principal components.

**Findings, as the source reports them.** Annualised, means over 50 repetitions (Tables 2 and 3).

| Setting | Number | Value |
| --- | --- | --- |
| N = 30 | information ratio, sample and shrinkage | 0.97 and 1.24 |
| N = 100 | information ratio, sample and shrinkage | 0.59 and 0.91 |
| N = 500 | information ratio, sample and shrinkage | 0.20 and 0.30 |
| N = 30 | tracking error, sample and shrinkage | 2.26% and 2.03% |
| N = 500 | tracking error, sample and shrinkage | 8.53% and 5.77% |
| N = 30 | monthly turnover, sample and shrinkage | 0.39 and 0.33 |
| N = 500 | monthly turnover, sample and shrinkage | 0.85 and 0.75 |
| Every N | shrinkage against the sample matrix | highest information ratio, lowest tracking error |

## Where the claims go beyond the evidence

**The forecasts know the future.** The manager's forecasts are the realised returns plus noise. That tests the risk model when the forecasts have skill, which is the authors' aim. But it doesn't show what shrinkage does for a manager whose forecasts have no skill, or a strategy that uses no forecasts at all.

**No naive benchmark.** The comparison is with other covariance estimators, not with 1/N or inverse volatility. `optimal-versus-naive-diversification.md` finds that 1/N usually beats optimised portfolios out of sample. This paper doesn't test that.

**No costs.** Turnover is reported, and it is high: 33% to 75% a month with shrinkage. The authors say it "is too high to be attractive". No costs are charged.

**The target suits one asset class.** The authors say "the constant correlation model would not be appropriate if the assets came from different asset classes".

**Credit.** The authors give a formula for the intensity, and compare against two other structured estimators. They report turnover, and show the spread of results across the 50 runs.

## Use in this repo

**The rule as a portfolio spec (point 1, #612).** A portfolio unit could use it as follows:

- **Inputs:** each strategy's returns, over the last 60 periods. The paper's window is 60 months.
- **Estimate:** $S$, the constant-correlation target $F$, and $\hat\delta^*$ from Appendix B's formula.
- **Weights:** minimum variance, or the paper's tracking-error optimisation, long-only with a cap per strategy.
- **Rebalance:** monthly.

Each of the window, the target, the cap and the objective is a trial (#7). The intensity is estimated, not chosen, so it isn't one.

**A pool of about 10 strategies (point 2, #425).** Shrinkage helps most when the number of assets is large against the history. In the paper, the information ratio gains about 28% at $N$ = 30, from 0.97 to 1.24. At $N$ = 100 it gains about 54%, from 0.59 to 0.91. With about 10 strategies and 60 periods, the sample matrix is less noisy, so the gain may be small. The constant-correlation target also assumes one asset class. A pool of strategies across stocks, bonds, FX and prediction markets is several classes, so the target fits poorly. A single-factor target, or a diagonal one with each strategy's own variance, may suit it better. That is my reading, not the paper's test.

**Against 1/N and inverse volatility.** The harness's benchmarks already include 1/N and inverse volatility (`harness.inverse_volatility`). So a shrinkage portfolio here would need to beat those, which this paper doesn't test. `optimal-versus-naive-diversification.md` sets that bar.

**Against the other reviews (#487, #600).** `scikit-rmt.md` and #487 cover denoising by random matrix theory, which clips the noisy eigenvalues rather than shrinking every entry. #600 covers hierarchical risk parity, which needs no matrix inverse at all. Each is a different answer to the same problem, and each would be a separate trial in #614.
