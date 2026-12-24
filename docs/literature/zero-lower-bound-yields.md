# Measuring the Effect of the Zero Lower Bound on Medium- and Longer-Term Interest Rates

**Citation.** Eric T. Swanson (University of California, Irvine) and John C. Williams (Federal Reserve Bank of San Francisco). "Measuring the Effect of the Zero Lower Bound on Medium- and Longer-Term Interest Rates." *American Economic Review* 104(10), October 2014, pp. 3154–3185. [doi.org/10.1257/aer.104.10.3154](https://doi.org/10.1257/aer.104.10.3154). Author archive of the published article: [sites.socsci.uci.edu/~swanson2/papers/hfzb.pdf](https://sites.socsci.uci.edu/~swanson2/papers/hfzb.pdf). Replication package: [doi.org/10.3886/E112695V1](https://doi.org/10.3886/E112695V1). Online Appendix: [aeaweb.org/articles/materials/3338](https://www.aeaweb.org/articles/materials/3338). Both authors worked at the Federal Reserve Bank of San Francisco during the research. Their disclosure statement reports no outside financial support and no relevant financial interests. The article states that its opinions do not represent the views of the Federal Reserve System. The earlier Federal Reserve Bank of San Francisco Working Paper is 2012-02 (revised January 2013). In Table 2, the published article replaces the working paper's Wald test for constant announcement weights with a continuous-updating GMM *J*-test.

**Status.** **Planned.** #3791 tests a volatility-scaled `DGS2` shock exit on gold so the rule adapts across zero-lower-bound and normal regimes. No code in the repository depends on this paper yet.

**Read.** Read on 2026-12-21 through a reader subagent from the published *American Economic Review* PDF (pp. 3154–3185), the three-page Online Appendix, and the Author Disclosure Statement. The subagent read the abstract, Sections I through V, all three tables, all 28 footnotes, and the appendix text verbatim. It also inspected Figure 3 visually. It did not inspect the visual plots of Figures 1, 2, 4 through 8, A1, or A2. It also did not download the openICPSR replication zip.

## Summary

**Claim.** Standard macroeconomic models treat the zero lower bound on overnight interest rates as an immediate brake on monetary policy. Swanson and Williams test whether the zero lower bound constrained US Treasury yields from 2008 to 2012. They measure how strongly yields moved on macroeconomic news. They find that 1- and 2-year Treasury yields remained unconstrained through 2008–2010 and became constrained only from late 2011. Five- and 10-year yields stayed essentially unconstrained through 2012.

**Method.**

- **Illustrative model.** Section I builds a three-equation New Keynesian model with a Taylor rule bounded at zero and expectations-hypothesis yields. The model predicts that attenuation is largest at short maturities, symmetric for small positive and negative shocks, and roughly proportionate across shocks of similar persistence.
- **Announcements and sample.** Section II uses 12 scheduled US macroeconomic releases from January 1990 through December 2012 (2,829 announcement days). Surprises equal the actual release minus the median survey forecast from Money Market Services and Bloomberg, scaled by each series' historical standard deviation. Consumer confidence and initial claims start in 1991.
- **Yields and futures.** The paper studies daily yield changes on 3-month, 6-month, 1-year, 2-year, 5-year, and 10-year US Treasuries. Short rates come from the Federal Reserve H.15 release, and 1-, 2-, 5-, and 10-year zero-coupon yields come from the Gürkaynak, Sack, and Wright dataset. Section IV also tests Eurodollar futures (1 to 8 quarters ahead), Eurodollar options, Blue Chip Financial Forecasts, and the NY Fed Primary Dealer Survey.
- **Nonlinear sensitivity model.** Benchmark regressions (1990–2000, $N = 1{,}303$) estimate $\Delta y_t = \alpha + \beta X_t + \varepsilon_t$. Full-sample nonlinear least squares (Equation 9) estimates $\Delta y_t = \gamma^{\tau_i} + \delta^{\tau_i} \beta X_t + \varepsilon_t$ with one scalar sensitivity $\delta^{\tau_i}$ per calendar year. The authors normalize $\delta^{\tau_i}$ to average 1 over 1990–2000.
- **Rolling windows and inference.** Equation 10 regresses $\Delta y_t$ on $\hat{X}_t = \hat{\beta} X_t$ over centered one-year rolling windows for each business day $\tau$. The authors compute heteroskedasticity-consistent standard errors and adjust rolling standard errors for two-stage estimation of $\hat{\beta}$. A period counts as constrained when $\hat{\delta}^\tau$ falls below 1 at the 1% level. It counts as fully constrained when it also fails to reject $\delta^\tau = 0$ at the 5% level.
- **Level versus uncertainty.** Section IV.D replaces $\delta^{\tau_i}$ with a linear function of the yield level and monetary policy uncertainty. Uncertainty equals the 80th-to-20th percentile range of 1-year-ahead Eurodollar options.

**Findings, as the source reports them.** All numbers come verbatim from Tables 1, 2, and 3 and the text of Sections III and IV.

| Setting | Measure | Value |
| --- | --- | --- |
| Benchmark 1990–2000, $N = 1{,}303$ (Table 1) | Nonfarm payrolls effect (bp per 1 SD) | 2.44 (3m, $t=4.41$), 4.56 (2y, $t=7.02$), 2.86 (10y, $t=4.03$) |
| Benchmark 1990–2000, $N = 1{,}303$ (Table 1) | Initial claims effect (bp per 1 SD) | −0.29 (3m, $t=-1.36$), −0.63 (2y, $t=-2.42$), −0.39 (10y, $t=-1.43$) |
| Benchmark 1990–2000, $N = 1{,}303$ (Table 1) | Regression $R^2$ (joint $H_0: \beta = 0$) | 0.07 (3m, $p<10^{-8}$), 0.19 (2y, $p<10^{-16}$), 0.09 (10y, $p<10^{-16}$) |
| Full sample 1990–2012, $N = 2{,}829$ (Table 2) | Nonfarm payrolls effect (bp per 1 SD) | 3.03 (3m, $t=7.67$), 4.79 (2y, $t=9.54$), 2.95 (10y, $t=6.79$) |
| Full sample 1990–2012 (Table 2) | $H_0: \beta$ constant (GMM *J*-test $p$) | 0.598 (3m), 0.265 (2y), 0.630 (10y) |
| Full sample 1990–2012 (Table 2) | $H_0: \delta$ symmetric ($p$-value) | 0.095 (3m, 0.709 without 2008-10-20), 0.310 (2y), 0.319 (10y) |
| Full sample 1990–2012 (Table 2) | $H_0: \delta^{\tau_i} = 1$ all years ($p$-value) | $< 10^{-16}$ (3m), $< 10^{-16}$ (2y), 0.015 (10y) |
| Rolling $\hat{\delta}^\tau$, 3m and 6m Treasuries (Fig. 3A–B) | Constrained window | Spring 2009 through end of 2012 (also 2003–2004 for 3m) |
| Rolling $\hat{\delta}^\tau$, 1-year Treasury (Fig. 3C) | Constrained window | Below 1 from 2010, indistinguishable from 0 from late 2011 |
| Rolling $\hat{\delta}^\tau$, 2-year Treasury (Fig. 3D) | Constrained window | Unconstrained 2008–2010, below 1 from late 2011, near 0 in late 2012 |
| Rolling $\hat{\delta}^\tau$, 5y and 10y Treasuries (Fig. 3E–F) | Constrained window | Unconstrained through 2012 (5y dips only in final weeks of 2012) |
| Blue Chip survey (Section IV.A) | Median expected time to lift-off | 2–5 quarters (Dec 2008–Aug 2011), jumping to 7+ quarters after Aug 9, 2011 |
| NY Fed Primary Dealer Survey (fn. 19) | Median expected time to lift-off | 5 quarters (Aug 2011) to 9 quarters (Sep 2011) |
| Eurodollar options, 5 quarters ahead (Section IV.A) | Risk-neutral $P(\text{FFR} < 50\text{ bp})$ | $<10\%$ pre-Sep 2008, 20–45% to mid-2010, jumping to ~85% in Aug 2011 |
| Level vs. uncertainty, 2-year (Table 3) | Joint slope $\phi$ ($R^2 = 0.19$) | Yield level −0.023 ($t=-0.72$), uncertainty 0.332 ($t=4.58$) |

## Where the claims go beyond the evidence

**No annual table of $\hat{\delta}^{\tau_i}$ values.** The published article shows time-varying sensitivity only in Figure 3 and Figure 6, without printing a table of annual estimates or confidence bounds. A reader must download the openICPSR replication package to recover exact yearly numbers.

**One country and one zero-lower-bound episode.** The empirical results cover only US rates through December 2012. They stop before the 2013–2015 tail of the first zero-lower-bound spell and before the 2020–2021 spell. Footnote 4 notes that the authors omit Japan for lack of pre-ZLB surprise data.

**Rolling windows overlap without a joint multiple-testing correction.** Equation 10 estimates $\hat{\delta}^\tau$ on centered one-year rolling windows across more than 5,000 business days. The authors use a conservative 1% threshold for $\hat{\delta}^\tau < 1$, which helps, but they apply no formal family-wise or false-discovery correction across $\tau$. Endpoint windows also truncate to six months at the start of 1990 and the end of 2012.

**Cannot separate the zero lower bound from forward guidance.** The authors state in Section IV.A that the test cannot separate an exogenous zero-lower-bound constraint from voluntary FOMC calendar commitments. Both mechanisms compress $\hat{\delta}^\tau$, and the sharp late-2011 drop coincides directly with the August 9, 2011 "at least through mid-2013" statement.

**Non-ZLB drivers can produce false positives.** Section IV.D shows that monetary policy uncertainty drives out yield level in Table 3, and sensitivity exceeded 2.0 on 2-year yields in 2004 and 2007–2008. The authors warn that their test can reject $\delta^\tau = 1$ outside zero-lower-bound episodes, citing UK gilts in 2005 from their companion paper.

**Low daily explanatory power.** Announcement surprises explain less than 20% of daily yield variance ($R^2$ of 0.07 to 0.19). Headline releases omit revisions and subcomponents. On 5- and 10-year yields, large-scale asset purchases may also have shifted term premia enough to hide zero-lower-bound attenuation.

**Credit.** The authors test constant announcement weights with a GMM *J*-test and test shock symmetry. They adjust rolling standard errors for two-stage estimation. They also cross-check against Eurodollar futures, options, and two independent surveys, and state their identification limits plainly.

## Use in this repo

**Confirmation of `DGS2.md` and `DGS1.md` (points 1 and 2).** The paper's timing matches the empirical record in [`docs/tickers/DGS2.md`](../tickers/DGS2.md) and [`docs/tickers/DGS1.md`](../tickers/DGS1.md). Two-year yields stayed responsive to macro news through 2008–2010 and hit the zero lower bound only after the August 2011 calendar guidance. One-year yields attenuated earlier, starting in 2010, and became unresponsive from late 2011. Five- and 10-year yields stayed responsive throughout 2008–2012.

**Fixed basis-point thresholds break under zero-lower-bound compression (point 3).** I checked FRED `DGS2` and `DGS1` in our local store through 2026-12-17 across rate regimes. This is my own check, not the paper's. It tests both fixed thresholds from our `DGS2` rules: a 20-bar rise above 0.50 points (`gold-two-year-yield-shock-exit`) and a 28-day move of at least 0.10 points (`kalshi-payrolls-two-year-yield`).

| `DGS2` regime | Business days | Mean yield | Daily SD | 20-bar rise $> 0.50$ | 28-day move $\ge 0.10$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1990–2000 (benchmark) | 2,754 | 5.84% | 0.0586 | 4.1% (112) | 73.9% (2,036) |
| 2001–2007 (pre-crisis) | 1,749 | 3.36% | 0.0632 | 2.3% (41) | 68.6% (1,200) |
| 2008-12-16 to 2011-08-08 (ZLB, pre-guidance) | 663 | 0.77% | 0.0443 | 0.0% (0) | 54.3% (360) |
| 2011-08-09 to 2015-12-15 (ZLB, constrained) | 1,089 | 0.41% | 0.0236 | 0.0% (0) | 18.8% (205) |
| 2020-03-16 to 2021-12-31 (COVID ZLB) | 452 | 0.22% | 0.0229 | 0.0% (0) | 17.7% (80) |
| 2022-01-01 to 2026-12-17 (post-ZLB) | 1,239 | 3.98% | 0.0709 | 8.4% (104) | 67.5% (836) |

The break on 2011-08-09 is sharp. Daily `DGS2` volatility stayed at 0.0443 in 2008–2011 before halving to 0.0236 in 2011–2015 and 0.0229 in 2020–2021. On `DGS1`, daily volatility compressed earlier, from 0.0509 in 1990–2000 to 0.0187 in 2008–2011 and 0.0124 in 2011–2015, matching Panel C of Figure 3.

**Impact on `gold-two-year-yield-shock-exit`.** This candidate strategy ([`gold-two-year-yield-shock-exit.yaml`](../../registry/strategies/gold-two-year-yield-shock-exit.yaml), 2004–2026, net Sharpe +0.51 against +0.50 for `GLD`) exits gold when `DGS2` rises more than 0.50 points in 20 bars. That fixed threshold fired zero times during 2008–2015 and 2020–2021, which is more than nine years of its sample. That explains why the strategy stayed in `GLD` on 97.3% of days (`docs/tickers/DGS2.md` §6). #3791 tracks testing the volatility-scaled alternative from `docs/tickers/DGS2.md` §8. That rule exits gold when the 20-day rise exceeds 2.5 trailing 252-day standard deviations.

**Impact on `kalshi-payrolls-two-year-yield`.** This strategy ([`kalshi-payrolls-two-year-yield.yaml`](../../registry/strategies/kalshi-payrolls-two-year-yield.yaml), 2023–2026, net Sharpe +0.36, DSR 0.758, rejected since #4034) trades Kalshi payrolls markets after a 0.10-point 28-day move in `DGS2`. Its choice of `DGS2` fits Table 1 and Table 2. Nonfarm payrolls moves 2-year yields more than any other indicator, at 4.56 to 4.79 bp per standard deviation. However, its 2023–2026 backtest ran entirely in the post-ZLB regime, where `|d28| >= 0.10` held on 67.5% of days. Under a constrained zero-lower-bound regime, that trigger rate drops to 17.7%–18.8%. That drop cuts trade frequency by roughly three-quarters and leaves the rule mostly idle.

**Impact on `ief-jobless-claims-easing`.** This rejected strategy ([`ief-jobless-claims-easing.yaml`](../../registry/strategies/ief-jobless-claims-easing.yaml), 2002–2026, net Sharpe +0.03 against +0.20 for `IEF`) compares `DGS2` to its trailing 126-day mean rather than a fixed jump. A moving-average filter does not freeze completely at zero. Still, Table 1 shows that initial claims move 2-year yields by only −0.63 bp per standard deviation. When $\delta^\tau$ approaches zero, `DGS2` also stops conveying policy-path news.

**Data note on H.15 versus Gürkaynak–Sack–Wright.** Our store holds FRED H.15 constant-maturity par yields (`DGS1`, `DGS2`, `DGS5`, `DGS10`), whereas Swanson and Williams use Gürkaynak–Sack–Wright zero-coupon yields for 1- to 10-year maturities. Both series compress together near the zero lower bound. However, par yields carry coupon effects and the two-day ALFRED release lag documented in `docs/tickers/DGS2.md` §3.
