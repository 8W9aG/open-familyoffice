# Does the Pre-FOMC Drift Still Pay Before the Statement on Hourly Bars?

The strategy `pre-fomc-drift-hourly` holds the verdict "paper trade" in this repository's evaluation harness, yet that label tests excess return over three-month Treasury bills rather than whether the book is worth its capital. The rule holds the S&P 500 fund SPY from 15:30 on each scheduled Federal Open Market Committee (FOMC) eve to 13:30 on statement day, and holds Treasury bills for the remaining 97.7% of hourly bars. From January 2000 to December 2026, net of costs, it earns 3.76% a year (1.76 percentage points over bills) with a Sharpe ratio over bills of 0.76 (standard error 0.19) and a maximum drawdown of 4.86%. Over the same bars, SPY bought and held earns 7.85% a year with a 0.40 Sharpe ratio. As the fifth trial in the `pre-fomc-drift` family, it achieves a deflated Sharpe ratio of 1.000 and demotes the companion daily strategy `pre-fomc-drift-overlay` from "paper trade" to "candidate". Across all 215 traded windows, mean net excess fell by two-thirds after Lucca and Moench's sample ended in March 2011. It dropped from 35.2 basis points (bp) a window (t = 3.92) to 11.8 bp (t = 2.26), and to 9.0 bp (t = 0.95) since 2021. Intraday splits show that the morning leg from 10:30 to 13:30 vanished after 2011 (+14.2 bp to −2.2 bp), whereas the overnight-plus-open bar held up at +18.5 bp (t = 3.60). A negative closing half-hour (−9.0 bp after 2011, −13.0 bp since 2016) weighed on daily tests. Against 10,000 random draws of non-FOMC five-bar windows that share the same overnight period, FOMC windows beat the null over 2000 to 2026 (p = 0.0002). After March 2011, however, they fall inside it (+13.2 bp gross against +4.0 bp on other days, p = 0.128). At the post-2011 Sharpe ratio of 0.46, a set-length paper trade needs 28.8 years (230 meetings). Forward trading therefore serves only as an execution and overlay-timing check rather than a standalone allocation.

**Status:** Published 2026-12-10. Changes since are in the addenda at the end.

## Introduction

Lucca and Moench (2015, [review](../../docs/literature/pre-fomc-drift.md)) report that the S&P 500 rose by about 49 bp on average in the 24 hours before scheduled FOMC statements from September 1994 to March 2011. Those eight windows a year accounted for roughly 80% of the realised US equity premium, with no post-announcement reversal and no comparable rise before other macroeconomic releases. Because their window ends before the statement arrives, it separates pre-announcement anticipation from reactions to policy surprises. Standard asset-pricing models struggle to explain why a large premium accrues on scheduled dates whose return standard deviation matches other days at about 1.2%.

Daily backtests cannot isolate that pre-statement window. The companion paper, [Does the Pre-FOMC Drift Still Pay as an Overlay on the S&P 500?](../pre-fomc-drift-overlay/README.md), tests `pre-fomc-drift-overlay`, which holds SPY always and adds a second index fund on statement days from close to close. In that paper, SPY's daily statement-day return fell from 32.5 bp in May 2000 to March 2011 to 4.9 bp in 2016 to 2020 and 2.1 bp in 2021 to 2026. Daily bars leave open whether the pre-statement drift disappeared or whether post-statement losses hid it.

This paper evaluates [`pre-fomc-drift-hourly`](https://open-familyoffice.com/strategies/pre-fomc-drift-hourly.html), the fifth trial in the `pre-fomc-drift` family. Its recorded backtest holds the verdict "paper trade", so the project's rule (#1846) calls for a paper stating its claim, evidence, failure modes, and paper-trading gate. Unlike the daily family members benchmarked against SPY, this hourly unit benchmarks against three-month Treasury bills. Its verdict therefore certifies excess return over cash after costs, UK tax, and five-trial deflation, not that holding SPY 2.3% of the time is a competitive use of capital. Entering as the fifth trial also raised the family's multiple-testing bar and reduced `pre-fomc-drift-overlay` to "candidate".

The contributions are:

- An exact replication across all 47,348 hourly bars (within $5 \times 10^{-8}$ on net returns and $1.1 \times 10^{-16}$ on interior held bars), reconciling the true count of 215 traded windows against 216 in the strategy notes.
- A span-by-span measure before and after 31 March 2011, showing a two-thirds decline from 35.2 bp to 11.8 bp net per window.
- An intraday split into eve, overnight-plus-open, morning, and post-statement bars, showing that the morning leg vanished after 2011 while overnight-plus-open persisted and closing-hour losses dragged down daily close-to-close tests.
- Overnight-controlled placebo tests against random and shifted non-FOMC five-bar windows.
- Cost breakeven bounds, factor regressions, and paper-trading lengths in calendar years and meetings.

This paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md) on promoted strategies, and on research question 1 on benchmark choice and multiple testing (see also [How Often Does the Evaluator Promote a Strategy with No Edge?](../evaluator-calibration/README.md)).

## Related work

Lucca and Moench (2015) measure the drift from 14:00 on the day before each scheduled statement to 14:00 on its day across 131 meetings from September 1994 to March 2011. In the August 2013 New York Fed Staff Report reviewed here, they report a mean 24-hour excess return of 49 bp ($t > 4.5$) and an annual Sharpe ratio of 1.14 ($\sqrt{8}$ times the per-event ratio). They also report 33 bp (Sharpe 0.84) for daily close to close, 1.43 for close to 14:00, and near zero from 14:00 to the close. Their trading rule buys at 14:00 the day before and sells 15 minutes before the release (14:00 through 2012, 13:45 from 2013). Our hourly bars start in January 2000 and trade half-hour closes from 15:30 eve to 13:30 statement day. That shifts entry 90 minutes later and exit 30 minutes earlier through 2012 and 15 minutes earlier from 2013 (30 to 45 minutes before the statement).

Because the window spans one overnight interval, the main rival explanation is the ordinary overnight equity premium. Lou et al. (2019, [review](../../docs/literature/overnight-intraday-tug-of-war.md)) find that the CRSP value-weighted market earned 0.55% a month overnight against 0.38% intraday from 1993 to 2013. They suggest that distinct investor clienteles trade at the open and later in the day. Any rule buying near the close and selling the next morning captures an overnight equity exposure, so our placebo tests hold that exact five-bar overnight structure constant on non-FOMC days.

Two further literatures frame our results. First, McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) find that 97 published cross-sectional predictors lose 26% out of sample and 58% after publication, and Falck et al. (2022, [review](../../docs/literature/strategy-decay.md)) find that published US equity anomalies lose about half their Sharpe ratio after publication, starting as working papers circulate. Lucca and Moench's working paper appeared in September 2011, making post-March-2011 a natural crowding test. Second, Gao et al. (2018, [review](../../docs/literature/market-intraday-momentum.md)) report that holding SPY unconditionally in the final half-hour (`15:30` to `16:00`) earned $-1.11\%$ a year (Sharpe $-0.18$) over 1993 to 2013, and report a proportional SPY spread near 1.2 bp after 2005. Both findings bear directly on our post-statement closing drag and execution bounds.

Our event design follows MacKinlay (1997, [review](../../docs/literature/event-studies.md)), using all non-FOMC five-bar windows as a full-sample constant-mean benchmark for non-overlapping single-asset events. Evaluation uses the deflated Sharpe ratio (Bailey & López de Prado, 2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), StepM (Romano & Wolf, 2005, [review](../../docs/literature/stepwise-multiple-testing.md)), and Lo's (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) Sharpe standard error. It also uses [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) and [How Precisely Can a Backtest Measure Its Return on Capital?](../capital-efficiency/README.md).

## Method

**Terms and estimators.** For each hourly bar $t$, *excess return* is the strategy's net bar return $r_t$ less the three-month Treasury bill return $r^f_t$ from FRED's `DTB3` series. Annualisation uses $q = 1{,}759.1$ hourly bars a calendar year (total bars divided by elapsed calendar years). The *Sharpe ratio over bills* is the mean hourly excess return divided by its sample standard deviation, scaled by $\sqrt{q}$. Its standard error follows Lo (2002) for independent normal returns, $\sqrt{(1 + s^2/2)/T}\cdot\sqrt{q}$, for per-bar ratio $s$ over $T$ bars. The harness's *Sortino ratio* divides mean hourly excess return over bills by the square root of the mean squared negative excess return across all $T$ bars, scaled by $\sqrt{q}$. That lower semi-deviation counts non-negative excess returns as zero, using the bill rate as target. *Maximum drawdown* is the largest peak-to-trough fall in wealth, and *conditional value at risk* (CVaR) is the mean of the worst 5% of bar returns. *Gross exposure* is the portfolio weight in SPY, *turnover* is the mean absolute weight change per bar, and *capital efficiency* is yearly excess return per unit of mean capital locked.

Every strategy receives one of three verdicts: *rejected*, *candidate*, or *paper trade* (running forward on live data with backtest costs and no money at risk). Earning *paper trade* requires a *deflated Sharpe ratio* (DSR) of at least 0.95—the probability that the true Sharpe ratio exceeds the expected maximum spurious ratio across family trials, adjusted for skewness and kurtosis (Bailey & López de Prado, 2014). It also requires StepM (Romano & Wolf, 2005) to reject zero alpha at 10% family-wise error, positive net excess over the benchmark after UK tax, and mean gross exposure of at least 1%. *Look-ahead bias* uses data unavailable at trade time, tested by a planted future-reading oracle. *Survivorship bias* drops delisted assets and does not apply to one named fund. *Data snooping* is addressed by deflating over all five family trials. *In-sample* ends on 31 March 2011, and *out-of-sample* starts on 1 April 2011.

**The rule and mechanism.** Let $t_{\text{stmt}}$ be each scheduled FOMC statement time in `fomc.statement` (14:15 Eastern Time through 2012, 14:00 from 2013, known from 1 January of each year with no look-ahead). On each regular-session hourly bar starting at $t$, the rule holds one unit of SPY whenever

$$
2\text{ hours} \le t_{\text{stmt}} - t \le 24\text{ hours},
$$

and Treasury bills otherwise. Alpha Vantage bars start on the half-hour from 09:30 to 15:30 Eastern Time, with returns running close to close. A full window enters at 15:30 Eastern Time on the eve (close of the 14:30 bar) and exits at 13:30 on statement day (close of the 12:30 bar). It spans five held bars: eve close (`15:30`), overnight-plus-open (`09:30`, covering 16:00 eve to 10:30), and three morning bars (`10:30`, `11:30`, `12:30`). The exit fill books on the `13:30` bar, leaving the statement outside the position.

Lucca and Moench (2015) review risk, information, and liquidity accounts and conclude that the drift's cause remains open. The strategy's pre-test thesis (`registry/strategies/pre-fomc-drift-hourly.md`) proposes two candidate channels: compensation for pre-announcement uncertainty resolved ahead of the release, or systematic buying ahead of meetings where policy surprised dovishly on average since 1994, with pre-statement sellers and hedgers on the losing side.

**Data, costs, and tax.** Hourly SPY bars and dividends come from Alpha Vantage (`alpha-vantage-intraday`, [review](../../docs/literature/alpha-vantage.md)) from 3 January 2000 (16:30 UTC) to 3 December 2026 (20:30 UTC), 47,348 return periods. Alpha Vantage's terms grant personal use only and provide no intraday revision history, so this paper publishes derived aggregate statistics only. Idle cash earns FRED's `DTB3` bill rate. Under `ibkr-us-stocks`, each fill pays Interactive Brokers' per-share commission (\$0.005 a share, minimum \$1) plus half the bid-ask spread: SPY's quoted 1 bp median from 9 April 2001 onward and a range estimator before decimalisation. UK tax applies with open positions unrealised at the end.

**Replication, windows, and placebos.** `scripts/fomc_hourly_experiments.py` cuts the local store at `2026-12-03T20:30:00+00:00` and simulates `rule-net`, `rule-gross`, and SPY `hold`. Replication stops unless `rule-net` matches `backtests/pre-fomc-drift-hourly.json` within $10^{-6}$ on all 47,348 bars and matches raw SPY close-plus-dividend returns within $10^{-9}$ on interior held bars. Both checks pass ($5.0 \times 10^{-8}$ and $1.1 \times 10^{-16}$). For each held window $[a, b)$, compounded excess return over bills is

$$
e_{a,b} = \prod_{k=a}^{c - 1} (1 + r_k) - \prod_{k=a}^{c - 1} (1 + r^f_k),
$$

with $c = b + 1$ for net returns (including the exit cost on bar $b$) and $c = b$ for gross returns. We split the 214 full five-bar windows into eve (`15:30`), overnight-plus-open (`09:30`), morning (`10:30` to `12:30`), and the three unheld post-statement bars (`13:30` to `15:30`).

For overnight-controlled placebos (Lou et al., 2019), we extract all 6,752 complete five-bar windows on the 2000 to 2026 grid (215 FOMC and 6,537 non-FOMC days). Across 2000 to 2026, before March 2011, and after March 2011, we compare FOMC gross means against:

- *Random non-FOMC days:* 10,000 draws without replacement of $N$ non-FOMC windows (seed 0).
- *Shifted calendars and neighbours:* every circular shift $k$ except $\pm 1$ trading day, plus day before ($-1$) and day after ($+1$) separately.

We also run a post-2011 random placebo on the overnight-plus-open (`09:30`) bar alone. Figure 1 moves, building cumulative net window excess one year at a time to show the pre-2011 climb beside the flatter post-2011 path.

## Does the rule pass the harness, and what does its label mean?

The recorded backtest of 4 December 2026 gives `pre-fomc-drift-hourly` the verdict *paper trade*. Its DSR is 1.000 (0.9996) across five trials, and StepM rejects zero alpha at 10% family-wise error. Net excess over bills is +0.0009% a bar after UK tax, mean gross exposure is 2.27%, the look-ahead oracle was caught, and costs take 5% of pre-cost Sharpe (inside the one-third trading-speed limit).

That label must be read beside its cash benchmark. Table 1 compares the strategy with Treasury bills and SPY bought and held across the identical 47,348 bars. Net of costs, the rule earns 3.76% a year against 2.00% for bills (+1.76 percentage points a year) with 2.30% volatility. Its Sharpe ratio is 0.76 $\pm$ 0.19, its recorded excess Sortino ratio is 1.47, its maximum drawdown is 4.86%, and its capital efficiency is 76.7%. Its hourly 5% CVaR is $-0.038\%$ against $-1.014\%$ for SPY. Yet SPY bought and held earns 7.85% a year (663.7% total against 170.4%) with a 0.40 $\pm$ 0.19 Sharpe ratio and a 56.23% drawdown, triggering a `competitor` warning ($-0.0023\%$ a bar against SPY). High capital efficiency on 2.3% exposure means the strategy leaves capital idle 97.7% of the time. Its value is timing an overlay, not replacing equity ownership. Non-gating warnings also note that the hourly span starts after the 1998 LTCM crisis, flags 13 suspect moves (first on 17 September 2001), and logs 456 four-sigma hourly bars, mostly overnight gaps.

**Table 1.** Performance of `pre-fomc-drift-hourly` (net and gross), SPY held, and three-month Treasury bills across 47,348 hourly bars, 3 January 2000 to 3 December 2026 ($q = 1{,}759.1$). Sharpe ratios are excess over bills, $\pm$ one Lo (2002) standard error.

| Metric | Rule, net | Rule, gross | SPY held | Treasury bills |
| --- | --- | --- | --- | --- |
| Total return | 170.4% | 184.5% | 663.7% | 70.5% |
| Return a year | 3.76% | 3.96% | 7.85% | 2.00% |
| Volatility | 2.30% | 2.30% | 17.80% | 0.17% |
| Sharpe ratio over bills | 0.76 $\pm$ 0.19 | 0.84 $\pm$ 0.19 | 0.40 $\pm$ 0.19 | — |
| Maximum drawdown | 4.86% | 4.63% | 56.23% | 0.00% |
| Mean gross exposure | 2.27% | 2.27% | 100.0% | 0.0% |
| Hourly 5% CVaR | $-0.038\%$ | $-0.036\%$ | $-1.014\%$ | — |

Table 2 compares all five trials of `pre-fomc-drift` after the 4 December 2026 rerun. The daily cash-or-SPY rule (`pre-fomc-drift`) and its five-times levered variant (`pre-fomc-drift-levered`) failed against SPY, while `fomc-cycle-even-weeks` stays a candidate. Crucially, `pre-fomc-drift-overlay` previously held *paper trade* with a four-trial DSR of 0.988. Adding `pre-fomc-drift-hourly` as the fifth trial dropped the overlay's DSR to 0.955 and caused StepM to stop rejecting its alpha, demoting `pre-fomc-drift-overlay` to *candidate*. The hourly rule is now the only paper-trade unit in the family despite earning less than half of SPY's annual return.

**Table 2.** The five trials of `pre-fomc-drift` after the 4 December 2026 rerun. Daily units span February 1994 to December 2026 against SPY, and the hourly unit spans January 2000 to December 2026 against cash.

| Strategy | Horizon | Benchmark | Return a year | Sharpe over bills | Max drawdown | DSR (5 trials) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pre-fomc-drift` | Daily | SPY | 3.58% | 0.32 | 6.41% | 0.710 | Rejected |
| `pre-fomc-drift-levered` | Daily | SPY | 6.52% | 0.31 | 43.58% | 0.692 | Rejected |
| `fomc-cycle-even-weeks` | Daily | SPY | 9.34% | 0.53 | 32.04% | 0.960 | Candidate |
| `pre-fomc-drift-overlay` | Daily | SPY | 11.40% | 0.52 | 52.35% | 0.955 | Candidate |
| `pre-fomc-drift-hourly` | Hourly | Cash | 3.76% | 0.76 | 4.86% | 1.000 | Paper trade |

## Has the pre-statement drift survived Lucca and Moench's sample?

Replication first fixes a count discrepancy in the strategy write-up. The rule makes 430 trades, or exactly **215** round-trip windows: 214 five-bar windows from 15:30 eve to 13:30 statement day, plus one three-bar window (`10:30` to `12:30`) on Monday 15 September 2003. That short window arises because the macro calendar marks both 15 and 16 September 2003 as scheduled (#2170). The strategy notes reported 216 windows because on 9 August 2011 at 10:30, SPY's bar return was 0.0000%, matching the seven-decimal rounded bill rate (`0.0`) and splitting one meeting in two. All statistics below use the exact 215 held windows.

Table 3 shows that the drift survived March 2011 in sign but fell by two-thirds. Across 91 windows through 31 March 2011, mean net excess was +35.2 bp ($t = 3.92$, 73.6% hit rate, +38.9 bp gross), summing to +32.0%. Across 124 windows from 1 April 2011 onward, mean net excess fell to +11.8 bp ($t = 2.26$, 52.4% hit rate, +13.2 bp gross), summing to +14.7%. While the harness's out-of-sample split prints total-return Sharpe ratios of 2.02 before March 2011 and 1.27 after (against 12.56 and 10.43 for bills), the excess-over-bills Sharpe ratio fell more than half, from 1.09 to 0.46.

**Table 3.** Compounded excess return over bills across the 215 FOMC windows, by period. Net includes entry and exit spreads and fees, and gross removes them. $t$ tests the net mean against zero, and *Hit* is the share exceeding bills.

| Span | Windows | Net mean | Gross mean | Net SD | $t$ | Hit | Net sum |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2000 to 2005 | 49 | +20.1 bp | +25.4 bp | 53.0 bp | 2.66 | 75.5% | +9.9% |
| 2006 to March 2011 | 42 | +52.8 bp | +54.7 bp | 110.5 bp | 3.10 | 71.4% | +22.2% |
| 2000 to 2007 | 65 | +22.0 bp | +26.4 bp | 49.7 bp | 3.56 | 76.9% | +14.3% |
| 2008 to 2010 | 24 | +77.2 bp | +79.2 bp | 134.0 bp | 2.82 | 66.7% | +18.5% |
| **2000 to March 2011** | **91** | **+35.2 bp** | **+38.9 bp** | **85.6 bp** | **3.92** | **73.6%** | **+32.0%** |
| April 2011 to 2015 | 38 | +11.4 bp | +13.0 bp | 51.1 bp | 1.37 | 50.0% | +4.3% |
| 2016 to 2020 | 39 | +15.7 bp | +17.1 bp | 57.7 bp | 1.70 | 51.3% | +6.1% |
| 2021 to 2026 | 47 | +9.0 bp | +10.2 bp | 65.0 bp | 0.95 | 55.3% | +4.2% |
| 2016 to 2026 | 86 | +12.0 bp | +13.3 bp | 61.5 bp | 1.82 | 53.5% | +10.4% |
| **April 2011 to 2026** | **124** | **+11.8 bp** | **+13.2 bp** | **58.3 bp** | **2.26** | **52.4%** | **+14.7%** |
| **All** | **215** | **+21.7 bp** | **+24.1 bp** | **71.9 bp** | **4.43** | **61.4%** | **+46.7%** |

Table 3 contrasts with `pre-fomc-drift-overlay` on two counts. First, in May 2000 to 2007 (61 eves), the daily close-to-close return was a noisy +10.9 bp ($t = 0.78$), so 2008 to 2010 carried almost all pre-2011 daily gains. In the hourly pre-statement window, January 2000 to 2007 already earned a consistent +22.0 bp net across 65 meetings ($t = 3.56$, 76.9% hit rate), before 2008 to 2010 surged to +77.2 bp across 24 meetings ($t = 2.82$). Five of the six largest windows still fell in 2008 to 2009 (Appendix B, Table 6). Second, after 2015 the daily close-to-close mean dropped to +3.4 bp (+4.9 bp in 2016 to 2020, +2.1 bp in 2021 to 2026). By contrast, the hourly window stayed at +12.0 bp net across 2016 to 2026 (+9.0 bp since 2021, $t = 0.95$). Figure 1 traces this path: a steady climb to 2007, a crisis jump in 2008 to 2009, and a slow, noisy slope after March 2011.

![Cumulative net excess over bills across 215 FOMC windows](media/windows.svg)

**Figure 1.** Summed net excess return over bills across the 215 traded FOMC windows, in percent, from 2000 to 2026. The vertical line marks Lucca and Moench's sample end on 31 March 2011. The curve builds up one year at a time.

## Which hours inside and after the window earn the return?

Decomposing the 214 full five-bar windows into intraday legs—and adding the three post-statement hours outside the rule—explains both the post-2011 decline and the divergence from `pre-fomc-drift-overlay` after 2015 (Table 4 and Figure 2).

**Table 4.** Mean gross SPY excess return over bills (bp) and $t$-statistic by intraday leg for full five-bar FOMC windows. The rule holds the first three rows, and the post-statement rows fall after the 13:30 exit.

| Intraday leg (ET bar start) | 2000–Mar 2011 ($n = 90$) | Apr 2011–2026 ($n = 124$) | 2016–2026 ($n = 86$) | All ($n = 214$) |
| --- | --- | --- | --- | --- |
| Eve close (`15:30`) | +2.6 bp ($t = 0.55$) | $-3.0$ bp ($t = -1.44$) | $-0.9$ bp ($t = -0.45$) | $-0.7$ bp ($t = -0.28$) |
| Overnight + open (`09:30`) | +22.7 bp ($t = 3.26$) | +18.5 bp ($t = 3.60$) | +18.4 bp ($t = 2.90$) | +20.3 bp ($t = 4.87$) |
| Morning (`10:30`–`12:30`) | +14.2 bp ($t = 3.95$) | $-2.2$ bp ($t = -0.87$) | $-4.1$ bp ($t = -1.55$) | +4.7 bp ($t = 2.14$) |
| **Post-statement (`13:30`–`15:30`)** | **$-0.5$ bp ($t = -0.04$)** | **$-4.9$ bp ($t = -0.60$)** | **$-11.8$ bp ($t = -1.22$)** | **$-3.1$ bp ($t = -0.44$)** |
| — Statement hour (`13:30`) | $-3.2$ bp ($t = -0.57$) | +3.7 bp ($t = 0.99$) | +2.0 bp ($t = 0.44$) | +0.8 bp ($t = 0.26$) |
| — Press-conference hour (`14:30`) | +10.2 bp ($t = 1.34$) | +0.3 bp ($t = 0.05$) | $-0.7$ bp ($t = -0.09$) | +4.5 bp ($t = 0.95$) |
| — Closing half-hour (`15:30`) | $-7.6$ bp ($t = -1.10$) | $-9.0$ bp ($t = -2.18$) | $-13.0$ bp ($t = -3.05$) | $-8.4$ bp ($t = -2.24$) |

Figure 2 highlights two structural shifts. First, before March 2011 the pre-statement drift had two engines: overnight-plus-open (`09:30`) earned +22.7 bp ($t = 3.26$), and the three morning hours (`10:30` to `12:30`) added +14.2 bp ($t = 3.95$, 63.3% positive). After March 2011, the morning leg vanished completely ($-2.2$ bp, $t = -0.87$, 37.9% positive, and $-4.1$ bp since 2016), and eve close slipped from +2.6 bp to $-3.0$ bp. By contrast, overnight-plus-open held up at +18.5 bp ($t = 3.60$) after March 2011 and +18.4 bp ($t = 2.90$) since 2016. Almost the entire post-2011 shrinkage came from the disappearance of the daytime morning drift.

![Gross excess return by intraday leg before and after March 2011](media/parts.svg)

**Figure 2.** Mean gross SPY excess return over bills, in basis points, by intraday leg of full five-bar FOMC windows before ($n = 90$) and after ($n = 124$) 31 March 2011. The vertical line separates the held legs from the unheld post-statement afternoon.

Second, post-statement afternoon losses reconcile the hourly and daily strategies after 2015. Across 2016 to 2026, the three post-statement bars lost $-11.8$ bp a meeting ($t = -1.22$), almost erasing the +13.3 bp gross pre-statement gain. That drag centred on the closing half-hour (`15:30` bar), which averaged $-9.0$ bp ($t = -2.18$) after 2011 and $-13.0$ bp ($t = -3.05$, 37.2% positive) since 2016, echoing the weak unconditional SPY closing half-hour noted by Gao et al. (2018). Exiting at 13:30 spared the hourly rule from that afternoon sell-off.

## Does the window beat ordinary non-FOMC nights?

Because every window holds an overnight gap, testing against Treasury bills leaves open the rival hypothesis of Lou et al. (2019) that any overnight SPY window earns the equity premium. Table 5 and Figure 3 test FOMC five-bar windows against all 6,537 complete non-FOMC five-bar windows on the same hourly grid.

**Table 5.** Gross five-bar window excess return over bills (15:30 eve to 12:30) on FOMC days against non-FOMC days. The table lists one-sided upper $p$-values from 10,000 random draws (seed 0) and circularly shifted calendars, plus adjacent days ($-1$ and $+1$).

| Span | FOMC mean ($n$) | Non-FOMC mean ($n$) | Non-FOMC night (`09:30`) | Random $p$ | Shift $p$ | Day before ($-1$) | Day after ($+1$) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2000 to 2026 | +24.1 bp (215) | +1.5 bp (6,537) | +1.7 bp | 0.0002 | 0.0003 | +4.6 bp | $-15.6$ bp |
| 2000 to March 2011 | +38.8 bp (91) | $-2.0$ bp (2,719) | $-0.7$ bp | 0.0002 | 0.0000 | $-3.9$ bp | $-13.4$ bp |
| April 2011 to 2026 | +13.2 bp (124) | +4.0 bp (3,818) | +3.5 bp | 0.1283 | 0.1320 | +10.8 bp | $-17.2$ bp |

Over 2000 to 2026, FOMC windows stand far above ordinary nights. Non-FOMC windows averaged +1.5 bp gross ($-0.3$ bp eve, +1.7 bp overnight-plus-open, +0.1 bp morning), so non-FOMC returns in this window accrue almost wholly overnight. The FOMC mean of +24.1 bp beats 99.98% of 10,000 random draws (95th percentile +12.4 bp, $p = 0.0002$) and 99.97% of 6,749 shifted calendars ($p = 0.0003$). Before March 2011, FOMC windows averaged +38.8 bp against $-2.0$ bp on non-FOMC days ($p = 0.0002$ random, $p = 0.0000$ across 2,807 shifts).

After March 2011, however, the placebo test weakens sharply (Figure 3, bottom panel). Non-FOMC five-bar windows earned +4.0 bp gross (+3.5 bp overnight-plus-open), so roughly a third of the FOMC window's +13.2 bp gross return is simply the unconditional overnight premium of any trading day. Against 10,000 random draws of 124 non-FOMC windows, the 95th percentile is +17.3 bp and the FOMC mean yields $p = 0.128$ ($p = 0.132$ across 3,939 shifts). The day before (`-1`) averaged +10.8 bp after 2011, close to FOMC itself, while the day after (`+1`) averaged $-17.2$ bp ($-15.6$ bp overall), echoing the weak post-statement day in `pre-fomc-drift-overlay`.

![Random placebo histograms for 2000 to 2026 and April 2011 to 2026](media/placebo.svg)

**Figure 3.** Distributions of mean gross five-bar excess return over bills across 10,000 random draws of non-FOMC windows (seed 0), for 2000 to 2026 (top, 215 windows) and April 2011 to 2026 (bottom, 124 windows). Vertical lines mark FOMC windows and adjacent trading days.

Restricting the post-2011 random placebo to the overnight-plus-open (`09:30`) bar alone resolves the tension with Table 4: FOMC nights earned +18.5 bp against +3.5 bp on 3,818 non-FOMC nights (95th percentile +14.5 bp, $p = 0.0121$). Holding the eve close ($-3.0$ bp) and the three morning bars ($-2.2$ bp) diluted that surviving overnight gain and added variance, pushing the five-bar window inside the placebo null. We report this strictly as a decomposition of the recorded rule, not as a new trial.

## What do costs and the Fama–French factors show?

Across 430 fills (215 round trips), trading costs reduce the annual compound return from 3.96% to 3.76% (0.20 percentage points). That equals 0.19% a year in annualised arithmetic bar costs, or 4.8% of gross return and 4.8% of gross total-return Sharpe (the harness check reports 5%). Before decimalisation on 9 April 2001, range-based spreads drove round-trip costs to 18.3 bp a window. From 9 April 2001 onward, SPY's 1 bp quoted spread plus Interactive Brokers' per-share fee averaged 1.6 bp a round trip. It fell to 1.4 bp after March 2011 and 1.2 bp since 2021 as SPY's higher price shrank the per-share fee share.

Holding per-share fees at their post-2011 and post-2021 levels, the gross excess drops to zero at a round-trip spread of **12.8 bp** after March 2011 and **10.0 bp** since 2021. SPY's issuer-quoted median spread in the registry is 1 bp (consistent with Gao et al.'s (2018) ~1.2 bp post-2005 figure), a tenth of the breakeven threshold. Transaction costs therefore did not remove the hourly drift. The shrinkage occurred in gross returns.

Factor regressions from the recorded backtest (daily compounded excess returns across 6,725 trading days, omitting 45 days past the latest factor release) contrast with `pre-fomc-drift-overlay`. On the Fama–French five factors plus momentum, `pre-fomc-drift-hourly` earns an annual alpha of +1.57% $\pm$ 0.39% ($t = 4.06$) with a market beta (`Mkt-RF`) of 0.018 $\pm$ 0.005 and $R^2 = 2.4\%$. Every other factor loading (`SMB` $-0.002$, `HML` +0.006, `RMW` +0.006, `CMA` $-0.002$, `Mom` $-0.001$) lies within 1.4 standard errors of zero. Carhart's four factors give +1.60% $\pm$ 0.40% ($t = 4.03$, $R^2 = 2.3\%$). In `pre-fomc-drift-overlay`, 100% base SPY exposure every day (mean gross exposure 102.5%) produced $R^2 = 94\%$ and hid the eight statement days in a daily regression (alpha $-0.0\% \pm 0.6\%$). Holding cash off-event removes that background variance across all 27 years combined, though the alpha still leans on the pre-2011 drift.

## Discussion

The five experiments point to a result between full survival and total disappearance. First, the pre-statement window behaves differently from the close-to-close window of `pre-fomc-drift-overlay`. Before March 2011, the hourly drift was already steady across 2000 to 2007 (+22.0 bp, $t = 3.56$) rather than confined to 2008 to 2010. After 2015, exiting at 13:30 avoided a $-11.8$ bp post-statement drag (including $-13.0$ bp in the closing half-hour), explaining why the hourly window stayed positive (+12.0 bp net) after the daily overlay flattened out.

Second, the drift decayed by two-thirds after Lucca and Moench's (2015) working paper circulated in 2011, matching the post-publication decay documented by McLean and Pontiff (2016) and Falck et al. (2022). Notably, the daytime morning drift from 10:30 to 13:30—when US desks are fully staffed—collapsed from +14.2 bp ($t = 3.95$) to $-2.2$ bp ($t = -0.87$), whereas the overnight-plus-open leg (`09:30`) held up at +18.5 bp ($t = 3.60$, placebo $p = 0.012$). Whether that overnight persistence reflects non-US order flow before US cash hours or noise across 124 meetings requires fresh data to settle.

Third, the benchmark and placebo findings show why sparse event rules need careful evaluation. Against cash, `pre-fomc-drift-hourly` beats `pre-fomc-drift-overlay` on Sharpe ratio (0.76 against 0.52) and DSR (1.000 against 0.955), and demoted the overlay to candidate. Yet the hourly rule earns only 1.76% a year over bills while sitting idle 97.7% of the time, and its post-2011 five-bar window misses the 5% placebo bar against ordinary nights ($p = 0.128$). Any live role belongs in intraday overlay timing on an existing equity book, not in a standalone cash-plus-drift account.

## Limitations

- **Approximate intraday window.** Alpha Vantage half-hour closes trade 15:30 eve to 13:30 statement day instead of Lucca and Moench's 14:00 to 14:00 window (13:45 exit from 2013). Minute bars or E-mini futures (`wanted`) would match the source's exact bounds.
- **Missing 1994 to 1999 meetings.** Hourly SPY bars start in January 2000, omitting 43 scheduled statements from September 1994 through December 1999 in `macro-calendar`.
- **Duplicate scheduled date in 2003.** `macro-calendar` marks both 15 and 16 September 2003 as scheduled statements, creating one three-bar window (`2003-09-15`, $-22.5$ bp net) among the 215 traded windows (#2170).
- **Small post-publication sample.** Only 124 meetings occurred from April 2011 to December 2026 (47 since 2021). At 58 to 65 bp per-window standard deviation, a 10 bp edge is hard to separate from the 4 bp non-FOMC overnight baseline.
- **Non-normal hourly returns.** Because 97.7% of bars sit flat in bills, hourly excess returns have extreme kurtosis, so $\sqrt{q}$ annualisation and Lo's (2002) normal standard error can understate uncertainty.
- **Data-quality and spread bounds.** The backtest assumes SPY's 1 bp quoted spread without market impact, uses Alpha Vantage data with no intraday revision log, and records 13 suspect moves and 456 four-sigma hourly bars.
- **A past-only regime model doesn't help.** Sub-period splits describe history rather than a tradable filter. So the strategy ran later in [the regime study](../../docs/analyses/regimes-for-strategies.md) (#2345), with its variants, settings and test. The Sharpe ratio, from 2000 to 2026, is +0.75 as it is and +0.60 with a 10% volatility target (D). Held only in the two calmest conditions of the Markov model, it is +0.34 (p = 0.94 against D). Sized by the calmest condition's probability, it is +0.16, and +0.09 on top of D. So no regime variant beats D, and the rule stays as it is. On hourly bars, D's window of 63 bars is about 9 trading days, not a quarter.
- **Exploratory overnight-bar split.** Finding that the `09:30` bar stayed significant ($p = 0.012$) after 2011 is a post-hoc decomposition, not a pre-registered sixth trial.

## Conclusion

The hourly strategy `pre-fomc-drift-hourly` passes every mechanical check in the harness and holds the verdict *paper trade*, yet its edge is narrower than that label implies. The verdict tests excess over Treasury bills (+1.76% a year at 2.27% exposure), not superiority over SPY (+7.85% a year), and this fifth trial demoted `pre-fomc-drift-overlay` to candidate. After March 2011, net excess per meeting fell by two-thirds, from 35.2 bp to 11.8 bp (9.0 bp since 2021). The morning drift vanished, leaving an overnight-plus-open gain (+18.5 bp) partly offset by eve and morning losses so the five-bar window falls inside the non-FOMC overnight placebo null ($p = 0.128$). The rule should run in paper trading only as an execution and overlay-timing check, not as a standalone capital allocation.

**What could make it fail.** Capacity in SPY at eight trades a year is not a binding limit. Crowding is the main risk and already explains why daytime morning gains vanished after 2011. Further arbitrage of the overnight-plus-open gap would remove the remaining 11.8 bp. Changes in Federal Reserve communication—moving statement times or releasing guidance earlier—would also shift when uncertainty resolves. Live paper trading refutes the claim if mean net excess per window falls to or below the non-FOMC five-bar baseline (about 4 bp) or zero over bills. Round-trip slippage at 15:30 and 13:30 exceeding the 10.0 to 12.8 bp breakeven spread would also refute it.

**What paper trading must show.** Under [How Long Must a Paper Trade Run?](../paper-trading-length/README.md), a one-sided 5% set-length test with 80% power needs $T = 6.18 / S^2$ years for live annual Sharpe ratio $S$. That equals **10.8 years (86 windows)** at the full-sample Sharpe of 0.76 and **5.2 years (42 windows)** at the pre-2011 Sharpe of 1.09. At the post-2011 Sharpe of 0.46 it demands **28.8 years (230 windows)**, and at the 2021 to 2026 pace ($S = 0.35$) it demands **49.7 years (398 windows)**. Even a sequential test halves median decision time only roughly, still exceeding a decade. Paper trading should therefore enforce two operational gates. First, live fills at 15:30 and 13:30 Eastern Time must stay within 2 bp round-trip of mid-quotes with zero missed entries. Second, over three years (24 meetings), cumulative net excess over bills must stay positive and above non-FOMC overnight windows before any equity portfolio adopts the signal as an intraday overlay.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [doi.org/10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810).
- Gao, L., Han, Y., Li, S. Z., & Zhou, G. (2018). *Market intraday momentum*. Journal of Financial Economics, 129(2), 394–414. [doi.org/10.1016/j.jfineco.2018.05.009](https://doi.org/10.1016/j.jfineco.2018.05.009).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Lou, D., Polk, C., & Skouras, S. (2019). *A tug of war: Overnight versus intraday expected returns*. Journal of Financial Economics, 134(1), 192–213. [doi.org/10.1016/j.jfineco.2019.03.011](https://doi.org/10.1016/j.jfineco.2019.03.011).
- Lucca, D. O., & Moench, E. (2015). *The pre-FOMC announcement drift*. Journal of Finance, 70(1), 329–371. [doi.org/10.1111/jofi.12196](https://doi.org/10.1111/jofi.12196).
- MacKinlay, A. C. (1997). *Event studies in economics and finance*. Journal of Economic Literature, 35(1), 13–39. [jstor.org/stable/2729691](https://www.jstor.org/stable/2729691).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The backtest pulls Alpha Vantage regular-session hourly `SPY` bars, `fomc.statement` dates, and FRED's `DTB3` into the local cache. The experiment script cuts the market at `2026-12-03T20:30:00+00:00`, verifies bar-by-bar replication against `backtests/pre-fomc-drift-hourly.json` (stopping on any error above $10^{-6}$ or interior SPY mismatch above $10^{-9}$), and writes `papers/pre-fomc-drift-hourly/results.jsonl`. All random placebos use seed 0 with 10,000 draws.

```bash
uv run python scripts/backtest.py pre-fomc-drift-hourly
uv run python scripts/fomc_hourly_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_fomc_hourly.py tests/test_paper_figures.py tests/test_papers.py tests/test_unit_papers.py
```

The code lives in [`scripts/fomc_hourly_model.py`](../../scripts/fomc_hourly_model.py), [`scripts/fomc_hourly_experiments.py`](../../scripts/fomc_hourly_experiments.py), and [`scripts/fomc_hourly_figures.py`](../../scripts/fomc_hourly_figures.py). All experiment tables and figures read directly from [`results.jsonl`](results.jsonl), while backtest metadata and individual bar checks read from `backtests/pre-fomc-drift-hourly.json`.

### Appendix B: Extreme windows

**Table 6.** The six largest and six worst traded FOMC windows by net excess return over bills across all 215 meetings from 2000 to 2026.

| Largest windows | Gross excess | Net excess | Worst windows | Gross excess | Net excess |
| --- | --- | --- | --- | --- | --- |
| 29 October 2008 | +4.03% | +4.01% | 26 June 2002 | $-1.73\%$ | $-1.75\%$ |
| 18 March 2008 | +2.73% | +2.71% | 27 January 2021 | $-1.67\%$ | $-1.68\%$ |
| 16 December 2008 | +2.73% | +2.70% | 15 March 2011 | $-1.47\%$ | $-1.49\%$ |
| 28 January 2009 | +2.68% | +2.66% | 10 August 2010 | $-1.21\%$ | $-1.23\%$ |
| 29 April 2009 | +2.27% | +2.25% | 27 January 2010 | $-0.96\%$ | $-0.98\%$ |
| 29 April 2020 | +2.25% | +2.24% | 31 January 2024 | $-0.86\%$ | $-0.87\%$ |

### Appendix C: Who did the work

An explore draw of the repository's experiment loop (`draw-1204232817`) proposed `pre-fomc-drift-hourly`, wrote its pre-test thesis, and recorded its backtest. Gemini, a model of Google, ran the replication and placebo experiments, generated the figures, and wrote this paper. A separate research subagent audited its citations against the repository's literature reviews and its numbers against `results.jsonl`. The maintainer set the evaluation protocol and the rule that every strategy with the verdict "paper trade" gets a paper.

## Addenda

### 2026-12-12

**UK tax now treats a gain on SPY as income (#2746).** SPY is not on HMRC's list of reporting funds. So the harness now taxes each gain on a sale of SPY as an offshore income gain, at the income rate, with no annual exempt amount and no offset from capital losses. The rule sells SPY at the end of each window before a statement, so the tax on each of its gains rises. The rerun of 12 December 2026 has data to 10 December 2026 and seven trials in the family. It gives the mean excess over bills after costs and tax as $+0.0003\%$ a bar, against $+0.0009\%$ in the record that the text describes. That is still above zero, and the DSR over seven trials is 0.999, so the verdict stays *paper trade*. The text, the tables and `results.jsonl` give the earlier record.

### 2026-12-20

**The verdict is now candidate, for its monthly Sharpe gap (#3583).** From protocol version 14 (#3583), the check "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the rule's monthly Sharpe ratio over the bills, after costs and tax, beats its benchmark's by 0.056, with a one-sided p-value of 0.29 over 324 months. So its verdict is now *candidate*. Its other checks still pass.
