# A Simple Approximate Long-Memory Model of Realized Volatility

**Citation.** Fulvio Corsi (University of Lugano and Swiss Finance Institute). "A Simple Approximate Long-Memory Model of Realized Volatility." *Journal of Financial Econometrics* 7(2), 174–196, 2009. [doi.org/10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001). Received 7 July 2008, revised 31 December 2008, accepted 14 January 2009, Advance Access publication 19 February 2009. Earlier drafts circulated as "A Simple Long Memory Model of Realized Volatility." The paper discloses no funding and links no code or data. USD/CHF quotes come from the Reuters FXFX screen. The paper does not name the S&P 500 or 30-year US Treasury bond futures vendors.

**Mismatches.** Crossref lists `published-online` as 7 November 2008, earlier than the PDF's revised and accepted dates. Crossref's `created` date, 19 February 2009, matches the PDF's Advance Access date. Inside the PDF, Figure 8's caption ends USD/CHF in July 2003, while Section 3.1 and Table 2 say December 2003 (3,599 days). In Table 5, T-Bond AR(3) at two weeks prints 2.406, 1.909 and 0.316, identical to USD/CHF AR(3) at two weeks.

**Status.** **Used.** [`scripts/gdelt_volume_model.py`](../../scripts/gdelt_volume_model.py) and [`scripts/gdelt_volume_study.py`](../../scripts/gdelt_volume_study.py) use Corsi's HAR model as the volatility and volume baseline in [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md). Open issue #2076 reuses the same baseline for overnight news counts.

**Read.** Read on 2026-12-05 through a `web-fetch` subagent from the 23-page published PDF hosted on a WU Vienna course archive. The subagent also checked Crossref and RePEc. It extracted all 23 pages with `pdftotext` and read Sections 1 to 4, all 16 footnotes, Tables 1 to 5 and the 37 references verbatim. Because `pdftotext` dropped math symbols, the subagent rendered 10 pages to PNG and visually checked every equation and table. The subagent did not inspect Figures 4 to 9 as images, only through their captions and prose. I checked the extracted text for Sections 2.3 and 3 directly.

## Summary

**Claim.** Market participants trade at different horizons, from intraday dealers to monthly portfolio managers. An additive three-component cascade of daily, weekly and monthly realised volatility produces a linear autoregression, HAR-RV, fitted by ordinary least squares. Although HAR-RV has short memory in the limit, it reproduces long memory, fat tails and self-similarity in simulation and forecasts well out of sample.

**Method.**

- **Target variable.** Corsi defines integrated variance as $IV_t^{(d)} = \int_{t-1d}^t \sigma^2(\omega)\,d\omega$ and realised volatility as its square root, $RV_t^{(d)} = \sqrt{\sum_{j=0}^{M-1} r_{t-j\Delta}^2}$, annualised. Every equation, simulation and table uses levels of **realised volatility (standard deviation)**, not variance and not logs. Section 2.3 (p. 179) remarks that "analogous models could be written for the variance or for its logarithmic transformation." Footnote 9 notes that logs ensure positivity. Corsi estimates neither variant.
- **Weekly and monthly terms.** Both are simple arithmetic averages of daily realised volatilities: $RV_t^{(w)} = \frac{1}{5}(RV_t^{(d)} + \dots + RV_{t-4d}^{(d)})$ over 5 trading days, and $RV_t^{(m)}$ over 22 trading days. Footnote 4 notes that by Jensen's inequality this average differs from exact multiperiod realised volatility. Corsi calls the gap immaterial and notes that it makes HAR(3) a restricted AR(22) with 19 restrictions.
- **HAR(3)-RV equation.** $RV_{t+1d}^{(d)} = c + \beta^{(d)} RV_t^{(d)} + \beta^{(w)} RV_t^{(w)} + \beta^{(m)} RV_t^{(m)} + \omega_{t+1d}$. Corsi fits it by OLS, with Newey–West standard errors of lag order 5 in Table 2.
- **Simulation.** One path of 150,000 daily observations (600 years) at 2-hour intervals ($M = 12$ per day), with $\beta^{(d)} = 0.36$, $\beta^{(w)} = 0.28$ and $\beta^{(m)} = 0.28$. The paper omits the intercept $c$, the innovation variance, the left-tail truncation bound and the seed.
- **Empirical data.** Three tick-by-tick series: USD/CHF spot log mid-quotes from Reuters FXFX (Dec 1989–Dec 2003, 3,599 days, excluding Fri 21:00 to Sun 22:00 GMT). It also uses S&P 500 futures transactions (Jan 1990–Jul 2007, 4,344 days) and 30-year US T-Bond futures (Jan 1990–Oct 2003, 3,391 days). Daily RV uses the two-scales estimator (TSRV) of Zhang, Aït-Sahalia and Mykland (2005) with a 10-tick slower scale.
- **Baselines and forecasts.** Table 3 tests HAR(3) against unrestricted AR(22) by F-test, AIC and BIC. Tables 4 and 5 compare AR(1), AR(3), two-step ARFIMA(5, $d$, 0) and HAR(3) on RMSE, MAE and Mincer–Zarnowitz (MZ) $R^2$. No GARCH, FIGARCH, stochastic-volatility or random-walk model appears in any table. Table 5 re-estimates AR(1), AR(3) and HAR(3) daily on a 1,000-day moving window at 1-day, 1-week and 2-week horizons. For ARFIMA, Corsi estimates $d$ once on the full sample via GPH and applies a Taylor cutoff of 1,000. He then re-estimates AR(5) on a moving window of about 250 days.

**Findings, as the source reports them.**

In-sample HAR(3) OLS coefficients and Newey–West (order 5) t-statistics (Table 2, annualised percentage scale):

| Parameter | USD/CHF ($N = 3,599$) | S&P 500 ($N = 4,344$) | T-Bond ($N = 3,391$) |
| --- | --- | --- | --- |
| $c$ | 1.121 (5.404) | 0.781 (4.065) | 1.494 (6.475) |
| $\beta^{(d)}$ | 0.352 (13.501) | 0.372 (9.858) | 0.039 (1.672) |
| $\beta^{(w)}$ | 0.323 (7.509) | 0.343 (7.263) | 0.412 (8.941) |
| $\beta^{(m)}$ | 0.235 (6.301) | 0.224 (6.467) | 0.361 (7.987) |

Goodness of fit and simulation (Tables 1 and 3):

| Setting | Measure | Value |
| --- | --- | --- |
| Table 1, USD/CHF vs simulated HAR(3) | Return kurtosis: daily / weekly / monthly | 4.74, 3.82, 3.24 vs 4.89, 3.90, 3.50 |
| Table 3, AR(22) vs HAR(3), USD/CHF | F-stat (1% crit) / AIC / BIC | 2.801 (1.910) / 1.929 vs 1.928 / 1.969 vs 1.935 |
| Table 3, AR(22) vs HAR(3), S&P 500 | F-stat (1% crit) / AIC / BIC | 3.498 (1.909) / 2.577 vs 2.579 / 2.611 vs 2.585 |
| Table 3, AR(22) vs HAR(3), T-Bond | F-stat (1% crit) / AIC / BIC | 4.585 (1.912) / 1.898 vs 1.903 / 1.938 vs 1.910 |

In-sample 1-day-ahead performance (Table 4):

| Model | USD/CHF RMSE / MAE / $R^2$ | S&P 500 RMSE / MAE / $R^2$ | T-Bond RMSE / MAE / $R^2$ |
| --- | --- | --- | --- |
| AR(1) | 2.803 / 1.938 / 0.493 | 3.927 / 2.542 / 0.648 | 2.770 / 2.080 / 0.109 |
| AR(3) | 2.675 / 1.830 / 0.539 | 3.690 / 2.364 / 0.691 | 2.683 / 2.010 / 0.166 |
| ARFIMA(5, $d$, 0) | 2.649 / 1.765 / 0.559 | 3.611 / 2.316 / 0.703 | 2.580 / 1.919 / 0.237 |
| HAR(3) | 2.607 / 1.757 / 0.565 | 3.605 / 2.305 / 0.707 | 2.576 / 1.905 / 0.236 |

Out-of-sample rolling-window forecasts (Table 5):

| Asset and model | 1-day RMSE / MAE / $R^2$ | 1-week RMSE / MAE / $R^2$ | 2-week RMSE / MAE / $R^2$ |
| --- | --- | --- | --- |
| USD/CHF AR(1) | 2.540 / 1.796 / 0.497 | 2.699 / 2.089 / 0.213 | 2.764 / 2.178 / 0.038 |
| USD/CHF AR(3) | 2.459 / 1.699 / 0.530 | 2.194 / 1.673 / 0.523 | 2.406 / 1.909 / 0.316 |
| USD/CHF ARFIMA | 2.430 / 1.674 / 0.546 | 1.864 / 1.362 / 0.611 | 1.812 / 1.360 / 0.576 |
| USD/CHF HAR(3) | 2.377 / 1.622 / 0.551 | 1.878 / 1.361 / 0.609 | 1.829 / 1.381 / 0.570 |
| S&P 500 AR(1) | 4.170 / 2.669 / 0.640 | 4.878 / 3.550 / 0.323 | 5.273 / 4.012 / 0.166 |
| S&P 500 AR(3) | 3.953 / 2.518 / 0.680 | 3.783 / 2.583 / 0.613 | 4.381 / 3.184 / 0.408 |
| S&P 500 ARFIMA | 4.085 / 2.762 / 0.651 | 3.409 / 2.403 / 0.678 | 3.502 / 2.478 / 0.633 |
| S&P 500 HAR(3) | 3.873 / 2.475 / 0.696 | 3.352 / 2.237 / 0.698 | 3.539 / 2.437 / 0.627 |
| T-Bond AR(1) | 2.746 / 2.044 / 0.152 | 1.971 / 1.505 / 0.076 | 1.797 / 1.388 / 0.075 |
| T-Bond AR(3) | 2.672 / 1.984 / 0.197 | 1.820 / 1.396 / 0.246 | 2.406 / 1.909 / 0.316 |
| T-Bond ARFIMA | 2.587 / 1.914 / 0.256 | 1.505 / 1.140 / 0.442 | 1.371 / 1.024 / 0.445 |
| T-Bond HAR(3) | 2.568 / 1.886 / 0.264 | 1.516 / 1.153 / 0.440 | 1.401 / 1.052 / 0.438 |

## Where the claims go beyond the evidence

**No GARCH baseline in any table.** The introduction motivates HAR-RV against GARCH and stochastic volatility, citing Andersen et al. (2003). The paper estimates no GARCH(1,1), FIGARCH or stochastic-volatility model. All empirical comparisons run against AR(1), AR(3), AR(22) and ARFIMA(5, $d$, 0) on realised volatility.

**No statistical test of forecast differences.** Tables 4 and 5 report point values of RMSE, MAE and MZ $R^2$ with no Diebold–Mariano test, model confidence set or standard errors. At 1-week and 2-week horizons, HAR(3) and ARFIMA differ by 0.5% to 2.2% in RMSE. ARFIMA edges HAR(3) on RMSE and $R^2$ in five of six multi-week cells. The paper can't tell whether those small gaps are real.

**The ARFIMA benchmark uses full-sample look-ahead and a tuned window.** Corsi estimates $d$ on the full sample before computing "out-of-sample" ARFIMA forecasts. He also picks "about 250 days" as the "optimal length of the moving window" for AR(5). He discloses the full-sample $d$ in Footnote 16. That choice makes ARFIMA's multi-week edge harder to interpret and weakens the comparison.

**Unspecified forecast details and no economic test.** The paper omits the exact out-of-sample start dates and observation counts. It does not say whether multi-week forecasts use iterated or direct regressions. It also omits MZ intercepts and slopes ($b_0, b_1$). There is no QLIKE loss and no trading, hedging or risk-sizing test.

**Incomplete simulation spec and printed table error.** The Monte Carlo section omits $c$, the innovation distribution, the truncation rule and the seed. The published PDF repeats USD/CHF AR(3) 2-week numbers verbatim in the T-Bond AR(3) 2-week row of Table 5. It also gives two different end dates for USD/CHF.

**Joint restriction tests reject HAR(3) on all three series.** Table 3's F-tests reject the 19 HAR restrictions against AR(22) at the 1% level for every asset. The F-statistics are 2.801, 3.498 and 4.585 against critical values near 1.91. Only BIC favors HAR(3), while AIC is nearly tied.

**Credit.** Corsi states clearly that HAR-RV is approximate long memory, not formally long memory. He discloses the full-sample $d$ look-ahead in Footnote 16 and the Jensen's inequality gap in Footnote 4. He also notes the need for unbiased RV estimators in Footnote 10 and the residual heteroskedasticity in Figure 8. He tests three asset classes over 13 to 17 years of tick data.

## Use in this repo

**Point 1: exact HAR form versus the repo's implementation.** `scripts/gdelt_volume_model.py` defines `WEEK, MONTH = 5, 22` and averages days $t-4$ to $t$ and $t-21$ to $t$ in `har()`. That matches Corsi's Equation (4) and Section 3.2 exactly. However, Corsi's published model uses levels of **realised volatility (standard deviation)**. By contrast, `scripts/gdelt_volume_model.py` models **log Parkinson variance** $\ln \sigma^2_{i,t}$ and exponentiates with $\exp(\hat y + s^2/2)$. Corsi mentions variance and log forms only in passing (p. 179 and Footnote 9) and tests neither. Line 26 of `papers/news-count-volatility/README.md` says Corsi "regresses the next day's realised variance" on the day's, week's and month's means. When #2076 revises that paper, it should fix that sentence. Corsi estimated HAR on realised volatility (standard deviation) and mentioned variance and log forms only as extensions.

**Point 2: GARCH and ARFIMA comparisons.** Corsi (2009) does not test GARCH, so citing it as proof that HAR beats GARCH fails. Against ARFIMA(5, $d$, 0), HAR(3) wins at 1 day on all three assets. For S&P 500 futures, OOS RMSE is 3.873 against 4.085 and $R^2$ is 0.696 against 0.651. At 1 and 2 weeks, HAR(3) stays within 1% to 2% of ARFIMA while needing only OLS. That aligns with [`stochastic-processes-calculus.md`](stochastic-processes-calculus.md), where HAR sits within 0.4% to 1.9% of FI(0.5) on S&P 500 log volatility. It backs HAR as a simple 1-day baseline for [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) and [`neural-sde-volatility-forecasting.md`](neural-sde-volatility-forecasting.md). Still, `papers/news-count-volatility/README.md` is right to list "one baseline" (no GARCH or EWMA) among its limitations.

**Point 3: daily and range-based proxies.** Corsi (2009) says nothing about Parkinson or any other daily range proxy. He computes daily RV from tick-by-tick data with Zhang, Aït-Sahalia and Mykland's (2005) two-scales estimator. Section 3.2 and Footnote 10 show what happens when daily RV is noisy. On T-Bond futures, lower tick frequency and microstructure noise pull $\beta^{(d)}$ down to 0.039 ($t = 1.672$). Weight shifts to $\beta^{(w)} = 0.412$ and $\beta^{(m)} = 0.361$, and 1-day $R^2$ drops to 0.264. The repo sees the same shift with Parkinson's daily range proxy in `papers/news-count-volatility/README.md` (Table 3). Across 35 refits, $\beta_d$ is 0.164 to 0.206, $\beta_w$ is 0.249 to 0.311 and $\beta_m$ is 0.384 to 0.469. The daily proxy's noise shifts weight onto the 22-day average, just as Corsi predicts.

**No trading test, and no new strategy issue.** Corsi (2009) scores statistical accuracy only. In [`volatility-managed-spy`](../../papers/volatility-managed-spy/README.md) (Table 1), an expanding AR(1) log-variance forecast replaced trailing monthly variance. At a 1.5× cap, SPY's net excess Sharpe ratio moved from 0.63 ± 0.17 to 0.64 ± 0.17. So HAR stays a forecasting baseline for research studies (#1987, #2076) and the checklist in [`wavelet-arima-garch-volatility.md`](wavelet-arima-garch-volatility.md). It does not justify opening a new HAR trading strategy. A note on #2076 records the wording fix for `papers/news-count-volatility/README.md` and the proxy-noise effect on $\beta_d$.
