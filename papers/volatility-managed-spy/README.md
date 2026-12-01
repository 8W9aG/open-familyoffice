# Does Volatility Scaling of SPY Beat Buy-and-Hold After Costs, Financing and a Real-Time Scale?

Moreira and Muir (2017) reported a 4.86% annualised spanning alpha before costs for scaling the US equity market inversely with the previous month's realised variance. We test that rule on SPY over 33.8 years (1993–2026) through this repository's point-in-time evaluation harness (decision rule version 5). We remove full-sample look-ahead in the scale constant, charge Interactive Brokers (IBKR) commissions, bid-ask spreads, a 1.50% annual margin spread and UK tax, and deflate across 12 pre-registered variants. Zero of 12 variants reach a paper trade verdict against SPY buy-and-hold. Uncapped inverse-variance scaling (capped at 10× gross exposure) incurs a 1.91% annualised margin drag and suffers a 79.9% $\pm$ 12.9% maximum drawdown (worse than SPY's 55.4% $\pm$ 8.8%). It finishes with a lower excess Sharpe ratio (0.53 $\pm$ 0.17) and Sortino ratio (0.82 $\pm$ 0.29) than buy-and-hold SPY (0.56 $\pm$ 0.17 Sharpe, 0.89 $\pm$ 0.26 Sortino). Capped 1×–2× scaling variants trim drawdowns by 11 to 29 percentage points (down to 26.0% $\pm$ 5.7% for expanding 1.5×). They raise excess Sharpe ratios modestly to 0.61–0.66 $\pm$ 0.17, well within one standalone Sharpe standard error, while 11 of 12 variants trail an exposure-matched SPY benchmark. Across all 12 trials, the probability of backtest overfitting is 62.0%. Replicating Moreira and Muir on 100 years of Kenneth French `ff3.Mkt-RF` data (1926–2026) reproduces their 1926–2015 results closely (alpha 4.57% $\pm$ 1.52%, Sharpe 0.51 vs 0.42). It confirms Cederburg et al.'s (2020) finding that real-time out-of-sample combinations fail on Sharpe ratio over 1,082 months (0.44 vs 0.52). The net century-long Sharpe advantage depends on 1926–1939 (0.62 vs 0.23): excluding the Depression, it reverses over 1940–2026 (0.51 vs 0.57 gross, 0.48 net of 150 bps margin) and post-publication 2016–2026 (0.65 vs 0.87 gross, 0.62 net).

**Status:** Published 2026-12-01. Changes since are in the addenda at the end.

## Introduction

Equity market volatility clusters strongly across months while expected monthly returns vary little with recent variance. Moreira and Muir (2017) exploited this asymmetry by scaling the US equity market each month in proportion to the inverse of the previous calendar month's realised variance, $w_t = c / \widehat{RV}^2_{t-1}$. In their June 2016 NBER working paper (w22208), they reported an annualised spanning alpha of 4.86% (standard error 1.56%) on Kenneth French's US market factor from 1926 to 2015. Combining scaled and unscaled exposure lifted the annualised Sharpe ratio from 0.42 to roughly 0.53 and cut crash exposure in recessions.

Four practical gaps separate that gross spanning alpha from an implementable SPY strategy. First, Moreira and Muir set the scale constant $c$ on the full 1926–2015 sample so that managed and unmanaged returns share identical unconditional volatility. Although $c$ cancels from an unlevered frictionless Sharpe ratio, it directly determines leverage, borrowing costs and dollar alpha, and no real-time investor knows it in advance. Second, the uncapped rule is heavily levered, reaching 2.64× at the 90th percentile and 6.39× at the 99th percentile in their Table 5, yet their cost analysis charges trading spreads only and omits margin financing altogether. Third, Moreira and Muir report neither the Sortino ratio nor maximum drawdown with standard errors. Fourth, Cederburg et al. (2020) showed that positive spanning alphas come from ex-post combinations of scaled and unscaled factors rather than standalone outperformance, and that real-time expanding-window combinations fail out of sample across 1926–2016.

This paper evaluates volatility scaling on SPY from 1993 to 2026 through our point-in-time harness (`PROTOCOL_VERSION = 5`), using the leverage-cap and margin-financing engine added in issue #962. We pre-registered 12 variants before running any backtest, logged every trial in the trial ledger, and verified our implementation against 100 years of Kenneth French daily factor data (1926–2026).

Our contributions are:

- A point-in-time SPY backtest (1993–2026, 8,517 trading days) of 12 pre-registered volatility-scaling variants under IBKR trading costs, 1.50% margin financing, Treasury bill funding and UK tax. We report Sharpe, excess Sharpe, Sortino (HAC SE) and max drawdown (bootstrap SE).
- A friction waterfall and margin-spread sensitivity sweep (0 to 500 bps) showing that uncapped scaling loses 1.91% a year to IBKR margin financing and breaks even against SPY buy-and-hold at just 50 bps of margin spread.
- A benchmark decomposition comparing raw SPY buy-and-hold, cash (`DTB3`), and exposure-matched SPY holdings across all 12 variants, together with 12-trial multiple-testing deflation (DSR, StepM and 12,870-split CSCV PBO).
- A 100-year Kenneth French `ff3.Mkt-RF` replication (1926–2026) matching Moreira and Muir (2017) on 1926–2015, replicating Cederburg et al. (2020) on 1926–2016 and 1926–2026, and extending the test through 10 post-publication years (2016–2026).

This paper answers research question 10 in [`docs/research-questions.md`](../../docs/research-questions.md) (issue #605).

## Related work

Moreira and Muir (2017) studied volatility-managed portfolios across nine US equity and currency factors (starting between 1926 and 1983, ending in 2015) in their June 2016 working paper (NBER w22208, [review](../../docs/literature/volatility-managed-portfolios.md)). For the market factor, they reported an annualised spanning alpha of 4.86% (standard error 1.56%), a market beta of 0.61, an unscaled Sharpe ratio of 0.42, an appraisal ratio of 0.33, and mean absolute monthly weight turnover of 0.73. With weights capped at 1.0, mean excess return fell to 5.61% (alpha 2.12%). With weights capped at 1.5, mean excess return was 7.18% (alpha 3.10%). Their transaction-cost table charged 1, 10 and 14 bps per trade and computed a 56 bps break-even trading cost, while charging zero margin spread on borrowed capital.

Cederburg et al. (2020) re-examined Moreira and Muir across nine factors and 94 equity anomalies from 1926 to 2016 ([review](../../docs/literature/volatility-managed-portfolios-reply.md)). For the US market, standalone volatility scaling raised the full-sample Sharpe ratio from 0.42 to 0.51, a difference with $p = 0.30$ under the Jobson–Korkie test. They next built a strictly real-time expanding scale $c_t$ and a 120-month expanding mean-variance combination (risk aversion $\gamma = 5$, leverage capped at 5×). Out of sample, the real-time market strategy earned a lower Sharpe ratio (0.42 vs 0.46, $p = 0.64$) and lower certainty-equivalent return (1.56% vs 1.75%, $p = 0.83$) than the unscaled market. They traced the in-sample gain to structural breaks and the Great Depression, while omitting transaction and financing costs from their out-of-sample tests (and Moreira & Muir omitted margin financing).

Harvey et al. (2018) examined volatility targeting across asset classes ([review](../../docs/literature/impact-of-volatility-targeting.md)). They found Sharpe gains for equities and credit (0.40 to 0.49 on US equities), smaller left-tail monthly losses and lower volatility of volatility, with no Sharpe gain for bonds, currencies or commodities.

Our evaluation framework protects against look-ahead bias, data snooping and unpriced frictions. We deflate Sharpe ratios across logged trials with the Deflated Sharpe Ratio (DSR) of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), measure overfitting across combinatorially symmetric cross-validation splits with the Probability of Backtest Overfitting (PBO) of Bailey et al. (2017, [review](../../docs/literature/probability-of-backtest-overfitting.md)), and control family-wise error with the studentised StepM procedure of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). Standard errors for Sortino ratios use the Newey–West HAC estimator (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md), see also [Sortino inference](../sortino-inference/README.md)), while maximum drawdown intervals use the circular block bootstrap.

## Method

**Terms and definitions.** On trading day $t$, the *excess return* is the strategy's net return minus the daily three-month Treasury bill return $r_{f,t}$ from FRED `DTB3`. The *annualised Sharpe ratio* is $(\bar r / s_r)\sqrt{252}$ and the *annualised excess Sharpe ratio* is $(\bar e / s_e)\sqrt{252}$, where $\bar e$ and $s_e$ are the sample mean and standard deviation of daily excess returns. The *annualised Sortino ratio* uses a target return of zero and divides mean daily return by the root mean squared downside deviation below zero, scaled by $\sqrt{252}$, with Newey–West HAC standard errors. *Maximum drawdown* is the largest peak-to-trough fractional drop in cumulative net equity, paired with circular-block bootstrap standard errors (block length 21 trading days, 300 replicates, seed 0). *Monthly turnover* is the mean sum of absolute weight changes per 21-trading-day month. *Look-ahead bias* occurs when a rule reads information not public at the trade timestamp. *Survivorship bias* arises when a dataset omits delisted assets (not applicable to single-ETF SPY tests, though SPY itself reflects index maintenance). *Data snooping* occurs when a researcher tests multiple rules on one sample without multiple-testing correction. *Paper trade*, *candidate* and *rejected* are the three verdict labels of `open_familyoffice/verdict.py` (protocol version 5).

**Datasets and venue.** The SPY backtest uses daily Yahoo Finance bars for `SPY` (1993-01-29 to 2026-12-01, 8,518 bars, 8,517 daily return periods from 1993-02-01 to 2026-12-01, adjusted point-in-time for splits and net UK dividends). It pairs SPY with daily FRED `DTB3` three-month Treasury bill rates (18,254 observations, 1954–2026, read point-in-time). The venue is Interactive Brokers US Stocks (`ibkr-us-stocks`): commission per share, quoted 1 bp SPY bid-ask spread since 2001 (estimated effective spread pre-2001), and a 1.50% annual margin spread on borrowed cash above 1× capital on top of the `DTB3` bill rate. Idle cash below 1× capital earns `DTB3`. Tax uses the UK capital-gains and dividend regime for long-only runs, with open positions not liquidated at the end. For the century replication, we pull Kenneth French daily `ff3.Mkt-RF` and `ff3.RF` (26,338 daily bars, 1926-07-01 to 2026-09-30, 1,202 completed monthly returns).

**Pre-registered rule and 12-trial family.** At the start of each calendar month $m$, we compute the previous month's annualised realised variance from strictly completed daily total returns in month $m - 1$. Following Moreira and Muir (2017) and Cederburg et al. (2020), we use non-demeaned squared returns scaled to 22 trading days:

$$\widehat{RV}^2_{m-1} = 12 \cdot \frac{22}{N_{m-1}} \sum_{d \in m-1} r_d^2$$

We fix 12 variants before any backtest and record all 12 in one trial family:

1. **Fixed ex-ante 16% target, inverse variance (`inv-var`):** $w_m = \min(\text{cap}, 0.16^2 / \widehat{RV}^2_{m-1})$ with gross caps of 1.0, 1.5, 2.0 and 10.0 (`inv-var-uncapped`, matching the repository's `MAX_LEVERAGE = 10` ceiling from issue #962).
2. **Fixed ex-ante 16% target, inverse volatility (`inv-vol`):** $w_m = \min(\text{cap}, 0.16 / \sqrt{\widehat{RV}^2_{m-1}})$ with gross caps of 1.0, 1.5 and 10.0.
3. **Expanding AR(1) expected variance (`exp-var`):** fits an expanding-window OLS regression of $\log(\widehat{RV}^2_k)$ on $\log(\widehat{RV}^2_{k-1})$ using strictly past months (24-month burn-in). It forecasts $\hat E[\widehat{RV}^2_m] = \exp(\hat a + \hat b \log(\widehat{RV}^2_{m-1}) + \tfrac{1}{2}\hat s^2_\epsilon)$ and sets $w_m = \min(\text{cap}, 0.16^2 / \hat E[\widehat{RV}^2_m])$ for caps 1.5 and 10.0.
4. **Real-time expanding scale (`expanding`):** uses $c = 0.16^2$ during a 60-month burn-in, then chooses $c_m$ from strictly past completed months $\{2, \dots, m - 1\}$ to match trailing scaled and unscaled monthly return volatility (Cederburg et al., 2020), with caps 1.5 and 5.0.
5. **Real-time mean-variance mix (`cowy-mix`):** Cederburg et al.'s (2020) expanding-window combination of scaled SPY, unscaled SPY and cash (120-month burn-in holding unscaled SPY, risk aversion $\gamma = 5$, symmetric weight cap $|w_m| \le 5$).

**Benchmarks.** We evaluate each SPY variant against three benchmarks: raw SPY buy-and-hold (the default harness benchmark), three-month Treasury bills (`benchmark: cash`), and an *exposure-matched SPY* benchmark. The exposure-matched portfolio holds SPY at the variant's own mean gross exposure $\bar g$ with $1 - \bar g$ in `DTB3`, isolating whether monthly volatility timing adds return per unit of average market exposure.

## Results

### SPY backtest across 12 pre-registered variants (1993–2026)

Over 8,517 trading days (1993-02-01 to 2026-12-01), buy-and-hold SPY earned 10.36% a year (18.56% volatility, 0.62 $\pm$ 0.17 raw Sharpe, 0.56 $\pm$ 0.17 excess Sharpe, 0.89 $\pm$ 0.26 Sortino, and 55.4% $\pm$ 8.8% maximum drawdown). Table 1 reports IBKR-net results for all 12 pre-registered variants.

**Table 1.** IBKR-net performance of all 12 pre-registered SPY volatility-scaling variants (1993–2026, 8,517 daily returns), with HAC standard errors for Sharpe and Sortino and circular-block bootstrap standard errors for maximum drawdown.

| Variant | Cap | Ann. ret. | Ann. vol. | Excess Sharpe (SE) | Sortino (SE) | Max DD (SE) | Mean gross | 90th / 99th wt | vs Exp-matched | DSR (12) | Verdict (SPY) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SPY buy-and-hold | 1.0 | +10.36% | 18.56% | 0.56 (0.17) | 0.89 (0.26) | 55.4% (8.8%) | 1.00 | 1.00 / 1.00 | — | — | — |
| `inv-var-cap1` | 1.0 | +8.73% | 12.78% | 0.63 (0.17) | 1.00 (0.25) | 38.9% (6.3%) | 0.83 | 1.00 / 1.00 | −0.28% | 1.000 | candidate |
| `inv-var-cap1.5` | 1.5 | +10.72% | 16.44% | 0.63 (0.17) | 0.98 (0.25) | 41.8% (7.3%) | 1.10 | 1.51 / 1.54 | −0.42% | 1.000 | candidate |
| `inv-var-cap2` | 2.0 | +11.79% | 19.37% | 0.61 (0.17) | 0.94 (0.25) | 44.0% (8.0%) | 1.30 | 2.01 / 2.09 | −0.76% | 1.000 | candidate |
| `inv-var-uncapped` | 10.0 | +14.71% | 35.78% | 0.53 (0.17) | 0.82 (0.29) | 79.9% (12.9%) | 1.92 | 4.03 / 8.66 | −1.27% | 0.997 | candidate |
| `inv-vol-cap1` | 1.0 | +9.41% | 14.26% | 0.62 (0.17) | 0.98 (0.26) | 42.4% (7.0%) | 0.89 | 1.00 / 1.00 | −0.11% | 1.000 | candidate |
| `inv-vol-cap1.5` | 1.5 | +10.91% | 16.95% | 0.63 (0.17) | 0.97 (0.25) | 44.4% (7.6%) | 1.12 | 1.50 / 1.53 | −0.36% | 1.000 | candidate |
| `inv-vol-uncapped` | 10.0 | +11.88% | 18.79% | 0.63 (0.17) | 0.96 (0.25) | 44.4% (8.0%) | 1.26 | 2.00 / 2.93 | −0.36% | 1.000 | candidate |
| `exp-var-cap1.5` | 1.5 | +10.45% | 15.70% | 0.64 (0.17) | 0.99 (0.25) | 39.1% (6.9%) | 1.05 | 1.50 / 1.53 | −0.33% | 1.000 | candidate |
| `exp-var-uncapped` | 10.0 | +13.19% | 21.02% | 0.64 (0.17) | 0.98 (0.26) | 39.3% (8.2%) | 1.40 | 2.58 / 5.64 | +0.03% | 1.000 | candidate |
| `expanding-cap1.5` | 1.5 | +9.29% | 13.11% | 0.66 (0.17) | 1.03 (0.26) | 26.0% (5.7%) | 0.89 | 1.50 / 1.53 | −0.23% | 1.000 | candidate |
| `expanding-cap5` | 5.0 | +12.22% | 20.17% | 0.62 (0.17) | 0.94 (0.27) | 46.6% (9.7%) | 1.26 | 2.84 / 5.16 | −0.03% | 0.999 | candidate |
| `cowy-mix` | 5.0 | +9.19% | 19.61% | 0.49 (0.17) | 0.76 (0.26) | 49.3% (10.2%) | 1.14 | 2.04 / 5.00 | −2.25% | 0.995 | candidate |

Four findings stand out from Table 1:

1. **Zero of 12 variants pass the harness against SPY buy-and-hold.** Every variant receives a `candidate` verdict because none clears the after-costs, after-tax excess return gate against SPY buy-and-hold. Monthly rebalancing repeatedly triggers realised capital gains whenever rising volatility forces exposure reductions, whereas buy-and-hold defers unrealised gains for 33.8 years. Under `benchmark: cash`, all 11 long-only variants likewise remain `candidate` after UK tax. Only `cowy-mix` receives `paper trade` against cash — a pure harness artefact because its occasional short positions disable UK tax modelling in `harness._excess`, even though `cowy-mix` posts the lowest excess Sharpe ratio (0.49) and worst Sortino ratio (0.76) of all 12 variants.
2. **Uncapped inverse-variance scaling destroys risk-adjusted performance.** `inv-var-uncapped` hits its 10× cap after calm months, drifts up to 35.48× intra-month during sharp drops before month-end rebalancing, and suffers a 79.9% $\pm$ 12.9% maximum drawdown. Its excess Sharpe (0.53 $\pm$ 0.17) and Sortino (0.82 $\pm$ 0.29) both fall below buy-and-hold SPY.
3. **Capped rules cut drawdowns meaningfully, but their Sharpe gains are statistically indistinguishable from zero.** `expanding-cap1.5` cuts maximum drawdown from 55.4% $\pm$ 8.8% to 26.0% $\pm$ 5.7% and raises excess Sharpe to 0.66 $\pm$ 0.17 (Sortino 1.03 $\pm$ 0.26). `inv-var-cap1` cuts drawdown to 38.9% $\pm$ 6.3% (excess Sharpe 0.63 $\pm$ 0.17, Sortino 1.00 $\pm$ 0.25). Yet every Sharpe gain (+0.05 to +0.09) sits well inside one standalone Sharpe standard error (0.17), and 11 of 12 variants trail an exposure-matched SPY portfolio by 0.03% to 2.25% a year (`exp-var-uncapped` is essentially flat at +0.03%).
4. **Multiple-testing diagnostics flag high selection overfitting.** Across the 12-trial family (daily Sharpe variance $1.41 \times 10^{-5}$), 12,870-split CSCV yields a Probability of Backtest Overfitting of **62.0%** (computed in 0.030 s). Studentised StepM against SPY buy-and-hold rejects only `inv-var-uncapped` on raw arithmetic mean return — a leverage effect accompanied by an 80% drawdown and lower Sharpe ratio.

### Friction waterfall and margin-spread sensitivity

Figure 1 decomposes annualised excess Sharpe erosion across gross (bill funding only), SPY trading spreads and commissions, and IBKR's 1.50% margin spread. Table 2 details the exact annualised CAGR drags.

![Cost and financing waterfall across seven SPY volatility-managed variants](media/waterfall.svg)

**Figure 1.** Annualised excess Sharpe ratio over three-month Treasury bills on SPY over 1993–2026 across three cost stages, animated across gross, after-spread and IBKR-net bars.

**Table 2.** Annualised return and excess Sharpe decomposition from gross (bill funding only) to SPY spreads and commissions to IBKR 150 bps margin financing.

| Variant | Gross ann. (ex. SR) | Trade drag | After spreads (ex. SR) | Margin drag (150 bps) | Net IBKR ann. (ex. SR) |
| --- | --- | --- | --- | --- | --- |
| `inv-var-cap1` | +8.84% (0.64) | 0.11% | +8.73% (0.63) | 0.00% | +8.73% (0.63) |
| `inv-var-cap1.5` | +11.35% (0.67) | 0.17% | +11.17% (0.66) | 0.46% | +10.72% (0.63) |
| `inv-var-cap2` | +12.84% (0.66) | 0.24% | +12.60% (0.65) | 0.80% | +11.79% (0.61) |
| `inv-var-uncapped` | +17.14% (0.59) | 0.51% | +16.63% (0.58) | 1.91% | +14.71% (0.53) |
| `inv-vol-cap1.5` | +11.43% (0.66) | 0.14% | +11.29% (0.65) | 0.38% | +10.91% (0.63) |
| `expanding-cap5` | +13.49% (0.67) | 0.33% | +13.16% (0.66) | 0.94% | +12.22% (0.62) |
| `cowy-mix` | +9.75% (0.52) | 0.05% | +9.70% (0.51) | 0.51% | +9.19% (0.49) |

Trading costs on SPY are small (0.05% to 0.51% a year across Table 2, or 0.11% to 0.51% across the six volatility-scaling rules), confirming Moreira and Muir's conclusion that liquid index commissions and spreads do not kill the rule. Margin financing is nearly four times larger on uncapped scaling (1.91% vs 0.51%): IBKR's 1.50% margin spread removes 0.46% a year at a 1.5× cap, 0.80% at a 2× cap, 0.94% on `expanding-cap5`, and 1.91% a year on `inv-var-uncapped`.

Figure 2 pairs maximum drawdowns (with circular-block bootstrap 95% intervals) against the margin-spread sensitivity sweep from 0 to 500 bps.

![Maximum drawdowns with 95% CIs and margin-spread sensitivity from 0 to 500 bps](media/risk-margin.svg)

**Figure 2.** Left: SPY maximum drawdown with circular-block bootstrap 95% intervals across six variants. Right: annualised excess Sharpe decay as annual margin spread rises from 0 to 500 bps.

`inv-var-uncapped` starts barely above SPY even at 0 bps margin spread (0.578 vs 0.563 excess Sharpe), breaks even with SPY buy-and-hold right at **50 bps**, and falls to 0.532 at IBKR's 150 bps and 0.424 at 500 bps. Capped 1.5× variants (`inv-var-cap1.5` and `inv-vol-cap1.5`) stay modestly above SPY's 0.563 excess Sharpe even at 500 bps (0.574 and 0.581), while `inv-var-cap2` and `expanding-cap5` cross below SPY between 300 and 500 bps.

### Crisis windows: slow-burn crashes vs sudden ambushes

Table 3 compares cumulative returns and average SPY weights across five major market drawdowns.

**Table 3.** Cumulative IBKR-net return and mean SPY gross weight (in parentheses) across five market drawdown windows.

| Crisis window | SPY B&H | `inv-var-cap1` | `inv-var-cap1.5` | `inv-var-uncapped` | `inv-vol-cap1.5` | `expanding-cap5` | `cowy-mix` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dot-com bust (2000–2002) | −33.7% (1.00) | −29.2% (0.59) | −32.3% (0.62) | −35.1% (0.64) | −33.9% (0.76) | −19.7% (0.33) | −33.7% (1.00) |
| 2007–2009 financial crisis | −46.3% (1.00) | −20.8% (0.50) | −22.6% (0.54) | −22.6% (0.54) | −28.4% (0.67) | −12.7% (0.31) | −12.0% (0.40) |
| COVID crash (Feb–Mar 2020) | −19.5% (1.00) | −9.9% (0.67) | −11.9% (0.91) | −11.2% (1.08) | −14.7% (0.94) | −5.7% (0.56) | −10.5% (0.73) |
| 2022 bear market | −17.9% (1.00) | −12.3% (0.51) | −12.1% (0.52) | −12.0% (0.52) | −14.6% (0.71) | −6.0% (0.28) | −12.0% (0.58) |
| 2025 tariff shock (Feb–Apr) | −7.6% (1.00) | −7.0% (0.86) | −9.9% (1.12) | −9.9% (1.12) | −8.6% (1.04) | −5.1% (0.62) | −6.3% (0.79) |

Volatility scaling shines during protracted high-volatility regimes: during the 2007–2009 Global Financial Crisis it cut cumulative losses from −46.3% to −20.8% (cap 1) and −12.7% (`expanding-cap5`), and during 2022 it trimmed losses from −17.9% to −12.1%. However, when a shock strikes immediately after a calm month — such as the February–April 2025 tariff sell-off — levered variants enter over-exposed (1.12× average weight) and lose −9.9% against SPY's −7.6%. During the Dot-com bust, `inv-var-uncapped` similarly lagged buy-and-hold (−35.1% vs −33.7%).

### Century replication on Kenneth French `ff3.Mkt-RF` (1926–2026)

To connect our 33.8-year SPY results to Moreira and Muir (2017) and Cederburg et al. (2020), we run the exact monthly rule on Kenneth French daily `ff3.Mkt-RF` and `ff3.RF` across 1,202 completed months from July 1926 to September 2026. Table 4 reports the sub-period results.

**Table 4.** Kenneth French `ff3.Mkt-RF` sub-period replication (1926–2026), showing unscaled market Sharpe, uncapped and capped volatility-managed performance, White HC0 spanning regressions and weight percentiles.

| Sub-period | Margin | Months | Market mean (SR) | Uncapped mean (SR) | Spanning $\alpha$ (SE, $t$) | $\beta$ | Cap 1 mean ($\alpha$) | Cap 1.5 mean ($\alpha$) | Wt 50 / 90 / 99 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1926–2015 (M&M) | 0 bps | 1,073 | +7.77% (0.42) | +9.46% (0.51) | +4.57% (1.52%, +3.01) | 0.63 | +5.60% (+2.02%) | +7.08% (+2.88%) | 0.96 / 2.65 / 6.07 |
| 1926–2015 (M&M) | 150 bps | 1,073 | +7.77% (0.42) | +8.69% (0.47) | +3.79% (1.51%, +2.51) | 0.63 | +5.60% (+2.02%) | +6.80% (+2.60%) | 0.96 / 2.65 / 6.07 |
| 1926–1955 | 0 bps | 353 | +10.81% (0.44) | +15.63% (0.64) | +9.42% (3.63%, +2.60) | 0.57 | +8.48% (+4.32%) | +11.26% (+6.25%) | 1.10 / 3.34 / 5.71 |
| 1956–1985 | 0 bps | 359 | +4.98% (0.34) | +5.15% (0.35) | +1.43% (1.78%, +0.80) | 0.75 | +3.23% (+0.27%) | +3.82% (+0.46%) | 0.81 / 2.13 / 5.46 |
| 1986–2015 | 0 bps | 359 | +7.68% (0.49) | +10.13% (0.65) | +4.73% (2.03%, +2.34) | 0.70 | +5.58% (+1.35%) | +7.19% (+2.35%) | 0.87 / 2.22 / 5.45 |
| 2016–2026 (post-pub) | 0 bps | 128 | +13.54% (0.87) | +10.07% (0.65) | +1.82% (4.46%, +0.41) | 0.61 | +7.16% (+1.18%) | +8.16% (+1.41%) | 0.72 / 2.24 / 3.53 |
| 2016–2026 (post-pub) | 150 bps | 128 | +13.54% (0.87) | +9.56% (0.62) | +1.30% (4.47%, +0.29) | 0.61 | +7.16% (+1.18%) | +7.95% (+1.19%) | 0.72 / 2.24 / 3.53 |
| 1926–1939 (Depression) | 0 bps | 161 | +7.50% (0.23) | +20.27% (0.62) | +15.82% (6.87%, +2.30) | 0.59 | +3.80% (+0.50%) | +7.21% (+3.52%) | 0.89 / 3.48 / 7.74 |
| 1940–2026 (87 yrs) | 0 bps | 1,040 | +8.48% (0.57) | +7.65% (0.51) | +1.59% (1.18%, +1.35) | 0.71 | +5.23% (+0.54%) | +6.21% (+0.82%) | 0.81 / 2.13 / 4.97 |
| 1940–2026 (87 yrs) | 150 bps | 1,040 | +8.48% (0.57) | +7.13% (0.48) | +1.07% (1.18%, +0.91) | 0.71 | +5.23% (+0.54%) | +6.00% (+0.61%) | 0.81 / 2.13 / 4.97 |
| 1993–2026 (SPY era) | 0 bps | 403 | +9.16% (0.60) | +10.06% (0.66) | +4.36% (2.17%, +2.01) | 0.62 | +6.08% (+1.79%) | +7.32% (+2.52%) | 0.77 / 2.24 / 5.21 |
| 1993–2026 (SPY era) | 150 bps | 403 | +9.16% (0.60) | +9.48% (0.62) | +3.78% (2.17%, +1.74) | 0.62 | +6.08% (+1.79%) | +7.09% (+2.28%) | 0.77 / 2.24 / 5.21 |
| 1926–2026 (full) | 0 bps | 1,202 | +8.32% (0.45) | +9.50% (0.52) | +4.27% (1.43%, +2.99) | 0.63 | +5.73% (+1.92%) | +7.16% (+2.70%) | 0.94 / 2.60 / 5.90 |
| 1926–2026 (full) | 150 bps | 1,202 | +8.32% (0.45) | +8.75% (0.48) | +3.52% (1.42%, +2.47) | 0.63 | +5.73% (+1.92%) | +6.89% (+2.42%) | 0.94 / 2.60 / 5.90 |

Our 1926–2015 replication matches Moreira and Muir's working paper tightly. Unscaled Sharpe is 0.42 (paper: 0.42), uncapped Sharpe is 0.51 (Cederburg et al., 2020: 0.51), and spanning alpha is 4.57% $\pm$ 1.52% with $\beta = 0.63$ and appraisal ratio 0.31 (paper: 4.86% $\pm$ 1.56%, $\beta = 0.61$, appraisal 0.33). Weight percentiles are 0.96 / 2.65 / 6.07 (paper: 0.93 / 2.64 / 6.39) with monthly turnover 0.66 (paper: 0.73). Cap-1 earns 5.60% with 2.02% alpha (paper: 5.61%, 2.12%), and cap-1.5 earns 7.08% with 2.88% alpha (paper: 7.18%, 3.10%).

Figure 3 shows what happens once we inspect the sub-periods.

![Kenneth French 1926–2026 sub-period Sharpe ratios before and after 150 bps IBKR margin](media/century.svg)

**Figure 3.** Annualised Sharpe ratios on Kenneth French `ff3.Mkt-RF` across six 1926–2026 sub-periods for unscaled market, uncapped volatility scaling at 0 bps margin and uncapped scaling at 150 bps IBKR margin.

The century-long Sharpe advantage depends on the Great Depression (`1926–1939`, 161 months), where uncapped scaling lifted the Sharpe ratio from 0.23 to 0.62 and generated a +15.82% $\pm$ 6.87% spanning alpha. Although `1986–2015` and `1993–2026` also show positive spanning alphas, across the full **87 years since 1940 (`1940–2026`, 1,040 months)** uncapped scaling delivers a *lower* Sharpe ratio than the unscaled market even before costs (**0.51 vs 0.57**). Its spanning alpha over 1940–2026 is an insignificant +1.59% $\pm$ 1.18% ($t = 1.35$), dropping to +1.07% ($t = 0.91$, Sharpe **0.48**) after IBKR's 150 bps margin spread. In the 10 post-publication years (`2016–2026`, 128 months), the unscaled market earned a 0.87 Sharpe ratio (+13.54%/yr) against 0.65 gross (0.62 net of 150 bps margin) for volatility scaling.

Finally, Table 5 replicates Cederburg et al.'s (2020) strictly real-time out-of-sample protocol (120-month burn-in, expanding scale $c_t$, risk aversion $\gamma = 5$, gross cap 5×) on Kenneth French data through 2016 and 2026.

**Table 5.** Real-time out-of-sample expanding scaling and mean-variance combination (Cederburg et al., 2020) on Kenneth French `ff3.Mkt-RF` before and after 150 bps margin financing.

| Sample (OOS months) | Margin | Unscaled SR (CER) | Expanding 5× SR (CER) | Real-time mix 5× SR (CER) | Market max DD | Mix 5× max DD |
| --- | --- | --- | --- | --- | --- | --- |
| 1926–2016 (965 m) | 0 bps | 0.49 (+1.50%) | 0.42 (−4.00%) | 0.42 (+1.55%) | 55.6% | 53.6% |
| 1926–2016 (965 m) | 150 bps | 0.49 (+1.50%) | 0.38 (−4.96%) | 0.40 (+1.36%) | 55.6% | 54.0% |
| 1926–2026 (1,082 m) | 0 bps | 0.52 (+2.04%) | 0.43 (−3.26%) | 0.44 (+1.83%) | 55.6% | 53.6% |
| 1926–2026 (1,082 m) | 150 bps | 0.52 (+2.04%) | 0.39 (−4.16%) | 0.42 (+1.65%) | 55.6% | 54.0% |

Both real-time expanding scaling and the real-time mean-variance mix underperform the unscaled market on Sharpe ratio out of sample over 965 months (1926–2016) and 1,082 months (1926–2026), before and after margin financing. They also trail on CER everywhere except the zero-margin 1926–2016 mix (+1.55% vs +1.50%).

## Discussion

Our results reconcile the apparent contradiction between Moreira and Muir (2017) and Cederburg et al. (2020), and translate both into an implementable verdict for SPY:

1. **Volatility scaling is a drawdown-control overlay, not a standalone alpha strategy on US equities.** On SPY over 1993–2026, capping gross exposure at 1.0× or 1.5× reliably cuts deep multi-month crash drawdowns (from 55.4% down to 26.0%–44.4%) and edges excess Sharpe and Sortino slightly higher (0.62–0.66 vs 0.56 Sharpe, and 0.97–1.03 vs 0.89 Sortino). That risk reduction may improve a multi-strategy portfolio's risk-budgeted pool score (`docs/soundness.md`, S2). As a standalone SPY strategy, however, it fails to beat buy-and-hold after costs and tax and trails an exposure-matched SPY benchmark on 11 of 12 variants.
2. **Leverage financing reverses the uncapped rule's edge.** In Moreira and Muir's paper, leverage is free. In a real IBKR account, borrowing at `DTB3 + 1.50%` drains 1.91% a year from `inv-var-uncapped` and drives its excess Sharpe below SPY buy-and-hold (0.53 vs 0.56). Even worse, entering calm months at 10× leverage creates intra-month weight drift up to 35.5× and an 80% maximum drawdown — a wipeout under real exchange maintenance margin rules. Institutional futures financing (closer to 0–50 bps over bills) sits right on the 50 bps break-even line for uncapped scaling.
3. **The benchmark tension is real, and neither benchmark promotes the strategy.** Comparing a low-exposure variant (`inv-var-cap1`, 83% average exposure) against 100%-invested SPY penalises its lower mean return (8.73% vs 10.36%). Yet even against `benchmark: cash` (after UK tax) or against an exposure-matched SPY benchmark (−0.28%/yr), capped volatility scaling fails to show a statistically reliable standalone edge.
4. **Century evidence confirms Great Depression concentration.** Over the 87 years since 1940 — and over the 10 post-publication years since 2016 — volatility scaling does not improve the US equity Sharpe ratio even before trading or financing costs.

## Limitations

1. **No intra-month margin-call liquidation model.** The harness allows intra-month weight drift before month-end rebalancing. On `inv-var-uncapped`, weight briefly drifted to 35.48×, where a real broker would issue a forced liquidation far earlier. Real-world uncapped performance would therefore be worse than reported here.
2. **Tax approximation in `harness._excess` and short-position exclusion.** `harness._excess` converts cumulative UK tax differences over 33.8 years of compounding into a per-period deduction divided by initial capital, which amplifies the tax penalty relative to a CAGR-basis tax drag on long-horizon runs. Conversely, `harness._excess` skips UK tax modelling whenever a run holds any short position, which caused `cowy-mix` to pass the cash benchmark despite posting the lowest excess Sharpe ratio in the family. All pre-tax waterfall and risk-ratio comparisons remain unaffected.
3. **Single-market scope.** Cederburg et al. (2020) found that real-time volatility scaling still improved momentum, ROE and BAB factors even though it failed on the market factor. Testing volatility management on cross-sectional momentum or multi-asset trend portfolios remains separate work.
4. **Daily close execution and SPY start date.** Yahoo Finance SPY data start in January 1993 and assume daily close execution at quoted 1 bp spreads since 2001 (estimated spreads before 2001). Institutional E-mini S&P 500 futures could lower financing spreads from 150 bps toward 30–50 bps, which our margin-spread sensitivity grid models directly.
5. **Disclosure of agent roles.** An automated coding agent (Open Family Office) wrote the experiment scripts, ran the backtests, built the SVG figures and drafted this manuscript. A separate fresh agent audited every citation against `docs/literature/` and verified every table cell against `results.jsonl`.

## Conclusion

Volatility scaling of SPY does not pass this repository's point-in-time evaluation harness against buy-and-hold after IBKR costs, 1.50% margin financing, UK tax and 12-trial multiple-testing deflation. Zero of 12 pre-registered variants reach a `paper trade` verdict against SPY buy-and-hold, and 11 of 12 trail an exposure-matched SPY portfolio. Uncapped inverse-variance scaling loses 1.91% a year to IBKR margin financing, hits an 80% drawdown and finishes below buy-and-hold on both excess Sharpe and Sortino ratios. Capped 1×–1.5× rules act as a credible drawdown-control overlay, trimming maximum drawdown from 55.4% down to 26%–44% while leaving excess Sharpe gains (+0.05 to +0.09) well within one standalone standard error. Across 100 years of Kenneth French data (1926–2026), the net Sharpe advantage depends on 1926–1939 and turns negative over 1940–2026 and post-publication 2016–2026.

## References

- Bailey, D. H., Borwein, J. M., López de Prado, M., & Zhu, Q. J. (2017). *The probability of backtest overfitting*. Journal of Computational Finance, 20(4), 39–69. [doi.org/10.21314/JCF.2016.322](https://doi.org/10.21314/JCF.2016.322).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

Pull `SPY`, `DTB3`, `ff3.Mkt-RF` and `ff3.RF` into `/tmp/ofo-volspy`, regenerate `papers/volatility-managed-spy/results.jsonl`, and redraw all three figures:

```bash
uv run python scripts/volspy_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_volspy.py tests/test_paper_figures.py
```

All code lives in [`scripts/volspy_model.py`](../../scripts/volspy_model.py), [`scripts/volspy_french.py`](../../scripts/volspy_french.py), [`scripts/volspy_diagnostics.py`](../../scripts/volspy_diagnostics.py), [`scripts/volspy_experiments.py`](../../scripts/volspy_experiments.py), and [`scripts/volspy_figures.py`](../../scripts/volspy_figures.py). Derived results are frozen in [`results.jsonl`](results.jsonl).
