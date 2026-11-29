# Portfolio Constraints and the Fundamental Law of Active Management

**Citation.** Roger Clarke (chairman, Analytic Investors), Harindra de Silva (president, Analytic Investors) and Steven Thorley (Marriott School, Brigham Young University). "Portfolio Constraints and the Fundamental Law of Active Management." *Financial Analysts Journal* 58(5), September/October 2002, pp. 48–66. [doi.org/10.2469/faj.v58.n5.2468](https://doi.org/10.2469/faj.v58.n5.2468). A working paper is on [SSRN 290916](https://ssrn.com/abstract=290916). The study uses the Barra optimiser and Barra's E3 risk model. Two authors run an asset manager. The article states no funding.

**Status.** **Planned.** #614 builds the first three portfolios of strategies, and #612 gives each portfolio's constraints in its spec. This is one of the 32 reviews that #614 rests on. #773 would report each strategy's transfer coefficient. No code in the repo uses the article yet.

**Read.** Read on 2026-11-29 from the publisher's PDF, 19 pages, which the maintainer supplied on the issue. A subagent read the whole text, and read the appendix's equations from the page images. I checked the key numbers and quotes against the text myself. Figures 2–8 are bar charts, seen only through their captions. The copy is not in the repo.

## Summary

**Claim.** Grinold's fundamental law, IR = IC·√N, overstates what a constrained manager can earn. Add the *transfer coefficient* (TC), and the law becomes IR ≈ TC·IC·√N. TC measures how much of the forecasts' skill the constraints let through to the portfolio.

**Method.**

- **The transfer coefficient.** "The cross-sectional correlation coefficient between risk-adjusted active weights and risk-adjusted forecasted residual returns". In symbols, TC = ρ(Δwᵢσᵢ, αᵢ/σᵢ), with Δwᵢ the active weight, σᵢ the residual risk and αᵢ the forecast. It is 1 without constraints, and it can be computed before any return is seen.
- **After the fact.** A period's performance splits into the signal and the constraints. The correlation of active weights with returns is about TC times the realised IC, plus √(1 − TC²) times a noise term. The noise comes from the weights that the constraints prevented. The share of the variance due to the signal is TC².
- **The test.** The 500 stocks of the S&P 500, which are also the benchmark. Barra E3 covariances as of November 2000. Synthetic forecasts with IC = 0.067, so the unconstrained IR is 1.50. The tracking error is 5% unless stated. Then a Monte Carlo of 10,000 annual periods checks the decomposition.

**Findings, as the source reports them** (Table 1, IR from TC·IC·√N).

| Constraint | Tracking error | TC | IR |
| --- | --- | --- | --- |
| None (long–short) | 5% | 0.98 | 1.47 |
| Long only | 2% | 0.73 | 1.09 |
| Long only | 5% | 0.58 | 0.87 |
| Long only | 8% | 0.48 | 0.72 |
| Long only, size-neutral | 5% | 0.47 | 0.70 |
| Turnover at most 50% | 5% | 0.73 | 1.09 |
| Turnover at most 25% | 5% | 0.49 | 0.73 |
| Long only, size- and yield-neutral, turnover 50% | 5% | 0.31 | 0.46 |

The long-only portfolio held only 89 of the 500 stocks. In the Monte Carlo, the long-only portfolio's IR was 57.3% of the unconstrained one, against a TC of 57.8%. The regression of realised performance on realised IC gave R² = 0.332, against TC² = 0.334. The authors conclude that "TC values as low as 30 percent may be common among long-only U.S. equity managers".

## Where the claims go beyond the evidence

**One universe, one risk model, one date, synthetic forecasts.** All the numbers come from the S&P 500 with Barra's covariances at one date, and forecasts drawn with an IC of 0.067. The authors say the results are invariant to the period, but they show no second date.

**No experiment varies the number of assets.** N is 500 throughout. The authors say the law is accurate "for a large portfolio of securities, such as the S&P 500". A note warns that with two stocks the residuals are perfectly correlated, so the approximation fails as N shrinks.

**The law is approximate.** It assumes uncorrelated residuals, no budget constraint and active weights with a mean of zero. The authors write that they are "unable to state any general bounds on the accuracy" for other benchmarks.

**A typo in the text.** For TC = 0.3, page 59 says the remaining noise is 81%, and page 61 says 91%. With TC² = 0.09, 91% is correct.

**Constraints can earn their cost.** A note says some constraints guard against estimation error. So a lower TC can be worth it, and the article does not measure that trade.

## Use in this repo

**A pool of strategies is long only.** `portfolios.py` gives each strategy a weight of zero or more. So a portfolio that tilts toward strategies with better forecasts loses part of that skill, as long-only stock portfolios do here. For #614 the loss matters only for a portfolio that uses forecasts, such as Black–Litterman's views (`black-litterman.md`). Minimum variance and inverse volatility use no forecasts, so they have no TC to report.

**Ten strategies make TC noisy.** Each realised correlation in the decomposition has a standard deviation of about 1/√N. With 500 stocks that is 0.045. With 10 strategies it is about 0.32, so one period's split into signal and noise says almost nothing. The ex-ante TC, computed from the weights, is still exact, and #614 can report it for a forecast-based portfolio.

**Inside a strategy it matters more.** A strategy that ranks many stocks and holds a few, long only, with caps, is the article's case. The value checklists and stock strategies of #425 work that way. The transfer coefficient between each strategy's scores and its positions shows how much of its signal reaches the book. #773 reports it, where a strategy exposes its scores.

**Each constraint is a trial.** Long only, the cap on each position, the turnover limit, the rebalance interval and each neutrality constraint change TC. In #612's specs each is a parameter, and each run is a trial in the ledger (#7).
