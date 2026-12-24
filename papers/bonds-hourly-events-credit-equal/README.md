# Treasuries on Fed and Auction Days, and High Yield While Banks Ease: Does Equal Weighting Add Value at Benchmark Risk?

A fixed-weight bond portfolio holds three sleeves in equal thirds at each hourly bar. One sleeve holds long-term Treasuries around Federal Reserve meetings, one trades them around Treasury auctions, and one holds high-yield bonds while banks ease lending standards. Each sleeve holds three-month Treasury bills when inactive, and the repository's evaluator rejects all three individually. From January 1980 to December 2026, net of costs and before tax, the portfolio earns 4.82% a year with 1.51% volatility, a 0.42 Sharpe ratio over bills, and an 8.8% maximum drawdown. Over the same span, buy and hold of the two bond funds earns 5.74% a year with 6.71% volatility, a 0.25 Sharpe ratio, and a 28.7% drawdown. Under protocol version 11, which compares Sharpe ratios rather than mean returns, the portfolio beats its benchmark by 0.0049 per bar and receives the verdict "paper trade". Its mean excess return over buy and hold is −0.000009 per bar. We ask whether the portfolio adds value at the benchmark's risk. Three findings answer no. First, stale daily prices in the high-yield mutual fund inflate daily Sharpe ratios. On monthly returns, autocorrelation falls from 0.16 to 0.01, and the portfolio's Sharpe ratio drops to 0.34 against 0.23 for buy and hold (0.38 against 0.31 from July 1990). Second, paired circular block bootstraps never separate the Sharpe difference from zero. Across all four spans from 1980 to 2026, 25% to 35% of monthly draws put the portfolio at or below buy and hold. Third, matching risk reverses the drawdown advantage. Buy and hold scaled down to the portfolio's monthly volatility (0.25×) has a smaller drawdown (6.0% against 7.8%). Scaling the portfolio up to benchmark volatility needs 4.04× frictionless leverage, lifts its drawdown to 31.4% (against 27.6%), and yields an insignificant excess of 0.78% a year (t = 0.66). Furthermore, the portfolio never beats its best sleeve in any single era, and both the credit and auction sleeves earn zero or less after 2013. A paper trade at the monthly Sharpe ratio requires 54.3 years to test the edge, so forward trading can only monitor whether the post-2013 decay persists.

**Status:** Preprint. Work left: #1084 (review of Hillenbrand 2025), #1628 (review of Lown and Morgan 2006), #1810 (review of Fleming et al. 2026), #1554 (portfolio family trial count), #1919 (credit and term factors)

## Note of 20 December 2026

From protocol version 14 (#3583), the gate "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the portfolio's monthly Sharpe ratio over the bills, after costs and tax, beats its benchmark's by 0.041, with a one-sided p-value of 0.18 over 564 months. So its verdict is now *candidate*. Its other gates still pass. The text below gives the record of the earlier protocol.

## Note of 19 December 2026

From 19 December 2026 (#3552), each sleeve of a portfolio decides at its own horizon. Before, the portfolio asked the quarterly credit sleeve for new targets at each hourly bar. On the rerun, the Sharpe ratio over bills goes from 0.42 to 0.46, and the maximum drawdown from 8.8% to 6.2%. The verdict stays "paper trade". The earlier trial of this family, `bonds-hourly-events-credit-minvar`, moves from "rejected" to "paper trade", with a Sharpe ratio of 0.26. The text below gives the results of the earlier clock.

## Introduction

Combining low-correlation strategies with simple equal weights is a standard prescription in portfolio construction. When individual signals operate on distinct calendars or in different market regimes, an equal-weight allocation can reduce variance without estimating a covariance matrix (DeMiguel et al., 2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)). That logic motivates combining three bond strategies that rarely hold risk at the same time: a Federal Reserve meeting window in long-term Treasuries, an intraday Treasury auction cycle, and a quarterly bank-lending-standards filter on high-yield corporate bonds.

This paper evaluates one recorded portfolio of this repository, `bonds-hourly-events-credit-equal`, whose page is at [portfolios/bonds-hourly-events-credit-equal.html](https://open-familyoffice.com/portfolios/bonds-hourly-events-credit-equal.html). Under protocol version 11 (#2948), its recorded backtest moved from "candidate" to "paper trade", the verdict that allows a unit to run forward on live data with no capital at risk. By the project's rule (#1846), every strategy or portfolio with that verdict receives a paper stating the claim, the mechanism, the sources, the test, the results, the failure modes, and what paper trading must show.

Protocol version 11 changed the evaluator's excess-return test from the mean return over the benchmark to the difference in Sharpe ratio over bills after costs and tax. That change resolved a flaw in protocol version 10, which favoured levered strategies over unlevered twins with the same Sharpe ratio. Yet it raises the converse question for low-exposure portfolios. The portfolio holds risky assets at a mean gross exposure of only 20.9%, with a volatility of 1.5% against buy and hold's 6.7% and a drawdown of 8.8% against 28.7%. Its Sharpe ratio beats buy and hold, while its mean return trails buy and hold by 0.92 percentage points a year. The central question of this paper is whether the portfolio actually adds value when compared at the benchmark's risk.

Our contributions are:

- A frequency-consistent evaluation of the portfolio, its benchmark, its prior family trial, and all three sleeves on daily and monthly returns across four historical eras. This adjusts for stale mutual-fund pricing and for the inactive ten-year pre-1990 span in bills.
- Direct matched-risk tests in both directions: buy and hold scaled down to the portfolio's volatility, the portfolio scaled up to the benchmark's volatility, paired circular block bootstraps of the Sharpe difference, and Newey–West benchmark regressions.
- A decomposition of sleeve correlations, hourly overlap, and era-by-era contributions, explaining why equal thirds beat shrunk minimum variance and why the full-span lead over each sleeve masks post-2013 decay in two of the three sleeves.
- An explicit assessment of operational feasibility, unmodelled UK tax, multiple-testing deflation with hindsight, and the required length of a paper trade.

This paper bears on question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the units with the verdict "paper trade" show and how far each result can be trusted.

## Related work

The portfolio rests on three empirical bond-market claims and two portfolio-construction papers. We summarize each source within the limits of what we read directly.

For the Federal Reserve sleeve, Hillenbrand (2025) studies long-term US Treasury yields around Federal Open Market Committee (FOMC) meetings. We read only the published abstract because the full article is behind a paywall, and a full review remains open as #1084. The abstract states that "a narrow window around Fed meetings captures the entire secular decline in U.S. Treasury yields" and that "yield movements outside this window are transitory and wash out over time", consistent with announcements providing guidance about the long-run path of interest rates. Mapping that finding onto an exchange-traded fund (`TLT`) over a 48-hour hourly window is this repository's implementation, not a test reported in the abstract.

For the auction sleeve, Fleming et al. (2026) examine intraday price pressure around US Treasury auctions using 33 years of intraday interdealer data. We read the published abstract and Staff Report summary, while a full review of their dealer-constraint regressions and post-2014 decomposition remains open as #1810. The abstract reports that "yields rise in the hours before auction and reverse afterward" and that net order flow dominates in transmitting dealer constraints into prices. It adds that "price pressure has not increased in recent years, partly because non-dealer participants now absorb more auction supply and ease dealers' intermediation burden". That last finding directly anticipates our post-2013 result on `TLT`. Our sleeve differs from their interdealer study in trading an off-the-run long-bond ETF on hourly bars rather than on-the-run cash securities at one-minute resolution.

For the credit sleeve, Lown and Morgan (2006) model bank lending standards from the Federal Reserve's Senior Loan Officer Opinion Survey. As documented in [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../vwehx-lending-standards/README.md), we read only the abstract (#1628). The abstract reports that "credit standards strongly dominate loan rates in explaining variation in business loans and output" and that shocks to standards are "significantly correlated with innovations in commercial loans at banks and in real output". Moving from loans and output to quarterly high-yield bond timing on the level of net tightening is this repository's own step, not Lown and Morgan's claim.

For portfolio weighting, DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) show that naive $1/N$ weighting rarely loses out of sample to mean-variance or minimum-variance optimization because estimation error outweighs the theoretical gain from optimal weights, while optimization produces much higher turnover. Kritzman et al. (2010, [review](../../docs/literature/fallacy-of-1-over-n.md)) counter that minimum-variance optimization without sample means beats $1/N$ out of sample. Ledoit and Wolf (2004, [review](../../docs/literature/honey-shrunk-covariance.md)) propose shrinking the sample covariance matrix toward a constant-correlation target to reduce extreme estimation errors in portfolio optimization. The first trial in this portfolio's family applied Ledoit and Wolf's shrinkage over 140 hourly bars (`bonds-hourly-events-credit-minvar`). On sparse event sleeves that sit in bills most of the time, minimum variance fails for a structural reason beyond covariance noise. A sleeve in bills has zero trailing variance, receives weight zero, and forces the optimizer to concentrate 100% of capital into whichever single sleeve happens to be active.

The statistical evaluation follows the repository's standard literature. We use Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) for the deflated Sharpe ratio, Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) for stepwise multiple testing (StepM), and Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) for Sharpe inflation under positive serial correlation. We also use Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)) for circular block resampling and Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) for inference on Sharpe ratio differences under fat tails and serial correlation. Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) provide heteroskedasticity- and autocorrelation-consistent (HAC) standard errors. Scaling a low-volatility portfolio up to benchmark risk follows the matched-volatility comparison of Asness et al. (2012, [review](../../docs/literature/leverage-aversion-risk-parity.md)), where financing spreads decide whether leverage preserves a Sharpe advantage. Within this repository, [Levered Futures Risk Parity](../futures-risk-parity-commodities-vol-target/README.md) motivated protocol version 11 by showing how protocol 10 rewarded leverage over an unlevered twin. [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) provides the calendar duration needed to test a live Sharpe ratio.

## Method

**Terms and estimators.** A period's *excess return* is the net return less the period's return on three-month US Treasury bills (FRED series `DTB3`). The *Sharpe ratio* over bills is the mean excess return divided by its sample standard deviation, scaled by $\sqrt{P}$, where $P$ is the number of periods per year ($P = 252$ for daily returns and $P = 12$ for monthly returns). The *Sortino ratio* divides mean excess return by downside deviation below a target return of zero. The *maximum drawdown* is the largest peak-to-trough percentage fall in compounded wealth. *Gross exposure* is the sum of absolute risky asset weights, with idle capital earning the bill rate. *Turnover* is the mean of summed absolute weight changes per rebalance. *Capital efficiency* is mean excess profit divided by mean locked capital.

The repository's evaluator assigns one of three verdicts: *rejected*, *candidate*, or *paper trade*. A *paper trade* runs forward on unseen live data with no money at risk. Under protocol version 11, *paper trade* requires four gating tests to pass. First, the harness must catch a planted *look-ahead oracle* (a test for *look-ahead bias*, the use of data not yet public). Second, the *deflated Sharpe ratio* (DSR) of Bailey and López de Prado (2014) must reach at least 0.95 to guard against *data snooping* across trials. Third, StepM (Romano & Wolf, 2005) must reject zero alpha at a 10% family-wise error rate. Fourth, the unit's net Sharpe ratio over bills must beat its benchmark's after costs and tax. *Survivorship bias* arises when delisted assets drop from a sample. Here the universe is two named funds, so the survivorship test does not apply. *In-sample* data precede a source's sample end, while *out-of-sample* data follow it. Because no external source tests this three-sleeve combination, the portfolio spec names no source split, and the full history is in-sample for the combination.

**The portfolio rule.** At every bar $t$, the portfolio combines three member strategies with fixed equal weights:

$$
r_{p,t} = \frac{1}{3} r_{\text{FOMC},t} + \frac{1}{3} r_{\text{auction},t} + \frac{1}{3} r_{\text{credit},t}.
$$

Each sleeve holds three-month Treasury bills whenever its signal is off, so an inactive sleeve keeps its third of the portfolio in bills. The three sleeves are:

- `fomc-window-tlt`: holds `TLT` (iShares 20+ Year Treasury Bond ETF) long from 24 hours before each scheduled FOMC statement (14:00 ET) to 24 hours after it, and bills otherwise.
- `tlt-auction-intraday-pressure`: on each 10-year note, 20-year bond, and 30-year bond auction day, holds `TLT` short from 10:30 to 12:30 ET, flat from 12:30 to 13:30 ET, long from 13:30 to 16:00 ET, and bills otherwise.
- `vwehx-lending-standards-level`: at the start of each quarter, holds `VWEHX` (Vanguard High-Yield Corporate Fund) when the Federal Reserve's Senior Loan Officer survey (`DRTSCILM`, net percentage of banks tightening standards on commercial and industrial loans) is less than or equal to zero, and bills otherwise.

**Data, bar structure, costs, and tax.** The recorded backtest (`backtests/portfolios/bonds-hourly-events-credit-equal.json`) spans 3 January 1980 to 11 December 2026 across 54,661 bars. It combines Yahoo Finance daily adjusted closes for `VWEHX` (from 1980), Alpha Vantage hourly bars for `TLT` (from 30 July 2002), FRED `DTB3` and `DRTSCILM`, and scheduled FOMC and Treasury auction calendars. For `DRTSCILM`, the harness uses ALFRED point-in-time releases from 2010 and estimated median-lag releases before 2010. This creates a mixed-frequency grid: 5,699 daily bars from 1980 to July 2002, followed by 48,962 hourly bars from July 2002 to December 2026. Before 3 July 1990 (2,654 trading days), `DRTSCILM` has no observations and `TLT` does not exist, so the portfolio holds 100% Treasury bills while buy and hold holds `VWEHX`. Fills pay Interactive Brokers US stock commissions and spreads (`ibkr-us-stocks`), and short `TLT` positions pay a flat default borrow fee of 0.20% a year. Because the auction sleeve holds short positions, which the harness's UK tax module does not cover, the portfolio runs before tax. The benchmark is buy and hold of `TLT` and `VWEHX`.

**Frequency aggregation and matched-risk tests.** To eliminate mixed-frequency distortion and test for stale-price autocorrelation in `VWEHX`, `scripts/bonds_events_credit_study.py` compounds the recorded bar returns into 11,832 trading-day returns ($P = 252$) and 564 month-end returns ($P = 12$). On each span, we compare the portfolio $r_{p,t}$ against buy and hold $r_{b,t}$ using two matched-volatility yardsticks. Let $k = \hat{\sigma}(r_b - r_f) / \hat{\sigma}(r_p - r_f)$ be the ratio of excess-return standard deviations over the span. *Buy and hold scaled down* holds weight $1/k$ in buy and hold and the rest in bills:

$$
r_{b,\text{down},t} = r_{f,t} + \frac{1}{k}\left(r_{b,t} - r_{f,t}\right).
$$

*The portfolio scaled up* scales excess returns frictionlessly at the bill rate:

$$
r_{p,\text{up},t} = r_{f,t} + k\left(r_{p,t} - r_{f,t}\right).
$$

Both yardsticks use full-span volatility and therefore serve as analytical benchmarks rather than tradable strategies. We test the mean difference $r_{p,\text{up},t} - r_{b,t}$ with Newey–West HAC standard errors using lag count $\lfloor 4(T/100)^{2/9} \rfloor$, and estimate the benchmark regression $r_{p,t} - r_{f,t} = \alpha + \beta (r_{b,t} - r_{f,t}) + \varepsilon_t$ with the same HAC estimator. We also compute paired circular block-bootstrap 95% confidence intervals (Politis & Romano, 1992) for the annualised Sharpe ratio difference using 5,000 draws with seed 0 (63-day blocks for daily returns and 6-month blocks for monthly returns). Beside each interval we give the two-sided p-value of the studentized bootstrap of Ledoit and Wolf (2008), with 4,999 draws in the same blocks.

**Figures.** Figure 1 animates across time because the central argument concerns how wealth and drawdowns accumulate across four distinct historical eras: bills only (1980–1990), credit only (1990–2002), all three sleeves (2002–2013), and the post-2013 regime (2014–2026).

## Does the portfolio pass the harness, and what changed under protocol 11?

The recorded backtest of 14 December 2026 assigns the verdict *paper trade* because every gating test passes under protocol version 11. On the 54,661 mixed bars, the portfolio earns 4.82% a year net against 5.74% for buy and hold, with 1.51% volatility against 6.71%. Its Sharpe ratio over bills is 0.42 against 0.25, its Sortino ratio is 0.60 against 0.39, and its maximum drawdown is 8.8% against 28.7%. The look-ahead oracle is caught, mean gross exposure is 20.86% (above the 1% floor), StepM rejects zero alpha at a 10% family-wise error rate, and the recorded DSR is 0.998 against the 0.95 threshold.

The verdict changed solely because protocol version 11 changed the excess test (#2948). Under protocol version 10, the portfolio's mean excess return over buy and hold was −0.000009 per bar, so the excess test failed and the verdict was *candidate*. Under protocol version 11, the test compares per-bar Sharpe ratios over bills: the portfolio's per-bar excess Sharpe ratio is 0.01240 against buy and hold's 0.00746, a positive difference of 0.00494 per bar, which flips the verdict to *paper trade*.

Four diagnostic warnings qualify this headline result. First, the portfolio fails the shared pool-candidate test: its exposure-matched null p-value is 0.129 against the 0.05 bar, indicating that random timing with the same exposure profile frequently matches its return. Second, the recorded DSR of 0.998 counts only one trial because portfolio specifications lack a `family` field (#1554). Counting both trials in the family (`bonds-hourly-events-credit-minvar` and `equal`) lowers the per-bar DSR to 0.991 and the daily DSR to 0.980, still above 0.95. Neither figure penalizes the hindsight of choosing equal weights after viewing the first trial's $1/N$ baseline or selecting all three members after reading their records. Third, the lower tail exponent is 1.01 $\pm$ 0.02, far below 4 (and below 2), which warns that finite-variance and kurtosis-based standard errors, including DSR, may be understated. Fourth, the harness skips UK tax (before tax) and charges short `TLT` positions only a flat 0.20% borrow fee.

## Does the portfolio add value at the benchmark's risk?

No. Once we adjust for stale mutual-fund prices, isolate the active trading spans, and compare the portfolio and benchmark at matched volatility, the apparent advantage disappears both statistically and practically.

First, stale daily net asset values in `VWEHX` inflate daily Sharpe ratios (Lo, 2002). Over 1980–2026, the portfolio's daily excess returns have a first-order autocorrelation of 0.16 (0.25 for the credit sleeve alone), compared with 0.03 for buy and hold. Aggregating to monthly returns removes this autocorrelation (0.01 for the portfolio) and lowers the portfolio's Sharpe ratio from 0.42 to 0.34, while buy and hold moves only slightly from 0.25 to 0.23 (Table 1). Thus stale pricing accounts for 0.07 of the 0.17 daily Sharpe lead.

Second, the ten-year span before July 1990 gives the portfolio a risk-free head start. From January 1980 to July 1990 (2,654 trading days), `DRTSCILM` does not exist and `TLT` does not exist, so the portfolio sits 100% in three-month Treasury bills, earning 9.27% a year with zero excess volatility. Over the same span, buy and hold holds `VWEHX` at 7.74% volatility and earns 8.98% a year (Sharpe ratio 0.00). Excluding that inactive decade reduces the monthly Sharpe lead from 0.10 (1980–2026) to 0.08 over 1990–2026 (0.38 against 0.31) and 0.08 over 2002–2026 (0.41 against 0.33).

**Table 1.** Annualised performance of the portfolio and buy and hold on daily ($P = 252$) and monthly ($P = 12$) returns, net of costs and before tax.

| Span | Frequency | Periods | Book CAGR | Book vol | Book SR | Book DD | B&H CAGR | B&H SR | B&H DD |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1980–2026 | Daily | 11,832 | 4.82% | 1.50% | 0.42 | 8.8% | 5.74% | 0.25 | 28.6% |
| 1990–2026 | Daily | 9,178 | 3.56% | 1.68% | 0.48 | 8.8% | 4.82% | 0.33 | 28.6% |
| 2002–2026 | Daily | 6,133 | 2.79% | 1.98% | 0.51 | 8.8% | 4.17% | 0.34 | 28.6% |
| 2014–2026 | Daily | 3,256 | 2.43% | 2.07% | 0.21 | 8.8% | 2.38% | 0.09 | 28.6% |
| 1980–2026 | Monthly | 564 | 4.81% | 2.07% | 0.34 | 7.8% | 5.73% | 0.23 | 27.6% |
| 1990–2026 | Monthly | 438 | 3.56% | 2.18% | 0.38 | 7.8% | 4.81% | 0.31 | 27.6% |
| 2002–2026 | Monthly | 293 | 2.78% | 2.51% | 0.41 | 7.8% | 4.11% | 0.33 | 27.6% |
| 2014–2026 | Monthly | 156 | 2.41% | 2.67% | 0.17 | 7.8% | 2.37% | 0.08 | 27.6% |

Third, the headline drawdown comparison (8.8% against 28.7%) is an artefact of holding four times less volatility. Figure 1 plots month-end wealth and drawdowns for the portfolio, buy and hold, and buy and hold scaled down to the portfolio's monthly volatility (0.25× in buy and hold, 0.75× in bills). At matched volatility, scaled buy and hold grows 1 to 8.32 (4.61% a year) against the portfolio's 9.11 (4.81% a year), a gap of only 0.20 percentage points a year. Its maximum monthly drawdown is 6.0%, *smaller* than the portfolio's 7.8%. On daily returns the result is identical: scaled buy and hold (0.21×) earns 4.55% a year with a 5.7% drawdown, against the portfolio's 4.82% and 8.8%.

![Figure 1: animated month-end growth of 1 and drawdown from peak, 1980 to 2026](media/wealth.svg)

**Figure 1.** Month-end growth of 1 (top) and drawdown from peak in percent (bottom), net of costs and before tax, from 1980 to 2026. The vertical lines mark July 1990 (credit sleeve starts), July 2002 (TLT event sleeves start), and 2014. The animation builds the paths one era at a time, and the final frame shows the full record.

Scaling the portfolio *up* to buy and hold's volatility tells the same story (Table 2 and Figure 3). Over 1980–2026, matching buy and hold's monthly volatility requires 4.04× leverage (4.68× on daily returns, and 3.19× monthly over 2002–2026). Even under frictionless leverage at the bill rate, the scaled portfolio's monthly maximum drawdown climbs to 31.4% (36.1% daily), exceeding buy and hold's 27.6% (28.6% daily). Its mean excess over buy and hold is 0.78% a year with a Newey–West t-statistic of 0.66 (daily: 1.19% a year, t = 0.89). Over 2002–2026, when all three sleeves trade, the risk-matched monthly excess is 0.66% a year (t = 0.45), and over 2014–2026 it is 0.67% a year (t = 0.30).

**Table 2.** Matched-risk comparisons, paired circular block-bootstrap Sharpe differences (5,000 draws, seed 0), and Newey–West benchmark regressions on monthly returns ($P = 12$, 6-month blocks).

| Span | Scale $k$ | B&H down CAGR (DD) | Book up CAGR (DD) | Excess up (t) | Boot $\Delta$SR [95% CI] | $P(\Delta\text{SR} \le 0)$ | Studentized $p$ | Alpha (t) |
| --- | ---: | --- | --- | --- | --- | ---: | ---: | --- |
| 1980–2026 | 4.04× | 4.61% (6.0%) | 6.54% (31.4%) | +0.78% (0.66) | +0.10 [−0.23, +0.45] | 0.250 | 0.57 | +0.45% (1.82) |
| 1990–2026 | 3.48× | 3.39% (7.2%) | 5.39% (27.2%) | +0.57% (0.47) | +0.08 [−0.29, +0.45] | 0.329 | 0.70 | +0.50% (1.63) |
| 2002–2026 | 3.19× | 2.57% (7.9%) | 4.79% (25.1%) | +0.66% (0.45) | +0.08 [−0.32, +0.50] | 0.330 | 0.72 | +0.63% (1.49) |
| 2014–2026 | 3.04× | 2.19% (8.4%) | 3.04% (23.9%) | +0.67% (0.30) | +0.09 [−0.51, +0.68] | 0.351 | 0.78 | +0.34% (0.55) |

The paired circular block bootstrap confirms that no span separates the portfolio's Sharpe ratio from buy and hold's (Figure 3, left). On monthly returns, 25.0% of bootstrap draws over 1980–2026 put the portfolio at or below buy and hold, rising to 32.9% over 1990–2026, 33.0% over 2002–2026, and 35.1% over 2014–2026. Daily block bootstraps (63-day blocks) yield the same conclusion: 18.3% of draws are at or below zero over 1980–2026, 24.1% over 1990–2026, 24.7% over 2002–2026, and 33.8% over 2014–2026. The studentized test agrees: its p-values run from 0.37 to 0.78 over these spans. The monthly benchmark regression gives an annualised alpha of 0.45% $\pm$ 0.25% (t = 1.82) over 1980–2026. On shorter spans the t-statistic falls monotonically: 0.50% (t = 1.63) over 1990–2026, 0.63% (t = 1.49) over 2002–2026, and 0.34% (t = 0.55) over 2014–2026.

![Figure 3: monthly Sharpe-difference bootstrap intervals and risk-matched drawdowns](media/risk_matched.svg)

**Figure 3.** Left: paired circular block-bootstrap 95% intervals for the monthly Sharpe ratio difference (book minus buy and hold, 6-month blocks, 5,000 draws). Right: 1980–2026 maximum monthly drawdowns unscaled, with buy and hold scaled down (0.25×), and with the book scaled up (4.04×).

Finally, scaling the portfolio up to benchmark risk is not executable in practice. Reaching 4.04 times leverage (or even 3.19 times over 2002–2026) puts gross exposure above 100% whenever a single sleeve is active (135% at 4.04 times) and up to 404% when all three overlap. US Regulation T caps retail margin on ETFs at 2:1, and `VWEHX` is an open-end mutual fund that is not marginable for 30 days after purchase. Even ignoring regulatory caps, borrowing above 100% equity at Interactive Brokers' 1.50% margin spread over bills incurs at least 0.27% a year of financing drag on the credit sleeve alone at 4.04 times (0.43% a year at 4.68 times). That conservative lower bound excludes scaled trading costs and event-sleeve borrowing, and it erodes much of the insignificant frictionless excess.

## Why do the three sleeves combine well, and what carries each era?

On their own backtests, the evaluator rejects all three members: `fomc-window-tlt` has a Sharpe ratio of 0.34 (DSR 0.482 over its family), `tlt-auction-intraday-pressure` has 0.29 (DSR 0.926), and `vwehx-lending-standards-level` has 0.34 (DSR 0.830, trailing `VWEHX` held at 0.43). Combining them in equal thirds lifts the full-span Sharpe ratio to 0.42 daily (0.34 monthly), above every single sleeve.

Two structural properties explain why the combination diversifies so effectively. First, over the 48,962 hourly bars from July 2002 to December 2026, pairwise excess-return correlations between the sleeves are effectively zero. The hourly correlations are +0.018 between FOMC and auction, −0.0002 between FOMC and credit, and +0.0001 between auction and credit (daily: +0.023, −0.001, and +0.016). Second, the sleeves rarely hold risk at the same time. Across 2002–2026 hourly bars, zero sleeves are active on 44.8% of bars, exactly one sleeve is active on 48.5%, two sleeves overlap on 6.4%, and all three overlap on only 0.26% (126 bars). The two `TLT` event sleeves overlap on just 0.47% of hours (232 bars).

However, splitting the record by era reveals that the portfolio never beats its best sleeve inside any single period (Table 3 and Figure 2). It beats its best member over 1980–2026 only because different sleeves carry different decades.

**Table 3.** Daily annualised Sharpe ratio over bills and one-third annual excess return contributions (percentage points a year) by era, net of costs.

| Era | Days | Book SR | Credit SR (contrib) | FOMC SR (contrib) | Auction SR (contrib) | B&H SR |
| --- | ---: | ---: | --- | --- | --- | ---: |
| 1990–2002 | 3,045 | 0.53 | 0.52 (+0.40%) | 0.00 (0.00%) | 0.00 (0.00%) | 0.35 |
| 2002–2013 | 2,877 | 0.88 | 0.98 (+0.92%) | 0.13 (+0.18%) | 0.76 (+0.52%) | 0.63 |
| 2014–2026 | 3,256 | 0.21 | −0.03 (−0.03%) | 0.54 (+0.67%) | −0.01 (−0.01%) | 0.09 |
| 2002–2026 | 6,133 | 0.51 | 0.42 (+0.42%) | 0.33 (+0.44%) | 0.30 (+0.24%) | 0.34 |
| 1980–2026 | 11,832 | 0.42 | 0.39 (+0.32%) | 0.24 (+0.23%) | 0.21 (+0.12%) | 0.25 |

From 1990 to 2002, only the credit sleeve traded, so the book matched it at 0.53 daily (one-third of its volatility). From 2002 to 2013, the credit sleeve (Sharpe 0.98, contributing +0.92% a year) and the auction sleeve (Sharpe 0.76, contributing +0.52% a year) lifted the book to 0.88. In that era, the FOMC sleeve earned only 0.13 (+0.18% a year). After 2013, that ranking inverted completely. From 2014 to 2026, the credit sleeve fell to −0.03 (−0.03% a year), largely because it held `VWEHX` into the 2022 rate sell-off after banks reported net easing in late 2021. The auction sleeve fell to −0.01 (−0.01% a year), matching Fleming et al.'s (2026) observation that non-dealer demand absorbed more auction supply in recent years. This also matches the standalone sleeve's negative post-July 2024 out-of-sample excess return over buy and hold. Since 2014, the FOMC sleeve alone (Sharpe 0.54, contributing +0.67% a year) keeps the portfolio positive at 0.21 daily (0.17 monthly).

![Figure 2: daily annualised Sharpe ratio over bills by era for the book and each sleeve](media/eras.svg)

**Figure 2.** Daily annualised Sharpe ratio over bills, net of costs, for the equal-weight book and each of its three sleeves across three active eras and the full 1980–2026 record.

## Why did equal weights beat shrunk minimum variance?

The portfolio is the second trial in its family, revising `bonds-hourly-events-credit-minvar`, which weighted the same three sleeves using Ledoit and Wolf's (2004) constant-correlation shrunk covariance over 140 hourly bars. The evaluator rejected that first trial, which earned a Sharpe ratio of 0.23 (DSR 0.940), a volatility of 3.68%, and a maximum drawdown of 23.6%, with a daily correlation of 0.91 to the equal-weight book.

Equal weighting outperformed shrunk minimum variance by 0.19 Sharpe points not because covariance shrinkage failed to estimate correlations, but because of how minimum variance interacts with sleeves that spend most of their time in bills. In the portfolio harness, any sleeve with zero return variance over the trailing 140 bars receives weight zero, and the harness normalises the remaining weights to sum to one. Because the two `TLT` event sleeves are active in only 6.8% and 8.1% of hourly bars, and only one sleeve is active on 48.5% of bars, minimum variance repeatedly allocated 100% of the portfolio to whichever single sleeve was active. That concentrated risk instead of diversifying it. Mean gross exposure jumped to 56.8% (against 20.9% for equal thirds), and turnover more than doubled (0.038 against 0.016). Cumulative trading costs rose nearly sixfold ($4.29 against $0.74, consuming 19% of pre-cost Sharpe against 5%), and maximum drawdown nearly tripled (23.6% against 8.8%). Keeping fixed thirds lets inactive sleeves hold bills and prevents single-sleeve concentration, supporting DeMiguel et al.'s (2009) argument for $1/N$ when optimization inputs are ill-conditioned.

## What do costs, tax, and equity factors explain?

Transaction costs are small for equal thirds. Cumulative costs over 47 years are $0.74 per unit of starting capital, taking 5% of the portfolio's pre-cost Sharpe ratio, well within the evaluator's one-third trading-speed limit. Mean turnover is 1.64% per rebalance, and capital efficiency is 2.99%.

Tax is an important unmodelled drag. Because `tlt-auction-intraday-pressure` shorts `TLT`, the harness skips UK tax altogether and reports the portfolio before tax. Yet `VWEHX` has never been an HMRC reporting fund (#2746). As [Do Bank Lending Standards Time High-Yield Bonds Over Five Credit Cycles?](../vwehx-lending-standards/README.md) shows, UK tax treats realised gains on `VWEHX` exits as offshore income gains at income rates rather than capital gains. That treatment cuts after-tax returns relative to buy and hold, which realises no gains. Running the credit sleeve inside this portfolio would incur that same UK tax drag in live trading unless an investor replaces `VWEHX` with a reporting ETF.

Equity risk factors explain almost none of the portfolio's returns. Across 11,803 daily observations in the recorded backtest, the Fama–French five factors plus momentum explain only 1.88% of variance ($R^2 = 0.019$). The largest loading is on the equity market factor at 0.012 $\pm$ 0.004, and all other loadings are below 0.006. The annualised five-factor alpha is 0.48% $\pm$ 0.30% (t = 1.62), and the Carhart four-factor alpha is 0.50% $\pm$ 0.29% (t = 1.73). Because these are equity factors and omit credit and term premia (#1919), we expect a low $R^2$, and the small positive alpha is not statistically distinguishable from zero.

## Discussion

Taken together, the evidence gives a nuanced verdict on `bonds-hourly-events-credit-equal`. As a study in portfolio construction, the revision succeeded on its narrow design hypothesis. Fixed thirds eliminated the single-sleeve concentration of shrunk minimum variance, cut costs by 83%, cut drawdown from 23.6% to 8.8%, and lifted the full-span Sharpe ratio above every individual sleeve.

As an investment case for committing capital under protocol version 11, however, the result is weak. Protocol 11 rightly replaced mean excess return with Sharpe ratio difference so that levered rules would not automatically pass where unlevered twins failed. Yet comparing Sharpe ratios without testing statistical significance, serial correlation, or execution feasibility allowed a low-exposure portfolio to earn a "paper trade" verdict on a fragile edge. Once we aggregate stale daily `VWEHX` prices to monthly returns and remove the inactive 1980–1990 decade, the Sharpe advantage over buy and hold narrows to 0.08, with a one-sided bootstrap p-value of 0.33. At matched risk, buy and hold matches or beats the portfolio's drawdown, and scaling the portfolio up to benchmark risk requires unexecutable 3× to 4× leverage on a non-marginable mutual fund.

The era breakdown points to a deeper concern. The evaluator rejects all three members individually, and two of them—the credit level filter and the intraday auction trade—delivered zero or negative excess return for more than a decade (2014–2026). The auction decay aligns with Fleming et al.'s (2026) finding that non-dealer demand eases dealer intermediation pressure in recent years, while the credit level filter's 2022 failure reflects its slow response to rate-driven bond sell-offs. Effectively, the portfolio depends on the FOMC window alone after 2013, yet dilutes that sleeve to one-third weight while carrying two dormant sleeves.

Other explanations remain. The post-2013 divergence between the sleeves could reflect normal sampling noise over 13 years of low-frequency events rather than permanent decay, especially for a quarterly credit indicator with only a handful of cycles. Conversely, the strong 2002–2013 record could reflect hindsight in member selection and weighting: the author chose all three members after reading their backtests, and chose equal weighting after observing the first trial's $1/N$ baseline.

## Limitations

- **Source reviews are incomplete.** For Hillenbrand (2025, #1084), Lown and Morgan (2006, #1628), and Fleming et al. (2026, #1810), we verified only published abstracts and summaries rather than full empirical tables.
- **Hindsight and uncounted trials.** The author selected all three members after inspecting their backtests, and chose equal weights after seeing the first trial's $1/N$ baseline. The recorded DSR (0.998) counts one trial because portfolio specs lack a `family` field (#1554), and even the two-trial DSR (0.991 per bar, 0.980 daily) does not penalise member selection.
- **Before tax and default borrow fees.** Short `TLT` positions disable the harness's UK tax model and pay a flat 0.20% borrow fee rather than historical security-lending rates. Unmodelled UK offshore-income-gain tax on `VWEHX` (#2746) would reduce live after-tax returns.
- **Stale mutual-fund prices and mixed-frequency bars.** `VWEHX` prices once a day at net asset value, leaving 23 hourly bars flat on active days and inducing daily autocorrelation of 0.16 in the portfolio. The harness does not model mutual-fund frequent-trading limits, and we did not test an hourly high-yield ETF substitute.
- **Estimated pre-2010 survey dates.** Before 20 April 2010, the harness estimates `DRTSCILM` release dates from the post-2010 median lag rather than ALFRED timestamps.
- **Heavy left tail and equity-only factors.** The lower tail exponent of 1.01 $\pm$ 0.02 invalidates finite-variance asymptotics for per-bar DSR and standard errors. The factor regressions include only Fama–French equity factors and omit bond term and credit factors (#1919).

## Conclusion

Equal-weight thirds resolve the concentration flaw of shrunk minimum variance, turning three individually rejected bond sleeves into a low-volatility portfolio with a 0.42 daily Sharpe ratio (0.34 monthly) and an 8.8% drawdown. Yet the portfolio does not add reliable value at the benchmark's risk. Adjusting for stale mutual-fund prices and removing the inactive 1980–1990 bills-only decade narrows the monthly Sharpe lead over buy and hold to 0.08 ($P(\Delta\text{SR} \le 0) = 0.33$). At matched volatility, buy and hold has a smaller drawdown (6.0% against 7.8% monthly), while scaling the portfolio up to benchmark risk requires unexecutable 3× to 4× leverage and lifts its drawdown to 31.4%. Moreover, both the credit and auction sleeves earned zero or less after 2013. Protocol version 11 promoted the portfolio to *paper trade*, but the evidence does not justify allocating live capital.

**What could make it fail.** Capacity is not a binding constraint for `TLT` or `VWEHX` at family-office size, though `VWEHX` frequent-trading rules could restrict quarterly round trips. Crowding is a direct risk: FOMC dates, Treasury auction calendars, and the Federal Reserve's loan officer survey are all public, and non-dealer absorption of Treasury auctions already compresses the intraday auction concession (Fleming et al., 2026). Market-rule changes—such as changes to FOMC communication schedules, Treasury auction timing, or HMRC reporting-fund status—could also change returns. Two outcomes would refute the portfolio in forward trading. First, the credit and auction sleeves could stay at or below bills while the portfolio trails volatility-scaled buy and hold over a multi-year span. Second, the FOMC sleeve's excess return could fall below zero over 24 or more scheduled meetings.

**What paper trading must show.** Following [How Long Must a Paper Trade Run?](../paper-trading-length/README.md), confirming a positive live annual Sharpe ratio $S$ at a one-sided 5% level with 80% power requires $6.18 / S^2$ calendar years. At the headline daily Sharpe ratio of 0.42, that is 35.3 years. At the autocorrelation-adjusted monthly Sharpe ratio of 0.34, it is 54.3 years (36.9 years at the 2002–2026 monthly ratio of 0.41, and 212.4 years at the 2014–2026 ratio of 0.17). If the live Sharpe ratio halves from its full-span monthly level, confirmation takes 217.1 years. Thus a paper trade cannot confirm the portfolio's Sharpe ratio—much less its 0.08 monthly lead over buy and hold—within a practical horizon. Instead, a 2-to-3-year paper trade should serve strictly as a diagnostic test of three operational items. First, realized execution costs and borrow fees on hourly `TLT` auction shorts must stay near the modelled 5% Sharpe drag. Second, `TLT` must continue to earn positive net excess returns inside the 48-hour FOMC window. Third, the credit and auction sleeves must recover above Treasury bills rather than act as dead weight on the FOMC sleeve. Unless all three hold and a tax-efficient, marginable replacement for `VWEHX` passes testing, the portfolio should not graduate from paper trading to live capital.

## References

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). *Leverage aversion and risk parity*. Financial Analysts Journal, 68(1), 47–59. [doi.org/10.2469/faj.v68.n1.1](https://doi.org/10.2469/faj.v68.n1.1).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Fleming, M. J., Liu, W., & Nguyen, G. (2026). *Intraday price pressure and order flow around U.S. Treasury auctions*. Federal Reserve Bank of New York Staff Report 1188. [doi.org/10.59576/sr.1188](https://doi.org/10.59576/sr.1188).
- Hillenbrand, S. (2025). *The Fed and the secular decline in interest rates*. The Review of Financial Studies, 38(4), 981–1013. [doi.org/10.1093/rfs/hhae089](https://doi.org/10.1093/rfs/hhae089).
- Kritzman, M., Page, S., & Turkington, D. (2010). *In defense of optimization: The fallacy of 1/N*. Financial Analysts Journal, 66(2), 31–39. [doi.org/10.2469/faj.v66.n2.6](https://doi.org/10.2469/faj.v66.n2.6).
- Ledoit, O., & Wolf, M. (2004). *Honey, I shrunk the sample covariance matrix*. Journal of Portfolio Management, 30(4), 110–119. [doi.org/10.3905/jpm.2004.110](https://doi.org/10.3905/jpm.2004.110).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lown, C., & Morgan, D. P. (2006). *The credit cycle and the business cycle: New findings using the loan officer opinion survey*. Journal of Money, Credit and Banking, 38(6), 1575–1597. [doi.org/10.1353/mcb.2006.0086](https://doi.org/10.1353/mcb.2006.0086).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the Limits of Bootstrap (pp. 263–270). Wiley. [Purdue Statistics technical report](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

All tables and figures come deterministically from the recorded backtest JSON files in `backtests/` using seed 0 for the circular block bootstraps (5,000 draws). Run:

```bash
uv run python scripts/bonds_events_credit_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

Antigravity (Gemini) proposed, analysed, and drafted this paper from the recorded backtest artifacts in the repository, and an independent verification subagent audited the citations and numbers before publication.
