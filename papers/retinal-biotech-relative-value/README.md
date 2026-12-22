# Beta Hedging, Jump Spillovers, and Fractional Kelly Sizing in Retinal Biopharmaceutical Equities

*Status: published.*

**Status:** Published 2026-12-22. Changes since are in the addenda at the end.

Clinical-stage retinal biopharmaceutical equities exhibit extreme jump volatility around pivotal trial readouts, creating severe drawdowns that standard market hedging may not resolve. Using daily equity returns for Kodiak Sciences (`KOD`), Regeneron Pharmaceuticals (`REGN`), EyePoint Pharmaceuticals (`EYPT`), Ocular Therapeutix (`OCUL`), and the SPDR S&P Biotech ETF (`XBI`) through December 2026, we test three risk-control mechanisms: jump-trimmed sector beta hedging, cross-competitor jump spillovers, and volatility- or Kelly-capped portfolio sizing. Excluding clinical jump days above four standard deviations from rolling `XBI` beta estimation lifts `KOD` hedged annualised return by 3.3 percentage points over ordinary least squares, yet leaves maximum drawdowns above 95% across all three small-cap peers. Conversely, inverse-volatility weighting cuts four-stock retinal drawdown from 71.4% to 54.2% while raising the Sharpe ratio from 0.70 to 0.79, and a 5%-capped quarter-Kelly satellite overlay lifts `XBI` Sharpe from 0.43 to 0.55 with no increase in maximum drawdown. These findings show that sizing limits, rather than sector beta hedging, are the primary risk control for binary clinical equities.

## Introduction

Clinical-stage biotechnology equities behave less like continuous-diffusion stocks and more like portfolios of binary clinical options. A single Phase 3 readout can double a company's valuation overnight or cut more than 80% of its equity value, as Kodiak Sciences experienced after its 2022 DAZZLE failure and subsequent 2026 DAYBREAK and PEAK recoveries. Standard quantitative equity tools—rolling ordinary least squares (OLS) beta hedges, equal-weight baskets, and naive trend rules—frequently break down when a small number of clinical jump days dominate sample variance.

Prior empirical work on leverage-constrained beta hedging and fractional Kelly sizing addresses continuous return distributions or known bet probabilities, leaving open how these mechanisms perform when idiosyncratic clinical jumps exceed ten standard deviations. This study evaluates beta hedging, competitor read-throughs, and jump-capped sizing directly on four NASDAQ retinal biopharmaceutical peers and their sector benchmark (`XBI`), addressing the portfolio risk-control questions in [docs/research-questions.md](../../docs/research-questions.md).

Our main contributions are as follows:

- We quantify how excluding clinical jump days above four standard deviations changes rolling `XBI` hedge ratios and hedged risk-adjusted returns across `KOD`, `REGN`, `EYPT`, and `OCUL`.
- We measure same-day return spillovers across retinal competitors on extreme jump days ($|r_t| \ge 15\%$), separating sector sympathy from direct competitive substitution.
- We compare equal-weight, inverse-volatility, and 5%-capped quarter-Kelly satellite allocations against `XBI` buy-and-hold over the 2019–2026 common sample.

## Related work

Two strands of the empirical finance literature frame this study. First, Frazzini and Pedersen (2014) show that beta-neutral long-short equity portfolios can isolate idiosyncratic returns from market exposure, although rolling beta estimates suffer from noise and leverage constraints. Our first experiment extends their beta-neutral framework to clinical-stage biotech equities by testing whether trimming extreme idiosyncratic jump days improves rolling hedge estimation against `XBI`.

Second, the capital-growth literature establishes that full Kelly sizing maximizes asymptotic wealth growth only when an investor knows the true return distributions and probabilities without error. MacLean et al. (2010) document that full Kelly produces severe finite-sample drawdowns and recommend fractional Kelly rules to trade modest growth for sharp drawdown reductions. Baker and McHale (2013) further show that parameter uncertainty in estimated edges requires shrinking optimal stakes below theoretical Kelly fractions. Our third experiment applies these insights to retinal biotech equities by capping per-name satellite weights at 5% under a quarter-Kelly rule.

## Method

We use daily Yahoo Finance closing prices for four NASDAQ-listed retinal biopharmaceutical equities (`KOD`, `REGN`, `EYPT`, `OCUL`) and the NYSE Arca SPDR S&P Biotech ETF (`XBI`), stored in the project's local data cache through 2026-12-18. All experiments are strictly causal: every rolling beta and volatility estimate on trading day $t$ uses only closing prices through day $t - 1$, preventing look-ahead bias (the use of future information in a historical decision). Because we selected the four retinal equities around `KOD`'s 2026 peer group, the universe exhibits survivorship bias (the exclusion of delisted retinal peers), which we flag when interpreting raw return levels.

We define key performance measures at first use. The **Sharpe ratio** is the mean daily return divided by the sample standard deviation of daily returns, annualised by $\sqrt{252}$ (here computed over raw daily returns without subtracting a risk-free rate for clean cross-scheme comparison). **Maximum drawdown** is the largest peak-to-trough percentage decline in cumulative equity over the sample. **Annualised return** is the compound annual growth rate over $N$ trading days, $(E_N / E_0)^{252 / N} - 1$. **Annualised volatility** is the daily return standard deviation multiplied by $\sqrt{252}$. Because this study compares structural risk-control mechanisms rather than a live trading rule, we evaluate gross daily returns before transaction costs, taxes, and turnover, and we report a single pre-specified parameter set per experiment with no parameter grid search.

For Experiment 1, the standard 126-day rolling OLS hedge ratio $\hat{\beta}_{i,t}^{\mathrm{OLS}}$ regresses stock $i$'s daily return $r_{i,s}$ on `XBI` return $r_{\mathrm{XBI},s}$ over $s \in [t - 126, t - 1]$, clipped to $[-2, 3]$. The jump-trimmed hedge ratio $\hat{\beta}_{i,t}^{\mathrm{trim}}$ excludes days in the trailing window where $|r_{i,s} - \bar{r}_{i,t}| > 4 \hat{\sigma}_{i,t}$:

$$
\hat{\beta}^{\mathrm{rob}} = \frac{\sum_{s \in \mathcal{W}} (x(s) - \bar{x})(y(s) - \bar{y})}{\sum_{s \in \mathcal{W}} (x(s) - \bar{x})^2}
$$

where $\mathcal{W}$ is the subset of non-jump days in the trailing 126-day window (falling back to OLS if fewer than 30 days remain), $x(s)$ is the `XBI` daily return, and $y(s)$ is stock $i$'s daily return. Hedged daily return is $r^{\mathrm{hedged}}(t) = y(t) - \hat{\beta} x(t)$.

For Experiment 3, the quarter-Kelly jump-capped satellite weight for stock $i$ on day $t$ combines a conservative annualized expected excess return prior $\mu_0 = 0.12$ with trailing 63-day annualised variance $\hat{\sigma}_{i,t}^2$ and a hard 5% per-name cap:

$$
w_{i,t}^{\mathrm{sat}} = \min\!\left(0.05,\ \frac{0.25 \cdot \mu_0}{\max(\hat{\sigma}_{i,t}^2,\, 0.04)}\right)
$$

with the remaining capital $1 - \sum_i w_{i,t}^{\mathrm{sat}}$ invested in `XBI`.

## Does jump-trimmed beta hedging eliminate clinical drawdown?

We test whether removing sector beta via `XBI`—and removing clinical jump days from the beta regression—stabilizes individual retinal biotech equities over each stock's available common history with `XBI`. Table 1 and Figure 2 summarize the results across `KOD` (2019–2026), `REGN` (2006–2026), `EYPT` (2006–2026), and `OCUL` (2015–2026).

![Unhedged versus OLS and jump-trimmed XBI beta-hedged Sharpe ratios across KOD, REGN, EYPT, and OCUL](media/beta_hedge.svg)

**Figure 2.** Unhedged, standard 126-day OLS `XBI`-hedged, and jump-trimmed `XBI`-hedged annualised Sharpe ratios across four retinal biopharmaceutical equities. Excluding $|r_t| > 4\sigma$ jump days slightly improves hedged Sharpe on `KOD`, `REGN`, and `OCUL`, but does not eliminate extreme clinical drawdowns.

**Table 1.** Standard versus jump-trimmed 126-day rolling `XBI` beta hedging across four retinal biopharmaceutical equities.

| Ticker | Span (days) | Jump days ($>4\sigma$) | Mean $\beta$ (OLS / Trim) | Unhedged Sharpe (DD) | OLS-hedged Sharpe (DD) | Trimmed-hedged Sharpe (DD) |
| --- | --- | ---: | --- | --- | --- | --- |
| `KOD` | 2019–2026 (1,936) | 13 | 1.50 / 1.43 | 0.85 (−99.2%) | 0.68 (−97.3%) | 0.70 (−97.0%) |
| `REGN` | 2006–2026 (5,124) | 36 | 0.84 / 0.81 | 0.71 (−59.8%) | 0.47 (−64.8%) | 0.47 (−63.2%) |
| `EYPT` | 2006–2026 (5,124) | 46 | 0.73 / 0.72 | 0.16 (−99.8%) | 0.04 (−100.0%) | 0.04 (−100.0%) |
| `OCUL` | 2015–2026 (2,993) | 30 | 1.10 / 1.11 | 0.26 (−95.2%) | 0.06 (−96.0%) | 0.07 (−95.9%) |

Jump-trimmed estimation modestly improves hedge efficiency where binary clinical jumps are largest. On `KOD`, removing 13 jump days lowers the mean hedge ratio from 1.50 to 1.43 and lifts hedged annualised return from 25.3% to 28.6% (Sharpe 0.70 versus 0.68). On `REGN`, jump-trimmed hedging trims maximum drawdown by 1.6 percentage points relative to OLS. However, the broader lesson is stark: even after stripping out `XBI` beta, maximum drawdowns remain −97.0% on `KOD`, −95.9% on `OCUL`, and −100.0% on `EYPT`. Clinical trial failures are idiosyncratic jumps, so sector beta hedging cannot substitute for position sizing.

## Do clinical jumps spill over across retinal competitors?

We next examine whether large single-day moves ($|r_{\mathrm{src}}| \ge 15\%$) in one retinal equity trigger systematic same-day moves in its peers. Table 2 reports mean peer returns on source up-jumps and down-jumps across overlapping trading days.

**Table 2.** Same-day mean peer return when a retinal source equity moves by at least $\pm 15\%$.

| Source | Target | Up-jump days ($\ge +15\%$) | Mean target on up-jump | Down-jump days ($\le -15\%$) | Mean target on down-jump |
| --- | --- | ---: | ---: | ---: | ---: |
| `KOD` | `OCUL` | 29 | +2.66% | 12 | −3.56% |
| `KOD` | `EYPT` | 29 | +1.70% | 12 | −2.69% |
| `KOD` | `REGN` | 29 | +0.65% | 12 | −1.08% |
| `EYPT` | `KOD` | 34 | +2.94% | 15 | −1.15% |
| `EYPT` | `OCUL` | 44 | +2.07% | 18 | −2.40% |
| `OCUL` | `EYPT` | 33 | +6.47% | 17 | +0.19% |
| `OCUL` | `KOD` | 23 | +2.72% | 11 | +13.98% |

Two competing economic channels appear in the data. On most extreme days, small-cap retinal peers move together in positive sympathy: when `KOD` rises at least 15%, `OCUL` averages +2.66% and `EYPT` averages +1.70%, whereas when `KOD` falls at least 15%, `OCUL` averages −3.56% and `EYPT` averages −2.69%. This co-movement reflects shared investor sentiment toward long-durability retinal drug delivery. Yet a notable competitive-substitution exception emerges on `OCUL` down-jumps ($n = 11$), where `KOD` averages +13.98%—reflecting episodes such as `KOD`'s September 2026 DAYBREAK readout coinciding with sharp peer selloffs. Because sympathy and competitive substitution act in opposite directions, naive static pair trades between clinical peers carry unstable basis risk.

## How does jump-capped Kelly sizing compare with equal and inverse-volatility weights?

Finally, we evaluate portfolio-level sizing over the common 2019-01-08 to 2026-12-18 span (1,999 trading days) where all four retinal equities and `XBI` trade concurrently. Figure 1 and Table 3 compare four allocations: equal-weight 1/4 retinal, inverse-63d-volatility retinal, 5%-capped quarter-Kelly satellite plus `XBI` core, and `XBI` buy-and-hold.

![Animated comparison of annualised Sharpe ratio and maximum drawdown across four retinal sizing rules](media/sizing.svg)

**Figure 1.** Annualised Sharpe ratio and maximum drawdown across four sizing rules from January 2019 through December 2026 (1,999 trading days). Inverse-volatility weighting raises the retinal basket Sharpe to 0.79 while cutting drawdown by 17.2 percentage points, and a 5%-capped quarter-Kelly satellite lifts `XBI` Sharpe from 0.43 to 0.55.

**Table 3.** Portfolio performance across four retinal biotech sizing schemes (2019-01-08 to 2026-12-18, 1,999 trading days).

| Portfolio | Annualised return | Annualised vol | Sharpe ratio | Max drawdown | Total return |
| --- | ---: | ---: | ---: | ---: | ---: |
| Equal-weight 1/4 retinal | +27.7% | 56.6% | 0.70 | −71.4% | +593.9% |
| Inverse-63d-vol retinal | +27.9% | 42.7% | 0.79 | −54.2% | +604.3% |
| Quarter-Kelly satellite + `XBI` | +13.8% | 33.5% | 0.55 | −63.4% | +178.3% |
| `XBI` buy-and-hold | +9.1% | 32.9% | 0.43 | −63.9% | +99.3% |

Volatility scaling and hard satellite caps deliver far larger risk improvements than sector beta hedging. Reweighting the four retinal stocks inversely by trailing 63-day volatility cuts annualised volatility from 56.6% to 42.7% and trims maximum drawdown from −71.4% to −54.2%, while slightly increasing annualised return (+27.9% versus +27.7%) and lifting Sharpe from 0.70 to 0.79. Embedding the four retinal stocks as a 5%-capped quarter-Kelly satellite around an `XBI` core raises annualised return by 4.7 percentage points over `XBI` (+13.8% versus +9.1%) and lifts Sharpe from 0.43 to 0.55. Volatility remains almost identical (33.5% versus 32.9%) and maximum drawdown dips slightly (−63.4% versus −63.9%).

## Discussion

Taken together, the three experiments clarify how quantitative portfolios should handle clinical-stage biopharmaceutical equities like `KOD`. First, consistent with Frazzini and Pedersen (2014), rolling beta estimation matters, and excluding $>4\sigma$ clinical jumps prevents binary readouts from distorting hedge ratios. Yet beta neutrality alone cannot protect capital from an overnight Phase 3 failure: clinical jump risk is orthogonal to `XBI`.

Second, consistent with MacLean et al. (2010) and Baker and McHale (2013), fractional Kelly shrinkage and strict per-position caps govern finite-sample survivability. Because inverse-volatility weighting naturally shifts capital toward commercial franchises (`REGN`) when clinical peers experience extreme realized volatility, it dampens multi-year drawdowns without sacrificing upside. In a broader portfolio, capping individual clinical biotechs at 5% via a quarter-Kelly satellite sleeve harvests idiosyncratic clinical convexity without allowing a single failed trial to breach portfolio drawdown gates.

## Limitations

- **Survivorship bias:** We chose the four retinal stocks (`KOD`, `REGN`, `EYPT`, `OCUL`) in 2026. Delisted retinal biotechs that failed permanently are absent, which inflates absolute basket returns.
- **Gross returns:** Results exclude trading commissions, bid-ask spreads, short-borrow fees on `XBI`, and UK/US taxes.
- **Small cross-section:** Four retinal names provide limited statistical power for jump-spillover inference. Generalizing to a broader clinical-stage biotech universe requires point-in-time historical constituent lists.
- **No options or commercial launch data:** Post-approval J-code reimbursement delays and options-implied jump distributions await the datasets tracked in #3798 and #3804.

## Conclusion

Jump-trimmed beta hedging against `XBI` modestly improves hedge ratios on clinical-stage retinal biotechs, but leaves 95%–100% single-stock clinical drawdowns intact. By contrast, inverse-volatility weighting and 5%-capped quarter-Kelly satellite sizing substantially improve risk-adjusted returns and drawdown control, establishing position sizing—not sector beta hedging—as the primary risk discipline for binary biotech equities.

## References

- Baker, R. D., & McHale, I. G. (2013). *Optimal betting under parameter uncertainty: Improving the Kelly criterion*. Decision Analysis, 10(3), 189–199. [https://doi.org/10.1287/deca.2013.0271](https://doi.org/10.1287/deca.2013.0271)
- Frazzini, A., & Pedersen, L. H. (2014). *Betting against beta*. Journal of Financial Economics, 111(1), 1–25. [https://doi.org/10.1016/j.jfineco.2013.10.005](https://doi.org/10.1016/j.jfineco.2013.10.005)
- MacLean, L. C., Thorp, E. O., & Ziemba, W. T. (2010). *Long-term capital growth: The good and bad properties of the Kelly and fractional Kelly capital growth criteria*. Quantitative Finance, 10(7), 681–687. [https://doi.org/10.1080/14697688.2010.506108](https://doi.org/10.1080/14697688.2010.506108)

## Appendices

### Reproduce

The recorded output sits in `papers/retinal-biotech-relative-value/results.jsonl`, computed from Yahoo Finance daily `Close` bars for `KOD`, `REGN`, `EYPT`, `OCUL`, and `XBI` through 2026-12-18 (seedless deterministic calculations). To regenerate the figures from `results.jsonl`:

```bash
uv run python scripts/paper_figures.py
```
