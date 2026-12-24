# Causality-Graph Multi-Legged Trades with Sequential Probability Ratio Test Sizing

Dependency graphs over market and macroeconomic series suggest multi-asset trading motifs, yet most tradable graph links decay after the build that found them. We test whether constructing multi-legged spreads from a point-in-time dependency graph and sizing them dynamically with a strictly causal Sequential Probability Ratio Test (SPRT) improves out-of-time performance. Using the project's backdated dependency graph built as of 1 January 2020, we extract 20 deterministic multi-legged motifs across lead-lag pairs, common-driver structures, and mediator chains. We simulate every motif strictly out-of-time from 2020 to December 2026 net of spreads, venue fees, financing, and bill rates. On an equal-weighted 20-motif weekly portfolio, adding a volatility-matched hedge leg halves volatility from 9.38% to 4.25% and reduces maximum drawdown from 70.1% to 52.0%, but paying two-legged costs on decayed edges lowers the Sharpe ratio from −1.99 to −2.61. Adding causal SPRT sizing cuts portfolio maximum drawdown sharply, to 19.6% (smooth), 13.7% (ramp), and 19.5% (stepped), and lifts the Sharpe ratio to −2.07, −1.71, and −2.04. However, exposure-matched circular-shift random-timing controls with the same mean gross exposure (29.0%–42.2%) beat all three SPRT rules. Those controls achieve median Sharpe ratios of −1.84 ($p = 1.00$), −1.49 ($p = 1.00$), and −1.93 ($p = 0.90$) and shallower drawdowns of 14.4%, 8.6%, and 15.0% ($p = 1.00$). On a registered four-trial daily family trading the top-ranked edge, stepped SPRT improves the post-build Sharpe ratio from −1.32 to −0.37 by shutting off the losing trade, yet all four trials remain rejected. The headline drawdown relief of SPRT sizing therefore reflects lower average exposure and bill-rate carry rather than superior timing of edge decay.

**Status:** Preprint. Work left: #2997 (fitted hedge ratios), #2921 (e-value sequential sizing), and #2775 (portfolio-level post-build edge window).

## Introduction

A point-in-time dependency graph estimates directed predictive links across hundreds of market and macroeconomic series. Earlier work in this repository showed that Granger and PCMCI links replicate above chance after the build that discovered them. However, replication is weakest where trading happens. Only about 20% of usable Granger links onto tradable tickers replicate out of time, with a median effect size retention of 30% ([Do Predictive Links Between Market and Macro Series Hold After the Search That Found Them?](../graph-edges-out-of-time/README.md)). Trading every surviving link as an unhedged single-leg rule at constant full size exposes a portfolio to two distinct weaknesses: unhedged shared factor risk across linked assets, and sustained capital allocation to edges that have already decayed.

Two ideas promise to address these weaknesses. First, a directed graph naturally encodes multi-asset motifs—lead-lag pairs, common-driver structures, and mediator chains—where pairing the target asset against a linked hedge leg can isolate the causal spread and reduce common-factor volatility. Second, instead of holding every post-build edge at full size or applying a peeking kill-switch, a Sequential Probability Ratio Test (SPRT, Wald, 1945) can update a causal log-likelihood ratio from realized post-build returns up to $t - 1$. Mapping that evidence into a bounded position scale in $[0, 1]$ should let exposure ramp up on persistent edges and shrink toward zero on decayed ones.

Testing this framework requires separating three distinct effects that a single backtest conflates: the effect of multi-legged hedging, the effect of sequential position sizing, and the mechanical effect of holding less exposure in Treasury bills. Our contributions are:

- A strictly causal SPRT position-sizing module wired directly into the repository's declarative rule grammar, plus a deterministic motif extractor for lead-lag pairs, common-driver motifs, and mediator chains from dated dependency graph builds.
- A pre-registered four-trial strategy family on the top-ranked daily tradable edge from the 1 January 2020 graph build, judged strictly on the post-build window under the repository's evaluation harness with the planted look-ahead oracle check.
- A controlled empirical evaluation of 20 pre-registered multi-legged motifs from 2020 to December 2026 against three baselines: fixed-size multi-legged trades, unhedged single-leg trades, and 50 exposure-matched circular-shift random-timing controls per SPRT rule.
- An empirical decomposition showing that SPRT sizing reduces drawdowns primarily by lowering average gross exposure into bills, while trailing exposure-matched random timing because the initial warmup and rejection lag concentrate exposure during early post-build losses.

This work bears on research questions 1 and 8 in [`docs/research-questions.md`](../../docs/research-questions.md), asking how to evaluate sequential sizing rules without exposure artifacts and whether dependency-graph motifs survive out of time.

## Related work

Three lines of work bear on this study: sequential hypothesis testing, multiple-testing corrections for trading rules, and exposure-matched randomisation controls.

Wald (1945) introduced the Sequential Probability Ratio Test, which compares a null hypothesis against a simple alternative by tracking the cumulative log-likelihood ratio between two absorbing boundaries. Earlier work in this repository studied Wald's test as a binary stopping rule for paper trading. That study showed that Wald's test avoids the peeking inflation of repeated fixed-sample tests while deciding faster than a fixed-horizon test ([How Long Must a Paper Trade Run?](../paper-trading-length/README.md)). We extend that stopping rule into a continuous and stepped causal position sizer, which is our own step.

Because dependency graphs test hundreds of thousands of directed pairs, links selected by a build suffer from data snooping (White, 2000). Bailey and López de Prado (2014) formulate the deflated Sharpe ratio (DSR) to adjust observed Sharpe ratios for the number of correlated trials searched and for non-normal return moments. In addition, Runge et al. (2019) introduce PCMCI to condition each lagged association on likely parents and reduce false positives from autocorrelation. Earlier studies in this repository showed that Granger links onto tradable tickers still lose most of their strength after the build date. Any strategy resting on a graph edge must therefore be judged strictly on periods after the build.

Any dynamic sizer that spends part of its time below full exposure alters both average risk and timing. Aronson (2006) discusses permutation tests for separating genuine signal timing from unconditional exposure. Because shuffling individual days destroys volatility clustering and inflates turnover, we follow Politis and Romano (1992) and the repository's regime-gate study ([Regime Timing That Random Timing Beats](../regime-gates-random/README.md)) by circularly shifting the realized SPRT scale path in time. This preserves the exact spell lengths, turnover profile, and mean gross exposure while randomising when exposure occurs. Downside risk is additionally measured by the Sortino ratio (Sortino & Price, 1994).

## Method

**Point-in-time graph and deterministic motif extraction.** We use the repository's backdated dependency graph built strictly as of 1 January 2020 (`all-2020-01-01.jsonl`), which reads only observations published by that date. We filter to usable daily Granger edges ($q \le 0.10$, consistent sign across three sub-periods, and matched sign on the build's held-out final fifth), yielding 5,067 deduplicated ordered pairs after keeping the strongest lag per pair. We exclude open-end mutual funds with frequent-trading restrictions (`VWEHX`) and trivial same-underlying ETF-versus-future pairs (`GC`/`GLD`, `SI`/`SLV`, `EURUSD`/`6E`, `CHFUSD`/`USDCHF`), then deterministically select the top 20 pre-registered motifs by build $q$-value:

- **10 lead-lag pairs** ($A \to B$): trade target $B$ on the lagged return of $A$ multiplied by the build sign, hedged with the opposite leg in $A$.
- **5 common-driver motifs** ($Z \to \{A, B\}$): when a shared driver $Z$ (market or macroeconomic series) leads two distinct tradable tickers, trade the stronger target $B$ on $Z$'s lagged move against sibling hedge $A$.
- **5 mediator chains** ($A \to B \to C$): trade downstream target $C$ using upstream driver $A$'s lagged return with chained sign $\text{sign}(A \to B) \cdot \text{sign}(B \to C)$, hedged with mediator $B$.

**Multi-legged trade construction.** Each multi-legged sleeve holds target $B$ and hedge $H$ with opposite signs and volatility-matched leg weights computed from trailing 63-day return standard deviations up to decision time $t$:

$$
w(B, t) = d(t) \cdot \frac{\hat{\sigma}(B, t)^{-1}}{\hat{\sigma}(B, t)^{-1} + \hat{\sigma}(H, t)^{-1}}
$$

and $w(H, t) = -d(t) \cdot (1 - |w(B, t)|)$, where $d(t) \in \{-1, +1\}$ is the causal signal direction. Gross unscaled exposure sums to 1.0. The single-leg control holds $w(B, t) = d(t)$ with no hedge leg. All legs run inside the repository's evaluation harness (`open_familyoffice/evaluation/harness.py`) using Interactive Brokers fee schedules, lagged spread estimates, futures contract multipliers, short-borrow fees, and three-month Treasury bill returns (`DTB3`) on idle cash.

**Strictly causal SPRT sizing.** Let $r(1), \dots, r(t)$ be the realized unscaled returns of a multi-legged sleeve over active post-build periods ending strictly before decision time $t$. Under $H_0: \mu = 0$ against the planned live alternative $H_1: \mu = \delta \hat{\sigma}(t)$ with $\delta = \mathrm{SR}_1 / \sqrt{P}$, planned annualised Sharpe ratio $\mathrm{SR}_1 = 0.5$, and $P$ periods per year, the causal Gaussian log-likelihood ratio is

$$
\Lambda(t) = \delta \left( \frac{\sum_{s=1}^{t} r(s)}{\hat{\sigma}(t)} - \frac{t \delta}{2} \right) ,
$$

where $\hat{\sigma}(t)$ is the causal sample standard deviation floored at $10^{-6}$. No update moves the scale from the neutral prior $0.5$ until $t \ge 20$ active post-build observations (`MIN_OBS = 20`). With Wald's boundaries $A = \ln((1 - \beta)/\alpha) \approx 2.773$ and $B = \ln(\beta / (1 - \alpha)) \approx -1.558$ for $\alpha = 0.05$ and $\beta = 0.20$, we test three bounded mappings $s(t) \in [0, 1]$:

- **Smooth:** posterior-odds sigmoid $s(t) = 1 / (1 + \exp(-\Lambda(t)))$.
- **Ramp:** linear ramp from 0 at $B$ to 1 at $A$, clipped to $[0, 1]$.
- **Stepped:** holds $0.5$ until $\Lambda(t) \ge A$ (permanently ramps to 1.0) or $\Lambda(t) \le B$ (permanently shuts off to 0.0).

**Exposure-matched random-timing controls.** For each motif and each SPRT mode, we take the realized post-build sequence of decision-time scales $s(1), \dots, s(n)$ and generate 50 circular shifts $\tilde{s}(i) = s((i - k) \bmod n)$ with shift $k \ge 20$ weeks (seed 3039). We keep shifts whose mean active exposure lies within 10% of the real SPRT arm. Each shifted path runs through the exact same harness simulation with real costs. The one-sided randomisation p-value is

$$
p = \frac{1 + \#\{j : M(j) \ge M(\text{real})\}}{1 + N} ,
$$

where $M$ is either the post-build Sharpe ratio or the negative maximum drawdown (so higher $M$ is better) across $N = 50$ controls.

**Registered daily family and metrics.** Alongside the 20-motif weekly cross-section, we register a four-trial daily family (`graph-multileg-fixed`) on the top-ranked tradable edge (`MGC=F -> CC=F`, lag 4, sign −1, $q = 3.0 \times 10^{-38}$). The harness judges it strictly on the post-build daily periods after 2020-01-01 (1,752 for the three multi-leg arms and 1,749 for the single-leg control, `PROTOCOL_VERSION >= 8`). For every arm we report post-build net-of-cost compound annual return (CAGR), annualised volatility, Sharpe ratio over bills, Sortino ratio, maximum drawdown, annualised one-way turnover, mean gross exposure, and capital efficiency (annualised excess return divided by mean gross exposure). Because all multi-legged strategies hold short positions, UK tax rules in the harness do not cover short gains, so reported figures are net of all trading, spread, and financing costs and before short-leg tax. Figure 1 is animated, revealing the controls, the SPRT arms, and the random-timing medians in turn.

## Does multi-legged hedging improve risk-adjusted returns?

The first question is whether pairing each graph target with a volatility-matched hedge leg improves post-build performance relative to trading the target alone. Across the 20-motif equal-weighted weekly portfolio from 2020 to December 2026 (Table 1), multi-legged hedging cuts annualised volatility more than in half, from 9.38% to 4.25%, and reduces maximum drawdown from −70.1% to −52.0%. Compound annual return also improves from −14.91% to −7.86%, and capital efficiency rises from −0.193 to −0.115.

**Table 1.** Equal-weighted 20-motif portfolio performance strictly out-of-time (2020-01-02 to 2026-12-14, weekly rebalance, net of spreads, fees, and financing). Capital efficiency is annualised excess return over bills divided by mean gross exposure.

| Arm | CAGR | Volatility | Sharpe | Sortino | Max drawdown | Turnover | Mean gross | Capital efficiency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Single-leg (unhedged) | -14.91% | 9.38% | -1.99 | -2.61 | -70.12% | 53.20x | 96.6% | -0.193 |
| Multi-leg fixed | -7.86% | 4.25% | -2.61 | -3.25 | -52.03% | 42.97x | 96.4% | -0.115 |
| Multi-leg SPRT smooth | -1.41% | 2.13% | -2.07 | -2.64 | -19.58% | 18.57x | 41.1% | -0.107 |
| Multi-leg SPRT ramp | +0.02% | 1.74% | -1.71 | -2.21 | -13.70% | 13.24x | 29.0% | -0.103 |
| Multi-leg SPRT stepped | -1.25% | 2.08% | -2.04 | -2.63 | -19.48% | 18.15x | 42.2% | -0.101 |

However, hedging lowers the portfolio Sharpe ratio from −1.99 to −2.61 and the Sortino ratio from −2.61 to −3.25. Because 19 of the 20 graph edges decay to negative excess returns after the 2020 build, adding a second leg reduces portfolio variance more than it reduces net transaction-cost drag. That makes the negative ratio of excess return to volatility steeper. Multi-legged construction therefore behaves as an effective risk reducer on absolute losses and drawdowns, but it cannot manufacture alpha from decayed links.

## Does SPRT sizing beat fixed sizing and random timing?

Measured solely against the fixed-size multi-legged baseline, all three SPRT rules appear to deliver large improvements (Table 1 and Figure 1). Smooth SPRT lifts the portfolio Sharpe ratio by +0.54 (from −2.61 to −2.07), cuts turnover from 43.0x to 18.6x a year, and shrinks maximum drawdown by 32.4 percentage points (from −52.0% to −19.6%). Linear ramp SPRT improves CAGR from −7.86% to +0.02% and reduces maximum drawdown to −13.7%, while stepped SPRT achieves a Sharpe ratio of −2.04 and a maximum drawdown of −19.5%.

![SPRT sizing cuts drawdowns on decayed graph edges, yet trails exposure-matched random timing on both Sharpe ratio and drawdown.](media/portfolio.svg)

**Figure 1.** Equal-weighted 20-motif portfolio performance strictly after 2020-01-01 (weekly rebalance, net of costs). Left: post-build Sharpe ratio over bills. Right: maximum drawdown. The animation reveals the fixed controls, the three SPRT-sized arms, and the medians of 50 exposure-matched circular-shift random-timing controls (black ticks and dots).

The exposure-matched random-timing controls overturn this apparent advantage (Table 2). When the exact realized SPRT scale paths are shifted circularly in time to preserve mean gross exposure (29.0%–42.2%) and spell structure, the random-timing portfolios beat every SPRT rule on both Sharpe ratio and maximum drawdown. Smooth SPRT earns a Sharpe ratio of −2.07 against a random-timing median of −1.84 ($p = 1.00$), ramp SPRT earns −1.71 against −1.49 ($p = 1.00$), and stepped SPRT earns −2.04 against −1.93 ($p = 0.90$). On maximum drawdown, all three SPRT arms have $p = 1.00$, suffering drawdowns 4.5 to 5.2 percentage points deeper than their exposure-matched random controls.

**Table 2.** Portfolio-level comparison of each SPRT sizing rule against 50 exposure-matched circular-shift random-timing portfolios on the same 20 motifs (2020–2026). Lower $p$ indicates stronger evidence that SPRT beats random timing.

| SPRT mode | Real Sharpe | Random median (5th–95th) | Sharpe $p$ | Real MDD | Random median MDD | MDD $p$ |
| --- | --- | --- | --- | --- | --- | --- |
| Smooth | -2.07 | -1.84 (-1.95 to -1.69) | 1.000 | -19.58% | -14.39% | 1.000 |
| Ramp | -1.71 | -1.49 (-1.63 to -1.31) | 1.000 | -13.70% | -8.63% | 1.000 |
| Stepped | -2.04 | -1.93 (-2.05 to -1.83) | 0.902 | -19.48% | -14.97% | 1.000 |

Per-motif results support the portfolio finding (Figure 2 and Appendix B). Across the 20 motifs, 19 have negative fixed-size Sharpe ratios. Only one common-driver motif (`CC` vs `TGT` driven by `MGC=F`) earns a positive fixed-size Sharpe ratio (+0.27). Smooth SPRT sits inside or below its 5th–95th percentile random-timing band on almost every motif, and slightly under-sizes the lone positive motif (+0.21 against +0.27 for fixed size and +0.27 for random shifts). Capital efficiency across the three SPRT portfolios (−0.101 to −0.107) barely differs from fixed-size multi-leg (−0.115), showing that SPRT did not improve return per unit of deployed risk.

![Smooth SPRT sits inside or below its random-timing band across 20 motifs. 19 of 20 graph edges decay to negative Sharpe ratios after 2020.](media/motifs.svg)

**Figure 2.** Post-2020-01-01 Sharpe ratio for each of the 20 pre-registered motifs, sorted by fixed multi-leg Sharpe ratio. Grey bars span the 5th to 95th percentiles of 50 exposure-matched circular-shift controls for smooth SPRT, vertical ticks mark the random median, blue dots mark smooth SPRT, and open rings mark fixed multi-leg.

## How does the registered daily family perform on the top-ranked edge?

To test the full evaluation harness—including daily rebalancing, family-wide DSR and StepM accounting across four pre-registered trials, and the planted look-ahead oracle—we registered the four-strategy family `graph-multileg-fixed`. All four members trade the rank-1 daily edge (`MGC=F -> CC=F`, lag 4, sign −1, $q = 3.0 \times 10^{-38}$). Every member declares the 2020-01-01 build date so the harness judges only the post-build daily periods (1,752 for the three multi-leg arms and 1,749 for the single-leg control, Table 3 and Figure 3).

**Table 3.** Registered four-trial daily family (`graph-multileg-fixed`) on the rank-1 edge `MGC=F -> CC=F`. Verdicts read only the post-build daily periods after 2020-01-01 (1,752 for multi-leg arms, 1,749 for single-leg, `PROTOCOL_VERSION >= 8`). The look-ahead oracle was caught on all four runs.

| Strategy | Verdict | Post-build Sharpe | Post-build mean excess/day | Full-sample CAGR | Full-sample MDD | Post-build mean gross | DSR (4 trials) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `graph-singleleg-fixed` | rejected | -1.44 | -0.263% | -42.46% | -99.97% | 97.0% | 0.000 |
| `graph-multileg-fixed` | rejected | -1.32 | -0.136% | -24.83% | -98.64% | 97.8% | 0.000 |
| `graph-multileg-sprt-smooth` | rejected | -0.84 | -0.033% | -8.13% | -72.33% | 27.5% | 0.000 |
| `graph-multileg-sprt-stepped` | rejected | -0.37 | -0.020% | -6.73% | -69.37% | 28.4% | 0.001 |

![On the rank-1 daily edge (MGC -> CC), stepped SPRT cuts post-build losses from -1.32 to -0.37 Sharpe by shutting off the decayed trade.](media/daily_family.svg)

**Figure 3.** Registered four-trial daily family on `MGC=F -> CC=F` (post-2020-01-01 Sharpe ratio on the left, full-sample maximum drawdown on the right). All four strategies pass the look-ahead oracle check and are rejected by DSR, StepM, and excess-return checks.

Daily rebalancing amplifies spread and fee drag relative to weekly rebalancing, driving the unhedged single-leg control to near-ruin (−99.97% drawdown). Stepped SPRT cuts the post-build Sharpe loss from −1.32 to −0.37 by crossing Wald's lower boundary and shutting the strategy off into Treasury bills. All four strategies remain decisively rejected (DSR $\le 0.001$ over four trials).

## Discussion

Two mechanisms explain why SPRT sizing reduces absolute drawdowns yet loses to exposure-matched random timing. First, cutting average gross exposure from 96.4% to 29.0%–42.2% moves more than half of the portfolio into three-month Treasury bills, which earned positive carry over 2022–2026 while the decayed graph edges lost money. Any rule that reduces exposure by the same fraction—even at random times—captures that bill-rate and variance reduction.

Second, a causal sequential test must observe losses before it can reject a decayed edge. Every SPRT sleeve begins on 2 January 2020 at 50% size and holds that exposure through the 20-week minimum observation floor and until the cumulative log-likelihood ratio crosses Wald's lower boundary. In our 2020–2026 sample, that initial learning window coincided with the spring 2020 volatility shock, when trading costs and spread losses were widest. Circularly shifting the same scale path moves the high-exposure initial window out of early 2020 into calmer years, producing higher Sharpe ratios and shallower drawdowns than the real causal rule.

These findings mirror the repository's earlier regime-gate study ([Regime Timing That Random Timing Beats](../regime-gates-random/README.md)). Dynamic sizing rules evaluated only against a full-size baseline can appear strongly beneficial whenever the underlying trades have negative expectancy, because holding less of a losing trade always helps. Comparing against exposure-matched random timing and reporting capital efficiency prevents mistaking exposure reduction for genuine edge discrimination.

## Limitations

- **Single graph build date.** All motifs come from the 1 January 2020 build, so the initial SPRT learning window overlaps with the 2020 pandemic shock. Earlier or rolling graph builds would test whether the warmup penalty persists across calmer periods.
- **Granger-only 2020 build.** The archived `all-2020-01-01.jsonl` build contains Granger edges only. PCMCI motifs from a multi-date refit were not tested here, though earlier work found PCMCI tradable links replicate at an even lower rate (12%).
- **Volatility-matched hedge ratios.** Legs are weighted by trailing 63-day inverse volatility rather than rolling OLS or Kalman-filtered hedge ratios (`#2997`), which could tighten residual spread variance on cointegrated pairs.
- **Before short-leg tax.** The harness does not model UK tax on short positions, so reported figures are net of fees, spreads, roll costs, and financing, and before tax on short legs.
- **Fixed planned alternative.** All SPRT runs used $\mathrm{SR}_1 = 0.5$ and `MIN_OBS = 20`. An unknown-variance e-value formulation (`#2921`) could alter stopping speed under heavy tails.

## Conclusion

Constructing multi-legged spreads from a point-in-time dependency graph reduces volatility and drawdowns relative to single-leg trades, and causal SPRT sizing further cuts drawdowns and turnover on decayed edges by shrinking or shutting off losing sleeves. Yet across 20 deterministic motifs evaluated strictly out-of-time from 2020 to 2026, 19 of 20 edges decay to negative net Sharpe ratios, and every SPRT variant trails exposure-matched circular-shift random-timing controls ($p = 0.90$ to $1.00$). SPRT sizing therefore acts as a disciplined loss-capping and exposure-reduction mechanism rather than a source of timing alpha on decayed graph edges.

## References

- Aronson, D. R. (2006). *Evidence-based technical analysis: Applying the scientific method and statistical inference to trading signals*. John Wiley & Sons. [Publisher's page](https://www.wiley.com/en-us/Evidence+Based+Technical+Analysis%3A+Applying+the+Scientific+Method+and+Statistical+Inference+to+Trading+Signals-p-9780470008744).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the Limits of Bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Runge, J., Nowack, P., Kretschmer, M., Flaxman, S., & Sejdinovic, D. (2019). *Detecting and quantifying causal associations in large nonlinear time series datasets*. Science Advances, 5(11), eaau4996. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996).
- Sortino, F. A., & Price, L. N. (1994). *Performance measurement in a downside risk framework*. The Journal of Investing, 3(3), 59–64. [doi.org/10.3905/joi.3.3.59](https://doi.org/10.3905/joi.3.3.59).
- Wald, A. (1945). *Sequential tests of statistical hypotheses*. The Annals of Mathematical Statistics, 16(2), 117–186. [doi.org/10.1214/aoms/1177731118](https://doi.org/10.1214/aoms/1177731118).
- White, H. (2000). *A reality check for data snooping*. Econometrica, 68(5), 1097–1126. [doi.org/10.1111/1468-0262.00152](https://doi.org/10.1111/1468-0262.00152).

## Appendices

### A. Reproduce

All results are deterministic with seed 3039. The framework, study, figures, and paper were implemented and written with Antigravity (Gemini) and audited by an independent research subagent.

```bash
uv run python scripts/backtest.py graph-multileg-fixed --family
uv run python scripts/graph_multileg_sprt_study.py
uv run python scripts/paper_figures.py
```

The study writes derived metrics only to `papers/graph-multileg-sprt/results.jsonl`.

### B. Per-motif results

**Table 4.** Post-2020-01-01 weekly Sharpe ratios across all 20 deterministic motifs extracted from `all-2020-01-01.jsonl`. Random median is the median Sharpe ratio across 50 exposure-matched circular shifts of the smooth SPRT scale path.

| Motif | Signal | Lag | Single-leg | Multi-leg fixed | SPRT smooth | Random median (smooth) | SPRT stepped |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `lead_lag:CC_vs_MGC` | `yahoo-finance/MGC=F` | 4 | +0.05 | -0.54 | -0.63 | -0.68 | -0.59 |
| `lead_lag:TGT_vs_MGC` | `yahoo-finance/MGC=F` | 4 | -1.11 | -1.44 | -1.53 | -1.28 | -1.34 |
| `lead_lag:INTC_vs_MGC` | `yahoo-finance/MGC=F` | 4 | -0.65 | -0.67 | -0.89 | -0.62 | -0.69 |
| `lead_lag:HE_vs_MGC` | `yahoo-finance/MGC=F` | 3 | -0.30 | -0.84 | -0.95 | -0.78 | -0.82 |
| `lead_lag:NG_vs_MGC` | `yahoo-finance/MGC=F` | 2 | -0.38 | -0.30 | -0.48 | -0.37 | -0.37 |
| `lead_lag:WY_vs_MGC` | `yahoo-finance/MGC=F` | 1 | -1.04 | -1.70 | -1.35 | -1.55 | -1.19 |
| `lead_lag:RTX_vs_BA` | `yahoo-finance/BA` | 5 | -0.61 | -1.88 | -1.55 | -1.56 | -1.40 |
| `lead_lag:MRK_vs_MGC` | `yahoo-finance/MGC=F` | 1 | -0.09 | -0.12 | -0.19 | -0.15 | -0.14 |
| `lead_lag:ZC_vs_MGC` | `yahoo-finance/MGC=F` | 3 | -1.10 | -1.65 | -1.68 | -1.50 | -1.36 |
| `lead_lag:SO_vs_SPY` | `yahoo-finance/SPY` | 1 | -0.51 | -1.33 | -1.20 | -1.30 | -1.16 |
| `common_driver:CC_vs_TGT` | `yahoo-finance/MGC=F` | 4 | +0.05 | +0.27 | +0.21 | +0.27 | +0.07 |
| `common_driver:NEE_vs_AEP` | `fred/DGS1` | 1 | -1.32 | -1.56 | -1.53 | -1.50 | -1.50 |
| `common_driver:NEE_vs_ETR` | `fred/DGS2` | 1 | -1.15 | -1.67 | -1.49 | -1.52 | -1.53 |
| `common_driver:GC_vs_SI` | `yahoo-finance/GLD` | 5 | -0.43 | -1.48 | -1.55 | -1.50 | -1.50 |
| `common_driver:SI_vs_ENOR` | `yahoo-finance/DVN` | 1 | -1.05 | -1.22 | -1.08 | -1.24 | -0.87 |
| `mediator_chain:RTX_vs_LMT` | `yahoo-finance/BA` | 3 | -0.02 | -0.70 | -0.86 | -0.70 | -0.71 |
| `mediator_chain:EWL_vs_CPB` | `yahoo-finance/EBAY` | 1 | -0.39 | -1.03 | -1.04 | -1.02 | -1.03 |
| `mediator_chain:SI_vs_EURUSD` | `yahoo-finance/6E=F` | 3 | -0.37 | -0.36 | -0.52 | -0.38 | -0.39 |
| `mediator_chain:ENOR_vs_APA` | `yahoo-finance/HAL` | 1 | -0.66 | -1.56 | -1.44 | -1.39 | -1.45 |
| `mediator_chain:CVS_vs_KO` | `yahoo-finance/QQQ` | 2 | +0.29 | -0.34 | -0.40 | -0.33 | -0.35 |
