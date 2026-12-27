# Expected Stock Returns and Variance Risk Premia

**Citation.** Tim Bollerslev (Duke University, NBER and CREATES), George Tauchen (Duke University) and Hao Zhou (Federal Reserve Board). "Expected Stock Returns and Variance Risk Premia". *Review of Financial Studies* 22(11), November 2009, pp. 4463–4492. [doi.org/10.1093/rfs/hhp008](https://doi.org/10.1093/rfs/hhp008). Online publication was on 12 February 2009. Crossref checks out on these details and lists no correction or retraction. The issue's citation matches the published article and omits page numbers. Data come from the Institute of Financial Markets (five-minute S&P 500 returns), CBOE (VIX) and Standard & Poor's (P/E and dividend yields). Interest rates and credit spreads come from FRED, and `CAY` comes from Lettau and Ludvigson's website. The paper gives no code or data links and states that further tables are available on request. Bollerslev received funding from an NSF grant to the NBER and from CREATES (Danish National Research Foundation). The paper disclaims Federal Reserve Board endorsement.

**Status.** **Used.** `registry/strategies/vwehx-variance-premium.yaml` cites this paper as its source for a quarterly high-yield bond rule. `registry/strategies/hyg-variance-premium-hourly.yaml` revises it with hourly returns, and was rejected. Follow-up issue #4025 would test the paper's original equity claim on `SPY` out of sample.

**Read.** Read on 2026-12-24 from CREATES Research Paper 2008-48 (July 2008, 43 pages, [rp08_48.pdf](https://repec.econ.au.dk/repec/creates/rp/08/rp08_48.pdf)). The Duke University link to the published RFS PDF timed out. One subagent extracted the PDF with `pdftotext` and `pdftotext -layout` and read every section, footnote and table verbatim. I checked Tables 1 to 6 directly against the layout extract. Crossref checked the published RFS 22(11) metadata. Post-2009 papers by the authors and others appear below from web search and Crossref metadata only. I did not read their full texts.

## Summary

**Claim.** The variance risk premium, defined as model-free option-implied variance minus realised variance, predicts aggregate US stock returns. The predictive power peaks at one quarter, where it beats valuation ratios, credit spreads and interest-rate variables.

**Method.**

- **Equilibrium model.** The authors extend Bansal and Yaron's (2004) long-run risks model with Epstein–Zin recursive preferences (`γ > 1`, `ψ > 1`) and stochastic volatility of volatility. Time-varying economic uncertainty drives a positive variance risk premium that forecasts future equity returns.
- **Implied variance (`IV_t`).** The squared "new" CBOE VIX index on S&P 500 options (30-day model-free horizon), scaled to monthly percentage-squared units (`VIX² / 12`). Table 1 reports a mean of 33.23, which corresponds to 19.97% annualised volatility.
- **Realised variance (`RV_t`).** The authors sum squared five-minute S&P 500 log returns from 9:30am to 4:00pm (78 returns a day) plus the close-to-open return. Over a typical 22-day month, that gives 1,716 returns, reported in monthly percentage-squared units.
- **Variance risk premium (`VRP_t`).** `IV_t − RV_t`, observable at month end `t` without a forecasting model. It pairs forward-looking implied variance over `[t, t+1]` with trailing realised variance over `[t−1, t]`.
- **Sample and data.** Monthly observations from January 1990 through December 2007 (216 months). Excess returns are S&P 500 log returns over the three-month Treasury bill rate, annualised by multiplying monthly returns by 12.
- **Regressions and controls.** Overlapping multi-horizon OLS regressions of annualised excess returns over 1 to 24 months on `VRP_t`, with Hodrick (1992) overlap-adjusted t-statistics. Competitors include `IV_t`, `RV_t`, `log(P/E)`, `log(P/D)`, Moody's BAA minus AAA default spread (`DFSP`), 10-year minus 3-month term spread (`TMSP`), stochastically de-trended bill rate (`RREL`) and `CAY`.
- **Alternative measures.** Section 4.2 repeats the quarterly regression with Black–Scholes implied variance (`IV*`), daily-return realised variance (`RV*`), volatility differences (`√IV − √RV`), and an expected premium (`EVRP`) using a full-sample HAR-RV forecast.

**Findings, as the source reports them.** All variance variables are in monthly percentage-squared units. The tables report annualised percentage returns. Tables 3 to 5 scale `P/E`, `P/D` and `DFSP` by 12.

| Setting | Measure | Number |
| --- | --- | --- |
| Table 1, Jan 1990–Dec 2007 (216 months) | mean excess return / std dev | 6.44 / 47.19 |
| Table 1 | mean `IV_t` / `RV_t` / `IV_t − RV_t` | 33.23 / 14.93 / 18.30 |
| Table 1 | std dev / AR(1) of `IV_t − RV_t` | 15.13 / 0.49 |
| Table 2, 1-month horizon | constant (t) / slope (t) / adj. R² | −0.55 (−0.13) / 0.39 (1.76) / 1.07% |
| Table 2, 3-month (quarter) | constant (t) / slope (t) / adj. R² | −2.08 (−0.56) / 0.47 (2.86) / 6.82% |
| Table 2, 6-month horizon | constant (t) / slope (t) / adj. R² | 1.12 (0.33) / 0.30 (2.15) / 5.42% |
| Table 2, 12-month horizon | constant (t) / slope (t) / adj. R² | 4.62 (1.50) / 0.12 (1.00) / 1.23% |
| Table 2, 24-month horizon | constant (t) / slope (t) / adj. R² | 6.48 (2.07) / 0.01 (0.11) / −0.50% |
| Table 4, quarter, `IV_t` / `RV_t` alone | slope (t) / adj. R² | 0.19 (1.41), 2.49% / 0.00 (0.00), −0.47% |
| Table 4, quarter, `DFSP` alone | slope (t) / adj. R² | −1.39 (−0.90) / 1.18% |
| Table 4, quarter, `VRP + log(P/E)` | `VRP` slope (t) / adj. R² | 0.58 (3.43) / 16.76% |
| Table 4, quarter, `VRP + P/E + TMSP + RREL` | `VRP` slope (t) / adj. R² | 0.70 (4.01) / 19.74% |
| Table 6, quarter, `VRP + RV_t` | `VRP` (t) / `RV_t` (t) / adj. R² | 0.50 (2.91) / −0.11 (−0.41) / 6.78% |
| Sec. 4.2.1, quarter, `IV* − RV*` (daily RV) | slope t / adj. R² | 1.72 / 2.16% |
| Sec. 4.2.2, quarter, `√IV − √RV` | slope t / adj. R² | 2.75 / 6.51% |
| Sec. 4.2.3, quarter, HAR-RV `EVRP` | slope t / adj. R² | 2.27 / 4.27% |

At one quarter, the fitted line is `−2.08 + 0.47 × VRP_t`. It crosses zero at `VRP_t = 2.08 / 0.47 = 4.43` monthly percentage-squared units (about 53.1 annualised percentage-squared units, or 0.92 standard deviations below the sample mean). Because the intercept has `t = −0.56`, zero itself lies well inside one standard error.

## Where the claims go beyond the evidence

**The sample ends before autumn 2008.** The dataset runs from January 1990 through December 2007. It ends nine months before the Lehman collapse, when realised variance surged far above the VIX. The paper runs no subsample split and no test across the 2008 crisis.

**No out-of-sample test or trading backtest.** Every regression is full-sample in-sample OLS. The paper reports no recursive forecast, no Campbell–Thompson out-of-sample R², no transaction costs and no Sharpe ratio. Search summaries of Goyal, Welch & Zafirov (2024, RFS 37(11)) report that VRP predictability weakens out of sample after 2007.

**Overlapping horizons inflate R².** The authors note that 18 years of monthly data create heavy overlap at multi-quarter horizons. They warn that "the estimation results, and especially the R²'s, must be carefully interpreted." They report Hodrick (1992) t-statistics and note a small Stambaugh bias (0.02 for VRP against 0.52 for `P/E`). They run no finite-sample Monte Carlo or bootstrap check.

**The theoretical model does not match the data.** The authors acknowledge that "the magnitudes of the estimated effects appear too large to be fully explained by the new stylized theoretical model." They also note that the model is "not rich enough to be estimated directly with actual data."

**Daily realised variance loses half the signal.** Replacing five-minute intraday returns with daily returns cuts the quarterly adjusted R² from 6.82% to 4.45% (with model-free `IV`) or 2.16% (with Black–Scholes `IV*`). The authors also note approximation error in the CBOE VIX and look-ahead bias in both full-sample `CAY` and full-sample HAR-RV `EVRP`.

**No test of credit spreads or corporate bonds.** The paper tests S&P 500 stock returns only. Moody's `DFSP` appears solely as a control variable in equity regressions, where it is insignificant at every horizon.

## Use in this repo

**Answering #4008 point 1 (sample and measure).** The paper's sample is January 1990 to December 2007 (216 months), not through 2008. It defines `VRP_t` as monthly `VIX² / 12` minus five-minute intraday realised variance over the past month. `registry/strategies/vwehx-variance-premium.yaml` instead reads FRED `VIXCLS` and 21-day daily close-to-close volatility of `SPY`. Section 4.2.2 shows that comparing volatilities (`√IV − √RV`) gives almost the same quarterly fit (`t = 2.75`, adjusted R² 6.51%) as comparing variances, so avoiding squares costs little. Using daily closes rather than five-minute bars does cost precision, as Section 4.2.1 shows.

**Answering #4008 point 2 (one-quarter fit and zero-crossing).** Table 2 gives a quarterly slope of 0.47 (`t = 2.86`) and intercept of −2.08 (`t = −0.56`). The fitted excess equity return crosses zero at `VRP_t = 4.43` monthly percentage-squared units, not at zero. `vwehx-variance-premium` switches at zero, where the paper's point forecast is already −2.08% a year. Switching at zero remains a defensible parameter-free threshold because the intercept has `t = −0.56`. Fitting 4.43 on 1990–2007 would add hindsight.

**Answering #4008 point 3 (autumn 2008 and out of sample).** The paper ends in December 2007 and includes no out-of-sample test. Our own backtest of `vwehx-variance-premium` (`backtests/vwehx-variance-premium.json`, 1993-04-02 to 2026-12-21) illustrates both risks. Its thesis failed because its mean excess return over `VWEHX` was −0.000018 a period. Its monthly Sharpe gap was −0.014 (p = 0.64). Removing Q4 2008 drops its daily-derived Sharpe ratio from +0.54 to +0.55 against the fund's +0.64. After 2009, its raw Sharpe ratio is +0.77 against +0.74, with negative mean excess (−0.002% a period), and its exposure-null p-value is 0.40.

**Answering #4008 point 4 (credit spreads and corporate bonds).** Bollerslev, Tauchen and Zhou (2009) never test credit spreads or corporate bond returns. Extending the rule to `VWEHX` is entirely the strategy's own leap. Search summaries and Crossref metadata show later work by Hao Zhou on credit. Wang, Zhou & Zhou (2013, *Journal of Banking & Finance* 37(10)) test firm-level VRP on corporate CDS spreads. Zhou (2018, *Annual Review of Financial Economics* 10(1)) surveys cross-asset VRP predictability. I did not read either paper verbatim.

**Relation to Carr and Wu (2009).** `docs/literature/variance-risk-premiums.md` reviews Carr and Wu (2009), who measure the 30-day variance swap premium on SPX from 1996 to 2003 using OptionMetrics chains. Their paper documents the sign and size of the premium. Bollerslev, Tauchen and Zhou (2009) test whether its time variation forecasts stock returns.

**Follow-up (#4025).** Because `vwehx-variance-premium` tested high-yield bonds rather than US equities, the repo has not yet tested the paper's own equity claim. Issue #4025 sets up a pre-committed study on `SPY` over 1993 to 2026. It compares the zero switch and the 4.43 threshold before and after 2007, with and without Q4 2008.

**Trials to count (#7).** Any equity or bond VRP study must count each choice as a trial. Those choices are variance vs volatility form, daily vs intraday realised variance, the threshold (0 vs 4.43), the horizon and the asset (`SPY` vs `VWEHX`).
